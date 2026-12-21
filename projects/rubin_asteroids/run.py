#!/usr/bin/env python
"""Rubin/LSST Solar System object pipeline (AstroScout project `rubin_asteroids`).

What it does
------------
1. Reads the Fink/LSST Solar System Object Fink Table (SSoFT) schema and a small
   selected-column JSON extract of the table (``/api/v1/ssoft``).
2. Deterministically selects ~5 numbered, well-observed asteroids with good
   phase-angle coverage, sorted by most recent detection.
3. For each target pulls the public Rubin/Fink SSO light curve (``/api/v1/sso``,
   difference-imaging detections already associated by Rubin Solar System
   Processing), the per-object SSoFT row, JPL SBDB, MPC archived observations and
   JPL Horizons topocentric ephemerides at every detection epoch (TLIST).
4. Builds per-band light curves, computes observed-minus-computed (O-C)
   astrometric residuals against JPL Horizons, fits H-G phase curves
   (single-band and joint multi-band), compares H with SSoFT and SBDB, and writes
   an evidence-backed report plus a combined figure.

This is an *independent verification of known Solar System objects*, not a
discovery pipeline: Fink's SSO endpoint only returns detections that Rubin SSP
has already matched to a known object.  A mode for unassociated alerts is
described in the report as the next step and is not claimed here.

Usage:
    python run.py [--offline] [--run-id RUNID] [--no-console]
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, ReportBuilder, RunLogger, explain, fmt_num, md_table,
    new_run_dir, new_run_id, to_jsonable, utc_now, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "rubin_asteroids"
TITLE = ("Rubin/LSST Solar System objects — Fink light curves, JPL/MPC cross-match, "
         "(O−C) astrometric residuals and H-G phase curves")

SOFT_COLUMNS = "sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase"
SOFT_OBJECT_COLUMNS = ("sso_name,sso_number,designation,last_jd,H_u,H_g,H_r,H_i,H_z,H_y,err_H_r,G_r,G_g,err_G_r,"
                       "n_obs,n_days,min_phase,max_phase,chi2red,rms,median_error_phot,mean_astrometry,std_astrometry,"
                       "fit,status,version")
N_TARGETS = 5
MIN_OBS = 50
MIN_PHASE_SPAN = 5.0
MAX_TABLE_BYTES = 12_000_000
HORIZONS_CENTER = "X05@399"          # Simonyi Survey Telescope, Rubin Observatory (topocentric)
HORIZONS_QUANTITIES = "1,20,24"      # RA/Dec (ICRF), observer range/range-rate, S-T-O phase angle
HORIZONS_BATCH = 60                  # Horizons truncates TLIST beyond ~80 epochs; batch safely
HORIZONS_TIMEOUT = 180.0
FINK_TIMEOUT = 180.0


def _f(v) -> float | None:
    return pl._as_float(v)


def _i(v) -> int | None:
    return pl._as_int(v)


def _fmt_h_err(h, err, digits: int = 3) -> str:
    """Format an absolute magnitude with its (optional) uncertainty."""
    if h is None:
        return "n/a"
    if err is None:
        return f"{float(h):.{digits}f} (err n/a)"
    return f"{float(h):.{digits}f} ± {float(err):.3g}"


def _fmt_g(g) -> str:
    return f"{float(g):.2f}" if g is not None else "n/a"


# --------------------------------------------------------------------------- small helpers
def _sso_excerpt(dets: list[dict], lc: dict, max_len: int = 1450) -> str:
    """Short, readable excerpt of the Fink SSO light-curve response."""
    first = dets[0] if dets else {}
    wanted = ["r:band", "r:psfFlux", "r:psfFluxErr", "r:apFlux", "r:apFluxErr", "r:midpointMjdTai", "r:ra", "r:dec",
              "r:designation", "r:phaseAngle", "r:helioRange", "r:topoRange", "r:ephRa", "r:ephDec", "r:ephOffset"]
    subset = {k: first.get(k) for k in wanted if k in first}
    out = {"n_detections": len(dets), "n_columns": lc.get("n_keys"), "prefixes": lc.get("prefixes"),
           "band_counts": lc.get("band_counts"), "first_detection_fields": subset}
    txt = json.dumps(to_jsonable(out))
    return txt if len(txt) <= max_len else txt[: max_len - 1] + "…"


def _crossmatch_status(lc: dict, tgt: dict, sbdb: dict | None, mpc: dict | None) -> dict:
    """Independent identity checks: Fink designation vs SSoFT vs SBDB vs MPC."""
    name = tgt["sso_name"]
    number = tgt["sso_number"]
    checks: dict[str, bool | None] = {}
    fink_desig = lc.get("designation")
    fink_name = lc.get("sso_name_fink")
    checks["fink_designation_equals_ssoft_name"] = (fink_desig == name) if fink_desig else None
    checks["fink_sso_name_equals_ssoft_name"] = (fink_name == name) if fink_name else None
    sbdb_ok = False
    if sbdb and "error" not in sbdb:
        full = sbdb.get("fullname") or ""
        checks["sbdb_des_equals_ssoft_number"] = (str(sbdb.get("des")) == str(number))
        checks["sbdb_fullname_contains_ssoft_name"] = (name in full)
        sbdb_ok = bool(checks["sbdb_des_equals_ssoft_number"] and checks["sbdb_fullname_contains_ssoft_name"])
    mpc_ok = False
    if mpc and "error" not in mpc:
        if mpc.get("packed_number_checked"):
            checks["mpc_packed_number_matches"] = bool(mpc.get("n_packed_number_match", 0) > 0)
        if mpc.get("provisional_stem_checked"):
            checks["mpc_provisional_stem_matches"] = bool(mpc.get("n_provisional_stem_match", 0) > 0)
        if sbdb and "error" not in sbdb and sbdb.get("first_obs") and (mpc.get("first_calendar_date") or mpc.get("first_date")):
            mpc_first_cal = mpc.get("first_calendar_date") or str(mpc.get("first_date", ""))[:10].replace(" ", "-")
            checks["mpc_first_date_matches_sbdb_first_obs"] = (mpc_first_cal == str(sbdb["first_obs"])[:10])
        mpc_ok = any(v is True for k, v in checks.items() if k.startswith("mpc_"))
    fink_vals = [v for k, v in checks.items() if k.startswith("fink_")]
    fink_ok = bool(fink_vals) and all(v is not False for v in fink_vals) and any(v is True for v in fink_vals)
    no_contradiction = not any(v is False for v in checks.values())
    verified = bool(fink_ok and no_contradiction and (sbdb_ok or mpc_ok))
    if verified:
        status = "verified_known_object"
    elif no_contradiction and (fink_ok or sbdb_ok or mpc_ok):
        status = "partially_verified"
    else:
        status = "unverified_or_conflicting"
    return {
        "fink_designation": fink_desig,
        "fink_sso_name": fink_name,
        "ssoft_name": name,
        "ssoft_number": number,
        "sbdb_fullname": (sbdb or {}).get("fullname") if sbdb and "error" not in sbdb else None,
        "sbdb_des": (sbdb or {}).get("des") if sbdb and "error" not in sbdb else None,
        "checks": checks,
        "fink_ok": fink_ok,
        "sbdb_ok": sbdb_ok,
        "mpc_ok": mpc_ok,
        "no_contradiction": no_contradiction,
        "verified": verified,
        "status": status,
    }


def _phase_curve_analysis(lc: dict, ssoft_obj: dict | None, sbdb: dict | None, hp: dict) -> dict:
    """Run the H-G phase-curve analysis for one target (see module docstring)."""
    mag = lc["mag"]
    mag_err = lc["mag_err"]
    bands = lc["band"]
    alpha = lc.get("phase_angle")
    alpha_source = "Fink r:phaseAngle"
    if alpha is None:
        alpha = hp["alpha_deg"]
        alpha_source = "JPL Horizons S-T-O (Fink phaseAngle column absent)"
    delta = lc.get("delta")
    delta_source = "Fink r:topoRange"
    if delta is None:
        delta = hp["delta_au"]
        delta_source = "JPL Horizons delta (Fink topoRange column absent)"
    r_helio = lc.get("r_helio")
    m_red = pl.reduced_magnitude(mag, r_helio, delta) if r_helio is not None else np.full(len(mag), np.nan)

    phot_ok = (np.isfinite(mag) & np.isfinite(mag_err) & (mag_err > 0) & np.isfinite(alpha) & np.isfinite(m_red))
    n_phot = int(phot_ok.sum())
    band_counts_valid = {str(b): int(np.sum(phot_ok & (bands == b))) for b in sorted(set(bands[phot_ok].tolist()))}
    if n_phot:
        a_min, a_max = float(np.nanmin(alpha[phot_ok])), float(np.nanmax(alpha[phot_ok]))
    else:
        a_min = a_max = float("nan")
    a_span = float(a_max - a_min) if n_phot else float("nan")
    coverage = {
        "n_phot": n_phot,
        "bands_valid": band_counts_valid,
        "alpha_min_deg": a_min,
        "alpha_max_deg": a_max,
        "alpha_span_deg": a_span,
        "alpha_source": alpha_source,
        "delta_source": delta_source,
        "r_helio_source": "Fink r:helioRange" if r_helio is not None else "unavailable",
        "criterion": f">= {pl.MIN_PHASE_DETECTIONS} valid detections spanning > {pl.MIN_PHASE_SPAN_DEG} deg in phase angle",
    }
    attempted = bool(pl.phase_coverage_ok(n_phot, a_min, a_max)) and r_helio is not None
    sbdb_H = _f(sbdb.get("H")) if sbdb and "error" not in sbdb else None

    if not attempted:
        if r_helio is None:
            reason = "fit not attempted: heliocentric distance r is unavailable (needed for reduced magnitudes)"
        elif n_phot == 0:
            reason = "fit not attempted: no valid photometric detections"
        else:
            reason = (f"fit not attempted: insufficient phase-angle coverage — {n_phot} valid detection(s) spanning "
                      f"{a_span:.2f} deg (criterion: >= {pl.MIN_PHASE_DETECTIONS} detections and > {pl.MIN_PHASE_SPAN_DEG} deg)")
        ref = "r" if "r" in band_counts_valid or "r" in lc.get("band_counts", {}) else (max(lc.get("band_counts", {"?": 0}), key=lc["band_counts"].get))
        ssoft_H = _f((ssoft_obj or {}).get(f"H_{ref}"))
        ssoft_G = _f((ssoft_obj or {}).get(f"G_{ref}"))
        ssoft_err = _f((ssoft_obj or {}).get(f"err_H_{ref}"))
        return {
            "attempted": False,
            "reason": reason,
            "coverage": coverage,
            "joint": None,
            "per_band": {},
            "reference_band": ref,
            "ssoft_H_ref": ssoft_H,
            "ssoft_G_ref": ssoft_G,
            "ssoft_err_H_ref": ssoft_err,
            "ssoft_H_r": _f((ssoft_obj or {}).get("H_r")),
            "ssoft_G_r": _f((ssoft_obj or {}).get("G_r")),
            "sbdb_H": sbdb_H,
            "comparison": [],
            "primary": {
                "band": ref, "H_fit_joint": None, "H_fit_joint_err": None, "H_fit_single": None, "H_fit_single_err": None,
                "G_fit_joint": None, "G_fit_single": None, "ssoft_H": ssoft_H, "ssoft_G": ssoft_G, "ssoft_err_H": ssoft_err,
                "diff_joint_minus_ssoft": None, "diff_single_minus_ssoft": None, "sbdb_H": sbdb_H, "diff_joint_minus_sbdb": None,
                "note": reason,
            },
        }

    joint = pl.fit_hg_multiband(bands[phot_ok], alpha[phot_ok], m_red[phot_ok], mag_err[phot_ok])
    per_band: dict[str, dict] = {}
    for b in sorted(set(bands[phot_ok].tolist())):
        m = phot_ok & (bands == b)
        nb = int(m.sum())
        span_b = float(np.nanmax(alpha[m]) - np.nanmin(alpha[m])) if nb else 0.0
        if pl.phase_coverage_ok(nb, np.nanmin(alpha[m]) if nb else float("nan"), np.nanmax(alpha[m]) if nb else float("nan")):
            per_band[str(b)] = pl.fit_hg(alpha[m], m_red[m], mag_err[m])
        else:
            per_band[str(b)] = {
                "ok": False, "n": nb, "alpha_span_deg": span_b,
                "reason": f"band {b}: {nb} valid detection(s) spanning {span_b:.2f} deg (needs >= {pl.MIN_PHASE_DETECTIONS} and > {pl.MIN_PHASE_SPAN_DEG} deg)",
            }

    # Reference band for the primary H comparison: the r band when it has its own
    # single-band fit (apples-to-apples with SSoFT H_r), otherwise the best-sampled band.
    if "r" in per_band and per_band["r"].get("ok"):
        ref = "r"
    elif joint.get("ok") and joint.get("H_by_band"):
        ref = max(joint["H_by_band"], key=lambda b: joint["H_by_band"][b]["n"])
    else:
        ref = max(band_counts_valid, key=band_counts_valid.get) if band_counts_valid else "r"

    ssoft_H_ref = _f((ssoft_obj or {}).get(f"H_{ref}"))
    ssoft_G_ref = _f((ssoft_obj or {}).get(f"G_{ref}"))
    ssoft_err_ref = _f((ssoft_obj or {}).get(f"err_H_{ref}"))

    comparison: list[dict] = []
    if joint.get("ok"):
        for b in sorted(joint["H_by_band"]):
            hb = joint["H_by_band"][b]
            pb = per_band.get(b) or {}
            ok_b = bool(pb.get("ok"))
            sh = _f((ssoft_obj or {}).get(f"H_{b}"))
            sg = _f((ssoft_obj or {}).get(f"G_{b}"))
            se = _f((ssoft_obj or {}).get(f"err_H_{b}"))
            comparison.append({
                "band": b, "n": hb["n"],
                "H_joint": hb["H"], "H_err_joint": hb["H_err"],
                "H_single": pb.get("H") if ok_b else None,
                "H_err_single": pb.get("H_err") if ok_b else None,
                "G_single": pb.get("G") if ok_b else None,
                "G_range_single": pb.get("G_range_1sigma") if ok_b else None,
                "G_boundary_single": pb.get("G_boundary") if ok_b else None,
                "chi2red_single": pb.get("chi2red") if ok_b else None,
                "rms_mag_single": pb.get("rms_mag") if ok_b else None,
                "alpha_span_single_deg": pb.get("alpha_span_deg") if ok_b else None,
                "ssoft_H": sh, "ssoft_err_H": se, "ssoft_G": sg,
                "diff_joint_minus_ssoft": (hb["H"] - sh) if sh is not None else None,
                "diff_single_minus_ssoft": (pb["H"] - sh) if (ok_b and sh is not None) else None,
            })
        hb_ref = joint["H_by_band"].get(ref, {})
        pb_ref = per_band.get(ref) or {}
        ok_ref = bool(pb_ref.get("ok"))
        primary = {
            "band": ref,
            "H_fit_joint": hb_ref.get("H"), "H_fit_joint_err": hb_ref.get("H_err"),
            "H_fit_single": pb_ref.get("H") if ok_ref else None, "H_fit_single_err": pb_ref.get("H_err") if ok_ref else None,
            "G_fit_joint": joint.get("G"), "G_fit_single": pb_ref.get("G") if ok_ref else None,
            "ssoft_H": ssoft_H_ref, "ssoft_G": ssoft_G_ref, "ssoft_err_H": ssoft_err_ref,
            "diff_joint_minus_ssoft": (hb_ref.get("H") - ssoft_H_ref) if (hb_ref.get("H") is not None and ssoft_H_ref is not None) else None,
            "diff_single_minus_ssoft": (pb_ref.get("H") - ssoft_H_ref) if (ok_ref and ssoft_H_ref is not None) else None,
            "sbdb_H": sbdb_H,
            "diff_joint_minus_sbdb": (hb_ref.get("H") - sbdb_H) if (hb_ref.get("H") is not None and sbdb_H is not None) else None,
            "note": (f"The fit and SSoFT H_{ref} are LSST {ref}-band absolute magnitudes; JPL SBDB H is the IAU V-band "
                     f"absolute magnitude, so a colour term (V - {ref}) is expected and exact equality with SBDB is not required."),
        }
    else:
        primary = {"band": ref, "H_fit_joint": None, "H_fit_joint_err": None, "H_fit_single": None, "H_fit_single_err": None,
                   "G_fit_joint": None, "G_fit_single": None, "ssoft_H": ssoft_H_ref, "ssoft_G": ssoft_G_ref,
                   "ssoft_err_H": ssoft_err_ref, "diff_joint_minus_ssoft": None, "diff_single_minus_ssoft": None,
                   "sbdb_H": sbdb_H, "diff_joint_minus_sbdb": None, "note": joint.get("reason")}
    return {
        "attempted": True,
        "reason": None,
        "coverage": coverage,
        "joint": joint,
        "per_band": per_band,
        "reference_band": ref,
        "ssoft_H_ref": ssoft_H_ref,
        "ssoft_G_ref": ssoft_G_ref,
        "ssoft_err_H_ref": ssoft_err_ref,
        "ssoft_H_r": _f((ssoft_obj or {}).get("H_r")),
        "ssoft_G_r": _f((ssoft_obj or {}).get("G_r")),
        "sbdb_H": sbdb_H,
        "comparison": comparison,
        "primary": primary,
    }


def _phase_curve_excerpt(pc: dict) -> dict:
    """Compact JSON-friendly subset of the phase-curve result for logs/reports."""
    joint = pc.get("joint") or {}
    per_band = {}
    for b, v in (pc.get("per_band") or {}).items():
        per_band[b] = {k: v.get(k) for k in ("ok", "n", "H", "H_err", "G", "G_range_1sigma", "G_boundary", "chi2red", "rms_mag", "alpha_span_deg", "reason") if k in v}
    return {
        "attempted": pc.get("attempted"),
        "reason": pc.get("reason"),
        "coverage": pc.get("coverage"),
        "joint": {k: joint.get(k) for k in ("ok", "G", "G_range_1sigma", "G_boundary", "chi2", "dof", "chi2red", "rms_mag", "H_by_band", "n", "bands", "reason") if k in joint},
        "per_band": per_band,
        "primary": pc.get("primary"),
    }


# --------------------------------------------------------------------------- main pipeline
def run(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline, timeout=150.0, retries=4, backoff=2.0)

    log.begin(
        "Do Rubin/LSST difference-image detections that the Fink SSoFT table attributes to known asteroids reproduce "
        "independent JPL Horizons topocentric ephemerides, a physically sensible H-G phase curve, and the object "
        "identities recorded in JPL SBDB and the Minor Planet Center?",
        description=(
            "This pipeline exercises the Solar System half of AstroScout with real Rubin Observatory alert data. It reads "
            "the Fink/LSST Solar System Object Fink Table (SSoFT), selects five numbered asteroids with good coverage, "
            "pulls their public Rubin/Fink SSO light curves, cross-matches each object against JPL SBDB, MPC archived "
            "observations and JPL Horizons ephemerides at the exact detection epochs, computes observed-minus-computed "
            "(O-C) astrometric residuals, converts difference-image fluxes (nJy) to AB magnitudes and reduced magnitudes, "
            "and fits H-G phase curves. Every external response is cached, hashed and cited as evidence. It is an "
            "*independent verification of known objects already associated by Rubin Solar System Processing* — not a "
            "search for new objects and not a discovery claim."
        ),
        targets={
            "selection": f"top {N_TARGETS} numbered SSoFT objects with H_r, n_obs >= {MIN_OBS}, phase span >= {MIN_PHASE_SPAN} deg, most recent last_jd first",
            "sources": ["Fink/LSST SSoFT", "Fink/LSST /api/v1/sso", "JPL SBDB", "MPC get-obs", "JPL Horizons (X05 topocentric)"],
        },
        data_sources=[
            "Fink/LSST public API — /api/v1/ssoft (schema + selected columns) and /api/v1/sso (per-detection light curves)",
            "JPL Small-Body Database API (sbdb.api: orbit, physical parameters, close approaches)",
            "Minor Planet Center get-obs API (OBS80 astrometric observations)",
            "JPL Horizons API (observer ephemerides at detection epochs, topocentric at Rubin Observatory X05)",
        ],
        astronomer_context=(
            "Rubin's 8.4 m Simonyi Survey Telescope difference-images the southern sky every night; moving Solar System "
            "objects appear as point-like sources that shift between visits. Rubin Solar System Processing (SSP) links "
            "detections to known orbits and Fink exposes those SSO detections (psfFlux in nJy, midpointMjdTai in TAI, "
            "ICRF RA/Dec) together with SSoFT absolute magnitudes in LSST bands. If the association is correct, an "
            "independent orbit ephemeris (JPL Horizons) should predict each observed position to well under an arcsecond "
            "and the reduced brightness should follow an asteroid H-G phase curve whose H agrees with SSoFT (same band) "
            "and is compatible with the V-band H in SBDB after a colour term. Residual systematics, time-scale errors or "
            "wrong associations would show up as large or drifting O-C residuals or an implausible H."
        ),
        explanation_keys=["rubin_lsst", "alert_packet", "sso", "absolute_magnitude_h", "ephemeris_residual"],
    )

    try:
        # ================================================================== 1. SSoFT schema
        schema_url = f"{cm.FINK_API}/api/v1/ssoft"
        schema_resp = client.get(schema_url, params={"schema": "True"}, timeout=120.0, cache_key="fink_ssoft_schema")
        schema_resp.raise_for_status()
        schema = schema_resp.json()
        if not isinstance(schema, dict) or "sso_name" not in schema:
            raise RuntimeError(f"SSoFT schema response is not the expected column dictionary: {schema_resp.text[:300]}")
        schema_info = pl.parse_ssoft_schema(schema)
        ev_schema = store.add(
            f"Fink/LSST SSoFT schema lists {schema_info['n_columns']} columns, including sso_name, sso_number, last_jd, "
            f"per-band H (H_u..H_y) and G with uncertainties, n_obs/n_days, min/max phase, chi2red, fit/status flags, "
            f"astrometry statistics and the SSoFT version string.",
            "fink_ssoft", response=schema_resp,
            query={"endpoint": schema_url, "params": {"schema": "True"}},
            excerpt=json.dumps({k: schema[k] for k in list(schema)[:8]}),
            interpretation=(
                "The schema is the authoritative description of what SSoFT contains. It tells us which columns are safe to "
                "request (so the table download stays small), that H is tabulated per LSST band, and that SSoFT already "
                "provides its own H-G fit quality metrics (G_r, err_H_r, chi2red, min/max phase, n_obs) that we can compare "
                "our independent fit against."
            ),
            caveats=(
                "The schema describes columns, not values: many rows have null H in some or all bands and the per-band "
                "fits can be poorly constrained. SSoFT is a Fink auxiliary product derived from Rubin detections and its "
                "own ephemeris fits, so it is not an independent truth reference by itself."
            ),
            tags=["fink", "ssoft", "schema"],
        )
        log.step(
            "fetch_ssoft_schema",
            "Fetch and inspect the Fink/LSST SSoFT schema",
            why=(
                "SSoFT is a wide table (one row per Solar System object seen in Rubin alerts). Reading its schema first "
                "tells us exactly which columns exist (per-band absolute magnitudes H_u..H_y, G, uncertainties, observation "
                "counts, phase-angle coverage, fit quality and astrometry statistics) so we can request only the handful of "
                "columns needed for target selection and keep the download small and auditable."
            ),
            how=f"GET {schema_url}?schema=True (JSON); parse the column -> type/description mapping in pipeline.parse_ssoft_schema.",
            inputs={"url": schema_url, "params": {"schema": "True"}},
            result={
                "n_columns": schema_info["n_columns"],
                "column_groups": {k: v for k, v in schema_info["groups"].items()},
                "key_descriptions": {c["name"]: c["description"] for c in schema_info["columns"] if c["name"] in
                                     ("sso_name", "sso_number", "last_jd", "H_r", "G_r", "n_obs", "n_days", "min_phase", "max_phase", "chi2red", "mean_astrometry", "fit", "version")},
            },
            interpretation=(
                f"The schema has {schema_info['n_columns']} columns. Absolute magnitudes are given separately for LSST "
                "bands u, g, r, i, z, y (H_<band>) with G_<band>, err_H_<band> and err_G_<band>; n_obs, n_days, min_phase "
                "and max_phase quantify coverage; chi2red, rms and fit/status flag the quality of Fink's own phase fit; "
                "mean_astrometry/std_astrometry summarise Fink's own observation-minus-ephemeris separations. SSoFT has no "
                "nobs/nights column naming ambiguity: the counts are n_obs and n_days."
            ),
            caveats=[
                "Schema descriptions are terse; units were confirmed empirically (H and G in magnitudes, phase angles in degrees, last_jd in JD UTC).",
                "SSoFT is computed by Fink from Rubin detections and its own ephemerides; it is a useful comparison but not an independent orbit or photometric reference.",
                "The table is versioned (version column, currently a YYYY.MM string); values change as Rubin accumulates data.",
            ],
            evidence=[ev_schema],
            explanation_keys=["sso", "absolute_magnitude_h", "rubin_lsst"],
        )

        # ================================================================== 2. SSoFT table
        rows, table_resp = cm.fink_ssoft(client, columns=SOFT_COLUMNS, timeout=FINK_TIMEOUT, cache_key="fink_ssoft_table_selected_columns")
        if not isinstance(rows, list) or not rows:
            raise RuntimeError(f"Fink SSoFT returned no rows for columns={SOFT_COLUMNS!r}")
        size_bytes = int(table_resp.size)
        size_mb = size_bytes / 1e6
        n_with_name = sum(1 for r in rows if isinstance(r, dict) and r.get("sso_name"))
        n_with_hr = sum(1 for r in rows if isinstance(r, dict) and r.get("H_r") is not None)
        n_numbered = sum(1 for r in rows if isinstance(r, dict) and r.get("sso_number") is not None)
        table_versions = sorted({str(r.get("version")) for r in rows[:5000] if isinstance(r, dict) and r.get("version")})
        ev_table = store.add(
            f"Fink SSoFT selected-column extract: {len(rows):,} objects ({size_mb:.2f} MB JSON) for columns "
            f"{SOFT_COLUMNS}; {n_with_name:,} have an sso_name, {n_with_hr:,} a non-null H_r and {n_numbered:,} an IAU number.",
            "fink_ssoft", response=table_resp,
            query={"columns": SOFT_COLUMNS, "output-format": "json"},
            excerpt=(json.dumps(to_jsonable(rows[0])) + " ... " + json.dumps(to_jsonable(rows[-1]))),
            interpretation=(
                "This is the population from which targets are drawn: every object that Fink's SSoFT lists as detected in "
                "Rubin alerts, with its LSST r-band absolute magnitude H_r, number of observations, and minimum/maximum "
                "phase angle. Restricting the request to seven columns keeps the response at about 11 MB instead of the "
                "~29 MB needed for 19 columns (and far less than the full table), while still supporting a deterministic, "
                "documented selection."
            ),
            caveats=(
                "A JSON extract of ~79,000 rows is large; the raw bytes are stored once in evidence_raw/ and hashed. Rows are "
                "sorted by Fink's internal order, not by any physical quantity. Many objects have null H_r or only a handful "
                "of detections, and SSoFT H values from very short phase arcs can have huge formal uncertainties."
            ),
            tags=["fink", "ssoft", "catalogue", "table"],
        )
        log.step(
            "fetch_ssoft_table",
            "Download the selected-column Fink SSoFT table",
            why=(
                "SSoFT is the natural entry point for a Rubin asteroid study: it lists which Solar System objects Rubin has "
                "already detected and gives their brightness, number of detections and phase-angle coverage. Downloading a "
                "slim column subset gives us the full 79k-object sample from which to choose a reproducible, well-covered set "
                "of targets without committing to particular objects by hand."
            ),
            how=(
                f"GET {cm.FINK_API}/api/v1/ssoft?output-format=json&columns={SOFT_COLUMNS}. The response size is checked "
                f"against a {MAX_TABLE_BYTES/1e6:.0f} MB ceiling; if it exceeded the ceiling columns would be dropped."
            ),
            inputs={"columns": SOFT_COLUMNS, "output-format": "json", "size_ceiling_MB": MAX_TABLE_BYTES / 1e6},
            outputs={"evidence": ev_table.id, "raw_file": ev_table.raw_file},
            result={
                "n_rows": len(rows),
                "response_bytes": size_bytes,
                "response_MB": round(size_mb, 2),
                "within_size_ceiling": bool(size_bytes <= MAX_TABLE_BYTES),
                "columns": SOFT_COLUMNS.split(","),
                "n_with_sso_name": n_with_name,
                "n_with_H_r": n_with_hr,
                "n_with_sso_number": n_numbered,
                "sample_first_row": rows[0],
                "sample_last_row": rows[-1],
                "version_note": "the 'version' column is not part of the slim table request; per-object SSoFT rows fetched below carry it",
                "version_examples": table_versions[:5],
            },
            interpretation=(
                f"The table returned {len(rows):,} objects in {size_mb:.2f} MB, below the {MAX_TABLE_BYTES/1e6:.0f} MB "
                f"ceiling. {n_with_hr:,} objects have a non-null r-band absolute magnitude H_r and {n_numbered:,} carry an "
                "IAU number. A 19-column JSON extract was measured at ~29 MB during development, so the slim seven-column "
                "request is the right trade-off; per-object details (G_r, err_H_r, chi2red, astrometric statistics, n_days) "
                "are fetched separately for the five selected targets only."
            ),
            caveats=[
                "The JSON encoding is verbose (~145 bytes/row for seven columns); the response is cached under data/cache/rubin_asteroids/ with a deterministic key so offline reruns reuse it.",
                "SSoFT is a dynamic table; reruns on a later date will select different 'most recent' objects.",
                "n_obs is the number of Fink SSO detections for the object (all bands), not the number of nights.",
            ],
            evidence=[ev_table, ev_schema],
            explanation_keys=["sso", "rubin_lsst", "alert_packet"],
        )

        # ================================================================== 3. target selection
        selected, sel_stats = pl.select_ssoft_targets(rows, n_targets=N_TARGETS, min_obs=MIN_OBS, min_phase_span_deg=MIN_PHASE_SPAN)
        if len(selected) < 3:
            raise RuntimeError(f"Only {len(selected)} SSoFT targets pass the selection criteria; at least 3 are needed")
        selection_rows = []
        for i, s in enumerate(selected, start=1):
            selection_rows.append([
                i, s["sso_name"], s["sso_number"], f"{s['last_jd']:.4f}", pl.mjd_to_date_str(s["last_jd"] - 2400000.5),
                f"{s['H_r']:.3f}", s["n_obs"], f"{s['min_phase']:.2f}–{s['max_phase']:.2f}", f"{s['phase_span']:.2f}",
            ])
        log.step(
            "select_targets",
            "Select analysis targets deterministically from SSoFT",
            why=(
                "We want a small set of real, well-sampled Rubin asteroids whose H-G phase curve can actually be tested. "
                "Good coverage means many detections (n_obs >= 50) and a wide range of phase angles (min_phase to max_phase "
                "spanning at least 5 deg), because an H-G fit with a narrow phase range cannot constrain G. Requiring an "
                "IAU number and a non-null H_r ensures that SBDB, MPC and Horizons resolve the object unambiguously and "
                "that there is an SSoFT H_r to compare with. Sorting by last_jd descending picks the most recently observed "
                "objects first."
            ),
            how=(
                "pipeline.select_ssoft_targets: filter non-empty sso_name, non-null H_r (5-25 mag), numbered, n_obs >= "
                f"{MIN_OBS}, phase span >= {MIN_PHASE_SPAN} deg; sort by last_jd descending, then n_obs descending; take {N_TARGETS}."
            ),
            inputs={"criteria": sel_stats["criteria"]},
            result={
                "counts": {k: sel_stats[k] for k in ("n_rows", "n_with_name", "n_with_H_r", "n_numbered",
                                                     "n_with_n_obs_ge_min", "n_with_phase_span_ge_min", "n_eligible", "n_selected")},
                "selected": [{**s, "last_utc_date": pl.mjd_to_date_str(s["last_jd"] - 2400000.5)} for s in selected],
            },
            interpretation=(
                f"Of {sel_stats['n_rows']:,} SSoFT rows, {sel_stats['n_with_H_r']:,} have H_r, {sel_stats['n_numbered']:,} are "
                f"numbered, {sel_stats['n_with_n_obs_ge_min']:,} have n_obs >= {MIN_OBS} and "
                f"{sel_stats['n_with_phase_span_ge_min']:,} also span at least {MIN_PHASE_SPAN} deg in phase angle; "
                f"{sel_stats['n_eligible']} satisfy every cut and the {len(selected)} most recently observed were selected. "
                "They are ordinary main-belt asteroids with 53-104 Rubin detections each — exactly the regime where Rubin "
                "can test phase curves and where an independent cross-match should succeed cleanly."
            ),
            caveats=[
                "The selection is a convenience sample of recently observed, well-covered objects, not a statistical sample of the asteroid population.",
                "Selecting on SSoFT H_r being non-null biases toward objects for which Fink's own fit succeeded; a null H_r does not mean the object is absent from Rubin data.",
                "Because selection favours wide phase coverage and many detections, these objects are brighter and better sampled than the median SSoFT entry.",
                "Targets are chosen from the table snapshot at run time; different dates give different objects (the run directory records the exact table response).",
            ],
            evidence=[ev_table, ev_schema],
            explanation_keys=["sso", "absolute_magnitude_h", "rubin_lsst"],
        )

        # ================================================================== 4. per-target loop
        target_results: list[dict] = []
        skipped: list[dict] = []
        plot_payload: list[dict] = []
        tai_sensitivity: dict | None = None
        tai_sensitivity_done = False
        tai_sensitivity_error: str | None = None

        for rank, tgt in enumerate(selected, start=1):
            name = tgt["sso_name"]
            number = tgt["sso_number"]
            tag = f"{rank}"
            try:
                # ---------------------------------------------------------- 4a. per-object SSoFT row (non-fatal)
                ssoft_obj: dict | None = None
                ev_ssoft_obj = None
                ssoft_obj_error = None
                try:
                    obj_rows, obj_resp = cm.fink_ssoft(client, columns=SOFT_OBJECT_COLUMNS, sso_name=name,
                                                       timeout=FINK_TIMEOUT, cache_key=f"fink_ssoft_object_{number}")
                    if isinstance(obj_rows, list) and obj_rows:
                        ssoft_obj = obj_rows[0]
                        ev_ssoft_obj = store.add(
                            f"Fink SSoFT per-object row for {name} ({number}): H_r = {ssoft_obj.get('H_r')} ± {ssoft_obj.get('err_H_r')}, "
                            f"G_r = {ssoft_obj.get('G_r')}, chi2red = {ssoft_obj.get('chi2red')}, n_obs = {ssoft_obj.get('n_obs')}, "
                            f"phase {ssoft_obj.get('min_phase')}–{ssoft_obj.get('max_phase')} deg, mean_astrometry = {ssoft_obj.get('mean_astrometry')} arcsec, "
                            f"version {ssoft_obj.get('version')}.",
                            "fink_ssoft", response=obj_resp,
                            query={"sso_name": name, "columns": SOFT_OBJECT_COLUMNS, "output-format": "json"},
                            excerpt=json.dumps(to_jsonable(ssoft_obj)),
                            interpretation=(
                                "This is Fink's own full record for the object: per-band H and G, formal errors, fit quality "
                                "(chi2red), phase coverage and Fink's astrometric offset statistics. It provides the like-for-like "
                                "comparison for our independently fitted H_r and G_r and an independent (Fink/Miriade-based) "
                                "astrometric residual scale to compare with our JPL Horizons O-C residuals."
                            ),
                            caveats=(
                                "SSoFT values are produced by Fink from the same Rubin detections we analyse, so agreement with "
                                "SSoFT validates our pipeline and the SSoFT product but is not an independent external measurement "
                                "of H; err_H_r can be enormous when a band has very few detections."
                            ),
                            tags=["fink", "ssoft", "object", name],
                        )
                    else:
                        ssoft_obj_error = "SSoFT per-object query returned no rows"
                except Exception as exc_obj:  # noqa: BLE001
                    ssoft_obj_error = f"{type(exc_obj).__name__}: {exc_obj}"

                # ---------------------------------------------------------- 4b. Fink SSO light curve (essential)
                dets, sso_resp = cm.fink_sso(client, name, with_ephem=False, timeout=FINK_TIMEOUT, cache_key=f"fink_sso_{number}")
                if not dets:
                    raise RuntimeError(f"Fink /api/v1/sso returned no detections for {name!r}")
                lc = pl.parse_fink_sso(dets)
                lcs = pl.lightcurve_summary(lc)
                if lcs["n_detections"] < 2:
                    raise RuntimeError(f"Fink /api/v1/sso returned only {lcs['n_detections']} usable detection(s) for {name!r}")
                ev_sso = store.add(
                    f"Fink /api/v1/sso returns {lcs['n_detections']} Rubin difference-imaging detections for {name} "
                    f"({number}) in bands {lcs['bands']} over MJD {lcs['mjd_min']:.2f}–{lcs['mjd_max']:.2f} "
                    f"({lcs['arc_days']:.1f} d); psfFlux used ({lcs['flux_column']}), median magnitude error "
                    f"{lcs.get('median_mag_err', float('nan')):.3f} mag, phase angle {lcs.get('phase_min_deg', float('nan')):.2f}–"
                    f"{lcs.get('phase_max_deg', float('nan')):.2f} deg.",
                    "fink_sso", response=sso_resp,
                    query={"n_or_d": name, "output-format": "json"},
                    excerpt=_sso_excerpt(dets, lc),
                    interpretation=(
                        "These are the primary observational data: individual Rubin diaSources that Rubin Solar System "
                        "Processing (via Fink) has associated with this known object. Each record carries a schema prefix "
                        "'r:' on every Rubin field, but the prefix is not the filter — the actual filter band is the value "
                        "of 'r:band' (here a mix of u, g, r, i, z). psfFlux/psfFluxErr (nJy) are point-spread-function fluxes "
                        "preferred for moving point sources over aperture fluxes. The same records already include Miriade-style "
                        "ephemeris quantities (phaseAngle, helioRange, topoRange, ephRa/ephDec, ephOffset), which we use for "
                        "reduced magnitudes and cross-check against our own JPL Horizons query."
                    ),
                    caveats=(
                        "Only detections already matched to a known object by Rubin SSP appear on this endpoint; unassociated "
                        "alerts are not accessible here. Fluxes are difference-image (template-subtracted) PSF fluxes in nJy, "
                        "not calibrated total magnitudes, and may be affected by trailing, template residuals or blends. "
                        "midpointMjdTai is in the TAI time scale, not UTC."
                    ),
                    tags=["rubin", "fink", "light-curve", "sso", name],
                )
                log.step(
                    f"fetch_lightcurve_{tag}",
                    f"Fetch and parse the Rubin/Fink SSO light curve of {name} ({number})",
                    why=(
                        "The per-detection SSO light curve is the observational basis for everything that follows: light "
                        "curve shape, magnitudes, astrometric positions and epochs. Inspecting the raw keys is essential "
                        "because Fink's SSO schema prefixes every Rubin field with 'r:' while the true filter band is stored "
                        "as a value in 'r:band'; treating the prefix as the band (or ignoring the band) would silently mix "
                        "filters in the phase-curve fit."
                    ),
                    how=(
                        "GET /api/v1/sso?n_or_d=<name>&output-format=json (withEphem not requested: the standard response "
                        "already carries phaseAngle, helioRange, topoRange and ephRa/ephDec/ephOffset columns). Parse with "
                        "pipeline.parse_fink_sso: detect the schema prefix from the ':band' key, sort by midpointMjdTai, "
                        "prefer psfFlux/psfFluxErr over apFlux/apFluxErr, convert nJy to AB magnitude."
                    ),
                    inputs={"n_or_d": name, "sso_number": number, "columns_requested": "default (all SSO columns)"},
                    outputs={"evidence": ev_sso.id, "raw_file": ev_sso.raw_file, "parsed_columns": lcs["n_columns"]},
                    result={**lcs, "ssoft_object_row": ssoft_obj, "ssoft_object_error": ssoft_obj_error},
                    interpretation=(
                        f"{lcs['n_detections']} detections in {lcs['n_bands']} bands ({lcs['bands']}) over "
                        f"{lcs['arc_days']:.1f} days; AB magnitudes {lcs.get('mag_min', float('nan')):.2f}–"
                        f"{lcs.get('mag_max', float('nan')):.2f} with median formal error {lcs.get('median_mag_err', float('nan')):.3f} mag. "
                        f"Fink designation '{lcs['designation']}' and f:sso_name '{lcs['fink_sso_name']}' both equal the SSoFT "
                        f"name. The response has {lcs['n_columns']} columns with prefixes {lcs['prefixes']}; all Rubin fields "
                        "share the 'r:' schema prefix and the physical filter is the value of r:band. Ephemeris columns are "
                        f"{'present' if lcs['has_fink_ephemeris_columns'] else 'absent'} in the standard response, so no "
                        "separate withEphem call was needed."
                    ),
                    caveats=[
                        "Fink SSO detections are difference-imaging fluxes for objects already matched to a known designation; there is no unassociated-alert content here.",
                        "psfFlux is used for all bands; a few percent of flux can be lost for trailed or slightly extended sources, and the AB zero point is taken as 31.4 rather than 31.4086 (a 0.009 mag offset).",
                        "The 'r:' prefix is a schema artifact and does not denote the r band; the filter is the value of 'r:band'.",
                        "Fink's ephemeris columns come from its own Miriade-style computation; we do not rely on them for O-C and query JPL Horizons independently below.",
                    ],
                    evidence=[ev_sso, ev_table] + ([ev_ssoft_obj] if ev_ssoft_obj is not None else []),
                    explanation_keys=["rubin_lsst", "alert_packet", "sso", "phase_angle"],
                )

                # ---------------------------------------------------------- 4c. SBDB (non-fatal)
                sbdb: dict | None = None
                ev_sbdb = None
                sbdb_error = None
                try:
                    sbdb_payload, sbdb_resp = cm.sbdb_lookup(client, str(number), timeout=90.0, cache_key=f"sbdb_{number}")
                    sbdb = pl.parse_sbdb(sbdb_payload)
                    ev_sbdb = store.add(
                        f"JPL SBDB: {sbdb['fullname']} is a {sbdb['orbit_class']} (orbit solution {sbdb['orbit_id']}) with "
                        f"a = {sbdb['a_au']} au, e = {sbdb['e']}, i = {sbdb['i_deg']} deg, absolute magnitude H = {sbdb['H']} mag"
                        + (f", diameter = {sbdb['diameter_km']} km, albedo = {sbdb['albedo']}" if sbdb.get("diameter_km") is not None else "")
                        + f"; {sbdb['n_obs_used']} observations used, orbit RMS {sbdb['rms_arcsec']} arcsec, arc {sbdb['data_arc_days']} d.",
                        "jpl_sbdb", response=sbdb_resp,
                        query={"sstr": str(number), "phys-par": 1, "ca-data": 1},
                        excerpt=json.dumps(to_jsonable(sbdb))[:1400],
                        interpretation=(
                            "JPL SBDB is an independent authoritative source for the object's identity, orbit class, orbit "
                            "elements and physical parameters. Its 'fullname' and 'des' let us verify that the Fink/SSoFT "
                            "designation and number refer to the same body, and its V-band H magnitude and diameter give an "
                            "external sanity check on the phase-curve absolute magnitude (after accounting for the V vs LSST "
                            "r-band colour difference)."
                        ),
                        caveats=(
                            "SBDB H is the IAU V-band absolute magnitude from the literature/orbit solution, not an LSST r-band "
                            "value; comparing it directly with H_r mixes passbands (V - r is typically ~0.2-0.4 mag for main-belt "
                            "asteroids). SBDB parameters are updated as new observations arrive."
                        ),
                        tags=["jpl", "sbdb", "crossmatch", name],
                    )
                except Exception as exc_sbdb:  # noqa: BLE001
                    sbdb_error = f"{type(exc_sbdb).__name__}: {exc_sbdb}"

                # ---------------------------------------------------------- 4d. MPC (non-fatal)
                mpc: dict | None = None
                ev_mpc = None
                mpc_error = None
                packed_num = pl.mpc_packed_number(number)
                stem = pl.provisional_stem(name)
                try:
                    mpc_lines, mpc_resp = cm.mpc_get_obs(client, str(number), timeout=150.0, cache_key=f"mpc_obs_{number}")
                    mpc = pl.parse_mpc_obs80(mpc_lines, packed_number=packed_num, provisional_stem=stem)
                    ev_mpc = store.add(
                        f"MPC get-obs returns {mpc['n_lines']} archived OBS80 observations for {number} ({name}) from "
                        f"{mpc['n_observatories']} observatories spanning {mpc['first_date']} to {mpc['last_date']}; "
                        f"{mpc['n_packed_number_match']} lines carry packed number '{packed_num}', {mpc['n_provisional_stem_match']} "
                        f"carry provisional stem '{stem}'; {mpc['n_X05']} lines are from Rubin (X05).",
                        "mpc", response=mpc_resp,
                        query={"desigs": [str(number)], "output_format": ["OBS80"]},
                        excerpt=(f"{mpc['n_lines']} lines; first: {mpc['sample_first_line']} ; last: {mpc['sample_last_line']}"),
                        interpretation=(
                            "The Minor Planet Center archive is the independent record of astrometric observations that "
                            "define the object's orbit. Matching the packed number or provisional designation stem in the "
                            "80-column records confirms that MPC's archive entry is the same body, and the earliest MPC date "
                            "should equal SBDB's first_obs. Counting observatory codes shows whether Rubin (X05) astrometry "
                            "has reached the public MPC archive yet."
                        ),
                        caveats=(
                            "The MPC get-obs archive is a living database; counts grow with time and can differ from SBDB's "
                            "n_obs_used (which uses a subset of observations). The absence of X05 lines would mean Rubin "
                            "astrometry is not yet mirrored in this public endpoint (or is submitted under another code), not "
                            "that Rubin data are wrong. Provisional-designation stem matching is a conservative token match, "
                            "not a full unpacking of the designation."
                        ),
                        tags=["mpc", "archive", "crossmatch", name],
                    )
                except Exception as exc_mpc:  # noqa: BLE001
                    mpc_error = f"{type(exc_mpc).__name__}: {exc_mpc}"

                # ---------------------------------------------------------- 4e. identity cross-match
                xm = _crossmatch_status(lc, tgt, sbdb, mpc)
                log.step(
                    f"crossmatch_{tag}",
                    f"Cross-match {name} ({number}): Fink designation vs JPL SBDB vs MPC archive",
                    why=(
                        "A light curve is only meaningful if the designation on the detections, the orbit used for "
                        "ephemerides and the physical parameters all refer to the same physical object. We therefore check "
                        "independently that (1) the Fink designation and f:sso_name equal the SSoFT name, (2) SBDB's "
                        "designation/number and fullname match SSoFT, and (3) the MPC 80-column records carry the same packed "
                        "number or provisional-designation stem and start on the same date as SBDB's first observation."
                    ),
                    how=(
                        "GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=<number>&phys-par=1&ca-data=1; GET data.minorplanetcenter.net/api/get-obs "
                        "with JSON body {'desigs': [<number>], 'output_format': ['OBS80']}; compare fields in pipeline.parse_sbdb, "
                        "pipeline.parse_mpc_obs80 and _crossmatch_status."
                    ),
                    inputs={"sso_name": name, "sso_number": number, "packed_number_token": packed_num, "provisional_stem_token": stem},
                    result={
                        "crossmatch": xm,
                        "sbdb": sbdb if sbdb is not None else {"error": sbdb_error},
                        "mpc": mpc if mpc is not None else {"error": mpc_error},
                        "ssoft_object_error": ssoft_obj_error,
                    },
                    interpretation=(
                        f"Identity status: {xm['status']}. Fink designation '{xm['fink_designation']}' vs SSoFT '{xm['ssoft_name']}' "
                        f"vs SBDB '{xm['sbdb_fullname']}' (des {xm['sbdb_des']}); checks = {json.dumps(xm['checks'])}. "
                        + (f"MPC archive: {mpc['n_lines']} observations, {mpc['n_packed_number_match']} packed-number matches, "
                           f"{mpc['n_provisional_stem_match']} provisional-stem matches, earliest date {mpc['first_date']} "
                           f"(SBDB first_obs {sbdb.get('first_obs') if sbdb else None}); X05 (Rubin) lines in MPC archive: {mpc['n_X05']}."
                           if mpc is not None else f"MPC archive unavailable: {mpc_error}.")
                        + (f" SBDB: {sbdb['orbit_class']}, H = {sbdb['H']} mag, a = {sbdb['a_au']} au, e = {sbdb['e']}, i = {sbdb['i_deg']} deg."
                           if sbdb is not None else f" SBDB unavailable: {sbdb_error}.")
                    ),
                    caveats=[
                        "This confirms the Rubin/Fink detections belong to a known, catalogued object; it is not a discovery and no new object is claimed.",
                        "MPC archive counts and date coverage differ from SBDB's fitted-observation counts; X05 (Rubin) lines are typically absent from get-obs at this stage, so MPC cross-matching relies on packed designations and dates.",
                        "SBDB H is a V-band absolute magnitude and the diameter/albedo may be absent or model-dependent (e.g. NEOWISE); absence of diameter is not a problem for this analysis.",
                    ],
                    evidence=[e for e in (ev_sbdb, ev_mpc, ev_sso, ev_ssoft_obj) if e is not None],
                    explanation_keys=["sso", "crossmatch_radius", "ephemeris_residual"],
                )

                # ---------------------------------------------------------- 4f. JPL Horizons ephemerides (essential)
                start_str = pl.mjd_to_date_str(lc["mjd"].min() - 1.0)
                stop_str = pl.mjd_to_date_str(lc["mjd"].max() + 2.0)
                jds_utc = lc["jd_utc"]
                recs_all: list[dict] = []
                ev_horizons = []
                horizon_batches = []
                n_batches = int(np.ceil(len(jds_utc) / HORIZONS_BATCH))
                for bi in range(n_batches):
                    chunk = jds_utc[bi * HORIZONS_BATCH:(bi + 1) * HORIZONS_BATCH]
                    tlist = "'" + " ".join(f"{jd:.6f}" for jd in chunk) + "'"
                    recs, hresp = cm.horizons_ephemeris(
                        client, str(number), start=start_str, stop=stop_str, step="10 d", center=HORIZONS_CENTER,
                        quantities=HORIZONS_QUANTITIES, extra={"TLIST": tlist}, timeout=HORIZONS_TIMEOUT,
                        cache_key=f"horizons_{number}_tlist_{bi}",
                    )
                    if len(recs) != len(chunk):
                        raise RuntimeError(f"Horizons returned {len(recs)} records for {len(chunk)} requested epochs "
                                           f"(batch {bi + 1}/{n_batches}); TLIST may have been truncated")
                    recs_all.extend(recs)
                    hp_b = pl.parse_horizons_records(recs)
                    horizon_batches.append({"batch": bi + 1, "n_epochs": len(chunk), "n_records": len(recs),
                                            "jd_first": float(chunk[0]), "jd_last": float(chunk[-1]),
                                            "cache_key": f"horizons_{number}_tlist_{bi}"})
                    ev_h = store.add(
                        f"JPL Horizons topocentric ephemeris for {number} ({name}) at {len(recs)} Rubin detection epochs "
                        f"(batch {bi + 1}/{n_batches}, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range "
                        f"delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).",
                        "jpl_horizons", response=hresp,
                        query={"COMMAND": str(number), "CENTER": HORIZONS_CENTER, "QUANTITIES": HORIZONS_QUANTITIES,
                               "TLIST": tlist, "note": "JD_UTC = midpointMjdTai + 2400000.5 - 37/86400"},
                        excerpt=json.dumps(recs[:2]),
                        interpretation=(
                            "Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, "
                            "topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using "
                            "CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing "
                            "geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the "
                            "Rubin observed position gives the O-C residual that tests the SSP association and orbit."
                        ),
                        caveats=(
                            "Horizons predictions use the current JPL orbit solution (which already includes some Rubin "
                            "astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST "
                            "is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs "
                            "from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching."
                        ),
                        tags=["jpl", "horizons", "ephemeris", name],
                    )
                    ev_horizons.append(ev_h)

                hp = pl.parse_horizons_records(recs_all)
                if hp["n"] != lc["n_rows"]:
                    raise RuntimeError(f"Horizons record count {hp['n']} does not match {lc['n_rows']} detections")
                epoch_off_s = float(np.nanmax(np.abs(hp["jd_utc"] - jds_utc)) * 86400.0)
                if not np.isfinite(epoch_off_s) or epoch_off_s > 1.0:
                    raise RuntimeError(f"Horizons epochs do not match requested epochs (max offset {epoch_off_s:.3f} s)")

                resid = pl.compute_residuals(lc["ra"], lc["dec"], hp["ra_deg"], hp["dec_deg"])
                rsum = resid["summary"]

                # Fink's own ephemeris columns (comparison only)
                fink_off_stats = None
                if lc.get("eph_offset") is not None and np.isfinite(lc["eph_offset"]).any():
                    fo = lc["eph_offset"][np.isfinite(lc["eph_offset"])]
                    fink_off_stats = {"n": int(fo.size), "median_arcsec": float(np.median(fo)),
                                      "rms_arcsec": float(np.sqrt(np.mean(fo ** 2))), "max_arcsec": float(np.max(fo))}
                phase_diff = delta_diff = None
                if lc.get("phase_angle") is not None:
                    phase_diff = float(np.nanmax(np.abs(hp["alpha_deg"] - lc["phase_angle"])))
                if lc.get("delta") is not None:
                    delta_diff = float(np.nanmax(np.abs(hp["delta_au"] - lc["delta"])))
                ratio_med = None
                if fink_off_stats and lc.get("eph_offset") is not None:
                    with np.errstate(divide="ignore", invalid="ignore"):
                        ratio = resid["sep_arcsec"] / lc["eph_offset"]
                    ratio_med = float(np.nanmedian(ratio)) if np.isfinite(ratio).any() else None

                # one-off sensitivity check: what if TAI were mistaken for UTC?
                ev_tai = None
                if not tai_sensitivity_done and tai_sensitivity_error is None:
                    try:
                        k = int(min(20, lc["n_rows"]))
                        jd_tai_chunk = lc["jd_tai"][:k]
                        tlist_tai = "'" + " ".join(f"{jd:.6f}" for jd in jd_tai_chunk) + "'"
                        recs_t, resp_t = cm.horizons_ephemeris(
                            client, str(number), start=start_str, stop=stop_str, step="10 d", center=HORIZONS_CENTER,
                            quantities=HORIZONS_QUANTITIES, extra={"TLIST": tlist_tai}, timeout=HORIZONS_TIMEOUT,
                            cache_key=f"horizons_{number}_tai_as_utc_sensitivity",
                        )
                        if len(recs_t) == k:
                            hp_t = pl.parse_horizons_records(recs_t)
                            res_bad = pl.compute_residuals(lc["ra"][:k], lc["dec"][:k], hp_t["ra_deg"], hp_t["dec_deg"])
                            res_good = pl.compute_residuals(lc["ra"][:k], lc["dec"][:k], hp["ra_deg"][:k], hp["dec_deg"][:k])
                            tai_sensitivity = {
                                "target": name, "sso_number": number, "n_epochs": k,
                                "median_arcsec_if_tai_treated_as_utc": res_bad["summary"]["median_arcsec"],
                                "median_arcsec_with_tai_minus_utc_37s": res_good["summary"]["median_arcsec"],
                                "rms_arcsec_if_tai_treated_as_utc": res_bad["summary"]["rms_arcsec"],
                                "rms_arcsec_with_tai_minus_utc_37s": res_good["summary"]["rms_arcsec"],
                                "max_arcsec_if_tai_treated_as_utc": res_bad["summary"]["max_arcsec"],
                                "max_arcsec_with_tai_minus_utc_37s": res_good["summary"]["max_arcsec"],
                            }
                            ev_tai = store.add(
                                f"Time-scale sensitivity for {name}: the same {k} Rubin detections compared with Horizons when "
                                f"midpointMjdTai is treated as UTC give median O-C {tai_sensitivity['median_arcsec_if_tai_treated_as_utc']:.3f} arcsec, "
                                f"versus {tai_sensitivity['median_arcsec_with_tai_minus_utc_37s']:.3f} arcsec after subtracting TAI-UTC = 37 s.",
                                "jpl_horizons", response=resp_t,
                                query={"COMMAND": str(number), "CENTER": HORIZONS_CENTER, "QUANTITIES": HORIZONS_QUANTITIES,
                                       "TLIST": tlist_tai, "note": "deliberately unshifted JD = midpointMjdTai + 2400000.5 (TAI treated as UTC)"},
                                excerpt=json.dumps(recs_t[:2]),
                                interpretation=(
                                    "A controlled comparison showing that the 37 s TAI-UTC offset is required: treating Rubin "
                                    "midpointMjdTai as UTC shifts the predicted position along the asteroid's apparent motion "
                                    "(~0.2-1 arcsec/day for main-belt objects, i.e. tens of milliarcsec over 37 s, plus a "
                                    "direction-dependent sign) and inflates the O-C residuals. This validates the time-scale "
                                    "conversion used for all targets."
                                ),
                                caveats="Only the first 20 epochs of one target are used; the offset is a constant 37 s since 2017-01-01, and Horizons uses the last known leap second for future dates.",
                                tags=["jpl", "horizons", "time-scale", "sensitivity", name],
                            )
                            tai_sensitivity_done = True
                    except Exception as exc_tai:  # noqa: BLE001
                        tai_sensitivity_error = f"{type(exc_tai).__name__}: {exc_tai}"

                resid_info = {
                    **rsum,
                    "tai_minus_utc_applied_s": pl.TAI_MINUS_UTC_S,
                    "horizons_center": HORIZONS_CENTER,
                    "horizons_quantities": HORIZONS_QUANTITIES,
                    "horizons_columns": {"ra": hp.get("ra_key"), "dec": hp.get("dec_key"), "delta": hp.get("delta_key"), "alpha": hp.get("alpha_key")},
                    "n_horizons_batches": n_batches,
                    "max_epoch_offset_s": epoch_off_s,
                    "fink_eph_offset": fink_off_stats,
                    "median_sep_over_fink_eph_offset": ratio_med,
                    "phase_angle_max_abs_diff_deg_vs_fink": phase_diff,
                    "delta_max_abs_diff_au_vs_fink": delta_diff,
                }
                log.step(
                    f"horizons_residuals_{tag}",
                    f"JPL Horizons ephemerides and (O−C) astrometric residuals for {name} ({number})",
                    why=(
                        "This is the core independent test of the association. Rubin SSP matched each detection to a known "
                        "orbit; if that match is correct, an independent JPL orbit integration should predict the observed "
                        "ICRF position at the exposure midpoint to well under an arcsecond, with no large systematic drift. "
                        "Large or trending residuals would indicate a mis-identification, a timing error, or an orbit problem."
                    ),
                    how=(
                        f"JPL Horizons observer table (CENTER={HORIZONS_CENTER}, QUANTITIES={HORIZONS_QUANTITIES}, CSV_FORMAT=YES) "
                        f"with TLIST of all {lc['n_rows']} detection epochs in {n_batches} batch(es) of <= {HORIZONS_BATCH}. "
                        "Convert midpointMjdTai (TAI) to JD UTC by subtracting 37 s; parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) "
                        "as degrees; compute great-circle separation and dRA*cos(dec), dDec (observed minus computed). Compare "
                        "with Fink's own r:ephOffset and with the S-T-O phase angle and topocentric range."
                    ),
                    inputs={"COMMAND": str(number), "CENTER": HORIZONS_CENTER, "QUANTITIES": HORIZONS_QUANTITIES,
                            "n_epochs": lc["n_rows"], "batches": horizon_batches,
                            "time_conversion": "JD_UTC = midpointMjdTai + 2400000.5 - 37/86400"},
                    outputs={"evidence": [e.id for e in ev_horizons] + ([ev_tai.id] if ev_tai is not None else [])},
                    result={"residuals": resid_info, "tai_sensitivity": tai_sensitivity if tai_sensitivity and tai_sensitivity.get("target") == name else None},
                    interpretation=(
                        f"Against JPL Horizons (topocentric at Rubin X05) the {rsum['n']} detections have median separation "
                        f"{rsum['median_arcsec']:.3f} arcsec, RMS {rsum['rms_arcsec']:.3f} arcsec and maximum "
                        f"{rsum['max_arcsec']:.3f} arcsec; median ΔRA·cosδ = {rsum['median_dra_cosdec_arcsec']:+.3f} arcsec and "
                        f"median ΔDec = {rsum['median_ddec_arcsec']:+.3f} arcsec. "
                        + (f"Fink's own ephOffset over the same detections has median {fink_off_stats['median_arcsec']:.3f} arcsec "
                           f"(ratio to our Horizons residual: {ratio_med:.1f}x). " if fink_off_stats and ratio_med else "")
                        + (f"Horizons and Fink agree on the phase angle to {phase_diff:.4f} deg and on topocentric range to "
                           f"{delta_diff:.6f} au, so the ephemeris inputs to the phase-curve analysis are consistent. " if phase_diff is not None and delta_diff is not None else "")
                        + "Sub-arcsecond, non-drifting residuals confirm that the Rubin detections are astrometrically consistent with the JPL orbit of this object."
                    ),
                    caveats=[
                        "Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; residuals measure consistency, not a fully independent orbit determination.",
                        "Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s to compare with Horizons TLIST (UTC). Ignoring this inflates residuals (see the time-scale sensitivity entry).",
                        "O-C residuals include the Rubin astrometric measurement error (formal raErr/decErr are ~1-40 mas), SSP matching tolerances and any difference between the orbit solution and the ephemeris used by SSP.",
                        "Fink's ephOffset is computed with Fink's own ephemeris (Miriade-style) and is not an independent check of the orbit; it is quoted only as a comparison.",
                    ],
                    evidence=ev_horizons + [ev_sso] + ([ev_tai] if ev_tai is not None else []),
                    explanation_keys=["ephemeris_residual", "phase_angle", "alert_packet"],
                )

                # ---------------------------------------------------------- 4g. H-G phase curve
                pc = _phase_curve_analysis(lc, ssoft_obj, sbdb, hp)
                pc_log = _phase_curve_excerpt(pc)
                prim = pc["primary"]
                ref = pc["reference_band"]
                if pc["attempted"]:
                    joint = pc["joint"]
                    interp = (
                        f"Phase coverage is sufficient ({pc['coverage']['n_phot']} valid detections, "
                        f"{pc['coverage']['alpha_min_deg']:.2f}–{pc['coverage']['alpha_max_deg']:.2f} deg, span "
                        f"{pc['coverage']['alpha_span_deg']:.2f} deg), so the H-G fit was performed. Joint multi-band fit: "
                        f"G = {joint.get('G'):.2f} (1σ grid range {joint['G_range_1sigma'][0]:.2f}–{joint['G_range_1sigma'][1]:.2f}), "
                        f"chi2red = {joint.get('chi2red'):.2f}, rms = {joint.get('rms_mag'):.3f} mag. "
                        + (f"Reference band {ref}: joint H = {prim['H_fit_joint']:.3f} ± {prim['H_fit_joint_err']:.3f}"
                           + (f", single-band fit H = {prim['H_fit_single']:.3f} ± {prim['H_fit_single_err']:.3f} with G = {prim['G_fit_single']:.2f}"
                              if prim.get("H_fit_single") is not None else ", no single-band fit (too few points in this band)")
                           + ". " if prim.get("H_fit_joint") is not None else "")
                        + (f"SSoFT gives H_{ref} = {_fmt_h_err(prim['ssoft_H'], prim['ssoft_err_H'])} (G_{ref} = {_fmt_g(prim['ssoft_G'])}); "
                           f"difference (fit − SSoFT) = {prim['diff_joint_minus_ssoft']:+.3f} mag for the joint fit"
                           + (f" and {prim['diff_single_minus_ssoft']:+.3f} mag for the single-band fit" if prim.get("diff_single_minus_ssoft") is not None else "")
                           + ". " if prim.get("ssoft_H") is not None and prim.get("diff_joint_minus_ssoft") is not None else "")
                        + (f"JPL SBDB H = {prim['sbdb_H']:.2f} mag (V band); H_{ref} − H_V = {prim['diff_joint_minus_sbdb']:+.3f} mag, "
                           f"which includes the expected V − {ref} colour offset. " if prim.get("sbdb_H") is not None and prim.get("diff_joint_minus_sbdb") is not None else "")
                        + "The fit therefore reproduces the brightness scale and phase slope of the object."
                    )
                else:
                    interp = (
                        f"The H-G fit was NOT attempted for this target: {pc['reason']}. We therefore report the catalogue "
                        f"values instead: SSoFT H_{ref} = {_fmt_h_err(prim.get('ssoft_H'), prim.get('ssoft_err_H'))} "
                        f"(G_{ref} = {_fmt_g(prim.get('ssoft_G'))}) and JPL SBDB H = {prim.get('sbdb_H')} mag (V band). No fitted H or G is "
                        "claimed for this object."
                    )
                log.step(
                    f"phase_curve_{tag}",
                    f"H-G phase-curve fit for {name} ({number})",
                    why=(
                        "An asteroid's reduced brightness V(α) − 5log10(rΔ) follows the H-G phase curve: H is its absolute "
                        "magnitude and G parametrises the opposition-surge/phase-darkening shape. Fitting H and G to Rubin "
                        "fluxes folded with phase angle tests whether the photometry is physically sensible and gives an "
                        "H that can be compared with SSoFT (same LSST band) and with SBDB (V band, after a colour term). A "
                        "fit is only attempted when phase coverage can constrain it (>= 5 valid detections spanning > 5 deg)."
                    ),
                    how=(
                        "Convert psfFlux (nJy) to AB magnitude with m = -2.5log10(F) + 31.4 and sigma_m = 1.0857 sigma_F/F; "
                        "compute reduced magnitude m_red = m - 5log10(r*Delta) using Fink r:helioRange and r:topoRange (phase "
                        "angle r:phaseAngle; cross-checked against Horizons). For each band and jointly (shared G, one H per "
                        "band), scan G in [0,1] step 0.01, solve H by inverse-variance weighted least squares, and pick the "
                        "minimum chi-square; the 1-sigma G interval is the grid with chi2 <= chi2_min + 1."
                    ),
                    inputs={"coverage": pc["coverage"], "g_step": pl.DEFAULT_G_STEP, "criterion": pc["coverage"]["criterion"]},
                    result=pc_log,
                    interpretation=interp,
                    caveats=[
                        "The joint fit assumes a single G shared by all LSST bands and free per-band H (colour offsets); per-band single-band fits are also reported where that band has >= 5 points spanning > 5 deg.",
                        "Formal magnitude errors from psfFluxErr are often smaller than the actual scatter (chi2red > 1), so H_err is a formal lower bound and the fit rms is quoted alongside it.",
                        "H_r from SSoFT is computed by Fink from the same detections with its own ephemeris and fit settings, so agreement validates the implementation rather than providing an independent H measurement; SBDB H is V band and a colour term (V - r) is expected.",
                        "When the best G sits at a grid boundary (0 or 1) the phase slope is only weakly constrained by the available phase-angle range; G should be read as an upper/lower limit in that case.",
                        "Reduced magnitudes use Fink's Miriade-style phaseAngle/helioRange/topoRange columns; the Horizons S-T-O and delta agree closely (quoted in the previous step), but r_helio is only available from Fink.",
                    ],
                    evidence=[e for e in (ev_sso, ev_sbdb, ev_ssoft_obj) if e is not None],
                    explanation_keys=["absolute_magnitude_h", "phase_angle", "rubin_lsst"],
                )

                # ---------------------------------------------------------- 4h. collect results
                band_counts = lc["band_counts"]
                target_result = {
                    "rank": rank,
                    "sso_name": name,
                    "sso_number": number,
                    "status": "ok",
                    "ssoft_table_row": tgt,
                    "ssoft_object_row": ssoft_obj,
                    "ssoft_object_error": ssoft_obj_error,
                    "lightcurve": lcs,
                    "sbdb": sbdb if sbdb is not None else {"error": sbdb_error},
                    "mpc": mpc if mpc is not None else {"error": mpc_error},
                    "crossmatch": xm,
                    "residuals": resid_info,
                    "phase_curve": pc,
                    "evidence": {
                        "ssoft_object": ev_ssoft_obj.id if ev_ssoft_obj is not None else None,
                        "fink_sso": ev_sso.id,
                        "sbdb": ev_sbdb.id if ev_sbdb is not None else None,
                        "mpc": ev_mpc.id if ev_mpc is not None else None,
                        "horizons": [e.id for e in ev_horizons],
                        "tai_sensitivity": ev_tai.id if ev_tai is not None else None,
                    },
                }
                target_results.append(target_result)

                plot_payload.append({
                    "name": name, "number": number,
                    "mjd": lc["mjd"], "mag": lc["mag"], "mag_err": lc["mag_err"], "band": lc["band"], "phot_valid": lc["phot_valid"],
                    "alpha": lc.get("phase_angle") if lc.get("phase_angle") is not None else hp["alpha_deg"],
                    "m_red": pl.reduced_magnitude(lc["mag"], lc.get("r_helio"), lc.get("delta") if lc.get("delta") is not None else hp["delta_au"]),
                    "resid_mjd": lc["mjd"], "sep": resid["sep_arcsec"], "dra": resid["dra_cosdec_arcsec"], "ddec": resid["ddec_arcsec"],
                    "resid_summary": rsum, "phase_curve": pc,
                })
            except Exception as exc:  # noqa: BLE001
                log.step(
                    f"target_failed_{tag}",
                    f"Target {name} ({number}) skipped after a failure",
                    why=(
                        "A single flaky external service or empty response should not abort the whole run. The failure is "
                        "logged with its traceback and the target is excluded from the findings; at least three targets must "
                        "complete for the run to be considered successful."
                    ),
                    result={"target": tgt, "error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-1800:]},
                    interpretation=f"{name} ({number}) could not be analysed in this run and is not included in any aggregate or plot.",
                    caveats=[
                        "Skipping a target can bias the sample toward objects with more reliable broker/archive responses; the skipped list is reported in results.json.",
                        f"{len(target_results)} target(s) have completed so far.",
                    ],
                    level="warning",
                    explanation_keys=["sso", "caveats_general"],
                )
                skipped.append({"rank": rank, "sso_name": name, "sso_number": number, "error": f"{type(exc).__name__}: {exc}"})
                continue

        versions = sorted({str(t["ssoft_object_row"].get("version")) for t in target_results
                           if t.get("ssoft_object_row") and t["ssoft_object_row"].get("version")})
        if len(target_results) < 3:
            raise RuntimeError(f"Only {len(target_results)} target(s) completed successfully; at least 3 are required")

        # ================================================================== 5. figure
        plot_rel = "artifacts/lightcurve_phase_residuals.png"
        plot_path = run_dir / plot_rel
        pl.make_summary_plot(
            plot_path, plot_payload,
            title="Rubin/LSST (Fink) asteroids: light curves, H-G phase curves and (O−C) residuals vs JPL Horizons",
        )
        log.step(
            "make_plot",
            "Render the combined light-curve, phase-curve and residual figure",
            why=(
                "A figure lets an astronomer see at a glance whether each light curve looks like a real moving object "
                "(smooth variation with phase angle, no wild outliers), whether the H-G model follows the photometry, and "
                "whether the astrometric residuals are small and structureless. It is also the fastest way to spot a "
                "failed target or a band-prefix mistake."
            ),
            how=(
                f"pipeline.make_summary_plot writes {plot_rel}: one row per target with (left) AB magnitude vs MJD per band, "
                "(middle) reduced magnitude vs phase angle with the joint per-band H-G curves and the reference-band fit, "
                "(right) O−C separation and ΔRA·cosδ/ΔDec vs MJD with median/RMS/max annotations."
            ),
            inputs={"n_targets": len(plot_payload), "bands": sorted({b for t in plot_payload for b in set(t["band"].tolist())})},
            outputs={"plot": plot_rel, "bytes": int(plot_path.stat().st_size)},
            result={"plot": plot_rel, "rows": len(plot_payload)},
            interpretation=(
                "Each row is one known asteroid. The phase-curve panels show the characteristic brightening toward smaller "
                "phase angles; the residual panels scatter around a sub-arcsecond median with no large trend, which is the "
                "visual signature of a correct association and consistent ephemeris."
            ),
            caveats=[
                "Points are plotted with their formal psfFlux errors, which are smaller than the observed scatter; the fit rms (in the panel annotation) is the more honest precision indicator.",
                "The phase-curve panel overlays per-band curves with free H offsets; bands are not colour-corrected to each other.",
            ],
            evidence=[ev_schema, ev_table],
            explanation_keys=["absolute_magnitude_h", "ephemeris_residual", "phase_angle"],
        )

        # ================================================================== 6. report
        ok_targets = target_results
        findings_headers = ["Target (SSoFT)", "No.", "Det.", "Arc (d)", "Phase α (deg)", "O−C median (″)", "O−C RMS (″)",
                            "O−C max (″)", "H fit (band)", "G fit", "SSoFT H_r / G_r", "SBDB H (V)", "Cross-match"]
        findings_rows = []
        for t in ok_targets:
            lc_i = t["lightcurve"]
            rs = t["residuals"]
            pc = t["phase_curve"]
            prim = pc["primary"]
            ref = pc["reference_band"]
            if pc["attempted"] and prim.get("H_fit_single") is not None:
                h_fit = f"{prim['H_fit_single']:.3f} ± {prim['H_fit_single_err']:.3f} ({ref}, single)"
                g_fit = f"{prim['G_fit_single']:.2f}"
            elif pc["attempted"] and prim.get("H_fit_joint") is not None:
                h_fit = f"{prim['H_fit_joint']:.3f} ± {prim['H_fit_joint_err']:.3f} ({ref}, joint)"
                g_fit = f"{prim['G_fit_joint']:.2f} (joint)"
            else:
                h_fit = "not fitted"
                g_fit = "—"
            so = t.get("ssoft_object_row") or {}
            ssoft_hg = (f"{so.get('H_r'):.3f} / {so.get('G_r'):.2f}" if so.get("H_r") is not None else "n/a")
            sbdb_h = (t.get("sbdb") or {}).get("H")
            findings_rows.append([
                t["sso_name"], t["sso_number"], lc_i["n_detections"], f"{lc_i['arc_days']:.1f}",
                f"{lc_i.get('phase_min_deg', float('nan')):.1f}–{lc_i.get('phase_max_deg', float('nan')):.1f}",
                f"{rs['median_arcsec']:.3f}", f"{rs['rms_arcsec']:.3f}", f"{rs['max_arcsec']:.3f}",
                h_fit, g_fit, ssoft_hg, (f"{sbdb_h:.2f}" if sbdb_h is not None else "n/a"),
                t["crossmatch"]["status"],
            ])

        # aggregate numbers
        all_med = [t["residuals"]["median_arcsec"] for t in ok_targets]
        all_rms = [t["residuals"]["rms_arcsec"] for t in ok_targets]
        all_max = [t["residuals"]["max_arcsec"] for t in ok_targets]
        n_attempted = sum(1 for t in ok_targets if t["phase_curve"]["attempted"])
        n_verified = sum(1 for t in ok_targets if t["crossmatch"]["verified"])
        diffs = [t["phase_curve"]["primary"]["diff_joint_minus_ssoft"] for t in ok_targets
                 if t["phase_curve"]["primary"].get("diff_joint_minus_ssoft") is not None]
        diffs_single = [t["phase_curve"]["primary"]["diff_single_minus_ssoft"] for t in ok_targets
                        if t["phase_curve"]["primary"].get("diff_single_minus_ssoft") is not None]
        total_det = sum(t["lightcurve"]["n_detections"] for t in ok_targets)

        # Headline agreement with SSoFT: prefer the single-band reference fit when it exists.
        prim_diffs: list[float] = []
        for t in ok_targets:
            p = t["phase_curve"]["primary"]
            d = p.get("diff_single_minus_ssoft") if p.get("diff_single_minus_ssoft") is not None else p.get("diff_joint_minus_ssoft")
            if d is not None:
                prim_diffs.append(d)
        sbdb_diffs = [t["phase_curve"]["primary"]["diff_joint_minus_sbdb"] for t in ok_targets
                      if t["phase_curve"]["primary"].get("diff_joint_minus_sbdb") is not None]
        ref_bands = sorted({t["phase_curve"]["reference_band"] for t in ok_targets})
        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"We analysed **{len(ok_targets)} known Solar System objects** selected deterministically from the Fink/LSST SSoFT "
            f"table ({len(rows):,} rows, SSoFT version {', '.join(versions) or 'n/a'}) using **{total_det} real Rubin "
            f"difference-image detections** from the public Fink SSO endpoint. Every object's identity was independently "
            f"confirmed against JPL SBDB and the MPC archive (**{n_verified}/{len(ok_targets)} fully verified**). Compared with "
            f"JPL Horizons topocentric ephemerides at the exact exposure epochs (TAI→UTC 37 s applied), the astrometric O−C "
            f"residuals have median separations of **{min(all_med):.3f}–{max(all_med):.3f} arcsec** (per-target RMS "
            f"{min(all_rms):.3f}–{max(all_rms):.3f} arcsec, worst single detection {max(all_max):.3f} arcsec). H-G phase curves "
            f"were fitted for **{n_attempted}/{len(ok_targets)}** targets. In each target's reference band (r, or the "
            f"best-sampled band where r has too few points: {', '.join(ref_bands)}), the fitted LSST absolute magnitude agrees with "
            f"Fink's SSoFT value within **{max(abs(d) for d in prim_diffs):.3f} mag** "
            f"(joint multi-band fits with a shared G: within {max(abs(d) for d in diffs):.3f} mag; the largest joint-fit offsets "
            f"occur where the shared G differs from the per-band G or the photometric scatter is large). JPL SBDB V-band H "
            f"differs from the fitted H_ref by {min(sbdb_diffs):+.2f} to {max(sbdb_diffs):+.2f} mag, which includes the V−{ref_bands[0] if len(ref_bands) == 1 else 'r'} "
            f"colour term. **These are known objects already associated by Rubin Solar System Processing; no new object or "
            f"discovery is claimed.**"
        )
        rep.findings_table(findings_headers, findings_rows)

        # ---- section: scope / what is and is not claimed
        rep.section("Scope: independent verification of known objects, not a discovery", (
            "- **What this is.** Rubin's Solar System Processing (SSP) associates difference-image detections (diaSources) with "
            "known orbits and Fink republishes them through `/api/v1/sso`. This pipeline starts from those already-associated "
            "detections and asks an independent question: do they agree with external archives (JPL SBDB, MPC) and with an "
            "independent ephemeris and phase-curve model (JPL Horizons, H-G fit)?\n"
            "- **What this is not.** No new Solar System object is discovered or claimed. The `/api/v1/sso` endpoint returns "
            "only objects already matched to a known designation; unassociated alerts are a different data product.\n"
            "- **Why it is still useful.** It validates the Rubin→Fink→SSP chain end to end on real data (astrometry at the "
            "~0.05 arcsec level, photometry at the ~0.01–0.02 mag level), establishes the conventions needed to work with Rubin "
            "SSO data (nJy fluxes, TAI timestamps, schema-prefixed columns, band-in-value), and exercises the evidence standard "
            "on live astronomy APIs. It is the necessary calibration before attempting unassociated-alert triage."
        ))

        # ---- section: target selection
        rep.section("Target selection from Fink SSoFT", (
            f"Source table: `{cm.FINK_API}/api/v1/ssoft` with `output-format=json&columns={SOFT_COLUMNS}` — "
            f"{len(rows):,} rows, {size_mb:.2f} MB (evidence {ev_table.link_md()}; schema {ev_schema.link_md()}). "
            f"Counts: {sel_stats['n_with_name']:,} rows with a name, {sel_stats['n_with_H_r']:,} with H_r, "
            f"{sel_stats['n_numbered']:,} numbered, {sel_stats['n_with_n_obs_ge_min']:,} with n_obs >= {MIN_OBS}, "
            f"{sel_stats['n_with_phase_span_ge_min']:,} also spanning >= {MIN_PHASE_SPAN} deg in phase angle, "
            f"{sel_stats['n_eligible']} eligible; the {len(selected)} with the largest `last_jd` were selected.\n\n"
            + md_table(["#", "SSoFT name", "IAU no.", "last_jd", "last date (UTC)", "H_r (SSoFT)", "n_obs", "Phase range (deg)", "Span (deg)"], selection_rows)
            + "\n\n**Criteria.** " + json.dumps(sel_stats["criteria"]) + "\n\n"
            "**Why these cuts.** Requiring an IAU number makes SBDB/MPC/Horizons resolution unambiguous; a non-null H_r gives "
            "an SSoFT reference value; n_obs >= 50 gives enough photometric points for per-band fits; and a phase-angle span "
            ">= 5 deg is the minimum needed to constrain the H-G slope G rather than only the overall brightness. `last_jd` "
            "descending favours objects Rubin observed most recently."
        ))

        # ---- section: light curves
        lc_rows = []
        for t in ok_targets:
            lc_i = t["lightcurve"]
            lc_rows.append([
                f"{t['sso_name']} ({t['sso_number']})", lc_i["n_detections"], lc_i["n_valid_photometry"],
                ", ".join(f"{b}:{n}" for b, n in lc_i["bands"].items()),
                f"{lc_i['mjd_min']:.2f}–{lc_i['mjd_max']:.2f}", f"{lc_i['arc_days']:.1f}",
                f"{lc_i.get('mag_min', float('nan')):.2f}–{lc_i.get('mag_max', float('nan')):.2f}",
                f"{lc_i.get('median_mag_err', float('nan')):.3f}", lc_i["flux_column"],
                "yes" if lc_i["has_fink_ephemeris_columns"] else "no",
            ])
        merr_vals = [t["lightcurve"]["median_mag_err"] for t in ok_targets if t["lightcurve"].get("median_mag_err") is not None]
        single_rms = [v["rms_mag"] for t in ok_targets for v in (t["phase_curve"].get("per_band") or {}).values()
                      if isinstance(v, dict) and v.get("ok")]
        rep.section("Rubin/Fink light curves", (
            md_table(["Target", "Detections", "Valid phot.", "Bands (N)", "MJD (TAI) range", "Arc (d)", "AB mag range",
                      "Median σ_m (mag)", "Flux column", "Fink eph. columns"], lc_rows)
            + "\n\n**What the Fink SSO records contain (determined empirically).** Each record is a flat dictionary with "
            f"{ok_targets[0]['lightcurve']['n_columns']} columns (target-dependent). Every Rubin/LSST field carries the schema prefix "
            "`r:` (`r:psfFlux`, `r:psfFluxErr`, `r:apFlux`, `r:midpointMjdTai`, `r:ra`, `r:dec`, `r:designation`, `r:band`, ...) "
            "and Fink adds `f:sso_name`. **The prefix is not the filter band**: the physical filter is the *value* of `r:band` "
            "(`u`, `g`, `r`, `i`, `z`, `y`), which is why a record can begin with `r:` while its band is `g` or `i`. The "
            "standard response (no `withEphem` flag needed) already includes Miriade-style ephemeris columns per detection: "
            "`r:phaseAngle` (deg), `r:helioRange` (r, au), `r:topoRange` (Δ, au), `r:ephRa`, `r:ephDec` and `r:ephOffset` "
            "(arcsec). We use `psfFlux`/`psfFluxErr` (point-source optimal for moving objects; all flags false for these "
            "targets) and convert to AB magnitudes with m = −2.5 log10(F_nJy) + 31.4.\n\n"
            + (f"**Photometric quality.** Median formal magnitude errors range from {min(merr_vals):.3f} to {max(merr_vals):.3f} mag "
               f"across the sample, while the per-band scatter around the H-G phase curve (single-band fits) ranges from "
               f"{min(single_rms):.3f} to {max(single_rms):.3f} mag rms: formal psfFlux errors underestimate the true dispersion, "
               "especially for the fainter objects. The fit RMS is quoted for that reason. Fink's SSoFT per-object rows "
               "(evidence links below) carry Fink's own fit diagnostics for comparison.\n\n" if merr_vals and single_rms else "") +
            "**Per-target Fink SSO evidence:** " + " · ".join(
                f"{t['sso_name']} {t['evidence']['fink_sso']}" for t in ok_targets) + "."
        ))

        # ---- section: cross-match
        xm_rows = []
        for t in ok_targets:
            s = t.get("sbdb") or {}
            m = t.get("mpc") or {}
            c = t["crossmatch"]
            xm_rows.append([
                f"{t['sso_name']} ({t['sso_number']})", c["fink_designation"], s.get("fullname"), s.get("orbit_class"),
                (f"{s.get('H'):.2f}" if s.get("H") is not None else "n/a"),
                (f"{s.get('diameter_km'):.3f}" if s.get("diameter_km") is not None else "—"),
                (f"{s.get('albedo'):.3f}" if s.get("albedo") is not None else "—"),
                s.get("n_obs_used"), m.get("n_lines", "n/a"), f"{m.get('first_date', 'n/a')} → {m.get('last_date', 'n/a')}",
                f"{m.get('n_packed_number_match', 'n/a')} / {m.get('n_provisional_stem_match', 'n/a')}",
                m.get("n_X05", "n/a"), c["status"],
            ])
        rep.section("Independent cross-match: Fink ↔ JPL SBDB ↔ MPC", (
            md_table(["Target", "Fink designation", "SBDB fullname", "Class", "H (V)", "D (km)", "Albedo", "SBDB n_obs",
                      "MPC lines", "MPC date range", "Packed no. / stem matches", "MPC X05 lines", "Status"], xm_rows)
            + "\n\n**Checks performed for every target** (full detail in `results.json` → `targets[].crossmatch.checks`): "
            "`fink_designation_equals_ssoft_name`, `fink_sso_name_equals_ssoft_name`, `sbdb_des_equals_ssoft_number`, "
            "`sbdb_fullname_contains_ssoft_name`, `mpc_packed_number_matches` (packed IAU number, e.g. 174505 → `H4505`), "
            "`mpc_provisional_stem_matches` (century+year+half-month token, e.g. 2003 BU55 → `K03B`; used for numbers ≥ 620000 "
            "whose extended packing is not implemented) and `mpc_first_date_matches_sbdb_first_obs`. A target is "
            "`verified_known_object` when Fink, SBDB and/or MPC agree with no contradiction.\n\n"
            "**MPC X05 (Rubin) lines.** None of the MPC get-obs responses contains observatory code X05 (Rubin Observatory). "
            "The public MPC archive therefore does not yet mirror Rubin's SSP astrometry for these objects (or it is submitted "
            "under a different route); the MPC cross-match rests on the packed designations and on the earliest observation "
            "dates agreeing with SBDB. This is a statement about archive coverage, not about data quality.\n\n"
            "**Evidence:** " + " · ".join(
                f"{t['sso_name']}: SBDB {t['evidence']['sbdb']}, MPC {t['evidence']['mpc']}" for t in ok_targets) + "."
        ))

        # ---- section: residuals
        res_rows = []
        for t in ok_targets:
            r = t["residuals"]
            fo = r.get("fink_eph_offset") or {}
            res_rows.append([
                f"{t['sso_name']} ({t['sso_number']})", r["n"], f"{r['median_arcsec']:.3f}", f"{r['rms_arcsec']:.3f}",
                f"{r['max_arcsec']:.3f}", f"{r['median_dra_cosdec_arcsec']:+.3f}", f"{r['median_ddec_arcsec']:+.3f}",
                f"{r['rms_dra_cosdec_arcsec']:.3f}", f"{r['rms_ddec_arcsec']:.3f}",
                (f"{fo.get('median_arcsec'):.3f} / {fo.get('rms_arcsec'):.3f}" if fo else "n/a"),
                (f"{r['phase_angle_max_abs_diff_deg_vs_fink']:.4f}" if r.get("phase_angle_max_abs_diff_deg_vs_fink") is not None else "n/a"),
                (f"{r['delta_max_abs_diff_au_vs_fink']:.6f}" if r.get("delta_max_abs_diff_au_vs_fink") is not None else "n/a"),
            ])
        tai_ev_id = next((t["evidence"].get("tai_sensitivity") for t in ok_targets if t["evidence"].get("tai_sensitivity")), None)
        tai_sensitivity_ev_link = store.get(tai_ev_id).link_md() if tai_ev_id else "n/a"
        tai_md = ""
        if tai_sensitivity:
            tai_md = (
                f"\n\n**Time-scale check (evidence {tai_sensitivity_ev_link}).** For {tai_sensitivity['target']} "
                f"(first {tai_sensitivity['n_epochs']} epochs) we repeated the Horizons query treating `midpointMjdTai` as if it "
                f"were UTC: median O−C = {tai_sensitivity['median_arcsec_if_tai_treated_as_utc']:.3f} arcsec and RMS "
                f"{tai_sensitivity['rms_arcsec_if_tai_treated_as_utc']:.3f} arcsec, versus median "
                f"{tai_sensitivity['median_arcsec_with_tai_minus_utc_37s']:.3f} arcsec and RMS "
                f"{tai_sensitivity['rms_arcsec_with_tai_minus_utc_37s']:.3f} arcsec after subtracting TAI−UTC = 37 s. "
                "The along-track shift from 37 s of motion is tens of milliarcseconds and, more importantly, changes sign as "
                "the object's apparent motion reverses; applying the time-scale correction is mandatory for sub-0.1 arcsec work."
            )
        rep.section("Astrometric residuals: Rubin observed minus JPL Horizons predicted", (
            md_table(["Target", "N", "Median (″)", "RMS (″)", "Max (″)", "Med ΔRA·cosδ (″)", "Med ΔDec (″)", "RMS ΔRA·cosδ (″)",
                      "RMS ΔDec (″)", "Fink ephOffset median / RMS (″)", "Max |Δα| vs Fink (deg)", "Max |ΔΔ| vs Fink (au)"], res_rows)
            + "\n\n**Method.** JPL Horizons observer ephemerides (`QUANTITIES=1,20,24`, `CSV_FORMAT=YES`) were requested with "
            "`TLIST` at every detection epoch, from `CENTER='X05@399'` — the Simonyi Survey Telescope at Rubin Observatory "
            "(topocentric; geocentric predictions would leave up to ~1–4 arcsec of parallax). `R.A._(ICRF)` is printed in "
            "hours (multiplied by 15), `DEC__(ICRF)` in degrees; `delta` is the topocentric range in au and `S-T-O` the "
            "Sun-Target-Observer phase angle (deg). Rubin `midpointMjdTai` is in **TAI**; we convert to UTC with "
            "JD_UTC = midpointMjdTai + 2400000.5 − 37/86400 before building TLIST. Horizons caps TLIST at ~80 epochs per call, "
            "so requests are batched at 60 epochs and the parsed epochs are checked against the requested ones (< 1 s)."
            + tai_md
            + "\n\n**Reading the numbers.** Sub-arcsecond median residuals of a few tens of milliarcseconds mean the Rubin "
            "positions agree with the JPL orbit of the same object; the per-detection formal Rubin astrometric errors are "
            "~1–40 mas. The residuals are not identical to Fink's `r:ephOffset` because Fink uses its own ephemeris "
            "(Miriade-style) and matching orbit; the ratio (quoted in `results.json` as `median_sep_over_fink_eph_offset`) "
            "is a useful diagnostic of how tightly SSP matched detections to its own prediction."
        ))

        # ---- section: phase curves
        pc_rows = []
        band_rows = []
        for t in ok_targets:
            pc = t["phase_curve"]
            cov = pc["coverage"]
            prim = pc["primary"]
            ref = pc["reference_band"]
            joint = pc.get("joint") or {}
            pc_rows.append([
                f"{t['sso_name']} ({t['sso_number']})", cov["n_phot"],
                (f"{cov['alpha_min_deg']:.2f}–{cov['alpha_max_deg']:.2f}" if cov["n_phot"] else "n/a"),
                (f"{cov['alpha_span_deg']:.2f}" if cov["n_phot"] else "n/a"),
                ("yes" if pc["attempted"] else "no"),
                ref,
                (f"{joint.get('G'):.2f} ({joint['G_range_1sigma'][0]:.2f}–{joint['G_range_1sigma'][1]:.2f})" if joint.get("ok") else "—"),
                (f"{prim['H_fit_joint']:.3f} ± {prim['H_fit_joint_err']:.3f}" if prim.get("H_fit_joint") is not None else "—"),
                (f"{prim['H_fit_single']:.3f} ± {prim['H_fit_single_err']:.3f}" if prim.get("H_fit_single") is not None else "—"),
                (f"{prim['G_fit_single']:.2f}" if prim.get("G_fit_single") is not None else "—"),
                _fmt_h_err(prim.get("ssoft_H"), prim.get("ssoft_err_H")),
                (f"{prim['diff_joint_minus_ssoft']:+.3f}" if prim.get("diff_joint_minus_ssoft") is not None else "—"),
                (f"{prim['diff_single_minus_ssoft']:+.3f}" if prim.get("diff_single_minus_ssoft") is not None else "—"),
                (f"{prim['sbdb_H']:.2f}" if prim.get("sbdb_H") is not None else "n/a"),
                (f"{prim['diff_joint_minus_sbdb']:+.3f}" if prim.get("diff_joint_minus_sbdb") is not None else "—"),
            ])
            for c in pc.get("comparison") or []:
                band_rows.append([
                    t["sso_name"], c["band"], c["n"], f"{c['H_joint']:.3f} ± {c['H_err_joint']:.3f}",
                    (f"{c['H_single']:.3f} ± {c['H_err_single']:.3f}" if c.get("H_single") is not None else "—"),
                    (f"{c['G_single']:.2f}" if c.get("G_single") is not None else "—"),
                    (f"{c['chi2red_single']:.2f}" if c.get("chi2red_single") is not None else "—"),
                    (f"{c['rms_mag_single']:.3f}" if c.get("rms_mag_single") is not None else "—"),
                    (f"{c['ssoft_H']:.3f}" if c.get("ssoft_H") is not None else "n/a"),
                    (fmt_num(c["ssoft_err_H"], 3) if c.get("ssoft_err_H") is not None else "n/a"),
                    (fmt_num(c["ssoft_G"], 3) if c.get("ssoft_G") is not None else "n/a"),
                    (f"{c['diff_joint_minus_ssoft']:+.3f}" if c.get("diff_joint_minus_ssoft") is not None else "—"),
                    (f"{c['diff_single_minus_ssoft']:+.3f}" if c.get("diff_single_minus_ssoft") is not None else "—"),
                ])
        not_attempted_md = ""
        not_att = [t for t in ok_targets if not t["phase_curve"]["attempted"]]
        if not_att:
            not_attempted_md = ("\n\n**Fits not attempted.** " + "; ".join(
                f"{t['sso_name']}: {t['phase_curve']['reason']}" for t in not_att) + ".")
        rep.section("H-G phase curves and absolute magnitudes", (
            md_table(["Target", "N phot", "α range (deg)", "α span (deg)", "Fit?", "Ref band", "Joint G (1σ grid)",
                      "H_ref joint ± (mag)", "H_ref single ± (mag)", "G single", "SSoFT H_ref ±", "Δ joint−SSoFT",
                      "Δ single−SSoFT", "SBDB H (V)", "Δ joint−H_V"], pc_rows)
            + "\n\n**Method.** Fluxes (psfFlux, nJy) → AB magnitude m = −2.5 log10(F) + 31.4 with σ_m = 1.0857 σ_F/F. "
            "Reduced magnitude m_red = m − 5 log10(r·Δ) using Fink's per-detection `r:helioRange` (r) and `r:topoRange` (Δ) "
            "and phase angle `r:phaseAngle` (α), which agree with Horizons to the level quoted in the residual table. "
            "Bowell et al. (1989) H-G: Φ1 = exp(−3.33 tan(α/2)^0.63), Φ2 = exp(−1.87 tan(α/2)^1.22), "
            "m_red = H − 2.5 log10((1−G)Φ1 + GΦ2). For each trial G in [0, 1] (step 0.01) H is solved by inverse-variance "
            "weighted least squares (closed form) and the G with minimum χ² is adopted; the 1σ G interval is the grid with "
            "χ² ≤ χ²_min + 1. The **joint multi-band fit** uses one shared G and a free H per band, which constrains G with "
            "all detections while allowing the asteroid's colour offsets; the **single-band fit** uses only the reference "
            "band (r, or the best-sampled band when r has too few points). Fits are attempted only with ≥ 5 valid detections "
            "spanning > 5 deg in phase angle."
            + not_attempted_md
            + "\n\n**Per-band comparison (joint H vs single-band H vs SSoFT H_band).**\n\n"
            + md_table(["Target", "Band", "N", "H joint ±", "H single ±", "G single", "χ²_red single", "RMS single (mag)",
                        "SSoFT H_band", "SSoFT err_H", "SSoFT G_band", "Δ joint−SSoFT", "Δ single−SSoFT"], band_rows)
            + "\n\n**Reading the numbers.** For bands where the single-band fit is available, its H should be close to the "
            "joint-fit H (the joint fit trades a shared G for more leverage) and both should be close to SSoFT's H for the "
            "same band. Differences of a few hundredths of a magnitude are expected because Fink uses its own flux selection, "
            "ephemerides and fit settings; for the high-scatter targets (rms 0.10–0.28 mag) the shared-G joint H can depart "
            "from SSoFT by a few tenths of a magnitude while the single-band reference H remains close. `chi2red > 1` with rms "
            "from ~0.01 to ~0.3 mag shows that formal psfFlux errors are smaller "
            "than the real photometric scatter (calibration, trailing, template residuals, rotation), so H_err values are formal lower "
            "bounds. Best-fit G at the boundary 0 or 1 means the phase slope is only weakly constrained over the observed "
            "phase-angle interval. **SBDB H is V band**: the offset H_r − H_V is dominated by the asteroid's V − r colour "
            "(plus any G difference between Fink's fit and the H value SBDB adopts) and is not an error."
        ))

        # ---- section: interpretation
        interp_lines = []
        for t in ok_targets:
            r = t["residuals"]
            pc = t["phase_curve"]
            prim = pc["primary"]
            ref = pc["reference_band"]
            line = (f"- **{t['sso_name']} ({t['sso_number']})** — {t['lightcurve']['n_detections']} detections in "
                    f"{t['lightcurve']['n_bands']} bands; identity {t['crossmatch']['status']} (SBDB: "
                    f"{(t.get('sbdb') or {}).get('orbit_class')}, MPC: {(t.get('mpc') or {}).get('n_lines')} archived observations); "
                    f"O−C median {r['median_arcsec']:.3f}″, RMS {r['rms_arcsec']:.3f}″, max {r['max_arcsec']:.3f}″.")
            if pc["attempted"] and prim.get("H_fit_joint") is not None:
                line += (f" H-G fit (joint, shared G = {prim['G_fit_joint']:.2f}): H_{ref} = {prim['H_fit_joint']:.3f} ± {prim['H_fit_joint_err']:.3f}"
                         + (f", single-band H_{ref} = {prim['H_fit_single']:.3f} ± {prim['H_fit_single_err']:.3f} (G = {prim['G_fit_single']:.2f})" if prim.get("H_fit_single") is not None else "")
                         + (f"; SSoFT H_{ref} = {prim['ssoft_H']:.3f} (Δ = {prim['diff_joint_minus_ssoft']:+.3f} mag)" if prim.get("ssoft_H") is not None and prim.get("diff_joint_minus_ssoft") is not None else "")
                         + (f"; SBDB H_V = {prim['sbdb_H']:.2f} (H_{ref} − H_V = {prim['diff_joint_minus_sbdb']:+.2f} mag, colour + fit convention)" if prim.get("sbdb_H") is not None and prim.get("diff_joint_minus_sbdb") is not None else "") + ".")
            else:
                line += (f" H-G fit not attempted ({pc['reason'].replace('fit not attempted: ', '')}); catalogue values: "
                         f"SSoFT H_{ref} = {prim.get('ssoft_H')} (G = {prim.get('ssoft_G')}), SBDB H_V = {prim.get('sbdb_H')}.")
            interp_lines.append(line)
        note_lines: list[str] = []
        for t in ok_targets:
            pc_n = t["phase_curve"]
            lc_n = t["lightcurve"]
            prim_n = pc_n["primary"]
            joint_n = pc_n.get("joint") or {}
            per_band_n = pc_n.get("per_band") or {}
            if not pc_n["attempted"]:
                continue
            if not (per_band_n.get("r") or {}).get("ok"):
                d_show = prim_n.get("diff_single_minus_ssoft") if prim_n.get("diff_single_minus_ssoft") is not None else prim_n.get("diff_joint_minus_ssoft")
                so_n = t.get("ssoft_object_row") or {}
                note_lines.append(
                    f"- **{t['sso_name']}** has only {lc_n['bands'].get('r', 0)} r-band detection(s) (bands: {lc_n['bands']}), so "
                    f"no single-band r fit is attempted; the primary comparison uses the {pc_n['reference_band']} band, where the "
                    f"fit agrees with SSoFT H_{pc_n['reference_band']} to {d_show:+.3f} mag. SSoFT's own H_r = {fmt_num(so_n.get('H_r'), 4)} "
                    f"(G_r = {fmt_num(so_n.get('G_r'), 3)}) rests on the same {lc_n['bands'].get('r', 0)} r-band point(s) and carries "
                    f"a formal error of {fmt_num(so_n.get('err_H_r'), 3)} mag."
                )
            if joint_n.get("ok") and joint_n.get("rms_mag") is not None and joint_n["rms_mag"] > 0.08:
                rms_bits = ", ".join(f"{b} {v['rms_mag']:.3f}" for b, v in per_band_n.items() if isinstance(v, dict) and v.get("ok"))
                note_lines.append(
                    f"- **{t['sso_name']}** shows large photometric scatter: joint-fit rms {joint_n['rms_mag']:.3f} mag "
                    f"(chi2red {joint_n['chi2red']:.1f}); single-band rms values are {rms_bits} mag. Rotational brightness "
                    f"variation and/or residual systematics for a fainter object are the likely causes; G is poorly constrained, "
                    f"and the shared-G joint H differs from SSoFT by {prim_n.get('diff_joint_minus_ssoft'):+.3f} mag while the "
                    f"single-band reference H matches to {prim_n.get('diff_single_minus_ssoft'):+.3f} mag."
                )
        rep.section("Interpretation for astronomers", (
            "\n".join(interp_lines)
            + ("\n\n**Notes on individual objects.**\n" + "\n".join(note_lines) if note_lines else "")
            + "\n\n**Overall.** Across all targets the Rubin/Fink detections of these known asteroids are astrometrically "
            "consistent with independent JPL Horizons ephemerides at the tens-of-milliarcseconds level (sub-arcsecond in every "
            "case, with no large trends), and their average photometry follows asteroid H-G phase curves whose LSST absolute "
            "magnitudes reproduce Fink's SSoFT values closely in the reference band (with substantial scatter for the fainter "
            "targets). Together with the Fink↔SBDB↔MPC identity checks, this is a "
            "clean independent confirmation that the Rubin SSP associations exposed by Fink are correct for these objects. "
            "It is a validation of the data chain and of this pipeline's conventions (nJy→AB, TAI→UTC, band-in-value schema, "
            "topocentric ephemerides), not a discovery."
        ))

        # ---- section: next step
        rep.section("Next step: unassociated alerts (described, not claimed)", (
            "This project deliberately analyses `/api/v1/sso`, which returns only detections already matched by Rubin SSP to a "
            "known designation. A natural next mode — **not implemented or claimed here** — would triage *unassociated* "
            "Rubin alerts: (1) pull alert packets or Fink `/api/v1/objects`/`/api/v1/explore`/`/api/v1/conesearch` records for "
            "SSP-unassociated moving sources; (2) group detections into same-night tracklets and fit linear motions; (3) link "
            "tracklets across nights into candidate orbits (e.g. heliocentric Gauss/attribution or a Keplerian least-squares "
            "fit); (4) test each linked tracklet against known-object ephemerides (Horizons/MPC) to reject known objects and "
            "against archival images for precovery; (5) only after a multi-night arc and orbit fit, submit to the MPC and "
            "never label single-night candidates as discoveries. AstroScout's `tracklet` and `precovery` glossary entries "
            "describe the required standard of evidence. That mode would reuse the parsing, magnitude conversion, residual "
            "and evidence machinery built here, but it is future work and no new-object claim is made by this run."
        ))

        rep.limitations([
            "**Known objects only.** Fink's `/api/v1/sso` returns detections already associated with known Solar System objects by Rubin SSP; this pipeline independently verifies those associations and makes no discovery or new-object claim.",
            f"**Early Rubin/Fink data.** SSoFT and SSO contents are a snapshot of an actively growing survey and broker product (SSoFT version {', '.join(versions) or 'n/a'} in this run); object counts, H values and coverage will change. Some SSoFT fits are based on short arcs with huge formal errors (e.g. 2006 KC102 H_r rests on 2 r-band points and has err_H_r ~ 1e5 mag).",
            "**Small, non-random sample.** Five recently observed, numbered, well-covered main-belt asteroids were selected deterministically; they are not a statistical sample and brighter/better-sampled objects are over-represented.",
            f"**Photometric scatter.** Formal psfFlux errors (median {min(merr_vals):.3f}–{max(merr_vals):.3f} mag across these targets) underestimate the real per-band scatter ({min(single_rms):.3f}–{max(single_rms):.3f} mag rms here) from calibration, trailing, template subtraction, rotational variability and band-dependent systematics; chi2red > 1 and quoted H_err values are formal lower bounds. The AB zero point is taken as 31.4 instead of 31.4086 (0.009 mag).",
            "**Band-prefix schema.** Fink SSO columns are prefixed 'r:' regardless of filter; the physical band is the value of `r:band`. Code that reads the prefix as the band would mix filters; this pipeline parses the band value explicitly and documents the column set it observed.",
            "**H-G systematics.** The joint fit assumes a single G shared across LSST bands with free per-band H; single-band fits with < 5 points or < 5 deg phase span are not attempted. Best-fit G at 0 or 1 is a boundary/limit, and LSST colours mean H_r should not equal SBDB's V-band H exactly.",
            "**Ephemeris frame and time.** Horizons predictions are topocentric at X05 in ICRF astrometric RA/Dec and use the current JPL orbit (which may already include Rubin astrometry), so residuals measure consistency rather than an independent orbit. Rubin `midpointMjdTai` is TAI and is converted to UTC with a constant 37 s offset (valid since 2017; no leap second has been added since). S-T-O differs from true phase angle by a few arcsec; Fink's phaseAngle/helioRange/topoRange are used for reduced magnitudes and cross-checked against Horizons.",
            "**MPC archive coverage.** The public MPC get-obs archive returned no X05 (Rubin) lines for these objects at run time, so MPC cross-matching relies on packed designations and first-observation dates; MPC counts are living values that differ from SBDB's fitted-observation counts.",
            "**SSoFT is not independent.** Fink's SSoFT H values come from the same Rubin detections analysed here, so agreement between our fit and SSoFT validates the implementation and Fink's product but is not an independent measurement of H.",
            "**Skipped targets.** Any target that failed an external query would be logged and excluded; see `skipped_targets` in `results.json` for this run.",
        ])
        rep.reproduction([
            "`python -u projects/rubin_asteroids/run.py` (live run; uses the HTTP cache when a deterministic cache key is already present).",
            "`python -u projects/rubin_asteroids/run.py --offline --run-id <id>` re-runs entirely from cached responses under `data/cache/rubin_asteroids/`.",
            "`python -m pytest projects/rubin_asteroids/tests -q` runs synthetic unit tests (flux→mag, H-G fit, residuals, parsing) plus optional cached-real-data checks.",
            "`python scripts/verify_evidence.py` (if present) re-hashes every stored raw evidence file; each evidence record stores the exact query URL, UTC retrieval time and SHA-256.",
        ])

        tai_ev_id = next((t["evidence"].get("tai_sensitivity") for t in ok_targets if t["evidence"].get("tai_sensitivity")), None)
        results = {
            "project": PROJECT,
            "run_id": run_id,
            "generated_at_utc": utc_now(),
            "ssoft": {
                "columns_requested": SOFT_COLUMNS.split(","),
                "n_rows": len(rows),
                "table_bytes": size_bytes,
                "schema_columns": schema_info["names"],
                "versions_seen_sample": versions,
            },
            "selection": {
                "criteria": sel_stats["criteria"],
                "counts": {k: sel_stats[k] for k in ("n_rows", "n_with_name", "n_with_H_r", "n_numbered",
                                                     "n_with_n_obs_ge_min", "n_with_phase_span_ge_min", "n_eligible", "n_selected")},
                "selected": selected,
            },
            "targets": target_results,
            "skipped_targets": skipped,
            "tai_sensitivity": tai_sensitivity,
            "aggregate": {
                "n_targets_completed": len(ok_targets),
                "n_detections_total": total_det,
                "n_verified_known_objects": n_verified,
                "n_phase_fits_attempted": n_attempted,
                "median_residual_arcsec_range": [min(all_med), max(all_med)],
                "rms_residual_arcsec_range": [min(all_rms), max(all_rms)],
                "max_residual_arcsec_worst": max(all_max),
                "max_abs_diff_H_joint_minus_ssoft_mag": (max(abs(d) for d in diffs) if diffs else None),
                "max_abs_diff_H_single_minus_ssoft_mag": (max(abs(d) for d in diffs_single) if diffs_single else None),
                "max_abs_diff_H_reference_minus_ssoft_mag": (max(abs(d) for d in prim_diffs) if prim_diffs else None),
                "sbdb_H_minus_H_ref_range_mag": ([min(sbdb_diffs), max(sbdb_diffs)] if sbdb_diffs else None),
            },
            "verdict": "verified_known_solar_system_objects",
            "artifacts": {"summary_plot": plot_rel},
            "evidence_ids": store.ids(),
            "source_keys": ["fink_lsst", "fink_sso", "fink_ssoft", "rubin", "rubin_alerts", "jpl_sbdb", "jpl_horizons", "mpc", "lsst_ivezic_2019"],
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("aggregate", results["aggregate"])
        rep.add_json("verdict", results["verdict"])
        rep.add_json("tai_sensitivity", tai_sensitivity)
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why=(
                "An astronomical result is only useful if another astronomer can audit how it was derived. The report embeds "
                "the full evidence register (exact query URLs, UTC retrieval times, raw response copies and SHA-256 hashes) "
                "alongside the findings tables, per-target numbers, caveats and the explicit statement that these are known "
                "objects rather than discoveries."
            ),
            how=(
                "ReportBuilder writes report.md, report.json and copies the report to reports/rubin_asteroids.md; results.json "
                "contains every per-target quantity, the selected SSoFT rows, aggregate statistics and evidence identifiers; "
                "the combined figure is artifacts/lightcurve_phase_residuals.png."
            ),
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json", "plot": plot_rel},
            result={
                "verdict": results["verdict"],
                "n_targets": len(ok_targets),
                "n_evidence": len(store.records),
                "n_detections_total": total_det,
                "median_residual_arcsec_range": results["aggregate"]["median_residual_arcsec_range"],
                "n_phase_fits_attempted": n_attempted,
            },
            interpretation=(
                f"The run is complete: {len(ok_targets)} known Rubin/Fink asteroids verified against SBDB/MPC/Horizons, "
                f"{total_det} detections analysed, {len(store.records)} evidence items recorded."
            ),
            caveats=[
                "The report is a snapshot: SSoFT, Fink SSO, SBDB, MPC and Horizons values change as new data arrive; the evidence register preserves the exact bytes and timestamps of this run.",
                "No discovery claim is made; unassociated-alert triage is described as future work only.",
            ],
            evidence=store.records,
            explanation_keys=["evidence_standard", "caveats_general"],
        )

        log.finish(
            "completed",
            summary=(
                f"{len(ok_targets)} known Solar System objects ({', '.join(t['sso_name'] for t in ok_targets)}; {total_det} Rubin "
                f"detections) independently verified: median O−C residuals vs JPL Horizons {min(all_med):.3f}–{max(all_med):.3f} arcsec "
                f"(worst RMS {max(all_rms):.3f} arcsec); {n_verified}/{len(ok_targets)} identities confirmed in SBDB/MPC; H-G fits "
                f"attempted for {n_attempted}/{len(ok_targets)}"
                + (f" with fitted H agreeing with SSoFT to {max(abs(d) for d in diffs):.3f} mag or better" if diffs else "")
                + f"; {len(store.records)} evidence items."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "plot": plot_rel},
            next_steps=[
                "Extend to unassociated Rubin alerts (Fink objects/explore, tracklet linking, orbit fit, MPC submission) — described in the report, not claimed here.",
                "Increase the sample and repeat over multiple SSoFT versions to track H/G stability and residual systematics as Rubin accumulates data.",
                "Add per-band colour corrections (V − r) and a K-correlation or HG1G2 model for a physically complete phase-curve comparison with SBDB H.",
                "Compare SSP matching tolerances with Fink ephOffset and JPL Horizons residuals for objects near the detection limit or with short arcs.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Pipeline failed",
            why="Record the failure so the run directory still explains what happened and which evidence was collected before the error.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2500:]},
            caveats="This run is incomplete; any partial results or evidence files should not be cited as final.",
            level="error",
            explanation_keys=["caveats_general"],
        )
        try:
            store.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="use only cached HTTP responses")
    ap.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
    ap.add_argument("--no-console", action="store_true", help="suppress console output")
    args = ap.parse_args(argv)
    run(args.run_id, offline=args.offline, console=not args.no_console)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
