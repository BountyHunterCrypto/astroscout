"""Rubin/LSST Solar System object pipeline: pure numerical and parsing functions.

No network access and no logging happen here.  Everything operates on plain
Python / NumPy arrays and dictionaries so that the numerical machinery can be
unit-tested with synthetic data and reused by ``run.py``.

Scientific conventions used throughout
--------------------------------------
* Rubin difference-image fluxes (``psfFlux``, ``apFlux``) are in nanojanskys (nJy).
  AB magnitude: ``m = -2.5 log10(F_nJy) + 31.4`` (the exact AB zero point is
  31.4086; 31.4 is the standard round value used by Rubin/Fink documentation).
* Rubin ``midpointMjdTai`` is a Modified Julian Date in the TAI time scale.
  ``JD_UTC = MJD_TAI + 2400000.5 - (TAI - UTC)/86400`` with TAI - UTC = 37 s
  (valid since 2017-01-01; JPL Horizons uses the last known leap second for
  future dates).
* H-G phase system (Bowell et al. 1989):
      Phi1(a) = exp(-3.33 tan(a/2)^0.63)
      Phi2(a) = exp(-1.87 tan(a/2)^1.22)
      V(a)    = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1 + G Phi2)
  where a is the Sun-asteroid-observer phase angle (deg), r the heliocentric
  distance and Delta the observer-target distance (both au).  The reduced
  magnitude is ``m_red = m - 5 log10(r * Delta)``.
"""
from __future__ import annotations

import datetime as _dt
import math
import re
from collections import Counter
from typing import Any

import numpy as np

# --------------------------------------------------------------------------- constants
AB_ZP_NJY = 31.4          # m_AB = -2.5 log10(F_nJy) + 31.4
MJD_TO_JD = 2400000.5
TAI_MINUS_UTC_S = 37.0    # constant since 2017-01-01 (no leap second added since)
DEFAULT_G_STEP = 0.01
MIN_PHASE_DETECTIONS = 5
MIN_PHASE_SPAN_DEG = 5.0
BAND_COLORS = {"u": "#7b3294", "g": "#1b9e77", "r": "#d95f02", "i": "#7570b3", "z": "#e7298a", "y": "#66a61e"}


# --------------------------------------------------------------------------- flux / magnitudes
def flux_to_ab_mag(flux_njy: Any, flux_err_njy: Any = None, zp: float = AB_ZP_NJY) -> Any:
    """Convert Rubin/Fink flux in nJy to AB magnitude (and optionally its 1-sigma error).

    Non-positive or non-finite fluxes give NaN magnitudes; the magnitude error is
    ``(2.5 / ln 10) * sigma_F / F``.
    """
    flux = np.asarray(flux_njy, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        mag = np.where(np.isfinite(flux) & (flux > 0), -2.5 * np.log10(np.abs(flux)) + zp, np.nan)
    if flux_err_njy is None:
        return mag if mag.ndim else float(mag)
    ferr = np.asarray(flux_err_njy, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        merr = np.where(np.isfinite(ferr) & np.isfinite(flux) & (flux > 0), (2.5 / np.log(10.0)) * np.abs(ferr) / flux, np.nan)
    if mag.ndim == 0:
        return float(mag), float(merr)
    return mag, merr


def reduced_magnitude(mag: Any, r_helio_au: Any, delta_au: Any) -> np.ndarray:
    """Reduced magnitude m_red = m - 5 log10(r * Delta) with distances in au."""
    m = np.asarray(mag, dtype=float)
    r = np.asarray(r_helio_au, dtype=float)
    d = np.asarray(delta_au, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(np.isfinite(m) & np.isfinite(r) & np.isfinite(d) & (r > 0) & (d > 0), m - 5.0 * np.log10(r * d), np.nan)
    return out


# --------------------------------------------------------------------------- H-G phase system
def hg_phi1(alpha_deg: Any) -> np.ndarray:
    """Bowell et al. (1989) first phase function Phi1(alpha)."""
    a = np.radians(np.asarray(alpha_deg, dtype=float))
    t = np.tan(a / 2.0)
    with np.errstate(invalid="ignore"):
        return np.exp(-3.33 * np.power(np.clip(t, 0.0, None), 0.63))


def hg_phi2(alpha_deg: Any) -> np.ndarray:
    """Bowell et al. (1989) second phase function Phi2(alpha)."""
    a = np.radians(np.asarray(alpha_deg, dtype=float))
    t = np.tan(a / 2.0)
    with np.errstate(invalid="ignore"):
        return np.exp(-1.87 * np.power(np.clip(t, 0.0, None), 1.22))


def hg_phase_term(alpha_deg: Any, G: float) -> np.ndarray:
    """Phase term -2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)) added to H."""
    base = (1.0 - float(G)) * hg_phi1(alpha_deg) + float(G) * hg_phi2(alpha_deg)
    with np.errstate(divide="ignore", invalid="ignore"):
        return -2.5 * np.log10(np.clip(base, 1e-300, None))


def _g_grid(g_grid: Any = None, g_step: float = DEFAULT_G_STEP) -> np.ndarray:
    if g_grid is not None:
        return np.asarray(g_grid, dtype=float)
    n = int(round(1.0 / float(g_step)))
    return np.round(np.linspace(0.0, 1.0, n + 1), 6)


def fit_hg(alpha_deg: Any, m_red: Any, m_red_err: Any, *, g_grid: Any = None,
           g_step: float = DEFAULT_G_STEP) -> dict[str, Any]:
    """Fit the H-G phase curve to one band (or band-agnostic) photometry.

    For every trial slope parameter G on a grid in [0, 1] the absolute magnitude
    H is solved by weighted linear least squares (closed form, weights 1/sigma^2)
    and the G with the smallest chi-square is adopted.  The 1-sigma interval on G
    is the set of grid points with chi2 <= chi2_min + 1.  The formal error on H
    is the weighted-mean error at fixed G (it does not include the G uncertainty).
    """
    a = np.asarray(alpha_deg, dtype=float)
    y = np.asarray(m_red, dtype=float)
    s = np.asarray(m_red_err, dtype=float)
    good = np.isfinite(a) & np.isfinite(y) & np.isfinite(s) & (s > 0)
    a, y, s = a[good], y[good], s[good]
    n = int(a.size)
    out: dict[str, Any] = {"ok": False, "n": n}
    if n < 2:
        out["reason"] = f"only {n} valid photometric point(s); at least 2 are needed for an H-G fit"
        return out
    span = float(a.max() - a.min())
    out.update({"alpha_min_deg": float(a.min()), "alpha_max_deg": float(a.max()), "alpha_span_deg": span})
    if span <= 0:
        out["reason"] = "no phase-angle coverage (all points at the same phase angle)"
        return out

    grid = _g_grid(g_grid, g_step)
    w = 1.0 / s ** 2
    wsum = float(w.sum())
    chi2s, hs, herrs = [], [], []
    for g in grid:
        pt = hg_phase_term(a, g)
        h = float(np.sum(w * (y - pt)) / wsum)
        chi2s.append(float(np.sum(((y - h - pt) / s) ** 2)))
        hs.append(h)
        herrs.append(float(1.0 / math.sqrt(wsum)))
    chi2s = np.asarray(chi2s, dtype=float)
    i = int(np.argmin(chi2s))
    g_best = float(grid[i])
    h_best = hs[i]
    chi2 = float(chi2s[i])
    resid = y - h_best - hg_phase_term(a, g_best)
    dof = max(n - 2, 1)
    within = grid[chi2s <= chi2 + 1.0]
    out.update({
        "ok": True,
        "H": h_best,
        "H_err": herrs[i],
        "G": g_best,
        "G_range_1sigma": [float(within.min()), float(within.max())],
        "G_boundary": bool(g_best <= grid[0] + 1e-9 or g_best >= grid[-1] - 1e-9),
        "chi2": chi2,
        "dof": dof,
        "chi2red": chi2 / dof,
        "rms_mag": float(np.sqrt(np.mean(resid ** 2))),
        "alpha_min_deg": float(a.min()),
        "alpha_max_deg": float(a.max()),
        "alpha_span_deg": span,
        "n": n,
        "g_step": float(grid[1] - grid[0]) if grid.size > 1 else None,
    })
    return out


def fit_hg_multiband(bands: Any, alpha_deg: Any, m_red: Any, m_red_err: Any, *, g_grid: Any = None,
                     g_step: float = DEFAULT_G_STEP) -> dict[str, Any]:
    """Joint multi-band H-G fit: one shared G, one absolute magnitude H per band.

    For each trial G the model ``m_red = H_band + phase_term(alpha, G)`` is linear
    in the per-band H values, so each H_band is the inverse-variance weighted mean
    of ``m_red - phase_term``.  This lets a target with modest per-band coverage
    still constrain the phase slope G using all detections while keeping the
    band-to-band colour offsets free.
    """
    b = np.asarray([str(x) for x in bands])
    a = np.asarray(alpha_deg, dtype=float)
    y = np.asarray(m_red, dtype=float)
    s = np.asarray(m_red_err, dtype=float)
    good = np.isfinite(a) & np.isfinite(y) & np.isfinite(s) & (s > 0)
    b, a, y, s = b[good], a[good], y[good], s[good]
    n = int(a.size)
    out: dict[str, Any] = {"ok": False, "n": n}
    unique = sorted(set(b.tolist()))
    if n < len(unique) + 2 or not unique:
        out["reason"] = f"only {n} valid point(s) in {len(unique)} band(s); too few for a joint fit"
        return out
    span = float(a.max() - a.min())
    if span <= 0:
        out["reason"] = "no phase-angle coverage (all points at the same phase angle)"
        return out

    grid = _g_grid(g_grid, g_step)
    masks = {band: (b == band) for band in unique}
    weights = {band: 1.0 / s[masks[band]] ** 2 for band in unique}
    wsums = {band: float(weights[band].sum()) for band in unique}
    chi2s = []
    h_tables = []
    for g in grid:
        pt = hg_phase_term(a, g)
        chi2 = 0.0
        hs: dict[str, float] = {}
        for band in unique:
            m = masks[band]
            w = weights[band]
            h = float(np.sum(w * (y[m] - pt[m])) / wsums[band])
            hs[band] = h
            chi2 += float(np.sum(((y[m] - h - pt[m]) / s[m]) ** 2))
        chi2s.append(chi2)
        h_tables.append(hs)
    chi2s = np.asarray(chi2s, dtype=float)
    i = int(np.argmin(chi2s))
    g_best = float(grid[i])
    chi2 = float(chi2s[i])
    hs = h_tables[i]
    pt_best = hg_phase_term(a, g_best)
    resid = np.empty(n, dtype=float)
    h_by_band: dict[str, dict[str, Any]] = {}
    for band in unique:
        m = masks[band]
        resid[m] = y[m] - hs[band] - pt_best[m]
        h_by_band[band] = {
            "H": float(hs[band]),
            "H_err": float(1.0 / math.sqrt(wsums[band])),
            "n": int(m.sum()),
            "alpha_min_deg": float(a[m].min()),
            "alpha_max_deg": float(a[m].max()),
            "alpha_span_deg": float(a[m].max() - a[m].min()),
        }
    dof = max(n - len(unique) - 1, 1)
    within = grid[chi2s <= chi2 + 1.0]
    out.update({
        "ok": True,
        "G": g_best,
        "G_range_1sigma": [float(within.min()), float(within.max())],
        "G_boundary": bool(g_best <= grid[0] + 1e-9 or g_best >= grid[-1] - 1e-9),
        "chi2": chi2,
        "dof": dof,
        "chi2red": chi2 / dof,
        "rms_mag": float(np.sqrt(np.mean(resid ** 2))),
        "alpha_min_deg": float(a.min()),
        "alpha_max_deg": float(a.max()),
        "alpha_span_deg": span,
        "n": n,
        "bands": unique,
        "H_by_band": h_by_band,
        "g_step": float(grid[1] - grid[0]) if grid.size > 1 else None,
    })
    return out


def phase_coverage_ok(n_detections: Any, alpha_min_deg: Any, alpha_max_deg: Any, *,
                      min_detections: int = MIN_PHASE_DETECTIONS, min_span_deg: float = MIN_PHASE_SPAN_DEG) -> bool:
    """True if a data set is sufficient for an H-G phase-curve fit.

    Criterion: at least ``min_detections`` (5) valid photometric points spanning
    more than ``min_span_deg`` (5 deg) in phase angle.
    """
    try:
        n = int(n_detections)
        lo = float(alpha_min_deg)
        hi = float(alpha_max_deg)
    except (TypeError, ValueError):
        return False
    if not (math.isfinite(lo) and math.isfinite(hi)):
        return False
    return n >= min_detections and (hi - lo) > min_span_deg


# --------------------------------------------------------------------------- geometry
def angular_sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> Any:
    """Great-circle angular separation in arcseconds (haversine, inputs in degrees)."""
    ra1 = np.radians(np.asarray(ra1, dtype=float))
    dec1 = np.radians(np.asarray(dec1, dtype=float))
    ra2 = np.radians(np.asarray(ra2, dtype=float))
    dec2 = np.radians(np.asarray(dec2, dtype=float))
    dra = ra2 - ra1
    ddec = dec2 - dec1
    a = np.sin(ddec / 2.0) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin(dra / 2.0) ** 2
    a = np.clip(a, 0.0, 1.0)
    sep = 2.0 * np.arcsin(np.sqrt(a))
    out = np.degrees(sep) * 3600.0
    return out if out.ndim else float(out)


def compute_residuals(ra_obs: Any, dec_obs: Any, ra_pred: Any, dec_pred: Any) -> dict[str, Any]:
    """Observed-minus-computed (O-C) astrometric residuals in arcseconds.

    Returns per-detection separation, dRA*cos(dec) and dDec (all in arcsec, with
    O-C sign convention: positive dRA*cos(dec) means the observed position is east
    of the prediction) and a summary (median, mean, RMS, max, ...).
    """
    ra_o = np.asarray(ra_obs, dtype=float)
    dec_o = np.asarray(dec_obs, dtype=float)
    ra_p = np.asarray(ra_pred, dtype=float)
    dec_p = np.asarray(dec_pred, dtype=float)
    ra_o, dec_o, ra_p, dec_p = np.broadcast_arrays(ra_o, dec_o, ra_p, dec_p)
    good = np.isfinite(ra_o) & np.isfinite(dec_o) & np.isfinite(ra_p) & np.isfinite(dec_p)
    sep = np.full(ra_o.shape, np.nan, dtype=float)
    dra = np.full(ra_o.shape, np.nan, dtype=float)
    ddec = np.full(ra_o.shape, np.nan, dtype=float)
    if good.any():
        sep[good] = angular_sep_arcsec(ra_o[good], dec_o[good], ra_p[good], dec_p[good])
        dra[good] = (((ra_o[good] - ra_p[good] + 180.0) % 360.0) - 180.0) * np.cos(np.radians(dec_o[good])) * 3600.0
        ddec[good] = (dec_o[good] - dec_p[good]) * 3600.0
    s = sep[good]
    summary: dict[str, Any] = {"n": int(s.size)}
    if s.size:
        summary.update({
            "median_arcsec": float(np.median(s)),
            "mean_arcsec": float(np.mean(s)),
            "rms_arcsec": float(np.sqrt(np.mean(s ** 2))),
            "max_arcsec": float(np.max(s)),
            "min_arcsec": float(np.min(s)),
            "p95_arcsec": float(np.percentile(s, 95)),
            "median_dra_cosdec_arcsec": float(np.nanmedian(dra[good])),
            "rms_dra_cosdec_arcsec": float(np.sqrt(np.nanmean(dra[good] ** 2))),
            "median_ddec_arcsec": float(np.nanmedian(ddec[good])),
            "rms_ddec_arcsec": float(np.sqrt(np.nanmean(ddec[good] ** 2))),
        })
    else:
        for key in ("median_arcsec", "mean_arcsec", "rms_arcsec", "max_arcsec", "min_arcsec", "p95_arcsec",
                    "median_dra_cosdec_arcsec", "rms_dra_cosdec_arcsec", "median_ddec_arcsec", "rms_ddec_arcsec"):
            summary[key] = float("nan")
    return {"sep_arcsec": sep, "dra_cosdec_arcsec": dra, "ddec_arcsec": ddec, "summary": summary}


# --------------------------------------------------------------------------- sexagesimal / time helpers
def sexagesimal_to_deg(text: Any) -> float:
    """Convert '18 37 02.38', '-34 46 44.3' or '18:37:02.38' to decimal degrees (sign-aware).

    NOTE: JPL Horizons prints right ascension in hours (HMS).  Multiply the result
    of this function by 15 for RA columns such as 'R.A._(ICRF)'; declination
    columns ('DEC__(ICRF)') are already degrees.
    """
    s = str(text).strip().replace('"', "").replace("'", "")
    sign = -1.0 if s.startswith("-") else 1.0
    parts = re.split(r"[:\s]+", s.lstrip("+-").strip())
    vals = [float(p) for p in parts if p != ""]
    if not vals:
        raise ValueError(f"cannot parse sexagesimal {text!r}")
    deg = vals[0]
    if len(vals) > 1:
        deg += vals[1] / 60.0
    if len(vals) > 2:
        deg += vals[2] / 3600.0
    return sign * deg


_MONTHS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
_MJD_EPOCH = _dt.datetime(1858, 11, 17, 0, 0, 0)
_J2000 = _dt.datetime(2000, 1, 1, 12, 0, 0)


def date_to_jd(date_str: Any) -> float:
    """Parse a Horizons UTC date string ('2026-Apr-04 23:59:19.788') to JD (UTC)."""
    s = str(date_str).strip()
    m = re.match(r"^(\d{4})-([A-Za-z]{3})-(\d{1,2})(?:\.(\d+))?\s+(\d{1,2}):(\d{2}):(\d{2}(?:\.\d+)?)$", s)
    if not m:
        raise ValueError(f"cannot parse Horizons date {date_str!r}")
    year = int(m.group(1))
    month = _MONTHS[m.group(2)[:3].title()]
    day = int(m.group(3))
    hour = int(m.group(5))
    minute = int(m.group(6))
    sec_f = float(m.group(7))
    sec = int(sec_f)
    micro = int(round((sec_f - sec) * 1e6))
    dt = _dt.datetime(year, month, day, hour, minute, sec, micro)
    return 2451545.0 + (dt - _J2000).total_seconds() / 86400.0


def mjd_to_date_str(mjd: Any) -> str:
    """Convert an MJD (UTC) to a 'YYYY-MM-DD' calendar date string."""
    return (_MJD_EPOCH + _dt.timedelta(days=float(mjd))).strftime("%Y-%m-%d")


def tai_mjd_to_jd_utc(mjd_tai: Any, tai_minus_utc_s: float = TAI_MINUS_UTC_S) -> np.ndarray:
    """Convert Rubin midpointMjdTai (MJD, TAI) to JD (UTC) for JPL Horizons TLIST."""
    return np.asarray(mjd_tai, dtype=float) + MJD_TO_JD - float(tai_minus_utc_s) / 86400.0


# --------------------------------------------------------------------------- Fink SSoFT parsing / selection
def parse_ssoft_schema(schema: Any) -> dict[str, Any]:
    """Summarise the Fink SSoFT schema response (column name -> type, description)."""
    if not isinstance(schema, dict):
        raise ValueError("SSoFT schema is not a JSON object")
    columns = []
    for name, meta in schema.items():
        if isinstance(meta, dict):
            columns.append({"name": name, "type": meta.get("type"), "description": meta.get("description")})
        else:
            columns.append({"name": name, "type": None, "description": str(meta)})
    names = [c["name"] for c in columns]
    bands = ["u", "g", "r", "i", "z", "y"]
    groups = {
        "H": [n for n in names if n.startswith("H_")],
        "err_H": [n for n in names if n.startswith("err_H_")],
        "G": [n for n in names if n.startswith("G_")],
        "err_G": [n for n in names if n.startswith("err_G_")],
        "n_obs": [n for n in names if n.startswith("n_obs")],
        "n_days": [n for n in names if n.startswith("n_days")],
        "min_phase": [n for n in names if n.startswith("min_phase")],
        "max_phase": [n for n in names if n.startswith("max_phase")],
        "rms": [n for n in names if n.startswith("rms")],
        "median_error_phot": [n for n in names if n.startswith("median_error_phot")],
        "fit_quality": [n for n in ("chi2red", "fit", "status", "flag", "version", "designation") if n in names],
        "astrometry": [n for n in names if n.endswith("_astrometry")],
    }
    return {"n_columns": len(columns), "names": names, "columns": columns, "bands": bands, "groups": groups}


def _as_float(v: Any) -> float | None:
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _as_int(v: Any) -> int | None:
    f = _as_float(v)
    return int(round(f)) if f is not None else None


def select_ssoft_targets(rows: list[dict[str, Any]], *, n_targets: int = 5, min_obs: int = 50,
                         min_phase_span_deg: float = 5.0, h_min: float = 5.0, h_max: float = 25.0) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Select analysis targets from the SSoFT table deterministically.

    Eligibility: non-empty ``sso_name``, non-null ``H_r`` (plausible range), an
    IAU number ``sso_number`` (so SBDB / MPC / Horizons resolve the object
    unambiguously), ``n_obs >= min_obs`` and phase-angle coverage
    ``max_phase - min_phase >= min_phase_span_deg``.  Eligible rows are sorted by
    ``last_jd`` descending (most recently observed first), then by ``n_obs``
    descending and ``sso_name`` ascending; the first ``n_targets`` are returned.
    """
    stats: dict[str, Any] = {"n_rows": len(rows)}
    n_name = n_hr = n_numbered = n_obs_ok = n_phase_ok = 0
    eligible: list[dict[str, Any]] = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        name = (r.get("sso_name") or "").strip() if isinstance(r.get("sso_name"), str) else ""
        if not name:
            continue
        n_name += 1
        h_r = _as_float(r.get("H_r"))
        if h_r is None:
            continue
        n_hr += 1
        number = _as_int(r.get("sso_number"))
        if number is None:
            continue
        n_numbered += 1
        n_obs = _as_int(r.get("n_obs")) or 0
        if n_obs < min_obs:
            continue
        n_obs_ok += 1
        pmin = _as_float(r.get("min_phase"))
        pmax = _as_float(r.get("max_phase"))
        if pmin is None or pmax is None:
            continue
        span = pmax - pmin
        if span < min_phase_span_deg:
            continue
        n_phase_ok += 1
        last_jd = _as_float(r.get("last_jd"))
        if last_jd is None or not (h_min <= h_r <= h_max):
            continue
        eligible.append({
            "sso_name": name,
            "sso_number": number,
            "last_jd": last_jd,
            "H_r": h_r,
            "n_obs": n_obs,
            "min_phase": pmin,
            "max_phase": pmax,
            "phase_span": span,
        })
    eligible.sort(key=lambda d: (-d["last_jd"], -d["n_obs"], d["sso_name"]))
    selected = eligible[: int(n_targets)]
    criteria = {
        "non_empty_sso_name": True,
        "non_null_H_r": True,
        "plausible_H_r_range": [h_min, h_max],
        "numbered_object": True,
        "min_n_obs": int(min_obs),
        "min_phase_span_deg": float(min_phase_span_deg),
        "sort": "last_jd descending, then n_obs descending, then sso_name ascending",
        "n_targets": int(n_targets),
    }
    stats.update({
        "n_with_name": n_name,
        "n_with_H_r": n_hr,
        "n_numbered": n_numbered,
        "n_with_n_obs_ge_min": n_obs_ok,
        "n_with_phase_span_ge_min": n_phase_ok,
        "n_eligible": len(eligible),
        "n_selected": len(selected),
        "criteria": criteria,
    })
    return selected, stats


# --------------------------------------------------------------------------- Fink SSO light curve parsing
def _num_col(detections: list[dict[str, Any]], key: str) -> np.ndarray | None:
    """Extract a numeric column from Fink detection dicts; None if absent everywhere."""
    if not any(key in d for d in detections):
        return None
    out = np.full(len(detections), np.nan, dtype=float)
    for i, d in enumerate(detections):
        v = d.get(key)
        if v is None or isinstance(v, bool):
            continue
        try:
            f = float(v)
        except (TypeError, ValueError):
            continue
        out[i] = f
    return out


def _str_col(detections: list[dict[str, Any]], key: str) -> np.ndarray | None:
    if not any(key in d for d in detections):
        return None
    return np.asarray(["" if d.get(key) is None else str(d.get(key)) for d in detections], dtype=object)


def _bool_col(detections: list[dict[str, Any]], key: str) -> np.ndarray | None:
    if not any(key in d for d in detections):
        return None
    out = np.zeros(len(detections), dtype=bool)
    for i, d in enumerate(detections):
        out[i] = bool(d.get(key)) if d.get(key) is not None else False
    return out


def parse_fink_sso(detections: list[dict[str, Any]]) -> dict[str, Any]:
    """Parse Fink /api/v1/sso per-detection records into arrays.

    Schema discovered from the live API: every Rubin/LSST field carries the
    schema prefix ``r:`` (e.g. ``r:psfFlux``, ``r:midpointMjdTai``, ``r:ra``,
    ``r:designation``) plus one Fink field ``f:sso_name``.  The prefix is NOT the
    filter band: the physical filter is the value of ``r:band`` (u, g, r, i, z, y).
    Photometry uses ``psfFlux``/``psfFluxErr`` when present (falling back to
    ``apFlux``/``apFluxErr``).  The same records also carry per-detection
    Miriade-style ephemeris quantities (``r:phaseAngle``, ``r:helioRange``,
    ``r:topoRange``, ``r:ephRa``, ``r:ephDec``, ``r:ephOffset``); they are parsed
    when present but JPL Horizons is queried independently in ``run.py``.
    """
    if not isinstance(detections, list):
        raise ValueError("Fink SSO payload is not a list of detection dictionaries")
    rows = [d for d in detections if isinstance(d, dict)]

    # ---- detect the schema prefix empirically (key ending in ':band')
    prefix = None
    for d in rows:
        for k in d:
            if k.endswith(":band"):
                prefix = k[: -len("band")]
                break
        if prefix:
            break
    if prefix is None:
        prefix = "r:"

    # ---- keep rows with a finite midpoint MJD, sort ascending in time
    mjd_all = _num_col(rows, prefix + "midpointMjdTai")
    if mjd_all is None:
        raise ValueError(f"Fink SSO records have no {prefix}midpointMjdTai column")
    order = np.argsort(np.where(np.isfinite(mjd_all), mjd_all, np.inf), kind="stable")
    rows = [rows[i] for i in order if np.isfinite(mjd_all[i])]
    n_skipped = len(detections) - len(rows)

    mjd = _num_col(rows, prefix + "midpointMjdTai")
    if mjd is None or mjd.size == 0:
        raise ValueError("no Fink SSO detections with a finite midpointMjdTai")
    band_arr = _str_col(rows, prefix + "band")
    if band_arr is None:
        band_arr = np.full(mjd.size, "?", dtype=object)
    band_arr = np.asarray([str(b).strip().lower() if str(b).strip() else "?" for b in band_arr], dtype=object)

    # ---- flux column preference: psfFlux/psfFluxErr, else apFlux/apFluxErr
    psf = _num_col(rows, prefix + "psfFlux")
    psf_err = _num_col(rows, prefix + "psfFluxErr")
    ap = _num_col(rows, prefix + "apFlux")
    ap_err = _num_col(rows, prefix + "apFluxErr")
    if psf is not None and np.isfinite(psf).any():
        flux, flux_err, flux_kind = psf, psf_err, "psf"
    elif ap is not None:
        flux, flux_err, flux_kind = ap, ap_err, "ap"
    else:
        flux, flux_err, flux_kind = np.full(mjd.size, np.nan), None, "none"
    if flux_err is None:
        flux_err = np.full(mjd.size, np.nan)
    mag, mag_err = flux_to_ab_mag(flux, flux_err)
    phot_valid = np.isfinite(flux) & (flux > 0) & np.isfinite(flux_err) & (flux_err > 0)

    ra = _num_col(rows, prefix + "ra")
    dec = _num_col(rows, prefix + "dec")
    ra_err = _num_col(rows, prefix + "raErr")
    dec_err = _num_col(rows, prefix + "decErr")
    if ra is None:
        ra = np.full(mjd.size, np.nan)
    if dec is None:
        dec = np.full(mjd.size, np.nan)
    astrom_valid = np.isfinite(ra) & np.isfinite(dec)

    def opt_num(name: str) -> np.ndarray | None:
        return _num_col(rows, prefix + name)

    designation_col = _str_col(rows, prefix + "designation")
    fink_name_col = _str_col(rows, "f:sso_name")
    designation = next((x for x in (designation_col.tolist() if designation_col is not None else []) if x), None)
    fink_name = next((x for x in (fink_name_col.tolist() if fink_name_col is not None else []) if x), None)
    dia_ids = _num_col(rows, prefix + "diaSourceId")
    visits = _num_col(rows, prefix + "visit")
    reliability = opt_num("reliability")
    snr = opt_num("snr")
    psf_flag = _bool_col(rows, prefix + "psfFlux_flag")
    ap_flag = _bool_col(rows, prefix + "apFlux_flag")

    # ---- ephemeris columns (present in the standard /api/v1/sso response)
    phase_angle = opt_num("phaseAngle")
    r_helio = opt_num("helioRange")
    delta = opt_num("topoRange")
    eph_ra = opt_num("ephRa")
    eph_dec = opt_num("ephDec")
    eph_offset = opt_num("ephOffset")
    eph_offset_ra = opt_num("ephOffsetRa")
    eph_offset_dec = opt_num("ephOffsetDec")
    has_ephem = all(x is not None for x in (phase_angle, r_helio, delta, eph_ra, eph_dec))

    band_counts = {str(k): int(v) for k, v in sorted(Counter(band_arr.tolist()).items())}
    keys = sorted({k for d in rows for k in d.keys()})
    return {
        "prefix": prefix,
        "flux_kind": flux_kind,
        "flux_column": f"{prefix}{'psfFlux' if flux_kind == 'psf' else ('apFlux' if flux_kind == 'ap' else 'none')}",
        "flux_err_column": f"{prefix}{'psfFluxErr' if flux_kind == 'psf' else ('apFluxErr' if flux_kind == 'ap' else 'none')}",
        "n_rows": int(mjd.size),
        "n_skipped_no_time": int(max(n_skipped, 0)),
        "n_valid_photometry": int(phot_valid.sum()),
        "n_valid_astrometry": int(astrom_valid.sum()),
        "mjd": mjd,
        "jd_tai": mjd + MJD_TO_JD,
        "jd_utc": mjd + MJD_TO_JD - TAI_MINUS_UTC_S / 86400.0,
        "band": band_arr,
        "flux": flux,
        "flux_err": flux_err,
        "mag": mag,
        "mag_err": mag_err,
        "phot_valid": phot_valid,
        "astrom_valid": astrom_valid,
        "ra": ra,
        "dec": dec,
        "ra_err_arcsec": ra_err * 3600.0 if ra_err is not None else None,
        "dec_err_arcsec": dec_err * 3600.0 if dec_err is not None else None,
        "snr": snr,
        "reliability": reliability,
        "psf_flag": psf_flag,
        "ap_flag": ap_flag,
        "dia_source_id": dia_ids,
        "visit": visits,
        "phase_angle": phase_angle,
        "r_helio": r_helio,
        "delta": delta,
        "eph_ra": eph_ra,
        "eph_dec": eph_dec,
        "eph_offset": eph_offset,
        "eph_offset_ra": eph_offset_ra,
        "eph_offset_dec": eph_offset_dec,
        "has_ephemeris_columns": bool(has_ephem),
        "designation": designation,
        "sso_name_fink": fink_name,
        "band_counts": band_counts,
        "keys": keys,
        "n_keys": len(keys),
        "prefixes": sorted({k.split(":", 1)[0] for k in keys if ":" in k}),
    }


def lightcurve_summary(lc: dict[str, Any]) -> dict[str, Any]:
    """Compact, JSON-friendly summary of a parsed Fink SSO light curve."""
    mjd = lc["mjd"]
    pv = lc["phot_valid"]
    mag = lc["mag"]
    merr = lc["mag_err"]
    alpha = lc.get("phase_angle")
    out: dict[str, Any] = {
        "n_detections": lc["n_rows"],
        "n_valid_photometry": lc["n_valid_photometry"],
        "n_valid_astrometry": lc["n_valid_astrometry"],
        "n_skipped_no_time": lc["n_skipped_no_time"],
        "bands": lc["band_counts"],
        "n_bands": len(lc["band_counts"]),
        "schema_prefix": lc["prefix"],
        "prefixes": lc["prefixes"],
        "n_columns": lc["n_keys"],
        "flux_kind": lc["flux_kind"],
        "flux_column": lc["flux_column"],
        "flux_err_column": lc["flux_err_column"],
        "mjd_min": float(mjd.min()),
        "mjd_max": float(mjd.max()),
        "arc_days": float(mjd.max() - mjd.min()),
        "jd_min": float(mjd.min() + MJD_TO_JD),
        "jd_max": float(mjd.max() + MJD_TO_JD),
        "has_fink_ephemeris_columns": lc["has_ephemeris_columns"],
        "designation": lc["designation"],
        "fink_sso_name": lc["sso_name_fink"],
        "n_unique_visits": int(np.unique(lc["visit"][np.isfinite(lc["visit"])]).size) if lc.get("visit") is not None else None,
    }
    if pv.any():
        out.update({
            "mag_min": float(np.nanmin(mag[pv])),
            "mag_max": float(np.nanmax(mag[pv])),
            "median_mag_err": float(np.nanmedian(merr[pv])),
            "median_snr": float(np.nanmedian(lc["snr"][pv])) if lc.get("snr") is not None else None,
        })
    if alpha is not None and np.isfinite(alpha).any():
        out.update({"phase_min_deg": float(np.nanmin(alpha)), "phase_max_deg": float(np.nanmax(alpha)),
                    "phase_span_deg": float(np.nanmax(alpha) - np.nanmin(alpha))})
    if lc.get("r_helio") is not None and np.isfinite(lc["r_helio"]).any():
        out["r_helio_range_au"] = [float(np.nanmin(lc["r_helio"])), float(np.nanmax(lc["r_helio"]))]
    if lc.get("delta") is not None and np.isfinite(lc["delta"]).any():
        out["delta_range_au"] = [float(np.nanmin(lc["delta"])), float(np.nanmax(lc["delta"]))]
    return out


# --------------------------------------------------------------------------- SBDB / MPC parsing
def parse_sbdb(payload: dict[str, Any]) -> dict[str, Any]:
    """Extract the fields we use from a JPL SBDB lookup payload."""
    if not isinstance(payload, dict) or "object" not in payload:
        raise ValueError("SBDB payload has no 'object'")
    obj = payload.get("object") or {}
    orb = payload.get("orbit") or {}
    phys = {p.get("name"): p.get("value") for p in (payload.get("phys_par") or []) if isinstance(p, dict)}
    elements = {}
    for e in orb.get("elements") or []:
        if isinstance(e, dict) and e.get("name"):
            elements[e["name"]] = e.get("value")

    def fnum(v: Any) -> float | None:
        return _as_float(v)

    return {
        "fullname": obj.get("fullname"),
        "des": obj.get("des"),
        "spkid": obj.get("spkid"),
        "kind": obj.get("kind"),
        "orbit_class": (obj.get("orbit_class") or {}).get("name"),
        "orbit_class_code": (obj.get("orbit_class") or {}).get("code"),
        "neo": obj.get("neo"),
        "pha": obj.get("pha"),
        "orbit_id": orb.get("orbit_id") or obj.get("orbit_id"),
        "H": fnum(phys.get("H")),
        "diameter_km": fnum(phys.get("diameter")),
        "albedo": fnum(phys.get("albedo")),
        "phys_par": phys,
        "a_au": fnum(elements.get("a")),
        "e": fnum(elements.get("e")),
        "i_deg": fnum(elements.get("i")),
        "q_au": fnum(elements.get("q")),
        "moid_au": fnum(orb.get("moid")),
        "n_obs_used": _as_int(orb.get("n_obs_used")),
        "rms_arcsec": fnum(orb.get("rms")),
        "data_arc_days": fnum(orb.get("data_arc")),
        "first_obs": orb.get("first_obs"),
        "last_obs": orb.get("last_obs"),
        "n_close_approaches": len(payload.get("ca_data") or []),
    }


def mpc_packed_number(number: Any) -> str | None:
    """MPC packed IAU number for objects below 620000 (e.g. 174505 -> 'H4505').

    Objects numbered 620000 and above use the extended '~' packing, which is not
    implemented here; None is returned for them (the provisional designation
    stem is used for cross-matching instead).
    """
    n = _as_int(number)
    if n is None or n < 0:
        return None
    if n < 100000:
        return f"{n:05d}"
    if n < 620000:
        q = n // 10000
        if 10 <= q <= 35:
            first = chr(ord("A") + q - 10)       # 100000-359999 -> A..Z
        elif 36 <= q <= 61:
            first = chr(ord("a") + q - 36)       # 360000-619999 -> a..z
        else:
            return None
        return first + f"{n % 10000:04d}"
    return None


def provisional_stem(designation: Any) -> str | None:
    """Packed provisional-designation stem, e.g. '2003 BU55' -> 'K03B' (century+year+half-month).

    Used only as a conservative cross-match token against the packed designation
    columns of MPC 80-column records.
    """
    if not isinstance(designation, str):
        return None
    m = re.match(r"^\s*(\d{4})\s+([A-Z])([A-Z])\s*\d+", designation)
    if not m:
        return None
    year = int(m.group(1))
    century = {18: "I", 19: "J", 20: "K"}.get(year // 100)
    if century is None:
        return None
    return f"{century}{year % 100:02d}{m.group(2)}"


def _date_token_to_jd(token: str) -> float | None:
    """Parse an MPC OBS80 date token ('1999 09 08.34436') to JD (UTC-like)."""
    m = re.match(r"^\s*(\d{4})\s+(\d{1,2})\s+(\d{1,2}(?:\.\d+)?)", token)
    if not m:
        return None
    year, month, day_f = int(m.group(1)), int(m.group(2)), float(m.group(3))
    day = int(day_f)
    frac = day_f - day
    try:
        dt = _dt.datetime(year, month, day)
    except ValueError:
        return None
    return 2451545.0 + (dt - _J2000).total_seconds() / 86400.0 + frac


def parse_mpc_obs80(lines: list[str], *, packed_number: str | None = None,
                    provisional_stem: str | None = None) -> dict[str, Any]:
    """Summarise MPC 80-column astrometric observation records.

    OBS80 layout used: cols 1-12 packed designation(s), col 15 note2, cols 16-32
    UTC date, cols 33-44 RA, cols 45-56 Dec, cols 66-70 magnitude, col 71 band,
    cols 78-80 observatory code.
    """
    clean = [ln for ln in (lines or []) if isinstance(ln, str) and ln.strip()]
    codes: Counter[str] = Counter()
    packed: Counter[str] = Counter()
    jds: list[float] = []
    dates: list[str] = []
    n_num = n_stem = n_parsed = 0
    for ln in clean:
        line = ln.ljust(80)
        code = line[77:80].strip()
        if code:
            codes[code] += 1
        head = line[0:12]
        if head.strip():
            packed[head] += 1
        if packed_number and packed_number in head:
            n_num += 1
        if provisional_stem and provisional_stem in head:
            n_stem += 1
        date = line[15:32].strip()
        jd = _date_token_to_jd(date)
        if jd is not None:
            n_parsed += 1
            jds.append(jd)
            dates.append(date)
    first_date = last_date = None
    first_jd = last_jd = None
    first_cal = last_cal = None
    if jds:
        i0 = int(np.argmin(jds))
        i1 = int(np.argmax(jds))
        first_jd, last_jd = float(jds[i0]), float(jds[i1])
        first_date = re.sub(r"\s+", " ", dates[i0])
        last_date = re.sub(r"\s+", " ", dates[i1])
        first_cal = mjd_to_date_str(first_jd - MJD_TO_JD)
        last_cal = mjd_to_date_str(last_jd - MJD_TO_JD)
    return {
        "n_lines": len(clean),
        "n_parsed_dates": n_parsed,
        "n_X05": int(codes.get("X05", 0)),
        "n_observatories": len(codes),
        "top_observatories": [[c, int(k)] for c, k in codes.most_common(5)],
        "first_date": first_date,
        "last_date": last_date,
        "first_calendar_date": first_cal,
        "last_calendar_date": last_cal,
        "first_jd": first_jd,
        "last_jd": last_jd,
        "packed_number_checked": packed_number,
        "n_packed_number_match": int(n_num),
        "provisional_stem_checked": provisional_stem,
        "n_provisional_stem_match": int(n_stem),
        "n_distinct_packed_designations": len(packed),
        "top_packed_designations": [[p.strip(), int(k)] for p, k in packed.most_common(3)],
        "sample_first_line": clean[0].rstrip() if clean else None,
        "sample_last_line": clean[-1].rstrip() if clean else None,
    }


# --------------------------------------------------------------------------- Horizons parsing
def parse_horizons_json(payload: Any) -> list[dict[str, Any]]:
    """Extract CSV records from a raw JPL Horizons JSON response (``result`` text).

    Mirrors the parsing done by ``astroscout_core.crossmatch.horizons_ephemeris``
    so that cached raw Horizons responses can be re-parsed offline and unit-tested.
    """
    result = payload.get("result", "") if isinstance(payload, dict) else ""
    if "$$SOE" not in result or "$$EOE" not in result:
        raise ValueError("Horizons response contains no $$SOE/$$EOE ephemeris block")
    head, rest = result.split("$$SOE", 1)
    body, _ = rest.split("$$EOE", 1)
    header_line = ""
    for ln in reversed(head.splitlines()):
        if "JDTDB" in ln or "Date__(UT)" in ln or "Date__(TDB)" in ln:
            header_line = ln.strip()
            break
    headers = [h.strip().strip('"') for h in header_line.split(",")]
    records: list[dict[str, Any]] = []
    for ln in body.strip().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        parts = [p.strip().strip('"') for p in ln.split(",")]
        rec: dict[str, Any] = {}
        for i, p in enumerate(parts):
            key = headers[i] if i < len(headers) and headers[i] else f"col{i}"
            rec[key] = p
        records.append(rec)
    return records


def parse_horizons_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Parse the CSV records returned by ``crossmatch.horizons_ephemeris``.

    Horizons observer tables with QUANTITIES='1,20,24' and CSV_FORMAT=YES have
    columns ``Date__(UT)__HR:MN:SC.fff``, blanks, ``R.A._(ICRF)`` (hours, HMS),
    ``DEC__(ICRF)`` (deg, DMS), ``delta`` (au, topocentric observer-target range),
    ``deldot`` (km/s) and ``S-T-O`` (deg, Sun-Target-Observer angle, the phase
    angle to within a few arcsec).  Column names are located by substring so the
    parser tolerates minor header changes.
    """
    recs = [r for r in (records or []) if isinstance(r, dict)]
    if not recs:
        return {"n": 0, "ra_deg": np.array([]), "dec_deg": np.array([]), "delta_au": np.array([]),
                "alpha_deg": np.array([]), "jd_utc": np.array([]), "date_str": [], "keys": []}
    keys = list(recs[0].keys())
    ra_key = next((k for k in keys if "R.A." in k.upper() or k.upper().startswith("RA")), None)
    dec_key = next((k for k in keys if k.upper().startswith("DEC")), None)
    delta_key = next((k for k in keys if k.lower() == "delta" or k.lower().startswith("delta")), None)
    alpha_key = next((k for k in keys if "S-T-O" in k.upper() or "ALPHA" in k.upper()), None)
    date_key = next((k for k in keys if "DATE" in k.upper() or "JDTDB" in k.upper()), None)
    if ra_key is None or dec_key is None:
        raise ValueError(f"Horizons records lack RA/Dec columns; keys={keys}")
    n = len(recs)
    ra = np.full(n, np.nan)
    dec = np.full(n, np.nan)
    delta = np.full(n, np.nan)
    alpha = np.full(n, np.nan)
    jd = np.full(n, np.nan)
    date_str: list[str] = []
    for i, r in enumerate(recs):
        try:
            ra[i] = sexagesimal_to_deg(r[ra_key]) * 15.0  # Horizons R.A. is HMS -> degrees
        except Exception:
            pass
        try:
            dec[i] = sexagesimal_to_deg(r[dec_key])
        except Exception:
            pass
        if delta_key is not None:
            try:
                delta[i] = float(r[delta_key])
            except (TypeError, ValueError, KeyError):
                pass
        if alpha_key is not None:
            try:
                alpha[i] = float(r[alpha_key])
            except (TypeError, ValueError, KeyError):
                pass
        ds = str(r.get(date_key, "")) if date_key is not None else ""
        date_str.append(ds)
        try:
            jd[i] = date_to_jd(ds)
        except Exception:
            pass
    return {
        "n": n, "keys": keys, "ra_key": ra_key, "dec_key": dec_key, "delta_key": delta_key,
        "alpha_key": alpha_key, "date_key": date_key,
        "ra_deg": ra, "dec_deg": dec, "delta_au": delta, "alpha_deg": alpha, "jd_utc": jd,
        "date_str": date_str,
    }


# --------------------------------------------------------------------------- plotting
def make_summary_plot(path: Any, targets: list[dict[str, Any]], *, title: str | None = None, dpi: int = 130) -> None:
    """Combined per-target figure: light curve, H-G phase curve and O-C residuals.

    ``targets`` is a list of dictionaries with keys: ``name``, ``number``, ``mjd``,
    ``mag``, ``mag_err``, ``band``, ``phot_valid``, ``alpha``, ``m_red``,
    ``resid_mjd``, ``sep``, ``dra``, ``ddec``, ``resid_summary`` and
    ``phase_curve`` (the dictionary produced in ``run.py``).  Each target is one
    row with three panels: (left) magnitude vs MJD per band, (middle) reduced
    magnitude vs phase angle with H-G fit curves, (right) O-C separation vs MJD.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import ScalarFormatter

    n = len(targets)
    if n == 0:
        raise ValueError("no targets to plot")
    fig, axes = plt.subplots(n, 3, figsize=(16.5, 3.35 * n + 0.7), squeeze=False)
    for row, t in enumerate(targets):
        ax_lc, ax_ph, ax_res = axes[row]
        name = t.get("name", "?")
        number = t.get("number", "")
        mjd = np.asarray(t["mjd"], dtype=float)
        mag = np.asarray(t["mag"], dtype=float)
        merr = np.asarray(t["mag_err"], dtype=float)
        band = np.asarray([str(b) for b in t["band"]], dtype=object)
        pv = np.asarray(t["phot_valid"], dtype=bool) & np.isfinite(mag) & np.isfinite(merr)

        # ---------------- panel 1: light curve
        bands_here = sorted(set(band[pv].tolist()))
        for b in bands_here:
            m = pv & (band == b)
            if not m.any():
                continue
            ax_lc.errorbar(mjd[m], mag[m], yerr=merr[m], fmt="o", ms=3.4, lw=0.7, alpha=0.85,
                           color=BAND_COLORS.get(b, "#555555"), label=f"{b} ({int(m.sum())})")
        ax_lc.invert_yaxis()
        ax_lc.set_xlabel("MJD (TAI, midpoint of exposure)")
        ax_lc.set_ylabel("AB magnitude (inverted)")
        ax_lc.set_title(f"{name} ({number}) — Rubin/Fink detections: {int(np.isfinite(mjd).sum())}, bands {', '.join(bands_here)}", fontsize=9.5)
        ax_lc.legend(loc="best", fontsize=7, ncol=min(len(bands_here), 4), framealpha=0.85)
        ax_lc.xaxis.set_major_formatter(ScalarFormatter(useOffset=False))
        ax_lc.ticklabel_format(axis="x", style="plain", useOffset=False)
        ax_lc.grid(alpha=0.2, lw=0.5)

        # ---------------- panel 2: H-G phase curve
        alpha = np.asarray(t.get("alpha", np.full_like(mjd, np.nan)), dtype=float)
        m_red = np.asarray(t.get("m_red", np.full_like(mjd, np.nan)), dtype=float)
        pv_ph = pv & np.isfinite(alpha) & np.isfinite(m_red)
        for b in bands_here:
            m = pv_ph & (band == b)
            if not m.any():
                continue
            ax_ph.errorbar(alpha[m], m_red[m], yerr=merr[m], fmt="o", ms=3.4, lw=0.7, alpha=0.8,
                           color=BAND_COLORS.get(b, "#555555"), label=b)
        pc = t.get("phase_curve") or {}
        attempted = bool(pc.get("attempted"))
        lines: list[str] = []
        if pv_ph.any():
            a_lo, a_hi = float(np.nanmin(alpha[pv_ph])), float(np.nanmax(alpha[pv_ph]))
            grid_a = np.linspace(a_lo, a_hi, 120)
            joint = pc.get("joint")
            per_band = pc.get("per_band") or {}
            ref = pc.get("reference_band")
            if attempted and joint and joint.get("ok"):
                g_j = float(joint["G"])
                for b, hb in (joint.get("H_by_band") or {}).items():
                    y_model = hb["H"] + hg_phase_term(grid_a, g_j)
                    ax_ph.plot(grid_a, y_model, "-", lw=1.3, alpha=0.85, color=BAND_COLORS.get(b, "#555555"))
                lines.append(f"joint fit: G = {g_j:.2f} (1σ grid {joint['G_range_1sigma'][0]:.2f}–{joint['G_range_1sigma'][1]:.2f}), rms = {joint['rms_mag']:.3f} mag")
                ref_fit = per_band.get(ref) if ref else None
                if isinstance(ref_fit, dict) and ref_fit.get("ok"):
                    y_ref = ref_fit["H"] + hg_phase_term(grid_a, ref_fit["G"])
                    ax_ph.plot(grid_a, y_ref, "--", lw=1.6, color="black",
                               label=f"{ref}-band fit: H={ref_fit['H']:.3f}, G={ref_fit['G']:.2f}")
                    lines.append(f"{ref}-band fit: H = {ref_fit['H']:.3f} ± {ref_fit['H_err']:.3f}, G = {ref_fit['G']:.2f} (1σ {ref_fit['G_range_1sigma'][0]:.2f}–{ref_fit['G_range_1sigma'][1]:.2f})")
                elif ref and ref in (joint.get("H_by_band") or {}):
                    hb = joint["H_by_band"][ref]
                    lines.append(f"joint H_{ref} = {hb['H']:.3f} ± {hb['H_err']:.3f} (no single-band {ref} fit)")
                ssoft_h = pc.get("ssoft_H_ref")
                if ssoft_h is not None:
                    ssoft_g = pc.get("ssoft_G_ref")
                    g_txt = f"{float(ssoft_g):.2f}" if ssoft_g is not None else "n/a"
                    lines.append(f"SSoFT H_{ref} = {float(ssoft_h):.3f} (G = {g_txt})")
                ax_ph.legend(loc="lower left", fontsize=7, framealpha=0.85)
            else:
                reason = pc.get("reason") or "insufficient phase coverage"
                lines.append("fit NOT attempted:")
                lines.append(reason.replace("fit not attempted: ", ""))
                ssoft_h = pc.get("ssoft_H_ref")
                if ssoft_h is not None:
                    ax_ph.axhline(float(ssoft_h), color="black", ls="--", lw=1.0, alpha=0.7)
                    lines.append(f"dashed: SSoFT H_{ref} = {float(ssoft_h):.3f} (zero-phase reference)")
        ax_ph.invert_yaxis()
        ax_ph.set_xlabel("Phase angle α (deg)")
        ax_ph.set_ylabel("Reduced mag  m − 5log10(rΔ) (inverted)")
        ax_ph.set_title("H-G phase curve", fontsize=9.5)
        ax_ph.grid(alpha=0.2, lw=0.5)
        if lines:
            ax_ph.text(0.02, 0.97, "\n".join(lines), transform=ax_ph.transAxes, fontsize=6.8, va="top", ha="left",
                       bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#bbbbbb", alpha=0.88))

        # ---------------- panel 3: O-C residuals
        rmjd = np.asarray(t.get("resid_mjd", np.array([])), dtype=float)
        sep = np.asarray(t.get("sep", np.array([])), dtype=float)
        dra = np.asarray(t.get("dra", np.array([])), dtype=float)
        ddec = np.asarray(t.get("ddec", np.array([])), dtype=float)
        rs = t.get("resid_summary") or {}
        if sep.size:
            ax_res.plot(rmjd, dra, "^", ms=2.6, color="#9fb8d6", alpha=0.8, label="ΔRA·cosδ")
            ax_res.plot(rmjd, ddec, "v", ms=2.6, color="#e8a87c", alpha=0.8, label="ΔDec")
            ax_res.plot(rmjd, sep, "o", ms=3.4, color="#1f3b5c", alpha=0.9, label="separation")
            med = rs.get("median_arcsec")
            if med is not None and np.isfinite(med):
                ax_res.axhline(float(med), color="black", ls="--", lw=0.9)
            ax_res.legend(loc="upper right", fontsize=7, ncol=3, framealpha=0.85)
            ax_res.text(0.02, 0.97,
                        f"median = {rs.get('median_arcsec', float('nan')):.3f}″\nRMS = {rs.get('rms_arcsec', float('nan')):.3f}″\nmax = {rs.get('max_arcsec', float('nan')):.3f}″\nN = {rs.get('n', 0)}",
                        transform=ax_res.transAxes, fontsize=7.2, va="top", ha="left",
                        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#bbbbbb", alpha=0.88))
        ax_res.set_xlabel("MJD (TAI)")
        ax_res.set_ylabel("O − C (arcsec)")
        ax_res.set_title("Astrometric residuals: Rubin − JPL Horizons (topocentric X05)", fontsize=9.5)
        ax_res.xaxis.set_major_formatter(ScalarFormatter(useOffset=False))
        ax_res.ticklabel_format(axis="x", style="plain", useOffset=False)
        ax_res.grid(alpha=0.2, lw=0.5)

    if title:
        fig.suptitle(title, fontsize=12.5, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.975 if title else 1.0))
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
