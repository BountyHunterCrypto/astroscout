"""Hipparcos-Gaia proper-motion anomaly pipeline: pure numerical/parsing functions.

No network calls and no logging happen here.  Everything operates on plain
Python dicts/arrays so it can be unit-tested with synthetic stars and reused
by ``run.py`` (which handles archive queries, evidence, logging and reporting).

Method summary
--------------
Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) gives a position and proper
motion at epoch J1991.25; Gaia DR3 gives a position and proper motion at epoch
J2016.0.  The time baseline is ``DELTA_T_YR = 24.75`` yr.

For one star we form the tangent-plane position difference between the two
catalogues (mas) and divide by the baseline to obtain the *long-baseline*
proper motion ``mu_HG``.  Three independent anomaly tests are then computed:

(a) ``gaia_minus_hip``: instantaneous proper-motion difference
    ``dmu = mu_G - mu_H`` with ``sigma = sqrt(sigma_muG^2 + sigma_muH^2)``
    per component.  This is the classic "Gaia-Hipparcos proper-motion
    difference" PMa proxy.
(b) ``hg_minus_gaia``: long-baseline proper motion versus Gaia's
    instantaneous proper motion, ``dmu = mu_HG - mu_G`` with
    ``sigma = sqrt(sigma_muHG^2 + sigma_muG^2)`` and
    ``sigma_muHG = sqrt(sigma_posH^2 + sigma_posG^2) / DELTA_T``.
(c) ``hg_minus_hip``: long-baseline proper motion versus Hipparcos's
    instantaneous proper motion, ``dmu = mu_HG - mu_H`` with
    ``sigma = sqrt(sigma_muHG^2 + sigma_muH^2)``.

Each gives a per-component significance ``z = dmu / sigma`` and a 2D
significance ``chi2_2d = sqrt(z_ra^2 + z_dec^2)``.  In position space (b) is
the consistency check "observed position difference minus
``mu_G * DELTA_T``" and (c) is "observed position difference minus
``mu_H * DELTA_T``"; both are reported explicitly as residuals in mas.

A star is flagged as an *acceleration candidate* when any of the three 2D
significances reaches ``CHI2_FLAG_THRESHOLD`` (4.0 sigma) or any single
component reaches ``COMPONENT_FLAG_THRESHOLD`` (4.0 sigma).

This is a deliberately simplified version of the HGCA (Brandt 2021): it uses
catalogue positions/proper motions and formal errors without the full
covariance matrix, error inflation, or the HGCA scan-law re-reduction.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

# --------------------------------------------------------------------------- constants
EPOCH_HIP = 1991.25      # Hipparcos-2 reference epoch (Julian years)
EPOCH_GAIA = 2016.0      # Gaia DR3 reference epoch (Julian years)
DELTA_T_YR = EPOCH_GAIA - EPOCH_HIP   # 24.75 yr
MAS_PER_DEG = 3.6e6      # 1 deg = 3.6e6 mas

# Fallback position uncertainties (mas) used only when a catalogue row lacks
# its formal position error.  Typical Hipparcos-2 values are ~0.3-1 mas and
# typical Gaia DR3 values at bright magnitudes are ~0.02-0.1 mas.
DEFAULT_HIP_POS_ERR_MAS = 1.0
DEFAULT_GAIA_POS_ERR_MAS = 0.1

# Screening thresholds (2D chi = sqrt(z_ra^2 + z_dec^2), in sigma)
CHI2_FLAG_THRESHOLD = 4.0
CHI2_STRONG_THRESHOLD = 5.0
COMPONENT_FLAG_THRESHOLD = 4.0

METRIC_KEYS = ("gaia_minus_hip", "hg_minus_gaia", "hg_minus_hip")

# Physical constants for the companion reflex-acceleration estimate
MJUP_PER_MSUN = 1047.5655      # M_sun / M_jup (IAU nominal)
MEARTH_PER_MJUP = 317.83       # M_earth / M_jup
DAYS_PER_YEAR = 365.25


# --------------------------------------------------------------------------- parsing
def _clean_value(v: Any) -> Any:
    """Convert numpy scalars to Python and NaN/inf to None."""
    if isinstance(v, np.generic):
        v = v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v


def _opt_float(v: Any) -> float | None:
    """Best-effort conversion to a finite float; blank/dash/None -> None."""
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        if s == "" or set(s) <= {"-", " "}:
            return None
        try:
            v = float(s)
        except ValueError:
            return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def parse_vizier_tsv(text: str) -> list[dict[str, Any]]:
    """Parse a VizieR ASU TSV response into numeric row dictionaries.

    VizieR ASU TSV output contains ``#`` comment lines, a header line, a units
    line, a dashed separator line and then data rows.  Only rows whose ``HIP``
    column parses as a number are returned; numeric cells become floats
    (``HIP`` becomes an int), blank/dash cells become ``None``.
    """
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if len(lines) < 2:
        return []
    headers = [h.strip() for h in lines[0].split("\t")]
    out: list[dict[str, Any]] = []
    for ln in lines[1:]:
        parts = ln.split("\t")
        if len(parts) < len(headers):
            parts += [""] * (len(headers) - len(parts))
        raw = {h: p.strip() for h, p in zip(headers, parts)}
        hip_raw = raw.get("HIP", "")
        if not hip_raw or set(hip_raw) <= {"-", " "}:
            continue
        try:
            hip_val = float(hip_raw)
        except ValueError:
            continue
        rec: dict[str, Any] = {}
        for h, v in raw.items():
            if v == "" or set(v) <= {"-"}:
                rec[h] = None
                continue
            try:
                rec[h] = float(v)
            except ValueError:
                rec[h] = v
        rec["HIP"] = int(hip_val) if hip_val == int(hip_val) else hip_val
        out.append(rec)
    return out


def parse_gaia_tap_json(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert a Gaia TAP JSON payload ``{metadata:[{name}], data:[[...]]}`` to records."""
    names = [m.get("name") for m in payload.get("metadata", [])]
    rows = payload.get("data", [])
    out: list[dict[str, Any]] = []
    for row in rows:
        rec = {n: _clean_value(v) for n, v in zip(names, row)}
        out.append(rec)
    return out


def normalise_hip_row(row: dict[str, Any]) -> dict[str, Any]:
    """Map a parsed VizieR I/311/hip2 row to the internal Hipparcos schema.

    Input keys are the VizieR column names: HIP, RArad, DErad, e_RArad,
    e_DErad, Plx, e_Plx, pmRA, e_pmRA, pmDE, e_pmDE, Hpmag, B-V.
    Positions are degrees (ICRS, epoch J1991.25); pmRA is mu_alpha* =
    mu_alpha cos(delta) in mas/yr; pmDE in mas/yr; parallax in mas;
    position errors e_RArad/e_DErad in mas.
    """
    return {
        "hip": int(row["HIP"]),
        "ra": float(row["RArad"]),
        "dec": float(row["DErad"]),
        "e_ra": _opt_float(row.get("e_RArad")),
        "e_dec": _opt_float(row.get("e_DErad")),
        "parallax": _opt_float(row.get("Plx")),
        "e_parallax": _opt_float(row.get("e_Plx")),
        "pmra": float(row["pmRA"]),
        "e_pmra": _opt_float(row.get("e_pmRA")),
        "pmdec": float(row["pmDE"]),
        "e_pmdec": _opt_float(row.get("e_pmDE")),
        "hpmag": _opt_float(row.get("Hpmag")),
        "bv": _opt_float(row.get("B-V")),
    }


def normalise_gaia_row(row: dict[str, Any]) -> dict[str, Any]:
    """Map a Gaia DR3 ``gaia_source`` row to the internal Gaia schema.

    Input keys are the Gaia TAP column names: source_id, ra, dec, ra_error,
    dec_error, parallax, parallax_error, pmra, pmra_error, pmdec,
    pmdec_error, ruwe, phot_g_mean_mag, radial_velocity.  Positions are
    degrees (ICRS, epoch J2016.0); pmra = mu_alpha* in mas/yr; pmdec in
    mas/yr; position errors in mas.
    """
    return {
        "source_id": int(row["source_id"]),
        "ra": float(row["ra"]),
        "dec": float(row["dec"]),
        "e_ra": _opt_float(row.get("ra_error")),
        "e_dec": _opt_float(row.get("dec_error")),
        "parallax": _opt_float(row.get("parallax")),
        "e_parallax": _opt_float(row.get("parallax_error")),
        "pmra": _opt_float(row.get("pmra")),
        "e_pmra": _opt_float(row.get("pmra_error")),
        "pmdec": _opt_float(row.get("pmdec")),
        "e_pmdec": _opt_float(row.get("pmdec_error")),
        "ruwe": _opt_float(row.get("ruwe")),
        "gmag": _opt_float(row.get("phot_g_mean_mag")),
        "radial_velocity": _opt_float(row.get("radial_velocity")),
    }


# --------------------------------------------------------------------------- geometry
def angular_separation_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> Any:
    """Great-circle angular separation in arcseconds (haversine formula).

    Inputs are degrees; scalars or numpy arrays (broadcasting).  Returns a
    float for scalar inputs.
    """
    r1 = np.radians(np.asarray(ra1, dtype=float))
    d1 = np.radians(np.asarray(dec1, dtype=float))
    r2 = np.radians(np.asarray(ra2, dtype=float))
    d2 = np.radians(np.asarray(dec2, dtype=float))
    a = np.sin((d2 - d1) / 2.0) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2.0) ** 2
    a = np.clip(a, 0.0, 1.0)
    sep = 2.0 * np.arcsin(np.sqrt(a))
    out = np.degrees(sep) * 3600.0
    return float(out) if np.ndim(out) == 0 else out


def propagate_position(ra_deg: Any, dec_deg: Any, pmra_masyr: Any, pmdec_masyr: Any,
                       dt_yr: Any) -> tuple[Any, Any]:
    """Propagate an ICRS position by constant proper motion over ``dt_yr`` years.

    Tangent-plane (small-angle) propagation, exact to micro-arcsecond level for
    the displacements considered here (up to ~30 arcsec):

        dec(t) = dec0 + pmdec * dt
        ra(t)  = ra0 + pmra * dt / cos(dec0)

    with pmra = mu_alpha* = mu_alpha cos(dec) and pm in mas/yr, dt in years,
    positions in degrees.  RA is wrapped into [0, 360).
    """
    ra = np.asarray(ra_deg, dtype=float)
    dec = np.asarray(dec_deg, dtype=float)
    pmra = np.asarray(pmra_masyr, dtype=float)
    pmdec = np.asarray(pmdec_masyr, dtype=float)
    dt = np.asarray(dt_yr, dtype=float)
    dec_new = dec + pmdec * dt / MAS_PER_DEG
    ra_new = np.mod(ra + pmra * dt / MAS_PER_DEG / np.cos(np.radians(dec)), 360.0)
    if np.ndim(ra_new) == 0:
        return float(ra_new), float(dec_new)
    return ra_new, dec_new


def tangent_plane_offset(ra_ref_deg: Any, dec_ref_deg: Any, ra_deg: Any, dec_deg: Any) -> tuple[Any, Any]:
    """Tangent-plane offset of (ra, dec) from a reference position, in mas.

    Returns ``(delta_ra_star_mas, delta_dec_mas)`` where

        delta_ra_star = wrap(ra - ra_ref) * cos(dec_mean) * 3.6e6
        delta_dec     = (dec - dec_ref) * 3.6e6

    ``dec_mean = (dec_ref + dec) / 2`` and the RA difference is wrapped into
    [-180, 180] deg so that RA = 0/360 boundaries are handled.
    """
    ra_ref = np.asarray(ra_ref_deg, dtype=float)
    dec_ref = np.asarray(dec_ref_deg, dtype=float)
    ra = np.asarray(ra_deg, dtype=float)
    dec = np.asarray(dec_deg, dtype=float)
    dra = np.mod(ra - ra_ref + 180.0, 360.0) - 180.0
    dec_mean = 0.5 * (dec_ref + dec)
    dra_star = dra * np.cos(np.radians(dec_mean)) * MAS_PER_DEG
    ddec = (dec - dec_ref) * MAS_PER_DEG
    if np.ndim(dra_star) == 0:
        return float(dra_star), float(ddec)
    return dra_star, ddec


def select_hip_match(records: list[dict[str, Any]], ra_deg: float, dec_deg: float, *,
                     dt_yr: float = DELTA_T_YR) -> dict[str, Any] | None:
    """Choose the Hipparcos-2 row that best matches a target sky position.

    Each candidate's Hipparcos position is propagated from J1991.25 to the
    Gaia epoch using its own proper motion, and the candidate with the
    smallest propagated angular separation from (ra_deg, dec_deg) is chosen.
    Returns ``None`` for an empty list.  The result is a dict with the
    normalised row under ``"row"`` plus ``sep_raw_arcsec`` and
    ``sep_propagated_arcsec``.
    """
    valid = [r for r in records
             if isinstance(r.get("HIP"), (int, float))
             and isinstance(r.get("RArad"), (int, float)) and isinstance(r.get("DErad"), (int, float))
             and isinstance(r.get("pmRA"), (int, float)) and isinstance(r.get("pmDE"), (int, float))]
    if not valid:
        return None
    best: dict[str, Any] | None = None
    for r in valid:
        ra_p, dec_p = propagate_position(r["RArad"], r["DErad"], r["pmRA"], r["pmDE"], dt_yr)
        sep_p = angular_separation_arcsec(ra_deg, dec_deg, ra_p, dec_p)
        sep_raw = angular_separation_arcsec(ra_deg, dec_deg, r["RArad"], r["DErad"])
        cand = {"row": normalise_hip_row(r), "sep_raw_arcsec": float(sep_raw),
                "sep_propagated_arcsec": float(sep_p), "propagated_ra": ra_p, "propagated_dec": dec_p}
        if best is None or cand["sep_propagated_arcsec"] < best["sep_propagated_arcsec"]:
            best = cand
    return best


# --------------------------------------------------------------------------- PMa mathematics
def _sigma(*terms: float | None) -> float:
    """Quadrature sum of non-negative error terms; NaN if any term is missing."""
    total = 0.0
    for t in terms:
        if t is None or not np.isfinite(t) or t < 0:
            return float("nan")
        total += float(t) ** 2
    return float(math.sqrt(total))


def _z(diff: float, sigma: float) -> float:
    if sigma is None or not np.isfinite(sigma) or sigma <= 0 or not np.isfinite(diff):
        return float("nan")
    return float(diff / sigma)


def _chi2_2d(z_ra: float, z_dec: float) -> float:
    if not (np.isfinite(z_ra) and np.isfinite(z_dec)):
        return float("nan")
    return float(math.hypot(z_ra, z_dec))


def _metric(dmu_ra: float, dmu_dec: float, sig_ra: float, sig_dec: float) -> dict[str, float]:
    z_ra = _z(dmu_ra, sig_ra)
    z_dec = _z(dmu_dec, sig_dec)
    return {
        "dmu_ra": float(dmu_ra), "dmu_dec": float(dmu_dec),
        "sigma_ra": float(sig_ra), "sigma_dec": float(sig_dec),
        "z_ra": z_ra, "z_dec": z_dec,
        "chi2_2d": _chi2_2d(z_ra, z_dec),
        "pm_amplitude": float(math.hypot(dmu_ra, dmu_dec)),
    }


def compute_pma(hip: dict[str, Any], gaia: dict[str, Any], *, dt_yr: float = DELTA_T_YR,
                chi2_threshold: float = CHI2_FLAG_THRESHOLD,
                component_threshold: float = COMPONENT_FLAG_THRESHOLD,
                default_hip_pos_err_mas: float = DEFAULT_HIP_POS_ERR_MAS,
                default_gaia_pos_err_mas: float = DEFAULT_GAIA_POS_ERR_MAS) -> dict[str, Any]:
    """Compute simplified Hipparcos-Gaia proper-motion anomaly metrics for one star.

    ``hip`` and ``gaia`` are dicts in the internal schema produced by
    :func:`normalise_hip_row` and :func:`normalise_gaia_row` (positions in
    degrees, proper motions in mas/yr, uncertainties in mas/yr or mas).

    Returns a nested dict with the position difference, ``mu_HG``, the three
    anomaly metrics (``gaia_minus_hip``, ``hg_minus_gaia``, ``hg_minus_hip``),
    position-space residuals versus both catalogues, and the screening flag.
    """
    # --- observed position difference and long-baseline proper motion
    dra_mas, ddec_mas = tangent_plane_offset(hip["ra"], hip["dec"], gaia["ra"], gaia["dec"])
    mu_hg_ra = dra_mas / dt_yr
    mu_hg_dec = ddec_mas / dt_yr

    # --- position uncertainties (formal catalogue errors, with documented fallbacks)
    assumed = False
    hip_pos_ra, hip_pos_dec = _opt_float(hip.get("e_ra")), _opt_float(hip.get("e_dec"))
    gaia_pos_ra, gaia_pos_dec = _opt_float(gaia.get("e_ra")), _opt_float(gaia.get("e_dec"))
    if hip_pos_ra is None or hip_pos_ra <= 0:
        hip_pos_ra = float(default_hip_pos_err_mas); assumed = True
    if hip_pos_dec is None or hip_pos_dec <= 0:
        hip_pos_dec = float(default_hip_pos_err_mas); assumed = True
    if gaia_pos_ra is None or gaia_pos_ra <= 0:
        gaia_pos_ra = float(default_gaia_pos_err_mas); assumed = True
    if gaia_pos_dec is None or gaia_pos_dec <= 0:
        gaia_pos_dec = float(default_gaia_pos_err_mas); assumed = True

    e_mu_hg_ra = math.hypot(hip_pos_ra, gaia_pos_ra) / dt_yr
    e_mu_hg_dec = math.hypot(hip_pos_dec, gaia_pos_dec) / dt_yr

    # --- catalogue proper motions and their errors
    mu_h_ra, mu_h_dec = float(hip["pmra"]), float(hip["pmdec"])
    e_h_ra, e_h_dec = _opt_float(hip.get("e_pmra")), _opt_float(hip.get("e_pmdec"))
    mu_g_ra, mu_g_dec = _opt_float(gaia.get("pmra")), _opt_float(gaia.get("pmdec"))
    e_g_ra, e_g_dec = _opt_float(gaia.get("e_pmra")), _opt_float(gaia.get("e_pmdec"))

    if mu_g_ra is None or mu_g_dec is None:
        raise ValueError("Gaia proper motion is missing; cannot compute a proper-motion anomaly")
    mu_g_ra, mu_g_dec = float(mu_g_ra), float(mu_g_dec)

    nan = float("nan")
    e_h_ra_v = nan if e_h_ra is None else e_h_ra
    e_h_dec_v = nan if e_h_dec is None else e_h_dec
    e_g_ra_v = nan if e_g_ra is None else e_g_ra
    e_g_dec_v = nan if e_g_dec is None else e_g_dec

    # --- (a) Gaia minus Hipparcos instantaneous proper motion
    m_a = _metric(mu_g_ra - mu_h_ra, mu_g_dec - mu_h_dec,
                  _sigma(e_g_ra_v, e_h_ra_v), _sigma(e_g_dec_v, e_h_dec_v))
    # --- (b) long-baseline mu_HG minus Gaia instantaneous proper motion
    m_b = _metric(mu_hg_ra - mu_g_ra, mu_hg_dec - mu_g_dec,
                  _sigma(e_mu_hg_ra, e_g_ra_v), _sigma(e_mu_hg_dec, e_g_dec_v))
    # --- (c) long-baseline mu_HG minus Hipparcos instantaneous proper motion
    m_c = _metric(mu_hg_ra - mu_h_ra, mu_hg_dec - mu_h_dec,
                  _sigma(e_mu_hg_ra, e_h_ra_v), _sigma(e_mu_hg_dec, e_h_dec_v))

    # --- position-space consistency checks (residuals in mas)
    def _residual(mu_cat_ra: float, mu_cat_dec: float, e_cat_ra: float, e_cat_dec: float) -> dict[str, float]:
        exp_ra, exp_dec = mu_cat_ra * dt_yr, mu_cat_dec * dt_yr
        res_ra, res_dec = dra_mas - exp_ra, ddec_mas - exp_dec
        sig_ra = _sigma(hip_pos_ra, gaia_pos_ra, e_cat_ra * dt_yr if np.isfinite(e_cat_ra) else None)
        sig_dec = _sigma(hip_pos_dec, gaia_pos_dec, e_cat_dec * dt_yr if np.isfinite(e_cat_dec) else None)
        z_ra, z_dec = _z(res_ra, sig_ra), _z(res_dec, sig_dec)
        return {
            "expected_ra_mas": float(exp_ra), "expected_dec_mas": float(exp_dec),
            "residual_ra_mas": float(res_ra), "residual_dec_mas": float(res_dec),
            "sigma_ra_mas": float(sig_ra), "sigma_dec_mas": float(sig_dec),
            "z_ra": z_ra, "z_dec": z_dec, "chi2_2d": _chi2_2d(z_ra, z_dec),
        }

    residual_hip = _residual(mu_h_ra, mu_h_dec, e_h_ra_v, e_h_dec_v)
    residual_gaia = _residual(mu_g_ra, mu_g_dec, e_g_ra_v, e_g_dec_v)

    # --- flagging: any of the three 2D significances or any single component
    metrics = {"gaia_minus_hip": m_a, "hg_minus_gaia": m_b, "hg_minus_hip": m_c}
    finite_chi2 = {k: m["chi2_2d"] for k, m in metrics.items() if np.isfinite(m["chi2_2d"])}
    if finite_chi2:
        flag_metric = max(finite_chi2, key=finite_chi2.get)
        chi2_max = float(finite_chi2[flag_metric])
    else:
        flag_metric, chi2_max = None, nan
    z_abs_max = float("nan")
    z_comp_values = [abs(m[c]) for m in metrics.values() for c in ("z_ra", "z_dec") if np.isfinite(m[c])]
    if z_comp_values:
        z_abs_max = float(max(z_comp_values))

    reasons: list[str] = []
    for k in METRIC_KEYS:
        c2 = metrics[k]["chi2_2d"]
        if np.isfinite(c2) and c2 >= chi2_threshold:
            reasons.append(f"{k} 2D chi={c2:.2f} >= {chi2_threshold:g}")
    for k in METRIC_KEYS:
        for comp, label in (("z_ra", "RA"), ("z_dec", "Dec")):
            zc = metrics[k][comp]
            if np.isfinite(zc) and abs(zc) >= component_threshold:
                reasons.append(f"{k} {label} |z|={abs(zc):.2f} >= {component_threshold:g}")
    flagged = bool(reasons)
    strong = bool((np.isfinite(chi2_max) and chi2_max >= CHI2_STRONG_THRESHOLD)
                  or (np.isfinite(z_abs_max) and z_abs_max >= CHI2_STRONG_THRESHOLD))

    return {
        "dt_yr": float(dt_yr),
        "epoch_hip": EPOCH_HIP, "epoch_gaia": EPOCH_GAIA,
        "delta_ra_star_mas": float(dra_mas), "delta_dec_mas": float(ddec_mas),
        "mu_hg_ra": float(mu_hg_ra), "mu_hg_dec": float(mu_hg_dec),
        "e_mu_hg_ra": float(e_mu_hg_ra), "e_mu_hg_dec": float(e_mu_hg_dec),
        "mu_hip_ra": mu_h_ra, "mu_hip_dec": mu_h_dec,
        "e_mu_hip_ra": e_h_ra_v, "e_mu_hip_dec": e_h_dec_v,
        "mu_gaia_ra": mu_g_ra, "mu_gaia_dec": mu_g_dec,
        "e_mu_gaia_ra": e_g_ra_v, "e_mu_gaia_dec": e_g_dec_v,
        "pos_err_hip_ra_mas": float(hip_pos_ra), "pos_err_hip_dec_mas": float(hip_pos_dec),
        "pos_err_gaia_ra_mas": float(gaia_pos_ra), "pos_err_gaia_dec_mas": float(gaia_pos_dec),
        "metrics": metrics,
        "residual_hip": residual_hip,
        "residual_gaia": residual_gaia,
        "chi2_max": chi2_max,
        "z_abs_max": z_abs_max,
        "flag_metric": flag_metric,
        "flagged": flagged,
        "strong": strong,
        "flag_reasons": reasons,
        "chi2_threshold": float(chi2_threshold),
        "component_threshold": float(component_threshold),
        "assumptions": {
            "position_errors_assumed": assumed,
            "default_hip_pos_err_mas": float(default_hip_pos_err_mas),
            "default_gaia_pos_err_mas": float(default_gaia_pos_err_mas),
            "covariances_included": False,
            "error_inflation_applied": False,
            "method": "simplified HGCA-style PMa from catalogue positions and proper motions",
        },
    }


# --------------------------------------------------------------------------- companion context
def earth_masses_to_jupiter(mass_mearth: float | None) -> float | None:
    """Convert a mass in Earth masses (NASA Exoplanet Archive ``pl_bmasse``) to Jupiter masses."""
    if mass_mearth is None:
        return None
    try:
        f = float(mass_mearth)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(f) or f <= 0:
        return None
    return f / MEARTH_PER_MJUP


def kepler_semi_major_axis_au(period_days: float | None, stellar_mass_msun: float | None) -> float | None:
    """Kepler's third law: a [AU] = (M [M_sun] * (P [yr])^2)^(1/3)."""
    if period_days is None or stellar_mass_msun is None:
        return None
    if not (np.isfinite(period_days) and np.isfinite(stellar_mass_msun)) or period_days <= 0 or stellar_mass_msun <= 0:
        return None
    p_yr = period_days / DAYS_PER_YEAR
    return float((stellar_mass_msun * p_yr ** 2) ** (1.0 / 3.0))


def companion_reflex_acceleration(mass_mjup: float | None, period_days: float | None,
                                  semi_major_axis_au: float | None, parallax_mas: float | None,
                                  stellar_mass_msun: float | None) -> float | None:
    """Characteristic stellar reflex acceleration (mas/yr^2) from one companion.

    ``mass_mjup`` is the companion mass in *Jupiter* masses (use
    :func:`earth_masses_to_jupiter` for NEA ``pl_bmasse`` values, which are in
    Earth masses).  For a companion on a circular orbit of period P and
    semi-major axis a around a star of mass M_* at parallax plx:

        a_* = (m_p / M_*) * (2 pi / P)^2 * a        [AU/yr^2]
        a_*[mas/yr^2] = a_*[AU/yr^2] * plx[mas]     (since 1 AU/yr^2 at 1 pc = 1000 mas/yr^2)

    The semi-major axis is taken from ``semi_major_axis_au`` when given, else
    from Kepler's third law using ``stellar_mass_msun``.  Returns ``None`` if
    inputs are missing.  Notes: RV masses are m sin i (a lower limit), orbits
    are assumed circular and edge-on, and for short periods (P << the 24.75 yr
    baseline or the 3-yr catalogue windows) the instantaneous acceleration
    oscillates and largely averages out of a proper-motion difference.
    """
    if mass_mjup is None or period_days is None or parallax_mas is None:
        return None
    if not (np.isfinite(mass_mjup) and np.isfinite(period_days) and np.isfinite(parallax_mas)):
        return None
    if mass_mjup <= 0 or period_days <= 0 or parallax_mas <= 0:
        return None
    a_au = semi_major_axis_au if (semi_major_axis_au is not None and np.isfinite(semi_major_axis_au) and semi_major_axis_au > 0) \
        else kepler_semi_major_axis_au(period_days, stellar_mass_msun)
    if a_au is None or stellar_mass_msun is None or not np.isfinite(stellar_mass_msun) or stellar_mass_msun <= 0:
        return None
    p_yr = period_days / DAYS_PER_YEAR
    mass_ratio = (mass_mjup / MJUP_PER_MSUN) / stellar_mass_msun
    return float(mass_ratio * (2.0 * math.pi / p_yr) ** 2 * a_au * parallax_mas)


def astrometric_velocity_amplitude(mass_mjup: float | None, period_days: float | None,
                                   semi_major_axis_au: float | None, parallax_mas: float | None,
                                   stellar_mass_msun: float | None, eccentricity: float = 0.0) -> float | None:
    """Stellar reflex velocity semi-amplitude K in mas/yr (edge-on orbit).

    ``K[AU/yr] = (2 pi / P) * a_* / sqrt(1 - e^2)`` with
    ``a_* = a * (m_p/M_*) / (1 + m_p/M_*)``; converting to angular units at the
    star's parallax gives ``K[mas/yr] = K[AU/yr] * plx[mas]``.  For an
    unresolved companion this is the scale of the star's orbital velocity
    wobble: a long-period companion can shift the instantaneous proper motion
    by up to ~K between epochs, whereas for P much shorter than a catalogue's
    observing window the wobble averages down.  ``mass_mjup`` is in Jupiter
    masses.  Returns ``None`` if inputs are missing.
    """
    if mass_mjup is None or period_days is None or parallax_mas is None:
        return None
    if not (np.isfinite(mass_mjup) and np.isfinite(period_days) and np.isfinite(parallax_mas)):
        return None
    if mass_mjup <= 0 or period_days <= 0 or parallax_mas <= 0:
        return None
    a_au = semi_major_axis_au if (semi_major_axis_au is not None and np.isfinite(semi_major_axis_au) and semi_major_axis_au > 0) \
        else kepler_semi_major_axis_au(period_days, stellar_mass_msun)
    if a_au is None or stellar_mass_msun is None or not np.isfinite(stellar_mass_msun) or stellar_mass_msun <= 0:
        return None
    p_yr = period_days / DAYS_PER_YEAR
    mass_ratio = (mass_mjup / MJUP_PER_MSUN) / stellar_mass_msun
    a_star = a_au * mass_ratio / (1.0 + mass_ratio)
    ecc = float(eccentricity) if (eccentricity is not None and np.isfinite(eccentricity) and 0.0 <= eccentricity < 1.0) else 0.0
    return float((2.0 * math.pi / p_yr) * a_star / math.sqrt(1.0 - ecc ** 2) * parallax_mas)


def classify_planet(period_days: float | None, discoverymethod: str | None = None) -> str:
    """Coarse companion class from orbital period (for astronomer-facing summaries)."""
    if discoverymethod == "Imaging" or period_days is None:
        return "direct-imaging / long-period companion"
    if period_days < 10.0:
        return "hot Jupiter / ultra-short-period"
    if period_days < 100.0:
        return "warm giant"
    if period_days <= 3000.0:
        return "cool giant"
    return "long-period companion"


# --------------------------------------------------------------------------- plotting
def make_pma_plot(path: str, rows: list[dict[str, Any]], *,
                  chi2_threshold: float = CHI2_FLAG_THRESHOLD,
                  strong_threshold: float = CHI2_STRONG_THRESHOLD,
                  title: str = "Hipparcos-Gaia proper-motion anomaly") -> None:
    """Three-panel summary figure saved to ``path``.

    ``rows`` is a list of dicts with keys ``host``, ``metrics`` (as returned
    by :func:`compute_pma`), ``mu_hg_ra``, ``mu_hg_dec``, ``e_mu_hg_ra``,
    ``e_mu_hg_dec``, ``mu_gaia_ra``, ``mu_gaia_dec``, ``e_mu_gaia_ra``,
    ``e_mu_gaia_dec``, ``chi2_max`` and ``flagged``.

    Top panel: grouped horizontal bars of the three 2D anomaly significances
    per host, with flag (4 sigma) and strong (5 sigma) threshold lines.
    Bottom panels: long-baseline proper motion ``mu_HG`` against Gaia's
    instantaneous proper motion ``mu_G`` for the RA* and Dec components, with
    error bars and the 1:1 line; deviations from the line are the anomaly.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if not rows:
        raise ValueError("make_pma_plot requires at least one row")

    def _finite(v: Any) -> float:
        try:
            f = float(v)
        except (TypeError, ValueError):
            return 0.0
        return f if np.isfinite(f) else 0.0

    rows_sorted = sorted(rows, key=lambda r: _finite(r.get("chi2_max")))
    names = [r["host"] for r in rows_sorted]
    y = np.arange(len(rows_sorted))
    fig = plt.figure(figsize=(14.5, 11.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1.0], hspace=0.32, wspace=0.22)
    ax0 = fig.add_subplot(gs[0, :])

    bar_h = 0.26
    series = [("gaia_minus_hip", "(a) Gaia - Hipparcos pm difference", "#d1495b"),
              ("hg_minus_gaia", "(b) long-baseline mu_HG - Gaia pm", "#00798c"),
              ("hg_minus_hip", "(c) long-baseline mu_HG - Hipparcos pm", "#edae49")]
    for k, (key, label, color) in enumerate(series):
        vals = [_finite(r["metrics"][key]["chi2_2d"]) for r in rows_sorted]
        ax0.barh(y + (k - 1) * bar_h, vals, height=bar_h, color=color, label=label, edgecolor="none")
    ax0.axvline(chi2_threshold, color="black", ls="--", lw=1.2,
                label=f"flag threshold ({chi2_threshold:g}$\\sigma$, 2D)")
    ax0.axvline(strong_threshold, color="black", ls=":", lw=1.2,
                label=f"strong threshold ({strong_threshold:g}$\\sigma$, 2D)")
    ax0.set_yticks(y)
    ax0.set_yticklabels(names, fontsize=9)
    ax0.set_xlabel(r"2D anomaly significance  $\chi_{2D}=\sqrt{z_{RA}^2+z_{Dec}^2}$  ($\sigma$)")
    ax0.set_title(title, fontsize=12)
    ax0.grid(axis="x", alpha=0.3)
    ax0.legend(loc="lower right", fontsize=8, framealpha=0.95)
    xmax = max([chi2_threshold, strong_threshold] + [_finite(r.get("chi2_max")) for r in rows_sorted])
    ax0.set_xlim(0, max(6.0, xmax * 1.08))

    labelled = sorted(rows_sorted, key=lambda r: _finite(r.get("chi2_max")), reverse=True)[:6]
    labelled_names = {r["host"] for r in labelled}

    for ax, comp, unit_label in ((fig.add_subplot(gs[1, 0]), "ra", r"$\mu_{\alpha*}$"),
                                 (fig.add_subplot(gs[1, 1]), "dec", r"$\mu_{\delta}$")):
        for r in rows_sorted:
            xv = _finite(r[f"mu_gaia_{comp}"])
            yv = _finite(r[f"mu_hg_{comp}"])
            xe = _finite(r[f"e_mu_gaia_{comp}"])
            ye = _finite(r[f"e_mu_hg_{comp}"])
            is_flag = bool(r.get("flagged"))
            color = "#d1495b" if is_flag else "#4a6fa5"
            ax.errorbar(xv, yv, xerr=xe, yerr=ye, fmt="o", ms=4.5, color=color,
                        ecolor=color, elinewidth=0.8, capsize=2, alpha=0.9)
            if r["host"] in labelled_names:
                ax.annotate(r["host"], (xv, yv), xytext=(4, 3), textcoords="offset points",
                            fontsize=7.5, color=color)
        lo = min([_finite(r[f"mu_gaia_{comp}"]) for r in rows_sorted]
                 + [_finite(r[f"mu_hg_{comp}"]) for r in rows_sorted])
        hi = max([_finite(r[f"mu_gaia_{comp}"]) for r in rows_sorted]
                 + [_finite(r[f"mu_hg_{comp}"]) for r in rows_sorted])
        pad = 0.08 * (hi - lo if hi > lo else 1.0)
        ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], color="grey", ls="--", lw=1, label="1:1 (no anomaly)")
        ax.set_xlim(lo - pad, hi + pad)
        ax.set_ylim(lo - pad, hi + pad)
        ax.set_xlabel(f"Gaia DR3 {unit_label} (mas/yr)")
        ax.set_ylabel(f"Long-baseline {unit_label} = mu_HG (mas/yr)")
        ax.set_title(f"{unit_label}: mu_HG vs Gaia proper motion (red = flagged)", fontsize=10)
        ax.grid(alpha=0.3)
        ax.legend(loc="upper left", fontsize=8)

    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
