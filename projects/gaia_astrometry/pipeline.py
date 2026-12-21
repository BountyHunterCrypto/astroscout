"""Gaia astrometry pipeline: pure numerical and parsing functions (no network, no logging).

Two independent analyses live here:

1. **Exoplanet-host astrometric indicators** -- parsing Gaia DR3 ``gaia_source``
   cone-search records, RUWE / astrometric-excess-noise flagging, and
   summarising non-single-star (NSS) orbital/acceleration solutions and
   Hipparcos-2 links.
2. **Solar System object (O-C) residuals** -- parsing ``gaiadr3.sso_observation``
   rows and JPL Horizons ephemerides, predicting the astrometric position seen
   by Gaia at each observation epoch (geocentric Horizons ephemeris + Gaia
   parallax shift + light-time refinement), and computing observed-minus-computed
   residuals.

The run script (``run.py``) handles archive queries, evidence, logging and
reporting.  Everything in this module can be unit-tested with synthetic data.
"""
from __future__ import annotations

import datetime as _dt
import math
import re
from typing import Any, Iterable

import numpy as np

# --------------------------------------------------------------------------- constants
RUWE_THRESHOLD = 1.4                 # Gaia DR3 screening threshold (RUWE > 1.4: poor single-star fit)
EXCESS_NOISE_SIG_THRESHOLD = 5.0     # significance above which excess noise is statistically real
GAIA_SSO_EPOCH_OFFSET_JD = 2455197.5  # sso_observation epoch_utc = JD(UTC) - 2455197.5 (J2010.0)
J2000_JD = 2451545.0
DAYS_PER_JULIAN_YEAR = 365.25
AU_OVER_C_DAYS = 499.004783836 / 86400.0  # light travel time for 1 au in days
GAIA_DR3_BASELINE_DAYS = 1038.0      # 25 Jul 2014 - 28 May 2017 (34 months)
MASS_EARTH_PER_JUPITER = 317.828     # Earth masses per Jupiter mass (for readable planet masses)

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


# --------------------------------------------------------------------------- small helpers
def _to_float(v: Any) -> float | None:
    """Convert to a finite float, or None for missing / NaN / non-numeric values."""
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(f):
        return None
    return f


def _to_int(v: Any) -> int | None:
    """Convert to int without routing 64-bit Gaia source_ids through float."""
    if v is None:
        return None
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        f = _to_float(v)
        return None if f is None else int(f)


def angular_sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> np.ndarray | float:
    """Great-circle separation in arcseconds between positions in degrees (haversine)."""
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


def sexagesimal_to_deg(text: Any) -> float:
    """Convert '18 37 02.38' / '-34 46 44.3' / '18:37:02.38' to decimal degrees (sign-aware).

    For right ascension given in hours (as in Horizons 'R.A._(ICRF)' columns) the
    result must be multiplied by 15; use :func:`parse_horizons_ra_hours` for that.
    """
    s = str(text).strip().replace('"', "").replace("'", "")
    sign = -1.0 if s.startswith("-") else 1.0
    parts = re.split(r"[:\s]+", s.lstrip("+-").strip())
    vals = [float(p) for p in parts if p != ""]
    if not vals:
        raise ValueError(f"cannot parse sexagesimal value {text!r}")
    deg = vals[0]
    if len(vals) > 1:
        deg += vals[1] / 60.0
    if len(vals) > 2:
        deg += vals[2] / 3600.0
    return sign * deg


def parse_horizons_ra_hours(text: Any) -> float:
    """Convert a Horizons RA string in sexagesimal hours ('18 14 21.04') to degrees."""
    return 15.0 * sexagesimal_to_deg(text)


# --------------------------------------------------------------------------- Gaia TAP JSON parsing
def parse_tap_json(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert Gaia TAP JSON ({metadata:[{name}], data:[[...]]}) into a list of dicts."""
    names = [m.get("name") for m in payload.get("metadata", [])]
    rows = payload.get("data", [])
    return [{n: v for n, v in zip(names, row)} for row in rows]


_GAIA_SOURCE_FLOATS = (
    "ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
    "ruwe", "astrometric_excess_noise", "astrometric_excess_noise_sig", "phot_g_mean_mag",
    "bp_rp", "radial_velocity", "radial_velocity_error", "parallax_over_error",
)
_GAIA_SOURCE_INTS = ("source_id", "non_single_star", "astrometric_params_solved")


def parse_gaia_source(rec: dict[str, Any]) -> dict[str, Any]:
    """Normalise one ``gaiadr3.gaia_source`` record (floats/ints or None; source_id kept exact)."""
    out: dict[str, Any] = {}
    for k in _GAIA_SOURCE_FLOATS:
        out[k] = _to_float(rec.get(k))
    for k in _GAIA_SOURCE_INTS:
        out[k] = _to_int(rec.get(k))
    out["astrometric_solution"] = astrometric_solution_label(out.get("astrometric_params_solved"))
    return out


def astrometric_solution_label(params_solved: Any) -> str:
    """Human-readable label for the Gaia ``astrometric_params_solved`` code."""
    n = _to_int(params_solved)
    return {
        31: "5-parameter",
        95: "6-parameter (pseudocolour)",
        7: "2-parameter",
        3: "1-parameter",
    }.get(n, "unknown" if n is None else f"code {n}")


def select_nearest_source(candidates: Iterable[dict[str, Any]], ra: float, dec: float,
                          *, parse: bool = True) -> dict[str, Any] | None:
    """Pick the candidate closest to (ra, dec) in degrees; attach ``separation_arcsec``.

    Returns None when there are no candidates.  ``n_candidates`` records how many
    rows the cone search returned so chance alignments remain visible.
    """
    parsed: list[dict[str, Any]] = []
    for c in candidates:
        src = parse_gaia_source(c) if parse else dict(c)
        if src.get("ra") is None or src.get("dec") is None:
            continue
        src["separation_arcsec"] = float(angular_sep_arcsec(ra, dec, src["ra"], src["dec"]))
        parsed.append(src)
    if not parsed:
        return None
    parsed.sort(key=lambda s: (s["separation_arcsec"], -(s.get("phot_g_mean_mag") or 99.0)))
    best = parsed[0]
    best["n_candidates"] = len(parsed)
    return best


def flag_astrometry(source: dict[str, Any], *, ruwe_threshold: float = RUWE_THRESHOLD,
                    excess_noise_sig_threshold: float = EXCESS_NOISE_SIG_THRESHOLD) -> dict[str, Any]:
    """Apply Gaia DR3 RUWE and astrometric-excess-noise screening flags.

    * ``ruwe_flag``      -- RUWE > 1.4 (the single-star fit is poor; companion/blend candidate).
    * ``excess_noise_flag`` -- astrometric_excess_noise_sig > 5 with positive excess noise.
    * ``any_flag``       -- either of the above.

    These are screening flags, not companion detections.
    """
    ruwe = _to_float(source.get("ruwe"))
    exn = _to_float(source.get("astrometric_excess_noise"))
    sig = _to_float(source.get("astrometric_excess_noise_sig"))
    ruwe_flag = bool(ruwe is not None and ruwe > ruwe_threshold)
    exn_flag = bool(sig is not None and sig > excess_noise_sig_threshold and exn is not None and exn > 0.0)
    flags: list[str] = []
    if ruwe_flag:
        flags.append(f"RUWE>{ruwe_threshold:g}")
    if exn_flag:
        flags.append(f"excess_noise_sig>{excess_noise_sig_threshold:g}")
    return {
        "ruwe": ruwe,
        "ruwe_flag": ruwe_flag,
        "excess_noise_mas": exn,
        "excess_noise_sig": sig,
        "excess_noise_flag": exn_flag,
        "any_flag": ruwe_flag or exn_flag,
        "flags": flags,
        "ruwe_threshold": float(ruwe_threshold),
        "excess_noise_sig_threshold": float(excess_noise_sig_threshold),
    }


def parse_host_sample(nea_rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group NASA Exoplanet Archive ``pscomppars`` rows by host star.

    One host can have several planet rows; they are aggregated into a single
    host record with planet names, period/mass ranges and stellar properties.
    """
    hosts: dict[str, dict[str, Any]] = {}
    for r in nea_rows:
        h = r.get("hostname")
        if not h:
            continue
        entry = hosts.get(h)
        if entry is None:
            entry = {
                "hostname": h,
                "ra": _to_float(r.get("ra")),
                "dec": _to_float(r.get("dec")),
                "sy_vmag": _to_float(r.get("sy_vmag")),
                "sy_pnum": _to_int(r.get("sy_pnum")),
                "sy_pmra": _to_float(r.get("sy_pmra")),
                "sy_pmdec": _to_float(r.get("sy_pmdec")),
                "sy_plx": _to_float(r.get("sy_plx")),
                "sy_dist": _to_float(r.get("sy_dist")),
                "planets": [],
            }
            hosts[h] = entry
        mass_earth = _to_float(r.get("pl_bmasse"))
        entry["planets"].append({
            "pl_name": r.get("pl_name"),
            "pl_orbper": _to_float(r.get("pl_orbper")),
            "pl_rade": _to_float(r.get("pl_rade")),
            "pl_bmasse": mass_earth,
            "pl_bmasse_jup": (mass_earth / MASS_EARTH_PER_JUPITER) if mass_earth is not None else None,
            "discoverymethod": r.get("discoverymethod"),
        })
    out: list[dict[str, Any]] = []
    for entry in hosts.values():
        planets = entry["planets"]
        periods = [p["pl_orbper"] for p in planets if p["pl_orbper"] is not None]
        masses = [p["pl_bmasse_jup"] for p in planets if p["pl_bmasse_jup"] is not None]
        entry["n_planet_rows"] = len(planets)
        entry["planet_names"] = [p["pl_name"] for p in planets]
        entry["discovery_methods"] = sorted({p["discoverymethod"] for p in planets if p["discoverymethod"]})
        entry["min_period_days"] = min(periods) if periods else None
        entry["max_period_days"] = max(periods) if periods else None
        entry["max_planet_mass_jup"] = max(masses) if masses else None
        out.append(entry)
    return out


# --------------------------------------------------------------------------- non-single-star solutions
def decode_nss_flags(flags: Any) -> list[str]:
    """Decode the Gaia DR3 NSS processing flags that matter for interpretation.

    Bits 6 and 7 are common to astrometric/spectroscopic solutions: bit 6 means a
    mean radial velocity was available, bit 7 that it was used for a perspective
    acceleration correction.  Any other set bit is reported by number so the
    raw flag value is never over-interpreted.
    """
    n = _to_int(flags)
    if n is None:
        return []
    out: list[str] = []
    if n & (1 << 6):
        out.append("RV available (bit 6)")
    if n & (1 << 7):
        out.append("RV used for perspective-acceleration correction (bit 7)")
    other = n & ~((1 << 6) | (1 << 7))
    if other:
        for bit in range(0, 63):
            if other & (1 << bit):
                out.append(f"flag bit {bit} set")
    return out


def summarise_nss(records: Iterable[dict[str, Any]],
                  *, baseline_days: float = GAIA_DR3_BASELINE_DAYS) -> list[dict[str, Any]]:
    """Normalise ``gaiadr3.nss_two_body_orbit`` rows into compact summaries."""
    out: list[dict[str, Any]] = []
    for r in records:
        stype = r.get("nss_solution_type")
        period = _to_float(r.get("period"))
        period_err = _to_float(r.get("period_error"))
        ecc = _to_float(r.get("eccentricity"))
        flags = _to_int(r.get("flags"))
        stype_l = str(stype or "").lower()
        out.append({
            "source_id": _to_int(r.get("source_id")),
            "nss_solution_type": stype,
            "period_days": period,
            "period_error_days": period_err,
            "eccentricity": ecc,
            "eccentricity_error": _to_float(r.get("eccentricity_error")),
            "semi_amplitude_primary": _to_float(r.get("semi_amplitude_primary")),
            "mass_ratio": _to_float(r.get("mass_ratio")),
            "significance": _to_float(r.get("significance")),
            "flags": flags,
            "flags_decoded": decode_nss_flags(flags),
            "goodness_of_fit": _to_float(r.get("goodness_of_fit")),
            "efficiency": _to_float(r.get("efficiency")),
            "inclination_deg": _to_float(r.get("inclination")),
            "arg_periastron_deg": _to_float(r.get("arg_periastron")),
            "astrometric_n_obs_al": _to_int(r.get("astrometric_n_obs_al")),
            "astrometric_n_good_obs_al": _to_int(r.get("astrometric_n_good_obs_al")),
            "rv_n_obs_primary": _to_int(r.get("rv_n_obs_primary")),
            "cycles_in_dr3_baseline": (baseline_days / period) if period and period > 0 else None,
            "is_astrometric_orbit": stype_l.startswith(("orbital", "astro")),
            "is_targeted_search": "targetedsearch" in stype_l,
            "validated": "validated" in stype_l,
        })
    return out


def summarise_acceleration(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalise ``gaiadr3.nss_acceleration_astro`` rows into compact summaries."""
    out: list[dict[str, Any]] = []
    for r in records:
        ax = _to_float(r.get("accel_ra"))
        ay = _to_float(r.get("accel_dec"))
        flags = _to_int(r.get("flags"))
        out.append({
            "source_id": _to_int(r.get("source_id")),
            "nss_solution_type": r.get("nss_solution_type"),
            "significance": _to_float(r.get("significance")),
            "flags": flags,
            "flags_decoded": decode_nss_flags(flags),
            "goodness_of_fit": _to_float(r.get("goodness_of_fit")),
            "accel_ra": ax,
            "accel_ra_error": _to_float(r.get("accel_ra_error")),
            "accel_dec": ay,
            "accel_dec_error": _to_float(r.get("accel_dec_error")),
            "accel_magnitude": (math.hypot(ax, ay) if ax is not None and ay is not None else None),
            "astrometric_n_obs_al": _to_int(r.get("astrometric_n_obs_al")),
            "astrometric_n_good_obs_al": _to_int(r.get("astrometric_n_good_obs_al")),
        })
    return out


def parse_hipparcos_links(records: Iterable[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    """Map Gaia ``source_id`` -> Hipparcos-2 link information (HIP number, match distance)."""
    out: dict[int, dict[str, Any]] = {}
    for r in records:
        sid = _to_int(r.get("source_id"))
        if sid is None:
            continue
        out[sid] = {
            "hip_number": _to_int(r.get("original_ext_source_id")),
            "angular_distance_arcsec": _to_float(r.get("angular_distance")),
            "number_of_neighbours": _to_int(r.get("number_of_neighbours")),
            "xm_flag": _to_int(r.get("xm_flag")),
        }
    return out


# --------------------------------------------------------------------------- time / epoch helpers
def julian_year_to_jd(year: Any) -> np.ndarray | float:
    """Convert a Julian year (e.g. 2016.0) to a Julian Date."""
    arr = np.asarray(year, dtype=float)
    out = J2000_JD + (arr - 2000.0) * DAYS_PER_JULIAN_YEAR
    return out if out.ndim else float(out)


def jd_to_julian_year(jd: Any) -> np.ndarray | float:
    """Convert a Julian Date to a Julian year (e.g. 2016.0)."""
    arr = np.asarray(jd, dtype=float)
    out = 2000.0 + (arr - J2000_JD) / DAYS_PER_JULIAN_YEAR
    return out if out.ndim else float(out)


def sso_epoch_utc_to_jd(epoch_utc: Any) -> np.ndarray | float:
    """Convert Gaia ``sso_observation.epoch_utc`` to JD(UTC).

    The Gaia DR3 data model defines ``epoch_utc`` as Gaia-centric JD(UTC) minus
    2 455 197.5 (J2010.0), so JD(UTC) = epoch_utc + 2455197.5.
    """
    arr = np.asarray(epoch_utc, dtype=float)
    out = arr + GAIA_SSO_EPOCH_OFFSET_JD
    return out if out.ndim else float(out)


def parse_horizons_date_to_jd(text: Any) -> float:
    """Parse a Horizons observer-table date such as '2014-Sep-20 00:00' to JD(UTC)."""
    s = str(text).strip().strip('"')
    m = re.match(
        r"^(\d{4})-([A-Za-z]{3})-(\d{1,2})[ T]+(\d{1,2}):(\d{2})(?::(\d{2}(?:\.\d+)?))?$",
        s,
    )
    if not m:
        raise ValueError(f"unrecognised Horizons date {text!r}")
    month = _MONTHS.get(m.group(2).lower())
    if month is None:
        raise ValueError(f"unrecognised month in Horizons date {text!r}")
    seconds = float(m.group(6)) if m.group(6) else 0.0
    dt = _dt.datetime(int(m.group(1)), month, int(m.group(3)), tzinfo=_dt.timezone.utc)
    dt += _dt.timedelta(hours=int(m.group(4)), minutes=int(m.group(5)), seconds=seconds)
    epoch = _dt.datetime(1970, 1, 1, tzinfo=_dt.timezone.utc)
    return (dt - epoch).total_seconds() / 86400.0 + 2440587.5


def orbit_phase(jd: Any, period: float, t_periastron: float) -> np.ndarray | float:
    """Orbital phase in [0, 1) measured from periastron for an NSS two-body orbit."""
    if period is None or period <= 0:
        raise ValueError("period must be positive")
    arr = np.asarray(jd, dtype=float)
    out = ((arr - float(t_periastron)) / float(period)) % 1.0
    return out if out.ndim else float(out)


# --------------------------------------------------------------------------- Horizons ephemeris parsing
def _find_key(rec: dict[str, Any], prefix: str) -> str | None:
    for k in rec:
        if k.startswith(prefix):
            return k
    return None


def parse_horizons_ephemeris(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Parse Horizons observer-table CSV records (quantities 1,20) into arrays.

    * 'R.A._(ICRF)' is sexagesimal **hours** -> multiplied by 15 to get degrees.
    * 'DEC__(ICRF)' is sexagesimal degrees (sign-aware).
    * 'delta' is the observer-target distance in au.
    Rows with unparseable or missing values are skipped; output is sorted by JD.
    """
    jd: list[float] = []
    ra: list[float] = []
    dec: list[float] = []
    delta: list[float] = []
    n_records = 0
    for r in records:
        n_records += 1
        k_date = _find_key(r, "Date__(UT)")
        k_ra = _find_key(r, "R.A.")
        k_dec = _find_key(r, "DEC")
        if not (k_date and k_ra and k_dec):
            continue
        try:
            t = parse_horizons_date_to_jd(r[k_date])
            a = parse_horizons_ra_hours(r[k_ra])
            d = sexagesimal_to_deg(r[k_dec])
            dist = _to_float(r.get("delta"))
        except (TypeError, ValueError, KeyError):
            continue
        if dist is None:
            continue
        jd.append(t)
        ra.append(a % 360.0)
        dec.append(d)
        delta.append(dist)
    if not jd:
        return {"jd": np.array([]), "ra_deg": np.array([]), "dec_deg": np.array([]),
                "delta_au": np.array([]), "n_records": n_records, "n_used": 0}
    order = np.argsort(np.asarray(jd))
    return {
        "jd": np.asarray(jd, dtype=float)[order],
        "ra_deg": np.asarray(ra, dtype=float)[order],
        "dec_deg": np.asarray(dec, dtype=float)[order],
        "delta_au": np.asarray(delta, dtype=float)[order],
        "n_records": n_records,
        "n_used": int(len(jd)),
    }


# --------------------------------------------------------------------------- Gaia SSO observations parsing
def parse_sso_observations(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Parse ``gaiadr3.sso_observation`` rows into sorted arrays.

    Only rows with finite ``epoch_utc``, ``ra`` and ``dec`` are used.  Epochs are
    converted to JD(UTC) with :func:`sso_epoch_utc_to_jd`.  Position errors in
    the Gaia SSO table are in mas.  Missing ``g_mag`` becomes NaN.
    """
    fields = {
        "epoch_utc": [], "jd_utc": [], "ra_deg": [], "dec_deg": [], "g_mag": [],
        "x_gaia_au": [], "y_gaia_au": [], "z_gaia_au": [],
        "ra_error_random_mas": [], "dec_error_random_mas": [],
        "ra_error_systematic_mas": [], "dec_error_systematic_mas": [],
    }
    n_records = 0
    dropped = 0
    number_mp = None
    denomination = None
    for r in records:
        n_records += 1
        ep = _to_float(r.get("epoch_utc"))
        ra = _to_float(r.get("ra"))
        dec = _to_float(r.get("dec"))
        if ep is None or ra is None or dec is None:
            dropped += 1
            continue
        if number_mp is None and r.get("number_mp") is not None:
            number_mp = _to_int(r.get("number_mp"))
        if denomination is None and r.get("denomination"):
            denomination = r.get("denomination")
        fields["epoch_utc"].append(ep)
        fields["jd_utc"].append(float(sso_epoch_utc_to_jd(ep)))
        fields["ra_deg"].append(ra)
        fields["dec_deg"].append(dec)
        fields["g_mag"].append(np.nan if _to_float(r.get("g_mag")) is None else _to_float(r.get("g_mag")))
        for src, dst in (("x_gaia_geocentric", "x_gaia_au"), ("y_gaia_geocentric", "y_gaia_au"),
                         ("z_gaia_geocentric", "z_gaia_au"),
                         ("ra_error_random", "ra_error_random_mas"), ("dec_error_random", "dec_error_random_mas"),
                         ("ra_error_systematic", "ra_error_systematic_mas"),
                         ("dec_error_systematic", "dec_error_systematic_mas")):
            val = _to_float(r.get(src))
            fields[dst].append(np.nan if val is None else val)
    n_used = len(fields["epoch_utc"])
    if n_used == 0:
        return {"number_mp": number_mp, "denomination": denomination, "n_records": n_records,
                "n_used": 0, "n_dropped": dropped, **{k: np.array([]) for k in fields}}
    order = np.argsort(np.asarray(fields["jd_utc"]))
    out: dict[str, Any] = {"number_mp": number_mp, "denomination": denomination, "n_records": n_records,
                           "n_used": n_used, "n_dropped": dropped}
    for k, v in fields.items():
        out[k] = np.asarray(v, dtype=float)[order]
    return out


# --------------------------------------------------------------------------- astrometric prediction and residuals
def predict_geocentric(ephem: dict[str, Any], jd: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Interpolate the geocentric Horizons ephemeris at the requested JDs.

    Uses a cubic spline on unwrapped RA (to handle the 0/360 deg wrap), Dec and
    distance.  Raises ValueError if any requested epoch lies outside the
    ephemeris grid: extrapolating a cubic spline beyond the grid silently
    produces nonsense (this is exactly the failure mode the bounds check prevents).
    """
    from scipy.interpolate import CubicSpline

    t = np.asarray(ephem["jd"], dtype=float)
    ra = np.asarray(ephem["ra_deg"], dtype=float)
    dec = np.asarray(ephem["dec_deg"], dtype=float)
    delta = np.asarray(ephem["delta_au"], dtype=float)
    if t.size < 4:
        raise ValueError("Horizons ephemeris grid needs at least 4 points for cubic interpolation")
    jd_arr = np.atleast_1d(np.asarray(jd, dtype=float))
    if np.any(jd_arr < t.min()) or np.any(jd_arr > t.max()):
        raise ValueError(
            f"requested epochs ({jd_arr.min():.3f}..{jd_arr.max():.3f}) outside Horizons grid "
            f"({t.min():.3f}..{t.max():.3f})"
        )
    ra_unwrapped = np.unwrap(ra, period=360.0)
    pred_ra = CubicSpline(t, ra_unwrapped)(jd_arr) % 360.0
    pred_dec = CubicSpline(t, dec)(jd_arr)
    pred_delta = CubicSpline(t, delta)(jd_arr)
    return pred_ra, pred_dec, pred_delta


def gaia_parallax_shift(ra_geo_deg: Any, dec_geo_deg: Any, delta_au: Any,
                        x_gaia_au: Any, y_gaia_au: Any, z_gaia_au: Any
                        ) -> tuple[np.ndarray, np.ndarray]:
    """Shift geocentric astrometric directions to the position of Gaia.

    ``x_gaia_au, y_gaia_au, z_gaia_au`` are Gaia's geocentric position in au
    (equatorial ICRF) from ``gaiadr3.sso_observation``; ``delta_au`` is the
    geocentric target distance.  The direction from Gaia is
    ``u' = normalize(u - r_gaia / delta)``.  At L2 (r ~ 0.01 au) and delta ~ 1.7 au
    this is a ~1200 arcsec correction, so it cannot be neglected.
    """
    ra = np.radians(np.asarray(ra_geo_deg, dtype=float))
    dec = np.radians(np.asarray(dec_geo_deg, dtype=float))
    u = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)
    r = np.stack([np.asarray(x_gaia_au, dtype=float), np.asarray(y_gaia_au, dtype=float),
                  np.asarray(z_gaia_au, dtype=float)], axis=-1)
    delta = np.asarray(delta_au, dtype=float)
    up = u - r / np.expand_dims(delta, axis=-1)
    up = up / np.linalg.norm(up, axis=-1, keepdims=True)
    ra_gaia = np.degrees(np.arctan2(up[..., 1], up[..., 0])) % 360.0
    dec_gaia = np.degrees(np.arcsin(np.clip(up[..., 2], -1.0, 1.0)))
    return ra_gaia, dec_gaia


def predict_gaia_positions(ephem: dict[str, Any], obs: dict[str, Any],
                           *, include_light_time: bool = True) -> dict[str, Any]:
    """Predict the astrometric RA/Dec seen by Gaia at each SSO observation epoch.

    1. Interpolate the geocentric Horizons astrometric position at JD(UTC).
    2. Optionally refine for the geocentre-vs-Gaia light-time difference:
       Gaia is offset from the geocentre by r_gaia, so the emission time changes
       by (r_gaia . u) / c (up to ~5 s at L2); re-evaluate the geocentric
       ephemeris at t + dt_lt.
    3. Apply the Gaia parallax shift with the observed geocentric Gaia vector.

    Returns a dict with predicted RA/Dec (deg), intermediate geocentric values,
    distance, and the light-time correction in days.
    """
    jd = np.asarray(obs["jd_utc"], dtype=float)
    xg = np.asarray(obs["x_gaia_au"], dtype=float)
    yg = np.asarray(obs["y_gaia_au"], dtype=float)
    zg = np.asarray(obs["z_gaia_au"], dtype=float)

    ra_geo, dec_geo, delta = predict_geocentric(ephem, jd)
    dt_lt = np.zeros_like(jd)
    if include_light_time and jd.size:
        ra_r = np.radians(ra_geo)
        dec_r = np.radians(dec_geo)
        u = np.stack([np.cos(dec_r) * np.cos(ra_r), np.cos(dec_r) * np.sin(ra_r), np.sin(dec_r)], axis=-1)
        r = np.stack([xg, yg, zg], axis=-1)
        dt_lt = np.sum(r * u, axis=-1) * AU_OVER_C_DAYS
        ra_geo, dec_geo, delta = predict_geocentric(ephem, jd + dt_lt)
    ra_gaia, dec_gaia = gaia_parallax_shift(ra_geo, dec_geo, delta, xg, yg, zg)
    return {
        "ra_deg": ra_gaia,
        "dec_deg": dec_gaia,
        "ra_geocentric_deg": ra_geo,
        "dec_geocentric_deg": dec_geo,
        "delta_au": delta,
        "light_time_correction_days": dt_lt,
    }


def compute_residuals(obs: dict[str, Any], pred: dict[str, Any]) -> dict[str, Any]:
    """Compute observed-minus-computed (O-C) residuals in arcseconds.

    * ``dra_cosdec_arcsec`` = (RA_obs - RA_pred) wrapped to [-180, 180) deg, times cos(Dec_pred), in arcsec.
    * ``ddec_arcsec`` = Dec_obs - Dec_pred in arcsec.
    * ``sep_arcsec`` = great-circle angular separation in arcsec.
    """
    ra_o = np.asarray(obs["ra_deg"], dtype=float)
    dec_o = np.asarray(obs["dec_deg"], dtype=float)
    ra_p = np.asarray(pred["ra_deg"], dtype=float)
    dec_p = np.asarray(pred["dec_deg"], dtype=float)
    dra = ((ra_o - ra_p + 180.0) % 360.0 - 180.0) * np.cos(np.radians(dec_p)) * 3600.0
    ddec = (dec_o - dec_p) * 3600.0
    sep = np.asarray(angular_sep_arcsec(ra_o, dec_o, ra_p, dec_p), dtype=float)
    n = int(sep.size)
    if n == 0:
        nan = float("nan")
        stats = {k: nan for k in (
            "median_sep_arcsec", "rms_sep_arcsec", "mean_sep_arcsec", "max_sep_arcsec", "p95_sep_arcsec",
            "mean_dra_cosdec_arcsec", "std_dra_cosdec_arcsec", "rms_dra_cosdec_arcsec",
            "median_abs_dra_cosdec_arcsec", "mean_ddec_arcsec", "std_ddec_arcsec", "rms_ddec_arcsec",
            "median_abs_ddec_arcsec")}
        stats["n"] = 0
    else:
        stats = {
            "n": n,
            "median_sep_arcsec": float(np.median(sep)),
            "rms_sep_arcsec": float(np.sqrt(np.mean(sep ** 2))),
            "mean_sep_arcsec": float(np.mean(sep)),
            "max_sep_arcsec": float(np.max(sep)),
            "p95_sep_arcsec": float(np.percentile(sep, 95)),
            "mean_dra_cosdec_arcsec": float(np.mean(dra)),
            "std_dra_cosdec_arcsec": float(np.std(dra)),
            "rms_dra_cosdec_arcsec": float(np.sqrt(np.mean(dra ** 2))),
            "median_abs_dra_cosdec_arcsec": float(np.median(np.abs(dra))),
            "mean_ddec_arcsec": float(np.mean(ddec)),
            "std_ddec_arcsec": float(np.std(ddec)),
            "rms_ddec_arcsec": float(np.sqrt(np.mean(ddec ** 2))),
            "median_abs_ddec_arcsec": float(np.median(np.abs(ddec))),
        }
    return {"sep_arcsec": sep, "dra_cosdec_arcsec": dra, "ddec_arcsec": ddec, "stats": stats}


# --------------------------------------------------------------------------- plotting
def make_host_indicators_plot(path: Any, hosts: list[dict[str, Any]], *,
                              ruwe_threshold: float = RUWE_THRESHOLD,
                              title: str = "Gaia DR3 astrometric indicators for known exoplanet hosts") -> None:
    """Bar chart of RUWE (with the 1.4 threshold line) and excess noise per host.

    ``hosts`` items need: ``hostname``, ``ruwe``, ``astrometric_excess_noise_mas``,
    ``astrometric_excess_noise_sig`` and optionally ``nss_types`` (list of str)
    and ``flagged`` (bool).  Hosts are ordered by decreasing RUWE.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = [h for h in hosts if h.get("ruwe") is not None]
    rows = sorted(rows, key=lambda h: float(h["ruwe"]), reverse=True)
    if not rows:
        raise ValueError("no hosts with RUWE values to plot")
    names = [str(h["hostname"]) for h in rows]
    x = np.arange(len(rows))
    ruwe = np.array([float(h["ruwe"]) for h in rows])
    colors = ["#c0392b" if r > ruwe_threshold else "#3b6ea5" for r in ruwe]
    exn = np.array([float(h.get("astrometric_excess_noise_mas") or 0.0) for h in rows])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8.2), sharex=True,
                                   gridspec_kw={"height_ratios": [1.25, 1.0]})
    ax1.bar(x, ruwe, color=colors, edgecolor="#1f2d3d", linewidth=0.5)
    ax1.axhline(ruwe_threshold, color="#c0392b", linestyle="--", linewidth=1.4,
                label=f"RUWE = {ruwe_threshold:g} screening threshold")
    ax1.axhline(1.0, color="#7f8c8d", linestyle=":", linewidth=1.0, label="RUWE = 1 (nominal single star)")
    for xi, h, r in zip(x, rows, ruwe):
        label = f"{r:.2f}"
        ax1.text(xi, r + 0.08, label, ha="center", va="bottom", fontsize=7.5)
        if h.get("nss_types"):
            y_nss = max(r + 0.42, ruwe_threshold + 0.15)
            ax1.text(xi, y_nss, "NSS", ha="center", va="bottom", fontsize=7, color="#7d3c98",
                     fontweight="bold")
    ax1.set_ylabel("RUWE (renormalised unit-weight error)")
    ax1.set_title(title)
    ax1.set_ylim(0, max(ruwe.max() * 1.18, ruwe_threshold * 1.6))
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(axis="y", alpha=0.25)

    sig = np.array([float(h.get("astrometric_excess_noise_sig") or 0.0) for h in rows])
    colors2 = ["#c0392b" if s > EXCESS_NOISE_SIG_THRESHOLD else "#3b6ea5" for s in sig]
    ax2.bar(x, exn, color=colors2, edgecolor="#1f2d3d", linewidth=0.5)
    for xi, e, s in zip(x, exn, sig):
        ax2.text(xi, e + 0.03 * max(exn.max(), 0.1), f"{s:.0f}σ", ha="center", va="bottom", fontsize=7)
    ax2.set_ylabel("Astrometric excess noise (mas)")
    ax2.set_xlabel("Host star (ordered by RUWE; red = RUWE > 1.4 / excess-noise significance > 5; NSS = Gaia non-single-star solution)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=40, ha="right", fontsize=8.5)
    ax2.set_ylim(0, max(exn.max() * 1.25, 0.1))
    ax2.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def make_sso_residuals_plot(path: Any, jd: Any, dra_cosdec: Any, ddec: Any, sep: Any, *,
                            asteroid_label: str = "(433) Eros",
                            median_sep: float | None = None, rms_sep: float | None = None) -> None:
    """Two-panel plot of Gaia-minus-Horizons SSO residuals versus time."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    jd_arr = np.asarray(jd, dtype=float)
    year = np.asarray(jd_to_julian_year(jd_arr), dtype=float)
    dra = np.asarray(dra_cosdec, dtype=float)
    ddec = np.asarray(ddec, dtype=float)
    sep_arr = np.asarray(sep, dtype=float)
    if median_sep is None:
        median_sep = float(np.median(sep_arr))
    if rms_sep is None:
        rms_sep = float(np.sqrt(np.mean(sep_arr ** 2)))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.2), sharex=True,
                                   gridspec_kw={"height_ratios": [1.2, 1.0]})
    ax1.axhline(0.0, color="#7f8c8d", linewidth=0.8)
    ax1.plot(year, dra, "o", ms=3.5, color="#1f5fa8", alpha=0.8, label="ΔRA cos(Dec) = (O−C)")
    ax1.plot(year, ddec, "s", ms=3.2, color="#d9822b", alpha=0.8, label="ΔDec = (O−C)")
    ax1.axhline(float(np.mean(dra)), color="#1f5fa8", linestyle="--", linewidth=0.9, alpha=0.7)
    ax1.axhline(float(np.mean(ddec)), color="#d9822b", linestyle="--", linewidth=0.9, alpha=0.7)
    ax1.set_ylabel("Gaia − Horizons (arcsec)")
    ax1.set_title(f"Gaia DR3 SSO astrometry vs JPL Horizons: {asteroid_label} ({len(jd_arr)} observations)")
    ax1.legend(loc="upper right", fontsize=8)
    ax1.grid(alpha=0.25)

    ax2.plot(year, sep_arr, "o", ms=3.5, color="#2e7d32", alpha=0.8, label="angular separation")
    ax2.axhline(median_sep, color="#c0392b", linestyle="--", linewidth=1.2,
                label=f"median = {median_sep:.3f}\"")
    ax2.axhline(rms_sep, color="#7d3c98", linestyle=":", linewidth=1.2, label=f"RMS = {rms_sep:.3f}\"")
    ax2.set_xlabel("Epoch (Julian year, UTC)")
    ax2.set_ylabel("Angular separation (arcsec)")
    ax2.set_ylim(0, max(float(np.max(sep_arr)) * 1.25, median_sep * 2.0, 0.1))
    ax2.legend(loc="upper right", fontsize=8)
    ax2.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
