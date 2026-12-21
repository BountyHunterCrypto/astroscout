"""Alert-to-dossier pipeline: pure functions (no network, no logging).

Given a Rubin/LSST alert (as returned by the Fink public API) or a bare sky
position, these functions parse and normalise the alert, convert its epoch
from MJD(TAI) to UTC/TDB, match catalogue rows by angular separation, assemble
the dossier record and render JSON-safe summaries.  All network access,
evidence recording, logging and reporting live in ``run.py``.

Everything here can be unit-tested with synthetic alerts and catalogue rows.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from typing import Any, Callable, Sequence
from urllib.parse import quote

from astropy.time import Time

from astroscout_core import time_audit as ta
from astroscout_core.util import angular_sep_arcsec, fmt_num, md_table, to_jsonable

PROJECT = "alert_dossier"

# --------------------------------------------------------------------------- search geometry
DEFAULT_RADIUS_ARCSEC = 15.0
MIN_RADIUS_ARCSEC = 1.0
MAX_RADIUS_ARCSEC = 120.0
GAIA_MAX_RADIUS_ARCSEC = 72.0      # 0.02 deg: keeps the Gaia TAP cone small
GAIA_TOP = 10
DATALAB_ROW_CAP = 200
MAST_MAX_MATCHES = 10
MAX_MATCHES_STORED = 10

# --------------------------------------------------------------------------- public links
FINK_PORTAL = "https://lsst.fink-portal.org/"
GAIA_ARCHIVE = "https://gea.esac.esa.int/archive/"
NEA_BASE = "https://exoplanetarchive.ipac.caltech.edu/"
MAST_PORTAL = "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html"
LEGACY_VIEWER = "https://www.legacysurvey.org/viewer"

# --------------------------------------------------------------------------- service registry
SERVICE_ORDER: list[str] = ["gaia_archive", "datalab", "exoplanet_archive", "mast"]

SERVICE_LABELS: dict[str, str] = {
    "gaia_archive": "Gaia DR3 (gaiadr3.gaia_source)",
    "datalab": "Legacy Survey DR10 (Data Lab Tractor)",
    "exoplanet_archive": "NASA Exoplanet Archive (pscomppars)",
    "mast": "MAST observations (CAOM cone)",
}

#: Which evidence-registry source key backs each service.
SERVICE_SOURCE_KEYS: dict[str, str] = {
    "gaia_archive": "gaia_archive",
    "datalab": "datalab",
    "exoplanet_archive": "exoplanet_archive",
    "mast": "mast",
}

#: Services whose empty result is recorded in the negative-evidence registry.
NEGATIVE_SERVICES: tuple[str, ...] = ("gaia_archive", "datalab", "exoplanet_archive")

#: Fink key prefixes: r: = diaSource (alert packet), i: = diaObject / PRV history, f: = Fink added values.
PREFIX_PRIORITY: tuple[str, ...] = ("r", "i", "f", "")

SOLAR_SYSTEM_NOT_QUERIED = (
    "alert metadata does not associate this alert with a known Solar System object (no ssObjectId); "
    "no SBDB/MPC cross-match is performed for a generic sky position"
)


# =========================================================================== small helpers
def _num(v: Any) -> float | None:
    """Best-effort finite float conversion; None for None/NaN/inf/non-numeric."""
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _int_or_str(v: Any) -> Any:
    """Keep identifiers as int when they are integral numbers, else as str (JSON-safe big ids)."""
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        return int(v) if v.is_integer() else v
    s = str(v).strip()
    if s.lstrip("-").isdigit():
        return int(s)
    return s


def _j(obj: Any, limit: int | None = None) -> str:
    s = json.dumps(to_jsonable(obj), ensure_ascii=False)
    return s if limit is None or len(s) <= limit else s[: limit - 1] + "…"


def sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> float | None:
    """Great-circle separation in arcseconds between two ICRS positions (degrees); None if unusable."""
    vals = [_num(ra1), _num(dec1), _num(ra2), _num(dec2)]
    if any(v is None for v in vals):
        return None
    return float(angular_sep_arcsec(*vals))


def format_ra_hms(ra_deg: Any) -> str:
    """Format RA in degrees as ``HHhMMmSS.ss`` (sexagesimal hours)."""
    ra = float(ra_deg) % 360.0
    cs = int(round(ra / 15.0 * 3600.0 * 100.0)) % (24 * 3600 * 100)
    hh, rem = divmod(cs, 3600 * 100)
    mm, rem = divmod(rem, 60 * 100)
    return f"{hh:02d}h{mm:02d}m{rem / 100.0:05.2f}s"


def format_dec_dms(dec_deg: Any) -> str:
    """Format Dec in degrees as ``+DDdMMmSS.ss`` (sexagesimal degrees)."""
    dec = float(dec_deg)
    sign = "-" if dec < 0 else "+"
    cs = int(round(abs(dec) * 3600.0 * 100.0))
    dd, rem = divmod(cs, 3600 * 100)
    mm, rem = divmod(rem, 60 * 100)
    return f"{sign}{dd:02d}d{mm:02d}m{rem / 100.0:04.1f}s"


def format_coords(ra_deg: Any, dec_deg: Any) -> str:
    """Readable coordinate string with sexagesimal and decimal degrees."""
    try:
        return f"{format_ra_hms(ra_deg)} {format_dec_dms(dec_deg)} ({float(ra_deg):.6f}, {float(dec_deg):+.6f} deg)"
    except (TypeError, ValueError):
        return "n/a"


def format_sep(arcsec: Any) -> str:
    v = _num(arcsec)
    return f"{v:.2f}" if v is not None else "n/a"


# =========================================================================== position validation / target
def validate_position(ra: Any, dec: Any, radius_arcsec: Any = DEFAULT_RADIUS_ARCSEC) -> tuple[float, float, float]:
    """Validate RA/Dec (ICRS degrees) and cone radius (arcsec); raise ValueError on bad input."""
    ra_f = _num(ra)
    if ra_f is None:
        raise ValueError(f"ra must be a finite number in degrees (got {ra!r})")
    dec_f = _num(dec)
    if dec_f is None:
        raise ValueError(f"dec must be a finite number in degrees (got {dec!r})")
    if not (0.0 <= ra_f < 360.0):
        raise ValueError(f"ra must be in [0, 360) degrees (got {ra_f})")
    if not (-90.0 <= dec_f <= 90.0):
        raise ValueError(f"dec must be in [-90, 90] degrees (got {dec_f})")
    if radius_arcsec is None:
        radius = DEFAULT_RADIUS_ARCSEC
    else:
        r = _num(radius_arcsec)
        if r is None:
            raise ValueError(f"radius must be a finite number in arcsec (got {radius_arcsec!r})")
        if r < MIN_RADIUS_ARCSEC or r > MAX_RADIUS_ARCSEC:
            raise ValueError(
                f"radius must be between {MIN_RADIUS_ARCSEC:g} and {MAX_RADIUS_ARCSEC:g} arcsec (got {r:g})"
            )
        radius = r
    return ra_f, dec_f, float(radius)


def parse_dossier_params(qs: dict[str, Any]) -> tuple[float, float, float]:
    """Parse ``GET /dossier`` query parameters (``ra``, ``dec`` required; ``radius`` optional).

    Accepts the dict-of-lists shape returned by ``urllib.parse.parse_qs`` as well as plain scalars.
    Raises ValueError (-> HTTP 400) for missing or malformed values.
    """
    def first(name: str) -> Any:
        v = qs.get(name)
        if isinstance(v, (list, tuple)):
            return v[0] if v else None
        return v

    ra_raw = first("ra")
    dec_raw = first("dec")
    if ra_raw is None or str(ra_raw).strip() == "":
        raise ValueError("missing required query parameter 'ra' (ICRS right ascension in degrees)")
    if dec_raw is None or str(dec_raw).strip() == "":
        raise ValueError("missing required query parameter 'dec' (ICRS declination in degrees)")
    radius_raw = first("radius")
    if radius_raw is None:
        radius_raw = DEFAULT_RADIUS_ARCSEC
    elif str(radius_raw).strip() == "":
        raise ValueError("query parameter 'radius' is empty; give arcseconds (default 15)")
    return validate_position(ra_raw, dec_raw, radius_raw)


def gaia_radius_arcsec(radius_arcsec: float) -> float:
    """Gaia cone radius: the user radius capped at 72 arcsec (0.02 deg)."""
    return float(min(max(float(radius_arcsec), MIN_RADIUS_ARCSEC), GAIA_MAX_RADIUS_ARCSEC))


def make_target(ra: float, dec: float, radius_arcsec: float) -> dict[str, Any]:
    """Target description shared by the dossier, report and API payload."""
    return {
        "ra": float(ra), "dec": float(dec), "frame": "ICRS", "radius_arcsec": float(radius_arcsec),
        "ra_hms": format_ra_hms(ra), "dec_dms": format_dec_dms(dec),
        "label": f"RA {float(ra):.6f}, Dec {float(dec):+.6f} (ICRS)",
    }


def target_label(target: dict[str, Any]) -> str:
    ra, dec = target.get("ra"), target.get("dec")
    if ra is not None and dec is not None:
        return f"RA {float(ra):.6f}, Dec {float(dec):+.6f} (ICRS)"
    return str(target.get("name", "target"))


def position_slug(ra: float, dec: float, radius_arcsec: float) -> str:
    """Filesystem/cache-key-safe slug for a position + radius (deterministic)."""
    s = f"{float(ra):.6f}_{float(dec):.6f}_{float(radius_arcsec):g}"
    return s.replace("-", "m").replace("+", "").replace(".", "p")


def box_bounds(ra: float, dec: float, radius_arcsec: float) -> dict[str, Any]:
    """RA/Dec box that contains the cone, with a ``1/cos(dec)`` margin in RA.

    Returns ``ra_segments`` (one or two [lo, hi] ranges, split at RA = 0/360 when the
    box wraps) and ``ra_margin_deg``.  Dec is clamped to [-90, 90].
    """
    radius_deg = float(radius_arcsec) / 3600.0
    cosd = max(math.cos(math.radians(float(dec))), 1e-3)
    ra_margin = min(radius_deg / cosd, 180.0)
    dec_lo = max(-90.0, float(dec) - radius_deg)
    dec_hi = min(90.0, float(dec) + radius_deg)
    ra_lo = float(ra) - ra_margin
    ra_hi = float(ra) + ra_margin
    wraps = ra_lo < 0.0 or ra_hi >= 360.0
    if wraps:
        lo = ra_lo % 360.0
        hi = ra_hi % 360.0
        segments = [(0.0, hi), (lo, 360.0)] if lo > hi else [(lo, hi)]
    else:
        segments = [(ra_lo, ra_hi)]
    return {
        "ra_lo": ra_lo, "ra_hi": ra_hi, "dec_lo": dec_lo, "dec_hi": dec_hi,
        "ra_margin_deg": ra_margin, "radius_deg": radius_deg, "cos_dec": cosd,
        "ra_segments": segments, "ra_wraps": wraps,
    }


# =========================================================================== link builders
def fink_portal_url() -> str:
    return FINK_PORTAL


def gaia_archive_url(source_id: Any = None) -> str:
    return GAIA_ARCHIVE


def legacysurvey_viewer_url(ra: Any, dec: Any, layer: str = "ls-dr10") -> str:
    """Legacy Survey viewer at a position (DR10 griz layer by default)."""
    return f"{LEGACY_VIEWER}?ra={float(ra):.7f}&dec={float(dec):.7f}&layer={quote(str(layer))}"


def nea_overview_url(pl_name: Any = None) -> str:
    """NASA Exoplanet Archive overview page for a planet, or the archive home page."""
    if pl_name is None or str(pl_name).strip() == "":
        return NEA_BASE
    return f"{NEA_BASE}overview/{quote(str(pl_name), safe='')}"


def mast_portal_url() -> str:
    return MAST_PORTAL


def alert_links(ra: float, dec: float, nearest_nea: str | None = None) -> dict[str, str]:
    """All public links shown in the dossier, the report and the API payload."""
    return {
        "fink_portal": fink_portal_url(),
        "gaia_archive": gaia_archive_url(),
        "legacysurvey_viewer": legacysurvey_viewer_url(ra, dec),
        "exoplanet_archive": NEA_BASE,
        "nea_overview": nea_overview_url(nearest_nea),
        "mast_portal": mast_portal_url(),
    }


# =========================================================================== Fink alert parsing
def pick_prefixed(row: dict[str, Any], name: str, prefixes: Sequence[str] = PREFIX_PRIORITY) -> tuple[Any, str | None]:
    """Return ``(value, raw_key)`` for *name* trying schema prefixes in priority order.

    Fink/LSST alert rows are flat dicts whose keys carry a schema prefix: ``r:`` for
    diaSource (alert packet) fields, ``i:`` for diaObject / previous-detection fields
    and ``f:`` for Fink-added values; some exports use bare (unprefixed) keys.
    """
    if not isinstance(row, dict):
        return None, None
    for p in prefixes:
        key = f"{p}:{name}" if p else name
        if key in row and row[key] is not None:
            return row[key], key
    return None, None


def flux_njy_to_ab_mag(flux_njy: Any) -> float | None:
    """AB magnitude from a flux in nanojanskys (m = 31.4 - 2.5 log10(f_nJy))."""
    f = _num(flux_njy)
    if f is None or f <= 0:
        return None
    return 31.4 - 2.5 * math.log10(f)


def flux_njy_to_ab_mag_err(flux_njy: Any, flux_err_njy: Any) -> float | None:
    """Approximate AB magnitude error: 1.0857 * (flux_err / flux)."""
    f, e = _num(flux_njy), _num(flux_err_njy)
    if f is None or e is None or f <= 0 or e <= 0:
        return None
    return 1.0857362047581294 * e / f


def _parse_classifiers(row: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, float], dict[str, Any]]:
    """Extract ``f:clf_*`` broker classifier fields into per-classifier dicts.

    ``f:clf_<name>_score`` is a probability-like score (Fink uses -1.0 when the
    classifier did not run / is not applicable); ``f:clf_<name>_class`` is an
    integer class index; other ``f:clf_*`` keys are kept as-is.
    """
    classifiers: dict[str, dict[str, Any]] = {}
    scores: dict[str, float] = {}
    labels: dict[str, Any] = {}
    for key in sorted(row.keys()):
        if not str(key).startswith("f:clf_"):
            continue
        val = row[key]
        if val is None:
            continue
        rest = str(key)[len("f:clf_"):]
        if rest.endswith("_score"):
            name, kind = rest[: -len("_score")], "score"
        elif rest.endswith("_class"):
            name, kind = rest[: -len("_class")], "class"
        else:
            name, kind = rest, "value"
        classifiers.setdefault(name, {})[kind] = val
        if kind == "score":
            fv = _num(val)
            if fv is not None:
                scores[name] = fv
        elif kind == "class":
            labels[name] = _int_or_str(val)
    return classifiers, scores, labels


def parse_fink_alert(alert: dict[str, Any], *, source_tag: str | None = None) -> dict[str, Any]:
    """Normalise one Fink/LSST alert row into a compact, deterministic dossier record.

    Handles schema-prefixed keys (``r:``, ``i:``, ``f:``) and bare keys.  Raises
    ValueError when the row has no usable sky position or epoch.
    """
    if not isinstance(alert, dict):
        raise ValueError(f"alert must be a JSON object (got {type(alert).__name__})")

    def pick(name: str) -> tuple[Any, str | None]:
        return pick_prefixed(alert, name)

    ra_raw, ra_key = pick("ra")
    dec_raw, dec_key = pick("dec")
    mjd_raw, mjd_key = pick("midpointMjdTai")
    ra, dec, mjd = _num(ra_raw), _num(dec_raw), _num(mjd_raw)
    if ra is None or dec is None:
        raise ValueError(f"alert has no usable ra/dec (tried r:/i:/bare keys; ra={ra_raw!r}, dec={dec_raw!r})")
    if not (-90.0 <= dec <= 90.0):
        raise ValueError(f"alert declination out of range: {dec}")
    if mjd is None:
        raise ValueError(f"alert has no usable midpointMjdTai (got {mjd_raw!r})")

    obj_raw, obj_key = pick("diaObjectId")
    src_raw, src_key = pick("diaSourceId")
    band_raw, band_key = pick("band")
    psf_raw, psf_key = pick("psfFlux")
    psf_err_raw, psf_err_key = pick("psfFluxErr")
    ap_raw, ap_key = pick("apFlux")
    ap_err_raw, ap_err_key = pick("apFluxErr")
    snr_raw, snr_key = pick("snr")
    sso_raw, sso_key = pick("ssObjectId")

    psf_flux, psf_flux_err = _num(psf_raw), _num(psf_err_raw)
    ap_flux, ap_flux_err = _num(ap_raw), _num(ap_err_raw)
    snr = _num(snr_raw)
    snr_definition = f"{snr_key} (provided in alert)" if snr is not None and snr_key else None
    if snr is None and psf_flux is not None and psf_flux_err not in (None, 0.0):
        snr = psf_flux / psf_flux_err
        snr_definition = "psfFlux / psfFluxErr (computed; alert carries no snr key)"

    sso_id = _int_or_str(sso_raw) if sso_raw is not None else None
    has_sso = sso_id not in (None, 0, "0", "")

    classifiers, scores, labels = _parse_classifiers(alert)
    broker_crossmatches: dict[str, Any] = {}
    for key in sorted(alert.keys()):
        if str(key).startswith("f:xm_") and alert[key] is not None:
            broker_crossmatches[str(key)[len("f:xm_"):]] = alert[key]

    raw_tags, _ = pick("tags")
    tags: list[str] = []
    if isinstance(raw_tags, (list, tuple)):
        tags = [str(t) for t in raw_tags if t is not None]
    elif isinstance(raw_tags, str) and raw_tags.strip():
        tags = [raw_tags.strip()]

    prefixes = sorted({str(k).split(":", 1)[0] for k in alert.keys() if ":" in str(k)})

    def opt_float(name: str) -> float | None:
        return _num(pick(name)[0])

    def opt_int(name: str) -> Any:
        v = pick(name)[0]
        return _int_or_str(v) if v is not None else None

    return {
        "dia_object_id": _int_or_str(obj_raw) if obj_raw is not None else None,
        "dia_source_id": _int_or_str(src_raw) if src_raw is not None else None,
        "ra": ra,
        "dec": dec,
        "ra_err_deg": opt_float("raErr"),
        "dec_err_deg": opt_float("decErr"),
        "midpoint_mjd_tai": mjd,
        "band": str(band_raw) if band_raw is not None else None,
        "psf_flux_njy": psf_flux,
        "psf_flux_err_njy": psf_flux_err,
        "psf_ab_mag": flux_njy_to_ab_mag(psf_flux),
        "psf_ab_mag_err": flux_njy_to_ab_mag_err(psf_flux, psf_flux_err),
        "ap_flux_njy": ap_flux,
        "ap_flux_err_njy": ap_flux_err,
        "snr": snr,
        "snr_definition": snr_definition,
        "visit": opt_int("visit"),
        "detector": opt_int("detector"),
        "exposure_time_s": opt_float("exposureTime"),
        "observation_reason": pick("observation_reason")[0],
        "reliability": opt_float("reliability"),
        "reliability_version": pick("reliabilityVersion")[0],
        "extendedness": opt_float("extendedness"),
        "is_dipole": pick("isDipole")[0],
        "is_negative": pick("isNegative")[0],
        "glint_trail": pick("glint_trail")[0],
        "ss_object_id": sso_id,
        "has_sso_association": bool(has_sso),
        "classifiers": classifiers,
        "classification_scores": scores,
        "classification_labels": labels,
        "scores_not_available": sorted(n for n, v in scores.items() if v < 0),
        "broker_crossmatches": broker_crossmatches,
        "tags": tags,
        "source_tag": source_tag,
        "schema_prefixes": prefixes,
        "n_keys": len(alert),
        "fink_versions": {
            "broker": pick("fink_broker_version")[0],
            "science": pick("fink_science_version")[0],
            "lsst_schema": pick("lsst_schema_version")[0],
        },
        "field_keys": {
            "ra": ra_key, "dec": dec_key, "midpointMjdTai": mjd_key, "diaObjectId": obj_key,
            "diaSourceId": src_key, "band": band_key, "psfFlux": psf_key, "psfFluxErr": psf_err_key,
            "apFlux": ap_key, "snr": snr_key, "ssObjectId": sso_key,
        },
    }


def select_first_alert(payload: Any) -> dict[str, Any]:
    """Pick the first alert record from a Fink API payload (list, single dict, or wrapper)."""
    if isinstance(payload, str):
        payload = json.loads(payload)
    if isinstance(payload, list):
        for item in payload:
            if isinstance(item, dict) and item:
                return item
        raise ValueError("alert payload is an empty list (no alert records)")
    if isinstance(payload, dict):
        # a single alert row: it carries an ra/dec-like key itself
        if any(k in payload for k in ("r:ra", "i:ra", "ra", "r:diaObjectId", "diaObjectId")):
            return payload
        for key in ("results", "data", "alerts"):
            inner = payload.get(key)
            if isinstance(inner, list):
                return select_first_alert(inner)
            if isinstance(inner, dict):
                return select_first_alert(inner)
        raise ValueError("alert payload is a JSON object without alert fields (no ra/diaObjectId keys)")
    raise ValueError(f"unsupported alert payload type: {type(payload).__name__}")


def parse_alert_document(payload: Any, *, source_tag: str | None = None) -> dict[str, Any]:
    """Parse a Fink alert document (JSON text, list or dict) into the normalised alert dict."""
    return parse_fink_alert(select_first_alert(payload), source_tag=source_tag)


# =========================================================================== time normalisation
def normalise_alert_time(mjd_tai: Any) -> dict[str, Any]:
    """Convert a Rubin/Fink alert ``midpointMjdTai`` (MJD TAI) to UTC and TDB.

    Uses :mod:`astroscout_core.time_audit` (astropy.time)::

        JD(TAI) = MJD(TAI) + 2400000.5
        JD(UTC) = tai_to_utc_jd(JD TAI)
        JD(TDB) = utc_to_tdb_jd(JD UTC)
    """
    mjd = _num(mjd_tai)
    if mjd is None:
        raise ValueError(f"midpointMjdTai must be a finite number (got {mjd_tai!r})")
    jd_tai = float(ta.mjd_to_jd(mjd))
    jd_utc = float(ta.tai_to_utc_jd(jd_tai))
    jd_tdb = float(ta.utc_to_tdb_jd(jd_utc))
    offsets = ta.scale_offsets_seconds(jd_utc)
    utc_iso = ta.jd_utc_to_iso(jd_utc)
    tdb_iso = Time(jd_tdb, format="jd", scale="tdb").tdb.iso
    return {
        "input_scale": "MJD(TAI)",
        "mjd_tai": mjd,
        "tai_jd": jd_tai,
        "utc_jd": jd_utc,
        "tdb_jd": jd_tdb,
        "utc_mjd": jd_utc - ta.MJD_OFFSET,
        "tdb_mjd": jd_tdb - ta.MJD_OFFSET,
        "utc_iso": utc_iso,
        "tdb_iso": tdb_iso,
        "tai_minus_utc_s": round(float(offsets["TAI_minus_UTC_s"]), 6),
        "tt_minus_utc_s": round(float(offsets["TT_minus_UTC_s"]), 6),
        "tdb_minus_utc_s": round(float(offsets["TDB_minus_UTC_s"]), 6),
        "tdb_minus_tt_ms": round(float(offsets["TDB_minus_TT_s"]) * 1000.0, 6),
        "utc_minus_tai_s": round(-float(offsets["TAI_minus_UTC_s"]), 6),
        "mjd_tai_minus_mjd_utc": jd_tai - jd_utc,
        "conversion": ("JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = tai_to_utc_jd(JD TAI); "
                       "JD(TDB) = utc_to_tdb_jd(JD UTC)  [astroscout_core.time_audit / astropy.time]"),
    }


def time_table_rows(tn: dict[str, Any]) -> list[list[Any]]:
    """Rows for the report's time-normalisation table."""
    return [
        ["MJD (TAI)", f"{tn['mjd_tai']:.9f}", "Input: alert midpointMjdTai (Rubin/Fink alert times are MJD TAI)"],
        ["JD (TAI)", f"{tn['tai_jd']:.9f}", "MJD(TAI) + 2400000.5"],
        ["JD (UTC)", f"{tn['utc_jd']:.9f}", f"TAI -> UTC (TAI - UTC = {tn['tai_minus_utc_s']:.3f} s)"],
        ["MJD (UTC)", f"{tn['utc_mjd']:.9f}", "JD(UTC) - 2400000.5"],
        ["UTC (ISO)", tn["utc_iso"], "Calendar date in UTC"],
        ["JD (TDB)", f"{tn['tdb_jd']:.9f}", f"UTC -> TDB (TDB - UTC = {tn['tdb_minus_utc_s']:.3f} s; TDB - TT = {tn['tdb_minus_tt_ms']:+.3f} ms)"],
        ["MJD (TDB)", f"{tn['tdb_mjd']:.9f}", "JD(TDB) - 2400000.5"],
        ["TDB (ISO)", tn["tdb_iso"], "Calendar date in TDB (for comparison with BJD/TDB ephemerides)"],
        ["TT - UTC", f"{tn['tt_minus_utc_s']:.6f} s", "TT = TAI + 32.184 s"],
        ["TDB - UTC", f"{tn['tdb_minus_utc_s']:.6f} s", "TDB = TT + periodic terms (~1.7 ms amplitude)"],
    ]


def gaia_epoch_propagation(tn: dict[str, Any] | None, nearest: dict[str, Any] | None,
                           target_ra: float | None = None, target_dec: float | None = None) -> dict[str, Any] | None:
    """Propagate the nearest Gaia DR3 source from its J2016.0 epoch to the alert epoch.

    Linear proper-motion propagation (no perspective acceleration, no parallax):
    ``RA(t) = RA + pmRA * dt / cos(Dec)``, ``Dec(t) = Dec + pmDec * dt`` with pm in mas/yr.
    ``separation_at_alert_epoch_arcsec`` is measured from the alert position (target_ra,
    target_dec) to the propagated Gaia position.  Returns None when either the alert time
    or a usable Gaia astrometric solution is missing.
    """
    if not tn or not nearest:
        return None
    p = nearest.get("properties") or {}
    pmra, pmdec = _num(p.get("pmra")), _num(p.get("pmdec"))
    gra, gdec = _num(nearest.get("ra")), _num(nearest.get("dec"))
    if pmra is None or pmdec is None or gra is None or gdec is None:
        return None
    jd_gaia = float(ta.julian_year_to_jd(ta.GAIA_DR3_EPOCH_YEAR))
    dt_yr = (float(tn["utc_jd"]) - jd_gaia) / 365.25
    ra_epoch = gra + (pmra * dt_yr / 3.6e6) / max(math.cos(math.radians(gdec)), 1e-6)
    dec_epoch = gdec + (pmdec * dt_yr / 3.6e6)
    tra = float(target_ra) if target_ra is not None else gra
    tdec = float(target_dec) if target_dec is not None else gdec
    sep_epoch = sep_arcsec(tra, tdec, ra_epoch, dec_epoch)
    return {
        "gaia_epoch_year": float(ta.GAIA_DR3_EPOCH_YEAR),
        "gaia_epoch_jd": jd_gaia,
        "dt_yr": round(dt_yr, 4),
        "ra_at_alert_epoch": ra_epoch,
        "dec_at_alert_epoch": dec_epoch,
        "displacement_mas": round(math.hypot(pmra, pmdec) * abs(dt_yr), 3),
        "separation_at_alert_epoch_arcsec": round(sep_epoch, 4) if sep_epoch is not None else None,
    }


# =========================================================================== matching / service assembly
def match_records(
    records: Sequence[dict[str, Any]] | None,
    ra: float,
    dec: float,
    *,
    id_field: str = "id",
    ra_field: str = "ra",
    dec_field: str = "dec",
    props_fields: Sequence[str] | None = (),
    radius_arcsec: float | None = None,
    link_fn: Callable[[dict[str, Any]], str | None] | None = None,
    max_matches: int | None = MAX_MATCHES_STORED,
) -> list[dict[str, Any]]:
    """Compute separations for catalogue rows, filter by radius and sort nearest-first.

    Each returned match is ``{id, ra, dec, separation_arcsec, properties, link}``.
    ``props_fields=None`` means rows are already normalised and carry a ``properties`` dict.
    Rows without usable RA/Dec are skipped.  Ties are broken by id for determinism.
    """
    out: list[dict[str, Any]] = []
    for rec in records or []:
        if not isinstance(rec, dict):
            continue
        r, d = rec.get(ra_field), rec.get(dec_field)
        sep = sep_arcsec(ra, dec, r, d)
        if sep is None:
            continue
        if radius_arcsec is not None and sep > float(radius_arcsec) + 1e-9:
            continue
        if props_fields is None:
            props = dict(rec.get("properties") or {})
        else:
            props = {k: rec.get(k) for k in props_fields if k in rec}
        ident = rec.get(id_field)
        match = {
            "id": str(ident) if ident is not None else "",
            "ra": float(r),
            "dec": float(d),
            "separation_arcsec": round(sep, 4),
            "properties": props,
            "link": None,
        }
        if link_fn is not None:
            try:
                match["link"] = link_fn(match)
            except Exception:
                match["link"] = None
        out.append(match)
    out.sort(key=lambda m: (m["separation_arcsec"], m["id"]))
    return out[:max_matches] if max_matches is not None else out


def nearest_match(records: Sequence[dict[str, Any]] | None, ra: float, dec: float, **kw: Any) -> dict[str, Any] | None:
    """The single nearest row within the radius (or None)."""
    kw.setdefault("max_matches", 1)
    matches = match_records(records, ra, dec, **kw)
    return matches[0] if matches else None


def assemble_service(
    *,
    service: str,
    status: str,
    n_results: int = 0,
    matches: Sequence[dict[str, Any]] | None = None,
    radius_arcsec: float | None = None,
    link: str = "",
    query: Any = "",
    notes: str = "",
    error: str | None = None,
    properties_line: str | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble the standard per-service dossier record.

    ``status`` is one of ``ok``, ``empty`` or ``failed``.  ``n_results`` is the
    number of raw rows the archive returned; ``n_matches`` is the number of rows
    inside the search radius.  ``negative`` carries the negative-evidence template
    for an empty result (None for detections, failures and MAST).
    """
    matches = list(matches or [])
    nearest = matches[0] if matches else None
    if status == "ok" and not matches and n_results == 0:
        status = "empty"
    out: dict[str, Any] = {
        "service": service,
        "label": SERVICE_LABELS.get(service, service),
        "source_key": SERVICE_SOURCE_KEYS.get(service, service),
        "status": status,
        "n_results": int(n_results),
        "n_matches": len(matches),
        "radius_arcsec": float(radius_arcsec) if radius_arcsec is not None else None,
        "nearest": nearest,
        "matches": matches,
        "link": link or (nearest or {}).get("link") or "",
        "query": query,
        "notes": notes,
        "error": error,
        "properties_line": properties_line,
        "evidence_ids": [],
        "negative": None,
        "negative_id": None,
    }
    if extra:
        out.update(extra)
    return out


def failed_service(service: str, *, error: str, radius_arcsec: float | None = None, link: str = "", query: Any = "",
                   notes: str = "", extra: dict[str, Any] | None = None) -> dict[str, Any]:
    return assemble_service(service=service, status="failed", n_results=0, matches=[], radius_arcsec=radius_arcsec,
                            link=link, query=query, notes=notes or "query failed; see run log and evidence register",
                            error=error, extra=extra)


def build_cone_service(
    *,
    service: str,
    records: Sequence[dict[str, Any]] | None,
    ra: float,
    dec: float,
    radius_arcsec: float,
    id_field: str,
    ra_field: str = "ra",
    dec_field: str = "dec",
    props_fields: Sequence[str] | None = (),
    base_link: str = "",
    link_fn: Callable[[dict[str, Any]], str | None] | None = None,
    query: Any = "",
    notes: str = "",
    properties_line: str | None = None,
    extra: dict[str, Any] | None = None,
    max_matches: int = MAX_MATCHES_STORED,
) -> dict[str, Any]:
    """Build a cone-search service record from raw archive rows."""
    rows = list(records or [])
    all_matches = match_records(rows, ra, dec, id_field=id_field, ra_field=ra_field, dec_field=dec_field,
                                props_fields=props_fields, radius_arcsec=radius_arcsec, link_fn=link_fn, max_matches=None)
    nearest = all_matches[0] if all_matches else None
    svc = assemble_service(service=service, status="ok" if all_matches else "empty", n_results=len(rows),
                           matches=all_matches[:max_matches], radius_arcsec=radius_arcsec,
                           link=(nearest or {}).get("link") or base_link, query=query, notes=notes,
                           properties_line=properties_line, extra=extra)
    svc["n_matches"] = len(all_matches)
    return svc


# =========================================================================== MAST summaries
def parse_mast_cone(payload: Any) -> tuple[list[dict[str, Any]], list[str]]:
    """Extract (records, field names) from a MAST Mast.Caom.Cone / Filtered JSON payload."""
    if not isinstance(payload, dict):
        return [], []
    fields = [f.get("name") for f in payload.get("fields", []) if isinstance(f, dict) and f.get("name")]
    data = payload.get("data")
    if isinstance(data, dict):
        data = [data]
    rows = [r for r in (data or []) if isinstance(r, dict)]
    return rows, fields


def summarise_mast(records: Sequence[dict[str, Any]] | None, ra: float, dec: float) -> dict[str, Any]:
    """Summarise MAST CAOM cone rows: counts by obs_collection, nearest field centres, examples."""
    rows = [r for r in (records or []) if isinstance(r, dict)]
    counts: Counter[str] = Counter()
    for r in rows:
        counts[str(r.get("obs_collection") or "unknown")] += 1
    by_collection = [[k, int(v)] for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]

    enriched: list[dict[str, Any]] = []
    for r in rows:
        sep = sep_arcsec(ra, dec, r.get("s_ra"), r.get("s_dec"))
        enriched.append({
            "obs_id": str(r.get("obs_id") or ""),
            "obs_collection": r.get("obs_collection"),
            "target_name": r.get("target_name"),
            "instrument_name": r.get("instrument_name"),
            "proposal_id": r.get("proposal_id"),
            "t_exptime": _num(r.get("t_exptime")),
            "dataproduct_type": r.get("dataproduct_type"),
            "t_min": _num(r.get("t_min")),
            "t_max": _num(r.get("t_max")),
            "s_ra": _num(r.get("s_ra")),
            "s_dec": _num(r.get("s_dec")),
            "separation_arcsec": round(sep, 3) if sep is not None else None,
        })
    enriched.sort(key=lambda x: (x["separation_arcsec"] is None, x["separation_arcsec"] if x["separation_arcsec"] is not None else 1e9, x["obs_id"]))
    examples: list[dict[str, Any]] = []
    seen: set[str] = set()
    for e in enriched:
        key = e["obs_id"] or f"{e['obs_collection']}:{e['target_name']}"
        if key in seen:
            continue
        seen.add(key)
        examples.append(e)
        if len(examples) >= 6:
            break
    return {
        "n_observations": len(rows),
        "n_collections": len(counts),
        "by_collection": by_collection,
        "nearest": enriched[0] if enriched else None,
        "examples": examples,
    }


# =========================================================================== negative-evidence templates
NEGATIVE_SPECS: dict[str, dict[str, Any]] = {
    "gaia_archive": {
        "catalogue": "Gaia DR3 (gaiadr3.gaia_source)",
        "question": "Is there a Gaia DR3 source within {radius:g} arcsec of the search centre?",
        "completeness_note": (
            "Gaia DR3 is a magnitude-limited optical catalogue, roughly complete to G ~ 20.7-21 with completeness falling "
            "near the limit and depending on colour and crowding. A non-detection means no DR3 source brighter than the "
            "local limit lies within the cone; it does not mean the field is empty, and very red, heavily obscured or "
            "strongly variable sources can be absent from DR3."
        ),
        "interpretation": (
            "No Gaia DR3 source within the search radius: the alert position has no optical astrometric counterpart in DR3 "
            "inside the cone (the counterpart may be fainter than the DR3 limit, blended, or the alert offset from its host)."
        ),
        "caveats": (
            "Gaia DR3 positions refer to epoch J2016.0 and are not propagated in the query; the TAP query is capped at "
            f"TOP {GAIA_TOP} rows without ORDER BY distance, so in crowded fields the count is a lower limit."
        ),
        "tags": ["gaia", "non-detection", "cone-search"],
    },
    "datalab": {
        "catalogue": "Legacy Survey DR10 Tractor (ls_dr10.tractor)",
        "question": "Is there a Legacy Survey DR10 Tractor source within {radius:g} arcsec of the search centre?",
        "completeness_note": (
            "Legacy Survey DR10 covers about 20,000 deg^2 of the extragalactic sky (BASS, MzLS, DECaLS) and has no "
            "Galactic-plane coverage; the Tractor catalogue is roughly complete to r ~ 23.5-24 mag (g ~ 24, z ~ 23) and "
            "sources near the detection limit or heavily blended can be missing. A non-detection means no Tractor source "
            "within the radius, which may simply reflect the field being outside the DR10 footprint."
        ),
        "interpretation": (
            "No Legacy Survey DR10 Tractor source within the search radius: the position is either outside the DR10 "
            "footprint or the counterpart is fainter than the Tractor detection limit / heavily blended."
        ),
        "caveats": (
            "Legacy Survey DR10 is static coadd imaging (mjd_min/mjd_max are MJD UTC, years before a 2026 Rubin alert), "
            "not contemporaneous with the alert; bright-star saturation and blending affect Tractor photometry."
        ),
        "tags": ["legacysurvey", "datalab", "non-detection", "cone-search"],
    },
    "exoplanet_archive": {
        "catalogue": "NASA Exoplanet Archive (pscomppars, confirmed planets)",
        "question": "Is the search centre within {radius:g} arcsec of a known confirmed exoplanet host star?",
        "completeness_note": (
            "pscomppars contains only confirmed planets with published composite parameters; unconfirmed candidates (TESS "
            "TOI, Kepler KOI) and hosts not yet in the archive are not included, and the stored coordinates are host-star "
            "positions. A non-detection means this position is not a known confirmed-planet system in the archive."
        ),
        "interpretation": (
            "No confirmed exoplanet host within the search radius: the alert position is not coincident with a known "
            "confirmed planet host in the NASA Exoplanet Archive (pscomppars)."
        ),
        "caveats": (
            "The archive is updated as planets are confirmed; the cone is only a few arcseconds wide, so wide-separation "
            "companions and chance alignments are not probed."
        ),
        "tags": ["exoplanet", "exoplanet-archive", "non-detection", "cone-search"],
    },
}


def negative_spec(service: str, radius_arcsec: float) -> dict[str, Any]:
    """Negative-evidence template for an empty service result (question formatted with the radius)."""
    spec = NEGATIVE_SPECS[service]
    return {
        "catalogue": spec["catalogue"],
        "question": spec["question"].format(radius=float(radius_arcsec)),
        "completeness_note": spec["completeness_note"],
        "interpretation": spec["interpretation"],
        "caveats": spec["caveats"],
        "tags": list(spec["tags"]),
    }


# =========================================================================== dossier assembly / summary
def build_not_queried(alert: dict[str, Any] | None) -> list[dict[str, str]]:
    """Things deliberately NOT queried, stated explicitly so they are not read as non-detections."""
    items: list[dict[str, str]] = []
    if alert is None:
        items.append({
            "item": "solar_system_crossmatch", "status": "not_queried",
            "reason": ("no alert metadata is available (position-only mode); no SBDB/MPC cross-match is performed for a "
                       "generic sky position"),
        })
        items.append({
            "item": "alert_time_normalisation", "status": "not_queried",
            "reason": "no alert time is available in position-only mode, so no MJD(TAI) -> UTC/TDB conversion is made",
        })
    elif alert.get("has_sso_association"):
        items.append({
            "item": "solar_system_crossmatch", "status": "not_queried",
            "reason": (f"alert metadata carries ssObjectId {alert.get('ss_object_id')} (Rubin Solar System Processing "
                       "association); following up the SSO link (SBDB / MPC / Fink SSO) is left to projects/rubin_asteroids "
                       "and is not queried here"),
        })
    else:
        items.append({"item": "solar_system_crossmatch", "status": "not_queried", "reason": SOLAR_SYSTEM_NOT_QUERIED})
    items.append({
        "item": "other_fink_alerts", "status": "not_queried",
        "reason": ("no Fink conesearch for other alerts at this position is performed; only the supplied alert (if any) "
                   "is used"),
    })
    return items


def build_caveats(alert: dict[str, Any] | None, services: Sequence[dict[str, Any]], target: dict[str, Any]) -> list[str]:
    """Caveats shared by the report, the run log and the HTTP API payload."""
    caveats = [
        "Broker classifier scores and tags are probabilistic outputs of Fink's science modules; they are recorded as "
        "metadata and are not treated as classifications or confirmed nature.",
        "A classifier score of -1.0 is Fink's sentinel for a classifier that did not run or is not applicable at this epoch.",
        "Positional coincidence (a small separation in arcseconds) is not proof of physical association; judge each match "
        "against the astrometric uncertainties and the local source density.",
        "Gaia DR3 positions refer to epoch J2016.0; Legacy Survey DR10 is static coadd imaging from an earlier epoch; MAST "
        "rows are archival observations whose footprints overlap the cone, not detections of the alert source.",
        "Non-detections are recorded in the negative-evidence registry with their search footprints and completeness "
        "notes; an empty result reflects catalogue limits (Gaia depth, Legacy Survey footprint, confirmed-planet-only "
        "archive) rather than a failed query.",
        "This dossier is a cross-match and triage product: it makes no classification or discovery claim.",
    ]
    if alert is not None:
        caveats.append(
            "Alert metadata (position, flux, time) is taken verbatim from the Fink alert payload; the PSF flux is a "
            "difference-image flux in nJy, not a calibrated total flux of a static source, and the alert is a single-epoch "
            "detection whose reality and nature require independent vetting."
        )
    if alert is not None and alert.get("has_sso_association"):
        caveats.append(
            f"The alert carries a Solar System object association (ssObjectId {alert.get('ss_object_id')}); no SBDB/MPC "
            "follow-up is performed in this dossier."
        )
    if alert is None:
        caveats.append(
            "Position-only mode: no alert metadata is available, so no alert epoch, flux, classifier score or SSO "
            "association is reported or assumed."
        )
    failed = [s["label"] for s in services if s.get("status") == "failed"]
    if failed:
        caveats.append(
            "One or more archive queries failed (" + ", ".join(failed) + "); failures are recorded as evidence and are "
            "NOT treated as non-detections."
        )
    return caveats


def service_brief(svc: dict[str, Any]) -> str:
    """One-sentence plain-text summary of a service record (for summaries and the API)."""
    s, st, label, r = svc.get("service"), svc.get("status"), svc.get("label", svc.get("service")), svc.get("radius_arcsec")
    nearest = svc.get("nearest")
    if st == "failed":
        return f"{label}: query failed (recorded as evidence; not a non-detection)"
    if s == "gaia_archive":
        if nearest:
            p = nearest.get("properties") or {}
            return (f"Gaia DR3: {svc.get('n_matches', 0)} source(s) within {r:g} arcsec, nearest source_id {nearest['id']} at "
                    f"{nearest['separation_arcsec']:.3f} arcsec (G = {fmt_num(p.get('phot_g_mean_mag'))} mag, "
                    f"RUWE = {fmt_num(p.get('ruwe'))})")
        return f"Gaia DR3: no source within {r:g} arcsec (negative evidence)"
    if s == "datalab":
        if nearest:
            p = nearest.get("properties") or {}
            return (f"Legacy Survey DR10: {svc.get('n_matches', 0)} Tractor source(s) within {r:g} arcsec, nearest ls_id "
                    f"{nearest['id']} at {nearest['separation_arcsec']:.2f} arcsec (type {p.get('type')}, "
                    f"r = {fmt_num(p.get('mag_r'))} mag)")
        return (f"Legacy Survey DR10: no Tractor source within {r:g} arcsec ({svc.get('n_results', 0)} row(s) in the "
                "search box; negative evidence)")
    if s == "exoplanet_archive":
        if nearest:
            p = nearest.get("properties") or {}
            return (f"NASA Exoplanet Archive: {svc.get('n_matches', 0)} confirmed-planet row(s) within {r:g} arcsec, nearest "
                    f"{nearest['id']} around {p.get('hostname')} at {nearest['separation_arcsec']:.3f} arcsec")
        return f"NASA Exoplanet Archive: no confirmed planet host within {r:g} arcsec (negative evidence)"
    if s == "mast":
        mast = svc.get("mast") or {}
        if svc.get("n_results"):
            top = ", ".join(f"{c} {n}" for c, n in mast.get("by_collection", [])[:5])
            return f"MAST: {svc.get('n_results', 0)} observation(s) overlap the {r:g} arcsec cone ({top})"
        return f"MAST: no observations overlap the {r:g} arcsec cone"
    return f"{label}: status {st}"


def dossier_summary_text(dossier: dict[str, Any]) -> str:
    """Plain-text dossier summary shared by the report, the log and the HTTP API."""
    t = dossier["target"]
    if dossier.get("alert"):
        head = f"Alert dossier for {target_label(t)}, {t['radius_arcsec']:g} arcsec cone."
    else:
        head = f"Position dossier for {target_label(t)}, {t['radius_arcsec']:g} arcsec cone (no alert metadata)."
    body = "; ".join(service_brief(s) for s in dossier.get("services", [])) + "."
    tail = f" {len(dossier.get('negatives', []))} non-detection(s) recorded as negative evidence."
    return f"{head} {body}{tail}"


def assemble_dossier(
    target: dict[str, Any],
    services: Sequence[dict[str, Any]],
    *,
    alert: dict[str, Any] | None = None,
    time_norm: dict[str, Any] | None = None,
    links: dict[str, str] | None = None,
    notes: Sequence[str] | None = None,
    evidence_ids: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Assemble the full dossier dict from the target, alert/time records and service records."""
    ordered = sorted(
        [dict(s) for s in services],
        key=lambda s: (SERVICE_ORDER.index(s["service"]) if s.get("service") in SERVICE_ORDER else 99, str(s.get("service"))),
    )
    counts = Counter(s.get("status", "unknown") for s in ordered)
    ev_ids: list[str] = []
    for s in ordered:
        for e in s.get("evidence_ids") or []:
            if e not in ev_ids:
                ev_ids.append(e)
    for e in evidence_ids or []:
        if e not in ev_ids:
            ev_ids.append(e)
    ra, dec = float(target["ra"]), float(target["dec"])
    nearest_nea = next((s["nearest"]["id"] for s in ordered
                        if s.get("service") == "exoplanet_archive" and s.get("nearest")), None)
    if links is None:
        links = alert_links(ra, dec, nearest_nea=nearest_nea)
    negatives: list[dict[str, Any]] = []
    for s in ordered:
        neg = s.get("negative")
        if neg:
            negatives.append({
                "negative_id": s.get("negative_id"),
                "service": s["service"],
                "catalogue": neg["catalogue"],
                "question": neg["question"],
                "radius_arcsec": s.get("radius_arcsec"),
                "completeness_note": neg["completeness_note"],
            })
    return {
        "project": PROJECT,
        "mode": "alert" if alert is not None else "position",
        "target": dict(target),
        "alert": alert,
        "time_normalisation": time_norm,
        "services": ordered,
        "counts": {
            "ok": int(counts.get("ok", 0)),
            "empty": int(counts.get("empty", 0)),
            "failed": int(counts.get("failed", 0)),
            "total": len(ordered),
        },
        "nearest_matches": [
            {"service": s["service"], "id": s["nearest"]["id"], "separation_arcsec": s["nearest"].get("separation_arcsec")}
            for s in ordered if s.get("nearest")
        ],
        "links": links,
        "negatives": negatives,
        "negative_ids": [n["negative_id"] for n in negatives if n.get("negative_id")],
        "not_queried": build_not_queried(alert),
        "caveats": build_caveats(alert, ordered, target),
        "evidence_ids": ev_ids,
        "notes": list(notes or []),
    }


def service_property_line(svc: dict[str, Any]) -> str:
    """Compact 'key=value' summary for a service row in the dossier table."""
    if svc.get("properties_line"):
        return str(svc["properties_line"])
    mast = svc.get("mast")
    if isinstance(mast, dict) and mast.get("by_collection"):
        return "collections: " + ", ".join(f"{c} {n}" for c, n in mast["by_collection"][:7])
    nearest = svc.get("nearest") or {}
    props = nearest.get("properties") or {}
    bits: list[str] = []
    for k, v in props.items():
        if v is None or v == "":
            continue
        bits.append(f"{k}={fmt_num(v, 4)}" if isinstance(v, float) else f"{k}={v}")
        if len(bits) >= 5:
            break
    return "; ".join(bits)


def dossier_table_markdown(dossier: dict[str, Any]) -> str:
    """One Markdown table row per service: status, counts, nearest match, separation, properties, link."""
    rows: list[list[Any]] = []
    for s in dossier.get("services", []):
        nearest = s.get("nearest") or {}
        if nearest:
            nm = f"{nearest.get('id') or 'n/a'}"
            if nearest.get("ra") is not None and nearest.get("dec") is not None:
                nm += f" ({float(nearest['ra']):.6f}, {float(nearest['dec']):+.6f})"
        else:
            nm = "—"
        sep = format_sep(nearest.get("separation_arcsec")) if nearest else "—"
        n = f"{s.get('n_matches', 0)} / {s.get('n_results', 0)}"
        status = s.get("status", "unknown")
        if status == "failed":
            props = f"ERROR: {str(s.get('error'))[:110]}"
        elif status == "empty" and s.get("negative"):
            props = f"non-detection recorded as negative evidence ({s.get('negative_id') or 'API mode'})"
        else:
            props = service_property_line(s)
        link = s.get("link") or ""
        link_md = f"[open]({link})" if link else "—"
        rows.append([s.get("label", s.get("service")), status, n, nm, sep, props, link_md])
    return md_table(["Service", "Status", "Matches / rows", "Nearest match (RA, Dec deg)", "Sep (arcsec)",
                     "Key properties", "Link"], rows, max_col=600)


def service_result(svc: dict[str, Any]) -> dict[str, Any]:
    """Deterministic per-service record for results.json (no error text or timestamps)."""
    out: dict[str, Any] = {
        "label": svc.get("label", svc.get("service")),
        "status": svc.get("status"),
        "n_results": int(svc.get("n_results", 0)),
        "n_matches": int(svc.get("n_matches", 0)),
        "radius_arcsec": svc.get("radius_arcsec"),
        "nearest": svc.get("nearest"),
        "matches": svc.get("matches", []),
        "link": svc.get("link", ""),
        "negative": svc.get("negative") is not None,
        "negative_id": svc.get("negative_id"),
    }
    if svc.get("negative"):
        out["negative_question"] = svc["negative"]["question"]
        out["negative_completeness_note"] = svc["negative"]["completeness_note"]
    if svc.get("epoch_propagation"):
        out["epoch_propagation"] = svc["epoch_propagation"]
    if svc.get("service") == "mast" and isinstance(svc.get("mast"), dict):
        m = svc["mast"]
        out["n_observations"] = int(m.get("n_observations", 0))
        out["by_collection"] = m.get("by_collection", [])
        out["examples"] = m.get("examples", [])
        out["service_used"] = svc.get("service_used")
    return to_jsonable(out)


def json_safe_summary(dossier: dict[str, Any]) -> dict[str, Any]:
    """JSON-safe dossier summary returned by the HTTP API (summary + services + links + caveats)."""
    services: dict[str, Any] = {}
    for s in dossier.get("services", []):
        entry: dict[str, Any] = {
            "label": s.get("label", s.get("service")),
            "status": s.get("status"),
            "n_results": int(s.get("n_results", 0)),
            "n_matches": int(s.get("n_matches", 0)),
            "radius_arcsec": s.get("radius_arcsec"),
            "nearest": s.get("nearest"),
            "matches": (s.get("matches") or [])[:3],
            "link": s.get("link", ""),
            "negative": s.get("negative") is not None,
            "negative_question": (s.get("negative") or {}).get("question"),
            "negative_completeness_note": (s.get("negative") or {}).get("completeness_note"),
        }
        if s.get("epoch_propagation"):
            entry["epoch_propagation"] = s["epoch_propagation"]
        if s.get("service") == "mast" and isinstance(s.get("mast"), dict):
            entry["by_collection"] = s["mast"].get("by_collection", [])
            entry["examples"] = s["mast"].get("examples", [])
        services[s["service"]] = to_jsonable(entry)
    negatives = [{k: v for k, v in n.items() if k != "negative_id"} for n in dossier.get("negatives", [])]
    return to_jsonable({
        "service": PROJECT,
        "status": "ok",
        "mode": dossier.get("mode"),
        "target": dossier.get("target"),
        "alert": dossier.get("alert"),
        "time_normalisation": dossier.get("time_normalisation"),
        "services": services,
        "service_counts": dossier.get("counts"),
        "negatives": negatives,
        "negative_count": len(negatives),
        "not_queried": dossier.get("not_queried", []),
        "links": dossier.get("links", {}),
        "caveats": dossier.get("caveats", []),
        "summary": dossier_summary_text(dossier),
    })


#: Alias used by the HTTP API.
api_payload = json_safe_summary
