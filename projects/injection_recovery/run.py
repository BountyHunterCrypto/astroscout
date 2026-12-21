#!/usr/bin/env python
"""Injection-recovery sensitivity calibration of the TESS transit search (AstroScout).

Two complementary calibrations are measured for the confirmed planet pi Men c
(TIC 261136679) on the real TESS SPOC 2-minute light curve:

* **Planet present** -- synthetic box transits are injected into copies of the
  cleaned light curve as delivered, which still contains the real pi Men c
  transits.  This measures the detectability of an *additional* transit train at
  the candidate period alongside the known planet.
* **Planet removed** -- the real planet's transits are masked out at the
  baseline BLS ephemeris and the same injection-recovery grid is run on the
  planet-removed light curve.  This measures the intrinsic, planet-free search
  sensitivity (minimum detectable depth and planet radius) of this light curve.

Usage:
    python run.py [--offline] [--run-id RUNID] [--no-console] [--n-injections N] [--seed 42]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, ReportBuilder, RunLogger, explain, fmt_num, md_table,
    new_run_dir, new_run_id, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "injection_recovery"
TITLE = "Injection-recovery sensitivity calibration of the TESS transit search — pi Men c (TIC 261136679), planet present and planet removed"
PLANET = "pi Men c"
HOST = "HD 39091"
TIC = 261136679

PLANET_COLUMNS = ("pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,"
                  "sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag")

INJECTION_DEPTHS_PPM = [50, 75, 100, 150, 200, 270, 350, 450, 600]
DURATIONS = np.array([0.08, 0.10, 0.12, 0.15, 0.18])  # days
MIN_PERIOD = 5.5
MAX_PERIOD = 7.0
FREQUENCY_FACTOR = 1.0
PERIOD_TOL = 0.01
DEPTH_TOL = 0.25
MASK_MARGIN_FACTOR = 1.5  # mask half-window = duration/2 + MASK_MARGIN_FACTOR * cadence

PROBE_DEPTHS_PPM = [150, 300, 450]
PROBE_N_INJECTIONS = 3
PROBE_HALF_WIDTH = 0.10

CSV_COLUMNS = ["depth_inj_ppm", "t0", "P_rec", "depth_rec_ppm", "snr", "recovered"]
PROBE_CSV_COLUMNS = ["period_inj_days", "depth_inj_ppm", "t0", "P_rec", "depth_rec_ppm", "snr", "recovered"]


# --------------------------------------------------------------------------- formatting helpers
def _threshold_text(th: dict) -> str:
    """Human-readable threshold sentence fragment (handles censored edge cases)."""
    if th.get("reached") and th.get("depth_ppm") is not None:
        if th.get("censored") == "shallowest_grid_point":
            return (f"<= {th['depth_ppm']:.1f} ppm (Rp <= {th['rp_rearth']:.2f} R_earth; completeness is already at or above "
                    f"the target at the shallowest depth tested, {th['bracket_ppm'][0]:.0f} ppm, so this is an upper bound "
                    f"on the threshold depth)")
        lo, hi = th["bracket_ppm"]
        return (f"{th['depth_ppm']:.1f} ppm (Rp = {th['rp_rearth']:.2f} R_earth; interpolated between "
                f"{lo:.0f} and {hi:.0f} ppm)")
    lim = th.get("lower_limit_ppm")
    rp = th.get("lower_limit_rp_rearth")
    return (f"not reached within the tested grid: > {lim:.0f} ppm (Rp > {rp:.2f} R_earth at the deepest depth "
            f"tested)")


def _threshold_short(th: dict) -> str:
    """Compact threshold string for summary sentences."""
    if th.get("reached") and th.get("depth_ppm") is not None:
        if th.get("censored") == "shallowest_grid_point":
            return f"<= {th['depth_ppm']:.1f} ppm (Rp <= {th['rp_rearth']:.2f} R_earth)"
        return f"{th['depth_ppm']:.1f} ppm (Rp = {th['rp_rearth']:.2f} R_earth)"
    return f"> {th['lower_limit_ppm']:.0f} ppm (Rp > {th['lower_limit_rp_rearth']:.2f} R_earth)"


def _curve_summary(rows: list[dict], depths_ppm: list[float], st_rad: float, bls_depth_ppm: float,
                   depth_arch_ppm: float, rp_arch: float) -> tuple[list[dict], dict, dict, dict]:
    """Completeness table, 50%/90% thresholds (with Rp) and real-planet reference for one curve."""
    table = pl.completeness_table(rows, depths_ppm, stellar_radius_rsun=st_rad)
    depths_arr = [r["depth_inj_ppm"] for r in table]
    comp_arr = [r["completeness"] for r in table]
    thresholds: dict[str, dict] = {}
    for key, target in (("50", 0.50), ("90", 0.90)):
        th = pl.interpolate_completeness(depths_arr, comp_arr, target)
        if th["reached"]:
            rad = pl.depth_to_radius(th["depth_ppm"] / 1e6, st_rad)
            th["rp_over_rs"] = rad["rp_over_rs"]
            th["rp_rearth"] = rad["rp_rearth"]
        else:
            th["rp_over_rs"] = None
            th["rp_rearth"] = None
            th["lower_limit_rp_rearth"] = pl.depth_to_radius(th["lower_limit_ppm"] / 1e6, st_rad)["rp_rearth"]
        thresholds[key] = th
    bin_270 = min(table, key=lambda r: abs(r["depth_inj_ppm"] - 270.0))
    real_planet = {
        "archive_depth_ppm": depth_arch_ppm,
        "bls_depth_ppm": bls_depth_ppm,
        "completeness_at_270ppm_bin": bin_270["completeness"],
        "n_recovered_at_270ppm_bin": bin_270["n_recovered"],
        "n_at_270ppm_bin": bin_270["n"],
        "completeness_at_archive_depth": pl.completeness_at_depth(depths_arr, comp_arr, depth_arch_ppm),
        "completeness_at_bls_depth": pl.completeness_at_depth(depths_arr, comp_arr, bls_depth_ppm),
        "rp_rearth_from_archive_depth": pl.depth_to_radius(depth_arch_ppm / 1e6, st_rad)["rp_rearth"],
        "rp_rearth_from_bls_depth": pl.depth_to_radius(bls_depth_ppm / 1e6, st_rad)["rp_rearth"],
        "rp_archive_rearth": rp_arch,
    }
    return table, thresholds["50"], thresholds["90"], real_planet


def _curve_md_rows(table: list[dict]) -> list[list]:
    rows = []
    for r in table:
        comp = (f"{r['completeness']*100:.0f}% +/- {r['completeness_err']*100:.0f} pp"
                if 0 < r["completeness"] < 1 else f"{r['completeness']*100:.0f}%")
        rows.append([
            f"{r['depth_inj_ppm']:.0f}", f"{r['rp_rearth']:.2f}", r["n"], r["n_recovered"], comp,
            f"{r['mean_depth_rec_ppm']:.1f}", f"{r['mean_snr']:.1f}",
        ])
    return rows


def run(run_id: str | None = None, offline: bool = False, console: bool = True,
        n_injections: int = 10, seed: int = 42) -> Path:
    t_start = time.time()
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        f"How sensitive is the Box Least Squares search that recovers {PLANET} in the TESS light curve of "
        f"TIC {TIC}? Injecting synthetic transits of known depth into the real light curve, how deep must a "
        f"transit at the candidate period be to be recovered 50% and 90% of the time, and what planet radius does that correspond to — "
        f"both with the real planet left in the light curve and with it masked out?",
        description=(
            "A BLS signal-to-noise ratio (here ~62 for pi Men c) is not by itself a calibrated sensitivity: it says how "
            "confident the detection is, not how shallow a signal the same search could have found. This pipeline measures "
            "that sensitivity directly by injection-recovery on the actual TESS SPOC 2-minute light curve. Synthetic box "
            "transits of known depth, fixed archive duration and random epoch are added one at a time to copies of the "
            "cleaned flux; the identical local BLS search is re-run; and the fraction recovered as a function of depth "
            "defines the completeness curve. Two calibrations are produced: (1) PLANET PRESENT, injecting into the light "
            "curve as delivered (the real pi Men c transits remain), which measures the detectability of an additional "
            "transit train at the candidate period alongside the known planet; and (2) PLANET REMOVED, masking the real "
            "planet's transits at the baseline BLS ephemeris first, which measures the intrinsic, planet-free search "
            "sensitivity and minimum detectable planet radius of this light curve. Depths at 50% and 90% completeness are "
            "converted to planet radii and compared with the real planet's depth."
        ),
        targets={"planet": PLANET, "host": HOST, "TIC": TIC},
        data_sources=[
            "NASA Exoplanet Archive TAP (pscomppars: period, depth, duration, stellar radius)",
            "MAST CAOM API (TESS SPOC 2-minute light curves for TIC 261136679)",
            "MAST Download API (FITS light curve, sector with longest baseline)",
        ],
        astronomer_context=(
            "Injection-recovery is the standard empirical way to calibrate a transit-search pipeline: because the real light "
            "curve's noise (including correlated systematics) is retained, the measured completeness reflects the actual "
            "data quality rather than an idealised white-noise estimate. Reporting both a planet-present and a planet-removed "
            "curve separates two questions an astronomer asks: 'could this search have detected another transit train at this "
            "period alongside the known planet?' and 'what is the smallest planet this light curve and search could have "
            "detected at this period if the known planet were not there?' The difference between the two curves shows how "
            "much the known planet itself masks shallow signals."
        ),
        explanation_keys=["bls", "transit_depth", "transit_snr", "transit_model"],
    )

    try:
        # ------------------------------------------------------------------ 1. archive reference values
        adql = f"select {PLANET_COLUMNS} from pscomppars where pl_name='{PLANET}'"
        nea_rows, nea_resp = cm.exoplanet_archive_tap(client, adql, cache_key="injection_nea_pi_men_c")
        if not nea_rows:
            raise RuntimeError(f"{PLANET} not found in NASA Exoplanet Archive pscomppars")
        planet = nea_rows[0]

        p0 = float(planet["pl_orbper"])                       # archive orbital period (d)
        depth_arch_ppm = float(planet["pl_trandep"]) * 1e4    # archive depth in ppm (column is percent)
        dur_arch_h = float(planet["pl_trandur"])              # archive transit duration (h)
        dur_inj = dur_arch_h / 24.0                           # injection duration (d)
        st_rad = float(planet["st_rad"])                      # stellar radius (R_sun)
        rp_arch = float(planet["pl_rade"])                    # archive planet radius (R_earth)

        ev_planet = store.add(
            f"NASA Exoplanet Archive (pscomppars) lists {PLANET} around {HOST} as a confirmed transiting planet: "
            f"P = {planet['pl_orbper']} d, transit depth = {planet['pl_trandep']} % (= {depth_arch_ppm:.2f} ppm), "
            f"duration = {planet['pl_trandur']} h, Rp = {planet['pl_rade']} R_earth, stellar radius = {planet['st_rad']} R_sun.",
            "exoplanet_archive", response=nea_resp,
            query={"table": "pscomppars", "ADQL": adql},
            excerpt=json.dumps(to_jsonable(planet)),
            interpretation=(
                "This is the ground-truth row that defines the injection-recovery experiment: the archive period P0 sets "
                "the period of the injected transits and the local BLS search window, the archive transit duration sets the "
                "width of the injected box (and the transit-masking window), and the stellar radius converts injected depths "
                "into planet radii. The archive depth is the reference against which the recovered depth and the "
                "completeness curves are placed."
            ),
            caveats=(
                "Archive parameters are literature composite values and can change as new analyses are published; the depth "
                "is reported in percent in pscomppars (0.026759 % = 267.59 ppm), not ppm."
            ),
            tags=["exoplanet", "confirmed", "ground-truth", "pi Men c"],
        )

        log.step(
            "resolve_target",
            "Resolve pi Men c in the NASA Exoplanet Archive to anchor the injection-recovery experiment",
            why=(
                "Injection-recovery needs a well-defined signal to inject and a meaningful place to evaluate the search. "
                "The confirmed planet pi Men c supplies both: its orbital period (P0 = 6.267823 d) defines the period of the "
                "synthetic transits and the local BLS search window, its transit duration (2.969 h) sets the injected box "
                "width and the transit-masking window, and the host star's radius (1.19 R_sun) converts a transit depth into "
                "a planet radius. The archive depth (267.59 ppm) is the real signal whose position on the completeness "
                "curves we want to report."
            ),
            how=(
                "One TAP/ADQL query to the Exoplanet Archive `pscomppars` table selecting the composite confirmed-planet row "
                "for pl_name = 'pi Men c'. No other tables are needed: the experiment is calibrated on the TESS light curve "
                "and this row alone."
            ),
            inputs={"ADQL": adql},
            result={"planet": planet, "derived": {
                "P0_days": p0, "depth_archive_ppm": depth_arch_ppm, "duration_archive_h": dur_arch_h,
                "injection_duration_days": dur_inj, "st_rad_rsun": st_rad, "rp_archive_rearth": rp_arch,
            }},
            interpretation=(
                f"{PLANET} is a confirmed warm Neptune discovered by TESS around the bright star {HOST} "
                f"(V = {planet.get('sy_vmag')} mag, T_eff = {planet.get('st_teff')} K, R* = {st_rad} R_sun). The archive "
                f"gives P0 = {p0:.6f} d, a transit depth of {planet['pl_trandep']} % = {depth_arch_ppm:.2f} ppm (Rp/R* = "
                f"{planet.get('pl_ratror')}), a duration of {dur_arch_h} h ({dur_inj:.6f} d) and Rp = {rp_arch:.3f} R_earth. "
                f"Converting the archive depth with R* = {st_rad} R_sun gives Rp = "
                f"{pl.depth_to_radius(depth_arch_ppm / 1e6, st_rad)['rp_rearth']:.2f} R_earth, consistent with the archive "
                f"radius and confirming the depth-radius conversion used throughout this pipeline."
            ),
            caveats=[
                "The archive row is a literature composite; the exact period, depth and duration differ at the few-percent level between publications.",
                "pl_trandep is a model depth from a full transit fit, whereas BLS and the injections use a rectangular box; the two depths are close but not identical.",
                "The pscomppars depth is in percent (0.026759 % = 267.59 ppm); the TESS TOI table lists a slightly different 321 ppm from a different fit.",
            ],
            evidence=[ev_planet],
            explanation_keys=["transit_depth", "crossmatch_radius"],
            links=[f"https://exoplanetarchive.ipac.caltech.edu/overview/{PLANET.replace(' ', '%20')}"],
        )

        # ------------------------------------------------------------------ 2. MAST product discovery
        mast_request = {
            "service": "Mast.Caom.Filtered", "format": "json",
            "params": {
                "columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max",
                "filters": [
                    {"paramName": "obs_collection", "values": ["TESS"]},
                    {"paramName": "target_name", "values": [str(TIC)]},
                    {"paramName": "dataproduct_type", "values": ["timeseries"]},
                ],
            },
        }
        try:
            mast_payload, mast_resp = cm.mast_query(client, mast_request,
                                                    cache_key="injection_mast_tess_products_tic261136679")
        except Exception:
            # Some MAST deployments reject t_min/t_max in CAOM Filtered; retry without them.
            mast_request["params"]["columns"] = "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type"
            mast_payload, mast_resp = cm.mast_query(client, mast_request,
                                                    cache_key="injection_mast_tess_products_tic261136679_simple")

        products = mast_payload.get("data", [])
        spoc_lc = [p for p in products
                   if p.get("provenance_name") == "SPOC" and str(p.get("dataURL", "")).endswith("_lc.fits")
                   and float(p.get("t_exptime") or 0) == 120.0]
        if not spoc_lc:
            raise RuntimeError("No SPOC 2-minute light-curve products found in MAST response")

        def baseline(p: dict) -> float:
            try:
                return float(p["t_max"]) - float(p["t_min"])
            except Exception:
                return -1.0

        spoc_lc_sorted = sorted(spoc_lc, key=lambda p: (baseline(p), str(p.get("obs_id"))), reverse=True)
        chosen = spoc_lc_sorted[0]
        sector = None
        obs_id = str(chosen.get("obs_id", ""))
        if "-s" in obs_id:
            try:
                sector = int(obs_id.split("-s")[1][:4])
            except Exception:
                sector = None

        ev_mast = store.add(
            f"MAST CAOM returns {len(products)} TESS time-series products for TIC {TIC}, of which {len(spoc_lc)} are SPOC 2-minute "
            f"light curves; selected {chosen.get('dataURL')} (sector {sector}).",
            "mast", response=mast_resp,
            query=mast_request,
            excerpt=json.dumps(to_jsonable(spoc_lc_sorted[:3])),
            interpretation=(
                "The MAST CAOM query is the authoritative index of TESS products. Filtering to provenance_name='SPOC' and "
                "2-minute cadence (*_lc.fits, t_exptime=120 s) selects the official pipeline light curve. Choosing the sector "
                "with the longest baseline maximises the number of transits covered, which improves period recovery and "
                "gives the injection-recovery experiment the deepest and most representative noise realisation available."
            ),
            caveats=(
                "A single TESS sector spans ~27-29 days and covers only ~4-5 transits of pi Men c, so the completeness curves "
                "are calibrated for this one sector's baseline and noise; other sectors may have different systematics and "
                "scattered-light behaviour."
            ),
            tags=["TESS", "MAST", "product-list"],
            links=[f"https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20{TIC}"],
        )

        product_rows = [[p.get("obs_id"), p.get("provenance_name"), p.get("t_exptime"),
                         (p.get("dataURL") or "").split("/")[-1]] for p in spoc_lc_sorted]
        log.step(
            "find_tess_products",
            "Find the official TESS SPOC 2-minute light curve in MAST",
            why=(
                "The injection-recovery experiment must run on the same real data product the transit search operates on, "
                "so that the injected transits sample the actual noise, gaps and systematics. We query the MAST CAOM "
                "observation index for all TESS time-series products of this TIC and select the SPOC 2-minute PDCSAP light "
                "curve with the longest baseline."
            ),
            how=(
                "POST Mast.Caom.Filtered with obs_collection=TESS, target_name=<TIC>, dataproduct_type=timeseries; then "
                "filter in code to provenance_name='SPOC', t_exptime=120 s and dataURL ending in '_lc.fits', and rank by "
                "t_max - t_min."
            ),
            inputs=mast_request,
            result={
                "n_products_total": len(products),
                "n_spoc_2min_lc": len(spoc_lc),
                "selected": {"obs_id": obs_id, "sector": sector, "dataURL": chosen.get("dataURL"),
                             "t_exptime_s": chosen.get("t_exptime"), "t_min": chosen.get("t_min"),
                             "t_max": chosen.get("t_max")},
                "all_spoc_2min_products": product_rows,
            },
            interpretation=(
                f"Selected sector {sector} ({obs_id}), the SPOC 2-minute PDCSAP light curve with the longest baseline among "
                f"the {len(spoc_lc)} available SPOC 2-minute light curves. Its header carries CROWDSAP, TESSMAG and the "
                f"stellar radius, and its time stamps are BTJD (BJD - 2457000)."
            ),
            caveats=[
                "The t_min/t_max columns are used only to rank sectors by baseline; if MAST omits them the first returned product is used.",
                "Sectors differ in crowding, scattered light and momentum-dump cadence; a multi-sector injection-recovery would be the next step for a survey-level completeness function.",
            ],
            evidence=[ev_mast],
            links=[cm.mast_download_url(str(chosen.get("dataURL")))],
            explanation_keys=["tess_mission", "pdcsap"],
        )

        # ------------------------------------------------------------------ 3. download + parse
        dl_url = cm.mast_download_url(str(chosen["dataURL"]))
        lc_resp = client.get(dl_url, timeout=240, cache_key=f"injection_tess_spoc_lc_s{sector}")
        lc_resp.raise_for_status()
        lc = pl.parse_tess_lightcurve(lc_resp.content)
        meta = lc["meta"]

        ev_lc = store.add(
            f"Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC {TIC}, sector {meta.get('SECTOR')}: "
            f"{len(lc['time'])} cadences, TESSMAG={meta.get('TESSMAG')}, CROWDSAP={meta.get('CROWDSAP')}, "
            f"TIMEDEL={meta.get('TIMEDEL')} d.",
            "tess_spoc", response=lc_resp,
            query={"dataURL": chosen["dataURL"], "download_url": dl_url},
            excerpt=json.dumps(to_jsonable(meta)),
            interpretation=(
                "This FITS file is the observational substrate of the whole experiment: TIME (BTJD), PDCSAP_FLUX and "
                "PDCSAP_FLUX_ERR (e-/s) and QUALITY flags. Synthetic transits are added to a copy of the cleaned PDCSAP "
                "flux (with the real planet present, and with its transits masked for the planet-removed calibration), so "
                "the measured completeness reflects this exact photometric noise and sampling. CROWDSAP near 1 means the "
                "aperture is dominated by the target, so the PDCSAP depth is not strongly diluted by blends."
            ),
            caveats=(
                "PDCSAP_FLUX is already corrected for crowding and instrumental systematics by the SPOC pipeline; injection-"
                "recovery on PDCSAP therefore calibrates the search on the delivered product, not on raw aperture photometry. "
                "Correlated noise already present in the light curve is retained in every injection, but no extra correlated "
                "noise is added by the injection itself."
            ),
            tags=["TESS", "light-curve", "FITS"],
            links=["https://www.stsci.edu/tess", dl_url],
        )

        log.step(
            "download_lightcurve",
            "Download and parse the TESS SPOC 2-minute light curve",
            why=(
                "The FITS light curve is the real noise realisation into which the synthetic transits will be injected. "
                "Reading the header tells us the sector, cadence, brightness (TESSMAG), crowding (CROWDSAP) and exposure "
                "time, which set the photometric precision and whether dilution matters for the depth-to-radius conversion."
            ),
            how=f"GET {dl_url}; parse HDU 1 columns TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR, SAP_FLUX, QUALITY with astropy.io.fits.",
            inputs={"dataURL": chosen["dataURL"], "download_url": dl_url},
            result=meta,
            interpretation=(
                f"Sector {meta.get('SECTOR')}, 2-minute cadence (TIMEDEL = {meta.get('TIMEDEL')} d), {len(lc['time'])} cadences, "
                f"TESSMAG = {fmt_num(meta.get('TESSMAG'), 4)}, CROWDSAP = {fmt_num(meta.get('CROWDSAP'), 4)}, "
                f"RADIUS = {fmt_num(meta.get('RADIUS'), 4)} R_sun, PROCVER = {meta.get('PROCVER')}."
            ),
            caveats=[
                "TESSMAG is a TESS-band magnitude, not V; this bright star (Tmag ~5.1) gives very high photometric precision but is also near the saturation regime handled by the SPOC pipeline.",
                "CROWDSAP < 1 would mean nearby stars dilute the transit; PDCSAP corrects for this, and the header value 0.9996 indicates essentially pure target light.",
            ],
            evidence=[ev_lc],
            explanation_keys=["tess_spoc", "pdcsap"],
        )

        # ------------------------------------------------------------------ 4. clean
        cleaned = pl.clean_lightcurve(lc["time"], lc["flux"], lc["err"], lc["quality"])
        clean_stats = {k: v for k, v in cleaned.items() if not isinstance(v, np.ndarray)}
        t_rel, flux, err = cleaned["time_rel_days"], cleaned["flux"], cleaned["err"]

        log.step(
            "prepare_lightcurve",
            "Quality-filter, normalise and characterise the light curve",
            why=(
                "Before searching or injecting we remove cadences flagged by the SPOC pipeline (momentum dumps, scattered "
                "light, cosmic rays), require finite positive flux and errors, normalise by the median so the out-of-transit "
                "baseline is 1, and reject >5-sigma outliers using a robust MAD estimate. The per-cadence and 1-hour-binned "
                "scatter set the white-noise floor against which the injected depths should be judged."
            ),
            how=(
                "Keep QUALITY==0, finite PDCSAP_FLUX and positive PDCSAP_FLUX_ERR; divide flux and error by the median flux; "
                "MAD-clip residuals beyond 5 sigma; sort in time. Compute the per-cadence RMS and the scatter of 1-hour bins."
            ),
            inputs={"n_raw": int(len(lc["time"]))},
            result=clean_stats,
            interpretation=(
                f"{clean_stats['n_clean']} of {clean_stats['n_raw']} cadences survive the quality cuts and outlier clipping "
                f"({clean_stats['n_after_quality']} pass QUALITY==0 and finite-value cuts, {clean_stats['n_clipped']} clipped). "
                f"The baseline is {clean_stats['baseline_days']:.2f} d at {clean_stats['cadence_minutes']:.2f}-minute cadence. "
                f"The point-to-point scatter is {clean_stats['scatter_ppm_per_cadence']:.0f} ppm per 2-minute cadence and "
                f"{clean_stats['scatter_ppm_1h_binned']:.0f} ppm when binned to 1 hour. A 270 ppm transit lasting 2.97 h "
                f"contains ~89 in-transit cadences and ~4.6 transits per sector, so its naive white-noise SNR is roughly "
                f"depth/scatter_1h * sqrt(4.6 * 2.97) ~ "
                f"{270.0 / clean_stats['scatter_ppm_1h_binned'] * np.sqrt(4.6 * 2.97):.0f}; the actual BLS SNR is measured below."
            ),
            caveats=[
                "A global 5-sigma MAD clip can remove genuine deep transits of very hot Jupiters; for pi Men c (270 ppm) it is safe and removes only one cadence here.",
                "The 1-hour binned scatter averages over ~30 cadences assuming white noise; correlated (red) noise is not captured by this number, which is one reason injection-recovery on the real light curve is more trustworthy than a white-noise SNR estimate.",
            ],
            evidence=[ev_lc],
            explanation_keys=["transit_snr", "pdcsap"],
        )

        # ------------------------------------------------------------------ 5. baseline BLS
        bls_full = pl.search_bls(t_rel, flux, err, min_period=MIN_PERIOD, max_period=MAX_PERIOD,
                                 durations=DURATIONS, frequency_factor=FREQUENCY_FACTOR)
        bls_obj = bls_full.pop("bls_object")
        P = bls_full["period"]
        dur_bls = bls_full["duration_days"]
        t0_rel = bls_full["transit_time"]
        alias = pl.period_alias_check(bls_obj, P, dur_bls, t0_rel)

        radius_bls = pl.depth_to_radius(bls_full["depth"], st_rad)
        radius_arch = pl.depth_to_radius(depth_arch_ppm / 1e6, st_rad)
        period_diff_ppm = (P - p0) / p0 * 1e6
        depth_ratio = bls_full["depth_ppm"] / depth_arch_ppm
        t0_btjd = float(cleaned["time_btjd"][0] + t0_rel)

        log.step(
            "run_bls",
            "Run the baseline local Box Least Squares search on the unmodified light curve",
            why=(
                "The baseline BLS establishes the reference detection that the injection-recovery experiment calibrates: it "
                "shows that the identical search applied to the real, unmodified light curve recovers pi Men c with high "
                "significance, and its ephemeris (period, mid-transit time) defines where the real planet's transits are "
                "masked to build the planet-removed light curve. The same local period grid, trial durations, weights and "
                "likelihood objective are used unchanged for every injected light curve, so both completeness curves refer "
                "to exactly this search."
            ),
            how=(
                f"astropy.timeseries.BoxLeastSquares with normalised PDCSAP errors as weights, likelihood objective, and a "
                f"local period grid around the archive period P0 = {p0:.6f} d: {MIN_PERIOD} to {MAX_PERIOD} d built by "
                f"autoperiod(frequency_factor={FREQUENCY_FACTOR}) over box durations "
                f"{', '.join(f'{d*24:.1f}' for d in DURATIONS)} h. The highest BLS power gives the ephemeris, box depth and "
                f"depth error; top distinct peaks and the P/2 and 2P harmonics are recorded to expose alias structure."
            ),
            inputs={
                "n_points": int(len(t_rel)),
                "min_period_days": MIN_PERIOD,
                "max_period_days": MAX_PERIOD,
                "durations_days": [float(x) for x in DURATIONS],
                "objective": "likelihood",
                "frequency_factor": FREQUENCY_FACTOR,
            },
            result=bls_full,
            interpretation=(
                f"Best solution: P = {P:.6f} d (archive {p0:.6f} d; difference {period_diff_ppm:+.0f} ppm), box depth = "
                f"{bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f} ppm (archive {depth_arch_ppm:.1f} ppm; ratio "
                f"{depth_ratio:.3f}), duration = {dur_bls*24:.2f} h (archive {dur_arch_h:.2f} h), mid-transit BTJD = "
                f"{t0_btjd:.4f}, BLS power = {bls_full['power']:.1f}, depth SNR = {bls_full['snr']:.1f}. The depth-derived "
                f"radius is {radius_bls['rp_rearth']:.2f} R_earth from the BLS box depth and {radius_arch['rp_rearth']:.2f} "
                f"R_earth from the archive depth, versus {rp_arch:.2f} R_earth in the archive. The next strongest distinct "
                f"peaks are at " + ", ".join(f"{pk['period']:.4f} d (power {pk['power']:.1f})" for pk in bls_full["top_peaks"][1:4])
                + ". The P/2 harmonic carries much less power because every other predicted transit is absent."
            ),
            caveats=[
                "BLS assumes a rectangular dip; limb darkening, ingress/egress and exposure smearing make the true (Rp/R*)^2 differ slightly from the box depth, which is why the depth-derived radius is an approximation.",
                "The analytic depth error treats cadences as independent; correlated noise can make the true uncertainty larger. The injection-recovery experiments below account for the real noise empirically.",
                "The search window is deliberately local (5.5-7.0 d) around the known planet period: this is a recovery/sensitivity calibration, not a blind all-period search, so it does not test false alarms at unrelated periods.",
                "The weaker peaks at 6.72-6.94 d (broad 4.4 h boxes, ~95-100 ppm) are correlated-noise/systematic features in the PDCSAP light curve, not planets; they become relevant once the real planet is masked (see the planet-removed calibration).",
            ],
            evidence=[ev_lc, ev_planet],
            explanation_keys=["bls", "transit_depth", "transit_snr", "period_alias"],
        )

        design_common = {
            "period_days": p0, "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM,
            "n_injections": int(n_injections), "seed": int(seed),
            "recovery_period_tol": PERIOD_TOL, "recovery_depth_tol": DEPTH_TOL,
            "period_grid_days": [float(MIN_PERIOD), float(MAX_PERIOD)],
            "durations_days": [float(x) for x in DURATIONS],
            "frequency_factor": FREQUENCY_FACTOR, "objective": "likelihood",
            "bls": "astropy.timeseries.BoxLeastSquares",
            "evaluation": "identical BLS grid reused for every injection; box transit added to a copy of the light curve",
            "epochs": "t0 drawn uniformly in [0, P0) from numpy.random.default_rng(seed); same seed gives identical t0 for the planet-present and planet-removed runs (paired design)",
            "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25",
        }

        # ------------------------------------------------------------------ 6. injection-recovery: PLANET PRESENT
        periods = pl.compute_bls_periods(t_rel, DURATIONS, MIN_PERIOD, MAX_PERIOD, FREQUENCY_FACTOR)
        ir = pl.run_injection_recovery(
            t_rel, flux, err,
            depths_ppm=INJECTION_DEPTHS_PPM, n_injections=n_injections, period=p0, duration=dur_inj, seed=seed,
            periods=periods, durations=DURATIONS, period_tol=PERIOD_TOL, depth_tol=DEPTH_TOL,
        )
        rows = ir["rows"]
        table, th50, th90, real_planet = _curve_summary(rows, INJECTION_DEPTHS_PPM, st_rad, bls_full["depth_ppm"],
                                                         depth_arch_ppm, rp_arch)
        depths_arr = [r["depth_inj_ppm"] for r in table]
        comp_arr = [r["completeness"] for r in table]
        comp_err_arr = [r["completeness_err"] for r in table]
        table_rows_md = _curve_md_rows(table)
        bin_270 = min(table, key=lambda r: abs(r["depth_inj_ppm"] - 270.0))
        comp_at_archive = real_planet["completeness_at_archive_depth"]
        comp_at_bls = real_planet["completeness_at_bls_depth"]

        th50_txt = _threshold_text(th50)
        th90_txt = _threshold_text(th90)
        th50_short = _threshold_short(th50)
        th90_short = _threshold_short(th90)

        present_csv_bytes = pl.rows_to_csv_bytes(rows, CSV_COLUMNS)
        ev_ir = store.add(
            f"[Planet present] Injection-recovery table for the TESS sector {sector} light curve of TIC {TIC} as delivered: "
            f"{len(rows)} synthetic box transits ({len(INJECTION_DEPTHS_PPM)} depths x {n_injections} random epochs, seed {seed}) "
            f"at P = {p0:.6f} d, duration = {dur_inj:.6f} d, injected alongside the real pi Men c transits; recovered by the "
            f"identical local BLS search; 50% completeness at {th50_txt}; 90% completeness at {th90_txt}.",
            "tess_spoc", raw_bytes=present_csv_bytes, raw_name="injection_recovery_table.csv",
            query={
                "curve": "planet_present", "seed": int(seed), "n_injections": int(n_injections), "period_days": p0,
                "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM,
                "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
                "durations_days": [float(x) for x in DURATIONS], "frequency_factor": FREQUENCY_FACTOR,
                "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25",
            },
            excerpt="\n".join(present_csv_bytes.decode("utf-8").splitlines()[:4]),
            interpretation=(
                "This table is the per-injection evidence for the PLANET-PRESENT calibration: one row per injection with the "
                "injected depth, the random mid-transit epoch t0 (days relative to the first clean cadence), the BLS-recovered "
                "period P_rec, the BLS box depth, the BLS depth SNR and the recovery flag. The real pi Men c signal remains "
                "in the light curve, so the table measures detectability of an additional transit train at P0 alongside the "
                "known planet. Completeness at each depth is the fraction of rows with recovered=True, so any reader can "
                "recompute the completeness curve, the binomial errors and the interpolated 50%/90% thresholds from the raw "
                "CSV bytes, which are stored verbatim and hashed."
            ),
            caveats=(
                "The real pi Men c transits (267.6 ppm) are present in every injection. At injected depths well below 270 ppm "
                "the BLS search therefore usually locks onto the real planet (recovered depth near 268 ppm) rather than the "
                "injection, which the depth criterion counts as not recovered; this is visible in the mean recovered depth "
                "column. The table is deterministic for the fixed seed 42 and n_injections, but a different seed would give "
                "different random epochs and slightly different binomial counts."
            ),
            tags=["injection-recovery", "completeness", "sensitivity", "planet-present", "computed-evidence"],
        )

        summary_payload = {
            "curve": "planet_present",
            "period_days": p0,
            "duration_days": dur_inj,
            "stellar_radius_rsun": st_rad,
            "seed": int(seed),
            "n_injections": int(n_injections),
            "depths_ppm": [float(d) for d in INJECTION_DEPTHS_PPM],
            "period_grid_days": [float(MIN_PERIOD), float(MAX_PERIOD)],
            "n_periods_searched": ir["n_periods_searched"],
            "durations_days": [float(x) for x in DURATIONS],
            "frequency_factor": FREQUENCY_FACTOR,
            "recovery_criterion": {
                "period_tol_relative": PERIOD_TOL, "depth_tol_relative": DEPTH_TOL,
                "definition": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25",
            },
            "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
            "completeness_table": table,
            "threshold_50": th50,
            "threshold_90": th90,
            "real_planet": real_planet,
        }
        present_summary_bytes = json.dumps(to_jsonable(summary_payload), indent=2, ensure_ascii=False).encode("utf-8")
        ev_summary = store.add(
            f"[Planet present] Completeness summary for the injection-recovery experiment on TIC {TIC} (sector {sector}): 50% "
            f"completeness at {th50_txt}; 90% completeness at {th90_txt}; the real 270 ppm bin is recovered in "
            f"{bin_270['n_recovered']}/{bin_270['n']} injections.",
            "tess_spoc", raw_bytes=present_summary_bytes, raw_name="injection_completeness_summary.json",
            query={
                "curve": "planet_present", "seed": int(seed), "n_injections": int(n_injections), "period_days": p0,
                "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM, "stellar_radius_rsun": st_rad,
                "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
            },
            excerpt=present_summary_bytes.decode("utf-8")[:1200],
            interpretation=(
                "The summary JSON condenses the planet-present per-injection table into the completeness curve (n, recovered, "
                "completeness, binomial error, mean recovered depth and SNR, planet radius per depth), the interpolated 50% "
                "and 90% completeness thresholds with their radius conversions, and the position of the real planet on the "
                "curve. It is the machine-readable companion to the CSV table and is embedded verbatim in the run directory."
            ),
            caveats=(
                "Binomial errors sqrt(p(1-p)/n) are 0 at p=0 or p=1 by construction; with n=10 the 95% confidence interval "
                "is not zero there (rule of three: 0/10 is consistent with up to ~30% true completeness and 10/10 with a true "
                "completeness as low as ~70%). Linear interpolation between depth grid points does not add uncertainty from "
                "the coarse grid spacing."
            ),
            tags=["injection-recovery", "completeness", "summary", "planet-present", "computed-evidence"],
        )

        log.step(
            "injection_recovery",
            "PLANET PRESENT: inject synthetic transits depth-by-depth into the light curve as delivered and measure BLS completeness",
            why=(
                "A BLS SNR of ~62 tells us pi Men c is detected, but not how shallow a transit the same search could have "
                "found. The planet-present calibration answers: with the real planet left in the light curve, how detectable "
                "is an ADDITIONAL transit train at the candidate period P0? By adding synthetic transits of known depth to "
                "copies of the real light curve and re-running the identical search, we measure the recovery fraction "
                "(completeness) as a function of depth using the real noise, gaps and systematics. Interpolating the curve "
                "gives the depth at 50% and 90% completeness and the corresponding planet radius in the presence of the "
                "known planet."
            ),
            how=(
                f"For each of {len(INJECTION_DEPTHS_PPM)} depths ({', '.join(str(int(d)) for d in INJECTION_DEPTHS_PPM)} ppm) "
                f"and {n_injections} injections per depth, draw a random mid-transit epoch t0 uniform in [0, P0) with "
                f"numpy.random.default_rng({seed}), subtract a box transit of that depth, duration {dur_inj:.6f} d ({dur_arch_h} h, "
                f"the archive duration) and period P0 = {p0:.6f} d from a COPY of the cleaned flux, and run the same "
                f"BoxLeastSquares power evaluation (likelihood objective) on the precomputed grid of {ir['n_periods_searched']} "
                f"periods x {len(DURATIONS)} durations. An injection is 'recovered' when |P_rec - P0|/P0 < {PERIOD_TOL} AND "
                f"|depth_rec - depth_inj|/depth_inj < {DEPTH_TOL}. Completeness is recovered/n per depth with binomial error "
                f"sqrt(p(1-p)/n); depths at 50% and 90% completeness are linearly interpolated on the depth grid; radii use "
                f"Rp = R* sqrt(depth) with R* = {st_rad} R_sun and 1 R_sun = 109.076 R_earth."
            ),
            inputs={
                "curve": "planet_present (real pi Men c transits left in the light curve)",
                "period_days": p0, "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM,
                "n_injections_per_depth": int(n_injections), "seed": int(seed), "n_periods_searched": ir["n_periods_searched"],
                "period_grid_days": [float(MIN_PERIOD), float(MAX_PERIOD)],
                "durations_days": [float(x) for x in DURATIONS],
                "recovery_criterion": {"period_tol_relative": PERIOD_TOL, "depth_tol_relative": DEPTH_TOL},
            },
            result={
                "completeness_table": table,
                "threshold_50": th50,
                "threshold_90": th90,
                "real_planet": real_planet,
                "n_injections_total": len(rows),
            },
            interpretation=(
                f"With the real planet present, completeness rises from {table[0]['completeness']*100:.0f}% at "
                f"{table[0]['depth_inj_ppm']:.0f} ppm to {table[-1]['completeness']*100:.0f}% at {table[-1]['depth_inj_ppm']:.0f} ppm. "
                f"The 50% completeness depth is {th50_txt}, and the 90% completeness depth is {th90_txt}. At the planet's own "
                f"depth (270 ppm bin) {bin_270['n_recovered']} of {bin_270['n']} injections are recovered "
                f"({bin_270['completeness']*100:.0f}%); interpolated at the archive depth ({depth_arch_ppm:.1f} ppm) completeness "
                f"is {comp_at_archive*100:.0f}% and at the BLS depth ({bls_full['depth_ppm']:.1f} ppm) it is "
                f"{comp_at_bls*100:.0f}%. At injected depths of 50-150 ppm the mean recovered depth stays near "
                f"{table[0]['mean_depth_rec_ppm']:.0f} ppm: the search is finding the real pi Men c signal already present in the "
                f"light curve rather than the shallower injection, so the low-depth part of this curve reflects competition "
                f"with the real planet. The calibrated statement for the real detection is therefore: a 270 ppm signal at "
                f"P = {p0:.4f} d and {dur_arch_h} h duration is recovered in {bin_270['n_recovered']} of {bin_270['n']} "
                f"injections in this sector"
                + (f", and the search falls to 50% completeness for an additional transit train at roughly "
                   f"{th50['depth_ppm']:.0f} ppm (Rp ~ {th50['rp_rearth']:.2f} R_earth)." if th50["reached"]
                   else "; the 50% completeness threshold was not reached within the tested depth grid.")
            ),
            caveats=[
                "PLANET PRESENT: the real pi Men c signal (267.6 ppm) remains in the light curve for every injection; at injected depths below ~200 ppm BLS usually recovers the real planet instead of the injection, so the low-depth completeness is not the sensitivity to an independent co-periodic second planet. The planet-removed calibration (next) addresses this.",
                "Box transits are injected with the archive duration and no limb darkening or ingress/egress; a real limb-darkened transit of the same (Rp/R*)^2 has slightly different shape and BLS depth.",
                "Only one sector and one period (P0 = 6.268 d) are calibrated in the main grid; the small period probe below is coarse.",
                "With 10 injections per depth the binomial error is up to 16 percentage points (at p = 0.5), and 0/10 or 10/10 bins have zero binomial error but a 95% confidence interval spanning roughly 0-30% or 70-100% (rule of three).",
                "The recovery criterion tests period and depth agreement with the injected signal; it does not by itself calibrate false alarms from systematics at unrelated periods.",
            ],
            evidence=[ev_ir, ev_summary, ev_planet, ev_lc],
            explanation_keys=["bls", "transit_depth", "transit_snr", "transit_model", "limb_darkening"],
        )

        # ------------------------------------------------------------------ 7. build planet-removed light curve
        masked = pl.mask_planet_transits(t_rel, flux, err, P, t0_rel, dur_inj, margin_factor=MASK_MARGIN_FACTOR)
        mask_stats = {k: v for k, v in masked.items() if not isinstance(v, np.ndarray)}
        t_rem, flux_rem, err_rem = masked["time"], masked["flux"], masked["err"]

        bls_removed = pl.search_bls(t_rem, flux_rem, err_rem, min_period=MIN_PERIOD, max_period=MAX_PERIOD,
                                    durations=DURATIONS, frequency_factor=FREQUENCY_FACTOR)
        bls_removed.pop("bls_object")

        log.step(
            "mask_planet",
            "Mask the real pi Men c transits to build the planet-removed light curve",
            why=(
                "The planet-present curve is limited at low depths by the real pi Men c transits themselves. To measure the "
                "intrinsic, planet-free sensitivity of the same search on the same data, we build a planet-removed copy of "
                "the light curve by cutting out every cadence within a padded window around the predicted pi Men c transit "
                "mid-times. Masked cadences are removed from the arrays entirely (never injected into), so the only periodic "
                "transit train at P0 in the planet-removed light curve is the synthetic one."
            ),
            how=(
                f"Using the baseline BLS ephemeris (P = {P:.6f} d, t0 = {t0_rel:.6f} d relative to the first clean cadence) "
                f"and the archive transit duration {dur_inj:.6f} d ({dur_arch_h} h), remove every cadence whose phase-folded "
                f"time from mid-transit satisfies |phase x P| <= duration/2 + {MASK_MARGIN_FACTOR} x cadence = "
                f"{mask_stats['half_window_days']:.6f} d (cadence = {mask_stats['cadence_days']:.7f} d, margin = "
                f"{mask_stats['margin_days']:.6f} d). The kept TIME, PDCSAP flux and error arrays are passed to the identical "
                f"BLS grid and injection-recovery driver; the BLS helpers also drop any non-finite cadences defensively. A "
                f"baseline BLS is then run on the planet-removed light curve to record what remains."
            ),
            inputs={
                "period_days": P, "t0_rel_days": t0_rel, "duration_days": dur_inj,
                "margin_factor": MASK_MARGIN_FACTOR, "cadence_days": mask_stats["cadence_days"],
                "n_before": mask_stats["n_before"],
            },
            result={
                "mask": mask_stats,
                "bls_on_planet_removed": {
                    "period": bls_removed["period"], "depth_ppm": bls_removed["depth_ppm"],
                    "depth_err_ppm": bls_removed["depth_err_ppm"], "snr": bls_removed["snr"],
                    "duration_days": bls_removed["duration_days"], "transit_time": bls_removed["transit_time"],
                    "power": bls_removed["power"], "top_peaks": bls_removed["top_peaks"],
                },
            },
            interpretation=(
                f"Masking removes {mask_stats['n_masked']} of {mask_stats['n_before']} clean cadences "
                f"({mask_stats['mask_percent']:.2f}% of the light curve) across {mask_stats['n_transits_in_span']} predicted "
                f"transits, leaving {mask_stats['n_after']} cadences. The baseline is unchanged at "
                f"{mask_stats['baseline_after_days']:.2f} d (no transit falls at the array edges), and the overall RMS drops "
                f"from {mask_stats['scatter_ppm_before']:.1f} ppm to {mask_stats['scatter_ppm_after']:.1f} ppm because the "
                f"transit dips themselves are removed. Re-running the local BLS on the planet-removed light curve no longer "
                f"finds pi Men c at P0: the strongest remaining peak is P = {bls_removed['period']:.4f} d, box duration "
                f"{bls_removed['duration_days']*24:.2f} h, depth {bls_removed['depth_ppm']:.1f} ppm with formal depth SNR "
                f"{bls_removed['snr']:.1f}. This feature was already the third-strongest peak in the baseline search; it is a "
                f"correlated-noise/systematic structure in the PDCSAP light curve rather than a planet, and it sets the "
                f"background against which shallow injections at P0 must compete."
            ),
            caveats=[
                f"Masking removes {mask_stats['mask_percent']:.2f}% of the cadences (all cadences in the transit windows), which slightly reduces the effective in-transit coverage and SNR of the light curve relative to an ideal planet-free observation.",
                "The mask is defined from the baseline BLS ephemeris (P, t0) and the archive duration; it removes the transit cores plus a small margin, so any low-level out-of-transit baseline variation or systematic correlated with transit times is also removed.",
                "Removing the transits lowers the measured scatter but leaves the correlated noise and systematics of the sector intact; as the baseline search on the removed light curve shows, a ~100 ppm, ~4.4 h residual feature at P ~ 6.72 d remains.",
                "The planet-removed light curve is a synthetic construct for calibration only; it is not a physical model of a planet-free star and would not be used for a discovery claim.",
            ],
            evidence=[ev_lc, ev_planet],
            explanation_keys=["bls", "transit_snr", "caveats_general"],
        )

        # ------------------------------------------------------------------ 8. injection-recovery: PLANET REMOVED
        periods_rem = pl.compute_bls_periods(t_rem, DURATIONS, MIN_PERIOD, MAX_PERIOD, FREQUENCY_FACTOR)
        ir_rem = pl.run_injection_recovery(
            t_rem, flux_rem, err_rem,
            depths_ppm=INJECTION_DEPTHS_PPM, n_injections=n_injections, period=p0, duration=dur_inj, seed=seed,
            periods=periods_rem, durations=DURATIONS, period_tol=PERIOD_TOL, depth_tol=DEPTH_TOL,
        )
        rows_rem = ir_rem["rows"]
        table_rem, th50_rem, th90_rem, real_planet_rem = _curve_summary(
            rows_rem, INJECTION_DEPTHS_PPM, st_rad, bls_full["depth_ppm"], depth_arch_ppm, rp_arch)
        depths_rem_arr = [r["depth_inj_ppm"] for r in table_rem]
        comp_rem_arr = [r["completeness"] for r in table_rem]
        comp_rem_err_arr = [r["completeness_err"] for r in table_rem]
        table_rem_md = _curve_md_rows(table_rem)
        bin_270_rem = min(table_rem, key=lambda r: abs(r["depth_inj_ppm"] - 270.0))

        th50_rem_txt = _threshold_text(th50_rem)
        th90_rem_txt = _threshold_text(th90_rem)
        th50_rem_short = _threshold_short(th50_rem)
        th90_rem_short = _threshold_short(th90_rem)

        removed_csv_bytes = pl.rows_to_csv_bytes(rows_rem, CSV_COLUMNS)
        ev_ir_rem = store.add(
            f"[Planet removed] Injection-recovery table for the transit-masked TESS sector {sector} light curve of TIC {TIC} "
            f"({mask_stats['n_masked']} cadences, {mask_stats['mask_percent']:.2f}%, masked within +/-"
            f"{mask_stats['half_window_days']:.6f} d of the baseline BLS mid-transit times): {len(rows_rem)} synthetic box "
            f"transits ({len(INJECTION_DEPTHS_PPM)} depths x {n_injections} random epochs, seed {seed}) at P = {p0:.6f} d, "
            f"duration = {dur_inj:.6f} d; recovered by the identical local BLS search; 50% completeness at {th50_rem_txt}; "
            f"90% completeness at {th90_rem_txt}.",
            "tess_spoc", raw_bytes=removed_csv_bytes, raw_name="injection_recovery_table_planet_removed.csv",
            query={
                "curve": "planet_removed", "seed": int(seed), "n_injections": int(n_injections), "period_days": p0,
                "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM,
                "mask_rule": mask_stats["rule"], "mask_period_days": mask_stats["period_days"],
                "mask_t0_days": mask_stats["t0_days"], "mask_margin_factor": MASK_MARGIN_FACTOR,
                "mask_half_window_days": mask_stats["half_window_days"],
                "n_masked": mask_stats["n_masked"], "n_after": mask_stats["n_after"],
                "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
                "durations_days": [float(x) for x in DURATIONS], "frequency_factor": FREQUENCY_FACTOR,
                "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25",
            },
            excerpt="\n".join(removed_csv_bytes.decode("utf-8").splitlines()[:4]),
            interpretation=(
                "This table is the per-injection evidence for the PLANET-REMOVED (planet-free sensitivity) calibration: one "
                "row per injection into the transit-masked light curve with the injected depth, the random mid-transit epoch "
                "t0 (days relative to the first clean cadence; identical to the planet-present epochs for the same seed), the "
                "BLS-recovered period P_rec, the BLS box depth, the BLS depth SNR and the recovery flag. Because the real "
                "pi Men c transits have been cut out and no injection lands in a masked gap, the recovered depth reflects "
                "the injected transit alone, so this table gives the intrinsic sensitivity of the search in this light curve."
            ),
            caveats=(
                f"The mask removes {mask_stats['mask_percent']:.2f}% of the cadences, slightly reducing the effective baseline "
                f"coverage and SNR. The planet-removed light curve still contains the sector's correlated noise and "
                f"systematics: at injected depths of 50-100 ppm the BLS search locks onto a residual ~100 ppm feature at "
                f"P ~ 6.72 d (the strongest peak of the masked light curve) rather than the injection, so those depths are "
                f"counted as not recovered. The table is deterministic for the fixed seed 42 and n_injections."
            ),
            tags=["injection-recovery", "completeness", "sensitivity", "planet-removed", "computed-evidence"],
        )

        removed_summary_payload = {
            "curve": "planet_removed",
            "period_days": p0,
            "duration_days": dur_inj,
            "stellar_radius_rsun": st_rad,
            "seed": int(seed),
            "n_injections": int(n_injections),
            "depths_ppm": [float(d) for d in INJECTION_DEPTHS_PPM],
            "period_grid_days": [float(MIN_PERIOD), float(MAX_PERIOD)],
            "n_periods_searched": ir_rem["n_periods_searched"],
            "durations_days": [float(x) for x in DURATIONS],
            "frequency_factor": FREQUENCY_FACTOR,
            "recovery_criterion": {
                "period_tol_relative": PERIOD_TOL, "depth_tol_relative": DEPTH_TOL,
                "definition": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25",
            },
            "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
            "mask": mask_stats,
            "completeness_table": table_rem,
            "threshold_50": th50_rem,
            "threshold_90": th90_rem,
            "real_planet_reference": real_planet_rem,
        }
        removed_summary_bytes = json.dumps(to_jsonable(removed_summary_payload), indent=2, ensure_ascii=False).encode("utf-8")
        ev_summary_rem = store.add(
            f"[Planet removed] Completeness summary for the transit-masked TIC {TIC} (sector {sector}) light curve: 50% "
            f"completeness at {th50_rem_txt}; 90% completeness at {th90_rem_txt}; real planet depth bin recovered in "
            f"{bin_270_rem['n_recovered']}/{bin_270_rem['n']} injections.",
            "tess_spoc", raw_bytes=removed_summary_bytes, raw_name="injection_completeness_summary_planet_removed.json",
            query={
                "curve": "planet_removed", "seed": int(seed), "n_injections": int(n_injections), "period_days": p0,
                "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM, "stellar_radius_rsun": st_rad,
                "mask_rule": mask_stats["rule"], "n_masked": mask_stats["n_masked"], "n_after": mask_stats["n_after"],
                "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
            },
            excerpt=removed_summary_bytes.decode("utf-8")[:1200],
            interpretation=(
                "The planet-removed summary JSON condenses the masked-light-curve per-injection table into the planet-free "
                "completeness curve (n, recovered, completeness, binomial error, mean recovered depth and SNR, planet radius "
                "per depth), the interpolated 50% and 90% completeness thresholds with their radius conversions, the exact "
                "transit-masking rule and mask statistics, and the position of the real pi Men c depth on this curve for "
                "reference. It is the machine-readable companion to the planet-removed CSV table."
            ),
            caveats=(
                "Binomial errors sqrt(p(1-p)/n) are 0 at p=0 or p=1 by construction; with n=10 the 95% confidence interval is "
                "not zero there (rule of three). Linear interpolation between depth grid points does not add uncertainty from "
                "the coarse grid spacing. The planet-removed curve calibrates this sector's masked light curve, not an "
                "idealised planet-free star."
            ),
            tags=["injection-recovery", "completeness", "summary", "planet-removed", "computed-evidence"],
        )

        log.step(
            "injection_recovery_planet_removed",
            "PLANET REMOVED: run the identical injection-recovery grid on the transit-masked light curve (planet-free sensitivity)",
            why=(
                "The planet-present curve mixes the detectability of an injected transit with competition from the real "
                "pi Men c transits. Repeating the identical experiment on the planet-removed light curve isolates the "
                "intrinsic sensitivity of the search: with the real planet's transits cut out, completeness as a function of "
                "depth measures the minimum detectable transit depth and planet radius this light curve and BLS search can "
                "achieve at P0. Comparing the two curves quantifies how much of the planet-present limit was caused by the "
                "real planet itself versus the sector's noise and systematics."
            ),
            how=(
                f"Same grid and settings as the planet-present run, applied to the {mask_stats['n_after']}-cadence "
                f"planet-removed light curve: depths {', '.join(str(int(d)) for d in INJECTION_DEPTHS_PPM)} ppm x "
                f"{n_injections} injections, seed {seed} (the same random epochs t0 as the planet-present run, paired), box "
                f"duration {dur_inj:.6f} d, period P0 = {p0:.6f} d, identical local BLS grid "
                f"({ir_rem['n_periods_searched']} periods from {MIN_PERIOD} to {MAX_PERIOD} d x {len(DURATIONS)} durations, "
                f"likelihood objective) rebuilt on the masked timestamps, and the same recovery criterion "
                f"(|P_rec - P0|/P0 < {PERIOD_TOL} AND |depth_rec - depth_inj|/depth_inj < {DEPTH_TOL}). Injections only touch "
                f"kept cadences; masked gaps are absent from the arrays and are never injected into. Completeness = "
                f"recovered/n with binomial error sqrt(p(1-p)/n); 50% and 90% depths are linearly interpolated on the depth "
                f"grid and converted to Rp with R* = {st_rad} R_sun."
            ),
            inputs={
                "curve": "planet_removed (transit-masked light curve; planet-free sensitivity)",
                "n_points": mask_stats["n_after"], "mask": mask_stats,
                "period_days": p0, "duration_days": dur_inj, "depths_ppm": INJECTION_DEPTHS_PPM,
                "n_injections_per_depth": int(n_injections), "seed": int(seed),
                "n_periods_searched": ir_rem["n_periods_searched"],
                "period_grid_days": [float(MIN_PERIOD), float(MAX_PERIOD)],
                "durations_days": [float(x) for x in DURATIONS],
                "recovery_criterion": {"period_tol_relative": PERIOD_TOL, "depth_tol_relative": DEPTH_TOL},
            },
            result={
                "completeness_table": table_rem,
                "threshold_50": th50_rem,
                "threshold_90": th90_rem,
                "real_planet_reference": real_planet_rem,
                "n_injections_total": len(rows_rem),
            },
            interpretation=(
                f"With the real planet removed, completeness rises from {table_rem[0]['completeness']*100:.0f}% at "
                f"{table_rem[0]['depth_inj_ppm']:.0f} ppm to {table_rem[-1]['completeness']*100:.0f}% at "
                f"{table_rem[-1]['depth_inj_ppm']:.0f} ppm. The 50% completeness depth is {th50_rem_txt}, and the 90% "
                f"completeness depth is {th90_rem_txt}. At injected depths of 50-100 ppm the mean recovered depth is "
                f"{table_rem[0]['mean_depth_rec_ppm']:.0f}-{table_rem[2]['mean_depth_rec_ppm']:.0f} ppm with recovered period "
                f"near {bls_removed['period']:.3f} d: the search is locking onto the residual ~{bls_removed['depth_ppm']:.0f} ppm, "
                f"{bls_removed['duration_days']*24:.1f} h correlated-noise feature at P ~ {bls_removed['period']:.2f} d rather "
                f"than the injection, so those shallow bins are not recovered. From 150 ppm upward the injection at P0 "
                f"competes successfully ({table_rem[3]['n_recovered']}/{table_rem[3]['n']} at 150 ppm, "
                f"{table_rem[4]['n_recovered']}/{table_rem[4]['n']} at 200 ppm, {bin_270_rem['n_recovered']}/{bin_270_rem['n']} "
                f"at 270 ppm and above). Compared with the planet-present curve (50% at {th50_short}; 90% at {th90_short}), "
                f"removing the planet lowers the 50% threshold to {th50_rem_short} and the 90% threshold to "
                f"{th90_rem_short}. The real pi Men c depth (270 ppm bin) sits at "
                f"{bin_270_rem['completeness']*100:.0f}% completeness on the planet-removed curve as well "
                f"({bin_270_rem['n_recovered']}/{bin_270_rem['n']} injections)."
            ),
            caveats=[
                f"PLANET REMOVED: the mask removes {mask_stats['mask_percent']:.2f}% of the cadences (all cadences in the transit windows), slightly reducing the effective baseline coverage and SNR relative to an ideal planet-free observation.",
                "The planet-removed light curve still contains the sector's real correlated noise and systematics; the residual ~100 ppm, ~4.4 h feature at P ~ 6.72 d limits recovery of injections shallower than ~150 ppm and is the main reason the planet-free thresholds are not lower.",
                "Box transits are injected with the archive duration and no limb darkening or ingress/egress; the depth-to-radius conversion Rp = R* sqrt(depth) is therefore approximate.",
                "Only one sector and one period (P0 = 6.268 d) are calibrated in the main grid; the small period probe below is coarse and was run on the planet-present light curve.",
                "With 10 injections per depth the binomial error is up to 16 percentage points; 0/10 and 10/10 bins have zero binomial error by construction but 95% confidence intervals of roughly 0-30% and 70-100% (rule of three).",
                "The recovery criterion tests period and depth agreement with the injected signal; it does not by itself calibrate false alarms from systematics at unrelated periods.",
            ],
            evidence=[ev_ir_rem, ev_summary_rem, ev_planet, ev_lc],
            explanation_keys=["bls", "transit_depth", "transit_snr", "transit_model", "limb_darkening", "caveats_general"],
        )

        # ------------------------------------------------------------------ 9. period-dependence probe (planet present)
        probe_periods = [3.0, p0, 10.0]
        probe = pl.run_period_probe(
            t_rel, flux, err,
            probe_periods=probe_periods, depths_ppm=PROBE_DEPTHS_PPM, n_injections=PROBE_N_INJECTIONS,
            duration=dur_inj, seed=seed, durations=DURATIONS, half_width_frac=PROBE_HALF_WIDTH,
            frequency_factor=FREQUENCY_FACTOR, period_tol=PERIOD_TOL, depth_tol=DEPTH_TOL,
        )
        probe_csv_bytes = pl.rows_to_csv_bytes(probe["rows"], PROBE_CSV_COLUMNS)
        probe_txt = "; ".join(
            f"P={s['period_inj_days']:.3f} d, {s['depth_inj_ppm']:.0f} ppm: {s['n_recovered']}/{s['n']}"
            for s in probe["summary"]
        )
        ev_probe = store.add(
            f"Period-dependence probe (planet present) for TIC {TIC} (sector {sector}): {len(probe['rows'])} injections at "
            f"periods {', '.join(f'{p:.3f}' for p in probe_periods)} d x depths "
            f"{', '.join(str(int(d)) for d in PROBE_DEPTHS_PPM)} ppm x {PROBE_N_INJECTIONS} injections (seed {seed}): {probe_txt}.",
            "tess_spoc", raw_bytes=probe_csv_bytes, raw_name="injection_period_probe_table.csv",
            query={
                "curve": "planet_present", "seed": int(seed), "n_injections": PROBE_N_INJECTIONS,
                "probe_periods_days": probe_periods, "depths_ppm": PROBE_DEPTHS_PPM, "duration_days": dur_inj,
                "half_width_frac": PROBE_HALF_WIDTH, "durations_days": [float(x) for x in DURATIONS],
                "bls": "astropy BoxLeastSquares likelihood objective, local period grid P*(1 +/- 0.10)",
                "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25",
            },
            excerpt="\n".join(probe_csv_bytes.decode("utf-8").splitlines()[:4]),
            interpretation=(
                "This small side experiment checks whether completeness at fixed depth depends on orbital period within the "
                "same sector, using the planet-present light curve. Each trial period uses its own local BLS grid "
                "P*(1 +/- 10%) and the same injected duration, depths and recovery criterion as the main experiment. Fewer "
                "transits fit in the sector at longer periods and the real planet's P/2 harmonic at 3.134 d lies inside the "
                "P = 3.0 d search window, so differences across periods probe both geometric (number of transits) and alias "
                "effects."
            ),
            caveats=(
                "Only 3 injections per (period, depth) cell: completeness is quantised in steps of 1/3 (33 percentage points) "
                "and is a qualitative probe, not a calibrated completeness function. The probe was run on the planet-present "
                "light curve only; the main curves are calibrated at P0 = 6.268 d only."
            ),
            tags=["injection-recovery", "period-dependence", "probe", "computed-evidence"],
        )

        probe_rows_md = []
        for p_inj in probe_periods:
            row = [f"{p_inj:.3f}"]
            for d_ppm in PROBE_DEPTHS_PPM:
                s = next(x for x in probe["summary"]
                         if abs(x["period_inj_days"] - float(p_inj)) < 1e-9 and abs(x["depth_inj_ppm"] - float(d_ppm)) < 1e-9)
                row.append(f"{s['n_recovered']}/{s['n']} ({s['completeness']*100:.0f}%)")
            probe_rows_md.append(row)

        log.step(
            "period_probe",
            "Probe how completeness depends on orbital period (3.0, 6.27 and 10.0 d) with the planet present",
            why=(
                "The main completeness curves are calibrated only at the period of pi Men c. Whether the same depth is "
                "equally recoverable at a shorter or longer period depends on how many transits fit in the 28.8-day sector, "
                "on the trial-duration grid and on period aliases. A small probe at three periods quantifies the size of that "
                "period dependence without turning the run into a full two-dimensional survey simulation."
            ),
            how=(
                f"{PROBE_N_INJECTIONS} injections per cell at periods {', '.join(f'{p:.3f}' for p in probe_periods)} d and depths "
                f"{', '.join(str(int(d)) for d in PROBE_DEPTHS_PPM)} ppm ({len(probe['rows'])} injections total), seed {seed}, "
                f"on the planet-present light curve. For each period a local BLS grid P*(1 +/- {PROBE_HALF_WIDTH*100:.0f}%) is "
                f"built once and reused; the injected duration ({dur_inj:.6f} d) and the recovery criterion are identical to "
                f"the main experiments."
            ),
            inputs={
                "curve": "planet_present", "probe_periods_days": probe_periods, "depths_ppm": PROBE_DEPTHS_PPM,
                "n_injections_per_cell": PROBE_N_INJECTIONS, "seed": int(seed),
                "period_grids_days": probe["period_grids_days"],
            },
            result={"summary": probe["summary"], "n_injections_total": len(probe["rows"])},
            interpretation=(
                f"Recovery counts (out of {PROBE_N_INJECTIONS} injections per cell): {probe_txt}. "
                f"At P0 = {p0:.3f} d the probe agrees with the main planet-present experiment's high completeness at 300 and "
                f"450 ppm. Shorter and longer periods differ because the number of transits per sector changes and, at "
                f"3.0 d, the real planet's P/2 harmonic at ~3.134 d competes with shallow injections inside the search "
                f"window. These numbers are indicative only (3 injections per cell)."
            ),
            caveats=[
                "Three injections per cell give 33-percentage-point granularity; no threshold interpolation is attempted for the probe.",
                "The local search window at P = 3.0 d (2.7-3.3 d) contains the P/2 harmonic of pi Men c at 3.134 d, so low recovery there reflects alias competition as well as fewer transits.",
                "The real planet remains in the light curve for all probe injections, exactly as in the planet-present grid; the probe was not repeated on the planet-removed light curve.",
            ],
            evidence=[ev_probe, ev_lc],
            explanation_keys=["period_alias", "bls", "caveats_general"],
        )

        # ------------------------------------------------------------------ 10. plot
        plot_path = run_dir / "artifacts" / "completeness_curve.png"
        pl.make_completeness_comparison_plot(
            plot_path, depths_arr, comp_arr, comp_err_arr, comp_rem_arr, comp_rem_err_arr,
            real_depth_ppm=bls_full["depth_ppm"],
            thresholds_present={"50": th50, "90": th90},
            thresholds_removed={"50": th50_rem, "90": th90_rem},
            stellar_radius_rsun=st_rad,
            title=(f"TESS sector {sector} injection-recovery completeness at P = {p0:.4f} d (pi Men c; "
                   f"{n_injections} injections/depth, seed {seed})"),
            real_depth_label=(f"pi Men c: BLS depth {bls_full['depth_ppm']:.0f} ppm "
                              f"(archive {depth_arch_ppm:.0f} ppm)"),
            present_title="Planet present — additional transit train at P0 alongside pi Men c",
            removed_title=(f"Planet removed — planet-free sensitivity ({mask_stats['n_masked']} cadences, "
                           f"{mask_stats['mask_percent']:.2f}%, masked)"),
        )

        # ------------------------------------------------------------------ 11. report
        findings_headers = ["Injected depth (ppm)", "Rp (R_earth)",
                            "Planet present: recovered", "Planet present: completeness",
                            "Planet removed: recovered", "Planet removed: completeness"]
        findings_rows = []
        for rp_row, rr_row in zip(table, table_rem):
            findings_rows.append([
                f"{rp_row['depth_inj_ppm']:.0f}", f"{rp_row['rp_rearth']:.2f}",
                f"{rp_row['n_recovered']}/{rp_row['n']}", f"{rp_row['completeness']*100:.0f}%",
                f"{rr_row['n_recovered']}/{rr_row['n']}", f"{rr_row['completeness']*100:.0f}%",
            ])
        detail_headers = ["Injected depth (ppm)", "Rp (R_earth)", "Injections", "Recovered", "Completeness",
                          "Mean recovered depth (ppm)", "Mean BLS SNR"]

        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"Two injection-recovery calibrations on the TESS SPOC 2-minute PDCSAP light curve of TIC {TIC} "
            f"(sector {sector}, {clean_stats['n_clean']} clean cadences, {clean_stats['baseline_days']:.2f} d baseline) calibrate "
            f"the same local BLS search that recovers **{PLANET}** at **P = {P:.6f} d** (archive {p0:.6f} d), box depth "
            f"**{bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f} ppm** and depth SNR **{bls_full['snr']:.1f}**. "
            f"**Planet present** (light curve as delivered, real pi Men c transits retained): {len(rows)} synthetic box "
            f"transits ({len(INJECTION_DEPTHS_PPM)} depths x {n_injections} random epochs, seed {seed}) at P0 = {p0:.6f} d and "
            f"duration {dur_arch_h} h give 50% completeness at **{th50_short}** and 90% completeness at **{th90_short}**; the "
            f"real 270 ppm depth bin is recovered in **{bin_270['n_recovered']}/{bin_270['n']} ({bin_270['completeness']*100:.0f}%)** "
            f"of injections. **Planet removed** (planet-free sensitivity: {mask_stats['n_masked']} cadences, "
            f"{mask_stats['mask_percent']:.2f}% of the light curve, masked within +/-{mask_stats['half_window_days']:.6f} d of the "
            f"baseline BLS mid-transit times, leaving {mask_stats['n_after']} cadences): the identical grid gives 50% "
            f"completeness at **{th50_rem_short}** and 90% completeness at **{th90_rem_short}**; the real 270 ppm depth bin is "
            f"recovered in {bin_270_rem['n_recovered']}/{bin_270_rem['n']} ({bin_270_rem['completeness']*100:.0f}%) injections. "
            f"Removing the planet lowers the 50% threshold from {th50_short} to {th50_rem_short} and the 90% threshold from "
            f"{th90_short} to {th90_rem_short}; the planet-free gain is limited by a residual "
            f"~{bls_removed['depth_ppm']:.0f} ppm, {bls_removed['duration_days']*24:.1f} h correlated-noise/systematic feature at "
            f"P ~ {bls_removed['period']:.2f} d (formal SNR {bls_removed['snr']:.0f}), which becomes the strongest peak once the "
            f"planet is masked. The calibrated meaning of the SNR {bls_full['snr']:.0f} detection is that a pi Men c-like "
            f"transit at 6.27 d in this sector is recovered essentially every time, while the intrinsic planet-free sensitivity "
            f"of this light curve and search reaches 50%/90% completeness at {th50_rem_short} / {th90_rem_short}."
        )
        rep.findings_table(findings_headers, findings_rows)

        rep.section("Target, archive reference values and TESS light curve", (
            md_table(
                ["Field", "Value (NASA Exoplanet Archive pscomppars)"],
                [["Planet / host", f"{planet['pl_name']} / {planet['hostname']} (TIC {TIC})"],
                 ["RA, Dec (deg)", f"{planet['ra']:.5f}, {planet['dec']:.5f}"],
                 ["Orbital period P0 (d)", f"{planet['pl_orbper']}"],
                 ["Transit depth", f"{planet['pl_trandep']} % = {depth_arch_ppm:.2f} ppm"],
                 ["Transit duration", f"{planet['pl_trandur']} h = {dur_inj:.6f} d"],
                 ["Rp (archive) / Rp/R*", f"{planet['pl_rade']} R_earth / {planet.get('pl_ratror')}"],
                 ["Stellar radius R*", f"{planet['st_rad']} R_sun"],
                 ["T_eff / V mag", f"{planet.get('st_teff')} K / {planet.get('sy_vmag')} mag"],
                 ["Discovery", f"{planet.get('disc_facility')} ({planet.get('discoverymethod')})"],
                 ])
            + f"\n\nEvidence: {ev_planet.link_md()} (archive row), {ev_mast.link_md()} (MAST product list), "
              f"{ev_lc.link_md()} (FITS light curve). Selected product: `{chosen['dataURL']}` (sector {sector})."
            + "\n\n**Light-curve preparation**\n\n" + rep.key_values({
                "Raw cadences": clean_stats["n_raw"],
                "After QUALITY==0 and finite-value cuts": clean_stats["n_after_quality"],
                "After 5-sigma MAD outlier clipping": clean_stats["n_clean"],
                "Baseline (d)": f"{clean_stats['baseline_days']:.3f}",
                "Cadence (min)": f"{clean_stats['cadence_minutes']:.2f}",
                "Scatter per 2-min cadence (ppm)": f"{clean_stats['scatter_ppm_per_cadence']:.1f}",
                "Scatter of 1-hour bins (ppm)": f"{clean_stats['scatter_ppm_1h_binned']:.1f}",
                "CROWDSAP / TESSMAG / TIMEDEL": f"{meta.get('CROWDSAP')} / {meta.get('TESSMAG')} / {meta.get('TIMEDEL')} d",
            })
            + "\n\n" + explain("pdcsap").markdown() + "\n\n" + explain("tess_spoc").markdown()
        ))

        peak_rows = [[i + 1, f"{pk['period']:.5f}", f"{pk['power']:.1f}", f"{pk['duration']*24:.2f}",
                      f"{pk['depth']*1e6:.1f}"] for i, pk in enumerate(bls_full["top_peaks"])]
        alias_rows = [[label, f"{alias[label]['period_days']:.5f}", f"{alias[label]['depth_ppm']:.1f}",
                       f"{alias[label]['depth_snr']:.1f}", alias[label]["n_transits"]]
                      for label in ("P_over_2", "P", "P_times_2")]
        rep.section("Baseline transit search with BLS", (
            rep.key_values({
                "Period grid": f"{bls_full['n_periods_searched']} periods from {bls_full['period_range_days'][0]:.3f} to {bls_full['period_range_days'][1]:.3f} d (frequency_factor={FREQUENCY_FACTOR})",
                "Durations tried (h)": ", ".join(f"{d*24:.1f}" for d in bls_full["durations_days"]),
                "Best period (d)": f"{P:.6f} (archive {p0:.6f}; difference {period_diff_ppm:+.0f} ppm)",
                "BLS box depth (ppm)": f"{bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f} (archive {depth_arch_ppm:.1f}; ratio {depth_ratio:.3f})",
                "Duration (h)": f"{dur_bls*24:.2f} (archive {dur_arch_h:.2f})",
                "BLS power / depth SNR": f"{bls_full['power']:.1f} / {bls_full['snr']:.1f}",
                "Mid-transit (BTJD)": f"{t0_btjd:.4f}",
                "Rp from BLS depth / archive depth (R_earth)": f"{radius_bls['rp_rearth']:.2f} / {radius_arch['rp_rearth']:.2f} (archive {rp_arch:.2f})",
            })
            + "\n\n**Top distinct BLS peaks**\n\n" + md_table(["#", "Period (d)", "Power", "Duration (h)", "Depth (ppm)"], peak_rows)
            + "\n\n**Period-alias check (P/2, P, 2P)**\n\n"
            + md_table(["Harmonic", "Period (d)", "Box depth (ppm)", "Depth SNR", "Transits"], alias_rows)
            + "\n\n" + explain("bls").markdown() + "\n\n" + explain("period_alias").markdown()
        ))

        rep.section("Injection-recovery method (two calibrations)", (
            "The aim is to measure the **completeness** of the identical BLS search as a function of transit depth at the "
            "candidate period. Two complementary calibrations are run with the same depths, epochs, grid and recovery "
            "criterion:\n\n"
            "- **Planet present** (curve A): the light curve is used as delivered, so the real pi Men c transits remain in "
            "every injected copy. Completeness measures the detectability of an *additional* transit train at P0 alongside "
            "the known planet.\n"
            "- **Planet removed** (curve B): the real pi Men c transits are cut out of the light curve at the baseline BLS "
            "ephemeris (see the masking section below) before any injection. Completeness then measures the intrinsic, "
            "*planet-free* sensitivity of this light curve and search, i.e. the minimum detectable depth and planet radius "
            "at P0.\n\n"
            "Because both runs use the same seed, each injected transit in curve B is at the same epoch t0 as its partner in "
            "curve A (paired design), so the difference between the curves is caused by the presence of the real planet and "
            "the mask, not by different random phases. The procedure for each injection is:\n\n"
            f"1. **Choose an epoch.** Draw a mid-transit epoch t0 uniformly in [0, P0) from `numpy.random.default_rng({seed})`, "
            "so every injection lands at a different phase relative to the real transits (and, for curve B, relative to the "
            "masked transit windows).\n"
            f"2. **Inject a box transit.** Subtract a rectangular dip of depth d (one of "
            f"{', '.join(str(int(x)) for x in INJECTION_DEPTHS_PPM)} ppm), duration {dur_inj:.6f} d (the archive duration "
            f"{dur_arch_h} h), and period P0 = {p0:.6f} d from a copy of the cleaned PDCSAP flux (or of the planet-removed "
            "flux for curve B). Masked cadences are absent from the curve-B arrays, so injections never land in masked gaps.\n"
            "3. **Re-run the identical search.** Evaluate `BoxLeastSquares.power` with the likelihood objective on the same "
            f"precomputed grid ({ir['n_periods_searched']} periods from {MIN_PERIOD} to {MAX_PERIOD} d x durations "
            f"{', '.join(f'{x*24:.1f}' for x in DURATIONS)} h) and the same normalised errors.\n"
            "4. **Apply the recovery criterion.** An injection counts as recovered when the best BLS period is within 1% of "
            "P0 **and** the best box depth is within 25% of the injected depth. The depth tolerance allows for the fact that "
            "the injected duration (0.1237 d) falls between trial durations (0.12 and 0.15 d) and for noise.\n"
            "5. **Measure completeness.** For each depth, completeness = recovered / n_injections, with binomial uncertainty "
            "sqrt(p(1-p)/n) (zero at p = 0 or 1 by construction). The depths at 50% and 90% completeness are found by linear "
            "interpolation between adjacent depth-grid points (reported as upper bounds if already reached at the shallowest "
            "depth tested, or as lower limits if never reached), and converted to planet radii with Rp = R* sqrt(depth), "
            f"R* = {st_rad} R_sun, 1 R_sun = 109.076 R_earth.\n\n"
            + explain("bls").markdown() + "\n\n" + explain("transit_model").markdown() + "\n\n" + explain("limb_darkening").markdown()
            + f"\n\nComputed evidence, planet present: {ev_ir.link_md()} (per-injection CSV table), {ev_summary.link_md()} "
              f"(completeness summary JSON). Planet removed: {ev_ir_rem.link_md()} (per-injection CSV table), "
              f"{ev_summary_rem.link_md()} (completeness summary JSON with mask statistics)."
        ))

        rep.section("Planet-present results (additional transit train at P0 alongside pi Men c)", (
            f"Light curve as delivered ({clean_stats['n_clean']} clean cadences; the real pi Men c transits at 267.6 ppm remain). "
            f"Seed {seed}, {n_injections} injections per depth, P0 = {p0:.6f} d, duration {dur_inj:.6f} d ({dur_arch_h} h), "
            f"local BLS grid {MIN_PERIOD}-{MAX_PERIOD} d ({ir['n_periods_searched']} periods).\n\n"
            + md_table(detail_headers, table_rows_md)
            + "\n\n*Completeness error is the binomial standard error sqrt(p(1-p)/n); it is shown as 0 for p = 0 or 1 "
              "(see the rule-of-three caveat below). Rp is the planet radius corresponding to the injected depth for "
              f"R* = {st_rad} R_sun.*\n\n"
            + explain("transit_depth").markdown() + "\n\n" + explain("transit_snr").markdown()
            + "\n\n**Reading the mean recovered depth column.** The light curve already contains pi Men c at "
              f"{depth_arch_ppm:.1f} ppm. At injected depths of 50-150 ppm the BLS search therefore still recovers a "
              f"depth close to {table[0]['mean_depth_rec_ppm']:.0f} ppm: it has found the real planet, not the shallower "
              "injection, and the depth criterion correctly counts the injection as not recovered. From 270 ppm upward "
              "the injected signal matches or dominates the real one and completeness jumps to near unity. Curve A "
              "therefore measures the depth at which an additional transit train at P0 becomes at least as detectable as "
              "the real planet, and confirms that a pi Men c-depth signal is recovered in essentially every injection."
        ))

        rep.section("Planet-removed light curve (masking the real planet)", (
            "To obtain a planet-free sensitivity curve, the real planet's transits are removed from the cleaned light curve "
            "before injection. **Mask rule:** using the baseline BLS ephemeris "
            f"(P = {mask_stats['period_days']:.6f} d, t0 = {mask_stats['t0_days']:.6f} d relative to the first clean cadence) "
            f"and the archive transit duration {mask_stats['duration_days']:.6f} d, every cadence satisfying "
            f"`|phase x P| <= duration/2 + {mask_stats['margin_factor']:g} x cadence` is removed from the TIME, PDCSAP_FLUX "
            f"and PDCSAP_FLUX_ERR arrays (cadence = {mask_stats['cadence_days']:.7f} d, margin = "
            f"{mask_stats['margin_days']:.6f} d, half-window = {mask_stats['half_window_days']:.6f} d, full window = "
            f"{mask_stats['window_days']:.6f} d). Removed cadences are absent from the arrays, so no injection can land in a "
            "masked gap; the BLS helpers also drop non-finite cadences defensively.\n\n"
            + rep.key_values({
                "Cadences before masking": mask_stats["n_before"],
                "Cadences masked": f"{mask_stats['n_masked']} ({mask_stats['mask_percent']:.2f}% of the light curve)",
                "Cadences after masking": mask_stats["n_after"],
                "Transit windows in data span": mask_stats["n_transits_in_span"],
                "Mask half-window / full window (d)": f"{mask_stats['half_window_days']:.6f} / {mask_stats['window_days']:.6f}",
                "Margin (1.5 x cadence) (d)": f"{mask_stats['margin_days']:.6f}",
                "Baseline before / after (d)": f"{mask_stats['baseline_before_days']:.3f} / {mask_stats['baseline_after_days']:.3f}",
                "RMS scatter before / after (ppm)": f"{mask_stats['scatter_ppm_before']:.1f} / {mask_stats['scatter_ppm_after']:.1f}",
            })
            + "\n\n**What remains in the planet-removed light curve.** Re-running the same local BLS search on the masked light "
              f"curve no longer finds pi Men c at P0. The strongest peak is P = {bls_removed['period']:.4f} d, box duration "
              f"{bls_removed['duration_days']*24:.2f} h, depth {bls_removed['depth_ppm']:.1f} +/- {bls_removed['depth_err_ppm']:.1f} ppm "
              f"(formal depth SNR {bls_removed['snr']:.1f}), followed by "
              + ", ".join(f"{pk['period']:.4f} d (depth {pk['depth']*1e6:.1f} ppm, BLS power {pk['power']:.1f})" for pk in bls_removed["top_peaks"][1:3])
              + ". This ~100 ppm, ~4.4 h feature was already the third-strongest peak in the baseline search (power "
              f"{bls_full['top_peaks'][2]['power']:.1f} vs {bls_full['power']:.1f} for the planet); it is correlated noise / a "
              "residual systematic in the PDCSAP light curve, not a planet, and it becomes the limiting background for "
              "shallow injections once the real planet is removed.\n\n"
              "**Caveats of masking.** Removing the transit windows deletes "
              f"{mask_stats['mask_percent']:.2f}% of the cadences, which slightly reduces the effective in-transit coverage and "
              "SNR of the light curve relative to an ideal planet-free observation; the mask is tied to the baseline BLS "
              "ephemeris and archive duration, so any baseline variation correlated with transit times is removed too; and the "
              "sector's correlated noise and systematics remain. The planet-removed light curve is a calibration construct, "
              "not a physical planet-free star."
        ))

        rep.section("Planet-removed results (planet-free sensitivity)", (
            f"Transit-masked light curve ({mask_stats['n_after']} cadences; {mask_stats['n_masked']} removed, "
            f"{mask_stats['mask_percent']:.2f}%). Seed {seed}, {n_injections} injections per depth (same t0 epochs as the "
            f"planet-present run), P0 = {p0:.6f} d, duration {dur_inj:.6f} d, local BLS grid {MIN_PERIOD}-{MAX_PERIOD} d "
            f"({ir_rem['n_periods_searched']} periods).\n\n"
            + md_table(detail_headers, table_rem_md)
            + "\n\n*Completeness error is the binomial standard error sqrt(p(1-p)/n). Rp is the planet radius corresponding to "
              f"the injected depth for R* = {st_rad} R_sun.*\n\n"
            + f"**Reading the planet-removed curve.** At injected depths of 50-100 ppm the search does not recover the "
              f"injection: the mean recovered depth is {table_rem[0]['mean_depth_rec_ppm']:.0f}-{table_rem[2]['mean_depth_rec_ppm']:.0f} ppm "
              f"and the recovered period is near the residual peak at {bls_removed['period']:.3f} d, i.e. BLS locks onto the "
              "correlated-noise/systematic feature that dominates the masked light curve. At 150 ppm the injection at P0 "
              f"wins in {table_rem[3]['n_recovered']}/{table_rem[3]['n']} injections, at 200 ppm in "
              f"{table_rem[4]['n_recovered']}/{table_rem[4]['n']}, at 270 ppm in {bin_270_rem['n_recovered']}/{bin_270_rem['n']}, "
              f"and at 350, 450 and 600 ppm in {table_rem[6]['n_recovered']}/{table_rem[6]['n']}, "
              f"{table_rem[7]['n_recovered']}/{table_rem[7]['n']} and {table_rem[8]['n_recovered']}/{table_rem[8]['n']} injections. "
              "The real pi Men c depth (270 ppm bin) lies "
              f"at {bin_270_rem['completeness']*100:.0f}% completeness on this planet-free curve "
              f"(interpolated {real_planet_rem['completeness_at_archive_depth']*100:.0f}% at the archive depth "
              f"{depth_arch_ppm:.1f} ppm and {real_planet_rem['completeness_at_bls_depth']*100:.0f}% at the BLS depth "
              f"{bls_full['depth_ppm']:.1f} ppm)."
        ))

        rep.section("Completeness thresholds and calibrated sensitivity", (
            md_table(
                ["Quantity", "Planet present (additional transit train at P0)", "Planet removed (planet-free sensitivity)"],
                [["50% completeness depth", th50_txt, th50_rem_txt],
                 ["90% completeness depth", th90_txt, th90_rem_txt],
                 ["50% completeness radius Rp (R_earth)", f"{th50['rp_rearth']:.2f}" if th50["reached"] else f"> {th50['lower_limit_rp_rearth']:.2f}",
                  f"{th50_rem['rp_rearth']:.2f}" if th50_rem["reached"] else f"> {th50_rem['lower_limit_rp_rearth']:.2f}"],
                 ["90% completeness radius Rp (R_earth)", f"{th90['rp_rearth']:.2f}" if th90["reached"] else f"> {th90['lower_limit_rp_rearth']:.2f}",
                  f"{th90_rem['rp_rearth']:.2f}" if th90_rem["reached"] else f"> {th90_rem['lower_limit_rp_rearth']:.2f}"],
                 ["Real planet depth (archive / BLS)", f"{depth_arch_ppm:.2f} ppm / {bls_full['depth_ppm']:.2f} ppm",
                  f"{depth_arch_ppm:.2f} ppm / {bls_full['depth_ppm']:.2f} ppm"],
                 ["Real planet radius (archive / from BLS depth)", f"{rp_arch:.2f} / {radius_bls['rp_rearth']:.2f} R_earth",
                  f"{rp_arch:.2f} / {radius_bls['rp_rearth']:.2f} R_earth"],
                 ["Recovery at the 270 ppm depth bin", f"{bin_270['n_recovered']}/{bin_270['n']} = {bin_270['completeness']*100:.0f}%",
                  f"{bin_270_rem['n_recovered']}/{bin_270_rem['n']} = {bin_270_rem['completeness']*100:.0f}%"],
                 ["Interpolated completeness at archive depth", f"{comp_at_archive*100:.0f}%", f"{real_planet_rem['completeness_at_archive_depth']*100:.0f}%"],
                 ["Interpolated completeness at BLS depth", f"{comp_at_bls*100:.0f}%", f"{real_planet_rem['completeness_at_bls_depth']*100:.0f}%"],
                 ["Mask / light-curve state", f"As delivered ({clean_stats['n_clean']} cadences)",
                  f"{mask_stats['n_masked']} cadences ({mask_stats['mask_percent']:.2f}%) masked; {mask_stats['n_after']} remain"],
                 ])
            + "\n\n![Injection-recovery completeness curves: planet present and planet removed](artifacts/completeness_curve.png)\n\n"
            + "*Figure: completeness versus injected transit depth (bottom axis) and corresponding planet radius for "
              f"R* = {st_rad} R_sun (top axis). Left: planet present (light curve as delivered; the real pi Men c transits "
              "remain, so the curve measures an additional transit train at P0). Right: planet removed (transit-masked light "
              f"curve, {mask_stats['n_masked']} cadences or {mask_stats['mask_percent']:.2f}% removed; planet-free sensitivity). "
              "Error bars are binomial standard errors; dashed horizontal lines mark 50% and 90% completeness; dotted vertical "
              "lines mark the interpolated thresholds; the green dash-dotted line marks the recovered pi Men c depth.*"
        ))

        probe_headers = ["Injected period (d)"] + [
            f"{d:.0f} ppm (Rp = {pl.depth_to_radius(d / 1e6, st_rad)['rp_rearth']:.2f} R_earth)" for d in PROBE_DEPTHS_PPM
        ]
        rep.section("Period-dependence probe (planet present; indicative only)", (
            f"{PROBE_N_INJECTIONS} injections per cell on the planet-present light curve, seed {seed}, duration {dur_inj:.6f} d, "
            f"local grid P*(1 +/- {PROBE_HALF_WIDTH*100:.0f}%), same recovery criterion.\n\n"
            + md_table(probe_headers, probe_rows_md)
            + "\n\nCells show recovered / injections (completeness). The probe is deliberately small: 3 injections per cell "
              "quantise completeness in steps of 33 percentage points. The main completeness curves above are calibrated at "
              f"P0 = {p0:.6f} d only. Evidence: {ev_probe.link_md()}."
        ))

        if th50["reached"] and th50_rem["reached"]:
            present_sens = (f"With {n_injections} injections per depth, the planet-present search is 50% complete at "
                            f"{th50_txt} and 90% complete at {th90_txt}; in planet-radius terms (R* = {st_rad} R_sun) this is "
                            f"roughly {th50['rp_rearth']:.2f} R_earth at 50% completeness"
                            + (f" and {th90['rp_rearth']:.2f} R_earth at 90% completeness" if th90["reached"]
                               else " (the 90% threshold was not reached within the tested grid)")
                            + f" for an additional transit train of duration {dur_arch_h} h at P = {p0:.4f} d.")
            removed_sens = (f"After masking the real planet ({mask_stats['n_masked']} cadences, {mask_stats['mask_percent']:.2f}% "
                            f"of the light curve), the intrinsic planet-free sensitivity is 50% complete at {th50_rem_txt} and "
                            f"90% complete at {th90_rem_txt}."
                            + (f" The 90% threshold was not reached within the tested grid." if not th90_rem["reached"] else "")
                            + f" Removing the planet therefore improves the 50% completeness depth from {th50_short} to "
                            f"{th50_rem_short} and the 90% depth from {th90_short} to {th90_rem_short}.")
        else:
            present_sens = (f"With {n_injections} injections per depth, the planet-present curve reaches "
                            f"{table[-1]['completeness']*100:.0f}% at the deepest depth tested ({table[-1]['depth_inj_ppm']:.0f} ppm); "
                            f"the 50% and 90% thresholds are lower limits only (50%: {th50_short}; 90%: {th90_short}).")
            removed_sens = (f"On the planet-removed light curve the 50% completeness threshold is {th50_rem_short} and the 90% "
                            f"threshold is {th90_rem_short}.")
        if th90["reached"]:
            shallow_line = (f"had the planet been any shallower than roughly {th90['depth_ppm']:.0f} ppm the planet-present "
                            f"recovery rate would have started to drop.")
        else:
            shallow_line = (f"the planet-present 90% completeness threshold lies beyond the deepest depth tested "
                            f"({th90['lower_limit_ppm']:.0f} ppm).")
        rep.section("Interpretation for astronomers", (
            f"- **What the baseline detection means.** The local BLS search recovers pi Men c in the unmodified sector "
            f"{sector} light curve at P = {P:.6f} d with box depth {bls_full['depth_ppm']:.1f} +/- "
            f"{bls_full['depth_err_ppm']:.1f} ppm and depth SNR {bls_full['snr']:.1f}, in agreement with the archive period "
            f"({period_diff_ppm:+.0f} ppm) and depth ({depth_ratio*100:.0f}% of archive).\n"
            f"- **Planet present: detectability of an additional transit train at P0.** {present_sens}\n"
            f"- **Planet removed: intrinsic, planet-free sensitivity.** {removed_sens} The improvement is limited by the "
            f"sector's real correlated noise: once the planet is masked, the strongest remaining BLS peak is a "
            f"~{bls_removed['depth_ppm']:.0f} ppm, {bls_removed['duration_days']*24:.1f} h feature at P ~ "
            f"{bls_removed['period']:.2f} d (formal SNR {bls_removed['snr']:.0f}), so 50-100 ppm injections are still lost to "
            f"that background. The planet-free curve is the appropriate sensitivity limit for this light curve and search; the "
            f"planet-present curve is the appropriate statement about how detectable a second, co-periodic transit signal would "
            f"be alongside pi Men c.\n"
            f"- **Where the real planet sits.** pi Men c (archive depth {depth_arch_ppm:.1f} ppm, Rp = {rp_arch:.2f} R_earth; "
            f"BLS depth {bls_full['depth_ppm']:.1f} ppm, Rp = {radius_bls['rp_rearth']:.2f} R_earth) lies at the "
            f"{bin_270['n_recovered']}/{bin_270['n']} = {bin_270['completeness']*100:.0f}% completeness point of the 270 ppm bin "
            f"on the planet-present curve and {bin_270_rem['n_recovered']}/{bin_270_rem['n']} = "
            f"{bin_270_rem['completeness']*100:.0f}% on the planet-removed curve. Its SNR {bls_full['snr']:.0f} detection is "
            f"therefore a high-completeness detection, not a marginal one: {shallow_line}\n"
            f"- **Shape of the completeness curves.** Both transitions are steep because the tested depth grid is coarse near "
            f"the 50% and 90% thresholds and, in the planet-present case, because the real 270 ppm planet stays in the light "
            f"curve. Interpolated thresholds depend on the adjacent grid points and inherit the binomial noise of 10 injections "
            f"per depth (up to ~16 percentage points at p = 0.5).\n"
            f"- **Period dependence.** The small probe ({PROBE_N_INJECTIONS} injections per cell, planet present) shows recovery "
            f"counts {probe_txt}; longer periods have fewer transits in the sector and the 3.0 d window contains the real "
            f"planet's P/2 alias at 3.134 d, so completeness is not strictly period-independent. A survey-level completeness "
            f"function would require a full period x depth injection grid over many sectors."
        ))

        rep.limitations([
            "Single TESS sector (sector %s, %.1f d baseline): both completeness curves are calibrated for this sector's noise, gaps and systematics; other sectors or a multi-sector light curve may differ." % (sector, clean_stats["baseline_days"]),
            "The main completeness curves are calibrated at one period only (P0 = %.6f d, the archive period of pi Men c) and one injected duration (%.4f d, the archive duration). The period probe is coarse (3 injections per cell, planet present only) and indicative only." % (p0, dur_inj),
            "PLANET PRESENT: the real pi Men c transit signal (267.6 ppm) remains in the light curve for every injection. At injected depths below ~200 ppm the BLS search usually recovers the real planet rather than the injection, so low-depth completeness reflects competition with the real signal and is not the sensitivity to an independent co-periodic second planet.",
            "PLANET REMOVED: masking removes %d cadences (%.2f%% of the light curve) within +/-%.6f d of the baseline BLS mid-transit times, which slightly reduces the effective in-transit coverage and SNR relative to an ideal planet-free observation; the mask is tied to the baseline BLS ephemeris and archive duration and also removes any baseline variation correlated with transit times." % (mask_stats["n_masked"], mask_stats["mask_percent"], mask_stats["half_window_days"]),
            "PLANET REMOVED: the transit-masked light curve still contains the sector's real correlated noise and systematics. The strongest residual BLS peak is a ~%.0f ppm, %.1f h feature at P ~ %.2f d (formal SNR %.0f), which limits recovery of 50-100 ppm injections; the planet-free thresholds are therefore set by the real noise background of this sector, not by an idealised white-noise floor." % (bls_removed["depth_ppm"], bls_removed["duration_days"] * 24.0, bls_removed["period"], bls_removed["snr"]),
            "Injections are rectangular boxes with no limb darkening, ingress/egress or exposure smearing; a real limb-darkened transit with the same (Rp/R*)^2 has a slightly different shape and BLS box depth, so the depth-to-radius conversion Rp = R* sqrt(depth) is approximate (box-model caveat).",
            "Fixed seed (42) and finite injections (%d per depth): completeness has binomial noise of up to ~16 percentage points at p = 0.5. Bins with 0/n or n/n have zero binomial error by construction, but the 95%% confidence interval there is roughly 0-30%% (rule of three) and 70-100%% respectively; a different seed would shift individual bins by a count or two, and linear interpolation between grid points does not add uncertainty from the coarse grid spacing." % n_injections,
            "Correlated noise already present in the real light curve is retained by construction, but the injection itself adds only a white box signal; the experiment does not add extra red noise or astrophysical variability beyond what the sector contains.",
            "Recovery is defined only by period agreement (<1%) and depth agreement (<25%) with the injection. The experiment does not calibrate false-alarm rates, period-alias rejection or vetting (odd-even, secondary eclipse, centroid) beyond this criterion, and the local search window does not test unrelated periods.",
            "Archive reference values (period, depth, duration, stellar radius) are literature composites and may change; the retrieved values are stored as evidence with their retrieval timestamps.",
        ])
        rep.reproduction([
            "`python projects/injection_recovery/run.py` (live; uses the HTTP cache when present). Optional: `--n-injections N`, `--seed 42`, `--run-id ID`, `--no-console`.",
            "`python projects/injection_recovery/run.py --offline` reuses the cached HTTP responses without network access.",
            "`python -m pytest projects/injection_recovery/tests -q` runs the synthetic unit tests (BLS recovery, completeness interpolation, depth-to-radius, cleaning, deterministic seeding, transit masking, NaN-filtering BLS helpers, planet-removed driver, plotting, optional cached real-data parse).",
            "`python scripts/replay_run.py --project injection_recovery` re-executes this run from the stored raw evidence and compares results.json field by field (default parameters n_injections=10, seed=42).",
            "`python scripts/verify_evidence.py --project injection_recovery` re-hashes every stored raw evidence file.",
        ])

        results = {
            "project": PROJECT,
            "run_id": run_id,
            "target": {"planet": PLANET, "host": HOST, "tic": TIC, "sector": sector},
            "archive": {"planet": planet},
            "mast": {"n_products_total": len(products), "n_spoc_2min_lc": len(spoc_lc), "selected": chosen,
                     "spoc_2min_products": product_rows},
            "lightcurve": {**clean_stats, "header": meta},
            "bls_baseline": bls_full,
            "alias_check": alias,
            "baseline_comparison": {
                "period_measured_d": P, "period_archive_d": p0, "period_diff_ppm": period_diff_ppm,
                "depth_measured_ppm": bls_full["depth_ppm"], "depth_archive_ppm": depth_arch_ppm,
                "depth_ratio_measured_over_archive": depth_ratio,
                "depth_err_measured_ppm": bls_full["depth_err_ppm"],
                "duration_measured_h": dur_bls * 24.0, "duration_archive_h": dur_arch_h,
                "t0_measured_btjd": t0_btjd,
                "rp_rearth_from_bls_depth": radius_bls["rp_rearth"],
                "rp_rearth_from_archive_depth": radius_arch["rp_rearth"],
                "rp_archive_rearth": rp_arch,
            },
            "planet_mask": mask_stats,
            "bls_planet_removed": bls_removed,
            "injection_recovery": {
                "design_common": design_common,
                "planet_present": {
                    "label": "planet present (additional transit train at P0 alongside the known planet)",
                    "design": {
                        **design_common,
                        "n_periods_searched": ir["n_periods_searched"],
                        "period_grid_days_searched": ir["period_grid_days"],
                        "n_points": int(len(t_rel)),
                    },
                    "rows": rows,
                    "completeness_table": table,
                    "threshold_50": th50,
                    "threshold_90": th90,
                    "real_planet": real_planet,
                },
                "planet_removed": {
                    "label": "planet removed (planet-free sensitivity; transit-masked light curve)",
                    "design": {
                        **design_common,
                        "n_periods_searched": ir_rem["n_periods_searched"],
                        "period_grid_days_searched": ir_rem["period_grid_days"],
                        "n_points": int(len(t_rem)),
                        "mask": mask_stats,
                    },
                    "mask": mask_stats,
                    "rows": rows_rem,
                    "completeness_table": table_rem,
                    "threshold_50": th50_rem,
                    "threshold_90": th90_rem,
                    "real_planet_reference": real_planet_rem,
                },
            },
            "period_probe": probe,
            "artifacts": {"completeness_curve_plot": "artifacts/completeness_curve.png"},
            "evidence_ids": store.ids(),
            "source_keys": ["exoplanet_archive", "exoplanet_archive_tap_docs", "mast", "tess_spoc", "tess_mission"],
            "elapsed_s": round(time.time() - t_start, 2),
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("completeness_table_planet_present", table)
        rep.add_json("threshold_50_planet_present", th50)
        rep.add_json("threshold_90_planet_present", th90)
        rep.add_json("completeness_table_planet_removed", table_rem)
        rep.add_json("threshold_50_planet_removed", th50_rem)
        rep.add_json("threshold_90_planet_removed", th90_rem)
        rep.add_json("planet_mask", mask_stats)
        report_path = rep.write(results=results)

        elapsed = time.time() - t_start
        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why=(
                "A completeness claim is only useful if an astronomer can audit how it was derived. The report embeds the "
                "full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes), the per-depth tables for "
                "both the planet-present and planet-removed calibrations, the transit-masking rule and mask statistics, the "
                "thresholds, the period probe and the caveats alongside the findings, while results.json holds every numeric "
                "output and both complete per-injection tables for machine reuse."
            ),
            how=(
                "ReportBuilder writes report.md, report.json and copies the report to reports/injection_recovery.md; "
                "results.json holds the baseline BLS solution, the mask statistics, the planet-removed baseline search, the "
                "per-injection rows and completeness tables for both curves, the 50%/90% thresholds and the period probe; "
                "the two-panel completeness plot is saved under artifacts/."
            ),
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "plot": "artifacts/completeness_curve.png",
                     "evidence_files": [r.raw_file for r in store.records if r.raw_file]},
            result={
                "threshold_50_planet_present": th50,
                "threshold_90_planet_present": th90,
                "threshold_50_planet_removed": th50_rem,
                "threshold_90_planet_removed": th90_rem,
                "real_planet_completeness_at_270ppm_bin_planet_present": bin_270["completeness"],
                "real_planet_completeness_at_270ppm_bin_planet_removed": bin_270_rem["completeness"],
                "mask_fraction": mask_stats["mask_fraction"],
                "n_evidence_items": len(store.records),
                "elapsed_s": round(elapsed, 2),
            },
            interpretation=(
                "The report is self-contained: the baseline recovery, the injection-recovery method, the planet-present and "
                "planet-removed results tables, the transit-masking rule and mask statistics, the calibrated 50%/90% "
                "completeness depths and radii for both curves, the period-dependence probe and the full evidence register "
                f"are in one document, so every number can be traced to stored bytes and hashes. The run took {elapsed:.1f} s."
            ),
            caveats=[
                "The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.",
                "Interpretation text is generated from the computed values; if the archive values, light curve, mask or random seed change, re-run rather than editing the report.",
            ],
            evidence=store.records,
            explanation_keys=["caveats_general", "evidence_standard"],
        )

        log.finish(
            "completed",
            summary=(
                f"Baseline BLS recovers {PLANET} at P = {P:.6f} d (archive {p0:.6f} d), depth {bls_full['depth_ppm']:.1f} ppm "
                f"(archive {depth_arch_ppm:.1f} ppm), SNR {bls_full['snr']:.1f}. Planet-present injection-recovery ({len(rows)} "
                f"injections, seed {seed}): 50% at {th50_short}; 90% at {th90_short}; real 270 ppm bin "
                f"{bin_270['n_recovered']}/{bin_270['n']}. Planet-removed ({mask_stats['n_masked']} cadences, "
                f"{mask_stats['mask_percent']:.2f}%, masked; {len(rows_rem)} injections, same seed): 50% at {th50_rem_short}; "
                f"90% at {th90_rem_short}; real 270 ppm bin {bin_270_rem['n_recovered']}/{bin_270_rem['n']}."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "plot": "artifacts/completeness_curve.png",
                       "injection tables": "evidence_raw/ (planet-present and planet-removed CSV tables)"},
            next_steps=[
                "Repeat both calibrations over many sectors and a grid of periods and durations to build a survey-level completeness function for TESS 2-minute targets.",
                "Extend the depth grid below 50 ppm and increase injections per depth (n >= 100, multiple seeds) to resolve the planet-free 50%/90% thresholds and the transition near the residual ~100 ppm background with smaller binomial errors.",
                "Inject limb-darkened Mandel-Agol transits (and fit them with a full transit model) to remove the box-depth vs (Rp/R*)^2 approximation.",
                "Characterise or model the residual ~100 ppm, ~4.4 h feature at P ~ 6.72 d in the sector 89 PDCSAP light curve to see whether detrending could lower the planet-free detection floor.",
                "Extend the recovery criterion with false-alarm and vetting calibration (odd-even, secondary eclipse, period aliases) to connect completeness with reliability.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Pipeline failed",
            why="Record the failure so the run directory still explains what happened.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
            level="error",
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
    ap.add_argument("--no-console", action="store_true")
    ap.add_argument("--n-injections", type=int, default=10, help="injections per depth (default: 10)")
    ap.add_argument("--seed", type=int, default=42, help="RNG seed for injection epochs (default: 42)")
    args = ap.parse_args(argv)
    run(args.run_id, offline=args.offline, console=not args.no_console,
        n_injections=args.n_injections, seed=args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
