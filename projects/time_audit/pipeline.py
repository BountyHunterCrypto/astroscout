"""Time-standard audit pipeline: pure numerical and parsing functions (no network, no logging).

Everything here operates on plain Python / NumPy arrays and dictionaries so the
time-scale conversions, Fink/Horizons parsing, astrometric residual and transit
epoch-arithmetic machinery can be unit-tested with synthetic data and reused by
``run.py``.  Every time-scale conversion goes through
:mod:`astroscout_core.time_audit` (which wraps ``astropy.time``).

Conventions used throughout
---------------------------
* Rubin/Fink ``midpointMjdTai`` is an MJD in the **TAI** time scale:
  ``JD(TAI) = midpointMjdTai + 2400000.5``.  The true UTC epoch is obtained with
  ``time_audit.tai_to_utc_jd`` (subtracts TAI-UTC = 37 s in 2026).  The
  "uncorrected" comparison deliberately treats ``JD(TAI)`` as if it were
  ``JD(UTC)``, which is what happens when an MJD(TAI) value is fed to a
  UTC-based tool without conversion.
* JPL Horizons ``TLIST`` values are interpreted as JD(UTC); the observer table
  is integrated internally in TDB from the orbit and the CSV ``Date__(UT)``
  column echoes the requested UTC epochs.
* TESS BTJD = BJD - 2457000, Kepler BKJD = BJD - 2454833,
  MJD = JD - 2400000.5, and BJD is a barycentric Julian date in TDB.
* Gaia DR3 astrometry refers to epoch J2016.0 (TCB); Hipparcos to J1991.25.
"""
from __future__ import annotations

import csv
import datetime as _dt
import io
import math
import re
from typing import Any

import numpy as np

from astroscout_core import time_audit as ta
from astroscout_core.util import angular_sep_arcsec

MJD_TO_JD = float(ta.MJD_OFFSET)            # 2400000.5
BTJD_OFFSET = float(ta.BTJD_OFFSET)         # 2457000.0
BKJD_OFFSET = float(ta.BKJD_OFFSET)         # 2454833.0
REFERENCE_EPOCH_ISO = "2026-12-21T00:00:00"
TAI_MINUS_UTC_S = 37.0                      # constant since 2017-01-01 (astropy handles history)
TT_MINUS_TAI_S = 32.184
HORIZONS_BATCH = 60                         # Horizons truncates very long TLIST requests
AB_ZP_NJY = 31.4


# =========================================================================== 1. time-scale audit table
def time_scale_audit(jd_utc: float | None = None) -> dict[str, Any]:
    """Audit table + offsets of TAI, TT, TDB and TCB relative to UTC at one epoch.

    Wraps :func:`astroscout_core.time_audit.audit_table` and
    :func:`astroscout_core.time_audit.scale_offsets_seconds` and adds the epoch
    constants (BTJD/BKJD/MJD offsets and the Gaia/Hipparcos reference epochs).
    """
    if jd_utc is None:
        jd_utc = ta.reference_utc_jd()
    jd_utc = float(jd_utc)
    offsets = ta.scale_offsets_seconds(jd_utc)
    rows = ta.audit_table(jd_utc)
    return {
        "reference_epoch_iso": REFERENCE_EPOCH_ISO,
        "jd_utc": jd_utc,
        "offsets": offsets,
        "offset_bars": offset_bars(offsets),
        "rows": rows,
        "epoch_constants": epoch_constants(),
    }


def offset_bars(offsets: dict[str, float]) -> list[dict[str, Any]]:
    """Bar-chart rows for the four absolute scale offsets relative to UTC (seconds)."""
    return [
        {"label": "TAI − UTC", "key": "TAI_minus_UTC_s", "seconds": float(offsets["TAI_minus_UTC_s"]),
         "note": "atomic time; Rubin midpointMjdTai is MJD(TAI)"},
        {"label": "TT − UTC", "key": "TT_minus_UTC_s", "seconds": float(offsets["TT_minus_UTC_s"]),
         "note": "TT = TAI + 32.184 s"},
        {"label": "TDB − UTC", "key": "TDB_minus_UTC_s", "seconds": float(offsets["TDB_minus_UTC_s"]),
         "note": "Horizons / BJD time argument (TDB = TT + periodic ms)"},
        {"label": "TCB − UTC", "key": "TCB_minus_UTC_s", "seconds": float(offsets["TCB_minus_UTC_s"]),
         "note": "barycentric coordinate time; Gaia DR3 reference scale"},
    ]


def epoch_constants() -> dict[str, Any]:
    """Mission/catalogue epoch offsets and Julian-year reference epochs (from time_audit)."""
    gaia_jd = float(ta.julian_year_to_jd(ta.GAIA_DR3_EPOCH_YEAR))
    hip_jd = float(ta.julian_year_to_jd(ta.HIPPARCOS_EPOCH_YEAR))
    base_years = float(ta.hip_gaia_baseline_years())
    return {
        "btjd_offset_days": BTJD_OFFSET,
        "bkjd_offset_days": BKJD_OFFSET,
        "mjd_offset_days": MJD_TO_JD,
        "btjd_minus_bkjd_days": BTJD_OFFSET - BKJD_OFFSET,
        "gaia_epoch_year": float(ta.GAIA_DR3_EPOCH_YEAR),
        "hipparcos_epoch_year": float(ta.HIPPARCOS_EPOCH_YEAR),
        "gaia_epoch_jd": gaia_jd,
        "hipparcos_epoch_jd": hip_jd,
        "hipparcos_gaia_baseline_years": base_years,
        "hipparcos_gaia_baseline_days": gaia_jd - hip_jd,
        "days_per_julian_year": 365.25,
        "gaia_reference_scale": "TCB",
        "hipparcos_reference_scale": "J1991.25 (catalogue epoch; see van Leeuwen 2007)",
    }


# =========================================================================== 2. Fink SSO parsing
def _num_col(rows: list[dict[str, Any]], key: str) -> np.ndarray | None:
    """Extract a float column from Fink detection dicts; None if the key is absent everywhere."""
    if not any(key in d for d in rows):
        return None
    out = np.full(len(rows), np.nan, dtype=float)
    for i, d in enumerate(rows):
        v = d.get(key)
        if v is None or isinstance(v, bool):
            continue
        try:
            f = float(v)
        except (TypeError, ValueError):
            continue
        out[i] = f
    return out


def _str_col(rows: list[dict[str, Any]], key: str) -> np.ndarray | None:
    if not any(key in d for d in rows):
        return None
    return np.asarray(["" if d.get(key) is None else str(d.get(key)) for d in rows], dtype=object)


def _raw_col(rows: list[dict[str, Any]], key: str) -> list[str]:
    return ["" if d.get(key) is None else str(d.get(key)) for d in rows]


def detect_fink_prefix(detections: list[dict[str, Any]]) -> str:
    """Detect the schema prefix of a Fink SSO payload from the key ending in ':band'."""
    for d in detections or []:
        if not isinstance(d, dict):
            continue
        for k in d:
            if isinstance(k, str) and k.endswith(":band"):
                return k[: -len("band")]
    return "r:"


def flux_to_ab_mag(flux_njy: Any, flux_err_njy: Any = None) -> Any:
    """Rubin/Fink psfFlux (nJy) to AB magnitude: m = -2.5 log10(F_nJy) + 31.4."""
    flux = np.asarray(flux_njy, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        mag = np.where(np.isfinite(flux) & (flux > 0), -2.5 * np.log10(np.abs(flux)) + AB_ZP_NJY, np.nan)
    if flux_err_njy is None:
        return mag if mag.ndim else float(mag)
    ferr = np.asarray(flux_err_njy, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        merr = np.where(np.isfinite(ferr) & np.isfinite(flux) & (flux > 0),
                        (2.5 / np.log(10.0)) * np.abs(ferr) / flux, np.nan)
    if mag.ndim == 0:
        return float(mag), float(merr)
    return mag, merr


def fink_epoch_table(mjd_tai: Any) -> dict[str, np.ndarray]:
    """Convert an array of MJD(TAI) epochs to JD(TAI), JD(UTC) and JD(TDB).

    JD(TAI) = MJD_TAI + 2400000.5 is the "naive" epoch that a UTC-based tool
    would use if the TAI label were ignored.  JD(UTC) = tai_to_utc_jd(JD_TAI)
    subtracts TAI-UTC (37 s in 2026); JD(TDB) = utc_to_tdb_jd(JD_UTC) is the
    time argument of JPL Horizons / BJD.
    """
    mjd = np.atleast_1d(np.asarray(mjd_tai, dtype=float))
    jd_tai = mjd + MJD_TO_JD
    jd_utc = np.full(mjd.shape, np.nan, dtype=float)
    jd_tdb = np.full(mjd.shape, np.nan, dtype=float)
    for i, j in enumerate(jd_tai):
        if np.isfinite(j):
            u = ta.tai_to_utc_jd(float(j))
            jd_utc[i] = u
            jd_tdb[i] = ta.utc_to_tdb_jd(float(u))
    return {
        "mjd_tai": mjd,
        "jd_tai": jd_tai,
        "jd_utc": jd_utc,
        "jd_tdb": jd_tdb,
        "tai_minus_utc_s": (jd_tai - jd_utc) * 86400.0,
        "tdb_minus_naive_s": (jd_tdb - jd_tai) * 86400.0,
    }


def parse_fink_sso_detections(detections: list[dict[str, Any]]) -> dict[str, Any]:
    """Parse a Fink ``/api/v1/sso`` payload (list of per-detection dicts) into arrays.

    The Rubin/LSST fields carry a schema prefix (``r:`` in the live API) that is
    *not* the filter band; the band is the value of ``r:band``.  The prefix is
    detected empirically from the key ending in ``:band``.  Rows without a finite
    ``midpointMjdTai`` are dropped and the rest are sorted by time.

    Returns arrays: ``mjd_tai``, ``jd_tai`` (naive), ``jd_utc`` (TAI->UTC via
    astropy), ``jd_tdb``, ``ra``/``dec`` (deg), ``band``, ``flux``/``flux_err``
    (nJy; psfFlux preferred, falling back to apFlux), ``mag``/``mag_err``,
    ``dia_source_id`` (strings, to preserve 64-bit ids), ``designation``,
    validity masks and a compact summary.
    """
    if not isinstance(detections, list):
        raise ValueError("Fink SSO payload is not a list of detection dictionaries")
    all_rows = [d for d in detections if isinstance(d, dict)]
    prefix = detect_fink_prefix(all_rows)
    mjd_all = _num_col(all_rows, prefix + "midpointMjdTai")
    if mjd_all is None:
        raise ValueError(f"Fink SSO records have no {prefix}midpointMjdTai column")
    finite_time = np.isfinite(mjd_all)
    order = np.argsort(np.where(finite_time, mjd_all, np.inf), kind="stable")
    rows = [all_rows[i] for i in order if finite_time[i]]
    n_skipped = len(detections) - len(rows)
    if not rows:
        raise ValueError("no Fink SSO detections with a finite midpointMjdTai")

    mjd_tai = _num_col(rows, prefix + "midpointMjdTai")
    epochs = fink_epoch_table(mjd_tai)

    band_col = _str_col(rows, prefix + "band")
    if band_col is None:
        band = np.full(len(rows), "?", dtype=object)
    else:
        band = np.asarray([(str(b).strip().lower() or "?") for b in band_col], dtype=object)

    psf = _num_col(rows, prefix + "psfFlux")
    psf_err = _num_col(rows, prefix + "psfFluxErr")
    ap = _num_col(rows, prefix + "apFlux")
    ap_err = _num_col(rows, prefix + "apFluxErr")
    if psf is not None and np.isfinite(psf).any():
        flux, flux_err, flux_kind = psf, psf_err, "psf"
    elif ap is not None:
        flux, flux_err, flux_kind = ap, ap_err, "ap"
    else:
        flux, flux_err, flux_kind = np.full(len(rows), np.nan), None, "none"
    if flux_err is None:
        flux_err = np.full(len(rows), np.nan)
    mag, mag_err = flux_to_ab_mag(flux, flux_err)
    phot_valid = np.isfinite(flux) & (flux > 0) & np.isfinite(flux_err) & (flux_err > 0)

    ra = _num_col(rows, prefix + "ra")
    dec = _num_col(rows, prefix + "dec")
    if ra is None:
        ra = np.full(len(rows), np.nan)
    if dec is None:
        dec = np.full(len(rows), np.nan)
    ra_err = _num_col(rows, prefix + "raErr")
    dec_err = _num_col(rows, prefix + "decErr")
    astrom_valid = np.isfinite(ra) & np.isfinite(dec)

    dia_ids = _raw_col(rows, prefix + "diaSourceId")
    designation_col = _str_col(rows, prefix + "designation")
    fink_name_col = _str_col(rows, "f:sso_name")
    designation = next((x for x in (designation_col.tolist() if designation_col is not None else []) if x), None)
    fink_name = next((x for x in (fink_name_col.tolist() if fink_name_col is not None else []) if x), None)

    # Fink attaches its own Miriade-style ephemeris columns to every SSO detection
    eph_ra = _num_col(rows, prefix + "ephRa")
    eph_dec = _num_col(rows, prefix + "ephDec")
    eph_offset = _num_col(rows, prefix + "ephOffset")
    has_ephem = all(x is not None for x in (eph_ra, eph_dec, eph_offset))

    keys = sorted({k for d in rows for k in d.keys()})
    bands_present = sorted(set(band.tolist()))
    band_counts = {b: int(np.sum(band == b)) for b in bands_present}
    summary = {
        "n_rows": int(len(rows)),
        "n_input": int(len(detections)),
        "n_skipped_no_time": int(max(n_skipped, 0)),
        "n_valid_astrometry": int(astrom_valid.sum()),
        "n_valid_photometry": int(phot_valid.sum()),
        "schema_prefix": prefix,
        "prefixes": sorted({k.split(":", 1)[0] for k in keys if ":" in k}),
        "n_columns": len(keys),
        "flux_kind": flux_kind,
        "flux_column": f"{prefix}{'psfFlux' if flux_kind == 'psf' else ('apFlux' if flux_kind == 'ap' else 'none')}",
        "designation": designation,
        "fink_sso_name": fink_name,
        "bands": band_counts,
        "mjd_tai_min": float(np.nanmin(mjd_tai)),
        "mjd_tai_max": float(np.nanmax(mjd_tai)),
        "arc_days": float(np.nanmax(mjd_tai) - np.nanmin(mjd_tai)),
    }
    if phot_valid.any():
        summary["mag_min"] = float(np.nanmin(mag[phot_valid]))
        summary["mag_max"] = float(np.nanmax(mag[phot_valid]))
        summary["median_mag_err"] = float(np.nanmedian(mag_err[phot_valid]))

    return {
        "prefix": prefix,
        "flux_kind": flux_kind,
        "mjd_tai": mjd_tai,
        "jd_tai": epochs["jd_tai"],
        "jd_utc": epochs["jd_utc"],
        "jd_tdb": epochs["jd_tdb"],
        "tai_minus_utc_s": epochs["tai_minus_utc_s"],
        "band": band,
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
        "dia_source_id": dia_ids,
        "designation": designation,
        "fink_sso_name": fink_name,
        "eph_ra": eph_ra if has_ephem else None,
        "eph_dec": eph_dec if has_ephem else None,
        "eph_offset": eph_offset if has_ephem else None,
        "has_ephemeris_columns": bool(has_ephem),
        "band_counts": band_counts,
        "keys": keys,
        "summary": summary,
    }


def fink_ephemeris_comparison(lc: dict[str, Any], hp_corrected: dict[str, Any],
                              hp_uncorrected: dict[str, Any]) -> dict[str, Any]:
    """Compare Fink's own Miriade-style ephemeris columns with our Horizons predictions.

    Fink's ``r:ephRa``/``r:ephDec`` are an independent (non-JPL) ephemeris evaluated at the
    same detections, and ``r:ephOffset`` is Fink's observed-minus-ephemeris separation.
    The separation between Fink's ephemeris and JPL Horizons measures the orbit-level
    disagreement between the two ephemeris solutions; when it is comparable to the 37 s
    sky-plane shift it can mask or mimic the TAI->UTC residual improvement.
    """
    if not lc.get("has_ephemeris_columns"):
        return {"available": False}
    eph_ra = np.asarray(lc["eph_ra"], dtype=float)
    eph_dec = np.asarray(lc["eph_dec"], dtype=float)
    obs_vs_fink = compute_angular_residuals(lc["ra"], lc["dec"], eph_ra, eph_dec)
    fink_vs_corr = compute_angular_residuals(eph_ra, eph_dec, hp_corrected["ra_deg"], hp_corrected["dec_deg"])
    fink_vs_uncorr = compute_angular_residuals(eph_ra, eph_dec, hp_uncorrected["ra_deg"], hp_uncorrected["dec_deg"])
    eph_off = np.asarray(lc["eph_offset"], dtype=float)
    return {
        "available": True,
        "fink_eph_offset_reported_median_arcsec": float(np.nanmedian(eph_off)),
        "observed_vs_fink_ephemeris": obs_vs_fink["summary"],
        "fink_ephemeris_vs_horizons_corrected": fink_vs_corr["summary"],
        "fink_ephemeris_vs_horizons_uncorrected": fink_vs_uncorr["summary"],
    }


def parse_sbdb_summary(payload: dict[str, Any]) -> dict[str, Any]:
    """Extract the orbit-quality fields used to interpret JPL Horizons residuals from an SBDB payload."""
    if not isinstance(payload, dict) or "object" not in payload:
        raise ValueError("SBDB payload has no 'object'")
    obj = payload.get("object") or {}
    orb = payload.get("orbit") or {}

    def fnum(v: Any) -> float | None:
        try:
            f = float(v)
            return f if math.isfinite(f) else None
        except (TypeError, ValueError):
            return None

    def inum(v: Any) -> int | None:
        f = fnum(v)
        return int(round(f)) if f is not None else None

    return {
        "fullname": obj.get("fullname"),
        "des": obj.get("des"),
        "orbit_class": (obj.get("orbit_class") or {}).get("name"),
        "orbit_id": orb.get("orbit_id") or obj.get("orbit_id"),
        "n_obs_used": inum(orb.get("n_obs_used")),
        "rms_arcsec": fnum(orb.get("rms")),
        "data_arc_days": fnum(orb.get("data_arc")),
        "first_obs": orb.get("first_obs"),
        "last_obs": orb.get("last_obs"),
        "moid_au": fnum(orb.get("moid")),
    }


# =========================================================================== 3. Horizons parsing / interpolation
_MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
_J2000_DATE = _dt.date(2000, 1, 1)
_DATE_RE = re.compile(r"^(\d{4})-([A-Za-z]{3})-(\d{1,2})(?:\.(\d+))?\s+(\d{1,2}):(\d{2}):(\d{2}(?:\.\d+)?)$")


def sexagesimal_to_deg(text: Any) -> float:
    """Convert '02 28 42.99', '-05 39 14.9' or '02:28:42.99' to decimal degrees (sign-aware).

    Horizons prints right ascension in hours (HMS); multiply the result by 15
    for RA columns.  Declination columns are already degrees.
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


_MJD_EPOCH_DATE = _dt.date(1858, 11, 17)


def mjd_to_date_str(mjd: Any) -> str:
    """Convert an MJD (UTC calendar days) to a 'YYYY-MM-DD' date string for Horizons START/STOP."""
    return (_MJD_EPOCH_DATE + _dt.timedelta(days=float(mjd))).strftime("%Y-%m-%d")


def horizons_date_to_jd(date_str: Any) -> float:
    """Parse a Horizons UTC date string ('2026-Nov-11 04:07:07.536') to JD(UTC).

    Calendar arithmetic on a UTC calendar date (no leap-second table needed:
    UTC calendar days are 86400 SI seconds long).  For modern dates this agrees
    with astropy's JD(UTC) to well below a millisecond.
    """
    s = str(date_str).strip()
    m = _DATE_RE.match(s)
    if not m:
        raise ValueError(f"cannot parse Horizons date {date_str!r}")
    year = int(m.group(1))
    month = _MONTHS[m.group(2)[:3].title()]
    day = int(m.group(3))
    hour = int(m.group(5))
    minute = int(m.group(6))
    sec_f = float(m.group(7))
    days = (_dt.date(year, month, day) - _J2000_DATE).days
    sec_of_day = hour * 3600.0 + minute * 60.0 + sec_f
    return 2451544.5 + days + sec_of_day / 86400.0


def parse_horizons_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Parse the CSV records returned by ``crossmatch.horizons_ephemeris``.

    For observer tables with ``QUANTITIES='1,20'`` (and optionally
    ``EXTRA_PREC='YES'``) the columns are ``Date__(UT)__HR:MN:SC.fff``,
    ``R.A._(ICRF)`` (hours, HMS), ``DEC__(ICRF)`` (deg, DMS), ``delta`` (au)
    and ``deldot`` (km/s).  Columns are located by substring so the parser
    tolerates minor header changes.
    """
    recs = [r for r in (records or []) if isinstance(r, dict)]
    if not recs:
        return {"n": 0, "keys": [], "ra_deg": np.array([]), "dec_deg": np.array([]),
                "delta_au": np.array([]), "deltadot_km_s": np.array([]), "jd": np.array([]),
                "date_str": [], "jd_scale": None, "ra_key": None, "dec_key": None, "date_key": None}
    keys = list(recs[0].keys())
    ra_key = next((k for k in keys if "R.A." in k.upper() or k.upper().startswith("RA")), None)
    dec_key = next((k for k in keys if k.upper().startswith("DEC")), None)
    date_key = next((k for k in keys if "JDTDB" in k.upper() or "DATE" in k.upper()), None)
    delta_key = next((k for k in keys if k.strip().lower() == "delta"), None)
    deldot_key = next((k for k in keys if k.strip().lower().startswith("deldot")), None)
    if ra_key is None or dec_key is None or date_key is None:
        raise ValueError(f"Horizons records lack RA/Dec/date columns; keys={keys}")
    n = len(recs)
    ra = np.full(n, np.nan)
    dec = np.full(n, np.nan)
    delta = np.full(n, np.nan)
    deldot = np.full(n, np.nan)
    jd = np.full(n, np.nan)
    date_str: list[str] = []
    jd_scale = "TDB" if "JDTDB" in date_key.upper() else "UTC"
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
        if deldot_key is not None:
            try:
                deldot[i] = float(r[deldot_key])
            except (TypeError, ValueError, KeyError):
                pass
        ds = str(r.get(date_key, ""))
        date_str.append(ds)
        try:
            if jd_scale == "TDB":
                jd[i] = float(r[date_key])
            else:
                jd[i] = horizons_date_to_jd(ds)
        except Exception:
            pass
    return {
        "n": n, "keys": keys, "jd_scale": jd_scale,
        "ra_key": ra_key, "dec_key": dec_key, "date_key": date_key,
        "delta_key": delta_key, "deldot_key": deldot_key,
        "ra_deg": ra, "dec_deg": dec, "delta_au": delta, "deltadot_km_s": deldot,
        "jd": jd, "jd_utc": jd if jd_scale == "UTC" else np.full(n, np.nan),
        "jd_tdb": jd if jd_scale == "TDB" else np.full(n, np.nan),
        "date_str": date_str,
    }


def horizons_result_to_records(payload: Any) -> list[dict[str, Any]]:
    """Extract CSV records from a raw Horizons JSON response (``result`` text).

    Mirrors the parsing done by ``astroscout_core.crossmatch.horizons_ephemeris``
    so cached raw Horizons responses can be re-parsed offline and unit-tested.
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


def format_tlist(jd_values: Any, decimals: int = 8) -> str:
    """Format a list of JDs as a Horizons TLIST parameter value (quoted, space-separated)."""
    vals = [float(v) for v in np.atleast_1d(jd_values)]
    return "'" + " ".join(f"{v:.{int(decimals)}f}" for v in vals) + "'"


def interpolate_horizons_grid(grid: dict[str, Any], jd_query: Any) -> dict[str, Any]:
    """Linearly interpolate Horizons RA/Dec (deg) from a time-ordered grid to query epochs.

    ``grid`` needs ``ra_deg``, ``dec_deg`` and a time array under ``jd`` (or
    ``jd_utc`` / ``jd_tdb``).  Right ascension is unwrapped before interpolation
    so a 359.9 -> 0.1 deg wrap is handled, and wrapped back to [0, 360) after.
    Query epochs outside the grid span (or non-finite) return NaN and are
    flagged ``inside=False``.
    """
    jd = grid.get("jd")
    if jd is None:
        jd = grid.get("jd_utc") if grid.get("jd_utc") is not None else grid.get("jd_tdb")
    jd = np.asarray(jd, dtype=float)
    ra = np.asarray(grid["ra_deg"], dtype=float)
    dec = np.asarray(grid["dec_deg"], dtype=float)
    good = np.isfinite(jd) & np.isfinite(ra) & np.isfinite(dec)
    if good.sum() < 2:
        raise ValueError("Horizons grid needs at least two finite (time, RA, Dec) points")
    jd, ra, dec = jd[good], ra[good], dec[good]
    order = np.argsort(jd, kind="stable")
    jd, ra, dec = jd[order], ra[order], dec[order]
    ra_unwrapped = np.degrees(np.unwrap(np.radians(ra)))

    q = np.atleast_1d(np.asarray(jd_query, dtype=float))
    inside = np.isfinite(q) & (q >= jd[0]) & (q <= jd[-1])
    out_ra = np.full(q.shape, np.nan, dtype=float)
    out_dec = np.full(q.shape, np.nan, dtype=float)
    if inside.any():
        out_ra[inside] = np.interp(q[inside], jd, ra_unwrapped) % 360.0
        out_dec[inside] = np.interp(q[inside], jd, dec)
    return {"ra_deg": out_ra, "dec_deg": out_dec, "inside": inside}


# =========================================================================== 4. astrometric residuals
def compute_angular_residuals(ra_obs: Any, dec_obs: Any, ra_pred: Any, dec_pred: Any) -> dict[str, Any]:
    """Observed-minus-computed (O-C) angular residuals in arcseconds.

    Returns per-detection great-circle separation ``sep_arcsec``,
    ``dra_cosdec_arcsec`` and ``ddec_arcsec`` (O-C sign: positive dRA*cos(dec)
    means the observed position is east of the prediction) plus a summary
    (n, median, mean, RMS, max, min, p95).
    """
    ra_o, dec_o, ra_p, dec_p = np.broadcast_arrays(
        np.asarray(ra_obs, dtype=float), np.asarray(dec_obs, dtype=float),
        np.asarray(ra_pred, dtype=float), np.asarray(dec_pred, dtype=float))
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
    keys = ("median_arcsec", "mean_arcsec", "rms_arcsec", "max_arcsec", "min_arcsec", "p95_arcsec",
            "median_dra_cosdec_arcsec", "rms_dra_cosdec_arcsec", "median_ddec_arcsec", "rms_ddec_arcsec")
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
        summary.update({k: float("nan") for k in keys})
    return {"sep_arcsec": sep, "dra_cosdec_arcsec": dra, "ddec_arcsec": ddec, "summary": summary, "good": good}


def rate_from_shift(shift_arcsec: float, offset_seconds: float) -> float:
    """Inverse of shift_arcsec_for_time_offset: apparent rate in degrees per day."""
    if offset_seconds == 0:
        return float("nan")
    rate_arcsec_per_hour = float(shift_arcsec) * 3600.0 / float(offset_seconds)
    return rate_arcsec_per_hour * 24.0 / 3600.0


def compare_uncorrected_corrected(res_uncorrected: dict[str, Any], res_corrected: dict[str, Any],
                                  predicted_shift_arcsec: float | None = None) -> dict[str, Any]:
    """Summarise the before/after (uncorrected vs TAI->UTC-corrected) residual comparison."""
    su = res_uncorrected["summary"]
    sc = res_corrected["summary"]
    sep_u = np.asarray(res_uncorrected["sep_arcsec"], dtype=float)
    sep_c = np.asarray(res_corrected["sep_arcsec"], dtype=float)
    both = np.isfinite(sep_u) & np.isfinite(sep_c)
    med_u, med_c = su["median_arcsec"], sc["median_arcsec"]
    out: dict[str, Any] = {
        "n": int(both.sum()),
        "uncorrected": su,
        "corrected": sc,
        "median_improvement_arcsec": float(med_u - med_c),
        "rms_improvement_arcsec": float(su["rms_arcsec"] - sc["rms_arcsec"]),
        "median_ratio_corrected_over_uncorrected": float(med_c / med_u) if med_u and med_u > 0 else float("nan"),
        "fraction_detections_improved": float(np.mean(sep_c[both] < sep_u[both])) if both.any() else float("nan"),
        "corrected_is_better": bool(np.isfinite(med_u) and np.isfinite(med_c) and med_c < med_u),
    }
    if predicted_shift_arcsec is not None:
        out["predicted_shift_median_arcsec"] = float(predicted_shift_arcsec)
        out["predicted_rate_deg_per_day"] = float(rate_from_shift(predicted_shift_arcsec, TAI_MINUS_UTC_S))
    return out


# =========================================================================== 5. epoch audit / transit arithmetic
def convert_bjd_epoch(pl_tranmid_bjd: float, offset_days: float) -> float:
    """Convert a full BJD epoch to a mission-relative epoch: BJD - offset_days."""
    return float(pl_tranmid_bjd) - float(offset_days)


def cycle_arithmetic(t0_converted: float, period: float, target_epoch: float) -> dict[str, Any]:
    """Extrapolate a linear ephemeris to the cycle nearest ``target_epoch``.

    ``n = round((target - t0) / P)``; ``predicted = t0 + n * P``;
    ``measured_minus_predicted = target - predicted``.
    """
    t0 = float(t0_converted)
    p = float(period)
    target = float(target_epoch)
    n = int(round((target - t0) / p))
    predicted = t0 + n * p
    diff = target - predicted
    return {
        "cycle": n,
        "predicted_epoch": predicted,
        "measured_minus_predicted_days": float(diff),
        "measured_minus_predicted_hours": float(diff * 24.0),
        "measured_minus_predicted_seconds": float(diff * 86400.0),
    }


def phase_residual_days(measured: float, predicted: float, period: float) -> float:
    """Wrap (measured - predicted) into [-P/2, +P/2) using the supplied period."""
    p = float(period)
    return float(((float(measured) - float(predicted) + p / 2.0) % p) - p / 2.0)


def transit_epoch_audit(*, planet: str, mission: str, archive_pl_tranmid_bjd: float, archive_pl_orbper_d: float,
                        offset_days: float, wrong_offset_days: float, measured_epoch: float,
                        run_cycle: int | None = None, run_predicted_epoch: float | None = None,
                        run_reported_diff_hours: float | None = None, run_measured_period_d: float | None = None,
                        koi_epoch: float | None = None, koi_period_d: float | None = None) -> dict[str, Any]:
    """Full epoch audit for one transiting planet.

    Converts the archive ``pl_tranmid`` (full BJD) to the mission epoch
    (BTJD or BKJD), extrapolates the archive ephemeris to the measured transit
    epoch with the archive period, repeats the exercise with the *wrong*
    mission offset to show the size of a mix-up, and reconciles the epoch
    reported by the reference TESS/Kepler run (which wraps the difference with
    its *measured* period).
    """
    pl_tranmid = float(archive_pl_tranmid_bjd)
    period = float(archive_pl_orbper_d)
    measured = float(measured_epoch)
    converted = convert_bjd_epoch(pl_tranmid, offset_days)
    nearest = cycle_arithmetic(converted, period, measured)
    wrong_converted = convert_bjd_epoch(pl_tranmid, wrong_offset_days)
    wrong_nearest = cycle_arithmetic(wrong_converted, period, measured)
    out: dict[str, Any] = {
        "planet": planet,
        "mission": mission,
        "archive_pl_tranmid_bjd": pl_tranmid,
        "archive_pl_orbper_d": period,
        "offset_days": float(offset_days),
        "wrong_offset_days": float(wrong_offset_days),
        "converted_epoch": converted,
        "measured_epoch": measured,
        "nearest_cycle": nearest["cycle"],
        "predicted_epoch_nearest_cycle": nearest["predicted_epoch"],
        "measured_minus_predicted_days": nearest["measured_minus_predicted_days"],
        "measured_minus_predicted_hours": nearest["measured_minus_predicted_hours"],
        "measured_minus_predicted_seconds": nearest["measured_minus_predicted_seconds"],
        "wrong_converted_epoch": wrong_converted,
        "wrong_minus_correct_epoch_days": wrong_converted - converted,
        "wrong_offset_phase_error_days": wrong_nearest["measured_minus_predicted_days"],
        "wrong_offset_phase_error_hours": wrong_nearest["measured_minus_predicted_hours"],
        "wrong_offset_predicted_epoch": wrong_nearest["predicted_epoch"],
        "raw_bjd_minus_measured_epoch_days": pl_tranmid - measured,
    }
    if run_predicted_epoch is not None:
        run_pred = float(run_predicted_epoch)
        if run_cycle is None:
            run_cycle = int(round((run_pred - converted) / period))
        phase_archive = phase_residual_days(measured, run_pred, period)
        out.update({
            "run_cycle": int(run_cycle),
            "run_predicted_epoch": run_pred,
            "run_predicted_epoch_equals_archive_ephemeris": bool(abs((converted + int(run_cycle) * period) - run_pred) < 1e-6),
            "run_predicted_minus_measured_days": float(run_pred - measured),
            "measured_minus_run_predicted_phase_archive_period_days": phase_archive,
            "measured_minus_run_predicted_phase_archive_period_hours": float(phase_archive * 24.0),
            "measured_minus_run_predicted_phase_archive_period_seconds": float(phase_archive * 86400.0),
            "run_reported_diff_hours": float(run_reported_diff_hours) if run_reported_diff_hours is not None else None,
        })
        if run_measured_period_d is not None:
            p_meas = float(run_measured_period_d)
            phase_meas = phase_residual_days(measured, run_pred, p_meas)
            out.update({
                "run_measured_period_d": p_meas,
                "phase_with_measured_period_hours": float(phase_meas * 24.0),
                "run_reported_diff_reproduced": bool(
                    run_reported_diff_hours is not None and abs(phase_meas * 24.0 - float(run_reported_diff_hours)) < 1e-4),
            })
    if koi_epoch is not None:
        kp = float(koi_period_d) if koi_period_d else period
        koi_n = cycle_arithmetic(float(koi_epoch), kp, measured)
        out.update({
            "koi_epoch": float(koi_epoch),
            "koi_period_d": kp,
            "koi_nearest_cycle": koi_n["cycle"],
            "koi_predicted_epoch": koi_n["predicted_epoch"],
            "measured_minus_koi_predicted_days": koi_n["measured_minus_predicted_days"],
            "measured_minus_koi_predicted_hours": koi_n["measured_minus_predicted_hours"],
            "measured_minus_koi_predicted_seconds": koi_n["measured_minus_predicted_seconds"],
        })
    return out


# =========================================================================== 6. Gaia / Hipparcos baseline and shift illustrations
def gaia_hipparcos_baseline() -> dict[str, Any]:
    """Hipparcos (J1991.25) to Gaia DR3 (J2016.0) reference-epoch baseline from time_audit.

    Uses ``time_audit.julian_year_to_jd``: J2016.0 = JD 2457389.0 (TCB) and
    J1991.25 = JD 2448349.0625, a baseline of 24.75 Julian years =
    9039.9375 days.  These values agree with the core audit-table note text
    and with Gaia DR3 documentation (J2016.0 = JD 2457389.0 TCB).
    """
    gaia_jd = float(ta.julian_year_to_jd(ta.GAIA_DR3_EPOCH_YEAR))
    hip_jd = float(ta.julian_year_to_jd(ta.HIPPARCOS_EPOCH_YEAR))
    years = float(ta.hip_gaia_baseline_years())
    days = gaia_jd - hip_jd
    return {
        "gaia_epoch_name": "J2016.0",
        "gaia_epoch_year": float(ta.GAIA_DR3_EPOCH_YEAR),
        "gaia_epoch_jd": gaia_jd,
        "gaia_time_scale": "TCB",
        "hipparcos_epoch_name": "J1991.25",
        "hipparcos_epoch_year": float(ta.HIPPARCOS_EPOCH_YEAR),
        "hipparcos_epoch_jd": hip_jd,
        "baseline_years": years,
        "baseline_days": days,
        "baseline_days_from_years": years * 365.25,
        "baseline_consistent": bool(abs(days - years * 365.25) < 1e-9),
        "days_per_julian_year": 365.25,
        "check_gaia_jd_expected": 2457389.0,
        "check_hipparcos_jd_expected": 2448349.0625,
        "check_baseline_days_expected": 9039.9375,
    }


def shift_examples() -> list[dict[str, Any]]:
    """Linear sky-plane displacement for common time offsets and apparent rates.

    Uses ``time_audit.shift_arcsec_for_time_offset(offset_seconds, rate_arcsec_per_hour)``.
    """
    offsets = [("TAI − UTC (Rubin midpointMjdTai)", TAI_MINUS_UTC_S),
               ("TT − UTC = TAI + 32.184 s", TT_MINUS_TAI_S + TAI_MINUS_UTC_S)]
    rates = [("main-belt fast", 0.6), ("main-belt typical", 0.3), ("main-belt slow", 0.1), ("TNO-like", 0.02)]
    rows: list[dict[str, Any]] = []
    for oname, off_s in offsets:
        for rname, rate_deg_day in rates:
            rate_arcsec_per_hour = rate_deg_day * 3600.0 / 24.0
            rows.append({
                "offset": oname,
                "offset_seconds": float(off_s),
                "rate_label": rname,
                "rate_deg_per_day": float(rate_deg_day),
                "rate_arcsec_per_hour": float(rate_arcsec_per_hour),
                "shift_arcsec": float(ta.shift_arcsec_for_time_offset(off_s, rate_arcsec_per_hour)),
            })
    return rows


def gaia_sso_illustration() -> dict[str, Any]:
    """Illustrative shift of a moving asteroid for the 69.184 s TT-UTC offset.

    A main-belt asteroid moving 0.6 deg/day = 90 arcsec/hour is displaced by
    90 * 69.184 / 3600 = 1.730 arcsec; the 37 s TAI-UTC offset gives 0.925 arcsec.
    A ~0.05 arcsec displacement corresponds to a slow mover of ~0.017 deg/day
    (or to a ~2 s timing error for the 0.6 deg/day object).
    """
    off_s = TT_MINUS_TAI_S + TAI_MINUS_UTC_S  # 69.184 s
    rate_deg_day = 0.6
    rate_arcsec_h = rate_deg_day * 3600.0 / 24.0
    shift_69 = float(ta.shift_arcsec_for_time_offset(off_s, rate_arcsec_h))
    shift_37 = float(ta.shift_arcsec_for_time_offset(TAI_MINUS_UTC_S, rate_arcsec_h))
    rate_for_0p05_arcsec_h = 0.05 * 3600.0 / off_s
    return {
        "offset_seconds": off_s,
        "rate_deg_per_day": rate_deg_day,
        "rate_arcsec_per_hour": rate_arcsec_h,
        "shift_arcsec": shift_69,
        "tai_offset_seconds": TAI_MINUS_UTC_S,
        "tai_shift_arcsec": shift_37,
        "rate_for_0.05_arcsec_deg_per_day": rate_for_0p05_arcsec_h * 24.0 / 3600.0,
        "offset_seconds_for_0.05_arcsec": float(0.05 * 3600.0 / rate_arcsec_h),
        "formula": "shift_arcsec = rate_arcsec_per_hour * offset_seconds / 3600",
    }


# =========================================================================== 7. residual CSV
RESIDUAL_CSV_COLUMNS = [
    "designation", "dia_source_id", "band", "mjd_tai", "jd_tai_naive", "jd_utc",
    "ra_deg", "dec_deg", "flux_njy", "flux_err_njy",
    "horizons_ra_deg_uncorrected", "horizons_dec_deg_uncorrected",
    "sep_arcsec_uncorrected", "dra_cosdec_arcsec_uncorrected", "ddec_arcsec_uncorrected",
    "horizons_ra_deg_corrected", "horizons_dec_deg_corrected",
    "sep_arcsec_corrected", "dra_cosdec_arcsec_corrected", "ddec_arcsec_corrected",
    "sep_improvement_arcsec",
]


def residuals_to_csv(rows: list[dict[str, Any]]) -> str:
    """Render per-detection residual rows to a deterministic CSV string."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=RESIDUAL_CSV_COLUMNS, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    for r in rows:
        out: dict[str, str] = {}
        for k in RESIDUAL_CSV_COLUMNS:
            v = r.get(k)
            if v is None:
                out[k] = ""
            elif isinstance(v, (float, np.floating)):
                fv = float(v)
                out[k] = "" if not math.isfinite(fv) else f"{fv:.10f}"
            elif isinstance(v, (int, np.integer)):
                out[k] = str(int(v))
            else:
                out[k] = str(v)
        writer.writerow(out)
    return buf.getvalue()


# =========================================================================== 8. plotting helpers
def make_time_offsets_plot(path: Any, audit: dict[str, Any], *, dpi: int = 150) -> None:
    """Bar chart of TAI/TT/TDB/TCB offsets relative to UTC plus an epoch text panel."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    offsets = audit["offsets"]
    bars = offset_bars(offsets)
    ep = audit.get("epoch_constants") or epoch_constants()
    labels = [b["label"] for b in bars][::-1]
    vals = [b["seconds"] for b in bars][::-1]
    colors = ["#7b3294", "#d95f02", "#1b9e77", "#3b6ea5"][::-1]

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.2), gridspec_kw={"width_ratios": [1.5, 1.0]})
    y = np.arange(len(labels))
    ax.barh(y, vals, color=colors, height=0.58, edgecolor="black", linewidth=0.7)
    for yi, v in zip(y, vals):
        ax.text(v + 1.2, yi, f"{v:.3f} s", va="center", ha="left", fontsize=10.5, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=11)
    ax.set_xlim(0, max(vals) * 1.24)
    ax.set_xlabel("Offset relative to UTC at 2026-12-21T00:00:00 UTC (seconds)", fontsize=10)
    ax.set_title("Time-scale offsets relative to UTC (astropy.time)", fontsize=11.5)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    tdb_tt_ms = offsets["TDB_minus_TT_s"] * 1000.0
    tcb_tt = offsets["TCB_minus_UTC_s"] - offsets["TT_minus_UTC_s"]
    ax.text(0.025, 0.04,
            f"TDB − TT = {tdb_tt_ms:+.3f} ms at this epoch (periodic term within ±1.7 ms)\n"
            f"TCB − TT = {tcb_tt:+.3f} s  (TCB − TDB ≈ {tcb_tt - tdb_tt_ms / 1000.0:.3f} s)",
            transform=ax.transAxes, fontsize=8.6, va="bottom", ha="left",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#bbbbbb", alpha=0.92))

    ax2.axis("off")
    lines = [
        "Epochs, mission offsets and uses",
        "",
        "UTC   civil time (leap seconds); MPC, logs",
        "TAI   UTC + 37 s; Rubin midpointMjdTai = MJD(TAI)",
        "TT    TAI + 32.184 s; ephemeris time argument",
        "TDB   TT + periodic (ms); Horizons, BJD",
        "TCB   barycentric coordinate time; Gaia DR3 scale",
        "",
        f"BTJD = BJD − {ep['btjd_offset_days']:.0f}     (TESS SPOC TIME)",
        f"BKJD = BJD − {ep['bkjd_offset_days']:.0f}     (Kepler TIME)",
        f"MJD  = JD  − {ep['mjd_offset_days']}   (Rubin/Fink; Tractor)",
        f"BTJD − BKJD = {ep['btjd_minus_bkjd_days']:.0f} d",
        "",
        f"Gaia DR3 epoch J{ep['gaia_epoch_year']:.1f} (TCB)",
        f"    = JD {ep['gaia_epoch_jd']:.1f}",
        f"Hipparcos epoch J{ep['hipparcos_epoch_year']:.2f}",
        f"    = JD {ep['hipparcos_epoch_jd']:.4f}",
        f"Hipparcos→Gaia baseline = {ep['hipparcos_gaia_baseline_years']:.2f} yr",
        f"    = {ep['hipparcos_gaia_baseline_days']:.4f} d",
        "",
        "BJD = barycentric JD in TDB (not a mission offset)",
    ]
    ax2.text(0.0, 1.0, "\n".join(lines), transform=ax2.transAxes, va="top", ha="left",
             fontsize=9.3, family="DejaVu Sans Mono",
             bbox=dict(boxstyle="round,pad=0.6", fc="#f7f7f7", ec="#999999", alpha=0.95))
    ax2.set_title("Offsets (days) and reference epochs", fontsize=11.5)
    fig.suptitle("AstroScout time-standard audit — offsets at the reference epoch", fontsize=13, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=dpi)
    plt.close(fig)


def make_rubin_residuals_plot(path: Any, objects: list[dict[str, Any]], *, dpi: int = 150) -> None:
    """Before/after (O-C) residuals for Rubin/Fink SSOs: per-detection scatter + median bars.

    ``objects`` entries need ``name``, ``mjd_tai``, ``sep_uncorrected``,
    ``sep_corrected``, ``residuals_uncorrected`` (with ``summary``),
    ``residuals_corrected`` and ``comparison`` (from compare_uncorrected_corrected).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import ScalarFormatter

    if not objects:
        raise ValueError("no objects to plot")
    palette = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#8c564b"]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.2), gridspec_kw={"width_ratios": [1.75, 1.0]})

    for i, o in enumerate(objects):
        color = palette[i % len(palette)]
        x = np.asarray(o["mjd_tai"], dtype=float)
        su = np.asarray(o["sep_uncorrected"], dtype=float)
        sc = np.asarray(o["sep_corrected"], dtype=float)
        ax.plot(x, su, "o", ms=5.0, mfc="none", mec=color, mew=1.0, alpha=0.65)
        ax.plot(x, sc, "o", ms=4.6, mfc=color, mec=color, alpha=0.9, label=f"{o['name']} (corrected)")
        mu = float(o["residuals_uncorrected"]["summary"]["median_arcsec"])
        mc = float(o["residuals_corrected"]["summary"]["median_arcsec"])
        ax.axhline(mu, color=color, ls=":", lw=1.1, alpha=0.8)
        ax.axhline(mc, color=color, ls="--", lw=1.3, alpha=0.95)

    ax.set_xlabel("MJD (TAI) of Rubin exposure midpoint")
    ax.set_ylabel("Angular separation |Rubin − Horizons| (arcsec)")
    ax.set_title("Per-detection O−C residuals: TAI treated as UTC (open) vs TAI→UTC (filled)")
    ax.xaxis.set_major_formatter(ScalarFormatter(useOffset=False))
    ax.ticklabel_format(axis="x", style="plain", useOffset=False)
    ax.grid(alpha=0.22, lw=0.6)
    ax.set_ylim(bottom=0.0)
    handles = [Line2D([0], [0], marker="o", ls="none", mfc="none", mec="#444444", ms=6, label="uncorrected: MJD(TAI) treated as UTC"),
               Line2D([0], [0], marker="o", ls="none", mfc="#444444", mec="#444444", ms=6, label="corrected: TAI→UTC (37 s removed)"),
               Line2D([0], [0], color="#444444", ls=":", lw=1.2, label="median, uncorrected"),
               Line2D([0], [0], color="#444444", ls="--", lw=1.4, label="median, corrected")]
    obj_handles = [Line2D([0], [0], marker="o", ls="none", mfc=palette[i % len(palette)], mec=palette[i % len(palette)], ms=6,
                          label=f"{o['name']} (n={o['comparison']['n']})") for i, o in enumerate(objects)]
    leg1 = ax.legend(handles=handles, loc="upper right", fontsize=7.6, framealpha=0.9)
    ax.add_artist(leg1)
    ax.legend(handles=obj_handles, loc="upper left", fontsize=8.0, framealpha=0.9, title="objects", title_fontsize=8)

    names = [o["name"] for o in objects]
    xb = np.arange(len(objects))
    w = 0.36
    med_u = [float(o["residuals_uncorrected"]["summary"]["median_arcsec"]) for o in objects]
    med_c = [float(o["residuals_corrected"]["summary"]["median_arcsec"]) for o in objects]
    b1 = ax2.bar(xb - w / 2, med_u, w, color="#d98c8c", edgecolor="#7a2b2b", linewidth=0.7, label="uncorrected (TAI as UTC)")
    b2 = ax2.bar(xb + w / 2, med_c, w, color="#3b6ea5", edgecolor="#1f3b5c", linewidth=0.7, label="corrected (TAI→UTC)")
    for bars in (b1, b2):
        for rect in bars:
            h = rect.get_height()
            ax2.text(rect.get_x() + rect.get_width() / 2.0, h, f"{h:.3f}″", ha="center", va="bottom", fontsize=8.5)
    for i, o in enumerate(objects):
        ratio = o["comparison"]["median_ratio_corrected_over_uncorrected"]
        top = max(med_u[i], med_c[i])
        ax2.text(xb[i], top * 1.13, f"×{ratio:.2f} of uncorrected", ha="center", va="bottom", fontsize=8.0, color="#333333")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(names, fontsize=9)
    ax2.set_ylabel("Median separation (arcsec)")
    ax2.set_title("Median residual before vs after the 37 s correction")
    ax2.set_ylim(0, max(max(med_u), max(med_c)) * 1.42 if max(max(med_u), max(med_c)) > 0 else 1.0)
    ax2.grid(axis="y", alpha=0.22, lw=0.6)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper left", fontsize=8.0, framealpha=0.9)
    fig.suptitle("Rubin/Fink SSO astrometry vs JPL Horizons: impact of the TAI→UTC (37 s) conversion", fontsize=13, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
