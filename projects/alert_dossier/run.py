#!/usr/bin/env python
"""Alert-to-dossier service for the Rubin era (AstroScout project ``alert_dossier``).

Given a Rubin/LSST alert (default demo: a real recent alert fetched from the
public Fink/LSST API) or an arbitrary sky position, build an evidence-backed
dossier: alert metadata, time normalisation (MJD TAI -> UTC/TDB), Gaia DR3
neighbours, Legacy Survey DR10 Tractor sources, a known-exoplanet-host check
and MAST observation coverage.  Every external query is logged, cached, hashed
and cited as evidence; empty catalogue results are recorded in the
negative-evidence registry.

Usage:
    python run.py                                   # demo: recent Fink/LSST alert -> dossier
    python run.py --offline                         # reuse cached HTTP responses
    python run.py --ra 137.3145 --dec 1.2995        # position-only dossier
    python run.py --alert-json saved_alert.json     # dossier from a saved alert JSON
    python run.py --tag early_snia_candidate        # choose another Fink tag
    python run.py --radius 20                       # cone radius in arcsec (default 15)
    python run.py --serve 8765                      # local HTTP API: GET /health, GET /dossier?ra=&dec=&radius=
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import math
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, NegativeStore, ReportBuilder, RunLogger, explain, fmt_num, md_table,
    new_run_dir, new_run_id, slugify, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "alert_dossier"
API_VERSION = "1.0"

DEFAULT_TAG = "extragalactic_new_candidate"
#: Tried in order only when the user did not pass --tag and the default tag returns no usable alert.
FALLBACK_TAGS = ("extragalactic_new_candidate", "extragalactic_lt20mag_candidate", "early_snia_candidate")

# --------------------------------------------------------------------------- astronomer-facing text per service
SERVICE_ACTION: dict[str, str] = {
    "gaia_archive": "cone search for Gaia DR3 sources (nearest optical counterpart, astrometry and RUWE)",
    "datalab": "RA/Dec box + angular-separation search for Legacy Survey DR10 Tractor sources",
    "exoplanet_archive": "cone search for known confirmed exoplanet hosts (pscomppars)",
    "mast": "CAOM cone search for archival observation coverage",
}

SERVICE_WHY: dict[str, str] = {
    "gaia_archive": (
        "Gaia DR3 is the most precise wide-field optical astrometric catalogue. Matching the alert position to the nearest "
        "Gaia source identifies a possible stellar counterpart and gives its parallax, proper motion, colour and RUWE - a "
        "RUWE above 1.4 would flag a poor single-star solution (possible unresolved companion or blend). Because an alert "
        "position is a difference-imaging centroid, a close Gaia star is the first thing to check when asking whether the "
        "alert is associated with a known star."
    ),
    "datalab": (
        "Legacy Survey DR10 provides deep griz optical coadds and Tractor source models over about 20,000 deg^2. A small "
        "positional search shows which static sources (stars, galaxies) occupy the alert position in independent imaging "
        "from an earlier epoch: the nearest Tractor source may be the quiescent host of a transient, or simply a "
        "line-of-sight field object."
    ),
    "exoplanet_archive": (
        "The NASA Exoplanet Archive's pscomppars table is the authoritative list of confirmed exoplanets and their "
        "host-star positions. A cone query checks whether the alert position coincides with a known planetary system, "
        "which would be immediately relevant for transit/TTV or stellar-flare interpretations; an empty result is an "
        "honest non-detection recorded in the negative-evidence registry."
    ),
    "mast": (
        "MAST hosts TESS, Kepler, JWST, Hubble and other mission data. A CAOM cone query lists every archival observation "
        "whose footprint overlaps the alert position and summarises which missions have looked there, telling a follow-up "
        "astronomer whether time-series or imaging data already exist for this field."
    ),
}

SERVICE_CAVEATS: dict[str, list[str]] = {
    "gaia_archive": [
        "Gaia DR3 positions refer to epoch J2016.0; the J2016.0 separation is reported first, and linear proper-motion propagation to the alert epoch is given only as a secondary diagnostic (no perspective acceleration or parallax).",
        "The TAP query is capped at TOP 10 rows and does not order them by distance; in crowded fields the returned rows are an arbitrary subset, so the count is a lower limit and the 'nearest' is the nearest among the rows returned.",
        "RUWE > 1.4 is a screening flag for a poor single-star fit, not proof of a companion; some faint sources have no RUWE at all.",
    ],
    "datalab": [
        "Data Lab TAP is slow and occasionally returns JDBC pool errors; the helper retries, and a failure is recorded rather than hidden.",
        f"The query is an RA/Dec box with a 1/cos(dec) margin capped at TOP {pl.DATALAB_ROW_CAP} rows, then filtered by angular separation in Python; in very crowded fields the cap could omit sources.",
        "Tractor photometry is forward-modelled and handles blending, but bright-star artefacts and low-S/N faint sources remain; the coadds are static imaging from an earlier epoch, not contemporaneous with the alert.",
        "Legacy Survey is static imaging over about 20,000 deg^2; no match may simply mean the field is outside the footprint.",
    ],
    "exoplanet_archive": [
        "pscomppars stores host-star coordinates, not planet positions.",
        "Parameters are literature composites that change over time; the retrieval timestamp is in the evidence record.",
        "No match means no confirmed planet in this cone, not that the star has no planets (unconfirmed candidates are not in pscomppars).",
    ],
    "mast": [
        "Mast.Caom.Cone returns every observation whose footprint overlaps the cone, including wide-field TESS FFIs and archival HST/JWST pointings that are not targeted at this exact position.",
        "Counts are observation-level rows, not unique targets, and no data products are downloaded or analysed here.",
        "Proprietary or pending observations may be listed but not yet available for download.",
    ],
}

SERVICE_KEYS: dict[str, list[str]] = {
    "gaia_archive": ["gaia_astrometry", "ruwe", "cone_search", "crossmatch_radius"],
    "datalab": ["legacy_survey_dr10", "tractor", "cone_search", "crossmatch_radius"],
    "exoplanet_archive": ["cone_search", "crossmatch_radius", "caveats_general"],
    "mast": ["cone_search", "caveats_general"],
}

SERVICE_LOG_KEYS: dict[str, str] = {
    "gaia_archive": "gaia_cone",
    "datalab": "legacy_dr10",
    "exoplanet_archive": "exoplanet_host",
    "mast": "mast_coverage",
}


# =========================================================================== small helpers
def _j(obj: Any, limit: int | None = None) -> str:
    s = json.dumps(to_jsonable(obj), ensure_ascii=False)
    return s if limit is None or len(s) <= limit else s[: limit - 1] + "…"


def _today_utc() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")


def _cached_response(client: HttpClient, url: str, params: Any, cache_key: str):
    """Return the cached raw response for a query, if one exists (no network access)."""
    try:
        offline = HttpClient(project=client.project, cache_dir=client.cache_dir, offline=True)
        return offline.get(url, params=params, cache_key=cache_key)
    except Exception:
        return None


def _drop_cache_entry(client: HttpClient, cache_key: str) -> None:
    """Remove a cached response for *cache_key* from this project's HTTP cache (used for HTTP-200 error payloads)."""
    try:
        stem = slugify(cache_key, 60)
        for suffix in (".bin", ".meta.json"):
            p = Path(client.cache_dir) / f"{stem}{suffix}"
            if p.exists():
                p.unlink()
    except Exception:
        pass


def _record_failure(store: EvidenceStore, *, claim: str, source_key: str, query_url: str | None = None,
                    query: Any = None, error: str, response: Any = None, interpretation: str | None = None,
                    caveats: str | None = None, links: list[str] | None = None,
                    tags: list[str] | None = None) -> Any:
    """Evidence item for a failed external query (raw error response when available)."""
    caveat = f"Query failed: {error}" + (f". {caveats}" if caveats else "")
    tags_all = list(tags or []) + ["failed"]
    if response is not None:
        return store.add(
            claim, source_key, response=response, query=query, excerpt=(response.text or "")[:500],
            interpretation=interpretation or "Raw failure response preserved so the failure can be audited; the dossier marks this service as failed.",
            caveats=caveat, links=links or [], tags=tags_all,
        )
    return store.add(
        claim, source_key, url=query_url, query=query, excerpt=str(error)[:500],
        interpretation=interpretation or "No raw archive response was obtained; the error text is recorded so the failure can be audited.",
        caveats=caveat, links=links or [], tags=tags_all,
    )


def _finish_cone(svc: dict[str, Any], *, store: EvidenceStore | None, nstore: NegativeStore | None,
                 claim: str, source_key: str, response: Any, query: Any, excerpt: str | None,
                 interpretation: str, caveats: str, links: list[str], tags: list[str],
                 nstore_query: Any, nstore_excerpt: str | None, ra: float, dec: float,
                 epoch_or_date: str | None, raw_name: str | None = None) -> dict[str, Any]:
    """Attach evidence and (for empty catalogue results) a negative-evidence record to a service dict."""
    if store is not None:
        ev = store.add(claim, source_key, response=response, query=query, excerpt=excerpt,
                       interpretation=interpretation, caveats=caveats, links=links, tags=tags, raw_name=raw_name)
        svc["evidence_ids"] = [ev.id]
    if svc["status"] == "empty" and svc["service"] in pl.NEGATIVE_SERVICES:
        neg = pl.negative_spec(svc["service"], svc["radius_arcsec"])
        svc["negative"] = neg
        if nstore is not None:
            nrec = nstore.add(
                neg["question"], neg["catalogue"], source_key, response=response, query=nstore_query,
                search_center={"ra": float(ra), "dec": float(dec), "frame": "ICRS"},
                search_radius_arcsec=float(svc["radius_arcsec"]), epoch_or_date=epoch_or_date,
                excerpt=nstore_excerpt, completeness_note=neg["completeness_note"],
                interpretation=neg["interpretation"], caveats=neg["caveats"], links=links, tags=neg["tags"],
                raw_name=raw_name,
            )
            svc["negative_id"] = nrec.id
    return svc


def _mjd_range_text(p: dict[str, Any]) -> str:
    """Format Tractor mjd_min/mjd_max with fixed decimals (avoids scientific notation)."""
    lo, hi = p.get("mjd_min"), p.get("mjd_max")
    try:
        return f"{float(lo):.1f}-{float(hi):.1f}"
    except (TypeError, ValueError):
        return "n/a"


# =========================================================================== per-service queries
def query_gaia(client: HttpClient, *, ra: float, dec: float, radius_arcsec: float, cache_key: str, label: str,
               epoch_or_date: str | None = None, store: EvidenceStore | None = None,
               nstore: NegativeStore | None = None) -> dict[str, Any]:
    """Gaia DR3 cone search (TOP 10 rows), filtered by angular separation and sorted nearest-first."""
    g_radius = pl.gaia_radius_arcsec(radius_arcsec)
    radius_deg = g_radius / 3600.0
    cols = "source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp"
    props = ("parallax", "parallax_error", "pmra", "pmdec", "ruwe", "phot_g_mean_mag", "bp_rp")
    adql = (f"SELECT TOP {pl.GAIA_TOP} {cols} FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {radius_deg:.7f}))")
    link = pl.gaia_archive_url()
    try:
        rows, resp = cm.gaia_tap(client, adql, timeout=120, cache_key=cache_key)
        svc = pl.build_cone_service(
            service="gaia_archive", records=rows, ra=ra, dec=dec, radius_arcsec=g_radius, id_field="source_id",
            props_fields=props, base_link=link, query=adql,
            notes=(f"TOP {pl.GAIA_TOP} rows from gaiadr3.gaia_source within {g_radius:g} arcsec (radius capped at "
                   f"{pl.GAIA_MAX_RADIUS_ARCSEC:g} arcsec), filtered by angular separation in Python and sorted nearest-first."),
        )
        nearest = svc["nearest"]
        if nearest:
            p = nearest["properties"]
            claim = (f"Gaia DR3 returns {len(rows)} source(s) within {g_radius:g} arcsec of {label}; nearest source_id "
                     f"{nearest['id']} at {nearest['separation_arcsec']:.3f} arcsec (G = {fmt_num(p.get('phot_g_mean_mag'))} mag, "
                     f"RUWE = {fmt_num(p.get('ruwe'))}, parallax = {fmt_num(p.get('parallax'))} +/- {fmt_num(p.get('parallax_error'))} mas, "
                     f"pmRA = {fmt_num(p.get('pmra'))}, pmDec = {fmt_num(p.get('pmdec'))} mas/yr, BP-RP = {fmt_num(p.get('bp_rp'))}).")
        else:
            claim = (f"Gaia DR3 returns no source within {g_radius:g} arcsec of {label} (HTTP 200, {len(rows)} row(s) inside "
                     "the cone).")
        return _finish_cone(
            svc, store=store, nstore=nstore, claim=claim, source_key="gaia_archive", response=resp,
            query={"ADQL": adql}, excerpt=_j(rows[:3]) if rows else "[]",
            interpretation=(
                "Gaia DR3 supplies milliarcsecond-level optical astrometry and quality indicators (RUWE, parallax, proper "
                "motion) for the nearest star(s). For an alert, the nearest Gaia source is the first candidate optical "
                "counterpart/host; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. An empty result "
                "is an honest non-detection (the counterpart may be fainter than the Gaia limit or the alert offset from its host)."
            ),
            caveats=(
                "Gaia positions are at epoch J2016.0 and are not propagated inside the query (propagation to the alert epoch is a "
                f"separate diagnostic). The query is capped at TOP {pl.GAIA_TOP} rows without ORDER BY distance, so in crowded "
                "fields the count is a lower limit and 'nearest' is the nearest among the returned rows."
            ),
            links=[link], tags=["gaia", "astrometry", "cone-search"],
            nstore_query={"ADQL": adql}, nstore_excerpt=_j(rows[:3]) if rows else "[]",
            ra=ra, dec=dec, epoch_or_date=epoch_or_date, raw_name="gaia_dr3_cone.json",
        )
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        svc = pl.failed_service("gaia_archive", error=err, radius_arcsec=g_radius, link=link, query=adql)
        if store is not None:
            params = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}
            ev = _record_failure(
                store, claim=f"Gaia DR3 cone query failed for {label}", source_key="gaia_archive", query_url=cm.GAIA_TAP,
                query={"ADQL": adql}, error=err, response=_cached_response(client, cm.GAIA_TAP, params, cache_key),
                interpretation="Gaia TAP did not return a usable response; the failure is recorded so the dossier's Gaia status is auditable (this is NOT a non-detection).",
                links=[link], tags=["gaia"],
            )
            svc["evidence_ids"] = [ev.id]
        return svc


def query_datalab(client: HttpClient, *, ra: float, dec: float, radius_arcsec: float, cache_key: str, label: str,
                  epoch_or_date: str | None = None, store: EvidenceStore | None = None,
                  nstore: NegativeStore | None = None) -> dict[str, Any]:
    """Legacy Survey DR10 Tractor search: RA/Dec box with 1/cos(dec) margin, filtered by angular separation."""
    box = pl.box_bounds(ra, dec, radius_arcsec)
    ra_cond = " or ".join(f"(ra between {lo:.6f} and {hi:.6f})" for lo, hi in box["ra_segments"])
    cols = "brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,mjd_min,mjd_max"
    adql = (f"select top {pl.DATALAB_ROW_CAP} {cols} from ls_dr10.tractor where ({ra_cond}) and "
            f"dec between {box['dec_lo']:.6f} and {box['dec_hi']:.6f}")
    props = ("brickname", "objid", "type", "mag_g", "mag_r", "mag_i", "mag_z", "flux_r", "mjd_min", "mjd_max")
    link = pl.legacysurvey_viewer_url(ra, dec)
    try:
        rows, resp = cm.datalab_tap(client, adql, timeout=150, cache_key=cache_key, retries=3, retry_wait=6)
        svc = pl.build_cone_service(
            service="datalab", records=rows, ra=ra, dec=dec, radius_arcsec=radius_arcsec, id_field="ls_id",
            props_fields=props, base_link=link, link_fn=lambda m: pl.legacysurvey_viewer_url(m["ra"], m["dec"]),
            query=adql,
            notes=(f"RA/Dec box with 1/cos(dec) margin, capped at TOP {pl.DATALAB_ROW_CAP} rows, filtered by angular separation in "
                   f"Python (n_results = rows returned in the box, n_matches = rows within {radius_arcsec:g} arcsec)."),
        )
        nearest = svc["nearest"]
        if nearest:
            p = nearest["properties"]
            claim = (f"Legacy Survey DR10 Tractor (Data Lab TAP) returns {len(rows)} source(s) in the box around {label}; nearest "
                     f"within {radius_arcsec:g} arcsec is ls_id {nearest['id']} at {nearest['separation_arcsec']:.2f} arcsec "
                     f"(type {p.get('type')}, r = {fmt_num(p.get('mag_r'))} mag, g = {fmt_num(p.get('mag_g'))}, "
                     f"i = {fmt_num(p.get('mag_i'))}, z = {fmt_num(p.get('mag_z'))}, brick {p.get('brickname')}, "
                     f"coadd MJD {_mjd_range_text(p)} UTC).")
        else:
            claim = (f"Legacy Survey DR10 Tractor (Data Lab TAP) returns {len(rows)} source(s) in the box around {label} and none "
                     f"within {radius_arcsec:g} arcsec (field may be outside the DR10 footprint or sources too faint/blended).")
        return _finish_cone(
            svc, store=store, nstore=nstore, claim=claim, source_key="datalab", response=resp,
            query={"ADQL": adql}, excerpt=_j(rows[:3]) if rows else "VOTable with zero data rows.",
            interpretation=(
                "The Legacy Survey DR10 Tractor catalogue gives deep griz optical sources near the alert position. The nearest "
                "Tractor source is a candidate quiescent counterpart/host in archival imaging (its type and magnitudes describe "
                "the static light); the coadds predate a 2026 Rubin alert and are not detections of the alert source."
            ),
            caveats=(
                "Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at "
                f"TOP {pl.DATALAB_ROW_CAP} rows; Tractor photometry is forward-modelled and faint sources near the detection limit "
                "are uncertain; DR10 has no Galactic-plane coverage."
            ),
            links=[link], tags=["legacysurvey", "datalab", "cone-search"],
            nstore_query={"ADQL": adql},
            nstore_excerpt=_j(rows[:3]) if rows else "VOTable with zero data rows.",
            ra=ra, dec=dec, epoch_or_date=epoch_or_date, raw_name="ls_dr10_tractor.xml",
        )
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        params = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": adql}
        cached = _cached_response(client, cm.DATALAB_TAP, params, cache_key) if store is not None else None
        svc = pl.failed_service("datalab", error=err, radius_arcsec=radius_arcsec, link=link, query=adql)
        if store is not None:
            ev = _record_failure(
                store, claim=f"Legacy Survey DR10 (Data Lab TAP) query failed for {label}", source_key="datalab",
                query_url=cm.DATALAB_TAP, query={"ADQL": adql}, error=err, response=cached,
                interpretation=(
                    "Data Lab TAP did not return a usable VOTable after retries (it occasionally reports JDBC connection-pool "
                    "timeouts under load). The raw error payload is preserved in the evidence register and the dossier marks this "
                    "service as failed (NOT a non-detection); the other archives were still queried."
                ),
                caveats="Data Lab returns some errors inside an HTTP 200 VOTable; the error payload is kept as evidence but is not left in the HTTP cache, so a later run retries the service live.",
                links=[link], tags=["legacysurvey", "datalab"],
            )
            svc["evidence_ids"] = [ev.id]
            if cached is not None:
                _drop_cache_entry(client, cache_key)
        return svc


def query_nea(client: HttpClient, *, ra: float, dec: float, radius_arcsec: float, cache_key: str, label: str,
              epoch_or_date: str | None = None, store: EvidenceStore | None = None,
              nstore: NegativeStore | None = None) -> dict[str, Any]:
    """NASA Exoplanet Archive pscomppars cone search (CONTAINS/CIRCLE, falling back to an RA/Dec box)."""
    radius_deg = radius_arcsec / 3600.0
    cols = "pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod"
    props = ("hostname", "pl_orbper", "pl_trandep", "pl_trandur", "pl_rade", "sy_vmag", "discoverymethod")
    adql = (f"select {cols} from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {radius_deg:.7f}))")
    base_link = pl.nea_overview_url()
    box = pl.box_bounds(ra, dec, radius_arcsec)
    ra_cond = " or ".join(f"(ra between {lo:.6f} and {hi:.6f})" for lo, hi in box["ra_segments"])
    box_adql = (f"select {cols} from pscomppars where ({ra_cond}) and dec between "
                f"{box['dec_lo']:.6f} and {box['dec_hi']:.6f}")
    used = "CONTAINS/CIRCLE"
    primary_error: str | None = None
    rows: list[dict[str, Any]] | None = None
    resp: Any = None
    try:
        rows, resp = cm.exoplanet_archive_tap(client, adql, timeout=90, cache_key=cache_key)
    except Exception as exc:  # noqa: BLE001
        primary_error = f"{type(exc).__name__}: {exc}"
        try:
            rows, resp = cm.exoplanet_archive_tap(client, box_adql, timeout=90, cache_key=cache_key + "_box")
            used = "box fallback"
        except Exception as exc2:  # noqa: BLE001
            err = f"CONTAINS/CIRCLE: {primary_error}; box fallback: {type(exc2).__name__}: {exc2}"
            svc = pl.failed_service("exoplanet_archive", error=err, radius_arcsec=radius_arcsec, link=base_link,
                                    query={"ADQL (CIRCLE)": adql, "ADQL (box)": box_adql})
            if store is not None:
                cached = _cached_response(client, cm.EXOPLANET_ARCHIVE_TAP,
                                          {"query": box_adql, "format": "json"}, cache_key + "_box")
                ev = _record_failure(
                    store, claim=f"NASA Exoplanet Archive cone query failed for {label}", source_key="exoplanet_archive",
                    query_url=cm.EXOPLANET_ARCHIVE_TAP, query={"ADQL (CIRCLE)": adql, "ADQL (box)": box_adql}, error=err,
                    response=cached,
                    interpretation=("Both the CONTAINS/CIRCLE query and the RA/Dec box fallback to the Exoplanet Archive failed; "
                                    "the dossier marks this service as failed (NOT a non-detection) and continues with the other archives."),
                    links=[base_link], tags=["exoplanet"],
                )
                svc["evidence_ids"] = [ev.id]
            return svc

    query_desc = adql if used == "CONTAINS/CIRCLE" else box_adql
    notes = ("ADQL CONTAINS/CIRCLE cone on pscomppars (confirmed planets; stored coordinates are host-star positions)."
             if used == "CONTAINS/CIRCLE" else
             "CONTAINS/CIRCLE query failed; fell back to a small RA/Dec box and filtered by angular separation in Python.")
    svc = pl.build_cone_service(
        service="exoplanet_archive", records=rows, ra=ra, dec=dec, radius_arcsec=radius_arcsec, id_field="pl_name",
        props_fields=props, base_link=base_link, link_fn=lambda m: pl.nea_overview_url(m["id"]),
        query=query_desc, notes=notes,
    )
    nearest = svc["nearest"]
    if nearest:
        p = nearest["properties"]
        claim = (f"NASA Exoplanet Archive pscomppars returns {len(rows)} confirmed-planet row(s) within {radius_arcsec:g} arcsec "
                 f"of {label}; nearest {nearest['id']} (host {p.get('hostname')}) at {nearest['separation_arcsec']:.3f} arcsec "
                 f"(P = {fmt_num(p.get('pl_orbper'))} d, depth = {fmt_num(p.get('pl_trandep'))} %, Rp = {fmt_num(p.get('pl_rade'))} R_earth).")
    else:
        claim = (f"NASA Exoplanet Archive pscomppars returns no confirmed-planet row within {radius_arcsec:g} arcsec of {label} "
                 "(HTTP 200, empty table).")
    caveats = ("pscomppars stores host-star coordinates, not planet positions; parameters are literature composites that change "
               "over time. An empty result means no confirmed planet in this cone, not that the star has no planets.")
    if primary_error:
        caveats += f" The primary CONTAINS/CIRCLE query failed ({primary_error}); the RA/Dec box fallback was used."
    return _finish_cone(
        svc, store=store, nstore=nstore, claim=claim, source_key="exoplanet_archive", response=resp,
        query={"table": "pscomppars", "ADQL": query_desc}, excerpt=_j(rows[:3]) if rows else "[]",
        interpretation=(
            "pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite "
            "parameters. A positional match identifies a known planetary system and supplies planet parameters; it is a "
            "cross-reference, not a new detection. An empty result is an honest non-detection (confirmed planets only)."
        ),
        caveats=caveats,
        links=[pl.nea_overview_url(nearest["id"])] if nearest else [base_link],
        tags=["exoplanet", "cone-search"] + (["fallback"] if primary_error else []),
        nstore_query={"table": "pscomppars", "ADQL": query_desc}, nstore_excerpt="[]",
        ra=ra, dec=dec, epoch_or_date=epoch_or_date, raw_name="nea_pscomppars.json",
    )


def query_mast(client: HttpClient, *, ra: float, dec: float, radius_arcsec: float, cache_key: str, label: str,
               epoch_or_date: str | None = None, store: EvidenceStore | None = None,
               nstore: NegativeStore | None = None) -> dict[str, Any]:
    """MAST CAOM cone search (Mast.Caom.Cone, falling back to Mast.Caom.Filtered s_ra/s_dec box)."""
    radius_deg = radius_arcsec / 3600.0
    req: dict[str, Any] = {"service": "Mast.Caom.Cone", "format": "json",
                           "params": {"ra": ra, "dec": dec, "radius": radius_deg}}
    used = "Mast.Caom.Cone"
    first_err = ""
    payload: dict[str, Any] | None = None
    resp: Any = None
    try:
        payload, resp = cm.mast_query(client, req, timeout=150, cache_key=cache_key)
    except Exception as exc1:  # noqa: BLE001
        first_err = f"{type(exc1).__name__}: {exc1}"
        margin = radius_deg / max(abs(math.cos(math.radians(dec))), 0.01)
        req = {
            "service": "Mast.Caom.Filtered", "format": "json",
            "params": {
                "columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL,t_min,t_max",
                "filters": [
                    {"paramName": "s_ra", "values": [{"min": ra - margin, "max": ra + margin}]},
                    {"paramName": "s_dec", "values": [{"min": dec - radius_deg, "max": dec + radius_deg}]},
                ],
            },
        }
        used = "Mast.Caom.Filtered"
        try:
            payload, resp = cm.mast_query(client, req, timeout=150, cache_key=cache_key + "_filtered")
        except Exception as exc2:  # noqa: BLE001
            err = f"Mast.Caom.Cone: {first_err}; Mast.Caom.Filtered: {type(exc2).__name__}: {exc2}"
            svc = pl.failed_service("mast", error=err, radius_arcsec=radius_arcsec, link=pl.mast_portal_url(), query=req)
            if store is not None:
                cached = _cached_response(client, cm.MAST_INVOKE, {"request": json.dumps(req)}, cache_key + "_filtered")
                ev = _record_failure(
                    store, claim=f"MAST CAOM cone query failed for {label}", source_key="mast", query_url=cm.MAST_INVOKE,
                    query=req, error=err, response=cached,
                    interpretation="Both Mast.Caom.Cone and the Mast.Caom.Filtered fallback failed; the dossier marks MAST as failed (NOT a non-detection) and continues.",
                    links=[pl.mast_portal_url()], tags=["mast"],
                )
                svc["evidence_ids"] = [ev.id]
            return svc

    rows, _fields = pl.parse_mast_cone(payload)
    summary = pl.summarise_mast(rows, ra, dec)
    top = ", ".join(f"{c} {n}" for c, n in summary["by_collection"][:8]) or "none"
    mast_fields = ("obs_collection", "instrument_name", "target_name", "t_exptime", "proposal_id", "dataproduct_type")
    all_matches = pl.match_records(rows, ra, dec, id_field="obs_id", ra_field="s_ra", dec_field="s_dec",
                                   props_fields=mast_fields, radius_arcsec=None,
                                   link_fn=lambda m: pl.mast_portal_url(), max_matches=None)
    svc = pl.assemble_service(
        service="mast", status="ok" if rows else "empty", n_results=summary["n_observations"],
        matches=all_matches[:pl.MAST_MAX_MATCHES], radius_arcsec=radius_arcsec, link=pl.mast_portal_url(), query=req,
        properties_line="collections: " + top if rows else None,
        notes=(f"Service used: {used}. Rows are CAOM observations whose footprint overlaps the cone; 'n_results'/'n_matches' count "
               "every row returned. 'nearest' is the observation whose field centre (s_ra/s_dec) lies closest to the alert position; "
               "wide-field images can have centres far away. 'examples' lists the nearest distinct observations."),
        extra={"mast": summary, "service_used": used},
    )
    svc["n_matches"] = len(rows)
    nearest = svc["nearest"]
    if rows:
        near_txt = ""
        if nearest is not None and nearest.get("separation_arcsec") is not None:
            near_txt = (f" Nearest field centre: {nearest['id']} ({nearest['properties'].get('obs_collection')}, "
                        f"{nearest['properties'].get('instrument_name')}) with s_ra/s_dec {nearest['separation_arcsec']} arcsec from the cone centre.")
        claim = (f"MAST CAOM ({used}, radius {radius_arcsec:g} arcsec) returns {len(rows)} observation(s) whose footprint overlaps "
                 f"{label}; collections: {top}.{near_txt}")
    else:
        claim = f"MAST CAOM ({used}, radius {radius_arcsec:g} arcsec) returns no observations at {label}."
    if store is not None:
        ev = store.add(
            claim, "mast", response=resp, query=req,
            excerpt=_j({"n_observations": summary["n_observations"], "by_collection": summary["by_collection"],
                        "examples": summary["examples"][:3]}),
            interpretation=(
                "The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by "
                "mission (TESS, Kepler, JWST, HST, SWIFT, GALEX, ...). It tells an astronomer which facilities have data on this "
                "field or target; it is a data-availability summary, not a detection of the alert source."
            ),
            caveats=(
                "Wide-field observations (e.g. TESS full-frame images, PS1 skycells) overlap the cone without being targeted at the "
                "position; counts are observation-level rows, not unique targets, and no products are downloaded here."
                + (f" Mast.Caom.Cone failed ({first_err}) and the Mast.Caom.Filtered fallback was used." if first_err else "")
            ),
            links=[pl.mast_portal_url()], tags=["mast", "observations", "cone-search"],
            raw_name="mast_caom_cone.json",
        )
        svc["evidence_ids"] = [ev.id]
    return svc


def run_all_services(client: HttpClient, *, ra: float, dec: float, radius_arcsec: float, label: str,
                     epoch_or_date: str | None, pos_slug: str, store: EvidenceStore | None = None,
                     nstore: NegativeStore | None = None) -> list[dict[str, Any]]:
    """Query every dossier service in the standard order (shared by the CLI run and the HTTP API)."""
    services: list[dict[str, Any]] = []
    services.append(query_gaia(client, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"ad_gaia_{pos_slug}",
                               label=label, epoch_or_date=epoch_or_date, store=store, nstore=nstore))
    services.append(query_datalab(client, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"ad_ls10_{pos_slug}",
                                  label=label, epoch_or_date=epoch_or_date, store=store, nstore=nstore))
    services.append(query_nea(client, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"ad_nea_{pos_slug}",
                              label=label, epoch_or_date=epoch_or_date, store=store, nstore=nstore))
    services.append(query_mast(client, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"ad_mast_{pos_slug}",
                               label=label, epoch_or_date=epoch_or_date, store=store, nstore=nstore))
    return services


# =========================================================================== logging a service step
def _interpret_service(svc: dict[str, Any], label: str) -> str:
    s, st, nearest, r = svc["service"], svc["status"], svc.get("nearest"), svc.get("radius_arcsec")
    if st == "failed":
        return (f"The {svc['label']} query failed ({str(svc.get('error'))[:180]}). The failure is recorded in the evidence "
                "register and the dossier marks this service as failed; the other archives were still queried. This is NOT a "
                "non-detection and is not recorded as negative evidence.")
    if s == "gaia_archive":
        if nearest:
            p = nearest["properties"]
            ruwe = p.get("ruwe")
            flag = ("RUWE > 1.4 flags a poor single-star fit (possible unresolved companion or blend) worth follow-up."
                    if (ruwe is not None and float(ruwe) > 1.4)
                    else "RUWE <= 1.4 is consistent with a good single-star astrometric solution.")
            txt = (f"{svc['n_matches']} Gaia DR3 source(s) within {r:g} arcsec; nearest source_id {nearest['id']} at "
                   f"{nearest['separation_arcsec']:.3f} arcsec (G = {fmt_num(p.get('phot_g_mean_mag'))} mag, parallax = "
                   f"{fmt_num(p.get('parallax'))} +/- {fmt_num(p.get('parallax_error'))} mas, pmRA = {fmt_num(p.get('pmra'))}, "
                   f"pmDec = {fmt_num(p.get('pmdec'))} mas/yr, BP-RP = {fmt_num(p.get('bp_rp'))}, RUWE = {fmt_num(ruwe)}). {flag}")
            ep = svc.get("epoch_propagation")
            if ep:
                txt += (f" Propagating the Gaia position from J{ep['gaia_epoch_year']:.1f} to the alert epoch "
                        f"(dt = {ep['dt_yr']:+.2f} yr, total proper motion {ep['displacement_mas']:.1f} mas) moves it to within "
                        f"{ep['separation_at_alert_epoch_arcsec']:.3f} arcsec of the alert position.")
            if svc["n_matches"] >= pl.GAIA_TOP:
                txt += (f" The query hit its TOP-{pl.GAIA_TOP} cap without ORDER BY distance, so the count is a lower limit and "
                        "the nearest reported is the nearest among the returned rows.")
            return txt
        return (f"No Gaia DR3 source within {r:g} arcsec of {label}: the alert position has no optical astrometric counterpart "
                "in DR3 inside the cone. Recorded in the negative-evidence registry.")
    if s == "datalab":
        if nearest:
            p = nearest["properties"]
            txt = (f"{svc['n_results']} Tractor source(s) in the RA/Dec box and {svc['n_matches']} within {r:g} arcsec; nearest "
                   f"ls_id {nearest['id']} at {nearest['separation_arcsec']:.2f} arcsec (type {p.get('type')}, "
                   f"g = {fmt_num(p.get('mag_g'))}, r = {fmt_num(p.get('mag_r'))}, i = {fmt_num(p.get('mag_i'))}, "
                   f"z = {fmt_num(p.get('mag_z'))} mag; brick {p.get('brickname')}, coadd MJD {_mjd_range_text(p)} UTC).")
            if nearest["separation_arcsec"] <= 2.0:
                txt += (" A Tractor source within ~2 arcsec is a candidate quiescent counterpart/host in archival imaging, but the "
                        "coadd predates the alert and cannot confirm the alert source itself.")
            else:
                txt += (" No Tractor source lies within ~2 arcsec, so there is no obvious archival optical counterpart at the "
                        "alert position.")
            return txt
        return (f"Legacy Survey DR10 Tractor returned {svc['n_results']} source(s) in the search box but none within {r:g} arcsec "
                f"of {label}; the position may be outside the ~20,000 deg^2 DR10 footprint or the counterpart may be below the "
                "Tractor detection limit. Recorded in the negative-evidence registry.")
    if s == "exoplanet_archive":
        if nearest:
            p = nearest["properties"]
            return (f"{svc['n_matches']} confirmed-planet row(s) within {r:g} arcsec; nearest {nearest['id']} around "
                    f"{p.get('hostname')} at {nearest['separation_arcsec']:.3f} arcsec (P = {fmt_num(p.get('pl_orbper'))} d, "
                    f"depth = {fmt_num(p.get('pl_trandep'))} %, Rp = {fmt_num(p.get('pl_rade'))} R_earth, discovery method "
                    f"{p.get('discoverymethod')}). The alert position coincides with a known confirmed exoplanet system.")
        return (f"No confirmed planet in pscomppars within {r:g} arcsec of {label}: the alert position is not a known "
                "confirmed-planet system in the archive (unconfirmed candidates and planets outside the cone are not probed). "
                "Recorded in the negative-evidence registry.")
    if s == "mast":
        mast = svc.get("mast") or {}
        top = ", ".join(f"{c} {n}" for c, n in mast.get("by_collection", [])[:8])
        if nearest and nearest.get("separation_arcsec") is not None:
            return (f"{svc['n_results']} MAST CAOM observation(s) have footprints overlapping the {r:g} arcsec cone; counts by "
                    f"collection: {top}. The nearest field centre is {nearest['id']} "
                    f"({nearest['properties'].get('obs_collection')}, {nearest['properties'].get('instrument_name')}) with "
                    f"s_ra/s_dec {nearest['separation_arcsec']:.2f} arcsec from the alert position. These are archival observations "
                    "of the field or target (wide-field images such as TESS FFIs or PS1 skycells often have centres far from the "
                    "cone), not detections of the alert source.")
        if svc.get("n_results"):
            return (f"{svc['n_results']} MAST CAOM observation(s) have footprints overlapping the {r:g} arcsec cone; counts by "
                    f"collection: {top}. No per-row s_ra/s_dec was available to rank field-centre separations. These are archival "
                    "observations, not detections of the alert source.")
        return f"No MAST CAOM observations overlap the {r:g} arcsec cone around {label}."
    return f"Status {st}; {svc.get('n_results', 0)} row(s) returned."


def _log_service_step(log: RunLogger, svc: dict[str, Any], *, key: str, label: str) -> int:
    s = svc["service"]
    nearest = svc.get("nearest")
    result: dict[str, Any] = {
        "status": svc["status"], "n_results": svc.get("n_results", 0), "n_matches": svc.get("n_matches", 0),
        "radius_arcsec": svc.get("radius_arcsec"), "error": svc.get("error"),
        "negative_id": svc.get("negative_id"),
    }
    if nearest:
        result["nearest"] = {"id": nearest.get("id"), "ra": nearest.get("ra"), "dec": nearest.get("dec"),
                             "separation_arcsec": nearest.get("separation_arcsec"), "properties": nearest.get("properties")}
    if s == "gaia_archive" and svc.get("epoch_propagation"):
        result["epoch_propagation"] = svc["epoch_propagation"]
    if s == "mast" and svc.get("mast"):
        result["by_collection"] = svc["mast"].get("by_collection")
        result["examples"] = svc["mast"].get("examples", [])[:3]
    how = svc.get("query")
    if isinstance(how, (dict, list)):
        how = _j(how, 1400)
    elif how is not None:
        how = str(how)
    if svc.get("notes"):
        how = (how or "") + " — " + svc["notes"]
    caveats = list(SERVICE_CAVEATS[s])
    if svc["status"] == "empty" and svc.get("negative"):
        caveats.append("The empty result is recorded in the negative-evidence registry with the search centre, radius, epoch/date and a completeness note."
                       + (f" Negative-evidence id: {svc['negative_id']}." if svc.get("negative_id") else ""))
    if svc["status"] == "failed":
        caveats.append("The failure is recorded as evidence and is NOT a non-detection; no negative-evidence record was created.")
    return log.step(
        key, f"{svc['label']}: {SERVICE_ACTION[s]}",
        why=SERVICE_WHY[s], how=how,
        inputs={"cone_centre": label, "radius_arcsec": svc.get("radius_arcsec"), "query": svc.get("query")},
        outputs={"evidence": svc.get("evidence_ids", []), "link": svc.get("link")},
        result=result, interpretation=_interpret_service(svc, label), caveats=caveats,
        evidence=svc.get("evidence_ids", []), links=[svc["link"]] if svc.get("link") else [],
        explanation_keys=SERVICE_KEYS[s],
    )


# =========================================================================== HTTP API
def build_api_dossier(ra: float, dec: float, radius_arcsec: float = pl.DEFAULT_RADIUS_ARCSEC,
                      *, offline: bool = False) -> dict[str, Any]:
    """Build a position dossier for the HTTP API (same queries, caveats and pipeline functions; no evidence written)."""
    ra_f, dec_f, radius = pl.validate_position(ra, dec, radius_arcsec)
    target = pl.make_target(ra_f, dec_f, radius)
    label = pl.target_label(target)
    epoch_or_date = f"{_today_utc()} (search date; no alert epoch in position mode)"
    client = HttpClient(project=PROJECT, offline=offline)
    services = run_all_services(client, ra=ra_f, dec=dec_f, radius_arcsec=radius, label=label,
                                epoch_or_date=epoch_or_date, pos_slug=pl.position_slug(ra_f, dec_f, radius),
                                store=None, nstore=None)
    dossier = pl.assemble_dossier(target, services, alert=None, time_norm=None)
    return pl.json_safe_summary(dossier)


class DossierHTTPServer(ThreadingHTTPServer):
    """ThreadingHTTPServer carrying the dossier builder callable (patchable in tests)."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], handler: type[BaseHTTPRequestHandler],
                 builder: Callable[[float, float, float], dict[str, Any]] | None = None):
        super().__init__(server_address, handler)
        self.dossier_builder: Callable[[float, float, float], dict[str, Any]] = builder or build_api_dossier
        self.quiet = False


class DossierAPIHandler(BaseHTTPRequestHandler):
    """Minimal JSON API: ``GET /health`` and ``GET /dossier?ra=<deg>&dec=<deg>&radius=<arcsec>``."""

    server_version = f"AlertDossier/{API_VERSION}"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A003
        if not getattr(self.server, "quiet", False):
            sys.stderr.write(f"[alert_dossier api] {self.address_string()} - {fmt % args}\n")

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(to_jsonable(payload), ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        if path == "/health":
            self._send_json(200, {
                "status": "ok", "service": PROJECT, "version": API_VERSION,
                "endpoints": ["/health", "/dossier?ra=<deg>&dec=<deg>&radius=<arcsec>"],
            })
            return
        if path == "/dossier":
            qs = parse_qs(parsed.query, keep_blank_values=True)
            try:
                ra, dec, radius = pl.parse_dossier_params(qs)
            except ValueError as exc:
                self._send_json(400, {"status": "error", "error": str(exc)})
                return
            try:
                payload = self.server.dossier_builder(ra, dec, radius)  # type: ignore[attr-defined]
            except ValueError as exc:
                self._send_json(400, {"status": "error", "error": str(exc)})
                return
            except Exception as exc:  # noqa: BLE001
                self._send_json(502, {"status": "error",
                                      "error": f"archive query failed: {type(exc).__name__}: {exc}"})
                return
            self._send_json(200, payload)
            return
        self._send_json(404, {"status": "error",
                              "error": f"unknown path {parsed.path!r}; use /health or /dossier?ra=<deg>&dec=<deg>&radius=<arcsec>"})

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()


def make_server(port: int, *, host: str = "127.0.0.1",
                builder: Callable[[float, float, float], dict[str, Any]] | None = None,
                quiet: bool = False) -> DossierHTTPServer:
    """Create (but do not start) the HTTP API server.  ``port=0`` picks an ephemeral port."""
    server = DossierHTTPServer((host, int(port)), DossierAPIHandler, builder=builder)
    server.quiet = quiet
    return server


def serve(port: int, *, host: str = "127.0.0.1", offline: bool = False) -> None:
    """Run the HTTP API until interrupted."""
    builder = (lambda ra, dec, radius: build_api_dossier(ra, dec, radius, offline=offline))
    server = make_server(port, host=host, builder=builder)
    actual_port = server.server_address[1]
    print(f"[{PROJECT}] HTTP API listening on http://{host}:{actual_port}")
    print(f"[{PROJECT}]   GET /health")
    print(f"[{PROJECT}]   GET /dossier?ra=<deg>&dec=<deg>&radius=<arcsec>   (e.g. /dossier?ra=137.3145&dec=1.2995&radius=15)")
    print(f"[{PROJECT}] press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n[{PROJECT}] shutting down")
    finally:
        server.server_close()


# =========================================================================== report content helpers
def _alert_metadata_rows(alert: dict[str, Any]) -> list[list[Any]]:
    sso = (f"ssObjectId = {alert.get('ss_object_id')} (no known Solar System object)" if not alert.get("has_sso_association")
           else f"ssObjectId = {alert.get('ss_object_id')} (Rubin SSO association present)")
    return [
        ["diaObjectId", alert.get("dia_object_id")],
        ["diaSourceId", alert.get("dia_source_id")],
        ["RA, Dec (ICRS, deg)", f"{alert['ra']:.7f}, {alert['dec']:+.7f}  ({pl.format_ra_hms(alert['ra'])}, {pl.format_dec_dms(alert['dec'])})"],
        ["Position uncertainty (deg)", f"{fmt_num(alert.get('ra_err_deg'), 3)} (RA), {fmt_num(alert.get('dec_err_deg'), 3)} (Dec)"],
        ["midpointMjdTai (MJD TAI)", f"{alert['midpoint_mjd_tai']:.9f}"],
        ["Band", alert.get("band")],
        ["PSF flux (nJy)", f"{fmt_num(alert.get('psf_flux_njy'), 6)} +/- {fmt_num(alert.get('psf_flux_err_njy'), 4)}"],
        ["PSF AB magnitude (from nJy)", f"{fmt_num(alert.get('psf_ab_mag'), 4)} +/- {fmt_num(alert.get('psf_ab_mag_err'), 3)}"],
        ["SNR", f"{fmt_num(alert.get('snr'), 4)} ({alert.get('snr_definition')})"],
        ["Aperture flux (nJy)", f"{fmt_num(alert.get('ap_flux_njy'), 6)} +/- {fmt_num(alert.get('ap_flux_err_njy'), 4)}"],
        ["Visit / detector / exposure", f"{alert.get('visit')} / {alert.get('detector')} / {fmt_num(alert.get('exposure_time_s'), 4)} s"],
        ["Observation reason", alert.get("observation_reason")],
        ["Reliability (version)", f"{fmt_num(alert.get('reliability'), 6)} (v{alert.get('reliability_version')})"],
        ["Extendedness / dipole / negative", f"{fmt_num(alert.get('extendedness'), 4)} / {alert.get('is_dipole')} / {alert.get('is_negative')}"],
        ["SSObject association", sso],
        ["Fink selection tag", alert.get("source_tag") or "n/a (alert loaded from a file)"],
        ["Schema prefixes / keys", f"{', '.join(alert.get('schema_prefixes') or [])} ({alert.get('n_keys')} keys)"],
        ["Fink versions", f"broker {alert['fink_versions'].get('broker')}, science {alert['fink_versions'].get('science')}, LSST schema {alert['fink_versions'].get('lsst_schema')}"],
        ["Fink portal", f"<{pl.fink_portal_url()}>"],
    ]


def _classifier_rows(alert: dict[str, Any]) -> list[list[Any]]:
    rows: list[list[Any]] = []
    for name in sorted(alert.get("classifiers") or {}):
        c = alert["classifiers"][name]
        score = c.get("score")
        note = ""
        if score is not None:
            sv = pl._num(score)
            if sv is not None and sv < 0:
                note = "sentinel -1.0: classifier did not run / not applicable"
        rows.append([name, c.get("class", "—"), fmt_num(score, 5) if score is not None else "—", note])
    return rows


def _summary_md(dossier: dict[str, Any]) -> str:
    t, alert, tn = dossier["target"], dossier.get("alert"), dossier.get("time_normalisation")
    parts: list[str] = []
    if alert:
        parts.append(
            f"Built an evidence-backed dossier for the Rubin/LSST alert **diaSource {alert['dia_source_id']}** "
            f"(diaObject {alert['dia_object_id']}) at {pl.format_coords(alert['ra'], alert['dec'])}, band "
            f"**{alert.get('band')}**, PSF flux {fmt_num(alert.get('psf_flux_njy'), 6)} nJy "
            f"(~{fmt_num(alert.get('psf_ab_mag'), 4)} AB mag), SNR {fmt_num(alert.get('snr'), 4)}."
        )
        if tn:
            parts.append(
                f"The alert epoch midpointMjdTai = {alert['midpoint_mjd_tai']:.6f} (MJD TAI) normalises to "
                f"**{tn['utc_iso']} UTC** = {tn['tdb_iso']} TDB (TAI - UTC = {tn['tai_minus_utc_s']:.3f} s; "
                f"TDB - UTC = {tn['tdb_minus_utc_s']:.3f} s)."
            )
    else:
        parts.append(
            f"Built an evidence-backed positional dossier for {pl.target_label(t)} ({t['radius_arcsec']:g} arcsec cone) in "
            "position-only mode: no alert metadata is available."
        )
    parts.append("**Archive answers:** " + "; ".join(pl.service_brief(s) for s in dossier["services"]) + ".")
    parts.append(
        f"**{len(dossier['negatives'])} non-detection(s)** were recorded in the negative-evidence registry and "
        f"{dossier['counts']['failed']} service(s) failed. Every archive response is stored byte-for-byte with its exact query "
        "and SHA-256. Verdict: `alert_dossier_built` — a positional cross-match and triage product, not a classification."
    )
    return " ".join(parts)


def _interpretation_md(dossier: dict[str, Any]) -> str:
    svc = {s["service"]: s for s in dossier["services"]}
    alert, tn = dossier.get("alert"), dossier.get("time_normalisation")
    bullets: list[str] = []
    if alert and tn:
        bullets.append(
            f"- **Alert and epoch.** The alert diaSource {alert.get('dia_source_id')} (diaObject {alert.get('dia_object_id')}) "
            f"was detected in band {alert.get('band')} at MJD(TAI) {alert['midpoint_mjd_tai']:.6f} = {tn['utc_iso']} UTC = "
            f"{tn['tdb_iso']} TDB, {pl.format_coords(alert['ra'], alert['dec'])}, with PSF flux "
            f"{fmt_num(alert.get('psf_flux_njy'), 6)} nJy (~{fmt_num(alert.get('psf_ab_mag'), 4)} AB mag) at SNR "
            f"{fmt_num(alert.get('snr'), 4)}."
        )
    gaia = svc.get("gaia_archive") or {}
    if gaia.get("status") == "ok" and gaia.get("nearest"):
        n = gaia["nearest"]
        p = n["properties"]
        txt = (
            f"- **Optical counterpart (Gaia DR3).** The nearest Gaia DR3 source (source_id {n['id']}, "
            f"G = {fmt_num(p.get('phot_g_mean_mag'))} mag, BP-RP = {fmt_num(p.get('bp_rp'))}, parallax = "
            f"{fmt_num(p.get('parallax'))} +/- {fmt_num(p.get('parallax_error'))} mas, RUWE = {fmt_num(p.get('ruwe'))}) lies "
            f"{n['separation_arcsec']:.3f} arcsec from the alert position."
        )
        ep = gaia.get("epoch_propagation")
        if ep:
            txt += (
                f" Linear proper-motion propagation from the Gaia epoch J{ep['gaia_epoch_year']:.1f} to the alert epoch "
                f"({ep['dt_yr']:+.2f} yr, {ep['displacement_mas']:.1f} mas total motion) changes the separation to "
                f"{ep['separation_at_alert_epoch_arcsec']:.3f} arcsec."
            )
        ruwe = p.get("ruwe")
        if ruwe is not None and float(ruwe) > 1.4:
            txt += " RUWE > 1.4 flags a poor single-star astrometric fit (possible unresolved companion or blend)."
        elif ruwe is not None:
            txt += " RUWE <= 1.4 is consistent with a single-star astrometric solution."
        txt += (
            " A sub-arcsecond coincidence with a star makes that star the natural candidate host/association for the alert, "
            "but positional coincidence alone does not prove it: check the difference-image centroid, proper motion and the "
            "alert's light curve."
        )
        bullets.append(txt)
    elif gaia.get("status") == "empty":
        bullets.append(
            f"- **Optical counterpart (Gaia DR3).** No Gaia DR3 source lies within {gaia.get('radius_arcsec'):g} arcsec of the "
            "alert position (negative evidence). The counterpart may be fainter than the Gaia limit, heavily reddened or "
            "blended, or the alert offset from its host; deeper imaging (Legacy Survey below) probes fainter magnitudes."
        )
    elif gaia.get("status") == "failed":
        bullets.append(
            "- **Optical counterpart (Gaia DR3).** The Gaia query failed; no statement about a Gaia counterpart can be made "
            "(the failure is recorded as evidence, not as a non-detection)."
        )
    ls = svc.get("datalab") or {}
    if ls.get("status") == "ok" and ls.get("nearest"):
        n = ls["nearest"]
        p = n["properties"]
        txt = (
            f"- **Archival imaging (Legacy Survey DR10).** {ls['n_matches']} Tractor source(s) lie within "
            f"{ls.get('radius_arcsec'):g} arcsec; the nearest (ls_id {n['id']}, type {p.get('type')}, g = {fmt_num(p.get('mag_g'))}, "
            f"r = {fmt_num(p.get('mag_r'))}, i = {fmt_num(p.get('mag_i'))}, z = {fmt_num(p.get('mag_z'))} mag) is "
            f"{n['separation_arcsec']:.2f} arcsec away. The DR10 coadds are static imaging from MJD {_mjd_range_text(p)} "
            "(UTC), years before the alert, so this is the quiescent field / possible host rather than a detection of the alert source."
        )
        if gaia.get("status") == "ok" and gaia.get("nearest"):
            g = gaia["nearest"]
            sep_gl = pl.sep_arcsec(g["ra"], g["dec"], n["ra"], n["dec"])
            if sep_gl is not None and sep_gl < 1.0:
                txt += (
                    f" The Gaia DR3 and Legacy Survey DR10 nearest counterparts coincide (mutual separation {sep_gl:.3f} arcsec), "
                    f"so two independent catalogues identify the same source: Gaia G = {fmt_num(g['properties'].get('phot_g_mean_mag'))} "
                    f"with BP-RP = {fmt_num(g['properties'].get('bp_rp'))} (a red star), Tractor r = {fmt_num(p.get('mag_r'))} mag, "
                    f"type {p.get('type')}."
                )
            else:
                txt += (
                    " The nearest Legacy Survey source does not coincide with the nearest Gaia DR3 source "
                    + (f"(mutual separation {sep_gl:.2f} arcsec)" if sep_gl is not None else "(no Gaia match to compare)")
                    + "; the two catalogues may be picking out different objects, so inspect the images."
                )
        bullets.append(txt)
    elif ls.get("status") == "empty":
        bullets.append(
            f"- **Archival imaging (Legacy Survey DR10).** No Tractor source within {ls.get('radius_arcsec'):g} arcsec "
            f"({ls.get('n_results', 0)} source(s) elsewhere in the search box): the field may be outside the DR10 footprint or "
            "the counterpart fainter than the Tractor limit (negative evidence)."
        )
    elif ls.get("status") == "failed":
        bullets.append(
            "- **Archival imaging (Legacy Survey DR10).** The Data Lab query failed after retries; no statement about archival "
            "optical counterparts can be made (the failure is recorded as evidence, not as a non-detection)."
        )
    nea = svc.get("exoplanet_archive") or {}
    if nea.get("status") == "ok" and nea.get("nearest"):
        n = nea["nearest"]
        p = n["properties"]
        bullets.append(
            f"- **Known exoplanet host (NASA Exoplanet Archive).** The position lies {n['separation_arcsec']:.3f} arcsec from "
            f"{n['id']} around {p.get('hostname')} (P = {fmt_num(p.get('pl_orbper'))} d, depth = {fmt_num(p.get('pl_trandep'))} %, "
            f"Rp = {fmt_num(p.get('pl_rade'))} R_earth); the alert is coincident with a known confirmed planetary system."
        )
    elif nea.get("status") == "empty":
        bullets.append(
            f"- **Known exoplanet host (NASA Exoplanet Archive).** No confirmed planet host in pscomppars lies within "
            f"{nea.get('radius_arcsec'):g} arcsec (negative evidence); the position is not a known confirmed-planet system in "
            "the archive."
        )
    elif nea.get("status") == "failed":
        bullets.append(
            "- **Known exoplanet host (NASA Exoplanet Archive).** The Exoplanet Archive query failed; no statement about a known "
            "host can be made (the failure is recorded as evidence, not as a non-detection)."
        )
    mast = svc.get("mast") or {}
    if mast.get("status") == "ok" and mast.get("n_results"):
        m = mast.get("mast") or {}
        top = ", ".join(f"{c} {n}" for c, n in m.get("by_collection", [])[:8])
        bullets.append(
            f"- **Archival coverage (MAST).** {mast['n_results']} CAOM observation(s) have footprints overlapping the "
            f"{mast.get('radius_arcsec'):g} arcsec cone ({top}). These are archival observations of the field (wide-field survey "
            "images or nearby pointings), not detections of the alert source; no data products were downloaded in this run."
        )
    elif mast.get("status") == "empty":
        bullets.append(f"- **Archival coverage (MAST).** No MAST CAOM observation overlaps the {mast.get('radius_arcsec'):g} arcsec cone.")
    elif mast.get("status") == "failed":
        bullets.append(
            "- **Archival coverage (MAST).** Both Mast.Caom.Cone and the Mast.Caom.Filtered fallback failed; no statement about "
            "archival coverage can be made (the failure is recorded as evidence)."
        )
    if alert:
        scores = alert.get("classification_scores") or {}
        if scores:
            score_txt = ", ".join(
                f"{k} = {v:.3f}" + (" (not available)" if v < 0 else "") for k, v in sorted(scores.items())
            )
            bullets.append(
                f"- **Broker annotations.** Fink classifier scores carried by the alert: {score_txt}; selection tag "
                f"'{alert.get('source_tag') or 'n/a'}'. These are probabilistic broker outputs recorded as metadata, not "
                "classifications; the dossier does not use them to label the source."
            )
        bcm = alert.get("broker_crossmatches") or {}
        if bcm:
            bcm_txt = ", ".join(f"{k} = {v!r}" for k, v in sorted(bcm.items())[:8])
            txt = (
                f"- **Broker cross-match annotations.** The alert carries Fink's own annotations ({bcm_txt}). They are recorded "
                "verbatim and are not used as inputs to the independent archive queries above; where they disagree with the cone "
                "searches, treat the broker annotation as advisory and inspect the archive rows."
            )
            gaia_note = _broker_gaia_annotation_note(alert, gaia)
            if gaia_note:
                txt += " " + gaia_note
            bullets.append(txt)
        if not alert.get("has_sso_association"):
            bullets.append(
                "- **Solar System object.** " + pl.SOLAR_SYSTEM_NOT_QUERIED + ". This is recorded as 'not queried', not as a "
                "negative result."
            )
        else:
            bullets.append(
                f"- **Solar System object.** The alert carries ssObjectId {alert.get('ss_object_id')} (Rubin Solar System "
                "Processing association); following up the SSO link is left to projects/rubin_asteroids and is not queried here."
            )
        bullets.append(
            "- **What this dossier is and is not.** It is an evidence-backed positional cross-match: every archive answer, "
            "including empty ones, is preserved with its exact query, raw response and SHA-256. It is a triage starting point "
            "for follow-up (image inspection, light-curve extraction, spectroscopy), not a classification or a discovery."
        )
    else:
        bullets.append(
            "- **What this dossier is and is not.** Position-only mode: a positional cross-match of the given coordinates with "
            "Gaia DR3, Legacy Survey DR10, the NASA Exoplanet Archive and MAST. No alert metadata, epoch, flux or classifier "
            "score is assumed; it is a triage starting point, not a classification or a discovery."
        )
    return "\n".join(bullets)


def _broker_gaia_annotation_note(alert: dict[str, Any] | None, gaia_svc: dict[str, Any] | None) -> str:
    """Compare the broker's own Gaia DR3 annotation with this dossier's independent Gaia cone search."""
    if not alert or not gaia_svc:
        return ""
    bcm = alert.get("broker_crossmatches") or {}
    if "gaiadr3_DR3Name" not in bcm:
        return ""
    dr3 = bcm.get("gaiadr3_DR3Name")
    nearest = gaia_svc.get("nearest")
    if dr3 in (None, "", "Fail", "fail") and gaia_svc.get("status") == "ok" and nearest:
        return (f"Here the broker's Gaia DR3 annotation is {dr3!r} (no broker match), whereas the independent Gaia DR3 cone search "
                f"finds source_id {nearest['id']} at {nearest['separation_arcsec']:.3f} arcsec; the broker annotation and the cone "
                "search answer different questions (broker cross-match criteria vs a positional cone), so both are reported.")
    if dr3 and gaia_svc.get("status") == "empty":
        return (f"The broker's Gaia DR3 annotation is {dr3!r}, consistent with the empty Gaia DR3 cone search reported above.")
    return ""


def _build_results(dossier: dict[str, Any], run_id: str, source_keys: list[str],
                   evidence_ids: list[str] | None = None) -> dict[str, Any]:
    services = {s["service"]: pl.service_result(s) for s in dossier["services"]}
    return {
        "project": PROJECT,
        "run_id": run_id,
        "mode": dossier["mode"],
        "verdict": "alert_dossier_built",
        "target": dossier["target"],
        "alert": dossier["alert"],
        "time_normalisation": dossier["time_normalisation"],
        "services": services,
        "service_counts": dossier["counts"],
        "links": dossier["links"],
        "negatives": [{k: v for k, v in n.items() if k != "negative_id"} for n in dossier["negatives"]],
        "negative_ids": dossier["negative_ids"],
        "n_negatives": len(dossier["negatives"]),
        "not_queried": dossier["not_queried"],
        "caveats": dossier["caveats"],
        "evidence_ids": list(evidence_ids) if evidence_ids is not None else list(dossier["evidence_ids"]),
        "source_keys": sorted(set(source_keys)),
        "artifacts": {
            "report": "report.md", "report_json": "report.json", "evidence": "evidence.md",
            "evidence_register": "evidence.json", "negatives": "negatives.md", "negatives_registry": "negatives.json",
            "log": "log.md", "results": "results.json",
        },
    }


# =========================================================================== the pipeline run
def run(run_id: str | None = None, offline: bool = False, console: bool = True, *, ra: float | None = None,
        dec: float | None = None, alert_json: str | None = None, tag: str | None = None,
        radius_arcsec: float = pl.DEFAULT_RADIUS_ARCSEC) -> Path:
    """Build one dossier and write the full run directory.  Returns the path of ``report.md``."""
    # ---- validate inputs before creating any run directory
    if ra is not None or dec is not None:
        if ra is None or dec is None:
            raise ValueError("--ra and --dec must be given together")
        if alert_json is not None:
            raise ValueError("use either --ra/--dec or --alert-json, not both")
        ra, dec, radius = pl.validate_position(ra, dec, radius_arcsec)
        mode = "position"
    else:
        radius = pl.validate_position(0.0, 0.0, radius_arcsec)[2]
        mode = "alert-json" if alert_json is not None else "alert"

    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, "Alert-to-dossier service (Rubin/LSST alerts)", run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    nstore = NegativeStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    # ---- scientific question and context (mode-dependent)
    if mode == "position":
        question = (f"What is already known about the sky position RA {ra:.6f}, Dec {dec:+.6f} (ICRS): is there a Gaia DR3 "
                    f"or Legacy Survey DR10 counterpart within {radius:g} arcsec, is it a known exoplanet host, and which MAST "
                    "observations cover it?")
        targets = {"mode": "position", "ra": ra, "dec": dec, "radius_arcsec": radius, "frame": "ICRS"}
        sources = ["Gaia DR3 TAP (gaiadr3.gaia_source)", "NOIRLab Astro Data Lab TAP (ls_dr10.tractor)",
                   "NASA Exoplanet Archive TAP (pscomppars)", "MAST CAOM API (Mast.Caom.Cone)"]
        begin_keys = ["cone_search", "crossmatch_radius", "evidence_standard"]
    else:
        if mode == "alert":
            tag_name = tag or DEFAULT_TAG
            question = (f"What is already known about the sky position of the most recent Rubin/LSST alert selected by the Fink "
                        f"tag '{tag_name}': what is its epoch in UTC/TDB, is there a Gaia DR3 or Legacy Survey DR10 counterpart, "
                        "is it a known exoplanet host, and which MAST observations cover it?")
            targets = {"mode": "alert", "tag": tag_name, "radius_arcsec": radius}
            sources = ["Fink/LSST public API (/api/v1/tags -> Rubin alert packet)", "Gaia DR3 TAP (gaiadr3.gaia_source)",
                       "NOIRLab Astro Data Lab TAP (ls_dr10.tractor)", "NASA Exoplanet Archive TAP (pscomppars)",
                       "MAST CAOM API (Mast.Caom.Cone)"]
        else:
            question = (f"What is already known about the sky position of the saved Rubin/LSST alert in {alert_json}: what is its "
                        "epoch in UTC/TDB, is there a Gaia DR3 or Legacy Survey DR10 counterpart, is it a known exoplanet host, "
                        "and which MAST observations cover it?")
            targets = {"mode": "alert-json", "alert_json": str(alert_json), "radius_arcsec": radius}
            sources = ["Saved Fink/LSST alert JSON (local file)", "Gaia DR3 TAP (gaiadr3.gaia_source)",
                       "NOIRLab Astro Data Lab TAP (ls_dr10.tractor)", "NASA Exoplanet Archive TAP (pscomppars)",
                       "MAST CAOM API (Mast.Caom.Cone)"]
        begin_keys = ["rubin_lsst", "alert_packet", "cone_search", "crossmatch_radius", "evidence_standard"]

    log.begin(
        question,
        description=(
            "This project is an alert-to-dossier service for the Rubin era: starting from a Rubin/LSST alert packet (or an "
            "arbitrary sky position) it assembles, in one pass, the alert metadata, an explicit time normalisation from MJD(TAI) "
            "to UTC/TDB, the nearest Gaia DR3 and Legacy Survey DR10 sources, a check against known confirmed exoplanet hosts, "
            "and archival MAST coverage. Every archive answer is cached, hashed, cited as evidence and, when empty, recorded in "
            "the negative-evidence registry. The same code is exposed as a local HTTP API (--serve)."
        ),
        targets=targets, data_sources=sources,
        astronomer_context=(
            "Rubin/LSST alert packets are world-public difference-image detections streamed within about a minute of the "
            "exposure. For a follow-up astronomer the first questions are always the same: when exactly was this (in a scale "
            "comparable with other archives), is there a star or galaxy at this position, is it a known planet host, and does "
            "archival time-series or imaging data already exist? This pipeline answers those questions from authoritative "
            "catalogues and records what it did not find just as carefully as what it found."
        ),
        explanation_keys=begin_keys,
    )
    if offline:
        log.note("Offline mode: every HTTP response is served from the local HTTP cache (data/cache/alert_dossier/); no network requests are made.")

    try:
        alert: dict[str, Any] | None = None
        time_norm: dict[str, Any] | None = None
        ev_alert = None
        ev_time = None
        used_tag: str | None = None
        tag_entry: dict[str, Any] | None = None
        tags_payload: dict[str, Any] = {}
        attempts: list[dict[str, Any]] = []
        tags_url = f"{cm.FINK_API}/api/v1/tags"

        # ================================================================== 1. alert acquisition
        if mode == "alert":
            tag_name = tag or DEFAULT_TAG
            tags_resp = client.get(tags_url, timeout=60, cache_key="fink_tags_list")
            tags_resp.raise_for_status()
            tags_payload = tags_resp.json()
            if not isinstance(tags_payload, dict):
                raise RuntimeError(f"Fink /api/v1/tags returned an unexpected payload: {tags_resp.text[:200]!r}")
            tag_entry = tags_payload.get(tag_name) if isinstance(tags_payload.get(tag_name), dict) else None
            n_supported = sum(1 for v in tags_payload.values() if isinstance(v, dict) and v.get("API support"))
            if tag_entry is None:
                raise RuntimeError(f"Fink tag {tag_name!r} is not listed by /api/v1/tags; available tags: {sorted(tags_payload)}")
            if not tag_entry.get("API support"):
                raise RuntimeError(f"Fink tag {tag_name!r} is listed but not API-supported; choose another tag: "
                                   f"{sorted(k for k, v in tags_payload.items() if isinstance(v, dict) and v.get('API support'))}")
            ev_tags = store.add(
                f"Fink/LSST lists {len(tags_payload)} alert tags, {n_supported} of them API-supported; tag '{tag_name}' is "
                f"API-supported: {str(tag_entry.get('description', '')).strip()[:300]}",
                "fink_lsst", response=tags_resp, query={"endpoint": "/api/v1/tags"},
                excerpt=_j({"n_tags": len(tags_payload), "n_api_supported": n_supported, "selected_tag": tag_entry},
                           limit=1500),
                interpretation=(
                    "The tags endpoint is the broker's own registry of curated alert selections. Confirming that the demo tag is "
                    "marked 'API support': true shows that /api/v1/tags?tag=<tag> is a documented public query rather than a "
                    "guessed endpoint, and records the broker's definition of what the tag selects."
                ),
                caveats=("Tag definitions are maintained by Fink and can change; a tag selects alerts by broker-side cuts and is "
                         "a selection function, not a physical classification."),
                links=[pl.fink_portal_url()], tags=["fink", "rubin", "tags"], raw_name="fink_tags.json",
            )
            log.step(
                "fetch_alert_tags",
                "List the Fink/LSST alert tags and confirm the demo tag is served by the API",
                why=(
                    "Fink exposes curated selections ('tags') of the Rubin/LSST alert stream. Before fetching a demo alert we "
                    "confirm from the broker's own tag registry that the tag we intend to use is marked as API-supported, so the "
                    "demo uses a documented public endpoint rather than a guessed one, and we record what the tag is defined to select."
                ),
                how=f"GET {tags_url}; read the entry for tag '{tag_name}' (description and 'API support' flag).",
                inputs={"endpoint": tags_url, "requested_tag": tag_name},
                result={
                    "n_tags": len(tags_payload), "n_api_supported": n_supported, "tag": tag_name,
                    "api_support": tag_entry.get("API support"), "description": tag_entry.get("description"),
                    "all_tags": sorted(tags_payload.keys()),
                },
                interpretation=(
                    f"Fink lists {len(tags_payload)} tags, {n_supported} of them API-supported. '{tag_name}' is API-supported: "
                    f"{str(tag_entry.get('description', '')).strip()} The tag selects alerts by broker-side criteria, so membership "
                    "is a selection function, not a physical classification."
                ),
                caveats=[
                    "Tag definitions are maintained by Fink and may change over time.",
                    "A tag selects alerts by broker-side cuts; membership in a tag is not a classification of the source.",
                ],
                evidence=[ev_tags], links=[pl.fink_portal_url()], explanation_keys=["rubin_lsst", "alert_packet"],
            )

            # fetch the alert (fall back to other API-supported tags only when the user did not pin --tag)
            candidates = [tag_name] if tag is not None else [t for t in FALLBACK_TAGS if t != tag_name] + [tag_name]
            candidates = [tag_name] + [c for c in candidates if c != tag_name]
            alert_resp = None
            for cand_tag in candidates:
                if cand_tag != tag_name and not (isinstance(tags_payload.get(cand_tag), dict) and tags_payload[cand_tag].get("API support")):
                    continue
                resp = client.get(tags_url, params={"tag": cand_tag, "n": 1, "output-format": "json"},
                                  timeout=90, cache_key=f"fink_tag_{cand_tag}_n1")
                att: dict[str, Any] = {"tag": cand_tag, "status_code": resp.status_code, "bytes": resp.size}
                attempts.append(att)
                if not resp.ok:
                    att["error"] = f"HTTP {resp.status_code}"
                    continue
                try:
                    cand = pl.parse_alert_document(resp.content.decode("utf-8", errors="replace"), source_tag=cand_tag)
                except Exception as exc:  # noqa: BLE001
                    att["error"] = f"{type(exc).__name__}: {exc}"
                    continue
                alert, alert_resp, used_tag = cand, resp, cand_tag
                att["selected"] = True
                break
            if alert is None or alert_resp is None or used_tag is None:
                raise RuntimeError(f"Fink returned no usable alert for tag(s) {[a['tag'] for a in attempts]}: {attempts}")

            cls_txt = ", ".join(f"{k}={fmt_num(v, 4)}" for k, v in sorted(alert["classification_scores"].items())) or "none"
            alert_payload = alert_resp.json()
            n_returned = len(alert_payload) if isinstance(alert_payload, list) else 1
            ev_alert = store.add(
                f"Fink tag '{used_tag}' returns {n_returned} alert(s); selected diaObjectId {alert['dia_object_id']}, "
                f"diaSourceId {alert['dia_source_id']}, RA {alert['ra']:.6f}, Dec {alert['dec']:+.6f}, band {alert['band']}, "
                f"midpointMjdTai {alert['midpoint_mjd_tai']:.6f} (MJD TAI), psfFlux {fmt_num(alert['psf_flux_njy'], 6)} nJy "
                f"(SNR {fmt_num(alert['snr'], 4)}), classifier scores: {cls_txt}.",
                "fink_lsst", response=alert_resp,
                query={"tag": used_tag, "n": 1, "output-format": "json"},
                excerpt=_j(pl.select_first_alert(alert_payload), limit=1500),
                interpretation=(
                    "This is the alert packet itself: a Rubin/LSST difference-imaging detection of one diaSource. Its position "
                    "(ra, dec), epoch (midpointMjdTai, MJD TAI), band, PSF flux and SNR define the cone centre and the metadata of "
                    "the dossier; the f:-prefixed keys are values added by the Fink broker (classifier scores and its own "
                    "cross-match annotations), recorded as metadata rather than as facts about the source's nature."
                ),
                caveats=(
                    "Broker classifier scores are probabilistic and may be -1.0 when a classifier did not run; the alert is a "
                    "single-epoch difference-image detection whose reality and nature need independent vetting. Alert content is a "
                    "snapshot at emission time and can be revised by the broker later."
                ),
                links=[pl.fink_portal_url()], tags=["fink", "rubin", "alert", "alert-packet"],
                raw_name=f"fink_alert_{used_tag}.json",
            )
            log.step(
                "fetch_alert",
                f"Fetch the most recent alert for Fink tag '{used_tag}' and normalise its fields",
                why=(
                    "The alert packet is the primary input to the dossier. Rubin alert packets are flat dictionaries whose keys "
                    "carry a schema prefix: 'r:' for diaSource (difference-image) measurements, 'i:' for diaObject / previous-"
                    "detection history and 'f:' for values added by the Fink broker (classifier scores, cross-match annotations). "
                    "Extracting diaObjectId, diaSourceId, position, epoch, band and flux/SNR with a prefix-aware parser makes the "
                    "dossier robust to the exact key naming and to alerts exported by different broker endpoints."
                ),
                how=(f"GET {tags_url}?tag={used_tag}&n=1&output-format=json; parse the first record of the returned list with a "
                     "prefix-aware picker (r: -> i: -> f: -> bare); compute the AB magnitude from psfFlux (nJy) and the SNR from "
                     "psfFlux/psfFluxErr if the packet carries no snr key."),
                inputs={"tag": used_tag, "n": 1, "attempts": attempts},
                result=alert,
                interpretation=(
                    f"Selected alert diaSource {alert['dia_source_id']} (diaObject {alert['dia_object_id']}) at RA "
                    f"{alert['ra']:.6f}, Dec {alert['dec']:+.6f} (ICRS), band {alert['band']}, midpointMjdTai "
                    f"{alert['midpoint_mjd_tai']:.6f} (MJD TAI), PSF flux {fmt_num(alert['psf_flux_njy'], 6)} nJy "
                    f"(~{fmt_num(alert['psf_ab_mag'], 4)} AB mag) at SNR {fmt_num(alert['snr'], 4)}. "
                    + (f"The alert carries no ssObjectId, so it is not associated with a known Solar System object."
                       if not alert["has_sso_association"] else
                       f"The alert carries ssObjectId {alert['ss_object_id']} (Rubin Solar System Processing association).")
                    + " Fink classifier scores: "
                    + (", ".join(f"{k} = {fmt_num(v, 4)}" for k, v in sorted(alert["classification_scores"].items())) or "none")
                    + (f" (not available: {', '.join(alert['scores_not_available'])})" if alert["scores_not_available"] else "")
                    + ". These are probabilistic broker outputs recorded as metadata, not classifications."
                ),
                caveats=[
                    "Classifier scores are probabilistic; a score of -1.0 is Fink's sentinel for 'not available'.",
                    "psfFlux is a difference-image flux in nJy, not a calibrated total flux of a static source; the AB magnitude derived from it is approximate and ignores colour corrections.",
                    "The alert is a single-epoch detection; reality and nature require image inspection and light-curve vetting.",
                ],
                evidence=[ev_alert], links=[pl.fink_portal_url()],
                explanation_keys=["rubin_lsst", "alert_packet", "sso", "evidence_standard"],
            )
            ra, dec = alert["ra"], alert["dec"]
            target = pl.make_target(ra, dec, radius)

        elif mode == "alert-json":
            p = Path(str(alert_json))
            if not p.is_file():
                raise FileNotFoundError(f"alert JSON file not found: {alert_json}")
            raw = p.read_bytes()
            alert = pl.parse_alert_document(raw.decode("utf-8", errors="replace"))
            cls_txt = ", ".join(f"{k}={fmt_num(v, 4)}" for k, v in sorted(alert["classification_scores"].items())) or "none"
            ev_alert = store.add(
                f"Saved Fink/LSST alert from {p.name}: diaObjectId {alert['dia_object_id']}, diaSourceId {alert['dia_source_id']}, "
                f"RA {alert['ra']:.6f}, Dec {alert['dec']:+.6f}, band {alert['band']}, midpointMjdTai "
                f"{alert['midpoint_mjd_tai']:.6f} (MJD TAI), psfFlux {fmt_num(alert['psf_flux_njy'], 6)} nJy "
                f"(SNR {fmt_num(alert['snr'], 4)}), classifier scores: {cls_txt}.",
                "fink_lsst", raw_bytes=raw, raw_name=p.name, query={"file": p.name},
                excerpt=_j(pl.select_first_alert(raw.decode("utf-8", errors="replace")), limit=1500),
                interpretation=(
                    "This is a locally supplied copy of a Rubin/LSST alert packet (same schema as the Fink API response). It is "
                    "parsed with the same prefix-aware parser as a live alert, so the dossier built from it is identical in "
                    "structure to the demo run."
                ),
                caveats=(
                    "The alert was supplied as a local file; its provenance beyond the file contents is not verified here, and the "
                    "retrieval timestamp in the evidence record is when the file entered evidence, not when the alert was emitted."
                ),
                links=[pl.fink_portal_url()], tags=["fink", "rubin", "alert", "alert-packet", "local-file"],
            )
            log.step(
                "load_alert_json",
                f"Load and normalise the saved alert JSON ({p.name})",
                why=(
                    "Saved alert packets let an astronomer re-run the dossier on a specific alert after the live stream has moved "
                    "on. Parsing the file with the same prefix-aware parser as a live alert (r: -> i: -> f: -> bare keys) keeps "
                    "the dossier structure identical and records the file bytes as evidence."
                ),
                how=f"Read {p.name}, select the first alert record (list, single object or wrapper) and extract diaObjectId, diaSourceId, ra, dec, midpointMjdTai, band, psfFlux/psfFluxErr, SNR and f:clf_* classifier fields.",
                inputs={"file": str(alert_json), "bytes": len(raw)},
                result=alert,
                interpretation=(
                    f"Selected alert diaSource {alert['dia_source_id']} (diaObject {alert['dia_object_id']}) at RA "
                    f"{alert['ra']:.6f}, Dec {alert['dec']:+.6f} (ICRS), band {alert['band']}, midpointMjdTai "
                    f"{alert['midpoint_mjd_tai']:.6f} (MJD TAI), PSF flux {fmt_num(alert['psf_flux_njy'], 6)} nJy "
                    f"(~{fmt_num(alert['psf_ab_mag'], 4)} AB mag) at SNR {fmt_num(alert['snr'], 4)}. "
                    + ("The alert carries no ssObjectId (no known Solar System object association)."
                       if not alert["has_sso_association"] else f"The alert carries ssObjectId {alert['ss_object_id']}.")
                ),
                caveats=[
                    "The alert came from a local file; the dossier cannot verify how the file was obtained.",
                    "Classifier scores are probabilistic; a score of -1.0 is Fink's sentinel for 'not available'.",
                    "psfFlux is a difference-image flux in nJy; the derived AB magnitude is approximate.",
                ],
                evidence=[ev_alert], links=[pl.fink_portal_url()],
                explanation_keys=["rubin_lsst", "alert_packet", "sso", "evidence_standard"],
            )
            ra, dec = alert["ra"], alert["dec"]
            target = pl.make_target(ra, dec, radius)

        else:  # position-only mode
            target = pl.make_target(ra, dec, radius)
            log.step(
                "position_input",
                "Position-only mode: no alert metadata is used",
                why=(
                    "The dossier service also answers the question 'what is at this sky position?' for arbitrary coordinates, "
                    "without an alert. In this mode there is no diaSource, epoch, band, flux, classifier score or SSO "
                    "association, so the time-normalisation step and the alert-metadata sections are deliberately skipped "
                    "rather than filled with defaults."
                ),
                how=f"Use RA = {ra:.6f} deg, Dec = {dec:+.6f} deg (ICRS) and a {radius:g} arcsec cone for every archive query.",
                inputs={"ra": ra, "dec": dec, "radius_arcsec": radius, "frame": "ICRS"},
                result=target,
                interpretation=(
                    f"The dossier will be built for {pl.format_coords(ra, dec)} with a {radius:g} arcsec cone. No alert metadata, "
                    "time normalisation or Solar System object association is available or assumed in position-only mode."
                ),
                caveats=[
                    "Position-only mode makes no statement about any alert at this position.",
                    "The search epoch for the negative-evidence records is the date of this run, not an alert epoch.",
                ],
                explanation_keys=["cone_search", "crossmatch_radius", "evidence_standard"],
            )

        label = pl.target_label(target)

        # ================================================================== 2. time normalisation
        if alert is not None:
            time_norm = pl.normalise_alert_time(alert["midpoint_mjd_tai"])
            ev_time = store.add(
                f"Alert time normalisation: midpointMjdTai {time_norm['mjd_tai']:.9f} (MJD TAI) = JD {time_norm['tai_jd']:.9f} (TAI) "
                f"= JD {time_norm['utc_jd']:.9f} (UTC) = {time_norm['utc_iso']} UTC = JD {time_norm['tdb_jd']:.9f} (TDB) = "
                f"{time_norm['tdb_iso']} TDB; TAI - UTC = {time_norm['tai_minus_utc_s']:.3f} s, TT - UTC = "
                f"{time_norm['tt_minus_utc_s']:.6f} s, TDB - UTC = {time_norm['tdb_minus_utc_s']:.6f} s.",
                "astropy", raw_bytes=json.dumps(to_jsonable(time_norm), indent=2).encode("utf-8"),
                raw_name="time_normalisation.json",
                query={"mjd_tai": time_norm["mjd_tai"], "conversion": time_norm["conversion"]},
                excerpt=_j(time_norm, limit=1200),
                interpretation=(
                    "Rubin/Fink alert times are MJD on the TAI scale, which has no leap seconds; most other archives use UTC or "
                    "TDB. Converting explicitly gives the alert epoch in each scale and records the offsets at this epoch, so "
                    "the alert can be compared with UTC-tagged observations (MAST, MPC, Legacy Survey mjd_min/mjd_max) and "
                    "TDB ephemerides (JPL Horizons, BJD) without a silent 37 s error."
                ),
                caveats=(
                    "Conversions use astropy.time via astroscout_core.time_audit with built-in leap-second and TDB models; the "
                    "TDB-TT term is periodic (about 1.7 ms amplitude) and is evaluated at this epoch. Future leap seconds would "
                    "change TAI-UTC for later epochs."
                ),
                links=["https://docs.astropy.org/en/stable/time/"], tags=["time", "tai", "utc", "tdb", "astropy"],
            )
            log.step(
                "normalise_time",
                "Normalise the alert epoch from MJD(TAI) to UTC and TDB",
                why=(
                    "Rubin/Fink alert times (midpointMjdTai) are in MJD on the TAI scale, which has no leap seconds. Archives "
                    "compare epochs in UTC (MAST, MPC, Legacy Survey mjd_min/mjd_max) or TDB (JPL Horizons, BJD ephemerides). "
                    "Ignoring the 37 s TAI-UTC offset shifts the epoch and therefore any moving-object ephemeris or time-tagged "
                    "match; making the conversion explicit and recording the offsets at this epoch keeps the dossier comparable "
                    "with every other archive."
                ),
                how=("JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = astroscout_core.time_audit.tai_to_utc_jd(JD TAI); JD(TDB) = "
                     "utc_to_tdb_jd(JD UTC); offsets from scale_offsets_seconds(JD UTC). Implemented with astropy.time."),
                inputs={"midpoint_mjd_tai": alert["midpoint_mjd_tai"]},
                result=time_norm,
                interpretation=(
                    f"MJD(TAI) {time_norm['mjd_tai']:.9f} = JD(UTC) {time_norm['utc_jd']:.9f} = {time_norm['utc_iso']} UTC = "
                    f"JD(TDB) {time_norm['tdb_jd']:.9f} = {time_norm['tdb_iso']} TDB. At this epoch TAI - UTC = "
                    f"{time_norm['tai_minus_utc_s']:.3f} s, TT - UTC = {time_norm['tt_minus_utc_s']:.6f} s and TDB - UTC = "
                    f"{time_norm['tdb_minus_utc_s']:.6f} s (TDB - TT = {time_norm['tdb_minus_tt_ms']:+.3f} ms). Using the raw "
                    f"MJD(TAI) as if it were UTC would place the alert {time_norm['tai_minus_utc_s']:.1f} s too late."
                ),
                caveats=[
                    "The TDB-TT term is periodic (about 1.7 ms amplitude) and is evaluated at this epoch.",
                    "TAI-UTC is 37 s for epochs since 2017-01-01; a future leap second would change it for later alerts.",
                    "Calendar ISO strings are printed to millisecond precision by astropy; the JD values carry the full precision.",
                ],
                evidence=[ev_time], links=["https://docs.astropy.org/en/stable/time/"],
                explanation_keys=["rubin_lsst", "alert_packet"],
            )
            epoch_or_date = (f"{time_norm['utc_iso']} UTC (alert midpointMjdTai; TAI - UTC = "
                             f"{time_norm['tai_minus_utc_s']:.3f} s)")
        else:
            epoch_or_date = f"{_today_utc()} (search date; position-only mode)"

        # ================================================================== 3. archive queries
        pos_slug = pl.position_slug(ra, dec, radius)
        services = run_all_services(client, ra=ra, dec=dec, radius_arcsec=radius, label=label,
                                    epoch_or_date=epoch_or_date, pos_slug=pos_slug, store=store, nstore=nstore)
        svc_gaia = services[0]
        if time_norm is not None and svc_gaia.get("nearest"):
            svc_gaia["epoch_propagation"] = pl.gaia_epoch_propagation(time_norm, svc_gaia["nearest"], ra, dec)
        for svc in services:
            _log_service_step(log, svc, key=SERVICE_LOG_KEYS[svc["service"]], label=label)

        # ================================================================== 4. dossier
        dossier = pl.assemble_dossier(target, services, alert=alert, time_norm=time_norm)
        counts = dossier["counts"]
        log.step(
            "assemble_dossier",
            f"Assemble the alert dossier for {label}",
            why=(
                "A dossier gathers every archive's answer for one alert into a single, auditable record: per service the status "
                "(ok / empty / failed), how many rows came back, the nearest counterpart with its angular separation, key "
                "properties and a clickable link. Presenting all archives together shows which counterparts agree, which "
                "catalogues simply do not cover this kind of source, and which queries failed."
            ),
            how="Sort the per-service records into the standard order, summarise status counts, collect negative-evidence ids, caveats and public links.",
            inputs={"target": target, "alert_diaSourceId": alert.get("dia_source_id") if alert else None},
            result={
                "counts": counts,
                "nearest_matches": dossier["nearest_matches"],
                "negatives": dossier["negatives"],
                "links": dossier["links"],
                "dossier_table": pl.dossier_table_markdown(dossier),
            },
            interpretation=(
                f"For {label} the dossier attempted {counts['total']} archive services: {counts['ok']} returned at least one match, "
                f"{counts['empty']} responded with zero matches, {counts['failed']} failed and {len(dossier['negatives'])} "
                f"non-detection(s) were recorded in the negative-evidence registry ({', '.join(dossier['negative_ids']) or 'none'}). "
                + pl.dossier_summary_text(dossier)
            ),
            caveats=dossier["caveats"],
            evidence=dossier["evidence_ids"],
            links=[dossier["links"]["fink_portal"], dossier["links"]["legacysurvey_viewer"]],
            explanation_keys=["cone_search", "crossmatch_radius", "evidence_standard", "caveats_general"],
        )

        # ================================================================== 5. report
        nstore.save()

        rep = ReportBuilder(PROJECT, _report_title(mode, alert, ra, dec, used_tag), run_dir, log, store)
        rep.summary(_summary_md(dossier))

        findings_rows: list[list[Any]] = []
        for s in dossier["services"]:
            nearest = s.get("nearest") or {}
            if s["service"] == "mast":
                near_txt = (f"nearest field centre: {nearest.get('id')} ({nearest['properties'].get('obs_collection')})"
                            if nearest else "—")
                sep_txt = f"{nearest['separation_arcsec']:.1f} (field centre)" if nearest else "—"
            else:
                near_txt = str(nearest.get("id")) if nearest else "—"
                sep_txt = f"{nearest['separation_arcsec']:.3f}" if nearest else "—"
            if s["status"] == "ok":
                note = pl.service_property_line(s)
            elif s["status"] == "empty" and s.get("negative"):
                note = "non-detection recorded as negative evidence" + (f" ({s['negative_id']})" if s.get("negative_id") else "")
            elif s["status"] == "failed":
                note = "query failed (recorded as evidence; not a non-detection)"
            else:
                note = pl.service_brief(s).split(": ", 1)[-1]
            findings_rows.append([s["label"], s["status"], f"{s['n_matches']} / {s['n_results']}", near_txt, sep_txt, note])
        rep.findings_table(["Service", "Status", "Matches / rows", "Nearest", "Sep (arcsec)", "Key properties / note"],
                           findings_rows)

        svc_map = {s["service"]: s for s in dossier["services"]}

        # ---- alert metadata
        if alert:
            cls_rows = _classifier_rows(alert)
            cls_md = (md_table(["Classifier (f:clf_*)", "Class index", "Score", "Note"], cls_rows) if cls_rows
                      else "_No f:clf_* classifier fields are present in this alert._")
            rep.section(
                "Alert metadata (Fink/LSST alert packet)",
                md_table(["Field", "Value"], _alert_metadata_rows(alert))
                + "\n\n**Broker classifier scores** (probabilistic outputs recorded as metadata, not classifications)\n\n"
                + cls_md
                + "\n\n" + explain("rubin_lsst").markdown() + "\n\n" + explain("alert_packet").markdown()
                + "\n\n" + explain("sso").markdown(),
            )
            if alert.get("broker_crossmatches"):
                bcm_rows = [[f"f:xm_{k}", v] for k, v in sorted(alert["broker_crossmatches"].items())]
                broker_note = _broker_gaia_annotation_note(alert, svc_map["gaia_archive"])
                rep.section(
                    "Broker cross-match annotations carried by the alert",
                    md_table(["Fink annotation (f:xm_*)", "Value"], bcm_rows)
                    + "\n\nThese are Fink's own cross-match annotations attached at alert-emission time (e.g. `Fail` means the "
                    "broker's cross-match did not return a match). They are recorded verbatim and are **not** used as inputs to the "
                    "independent archive queries below; compare them with the dossier table, and treat broker annotations as "
                    "advisory." + (f" {broker_note}" if broker_note else ""),
                )
        else:
            rep.section(
                "Alert metadata",
                "**Position-only mode.** No alert metadata was supplied, so this dossier has no diaObjectId, diaSourceId, band, "
                "flux/SNR, broker classifier score or SSO association. The dossier is a pure positional cross-match of the given "
                "RA/Dec.",
            )

        # ---- time normalisation
        if time_norm:
            rep.section(
                "Time normalisation (MJD TAI -> UTC / TDB)",
                md_table(["Quantity", "Value", "Note"], pl.time_table_rows(time_norm))
                + f"\n\nEvidence: {ev_time.link_md()}. The 37 s TAI-UTC offset matters whenever alert epochs are compared with "
                "UTC-based archives (MAST, MPC, Legacy Survey mjd_min/mjd_max) or TDB-based ephemerides (JPL Horizons, BJD): "
                "using MJD(TAI) as if it were UTC would shift the epoch by 37 s.",
            )

        # ---- dossier table + per-service detail
        rep.section(
            "Dossier: per-service results",
            pl.dossier_table_markdown(dossier)
            + "\n\n*Matches / rows* = rows inside the search radius / raw rows returned by the archive. Separations are great-circle "
            "angles from the search centre. For MAST, rows are observations whose footprint overlaps the cone and the separation is "
            "that of the observation's field centre. Links: "
            + " · ".join(f"[{k}]({v})" for k, v in dossier["links"].items())
            + "\n\n" + explain("cone_search").markdown() + "\n\n" + explain("crossmatch_radius").markdown(),
        )

        rep.section("Gaia DR3 counterparts", _gaia_section_md(svc_map["gaia_archive"]), level=3)
        rep.section("Legacy Survey DR10 Tractor sources", _legacy_section_md(svc_map["datalab"]), level=3)
        rep.section("Known exoplanet host check (NASA Exoplanet Archive)", _nea_section_md(svc_map["exoplanet_archive"]), level=3)
        rep.section("MAST observation coverage", _mast_section_md(svc_map["mast"]), level=3)

        # ---- negative-evidence registry
        rep.section(
            "Negative-evidence registry (this run)",
            nstore.markdown()
            + "\n\nEach record above is a search that returned **zero** matches inside the cone. It stores the exact query URL, the "
            "search centre (ICRS), radius, epoch/date, a byte-exact copy of the raw empty response with its SHA-256, and a "
            "completeness note stating what the non-detection does and does not imply. Failed queries are never recorded as "
            "non-detections.",
        )

        # ---- interpretation, limitations, reproduction
        rep.section("Interpretation for astronomers", _interpretation_md(dossier))
        rep.limitations([
            "This dossier is a positional cross-match and triage product: it makes no classification or discovery claim, and a "
            "match (or non-match) is not proof of physical association or absence.",
            "Broker classifier scores and tags are probabilistic Fink outputs recorded as metadata; a score of -1.0 means the "
            "classifier did not run / is not applicable.",
            "Gaia DR3 positions refer to epoch J2016.0 (separation at J2016.0 is quoted first; linear proper-motion propagation to "
            "the alert epoch is a secondary diagnostic without perspective acceleration or parallax). The Gaia TAP query is capped "
            f"at TOP {pl.GAIA_TOP} rows without ORDER BY distance.",
            "Legacy Survey DR10 is static coadd imaging from an earlier epoch with no Galactic-plane coverage; a missing source can "
            "mean outside-footprint rather than faint. Data Lab TAP is slow and occasionally fails; failures are recorded, not "
            "hidden.",
            "NASA Exoplanet Archive pscomppars lists confirmed planets only and stores host-star coordinates; no match does not "
            "exclude unconfirmed candidates or planets outside the cone.",
            "MAST CAOM rows are archival observations whose footprints overlap the cone (including wide-field survey images not "
            "targeted at this position); no data products were downloaded or analysed, and counts are observation-level rows.",
            "Alert metadata, fluxes and times are taken verbatim from the Fink alert payload at retrieval time; alerts can be "
            "revised by the broker, and the PSF flux is a difference-image flux, not a calibrated total flux.",
            "No Solar System object cross-match (SBDB/MPC) is performed for a generic sky position; absence of ssObjectId in the "
            "alert is recorded as 'not queried', not as a negative result.",
        ])
        rep.reproduction([
            "`python projects/alert_dossier/run.py` builds the demo dossier from the most recent Fink/LSST alert for the default "
            "tag (add `--offline` to reuse cached HTTP responses; `--tag TAG` selects another Fink tag).",
            "`python projects/alert_dossier/run.py --ra RA --dec DEC --radius 15` builds a position-only dossier; "
            "`--alert-json FILE` builds one from a saved alert JSON.",
            "`python projects/alert_dossier/run.py --serve 8765` exposes the same queries as `GET /health` and "
            "`GET /dossier?ra=<deg>&dec=<deg>&radius=<arcsec>`.",
            "`python -m pytest projects/alert_dossier/tests -q` runs the synthetic unit tests and the HTTP API tests.",
            "`python scripts/replay_run.py --project alert_dossier` re-executes the pipeline from `evidence_raw/` and compares "
            "`results.json` field by field; `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.",
        ])

        # ---- results + write
        results = _build_results(dossier, run_id, [r.source_key for r in store.records], evidence_ids=store.ids())
        write_json(run_dir / "results.json", results)
        rep.add_json("verdict", "alert_dossier_built")
        rep.add_json("negatives", dossier["negatives"])
        rep.add_json("not_queried", dossier["not_queried"])
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why=(
                "A dossier is only useful if an astronomer can audit how it was derived. The report embeds the alert metadata, "
                "the time normalisation, the per-service tables, the negative-evidence registry (URLs, retrieval times, raw file "
                "paths and SHA-256 hashes) and the interpretation alongside the full evidence register."
            ),
            how=("ReportBuilder writes report.md, report.json and copies the report to reports/alert_dossier.md; results.json "
                 "holds the deterministic alert, time-normalisation and per-service records; negatives.json/.md hold the "
                 "negative-evidence registry."),
            outputs={"report": "report.md", "report_json": "report.json", "evidence": "evidence.md", "negatives": "negatives.md",
                     "log": "log.md", "results": "results.json"},
            result={"verdict": "alert_dossier_built", "mode": dossier["mode"], "service_counts": counts,
                    "negative_ids": dossier["negative_ids"], "n_negatives": len(dossier["negatives"])},
            interpretation=(
                "The report is self-contained: findings table, alert metadata, time normalisation, per-service tables, the "
                "negative-evidence registry and the full evidence register (exact queries, retrieval times, raw files, SHA-256 "
                "hashes) are in one document, so every statement can be traced to bytes and URLs."
            ),
            caveats=[
                "The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.",
                "Interpretation text is generated from the computed values; if the underlying archive responses change, re-run rather than editing the report.",
            ],
            evidence=store.records,
        )

        log.finish(
            "completed",
            summary=(
                (f"Alert diaSource {alert['dia_source_id']} at RA {alert['ra']:.6f}, Dec {alert['dec']:+.6f}; "
                 f"UTC {time_norm['utc_iso']}; " if alert and time_norm else f"Position {label}; ")
                + pl.dossier_summary_text(dossier)
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "negative-evidence registry": "negatives.md",
                       "run log": "log.md", "results": "results.json"},
            next_steps=[
                "Inspect the Legacy Survey viewer cutout and the Rubin difference image at the alert position before drawing any conclusion about the source's nature.",
                "For a candidate stellar counterpart, check the Gaia proper-motion-propagated position and the alert centroid; for a transient, request spectroscopy or multi-epoch photometry.",
                "Call the local API (python run.py --serve PORT) from a broker or follow-up tool to build dossiers for new alerts on demand.",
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
            nstore.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


# =========================================================================== report section helpers
def _report_title(mode: str, alert: dict[str, Any] | None, ra: float | None, dec: float | None,
                  used_tag: str | None) -> str:
    if alert and mode == "alert":
        return (f"Alert dossier - Rubin/LSST alert diaSource {alert['dia_source_id']} (diaObject {alert['dia_object_id']}) "
                f"from Fink tag '{used_tag}'")
    if alert and mode == "alert-json":
        return f"Alert dossier - saved Rubin/LSST alert diaSource {alert['dia_source_id']} (diaObject {alert['dia_object_id']})"
    return f"Alert dossier - position-only cross-match at RA {float(ra):.6f}, Dec {float(dec):+.6f} (ICRS)"


def _gaia_section_md(svc: dict[str, Any]) -> str:
    lines: list[str] = []
    if svc["status"] == "ok":
        rows = []
        for m in svc["matches"]:
            p = m["properties"]
            rows.append([m["id"], f"{m['separation_arcsec']:.3f}", f"{m['ra']:.6f}", f"{m['dec']:+.6f}",
                         fmt_num(p.get("phot_g_mean_mag"), 4), fmt_num(p.get("bp_rp"), 3),
                         f"{fmt_num(p.get('parallax'), 3)} +/- {fmt_num(p.get('parallax_error'), 3)}",
                         fmt_num(p.get("pmra"), 3), fmt_num(p.get("pmdec"), 3), fmt_num(p.get("ruwe"), 3)])
        lines.append(md_table(["source_id", "Sep (arcsec)", "RA (deg)", "Dec (deg)", "G (mag)", "BP-RP",
                               "Parallax (mas)", "pmRA (mas/yr)", "pmDec (mas/yr)", "RUWE"], rows))
        ep = svc.get("epoch_propagation")
        if ep:
            lines.append("")
            lines.append(
                f"**Proper-motion propagation to the alert epoch.** Linear propagation of the nearest source from the Gaia DR3 "
                f"reference epoch J{ep['gaia_epoch_year']:.1f} (JD {ep['gaia_epoch_jd']:.1f}) to the alert epoch "
                f"(dt = {ep['dt_yr']:+.3f} yr, total proper motion {ep['displacement_mas']:.1f} mas) gives RA "
                f"{ep['ra_at_alert_epoch']:.7f}, Dec {ep['dec_at_alert_epoch']:+.7f}, i.e. a separation of "
                f"**{ep['separation_at_alert_epoch_arcsec']:.3f} arcsec** from the alert position at the alert epoch "
                f"(versus {svc['nearest']['separation_arcsec']:.3f} arcsec at J{ep['gaia_epoch_year']:.1f}). This is a "
                "diagnostic only: no perspective acceleration or parallax is applied, and the alert centroid has its own uncertainty."
            )
    elif svc["status"] == "empty":
        lines.append(
            f"**No Gaia DR3 source within {svc.get('radius_arcsec'):g} arcsec.** The empty response is recorded in the "
            "negative-evidence registry" + (f" as `{svc['negative_id']}`." if svc.get("negative_id") else " (API mode: no registry file).")
        )
    else:
        lines.append(f"**Gaia query failed:** {svc.get('error')}")
    lines.append("")
    lines.append("Link: <" + pl.gaia_archive_url() + ">. " + explain("gaia_astrometry").markdown() + " " + explain("ruwe").markdown())
    return "\n".join(lines)


def _legacy_section_md(svc: dict[str, Any]) -> str:
    lines: list[str] = []
    if svc["status"] == "ok":
        rows = []
        for m in svc["matches"]:
            p = m["properties"]
            rows.append([m["id"], f"{m['separation_arcsec']:.2f}", f"{m['ra']:.6f}", f"{m['dec']:+.6f}", p.get("type"),
                         fmt_num(p.get("mag_g"), 4), fmt_num(p.get("mag_r"), 4), fmt_num(p.get("mag_i"), 4),
                         fmt_num(p.get("mag_z"), 4), p.get("brickname"),
                         f"{fmt_num(p.get('mjd_min'), 6)} - {fmt_num(p.get('mjd_max'), 6)}"])
        lines.append(md_table(["ls_id", "Sep (arcsec)", "RA (deg)", "Dec (deg)", "Type", "g", "r", "i", "z", "Brick",
                               "Coadd MJD range (UTC)"], rows))
        lines.append("")
        lines.append(f"{svc.get('n_results', 0)} Tractor row(s) were returned in the RA/Dec search box and {svc.get('n_matches', 0)} "
                     f"lie within {svc.get('radius_arcsec'):g} arcsec. The viewer link opens the DR10 griz layer at the alert position; "
                     "each row's link opens the viewer at that source.")
    elif svc["status"] == "empty":
        lines.append(
            f"**No Legacy Survey DR10 Tractor source within {svc.get('radius_arcsec'):g} arcsec** ({svc.get('n_results', 0)} "
            "source(s) returned elsewhere in the search box). The empty result is recorded in the negative-evidence registry"
            + (f" as `{svc['negative_id']}`." if svc.get("negative_id") else " (API mode: no registry file).")
        )
    else:
        lines.append(f"**Legacy Survey DR10 (Data Lab TAP) query failed:** {svc.get('error')}")
    lines.append("")
    lines.append(f"Viewer: <{svc.get('link') or pl.legacysurvey_viewer_url(0, 0)}>. " + explain("legacy_survey_dr10").markdown()
                 + " " + explain("tractor").markdown())
    return "\n".join(lines)


def _nea_section_md(svc: dict[str, Any]) -> str:
    lines: list[str] = []
    if svc["status"] == "ok":
        rows = []
        for m in svc["matches"]:
            p = m["properties"]
            rows.append([m["id"], p.get("hostname"), f"{m['separation_arcsec']:.3f}", fmt_num(p.get("pl_orbper"), 5),
                         fmt_num(p.get("pl_trandep"), 4), fmt_num(p.get("pl_trandur"), 4), fmt_num(p.get("pl_rade"), 4),
                         fmt_num(p.get("sy_vmag"), 4), p.get("discoverymethod"),
                         f"[overview]({pl.nea_overview_url(m['id'])})"])
        lines.append(md_table(["Planet (pl_name)", "Host", "Sep (arcsec)", "Period (d)", "Depth (%)", "Duration (h)",
                               "Rp (R_earth)", "V (mag)", "Discovery method", "Link"], rows))
    elif svc["status"] == "empty":
        lines.append(
            f"**No confirmed exoplanet host within {svc.get('radius_arcsec'):g} arcsec.** pscomppars returned zero rows for the "
            "cone; the non-detection is recorded in the negative-evidence registry"
            + (f" as `{svc['negative_id']}`." if svc.get("negative_id") else " (API mode: no registry file).")
        )
    else:
        lines.append(f"**NASA Exoplanet Archive query failed:** {svc.get('error')}")
    lines.append("")
    lines.append(f"Archive: <{pl.nea_overview_url()}>. Query: `{svc.get('query')}`")
    return "\n".join(lines)


def _mast_section_md(svc: dict[str, Any]) -> str:
    lines: list[str] = []
    m = svc.get("mast") or {}
    if svc["status"] == "ok":
        coll_rows = [[c, n] for c, n in m.get("by_collection", [])]
        lines.append("**Observations by collection**\n\n" + md_table(["obs_collection", "Observations"], coll_rows))
        ex_rows = []
        for e in m.get("examples", []):
            ex_rows.append([e.get("obs_id"), e.get("obs_collection"), e.get("instrument_name"), e.get("target_name"),
                            fmt_num(e.get("t_exptime"), 5), e.get("dataproduct_type"),
                            fmt_num(e.get("t_min"), 8), fmt_num(e.get("t_max"), 8),
                            fmt_num(e.get("separation_arcsec"), 5)])
        lines.append("")
        lines.append(f"**Nearest distinct observations** ({svc.get('n_results', 0)} CAOM rows overlap the cone; field-centre "
                     "separation from the alert position)\n\n"
                     + md_table(["obs_id", "Collection", "Instrument", "Target", "Exptime (s)", "Product", "t_min (MJD)", "t_max (MJD)",
                                 "Field-centre sep (arcsec)"], ex_rows))
        lines.append("")
        lines.append(f"Service used: `{svc.get('service_used')}`. Counts are observation-level CAOM rows whose footprint overlaps the "
                     f"{svc.get('radius_arcsec'):g} arcsec cone; wide-field images (TESS FFIs, PS1 skycells, ...) overlap the cone "
                     "without being targeted at this position.")
    elif svc["status"] == "empty":
        lines.append(f"**No MAST CAOM observation overlaps the {svc.get('radius_arcsec'):g} arcsec cone.**")
    else:
        lines.append(f"**MAST CAOM query failed:** {svc.get('error')}")
    lines.append("")
    lines.append(f"Portal: <{pl.mast_portal_url()}>")
    return "\n".join(lines)


# =========================================================================== CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="use only cached HTTP responses")
    ap.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
    ap.add_argument("--no-console", action="store_true", help="do not print progress to the console")
    ap.add_argument("--ra", type=float, default=None, help="ICRS right ascension in degrees (position-only mode; requires --dec)")
    ap.add_argument("--dec", type=float, default=None, help="ICRS declination in degrees (position-only mode; requires --ra)")
    ap.add_argument("--alert-json", default=None, metavar="FILE", help="build the dossier from a saved Fink alert JSON file")
    ap.add_argument("--tag", default=None, help=f"Fink tag used to fetch the demo alert (default: {DEFAULT_TAG})")
    ap.add_argument("--radius", type=float, default=pl.DEFAULT_RADIUS_ARCSEC,
                    help=f"cone-search radius in arcsec (default {pl.DEFAULT_RADIUS_ARCSEC:g}; "
                         f"{pl.MIN_RADIUS_ARCSEC:g}-{pl.MAX_RADIUS_ARCSEC:g})")
    ap.add_argument("--serve", type=int, default=None, metavar="PORT",
                    help="start the local HTTP API on PORT (use 0 for an ephemeral port) and run until interrupted")
    args = ap.parse_args(argv)

    if args.serve is not None:
        if args.ra is not None or args.dec is not None or args.alert_json is not None or args.tag is not None:
            ap.error("--serve cannot be combined with --ra/--dec/--alert-json/--tag")
        if args.run_id is not None:
            ap.error("--serve does not write a run directory and cannot be combined with --run-id")
        serve(args.serve, offline=args.offline)
        return 0

    if (args.ra is None) != (args.dec is None):
        ap.error("--ra and --dec must be given together")
    if args.alert_json is not None and args.ra is not None:
        ap.error("use either --ra/--dec or --alert-json, not both")
    try:
        run(args.run_id, offline=args.offline, console=not args.no_console, ra=args.ra, dec=args.dec,
            alert_json=args.alert_json, tag=args.tag, radius_arcsec=args.radius)
    except ValueError as exc:
        ap.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
