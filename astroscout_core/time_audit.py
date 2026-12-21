"""Time-standard conversions and audit helpers for AstroScout.

Astronomical archives use different time scales and epochs:

* TESS light curves use **BTJD** = BJD - 2457000 (BJD is barycentric Julian
  date in TDB);
* Kepler light curves use **BKJD** = BJD - 2454833;
* JPL Horizons ephemerides are tabulated in **TDB** (and accept JD/calendar UTC);
* MPC observations and most ground-based records are in **UTC**;
* Rubin/LSST alert ``midpointMjdTai`` is in **MJD(TAI)**;
* Gaia DR3 astrometry refers to epoch **J2016.0** (TCB), Hipparcos to
  **J1991.25**;
* the Exoplanet Archive ``pl_tranmid`` is full BJD.

Mixing them silently shifts predictions: e.g. TAI-UTC = 37 s, TT-UTC = 69.184 s,
TDB-TT ~ 1.7 ms periodic, and an asteroid moving 0.6 deg/day shifts by ~0.25
arcsec in 37 s. This module wraps astropy.time so every conversion is explicit
and testable, and provides an audit table of the offsets at a reference epoch.
"""
from __future__ import annotations

import datetime as _dt
from typing import Any

import numpy as np

# astropy IERS auto-download is not needed for UTC/TAI/TT/TDB/TCB conversions; keep it off
try:  # pragma: no cover - depends on astropy config availability
    from astropy.utils import iers as _iers

    _iers.conf.auto_download = False
except Exception:  # pragma: no cover
    pass

from astropy.time import Time  # noqa: E402

BTJD_OFFSET = 2457000.0
BKJD_OFFSET = 2454833.0
MJD_OFFSET = 2400000.5
J2000_JD = 2451545.0
# Reference epochs (Julian years -> JD)
GAIA_DR3_EPOCH_YEAR = 2016.0
HIPPARCOS_EPOCH_YEAR = 1991.25


def julian_year_to_jd(year: float) -> float:
    """Convert a Julian year (e.g. J2016.0, J1991.25) to JD."""
    return J2000_JD + (float(year) - 2000.0) * 365.25


def jd_to_julian_year(jd: float) -> float:
    return 2000.0 + (float(jd) - J2000_JD) / 365.25


def mjd_to_jd(mjd: float | np.ndarray) -> float | np.ndarray:
    return np.asarray(mjd, dtype=float) + MJD_OFFSET if isinstance(mjd, (list, tuple, np.ndarray)) else float(mjd) + MJD_OFFSET


def jd_to_mjd(jd: float | np.ndarray) -> float | np.ndarray:
    return jd - MJD_OFFSET


def bjd_to_btjd(jd: float | np.ndarray) -> float | np.ndarray:
    return jd - BTJD_OFFSET


def btjd_to_bjd(btjd: float | np.ndarray) -> float | np.ndarray:
    return btjd + BTJD_OFFSET


def bjd_to_bkjd(jd: float | np.ndarray) -> float | np.ndarray:
    return jd - BKJD_OFFSET


def bkjd_to_bjd(bkjd: float | np.ndarray) -> float | np.ndarray:
    return bkjd + BKJD_OFFSET


def _time_from(jd_utc: float) -> Time:
    return Time(jd_utc, format="jd", scale="utc")


def scale_offsets_seconds(jd_utc: float) -> dict[str, float]:
    """Offsets in seconds of TAI, TT, TDB and TCB relative to UTC at a given JD(UTC).

    Positive means the scale reads later than UTC (TAI = UTC + 37 s in 2026).
    """
    t = _time_from(jd_utc)
    utc = t.utc.jd
    return {
        "TAI_minus_UTC_s": float((t.tai.jd - utc) * 86400.0),
        "TT_minus_UTC_s": float((t.tt.jd - utc) * 86400.0),
        "TDB_minus_UTC_s": float((t.tdb.jd - utc) * 86400.0),
        "TCB_minus_UTC_s": float((t.tcb.jd - utc) * 86400.0),
        "TDB_minus_TT_s": float((t.tdb.jd - t.tt.jd) * 86400.0),
    }


def tai_minus_utc_seconds(jd_utc: float) -> float:
    return scale_offsets_seconds(jd_utc)["TAI_minus_UTC_s"]


def tt_minus_utc_seconds(jd_utc: float) -> float:
    return scale_offsets_seconds(jd_utc)["TT_minus_UTC_s"]


def tdb_minus_utc_seconds(jd_utc: float) -> float:
    return scale_offsets_seconds(jd_utc)["TDB_minus_UTC_s"]


def tai_to_utc_jd(jd_tai: float) -> float:
    """Convert JD(TAI) to JD(UTC)."""
    return float(Time(jd_tai, format="jd", scale="tai").utc.jd)


def utc_to_tdb_jd(jd_utc: float) -> float:
    return float(_time_from(jd_utc).tdb.jd)


def tdb_to_utc_jd(jd_tdb: float) -> float:
    return float(Time(jd_tdb, format="jd", scale="tdb").utc.jd)


def utc_iso_to_jd(iso: str) -> float:
    return float(Time(iso, scale="utc").jd)


def jd_utc_to_iso(jd_utc: float) -> str:
    return _time_from(jd_utc).utc.iso


def audit_table(jd_utc: float | None = None) -> list[dict[str, Any]]:
    """Summary of the time scales/epochs relevant to AstroScout at a reference epoch.

    Each row: name, used_by, definition, offset_or_epoch, notes.
    """
    if jd_utc is None:
        jd_utc = utc_iso_to_jd("2026-12-21T00:00:00")
    off = scale_offsets_seconds(jd_utc)
    gaia_jd = julian_year_to_jd(GAIA_DR3_EPOCH_YEAR)
    hip_jd = julian_year_to_jd(HIPPARCOS_EPOCH_YEAR)
    rows = [
        {"name": "UTC", "used_by": "MPC observations, ground-based logs, calendar dates",
         "definition": "Coordinated Universal Time (leap seconds)", "offset_or_epoch": "0 s (reference)",
         "notes": "All conversions below start from JD(UTC)."},
        {"name": "TAI", "used_by": "Rubin/LSST alert midpointMjdTai; leap-second-free atomic time",
         "definition": "International Atomic Time", "offset_or_epoch": f"UTC + {off['TAI_minus_UTC_s']:.3f} s",
         "notes": "Rubin midpointMjdTai is MJD(TAI): subtract 37 s (in 2026) to compare with UTC/Horizons."},
        {"name": "TT", "used_by": "ephemeris time argument, Gaia reference epochs",
         "definition": "Terrestrial Time = TAI + 32.184 s", "offset_or_epoch": f"UTC + {off['TT_minus_UTC_s']:.3f} s",
         "notes": "TT-UTC = 69.184 s while TAI-UTC = 37 s."},
        {"name": "TDB", "used_by": "JPL Horizons ephemerides, BJD (TESS BTJD, Kepler BKJD)",
         "definition": "Barycentric Dynamical Time (TT + periodic ~1.7 ms terms)",
         "offset_or_epoch": f"UTC + {off['TDB_minus_UTC_s']:.3f} s (TDB-TT = {off['TDB_minus_TT_s']*1000:.3f} ms at reference epoch)",
         "notes": "BJD = JD(TDB); BTJD = BJD - 2457000; BKJD = BJD - 2454833."},
        {"name": "TCB", "used_by": "Gaia astrometry reference epoch J2016.0",
         "definition": "Barycentric Coordinate Time", "offset_or_epoch": f"UTC + {off['TCB_minus_UTC_s']:.3f} s",
         "notes": "Gaia DR3 positions refer to epoch J2016.0 = JD 2457389.0 (TCB); Hipparcos to J1991.25 = JD 2448349.0625."},
        {"name": "BTJD", "used_by": "TESS SPOC light curves (TIME column)",
         "definition": "BJD - 2457000", "offset_or_epoch": f"BJD = BTJD + {BTJD_OFFSET:.0f}",
         "notes": "Compare with Exoplanet Archive pl_tranmid (full BJD) only after subtracting 2457000."},
        {"name": "BKJD", "used_by": "Kepler light curves (TIME column)",
         "definition": "BJD - 2454833", "offset_or_epoch": f"BJD = BKJD + {BKJD_OFFSET:.0f}",
         "notes": "Kepler archive pl_tranmid is full BJD."},
        {"name": "MJD", "used_by": "Fink/Rubin detections (MJD TAI), Tractor mjd_min/mjd_max (MJD UTC)",
         "definition": "JD - 2400000.5", "offset_or_epoch": f"JD = MJD + {MJD_OFFSET}",
         "notes": "Rubin/Fink midpointMjdTai is TAI; Legacy Survey Tractor mjd_min/mjd_max are UTC."},
        {"name": "J2016.0", "used_by": "Gaia DR3 astrometry",
         "definition": "Julian year 2016.0", "offset_or_epoch": f"JD {gaia_jd:.1f}",
         "notes": "Baseline from Hipparcos J1991.25: 24.75 yr = 9039.9375 d (JD 2457389.0 - 2448349.0625)."},
        {"name": "J1991.25", "used_by": "Hipparcos-2 astrometry",
         "definition": "Julian year 1991.25", "offset_or_epoch": f"JD {hip_jd:.4f}",
         "notes": "Hipparcos-Gaia baseline = (J2016.0 - J1991.25) = 24.75 yr."},
    ]
    return rows


def hip_gaia_baseline_years() -> float:
    return GAIA_DR3_EPOCH_YEAR - HIPPARCOS_EPOCH_YEAR


def shift_arcsec_for_time_offset(offset_seconds: float, rate_arcsec_per_hour: float) -> float:
    """Linear displacement (arcsec) of a moving object for a time offset (seconds)."""
    return float(rate_arcsec_per_hour) * float(offset_seconds) / 3600.0


def reference_utc_jd() -> float:
    """Fixed reference epoch used in reports/tests (2026-12-21T00:00:00 UTC)."""
    return utc_iso_to_jd("2026-12-21T00:00:00")


def utc_now_jd() -> float:
    now = _dt.datetime.now(_dt.timezone.utc)
    return utc_iso_to_jd(now.strftime("%Y-%m-%dT%H:%M:%S"))
