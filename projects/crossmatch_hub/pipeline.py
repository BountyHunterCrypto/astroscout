"""Crossmatch hub: pure functions for object dossiers and the master candidate ledger.

Nothing in this module performs network I/O or logging.  Everything here can be
unit-tested with synthetic catalogues: coordinate formatting, angular-separation
matching, service/dossier record assembly, archive summary parsers, link
builders, and the generic ledger extractor/renderer that ties the other
AstroScout projects together.

The run script (``run.py``) performs the archive queries, records evidence and
writes the report.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence
from urllib.parse import quote

from astroscout_core.crossmatch import sexagesimal_to_deg
from astroscout_core.util import angular_sep_arcsec, fmt_num, md_table

# --------------------------------------------------------------------------- service registry (display metadata)
# Order in which services are listed in a dossier.
SERVICE_ORDER: list[str] = [
    "exoplanet_archive", "gaia_archive", "hip2_catalog", "datalab", "fink_lsst", "mast",
    "jpl_sbdb", "jpl_horizons", "mpc", "fink_sso", "desi",
]

SERVICE_LABELS: dict[str, str] = {
    "exoplanet_archive": "NASA Exoplanet Archive (pscomppars)",
    "gaia_archive": "Gaia DR3 (gaiadr3.gaia_source)",
    "hip2_catalog": "Hipparcos-2 (VizieR I/311/hip2)",
    "datalab": "Legacy Survey DR10 (Data Lab Tractor)",
    "fink_lsst": "Fink/LSST alert conesearch",
    "mast": "MAST observations (CAOM cone)",
    "jpl_sbdb": "JPL Small-Body Database",
    "jpl_horizons": "JPL Horizons ephemeris",
    "mpc": "Minor Planet Center observations",
    "fink_sso": "Fink/LSST Solar System detections",
    "desi": "DESI DR1",
}

#: Which evidence-registry source key backs each service.
SERVICE_SOURCE_KEYS: dict[str, str] = {
    "exoplanet_archive": "exoplanet_archive",
    "gaia_archive": "gaia_archive",
    "hip2_catalog": "hip2_catalog",
    "datalab": "datalab",
    "fink_lsst": "fink_lsst",
    "mast": "mast",
    "jpl_sbdb": "jpl_sbdb",
    "jpl_horizons": "jpl_horizons",
    "mpc": "mpc",
    "fink_sso": "fink_sso",
    "desi": "desi_dr1",
}

#: The generic position services queried for every cone.
CONE_SERVICES: list[str] = ["exoplanet_archive", "gaia_archive", "hip2_catalog", "datalab", "fink_lsst", "mast", "desi"]
#: The extra Solar System services added for an asteroid dossier.
SSO_SERVICES: list[str] = ["jpl_sbdb", "jpl_horizons", "mpc", "fink_sso"]

DESI_NOT_QUERIED_NOTE = (
    "not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here"
)

DEFAULT_RADIUS_ARCSEC = 20.0
MIN_RADIUS_ARCSEC = 1.0
MAX_RADIUS_ARCSEC = 300.0
GAIA_MAX_RADIUS_ARCSEC = 30.0
FINK_MIN_RADIUS_ARCSEC = 60.0
FINK_MAX_RADIUS_ARCSEC = 18000.0
DATALAB_ROW_CAP = 200

KNOWN_PROJECTS: list[str] = [
    "tess_exoplanets", "kepler_exoplanets", "jwst_followup", "rubin_asteroids",
    "legacysurvey_asteroids", "desi_spectra", "gaia_astrometry", "hipparcos_astrometry",
]


# =========================================================================== coordinate & radius helpers
def clamp_radius(arcsec: Any, *, default: float = DEFAULT_RADIUS_ARCSEC, lo: float = MIN_RADIUS_ARCSEC,
                 hi: float = MAX_RADIUS_ARCSEC) -> float:
    """Validate/clamp a cone radius in arcseconds to a sane range."""
    try:
        v = float(arcsec)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(v) or v <= 0:
        return float(default)
    return float(min(max(v, lo), hi))


def gaia_radius_arcsec(radius_arcsec: float) -> float:
    """Gaia cone radius: the user radius capped to 30 arcsec (keeps the TAP query small)."""
    return clamp_radius(min(float(radius_arcsec), GAIA_MAX_RADIUS_ARCSEC), lo=1.0, hi=GAIA_MAX_RADIUS_ARCSEC)


def fink_radius_arcsec(radius_arcsec: float) -> float:
    """Fink conesearch radius: about 60 arcsec, never below it, capped at the service maximum."""
    return float(min(max(float(radius_arcsec), FINK_MIN_RADIUS_ARCSEC), FINK_MAX_RADIUS_ARCSEC))


def sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> float | None:
    """Great-circle separation in arcseconds between two ICRS positions (degrees); None if unusable."""
    try:
        vals = [float(ra1), float(dec1), float(ra2), float(dec2)]
    except (TypeError, ValueError):
        return None
    if any(v is None or not math.isfinite(v) for v in vals):
        return None
    return float(angular_sep_arcsec(*vals))


def format_ra_hms(ra_deg: Any) -> str:
    """Format RA in degrees as ``HHhMMmSS.sss`` (sexagesimal hours)."""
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


def format_sexagesimal(ra_deg: Any, dec_deg: Any) -> str:
    """Colon-separated sexagesimal pair, e.g. ``14:29:18.40 -03:26:40.2``."""
    ra = format_ra_hms(ra_deg).replace("h", ":").replace("m", ":").replace("s", "")
    dec = format_dec_dms(dec_deg).replace("d", ":").replace("m", ":").replace("s", "")
    return f"{ra} {dec}"


def format_coords(ra_deg: Any, dec_deg: Any) -> str:
    """Readable coordinate string with sexagesimal and decimal degrees."""
    try:
        return f"{format_sexagesimal(ra_deg, dec_deg)} ({float(ra_deg):.6f}, {float(dec_deg):+.6f} deg)"
    except (TypeError, ValueError):
        return "n/a"


def format_sep(arcsec: Any) -> str:
    """Format an angular separation for tables."""
    if arcsec is None:
        return "n/a"
    try:
        v = float(arcsec)
    except (TypeError, ValueError):
        return "n/a"
    if not math.isfinite(v):
        return "n/a"
    return f"{v:.2f}"


def box_bounds(ra: float, dec: float, radius_arcsec: float) -> dict[str, Any]:
    """RA/Dec box that contains the cone, with a ``1/cos(dec)`` margin in RA.

    Returns ``ra_segments`` (one or two [lo, hi] ranges, split at RA = 0/360 when
    the box wraps) and ``ra_margin_deg``.  Dec is clamped to [-90, 90].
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
def nea_overview_url(pl_name: Any) -> str:
    return f"https://exoplanetarchive.ipac.caltech.edu/overview/{quote(str(pl_name), safe='')}"


def gaia_archive_url(source_id: Any = None) -> str:
    return "https://gea.esac.esa.int/archive/"


def vizier_hip_url(hip: Any = None) -> str:
    base = "https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2"
    if hip is None or str(hip).strip() == "":
        return base
    return f"{base}&HIP={quote(str(hip), safe='')}"


def legacysurvey_viewer_url(ra: Any, dec: Any, layer: str = "ls-dr10", zoom: int = 15) -> str:
    return f"https://www.legacysurvey.org/viewer?ra={float(ra):.7f}&dec={float(dec):.7f}&layer={quote(layer)}&zoom={int(zoom)}"


def fink_portal_url() -> str:
    return "https://lsst.fink-portal.org/"


def sbdb_url(name: Any) -> str:
    return f"https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr={quote(str(name), safe='')}"


def mpc_url(name: Any) -> str:
    return f"https://www.minorplanetcenter.net/db_search/show_object?object_id={quote(str(name), safe='')}"


def mast_portal_url() -> str:
    return "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html"


def horizons_url() -> str:
    return "https://ssd.jpl.nasa.gov/horizons/"


def desi_dr1_url() -> str:
    return "https://data.desi.lbl.gov/public/dr1/"


# =========================================================================== matching
def match_records(
    records: Sequence[dict[str, Any]] | None,
    ra: float,
    dec: float,
    *,
    id_field: str = "id",
    ra_field: str = "ra",
    dec_field: str = "dec",
    props_fields: Sequence[str] | None = None,
    name_field: str | None = None,
    radius_arcsec: float | None = None,
    link_fn: Callable[[dict[str, Any]], str | None] | None = None,
    max_matches: int = 10,
) -> list[dict[str, Any]]:
    """Compute separations for catalogue rows, filter by radius and sort nearest-first.

    Each returned match is ``{id, name, ra, dec, separation_arcsec, properties, link}``.
    ``props_fields=None`` means the row is already normalised and carries a
    ``properties`` dict.  Rows without usable RA/Dec are skipped.
    """
    out: list[dict[str, Any]] = []
    for rec in records or []:
        if not isinstance(rec, dict):
            continue
        r = rec.get(ra_field)
        d = rec.get(dec_field)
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
        name = rec.get(name_field) if name_field else None
        match = {
            "id": str(ident) if ident is not None else "",
            "name": str(name) if name is not None else (str(ident) if ident is not None else ""),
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


def normalise_fink_rows(rows: Sequence[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Normalise Fink JSON rows (keys may be prefixed ``r:``/``i:``) to ``{id, ra, dec, properties}``."""
    out: list[dict[str, Any]] = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue

        def pick(*names: str) -> Any:
            for n in names:
                if n in row and row[n] is not None:
                    return row[n]
            return None

        oid = pick("oid", "r:oid", "i:oid", "diaObjectId", "r:diaObjectId")
        ra = pick("r:ra", "i:ra", "ra")
        dec = pick("r:dec", "i:dec", "dec")
        props: dict[str, Any] = {}
        for src_key, label in (
            ("r:mag", "mag"), ("i:mag", "mag"), ("r:bands", "bands"), ("i:bands", "bands"),
            ("r:band", "band"), ("i:band", "band"),
            ("r:psfFlux", "psfFlux"), ("r:psfFluxErr", "psfFluxErr"),
            ("r:midpointMjdTai", "midpointMjdTai"),
            ("r:firstmjd", "firstmjd"), ("i:firstmjd", "firstmjd"),
            ("r:lastmjd", "lastmjd"), ("i:lastmjd", "lastmjd"),
            ("r:ndet", "ndet"), ("i:ndet", "ndet"),
            ("r:classification", "classification"), ("i:classification", "classification"),
            ("f:main_label_classifier", "classifier"), ("f:is_sso", "is_sso"),
            ("r:rate", "rate"), ("i:rate", "rate"),
            ("r:trend", "trend"), ("i:trend", "trend"),
            ("mag", "mag"), ("band", "band"), ("psfFlux", "psfFlux"), ("midpointMjdTai", "midpointMjdTai"),
        ):
            if src_key in row and row[src_key] is not None and label not in props:
                props[label] = row[src_key]
        out.append({
            "id": str(oid) if oid is not None else "",
            "ra": ra, "dec": dec, "properties": props,
        })
    return out


# =========================================================================== service / dossier assembly
def assemble_service(
    *,
    service: str,
    status: str,
    n_results: int = 0,
    matches: Sequence[dict[str, Any]] | None = None,
    radius_arcsec: float | None = None,
    link: str = "",
    query: str = "",
    notes: str = "",
    error: str | None = None,
    properties_line: str | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble the standard per-service dossier record.

    ``status`` is one of ``ok``, ``empty``, ``failed`` or ``not_queried``.
    ``n_results`` is the number of raw rows the archive returned;
    ``n_matches`` is the number of rows that fall inside the search radius.
    """
    matches = list(matches or [])
    nearest = matches[0] if matches else None
    label = SERVICE_LABELS.get(service, service)
    if status == "ok" and not matches and n_results == 0:
        status = "empty"
    out: dict[str, Any] = {
        "service": service,
        "label": label,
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
    }
    if extra:
        out.update(extra)
    return out


def empty_service(service: str, *, radius_arcsec: float | None = None, link: str = "", query: str = "",
                  notes: str = "", n_results: int = 0, properties_line: str | None = None,
                  extra: dict[str, Any] | None = None) -> dict[str, Any]:
    return assemble_service(service=service, status="empty", n_results=n_results, matches=[], radius_arcsec=radius_arcsec,
                            link=link, query=query, notes=notes, properties_line=properties_line, extra=extra)


def failed_service(service: str, *, error: str, radius_arcsec: float | None = None, link: str = "", query: str = "",
                   notes: str = "", extra: dict[str, Any] | None = None) -> dict[str, Any]:
    return assemble_service(service=service, status="failed", n_results=0, matches=[], radius_arcsec=radius_arcsec,
                            link=link, query=query, notes=notes or "query failed; see run log and evidence register",
                            error=error, extra=extra)


def not_queried_service(service: str, *, notes: str, link: str = "") -> dict[str, Any]:
    return assemble_service(service=service, status="not_queried", n_results=0, matches=[], link=link, notes=notes)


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
    name_field: str | None = None,
    base_link: str = "",
    link_fn: Callable[[dict[str, Any]], str | None] | None = None,
    query: str = "",
    notes: str = "",
    properties_line: str | None = None,
    extra: dict[str, Any] | None = None,
    max_matches: int = 10,
) -> dict[str, Any]:
    """Build a cone-search service record from raw archive rows."""
    rows = list(records or [])
    all_matches = match_records(rows, ra, dec, id_field=id_field, ra_field=ra_field, dec_field=dec_field,
                                props_fields=props_fields, name_field=name_field, radius_arcsec=radius_arcsec,
                                link_fn=link_fn, max_matches=None)
    nearest = all_matches[0] if all_matches else None
    link = (nearest or {}).get("link") or base_link
    svc = assemble_service(service=service, status="ok" if all_matches else "empty", n_results=len(rows),
                           matches=all_matches[:max_matches], radius_arcsec=radius_arcsec, link=link, query=query,
                           notes=notes, properties_line=properties_line, extra=extra)
    svc["n_matches"] = len(all_matches)
    return svc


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
        if isinstance(v, float):
            bits.append(f"{k}={fmt_num(v, 4)}")
        else:
            bits.append(f"{k}={v}")
        if len(bits) >= 5:
            break
    return "; ".join(bits)


def assemble_dossier(
    target: dict[str, Any],
    services: Sequence[dict[str, Any]],
    *,
    evidence_ids: Sequence[str] | None = None,
    notes: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Assemble one object dossier from its target description and service records."""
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
    return {
        "target": dict(target),
        "services": ordered,
        "counts": {
            "ok": int(counts.get("ok", 0)),
            "empty": int(counts.get("empty", 0)),
            "failed": int(counts.get("failed", 0)),
            "not_queried": int(counts.get("not_queried", 0)),
            "total": len(ordered),
        },
        "nearest_matches": [
            {"service": s["service"], "id": s["nearest"]["id"], "name": s["nearest"].get("name"),
             "separation_arcsec": s["nearest"].get("separation_arcsec")}
            for s in ordered if s.get("nearest")
        ],
        "evidence_ids": ev_ids,
        "notes": list(notes or []),
    }


def cross_archive_notes(dossier: dict[str, Any]) -> list[str]:
    """Factual cross-archive comparison bullets for one dossier (pure).

    Notes only restate what the service records contain: nearest counterparts and
    separations, whether independent archives agree on the same position, which
    services were empty/failed/not queried, and the chance-alignment caveat.
    """
    svc = {s.get("service"): s for s in dossier.get("services", [])}
    target = dossier.get("target", {})
    notes: list[str] = []
    is_ast = target.get("kind") == "asteroid"

    pos = [(s.get("service"), s) for s in dossier.get("services", [])
           if s.get("status") == "ok" and s.get("nearest") and s["nearest"].get("separation_arcsec") is not None
           and s.get("service") not in ("mast", "jpl_horizons")]  # MAST = observations; Horizons = the reference ephemeris itself
    if pos:
        parts = [f"{s['label'].split(' (')[0]} → {s['nearest'].get('name') or s['nearest'].get('id')} at {s['nearest']['separation_arcsec']:.2f}\""
                 for _, s in pos]
        notes.append("Positional counterparts (nearest per archive): " + "; ".join(parts) + ".")
    mast = (svc.get("mast") or {}).get("mast")  # service record -> MAST summary
    if isinstance(mast, dict) and mast.get("n_observations"):
        top = ", ".join(f"{c} {n}" for c, n in mast.get("by_collection", [])[:6])
        notes.append(
            f"MAST CAOM lists {mast['n_observations']} observation(s) whose footprint overlaps the cone ({top}). These are archival "
            "observations of the field or target, not positional counterparts; wide-field images (TESS FFIs, PS1 skycells, ...) can have "
            "field centres far from the cone centre."
        )

    nea, gaia, ls, sbdb = svc.get("exoplanet_archive"), svc.get("gaia_archive"), svc.get("datalab"), svc.get("jpl_sbdb")
    if not is_ast:
        if nea and nea.get("status") == "ok" and nea.get("nearest"):
            p = nea["nearest"]
            host = (p.get("properties") or {}).get("hostname")
            txt = (f"The Exoplanet Archive places {p['id']} around {host} at the host position "
                   f"({p['separation_arcsec']:.3f}\" from the cone centre).")
            if gaia and gaia.get("status") == "ok" and gaia.get("nearest"):
                g = gaia["nearest"]
                sep_ng = sep_arcsec(p["ra"], p["dec"], g["ra"], g["dec"])
                if sep_ng is not None:
                    verdict = "consistent with being the same host star" if sep_ng < 1.0 else "check whether this is the same star"
                    txt += (f" The nearest Gaia DR3 source (source_id {g['id']}, G = {fmt_num((g.get('properties') or {}).get('phot_g_mean_mag'))} mag, "
                            f"RUWE = {fmt_num((g.get('properties') or {}).get('ruwe'))}) lies {sep_ng:.3f}\" from that archive position — {verdict}.")
            notes.append(txt)
        if gaia and gaia.get("status") == "ok" and gaia.get("nearest") and ls and ls.get("status") == "ok" and ls.get("nearest"):
            g, l = gaia["nearest"], ls["nearest"]
            sep_gl = sep_arcsec(g["ra"], g["dec"], l["ra"], l["dec"])
            if sep_gl is not None:
                notes.append(
                    f"Gaia DR3 and Legacy Survey DR10 agree on the nearest optical source to {sep_gl:.2f}\" (Gaia G = "
                    f"{fmt_num((g.get('properties') or {}).get('phot_g_mean_mag'))} mag, Tractor r = {fmt_num((l.get('properties') or {}).get('mag_r'))} mag, "
                    f"type {(l.get('properties') or {}).get('type')}); the Tractor source is {l['separation_arcsec']:.2f}\" from the cone centre."
                )
    else:
        if target.get("epoch"):
            notes.append(
                f"The cone centre is the Horizons-predicted position at {target['epoch']}. Gaia/Legacy Survey stars and MAST observations in the "
                "cone are field context at that epoch; they are not counterparts of the moving asteroid."
            )
        if sbdb and sbdb.get("status") == "ok" and sbdb.get("nearest"):
            p = sbdb["nearest"].get("properties") or {}
            notes.append(
                f"SBDB identifies the object as {sbdb['nearest'].get('name')} ({p.get('orbit_class')}-class, NEO = {p.get('neo')}, PHA = {p.get('pha')}, "
                f"H = {p.get('H')}, diameter = {p.get('diameter_km')} km). SBDB, Horizons, MPC and Fink SSO describe the asteroid itself; the generic cone services are field context."
            )
        fsso = svc.get("fink_sso")
        if fsso and fsso.get("status") == "empty":
            notes.append(
                "Fink SSO returned no Rubin/LSST detections for this object, so no observed-minus-computed (O-C) position residual can be formed from "
                "Rubin data in this run. Fink's resolver also rejected the bare number designation (see the Fink SSO step and evidence); a name fallback was tried."
            )
        elif fsso and fsso.get("status") == "ok":
            notes.append("Fink SSO returned Rubin detections of this object; comparing them with the Horizons ephemeris yields O-C residuals (left to the rubin_asteroids pipeline).")

    empt = [s["label"] for s in dossier.get("services", []) if s.get("status") == "empty"]
    if empt:
        notes.append("Empty responses (HTTP 200, zero rows) are recorded honestly: " + ", ".join(empt) + ". An empty result reflects catalogue limits (Hipparcos magnitude limit, Legacy Survey footprint, Fink alert coverage) rather than a failed query.")
    fail = [f"{s['label']} ({str(s.get('error'))[:100]})" for s in dossier.get("services", []) if s.get("status") == "failed"]
    if fail:
        notes.append("Failed queries (recorded as evidence; the dossier continues without them): " + "; ".join(fail) + ".")
    nq = [s["label"] for s in dossier.get("services", []) if s.get("status") == "not_queried"]
    if nq:
        notes.append("Not queried: " + ", ".join(nq) + " — " + DESI_NOT_QUERIED_NOTE + ".")
    notes.append("Agreement in position is not proof of physical association: judge each separation against the astrometric uncertainties and the local source density, and remember that archive values change over time.")
    return notes


def dossier_table_markdown(dossier: dict[str, Any]) -> str:
    """One Markdown table row per service: status, counts, nearest match, separation, properties, link."""
    rows: list[list[Any]] = []
    for s in dossier.get("services", []):
        nearest = s.get("nearest") or {}
        if nearest:
            nm = f"{nearest.get('name') or nearest.get('id') or 'n/a'}"
            if nearest.get("ra") is not None and nearest.get("dec") is not None:
                nm += f" ({float(nearest['ra']):.6f}, {float(nearest['dec']):+.6f})"
        else:
            nm = "—"
        sep = format_sep(nearest.get("separation_arcsec")) if nearest else "—"
        n = f"{s.get('n_matches', 0)} / {s.get('n_results', 0)}"
        status = s.get("status", "unknown")
        if status == "failed" and s.get("error"):
            props = f"ERROR: {str(s['error'])[:110]}"
        elif status == "not_queried":
            props = s.get("notes", "")[:110]
        else:
            props = service_property_line(s)
        link = s.get("link") or ""
        link_md = f"[open]({link})" if link else "—"
        rows.append([s.get("label", s.get("service")), status, n, nm, sep, props, link_md])
    # generous max_col so that the "Link" column (a markdown link) is never truncated
    return md_table(["Service", "Status", "Matches / rows", "Nearest match (RA, Dec deg)", "Sep (arcsec)",
                     "Key properties", "Link"], rows, max_col=600)


# =========================================================================== archive-specific parsers / summaries
def parse_mast_cone(payload: Any) -> tuple[list[dict[str, Any]], list[str]]:
    """Extract (records, field names) from a MAST Mast.Caom.Cone JSON payload."""
    if not isinstance(payload, dict):
        return [], []
    fields = [f.get("name") for f in payload.get("fields", []) if isinstance(f, dict) and f.get("name")]
    data = payload.get("data")
    if isinstance(data, dict):  # some MAST responses key rows by field name
        data = [data]
    rows = [r for r in (data or []) if isinstance(r, dict)]
    return rows, fields


def summarise_mast(records: Sequence[dict[str, Any]] | None, ra: float, dec: float) -> dict[str, Any]:
    """Summarise MAST CAOM cone rows: counts by obs_collection, nearest observations, examples."""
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
            "t_exptime": r.get("t_exptime"),
            "dataproduct_type": r.get("dataproduct_type"),
            "t_min": r.get("t_min"),
            "t_max": r.get("t_max"),
            "dataURL": r.get("dataURL"),
            "s_ra": r.get("s_ra"),
            "s_dec": r.get("s_dec"),
            "separation_arcsec": round(sep, 3) if sep is not None else None,
        })
    enriched.sort(key=lambda x: (x["separation_arcsec"] is None, x["separation_arcsec"] or 1e9, x["obs_id"]))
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


def parse_sbdb_summary(payload: dict[str, Any] | None) -> dict[str, Any]:
    """Flatten the parts of an SBDB lookup payload used in a dossier."""
    payload = payload or {}
    obj = payload.get("object") or {}
    orbit = payload.get("orbit") or {}
    elements = {str(e.get("name")): e.get("value") for e in orbit.get("elements", []) if isinstance(e, dict)}
    physical: dict[str, Any] = {}
    for p in payload.get("phys_par", []) or []:
        if isinstance(p, dict) and p.get("name"):
            physical[str(p["name"])] = p.get("value")
    return {
        "designation": obj.get("des"),
        "shortname": obj.get("shortname"),
        "fullname": obj.get("fullname"),
        "kind": obj.get("kind"),
        "orbit_class": (obj.get("orbit_class") or {}).get("name"),
        "orbit_class_code": (obj.get("orbit_class") or {}).get("code"),
        "neo": obj.get("neo"),
        "pha": obj.get("pha"),
        "orbit_id": obj.get("orbit_id"),
        "epoch_jd": orbit.get("epoch"),
        "elements": elements,
        "physical": physical,
    }


def parse_mpc_summary(lines: Sequence[str] | None) -> dict[str, Any]:
    """Summarise MPC OBS80 lines without echoing the full observation list."""
    clean = [str(x) for x in (lines or []) if str(x).strip()]
    n = len(clean)

    def _date(line: str) -> str | None:
        # OBS80: columns 16-32 (0-based 15:32) hold 'YYYY MM DD.ddddd' (or older 2-digit years).
        frag = line[15:32].strip() if len(line) >= 32 else ""
        return frag or None

    def _obs_code(line: str) -> str | None:
        code = line[77:80].strip() if len(line) >= 80 else ""
        return code or None

    first = clean[0] if clean else ""
    last = clean[-1] if clean else ""
    return {
        "n_observations": n,
        "first_date": _date(first) if clean else None,
        "last_date": _date(last) if clean else None,
        "first_observatory": _obs_code(first) if clean else None,
        "last_observatory": _obs_code(last) if clean else None,
        "first_line": first[:90] or None,
        "last_line": last[:90] or None,
        "excerpt_lines": clean[:2] + (clean[-2:] if n > 2 else []),
    }


def horizons_position_deg(rec: dict[str, Any] | None) -> tuple[float | None, float | None]:
    """Parse a Horizons observer-table row's R.A._(ICRF) / DEC__(ICRF) strings into degrees."""
    if not isinstance(rec, dict):
        return None, None
    ra_s = rec.get("R.A._(ICRF)") or rec.get("R.A._(ICRF)__") or rec.get("R.A._(Apparent)")
    dec_s = rec.get("DEC__(ICRF)") or rec.get("DEC__(ICRF)__") or rec.get("DEC__(Apparent)")
    if not ra_s or not dec_s:
        return None, None
    try:
        # Horizons prints RA in sexagesimal *hours* (HH MM SS.ss) and Dec in degrees (sDD MM SS.ss)
        ra = (sexagesimal_to_deg(str(ra_s)) * 15.0) % 360.0
        dec = sexagesimal_to_deg(str(dec_s))
    except Exception:
        return None, None
    return float(ra), float(dec)


def normalise_horizons_rows(rows: Sequence[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Turn Horizons CSV rows into ``{id, ra, dec, properties}`` records with RA/Dec in degrees."""
    out: list[dict[str, Any]] = []
    for rec in rows or []:
        if not isinstance(rec, dict):
            continue
        ra, dec = horizons_position_deg(rec)
        if ra is None or dec is None:
            continue
        when = rec.get("Date__(UT)__HR:MN") or rec.get("Date__(TDB)__HR:MN") or ""
        props = {
            "date_ut": when,
            "delta_au": _to_float(rec.get("delta")),
            "deldot_km_s": _to_float(rec.get("deldot")),
            "sto_angle_deg": _to_float(rec.get("S-T-O")),
            "ra_hms": rec.get("R.A._(ICRF)"),
            "dec_dms": rec.get("DEC__(ICRF)"),
        }
        out.append({"id": str(when), "ra": ra, "dec": dec, "properties": props})
    return out


def _to_float(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def summarise_fink_sso(rows: Sequence[dict[str, Any]] | None) -> dict[str, Any]:
    """Summarise Fink SSO detection rows (count, epoch range, bands)."""
    clean = [r for r in (rows or []) if isinstance(r, dict)]
    mjds: list[float] = []
    bands: set[str] = set()
    for r in clean:
        for k in ("r:midpointMjdTai", "i:midpointMjdTai", "midpointMjdTai"):
            v = _to_float(r.get(k))
            if v is not None:
                mjds.append(v)
                break
        for k in ("r:band", "i:band", "band"):
            if r.get(k):
                bands.add(str(r[k]))
    return {
        "n_detections": len(clean),
        "mjd_min": min(mjds) if mjds else None,
        "mjd_max": max(mjds) if mjds else None,
        "bands": sorted(bands),
    }


# =========================================================================== master candidate ledger
def _num(v: Any) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(float(v)) else None
    return None


def _short_str(v: Any, limit: int = 160) -> str:
    if v is None:
        return ""
    if isinstance(v, (dict, list, tuple)):
        s = json.dumps(v, ensure_ascii=False, default=str)
    else:
        s = str(v)
    s = " ".join(s.split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


_NUMERIC_TEXT = re.compile(r"^[\s+\-]?\d[\d.,eE+\-\s]*$")


_NAME_KEYS = (
    "name", "pl_name", "kepler_name", "kepoi_name", "sso_name", "shortname", "fullname", "designation",
    "object", "target", "candidate", "planet", "host", "hostname", "role", "id", "title",
)


def _has_dict_item(seq: Any) -> bool:
    return isinstance(seq, (list, tuple)) and any(isinstance(x, dict) for x in seq)


def extract_object_names(results: dict[str, Any]) -> list[str]:
    """Pull human-readable object/candidate names out of an arbitrary results.json.

    Handles a target string, a target dict (planet/host/name/...), a list of
    target dicts, and dict-of-dict containers (e.g. DESI targets keyed by role).
    Pure numeric strings (designations such as "144.01") are skipped.
    """
    names: list[str] = []

    def add(v: Any, depth: int = 0) -> None:
        if depth > 4:
            return
        if isinstance(v, str):
            s = v.strip()
            if not s or _NUMERIC_TEXT.match(s) or s in names:
                return
            names.append(s)
        elif isinstance(v, (list, tuple)):
            for x in v:
                add(x, depth + 1)
        elif isinstance(v, dict):
            before = len(names)
            for k in _NAME_KEYS:
                if k in v and v[k] is not None:
                    add(v[k], depth + 1)
            if len(names) == before and v:
                # container keyed by role/name: descend only into nested dicts or lists of dicts
                for x in v.values():
                    if isinstance(x, dict) or _has_dict_item(x):
                        add(x, depth + 1)

    for key in ("target", "targets", "object", "objects", "candidate", "candidates", "planet", "planets",
                "asteroid", "asteroids", "source", "sources", "star", "flagged_hosts", "hosts", "sample_hosts",
                "target_name", "object_name", "candidate_name", "name"):
        if key in results:
            add(results[key])
    # de-duplicate case-insensitively while keeping order
    seen: set[str] = set()
    out: list[str] = []
    for n in names:
        k = n.lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(n)
    return out[:8]


#: canonical metric -> ordered regexes matched against dict keys (searched breadth-first, depth <= 4).
#: Metric names are unit-neutral (the JSON path is always reported so the unit can be checked);
#: e.g. "depth" may be ppm, percent or a fractional BLS depth depending on the project.
METRIC_PATTERNS: list[tuple[str, list[str]]] = [
    ("period", [r"^period$", r"^period_days$", r"^period_d$", r"^pl_orbper$", r"^koi_period$", r"^best_period(_d|_days)?$",
                r"^orbital_period(_d|_days)?$", r"^bls_period(_d|_days)?$"]),
    ("depth", [r"^depth_ppm$", r"^depth_direct_ppm$", r"^bls_depth_ppm$", r"^koi_depth$", r"^pl_trandep$", r"^depth$"]),
    ("snr", [r"^snr_depth$", r"^depth_snr$", r"^bls_snr$", r"^snr$", r"^koi_model_snr$", r"^model_snr$", r"^depth_snr_direct$"]),
    ("chi2", [r"^chi2$", r"^chi2red$", r"^reduced_chi2$", r"^chi2_reduced$", r"^chi2_red$"]),
    ("residuals", [r"^residual_rms.*$", r"^rms_residual.*$", r"^residuals?_rms$", r"^oc_rms.*$", r"^residual.*$",
                   r"^max_residual.*$", r"^median_residual.*$", r"^mean_residual.*$", r"^rms_.*$", r"^rms$"]),
    ("ruwe", [r"^ruwe$", r"^ruwe_max$", r"^max_ruwe$", r"^median_ruwe$"]),
    ("n_flagged", [r"^n_ruwe_flagged$", r"^n_flagged$", r"^n_screening_flagged$", r"^n_high_ruwe$", r"^n_strong$", r"^ruwe_flag$"]),
    ("n_targets", [r"^n_targets$", r"^n_target$", r"^n_targets_completed$", r"^n_targets_selected$", r"^n_objects$",
                   r"^n_asteroids$", r"^n_candidates$", r"^n_sources$", r"^n_stars$"]),
    ("n_detections", [r"^n_detections_total$", r"^n_detections$"]),
    ("n_hosts", [r"^n_hosts_sample$", r"^n_hosts_requested$", r"^n_hosts$"]),
    ("redshift", [r"^redshift$", r"^best_z$", r"^z$", r"^z_best$"]),
    ("parallax_mas", [r"^parallax$", r"^parallax_mas$"]),
    ("duration", [r"^duration_days$", r"^duration$", r"^pl_trandur$", r"^pl_trandurh$", r"^duration_h$"]),
    ("mass", [r"^pl_bmasse$", r"^planet_mass.*$", r"^mass.*$"]),
    ("radius", [r"^pl_rade$", r"^planet_radius.*$", r"^radius.*$"]),
]

_MAX_METRICS = 10


def extract_metrics(results: dict[str, Any], *, max_depth: int = 4) -> list[dict[str, Any]]:
    """Breadth-first search for selected numeric metrics anywhere in a results dict.

    Returns ``[{metric, value, path}]`` for up to 10 canonical metrics.  Lists are
    not descended into, so per-target arrays do not leak arbitrary first-element values.
    """
    flat: list[tuple[str, Any]] = []  # (dotted path, key)
    frontier: list[tuple[str, Any, int]] = [("", results, 0)]
    while frontier:
        prefix, node, depth = frontier.pop(0)
        if not isinstance(node, dict) or depth > max_depth:
            continue
        for k, v in node.items():
            path = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                frontier.append((path, v, depth + 1))
            else:
                flat.append((path, str(k)))
    out: list[dict[str, Any]] = []
    used_paths: set[str] = set()
    for metric, patterns in METRIC_PATTERNS:
        found = None
        # patterns are tried in priority order; within a pattern the first breadth-first match wins
        for pat in patterns:
            for path, key in flat:
                if path in used_paths:
                    continue
                if not re.match(pat, key.lower()):
                    continue
                node: Any = results
                ok = True
                for part in path.split("."):
                    if isinstance(node, dict) and part in node:
                        node = node[part]
                    else:
                        ok = False
                        break
                val = _num(node)
                if not ok or val is None:
                    continue
                found = {"metric": metric, "value": val, "path": path}
                break
            if found:
                break
        if found:
            used_paths.add(found["path"])
            out.append(found)
        if len(out) >= _MAX_METRICS:
            break
    return out


def extract_checks(results: dict[str, Any]) -> list[dict[str, str]]:
    """Normalise a project's ``checks`` into ``[{check, value, verdict}]``."""
    raw = results.get("checks")
    out: list[dict[str, str]] = []

    def add(item: Any, fallback_name: str = "") -> None:
        if isinstance(item, dict):
            check = item.get("check") or item.get("name") or item.get("test") or fallback_name
            value = item.get("value") if "value" in item else item.get("measured", item.get("result", ""))
            verdict = item.get("verdict") if "verdict" in item else item.get("status", item.get("pass", ""))
            out.append({"check": _short_str(check, 90), "value": _short_str(value, 140), "verdict": _short_str(verdict, 90)})
        elif isinstance(item, (list, tuple)):
            vals = [_short_str(x, 140) for x in item]
            out.append({"check": vals[0] if vals else fallback_name, "value": vals[1] if len(vals) > 1 else "",
                        "verdict": vals[2] if len(vals) > 2 else ""})
        elif item is not None:
            out.append({"check": _short_str(item, 90), "value": "", "verdict": ""})

    if isinstance(raw, list):
        for item in raw:
            add(item)
    elif isinstance(raw, dict):
        for k, v in raw.items():
            add(v, fallback_name=str(k))
    return out


def count_evidence(run_dir: str | Path | None, results: dict[str, Any] | None = None) -> int:
    """Evidence count for a run: evidence_ids list, else evidence_count, else evidence.json 'count'."""
    results = results or {}
    ev = results.get("evidence_ids")
    if isinstance(ev, list) and ev:
        return len(ev)
    ec = results.get("evidence_count")
    if isinstance(ec, int) and not isinstance(ec, bool):
        return ec
    if run_dir is not None:
        p = Path(run_dir) / "evidence.json"
        if p.is_file():
            try:
                payload = json.loads(p.read_text(encoding="utf-8"))
                c = payload.get("count")
                if isinstance(c, int) and not isinstance(c, bool):
                    return c
                if isinstance(payload.get("records"), list):
                    return len(payload["records"])
            except Exception:
                pass
    return 0


def _nested_scalars(node: Any, names: tuple[str, ...], max_depth: int = 2) -> list[tuple[str, Any]]:
    """All scalar values stored under one of *names* in nested dicts, breadth-first, depth-limited.

    Returns ``[(dotted_path, value), ...]``.  Lists are not descended into.
    """
    out: list[tuple[str, Any]] = []
    frontier: list[tuple[str, Any, int]] = [("", node, 0)]
    while frontier:
        prefix, n, depth = frontier.pop(0)
        if not isinstance(n, dict) or depth > max_depth:
            continue
        for k, v in n.items():
            p = f"{prefix}.{k}" if prefix else str(k)
            if str(k).lower() in names and isinstance(v, (str, int, float)) and not isinstance(v, bool):
                out.append((p, v))
            elif isinstance(v, dict):
                frontier.append((p, v, depth + 1))
    return out


def extract_ledger_entry(project: str, run_id: str, results: dict[str, Any] | None, *,
                         evidence_count: int | None = None) -> dict[str, Any]:
    """Generic extraction of one project's latest results.json into a ledger entry."""
    results = results if isinstance(results, dict) else {}
    verdict_raw = results.get("verdict")
    if verdict_raw is None:
        # no top-level verdict: combine unique nested verdicts with the path they came from
        nested = _nested_scalars(results, ("verdict",), max_depth=2)
        seen_vals: list[str] = []
        bits: list[str] = []
        for path, val in nested:
            sval = _short_str(val, 70)
            if sval in seen_vals:
                continue
            seen_vals.append(sval)
            bits.append(f"{sval} ({path})")
            if len(bits) >= 3:
                break
        verdict_raw = "; ".join(bits) if bits else results.get("status", results.get("result", "n/a"))
    verdict = _short_str(verdict_raw, 120) if not isinstance(verdict_raw, (int, float)) else fmt_num(verdict_raw)
    if not verdict:
        verdict = "n/a"
    base = f"runs/{project}/{run_id}"
    ev = evidence_count if evidence_count is not None else count_evidence(None, results)
    target_raw = results.get("target", results.get("targets", results.get("object", results.get("objects"))))
    return {
        "project": project,
        "run_id": run_id,
        "verdict": verdict,
        "objects": extract_object_names(results),
        "target": _short_str(target_raw, 240) if target_raw is not None else "",
        "metrics": extract_metrics(results),
        "checks": extract_checks(results),
        "n_checks": len(extract_checks(results)),
        "evidence_count": int(ev),
        "links": {
            "report": f"{base}/report.md",
            "evidence": f"{base}/evidence.md",
            "log": f"{base}/log.md",
            "results": f"{base}/results.json",
        },
        "run_dir": base,
        "title": _short_str(results.get("title", ""), 140),
    }


def scan_run_results(runs_dir: str | Path, *, exclude: Iterable[str] = ("crossmatch_hub", "smoke")) -> list[dict[str, Any]]:
    """Find the latest readable ``results.json`` per project under ``runs/<project>/<run_id>/``.

    Run directories are ordered by name (UTC timestamps sort lexicographically);
    if the newest results.json is unreadable the previous readable run is used
    and a note is recorded.  ``crossmatch_hub`` is always excluded from its own ledger.
    """
    runs_dir = Path(runs_dir)
    excluded = set(exclude) | {"crossmatch_hub"}
    found: list[dict[str, Any]] = []
    if not runs_dir.is_dir():
        return found
    for proj_dir in sorted(p for p in runs_dir.iterdir() if p.is_dir()):
        project = proj_dir.name
        if project in excluded or project.startswith(".") or project.startswith("_"):
            continue
        run_dirs = sorted((d for d in proj_dir.iterdir() if d.is_dir() and (d / "results.json").is_file()),
                          key=lambda d: d.name, reverse=True)
        if not run_dirs:
            continue
        chosen: dict[str, Any] | None = None
        skipped: list[str] = []
        for rd in run_dirs:
            try:
                payload = json.loads((rd / "results.json").read_text(encoding="utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("results.json is not a JSON object")
            except Exception as exc:  # noqa: BLE001
                skipped.append(f"{rd.name}: {exc}")
                continue
            chosen = {"project": project, "run_id": rd.name, "run_dir": rd, "results": payload,
                      "evidence_count": count_evidence(rd, payload), "skipped_runs": skipped}
            break
        if chosen is not None:
            found.append(chosen)
    found.sort(key=lambda x: x["project"])
    return found


def discover_projects(projects_dir: str | Path | None = None, runs_dir: str | Path | None = None) -> list[str]:
    """Project names known to the workspace (projects/*/run.py) plus any project with runs."""
    names: set[str] = set(KNOWN_PROJECTS)
    if projects_dir is not None and Path(projects_dir).is_dir():
        for d in Path(projects_dir).iterdir():
            if d.is_dir() and (d / "run.py").is_file():
                names.add(d.name)
    if runs_dir is not None and Path(runs_dir).is_dir():
        for d in Path(runs_dir).iterdir():
            if d.is_dir():
                names.add(d.name)
    names.discard("crossmatch_hub")
    names.discard("smoke")
    names = {n for n in names if not n.startswith(".") and not n.startswith("_")}
    order = {p: i for i, p in enumerate(KNOWN_PROJECTS)}
    return sorted(names, key=lambda n: (order.get(n, 99), n))


def build_ledger(entries: Sequence[dict[str, Any]], *, expected_projects: Sequence[str] = (),
                 generated_at: str | None = None, skipped_runs: dict[str, list[str]] | None = None) -> dict[str, Any]:
    """Assemble the master ledger from per-project entries and list projects without results."""
    ents = sorted((dict(e) for e in entries), key=lambda e: e.get("project", ""))
    have = {e["project"] for e in ents}
    # the hub never appears in its own ledger, so it is never "missing" either
    missing = [p for p in expected_projects if p not in have and p not in ("crossmatch_hub", "smoke")]
    return {
        "generated_at_utc": generated_at,
        "n_projects_with_results": len(ents),
        "projects": ents,
        "projects_without_results": missing,
        "skipped_runs": dict(skipped_runs or {}),
        "excluded": ["crossmatch_hub"],
    }


def render_ledger_markdown(ledger: dict[str, Any], *, link_prefix: str = "../") -> str:
    """Render the master candidate ledger as Markdown.

    ``link_prefix`` turns the canonical ``runs/<project>/<run>/...`` paths into
    working relative links from wherever the ledger is written (``../`` from
    ``reports/``, ``../../`` from inside a run directory).
    """
    def href(path: str) -> str:
        return f"{link_prefix}{path}" if link_prefix else path

    entries = ledger.get("projects", [])
    lines: list[str] = [
        "# AstroScout master candidate ledger",
        "",
        f"*Generated (UTC): {ledger.get('generated_at_utc') or 'n/a'}* · "
        f"{len(entries)} project(s) with results · {len(ledger.get('projects_without_results', []))} project(s) without results yet",
        "",
        "This ledger is assembled automatically by `projects/crossmatch_hub` from the **latest** "
        "`runs/<project>/<run_id>/results.json` of every other AstroScout project. Values are copied from each "
        "project's own results file; verdict labels are project-specific and are **not** endorsements or discovery "
        "claims. `crossmatch_hub`'s own runs are excluded. Run directories are ordered by name (UTC timestamps), so "
        "the latest run per project wins.",
        "",
        "## Summary table",
        "",
    ]
    rows: list[list[Any]] = []
    for e in entries:
        objs = ", ".join(e.get("objects") or []) or "—"
        mets = "; ".join(f"{m['metric']}={fmt_num(m['value'], 4)}" for m in e.get("metrics", [])) or "—"
        links = e.get("links", {})
        link_cell = " · ".join(f"[{k}]({href(links[k])})" for k in ("report", "evidence", "log") if k in links)
        rows.append([f"`{e['project']}`", e.get("run_id", ""), e.get("verdict", "n/a"), objs, mets,
                     e.get("evidence_count", 0), link_cell])
    if rows:
        lines.append(md_table(["Project", "Latest run (UTC)", "Verdict", "Object(s) / candidate(s)", "Key metrics",
                               "Evidence items", "Run links"], rows, max_col=600))
    else:
        lines.append("_No project results found yet._")
    lines.append("")

    if ledger.get("projects_without_results"):
        lines += ["### Projects with no results yet", ""]
        lines += [f"- `{p}` — no readable `runs/{p}/*/results.json` at ledger build time" for p in ledger["projects_without_results"]]
        lines.append("")

    if ledger.get("skipped_runs"):
        lines += ["### Runs skipped (unreadable results.json)", ""]
        for proj, notes in ledger["skipped_runs"].items():
            for n in notes:
                lines.append(f"- `{proj}` — {n}")
        lines.append("")

    lines += ["## Per-project details", ""]
    for e in entries:
        links = e.get("links", {})
        lines.append(f"### `{e['project']}` — latest run `{e.get('run_id', '')}`")
        lines.append("")
        lines.append(f"- **Verdict:** `{e.get('verdict', 'n/a')}`")
        if e.get("title"):
            lines.append(f"- **Title:** {e['title']}")
        lines.append(f"- **Object(s) / candidate(s):** {', '.join(e.get('objects') or []) or '—'}")
        if e.get("target"):
            lines.append(f"- **Target record:** `{e['target']}`")
        lines.append(f"- **Evidence items:** {e.get('evidence_count', 0)}")
        lines.append("- **Run links:** " + " · ".join(f"[{k}]({href(v)})" for k, v in links.items()))
        if e.get("metrics"):
            lines.append("- **Key metrics:** " + "; ".join(
                f"{m['metric']} = {fmt_num(m['value'], 5)} (`{m['path']}`)" for m in e["metrics"]))
        else:
            lines.append("- **Key metrics:** none of the selected numeric fields were found in `results.json`")
        lines.append("")
        checks = e.get("checks") or []
        if checks:
            lines.append(md_table(["Check", "Value", "Verdict"],
                                  [[c.get("check", ""), c.get("value", ""), c.get("verdict", "")] for c in checks]))
            lines.append("")
    if not entries:
        lines.append("_No project details to show yet._")
        lines.append("")
    lines += [
        "## How this ledger is built",
        "",
        "- Scans `runs/*/*/results.json`, excludes `crossmatch_hub` and non-project directories (e.g. `smoke`), and keeps the "
        "lexicographically latest run directory per project.",
        "- Extracts the verdict, object/candidate names, up to 10 selected numeric metrics (searched breadth-first through "
        "nested dicts), normalised `checks`, and the evidence count (`evidence_ids` length, else `evidence_count`, else "
        "`evidence.json`).",
        "- Missing or differently named fields are simply omitted — the extractor is defensive so new projects can join the "
        "ledger without changing the hub.",
        "- Each entry links to that project's `report.md`, `evidence.md`, `log.md` and `results.json` so the underlying "
        "evidence can be audited directly.",
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"
