#!/usr/bin/env python
"""AstroScout crossmatch hub: object dossiers and the master candidate ledger.

Given a sky position (or a named planet / asteroid) the hub queries every archive
used by the other AstroScout projects in one pass -- NASA Exoplanet Archive, Gaia
DR3, Hipparcos-2 (VizieR), Legacy Survey DR10 (Data Lab), Fink/LSST alerts, MAST,
and for Solar System objects JPL SBDB, JPL Horizons, the Minor Planet Center and
Fink SSO -- records every query as evidence with astronomer explanations, and
writes an object dossier.  It also aggregates the latest ``results.json`` of every
other project into a master candidate ledger.

Subcommands (default: ``demo``):
    python projects/crossmatch_hub/run.py [demo]
    python projects/crossmatch_hub/run.py cone --ra 217.3266477 --dec -3.4444994 --radius 20
    python projects/crossmatch_hub/run.py dossier --name "WASP-39 b"
    python projects/crossmatch_hub/run.py dossier --name "Ceres"
    python projects/crossmatch_hub/run.py ledger

The hub is a cross-reference and triage tool: positional matches are candidates
with a quoted separation, not discoveries.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import (  # noqa: E402
    PROJECTS_DIR, REPORTS_DIR, RUNS_DIR, EvidenceStore, HttpClient, ReportBuilder, RunLogger,
    ensure_dir, fmt_num, md_table, new_run_dir, new_run_id, rel, slugify, to_jsonable, utc_now, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "crossmatch_hub"
PREFIX = "HUB"
TITLE_DEMO = "Crossmatch hub — object dossiers for WASP-39 b and (433) Eros, and the master candidate ledger"
TITLE_CONE = "Crossmatch hub — sky-cone object dossier"
TITLE_LEDGER = "Crossmatch hub — master candidate ledger"

DEFAULT_RADIUS_ARCSEC = pl.DEFAULT_RADIUS_ARCSEC
FINK_N = 20
HORIZONS_START = "2026-12-01"
HORIZONS_STOP = "2026-12-02"
HORIZONS_STEP = "1d"
HORIZONS_QUANTITIES = "1,20,24"
EPOCH_LABEL = "2026-12-01T00:00 UTC"

DEMO_EXOPLANET = {
    "name": "WASP-39 b", "host": "WASP-39", "ra": 217.3266477, "dec": -3.4444994,
    "radius_arcsec": 20.0, "kind": "exoplanet_host",
}
DEMO_ASTEROID = {"name": "433 Eros", "designation": "433", "radius_arcsec": 20.0, "kind": "asteroid"}

# --------------------------------------------------------------------------- astronomer-facing text per service
SERVICE_ACTION: dict[str, str] = {
    "exoplanet_archive": "cone search for confirmed planets and their host stars",
    "gaia_archive": "cone search for the nearest Gaia DR3 source(s)",
    "hip2_catalog": "cone search for a Hipparcos-2 counterpart",
    "datalab": "box + angular-separation search for Legacy Survey DR10 Tractor sources",
    "fink_lsst": "conesearch for Rubin/LSST alerts",
    "mast": "CAOM cone search for observations",
    "jpl_sbdb": "resolve the asteroid designation, orbit and physical parameters",
    "jpl_horizons": f"predict the geocentric astrometric position for {EPOCH_LABEL}",
    "mpc": "count archived OBS80 astrometric observations",
    "fink_sso": "query Rubin/LSST Solar System detections for the designation",
    "desi": "record that DESI DR1 is not queried",
}

SERVICE_WHY: dict[str, str] = {
    "exoplanet_archive": (
        "The NASA Exoplanet Archive's pscomppars table is the authoritative list of confirmed exoplanets and their "
        "host-star positions. A cone query tells us whether this sky position is a known planetary system and supplies "
        "the planet's period, transit depth, duration and radius, anchoring the dossier to a vetted reference rather "
        "than to a bare coordinate."
    ),
    "gaia_archive": (
        "Gaia DR3 provides the most precise optical positions, parallaxes, proper motions and astrometric-quality "
        "indicators (RUWE) available for stars at this position. Matching the cone centre to the nearest Gaia source "
        "identifies the stellar counterpart and tests whether its astrometry is consistent with a single star "
        "(RUWE <= 1.4) or hints at an unresolved companion."
    ),
    "hip2_catalog": (
        "Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25) used by the hipparcos_astrometry "
        "project for long-baseline proper-motion anomalies. Checking it here tells us whether a Hipparcos counterpart "
        "exists; most faint planet hosts (V > 9) are absent, which is itself useful to record honestly."
    ),
    "datalab": (
        "The Legacy Survey DR10 Tractor catalogue is the ground-based optical imaging counterpart used by the "
        "legacysurvey_asteroids project. A small positional search gives the nearest optical sources and their griz "
        "photometry, showing what the field looks like in deep imaging and providing an independent cross-check on "
        "the Gaia position."
    ),
    "fink_lsst": (
        "Fink is the public broker for Rubin/LSST difference-imaging alerts (the rubin_asteroids project's data "
        "source). A conesearch at the position checks whether any alert (transient, variable or moving object) has "
        "been reported there; alerts are time-domain events, so an empty result is common and must be reported as such."
    ),
    "mast": (
        "MAST is the archive of TESS, Kepler, JWST and Hubble observations used across AstroScout. A CAOM cone query "
        "lists every observation whose footprint overlaps this position and summarises which missions have looked "
        "there, which is the starting point for any follow-up data search."
    ),
    "jpl_sbdb": (
        "JPL's Small-Body Database is the authoritative source of orbital elements and physical parameters (H "
        "magnitude, diameter, albedo, rotation period) for asteroids and comets. Resolving the designation establishes "
        "which object the dossier is about and supplies its physical context."
    ),
    "jpl_horizons": (
        "An asteroid has no fixed sky position. JPL Horizons computes its predicted astrometric RA/Dec at a chosen "
        "epoch from the orbit, giving the position at which the other archives should be queried and a reference "
        "ephemeris against which actual detections (e.g. Fink SSO or MPC) can later be compared via O-C residuals."
    ),
    "mpc": (
        "The Minor Planet Center archives every reported astrometric observation of Solar System objects. Counting "
        "the OBS80 observation lines and their date range shows how well observed the object is and how long its "
        "observational arc is, which sets the reliability of its orbit."
    ),
    "fink_sso": (
        "Fink's Solar System Object endpoint returns Rubin/LSST difference-imaging detections linked by Solar System "
        "Processing to a known asteroid designation. These would be direct Rubin detections of the object; an empty "
        "or rejected query is recorded honestly because Rubin's SSO coverage is still growing."
    ),
    "desi": (
        "DESI DR1 is a spectroscopic survey; the hub does not use a public positional TAP cone service for it, so no "
        "DESI query is made and no DESI result is claimed. Recording this explicitly prevents an empty entry from "
        "being mistaken for a non-detection."
    ),
}

SERVICE_KEYS: dict[str, list[str]] = {
    "exoplanet_archive": ["cone_search", "crossmatch_radius"],
    "gaia_archive": ["gaia_astrometry", "ruwe", "crossmatch_radius"],
    "hip2_catalog": ["cone_search", "crossmatch_radius"],
    "datalab": ["legacy_survey_dr10", "tractor", "cone_search"],
    "fink_lsst": ["rubin_lsst", "alert_packet", "cone_search"],
    "mast": ["cone_search"],
    "jpl_sbdb": ["sso", "absolute_magnitude_h"],
    "jpl_horizons": ["sso", "ephemeris_residual", "phase_angle"],
    "mpc": ["sso", "ephemeris_residual"],
    "fink_sso": ["rubin_lsst", "sso", "alert_packet"],
    "desi": ["desi_spectroscopy"],
}

SERVICE_CAVEATS: dict[str, list[str]] = {
    "exoplanet_archive": [
        "pscomppars stores host-star coordinates, not planet positions.",
        "Parameters are literature composites that change over time; the retrieval timestamp is in the evidence record.",
        "No match means no confirmed planet in this cone, not that the star has no planets.",
    ],
    "gaia_archive": [
        "Gaia DR3 positions refer to epoch J2016.0; no proper-motion propagation to another epoch is applied here.",
        "The TAP query is capped at TOP 10 rows and does not order them by distance; in crowded fields (e.g. the Eros field) the returned rows are an arbitrary subset, so the count is a lower limit and the 'nearest' is the nearest among the rows returned, not necessarily the closest Gaia source in the cone.",
        "RUWE > 1.4 is a screening flag for a poor single-star fit, not proof of a companion (some faint sources have no RUWE at all).",
    ],
    "hip2_catalog": [
        "Hipparcos is magnitude-limited (complete to about V ~ 7-9); an empty result for a V ~ 12 host is expected.",
        "Hipparcos-2 positions are at epoch J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.",
        "The VizieR ASU query returns at most 5 rows (-out.max=5).",
    ],
    "datalab": [
        "Data Lab TAP is slow and occasionally returns JDBC pool errors; the helper retries, and a failure is recorded rather than hidden.",
        f"The query is an RA/Dec box with a 1/cos(dec) margin capped at TOP {pl.DATALAB_ROW_CAP} rows, then filtered by angular separation in Python; in very crowded fields the cap could omit sources.",
        "Tractor photometry is forward-modelled and handles blending, but bright-star artefacts and low-S/N faint sources remain.",
        "Legacy Survey is static imaging over ~20,000 deg^2; no match may simply mean the field is outside the footprint.",
    ],
    "fink_lsst": [
        "Fink/LSST alerts are difference-image detections at their own epochs; a positional coincidence is a lead, not an identification.",
        "The Fink conesearch radius is fixed at ~60 arcsec, larger than the dossier cone, so reported separations can exceed the cone radius.",
        "An empty list means no matching alerts are currently served; it does not mean Rubin never observed the field.",
    ],
    "mast": [
        "Mast.Caom.Cone returns every observation whose footprint overlaps the cone, including wide-field TESS FFIs and archival HST/JWST pointings that are not targeted at this exact position.",
        "Counts are observation-level rows, not unique targets, and no data products are downloaded or analysed here.",
        "Proprietary or pending observations may be listed but not yet available for download.",
    ],
    "jpl_sbdb": [
        "SBDB provides orbital/physical parameters, not a sky position at a given epoch (Horizons is used for that).",
        "Diameter and albedo values are model-dependent and carry the references stored in SBDB.",
    ],
    "jpl_horizons": [
        "The ephemeris is evaluated for a fixed date range (2026-12-01 to 2026-12-02, step 1 day, geocentric) for reproducibility, not for today's date.",
        "An asteroid moves: positions at other epochs differ substantially, so the cone centre is valid only for the stated epoch.",
        "Quantity 1 is astrometric ICRF RA/Dec (light-time corrected, geocentric); a topocentric observer would see small parallax differences.",
    ],
    "mpc": [
        "MPC observations span the whole sky over decades and are not positional matches to the cone centre.",
        "OBS80 lines mix historical photographic, amateur and modern CCD astrometry of very different precision; the count is not a quality measure.",
        "Only the count and date range are summarised; no orbit fit or residual analysis is performed here.",
    ],
    "fink_sso": [
        "Fink SSO coverage depends on Rubin's footprint and Fink's Solar System Processing; an empty result is not evidence of absence.",
        "Fink's quaero alias resolver may reject bare numbers such as '433' (HTTP 400); a name fallback is attempted and both outcomes are evidenced.",
        "Rows returned by /api/v1/sso are individual Rubin diaSources, not a complete light curve.",
    ],
    "desi": [
        "DESI DR1 is spectroscopic and has no public positional TAP cone service used here; no DESI data were queried.",
        "No DESI non-detection or match should be inferred from this dossier.",
    ],
}

LEDGER_LIMITATIONS = [
    "The ledger copies each project's own verdict and numbers from its latest results.json; the hub does not re-validate them.",
    "Verdict labels are project-specific (e.g. recovered_known_planet, crossmatched_known_object, candidate) and are not comparable one-to-one.",
    "Only the lexicographically latest run directory per project is used; earlier runs remain linked from the run directories themselves.",
    "A project without a results.json at ledger build time is listed as 'no results yet' rather than treated as a failure.",
]


# =========================================================================== small helpers
def _cache_slug(text: str) -> str:
    return slugify(text, 48)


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


def _j(obj: Any, limit: int | None = None) -> str:
    s = json.dumps(to_jsonable(obj), ensure_ascii=False)
    return s if limit is None or len(s) <= limit else s[: limit - 1] + "…"


def _target_label(target: dict[str, Any]) -> str:
    ra, dec = target.get("ra"), target.get("dec")
    if ra is not None and dec is not None:
        return f"{target.get('name', 'target')} (RA {float(ra):.6f}, Dec {float(dec):+.6f})"
    return str(target.get("name", "target"))


# =========================================================================== per-service query functions
def query_nea(client: HttpClient, store: EvidenceStore, *, ra: float, dec: float, radius_arcsec: float,
              cache_key: str, label: str, field_context: bool = False) -> dict[str, Any]:
    radius_deg = radius_arcsec / 3600.0
    cols = "pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag"
    props = ("hostname", "pl_orbper", "pl_trandep", "pl_trandur", "pl_rade", "discoverymethod", "sy_vmag")
    base_link = "https://exoplanetarchive.ipac.caltech.edu/"
    adql = (f"select {cols} from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {radius_deg:.7f}))")

    def _build(rows: list[dict[str, Any]], query_desc: str, note: str = "") -> dict[str, Any]:
        return pl.build_cone_service(
            service="exoplanet_archive", records=rows, ra=ra, dec=dec, radius_arcsec=radius_arcsec,
            id_field="pl_name", props_fields=props, base_link=base_link,
            link_fn=lambda m: pl.nea_overview_url(m["id"]), query=query_desc, notes=note,
        )

    ctx = (" Because this dossier is centred on an asteroid's predicted epoch position, any planet row found here would be a chance line-of-sight coincidence rather than a property of the asteroid." if field_context else "")
    try:
        rows, resp = cm.exoplanet_archive_tap(client, adql, timeout=90, cache_key=cache_key)
        svc = _build(rows, adql)
        nearest = svc["nearest"]
        if nearest:
            claim = (f"NASA Exoplanet Archive pscomppars returns {len(rows)} confirmed-planet row(s) within {radius_arcsec:g} arcsec "
                     f"of {label}; nearest {nearest['id']} (host {nearest['properties'].get('hostname')}) at {nearest['separation_arcsec']:.3f} arcsec.")
        else:
            claim = f"NASA Exoplanet Archive pscomppars returns no confirmed-planet row within {radius_arcsec:g} arcsec of {label}."
        ev = store.add(
            claim, "exoplanet_archive", response=resp, query={"table": "pscomppars", "ADQL": adql},
            excerpt=_j(rows[:3]),
            interpretation=(
                "pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite "
                "parameters. A positional match identifies the system and supplies planet parameters for the dossier; it is a "
                "cross-reference, not a new detection." + ctx
            ),
            caveats="Coordinates in pscomppars are the host star's position, not the planet's; parameters are literature composites and change as new analyses appear.",
            links=[pl.nea_overview_url(nearest["id"])] if nearest else [base_link], tags=["exoplanet", "cone-search"],
        )
        svc["evidence_ids"] = [ev.id]
        return svc
    except Exception as exc:  # noqa: BLE001
        box = pl.box_bounds(ra, dec, radius_arcsec)
        ra_cond = " or ".join(f"(ra between {lo:.6f} and {hi:.6f})" for lo, hi in box["ra_segments"])
        box_adql = (f"select {cols} from pscomppars where ({ra_cond}) and dec between "
                    f"{box['dec_lo']:.6f} and {box['dec_hi']:.6f}")
        try:
            rows, resp = cm.exoplanet_archive_tap(client, box_adql, timeout=90, cache_key=cache_key + "_box")
            svc = _build(rows, box_adql, note="CONTAINS/CIRCLE query failed; fell back to a small RA/Dec box and filtered by angular separation in Python.")
            nearest = svc["nearest"]
            ev = store.add(
                f"Fallback box query to NASA Exoplanet Archive pscomppars returns {len(rows)} row(s) around {label}"
                + (f"; nearest within {radius_arcsec:g} arcsec is {nearest['id']} at {nearest['separation_arcsec']:.3f} arcsec." if nearest else "; none within the cone radius."),
                "exoplanet_archive", response=resp, query={"table": "pscomppars", "ADQL (box fallback)": box_adql},
                excerpt=_j(rows[:3]),
                interpretation="The primary ADQL CONTAINS/CIRCLE query failed, so a small RA/Dec box was queried and filtered by great-circle separation in Python. The fallback is recorded explicitly.",
                caveats=f"Primary CONTAINS/CIRCLE query error: {type(exc).__name__}: {exc}",
                links=[base_link], tags=["exoplanet", "cone-search", "fallback"],
            )
            svc["evidence_ids"] = [ev.id]
            return svc
        except Exception as exc2:  # noqa: BLE001
            err = f"CONTAINS/CIRCLE: {type(exc).__name__}: {exc}; box fallback: {type(exc2).__name__}: {exc2}"
            ev = _record_failure(
                store, claim=f"NASA Exoplanet Archive cone query failed for {label}", source_key="exoplanet_archive",
                query_url=cm.EXOPLANET_ARCHIVE_TAP, query={"ADQL (CIRCLE)": adql, "ADQL (box)": box_adql}, error=err,
                response=_cached_response(client, cm.EXOPLANET_ARCHIVE_TAP, {"query": box_adql, "format": "json"}, cache_key + "_box"),
                interpretation="Both the CONTAINS/CIRCLE query and the RA/Dec box fallback to the Exoplanet Archive failed; the dossier marks this service failed and continues with the other archives.",
                tags=["exoplanet"],
            )
            svc = pl.failed_service("exoplanet_archive", error=err, radius_arcsec=radius_arcsec, link=base_link,
                                    query=f"{adql}  |  fallback: {box_adql}")
            svc["evidence_ids"] = [ev.id]
            return svc


def query_gaia(client: HttpClient, store: EvidenceStore, *, ra: float, dec: float, radius_arcsec: float,
               cache_key: str, label: str) -> dict[str, Any]:
    g_radius = pl.gaia_radius_arcsec(radius_arcsec)
    radius_deg = g_radius / 3600.0
    cols = "source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp"
    props = ("parallax", "parallax_error", "pmra", "pmdec", "ruwe", "phot_g_mean_mag", "bp_rp")
    adql = (f"SELECT TOP 10 {cols} FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {radius_deg:.7f}))")
    try:
        rows, resp = cm.gaia_tap(client, adql, timeout=120, cache_key=cache_key)
        svc = pl.build_cone_service(
            service="gaia_archive", records=rows, ra=ra, dec=dec, radius_arcsec=g_radius, id_field="source_id",
            props_fields=props, base_link=pl.gaia_archive_url(), query=adql,
            notes="TOP 10 rows returned by the TAP cone query, filtered to the cone radius in Python and sorted by separation.",
        )
        nearest = svc["nearest"]
        if nearest:
            p = nearest["properties"]
            claim = (f"Gaia DR3 returns {len(rows)} source(s) within {g_radius:g} arcsec of {label}; nearest source_id {nearest['id']} "
                     f"at {nearest['separation_arcsec']:.3f} arcsec (G = {fmt_num(p.get('phot_g_mean_mag'))}, RUWE = {fmt_num(p.get('ruwe'))}, "
                     f"parallax = {fmt_num(p.get('parallax'))} mas).")
        else:
            claim = f"Gaia DR3 returns no source within {g_radius:g} arcsec of {label}."
        ev = store.add(
            claim, "gaia_archive", response=resp, query={"ADQL": adql}, excerpt=_j(rows[:3]),
            interpretation=(
                "Gaia DR3 supplies sub-milliarcsecond optical astrometry and quality indicators (RUWE, parallax, proper motion) "
                "for the nearest star(s). For an exoplanet host the nearest Gaia source should be the host star itself; RUWE > 1.4 "
                "would flag a poor single-star astrometric fit worth follow-up. For an asteroid cone the Gaia stars are line-of-sight field stars."
            ),
            caveats=("Gaia positions are at epoch J2016.0 and are not propagated to other epochs here. The query is capped at TOP 10 rows and is not "
                     "ordered by distance, so in crowded fields the returned rows are an arbitrary subset: the count is a lower limit and the 'nearest' "
                     "is the nearest among the returned rows."),
            links=[pl.gaia_archive_url()], tags=["gaia", "astrometry", "cone-search"],
        )
        svc["evidence_ids"] = [ev.id]
        return svc
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        params = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql}
        ev = _record_failure(
            store, claim=f"Gaia DR3 cone query failed for {label}", source_key="gaia_archive", query_url=cm.GAIA_TAP,
            query={"ADQL": adql}, error=err, response=_cached_response(client, cm.GAIA_TAP, params, cache_key),
            interpretation="Gaia TAP did not return a usable response; the failure is recorded so the dossier's Gaia status is auditable.",
            tags=["gaia"],
        )
        svc = pl.failed_service("gaia_archive", error=err, radius_arcsec=g_radius, link=pl.gaia_archive_url(), query=adql)
        svc["evidence_ids"] = [ev.id]
        return svc


def query_hip2(client: HttpClient, store: EvidenceStore, *, ra: float, dec: float, radius_arcsec: float,
               cache_key: str, label: str) -> dict[str, Any]:
    params = {
        "-source": "I/311/hip2", "-c": f"{ra:.6f} {dec:.6f}", "-c.rs": f"{radius_arcsec:g}",
        "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5",
    }
    try:
        rows, resp = cm.vizier_asu(client, params, timeout=90, cache_key=cache_key)
        svc = pl.build_cone_service(
            service="hip2_catalog", records=rows, ra=ra, dec=dec, radius_arcsec=radius_arcsec, id_field="HIP",
            ra_field="RArad", dec_field="DErad", props_fields=("Plx", "pmRA", "pmDE", "Hpmag"),
            base_link=pl.vizier_hip_url(), link_fn=lambda m: pl.vizier_hip_url(m["id"]), query=params,
            notes="VizieR ASU TSV query on the Harvard mirror (I/311/hip2), position at epoch J1991.25; at most 5 rows.",
        )
        nearest = svc["nearest"]
        if nearest:
            claim = (f"Hipparcos-2 (VizieR I/311/hip2) returns {len(rows)} star(s) within {radius_arcsec:g} arcsec of {label}; nearest HIP {nearest['id']} "
                     f"at {nearest['separation_arcsec']:.2f} arcsec (Hpmag = {fmt_num(nearest['properties'].get('Hpmag'))}, Plx = {fmt_num(nearest['properties'].get('Plx'))} mas).")
        else:
            claim = f"Hipparcos-2 (VizieR I/311/hip2) returns no star within {radius_arcsec:g} arcsec of {label} (HTTP 200, empty table)."
        ev = store.add(
            claim, "hip2_catalog", response=resp, query=params, excerpt=_j(rows[:3]) if rows else "VizieR ASU response with header comments only: zero data rows.",
            interpretation=(
                "Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25, 117,955 stars, complete to about V ~ 7-9). "
                "An empty result for a V ~ 12 exoplanet host is expected and is recorded as an honest non-match; it means the star is "
                "too faint for Hipparcos, not that the query failed."
            ),
            caveats="Hipparcos is magnitude-limited and its positions refer to J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.",
            links=[pl.vizier_hip_url()], tags=["hipparcos", "astrometry", "cone-search"],
        )
        svc["evidence_ids"] = [ev.id]
        return svc
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        ev = _record_failure(
            store, claim=f"Hipparcos-2 (VizieR I/311/hip2) query failed for {label}", source_key="hip2_catalog",
            query_url=cm.VIZIER_ASU, query=params, error=err,
            response=_cached_response(client, cm.VIZIER_ASU, params, cache_key),
            interpretation="The VizieR ASU query did not return a usable table; the failure is recorded rather than reported as an empty result.",
            tags=["hipparcos"],
        )
        svc = pl.failed_service("hip2_catalog", error=err, radius_arcsec=radius_arcsec, link=pl.vizier_hip_url(), query=params)
        svc["evidence_ids"] = [ev.id]
        return svc


def query_datalab(client: HttpClient, store: EvidenceStore, *, ra: float, dec: float, radius_arcsec: float,
                  cache_key: str, label: str) -> dict[str, Any]:
    box = pl.box_bounds(ra, dec, radius_arcsec)
    ra_cond = " or ".join(f"(ra between {lo:.6f} and {hi:.6f})" for lo, hi in box["ra_segments"])
    cols = "brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max"
    adql = (f"select top {pl.DATALAB_ROW_CAP} {cols} from ls_dr10.tractor where ({ra_cond}) and "
            f"dec between {box['dec_lo']:.6f} and {box['dec_hi']:.6f}")
    props = ("brickname", "objid", "type", "mag_g", "mag_r", "mag_i", "mag_z", "ref_cat", "mjd_min", "mjd_max")
    base_link = pl.legacysurvey_viewer_url(ra, dec)
    try:
        rows, resp = cm.datalab_tap(client, adql, timeout=150, cache_key=cache_key, retries=3, retry_wait=6)
        svc = pl.build_cone_service(
            service="datalab", records=rows, ra=ra, dec=dec, radius_arcsec=radius_arcsec, id_field="ls_id",
            props_fields=props, base_link=base_link, link_fn=lambda m: pl.legacysurvey_viewer_url(m["ra"], m["dec"]),
            query=adql,
            notes=(f"RA/Dec box with 1/cos(dec) margin, filtered by angular separation in Python; capped at TOP {pl.DATALAB_ROW_CAP} rows "
                   f"(n_results = rows returned in the box, n_matches = rows within {radius_arcsec:g} arcsec)."),
        )
        nearest = svc["nearest"]
        if nearest:
            p = nearest["properties"]
            claim = (f"Legacy Survey DR10 Tractor (Data Lab TAP) returns {len(rows)} source(s) in the box around {label}; nearest within "
                     f"{radius_arcsec:g} arcsec is ls_id {nearest['id']} at {nearest['separation_arcsec']:.2f} arcsec "
                     f"(type {p.get('type')}, r = {fmt_num(p.get('mag_r'))} mag, g = {fmt_num(p.get('mag_g'))}, ref_cat = {p.get('ref_cat') or 'none'}).")
        else:
            claim = (f"Legacy Survey DR10 Tractor (Data Lab TAP) returns {len(rows)} source(s) in the box around {label} and none within "
                     f"{radius_arcsec:g} arcsec (field may be outside the DR10 footprint or sources too faint).")
        ev = store.add(
            claim, "datalab", response=resp, query={"ADQL": adql}, excerpt=_j(rows[:3]) if rows else "VOTable with zero rows.",
            interpretation=(
                "The Legacy Survey DR10 Tractor catalogue gives deep griz optical imaging sources near the position. For a stellar "
                "target the nearest Tractor source is the optical counterpart of the star and its magnitudes and type (PSF/REX/DEV/EXP) "
                "describe the light; for an asteroid cone the Tractor sources are static field stars/galaxies at that epoch, not the moving object."
            ),
            caveats=(
                "Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at "
                f"TOP {pl.DATALAB_ROW_CAP} rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain."
            ),
            links=[pl.legacysurvey_viewer_url(ra, dec)], tags=["legacysurvey", "datalab", "cone-search"],
        )
        svc["evidence_ids"] = [ev.id]
        return svc
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        params = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": adql}
        cached = _cached_response(client, cm.DATALAB_TAP, params, cache_key)
        ev = _record_failure(
            store, claim=f"Legacy Survey DR10 (Data Lab TAP) query failed for {label}", source_key="datalab",
            query_url=cm.DATALAB_TAP, query={"ADQL": adql}, error=err, response=cached,
            interpretation=(
                "Data Lab TAP did not return a usable VOTable after retries (it occasionally reports JDBC connection-pool "
                "timeouts under load). The raw error payload is preserved in the evidence register and the dossier marks this "
                "service as failed; the other archives were still queried."
            ),
            caveats="Data Lab returns some errors inside an HTTP 200 VOTable; the error payload is kept as evidence but is not left in the HTTP cache, so a later run retries the service live.",
            tags=["legacysurvey", "datalab"],
        )
        if cached is not None:
            _drop_cache_entry(client, cache_key)
        svc = pl.failed_service("datalab", error=err, radius_arcsec=radius_arcsec, link=base_link, query=adql)
        svc["evidence_ids"] = [ev.id]
        return svc


def query_fink_cone(client: HttpClient, store: EvidenceStore, *, ra: float, dec: float, radius_arcsec: float,
                    cache_key: str, label: str) -> dict[str, Any]:
    f_radius = pl.fink_radius_arcsec(radius_arcsec)
    url = f"{cm.FINK_API}/api/v1/conesearch"
    params = {"ra": ra, "dec": dec, "radius": f_radius, "n": FINK_N, "output-format": "json"}
    try:
        rows, resp = cm.fink_conesearch(client, ra, dec, f_radius, n=FINK_N, timeout=120, cache_key=cache_key)
        norm = pl.normalise_fink_rows(rows)
        svc = pl.build_cone_service(
            service="fink_lsst", records=norm, ra=ra, dec=dec, radius_arcsec=f_radius, id_field="id",
            props_fields=None, base_link=pl.fink_portal_url(), query=params,
            notes=f"Fink /api/v1/conesearch (radius {f_radius:g} arcsec, n={FINK_N}); rows are Rubin/LSST alert diaSources/diaObjects at their own epochs.",
        )
        svc["n_results"] = len(rows)
        nearest = svc["nearest"]
        if nearest:
            p = nearest["properties"]
            claim = (f"Fink/LSST conesearch returns {len(rows)} alert row(s) within {f_radius:g} arcsec of {label}; nearest object {nearest['id']} "
                     f"at {nearest['separation_arcsec']:.2f} arcsec (band {p.get('band')}, psfFlux {fmt_num(p.get('psfFlux'))} nJy, MJD {fmt_num(p.get('midpointMjdTai'))}).")
        else:
            claim = f"Fink/LSST conesearch returns no alert rows within {f_radius:g} arcsec of {label} (HTTP 200, empty list)."
        ev = store.add(
            claim, "fink_lsst", response=resp, query=params, excerpt=_j(rows[:2]) if rows else "[]",
            interpretation=(
                "Fink serves Rubin/LSST difference-imaging alerts (transients, variables and moving objects). A cone match would be a "
                "time-domain lead worth following up with light-curve and image inspection; an empty list means Fink currently has no "
                "alert at this position and is a common, honest outcome."
            ),
            caveats="Alerts are detected at their own epochs and are not counterparts at the catalogue epoch; the 60 arcsec Fink radius is wider than the dossier cone.",
            links=[pl.fink_portal_url()], tags=["fink", "rubin", "alerts", "cone-search"],
        )
        svc["evidence_ids"] = [ev.id]
        return svc
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        ev = _record_failure(
            store, claim=f"Fink/LSST conesearch failed for {label}", source_key="fink_lsst", query_url=url, query=params,
            error=err, response=_cached_response(client, url, params, cache_key),
            interpretation="The Fink conesearch endpoint did not return a usable JSON list (it can be slow or rate-limited); the failure is recorded and the dossier continues.",
            tags=["fink", "rubin"],
        )
        svc = pl.failed_service("fink_lsst", error=err, radius_arcsec=f_radius, link=pl.fink_portal_url(), query=params)
        svc["evidence_ids"] = [ev.id]
        return svc


def query_mast(client: HttpClient, store: EvidenceStore, *, ra: float, dec: float, radius_arcsec: float,
               cache_key: str, label: str) -> dict[str, Any]:
    radius_deg = radius_arcsec / 3600.0
    req: dict[str, Any] = {"service": "Mast.Caom.Cone", "format": "json",
                           "params": {"ra": ra, "dec": dec, "radius": radius_deg}}
    used = "Mast.Caom.Cone"
    first_err = ""
    payload: dict[str, Any] | None = None
    try:
        payload, resp = cm.mast_query(client, req, timeout=150, cache_key=cache_key)
    except Exception as exc1:  # noqa: BLE001
        first_err = f"{type(exc1).__name__}: {exc1}"
        margin = radius_deg / max(abs(math.cos(math.radians(dec))), 0.01)
        req = {
            "service": "Mast.Caom.Filtered", "format": "json",
            "params": {
                "columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL",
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
            ev = _record_failure(
                store, claim=f"MAST CAOM cone query failed for {label}", source_key="mast", query_url=cm.MAST_INVOKE,
                query=req, error=err,
                response=_cached_response(client, cm.MAST_INVOKE, {"request": json.dumps(req)}, cache_key + "_filtered"),
                interpretation="Both Mast.Caom.Cone and the Mast.Caom.Filtered fallback failed; the dossier marks MAST as failed and continues.",
                tags=["mast"],
            )
            svc = pl.failed_service("mast", error=err, radius_arcsec=radius_arcsec, link=pl.mast_portal_url(), query=req)
            svc["evidence_ids"] = [ev.id]
            return svc

    rows, _fields = pl.parse_mast_cone(payload)
    summary = pl.summarise_mast(rows, ra, dec)
    props_line = "collections: " + ", ".join(f"{c} {n}" for c, n in summary["by_collection"][:7]) if rows else None
    # Every row returned by Mast.Caom.Cone is an observation whose footprint overlaps the cone, so the service is "ok"
    # whenever rows were returned.  Rows are ranked by the separation of their field centre (s_ra/s_dec) from the cone
    # centre for display only; wide-field images (TESS FFIs, PS1 skycells) can have centres far from the cone.
    mast_fields = ("obs_collection", "instrument_name", "target_name", "t_exptime", "proposal_id", "dataproduct_type")
    all_matches = pl.match_records(rows, ra, dec, id_field="obs_id", ra_field="s_ra", dec_field="s_dec",
                                   props_fields=mast_fields, radius_arcsec=None,
                                   link_fn=lambda m: pl.mast_portal_url(), max_matches=None)
    svc = pl.assemble_service(
        service="mast", status="ok" if rows else "empty", n_results=summary["n_observations"],
        matches=all_matches[:10], radius_arcsec=radius_arcsec, link=pl.mast_portal_url(), query=req,
        properties_line=props_line,
        notes=(f"Service used: {used}. Rows are CAOM observations whose footprint overlaps the cone; 'n_results'/'n_matches' count every row returned. "
               "'nearest' is the observation whose field centre (s_ra/s_dec) lies closest to the cone centre; wide-field images can have centres far away. "
               "'examples' lists the nearest distinct observations."),
        extra={"mast": summary},
    )
    svc["n_matches"] = len(rows)
    nearest = svc["nearest"]
    top = ", ".join(f"{c} {n}" for c, n in summary["by_collection"][:8]) or "none"
    if rows:
        n_obs = summary["nearest"]
        if n_obs is not None and n_obs.get("separation_arcsec") is not None:
            near_txt = (f"Nearest field centre: {n_obs['obs_id']} ({n_obs['obs_collection']}, {n_obs['instrument_name']}) with s_ra/s_dec "
                        f"{n_obs['separation_arcsec']} arcsec from the cone centre.")
        else:
            near_txt = "No per-row s_ra/s_dec was available to rank field-centre separations."
        claim = f"MAST CAOM ({used}, radius {radius_arcsec:g} arcsec) returns {len(rows)} observation(s) whose footprint overlaps {label}; collections: {top}. {near_txt}"
    else:
        claim = f"MAST CAOM ({used}, radius {radius_arcsec:g} arcsec) returns no observations at {label}."
    ev = store.add(
        claim, "mast", response=resp, query=req,
        excerpt=_j({"n_observations": summary["n_observations"], "by_collection": summary["by_collection"], "examples": summary["examples"][:3]}),
        interpretation=(
            "The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission "
            "(TESS, Kepler, JWST, HST, GALEX, SDSS, Pan-STARRS, ...). It tells an astronomer which facilities have data on this field "
            "or target; it is a data-availability summary, not a detection."
        ),
        caveats=(
            "Wide-field observations (e.g. TESS full-frame images) overlap the cone without being targeted at the position; counts are "
            "observation-level rows, not unique targets, and no products are downloaded here."
            + (f" Mast.Caom.Cone failed ({first_err}) and the Mast.Caom.Filtered fallback was used." if first_err else "")
        ),
        links=[pl.mast_portal_url()], tags=["mast", "observations", "cone-search"],
    )
    svc["evidence_ids"] = [ev.id]
    return svc


def query_sbdb(client: HttpClient, store: EvidenceStore, *, designation: str, cache_key: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
    params = {"sstr": designation, "phys-par": 1, "ca-data": 1}
    try:
        payload, resp = cm.sbdb_lookup(client, designation, timeout=60, cache_key=cache_key)
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        ev = _record_failure(
            store, claim=f"JPL SBDB lookup failed for {designation!r}", source_key="jpl_sbdb", query_url=cm.SBDB_API,
            query=params, error=err, response=_cached_response(client, cm.SBDB_API, params, cache_key),
            interpretation="JPL SBDB could not resolve the designation; the dossier marks SBDB as failed and the run continues.",
            tags=["sbdb", "sso"],
        )
        svc = pl.failed_service("jpl_sbdb", error=err, link=pl.sbdb_url(designation), query=params)
        svc["evidence_ids"] = [ev.id]
        return svc, None

    summary = pl.parse_sbdb_summary(payload)
    el, ph = summary["elements"], summary["physical"]
    des = str(summary["designation"] or designation)
    props = {
        "fullname": summary["fullname"], "orbit_class": summary["orbit_class"], "neo": summary["neo"], "pha": summary["pha"],
        "H": ph.get("H"), "diameter_km": ph.get("diameter"), "albedo": ph.get("albedo"), "rot_per_h": ph.get("rot_per"),
        "spec_B": ph.get("spec_B"), "a_au": el.get("a"), "e": el.get("e"), "i_deg": el.get("i"), "q_au": el.get("q"),
        "period_d": el.get("per"),
    }
    match = {"id": des, "name": summary["shortname"] or des, "ra": None, "dec": None, "separation_arcsec": None,
             "properties": props, "link": pl.sbdb_url(des)}
    svc = pl.assemble_service(
        service="jpl_sbdb", status="ok", n_results=1, matches=[match], link=pl.sbdb_url(des), query=params,
        notes="Physical and orbital parameters from JPL SBDB; no sky position (SBDB is not a cone-search service).",
        properties_line=(f"{summary['shortname']} ({summary['orbit_class']}); H={ph.get('H')}, D={ph.get('diameter')} km, "
                         f"a={el.get('a')} au, e={el.get('e')}, i={el.get('i')} deg, P={el.get('per')} d"),
        extra={"sbdb": summary},
    )
    claim = (f"JPL SBDB resolves {designation!r} to {summary['fullname']} ({summary['orbit_class']}-class, NEO={summary['neo']}, PHA={summary['pha']}): "
             f"H = {ph.get('H')}, diameter = {ph.get('diameter')} km, albedo = {ph.get('albedo')}, rotation period = {ph.get('rot_per')} h, "
             f"a = {el.get('a')} au, e = {el.get('e')}, i = {el.get('i')} deg, orbital period = {el.get('per')} d.")
    ev = store.add(
        claim, "jpl_sbdb", response=resp, query=params,
        excerpt=_j({"object": payload.get("object"), "orbit": {"epoch": payload.get("orbit", {}).get("epoch"), "elements": payload.get("orbit", {}).get("elements")},
                    "phys_par": payload.get("phys_par")}, limit=1400),
        interpretation=(
            "JPL SBDB is the authoritative reference for the object's identity, orbit class and physical parameters. It confirms what "
            "the designation refers to (e.g. 433 Eros, an Amor-class near-Earth asteroid) and gives H, diameter and rotation period for "
            "the dossier; it does not give a sky position, which is obtained from Horizons."
        ),
        caveats="Physical parameters (diameter, albedo) are model-dependent and carry the references stored in SBDB; orbital elements refer to the epoch recorded in the response.",
        links=[pl.sbdb_url(des)], tags=["sbdb", "sso", "asteroid"],
    )
    svc["evidence_ids"] = [ev.id]
    return svc, summary


def query_horizons(client: HttpClient, store: EvidenceStore, *, command: str, cache_key: str,
                   ra_center: float | None = None, dec_center: float | None = None, label: str = "") -> dict[str, Any]:
    params = {"COMMAND": command, "START_TIME": HORIZONS_START, "STOP_TIME": HORIZONS_STOP, "STEP_SIZE": HORIZONS_STEP,
              "QUANTITIES": HORIZONS_QUANTITIES, "CENTER": "500@399"}
    try:
        rows, resp = cm.horizons_ephemeris(client, command, start=HORIZONS_START, stop=HORIZONS_STOP, step=HORIZONS_STEP,
                                           quantities=HORIZONS_QUANTITIES, timeout=90, cache_key=cache_key)
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        q = {"format": "json", "COMMAND": command, "START_TIME": HORIZONS_START, "STOP_TIME": HORIZONS_STOP,
             "STEP_SIZE": HORIZONS_STEP, "QUANTITIES": HORIZONS_QUANTITIES, "CENTER": "500@399"}
        ev = _record_failure(
            store, claim=f"JPL Horizons ephemeris failed for command {command!r}", source_key="jpl_horizons",
            query_url=cm.HORIZONS_API, query=q, error=err,
            response=_cached_response(client, cm.HORIZONS_API, q, cache_key),
            interpretation="JPL Horizons did not return an ephemeris for this object/epoch; the failure is recorded and the dossier continues without a predicted position.",
            tags=["horizons", "sso"],
        )
        svc = pl.failed_service("jpl_horizons", error=err, link=pl.horizons_url(), query=q)
        svc["evidence_ids"] = [ev.id]
        return svc

    norm = pl.normalise_horizons_rows(rows)
    c_ra = ra_center if ra_center is not None else (norm[0]["ra"] if norm else None)
    c_dec = dec_center if dec_center is not None else (norm[0]["dec"] if norm else None)
    matches: list[dict[str, Any]] = []
    if c_ra is not None and c_dec is not None:
        matches = pl.match_records(norm, c_ra, c_dec, id_field="id", props_fields=None, radius_arcsec=None,
                                   link_fn=lambda m: pl.horizons_url(), max_matches=10)
    svc = pl.assemble_service(
        service="jpl_horizons", status="ok" if matches else "empty", n_results=len(rows), matches=matches,
        link=pl.horizons_url(), query=params,
        notes=(f"Geocentric (500@399) observer ephemeris, {HORIZONS_START} to {HORIZONS_STOP}, step {HORIZONS_STEP}, quantities {HORIZONS_QUANTITIES} "
               "(astrometric ICRF RA/Dec, range and range-rate, S-T-O angle). Separations are measured from the first ephemeris position (or the supplied cone centre)."),
    )
    first = svc["nearest"]
    if first:
        p = first["properties"]
        claim = (f"JPL Horizons predicts {label or command} at RA {p.get('ra_hms')}, Dec {p.get('dec_dms')} (ICRF, geocentric) on {p.get('date_ut')} UT: "
                 f"delta = {fmt_num(p.get('delta_au'))} au, deldot = {fmt_num(p.get('deldot_km_s'))} km/s, S-T-O angle = {fmt_num(p.get('sto_angle_deg'))} deg; "
                 f"{len(rows)} ephemeris row(s) returned.")
    else:
        claim = f"JPL Horizons returned {len(rows)} row(s) for {label or command} but none had parseable RA/Dec."
    ev = store.add(
        claim, "jpl_horizons", response=resp, query=params, excerpt=_j(rows[:2]),
        interpretation=(
            "Horizons integrates the asteroid's orbit to the stated epoch and gives the predicted astrometric RA/Dec, geocentric distance "
            "and Sun-target-observer phase angle. This fixes the sky position at which the generic archives are queried for an asteroid "
            "dossier, and provides the reference ephemeris needed to interpret any actual detection as an O-C residual."
        ),
        caveats="The ephemeris is for a fixed reproducible epoch (2026-12-01 to 2026-12-02, geocentric), not for today; the asteroid moves quickly, so the position is not valid at other epochs.",
        links=[pl.horizons_url()], tags=["horizons", "sso", "ephemeris"],
    )
    svc["evidence_ids"] = [ev.id]
    return svc


def query_mpc(client: HttpClient, store: EvidenceStore, *, designation: str, cache_key: str, label: str = "") -> dict[str, Any]:
    params = {"desigs": [designation], "output_format": ["OBS80"]}
    try:
        lines, resp = cm.mpc_get_obs(client, designation, timeout=150, cache_key=cache_key)
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        ev = _record_failure(
            store, claim=f"MPC get-obs failed for {designation!r}", source_key="mpc", query_url=cm.MPC_GET_OBS,
            query=params, error=err, response=_cached_response(client, cm.MPC_GET_OBS, None, cache_key),
            interpretation="The Minor Planet Center get-obs API did not return a usable OBS80 list; the failure is recorded and the dossier continues.",
            tags=["mpc", "sso"],
        )
        svc = pl.failed_service("mpc", error=err, link=pl.mpc_url(designation), query=params)
        svc["evidence_ids"] = [ev.id]
        return svc

    summary = pl.parse_mpc_summary(lines)
    n = summary["n_observations"]
    props_line = (f"{n:,} OBS80 lines; {summary['first_date']} -> {summary['last_date']}" if n else "no OBS80 lines returned")
    svc = pl.assemble_service(
        service="mpc", status="ok" if n else "empty", n_results=n, matches=[], link=pl.mpc_url(designation),
        query=params, properties_line=props_line,
        notes="MPC get-obs API (GET with JSON body, OBS80 output). Only the count and date range are summarised; observations span the sky and are not positional matches to the cone.",
        extra={"mpc": summary},
    )
    claim = (f"MPC get-obs returns {n:,} OBS80 observation line(s) for {designation} ({label}), spanning {summary['first_date']} to {summary['last_date']} "
             f"(first observatory code {summary['first_observatory']}, last {summary['last_observatory']}).")
    ev = store.add(
        claim, "mpc", response=resp, query=params,
        excerpt=_j({"n_observations": n, "first_date": summary["first_date"], "last_date": summary["last_date"],
                    "first_line": summary["first_line"], "last_line": summary["last_line"]}, limit=900),
        interpretation=(
            "The Minor Planet Center archive holds the astrometric observations from which asteroid orbits are determined. A large number "
            "of OBS80 lines spanning more than a century shows that the object is very well observed and its orbit is secure; the count "
            "and date range are recorded without echoing the full observation list."
        ),
        caveats="OBS80 lines mix photographic, amateur and CCD astrometry of very different precision; the count measures observational history, not data quality.",
        links=[pl.mpc_url(designation)], tags=["mpc", "sso", "observations"],
    )
    svc["evidence_ids"] = [ev.id]
    return svc


def query_fink_sso(client: HttpClient, store: EvidenceStore, *, designations: list[str], cache_key_prefix: str,
                   label: str = "") -> dict[str, Any]:
    url = f"{cm.FINK_API}/api/v1/sso"
    attempts: list[dict[str, Any]] = []
    ev_ids: list[str] = []
    best: dict[str, Any] | None = None
    for des in designations:
        ck = f"{cache_key_prefix}_{_cache_slug(des)}"
        params = {"n_or_d": des, "output-format": "json"}
        try:
            rows, resp = cm.fink_sso(client, des, timeout=120, cache_key=ck)
            summary = pl.summarise_fink_sso(rows)
            if rows:
                claim = (f"Fink /api/v1/sso for n_or_d={des!r} returns {len(rows)} Rubin SSO detection(s) for {label} "
                         f"(MJD {summary['mjd_min']} to {summary['mjd_max']}, bands {', '.join(summary['bands']) or 'n/a'}).")
            else:
                claim = f"Fink /api/v1/sso for n_or_d={des!r} returns an empty list (0 Rubin SSO detections) for {label}."
            ev = store.add(
                claim, "fink_sso", response=resp, query=params, excerpt=_j(rows[:2]) if rows else "[]",
                interpretation=(
                    "Fink's /api/v1/sso endpoint returns Rubin difference-imaging detections linked by Solar System Processing to a known "
                    "designation. Detections would be direct Rubin observations of the asteroid that could be compared with the Horizons "
                    "ephemeris as O-C residuals; an empty list means Fink currently holds no Rubin SSO detections for this designation."
                ),
                caveats="Coverage depends on Rubin's footprint and Fink's SSO processing; an empty result is not evidence of absence. Designations are resolved by Fink's quaero alias service.",
                links=[pl.fink_portal_url()], tags=["fink", "sso", "rubin"],
            )
            attempts.append({"designation": des, "status": "ok" if rows else "empty", "n_detections": len(rows), "evidence": ev.id})
            ev_ids.append(ev.id)
            norm = pl.normalise_fink_rows(rows)
            # detections are not cone-filtered: separations are measured relative to the first detection
            matches = pl.match_records(norm, 0.0, 0.0, id_field="id", props_fields=None, radius_arcsec=None,
                                       link_fn=lambda m: pl.fink_portal_url(), max_matches=10) if rows else []
            if rows and matches:
                ra0, dec0 = matches[0]["ra"], matches[0]["dec"]
                matches = pl.match_records(norm, ra0, dec0, id_field="id", props_fields=None, radius_arcsec=None,
                                           link_fn=lambda m: pl.fink_portal_url(), max_matches=10)
            svc = pl.assemble_service(
                service="fink_sso", status="ok" if rows else "empty", n_results=len(rows), matches=matches,
                link=pl.fink_portal_url(), query=params,
                notes=f"Fink /api/v1/sso with n_or_d={des!r}; detections are individual Rubin diaSources at their own epochs (no cone filter).",
                extra={"fink_sso": summary, "attempts": attempts},
            )
            if rows:
                svc["properties_line"] = f"{summary['n_detections']} detections; MJD {fmt_num(summary['mjd_min'])}-{fmt_num(summary['mjd_max'])}; bands {','.join(summary['bands']) or 'n/a'}"
            best = best or svc
            if rows:
                break
        except Exception as exc:  # noqa: BLE001
            err = f"{type(exc).__name__}: {exc}"
            ev = _record_failure(
                store, claim=f"Fink /api/v1/sso query for n_or_d={des!r} failed", source_key="fink_sso", query_url=url,
                query=params, error=err, response=_cached_response(client, url, params, ck),
                interpretation="Fink's quaero resolver rejected or failed to answer this designation; the raw HTTP error response is preserved and a fallback designation is tried if one is available.",
                tags=["fink", "sso"],
            )
            attempts.append({"designation": des, "status": "failed", "n_detections": 0, "error": err, "evidence": ev.id})
            ev_ids.append(ev.id)

    if best is None:
        tried = ", ".join(f"{a['designation']!r}: {a.get('error', 'no data')}" for a in attempts)
        svc = pl.failed_service("fink_sso", error=f"all Fink SSO attempts failed ({tried})", link=pl.fink_portal_url(),
                                query={"attempts": attempts})
        svc["attempts"] = attempts
    else:
        svc["attempts"] = attempts
        svc["evidence_ids"] = ev_ids
        if len(attempts) > 1:
            svc["notes"] = svc.get("notes", "") + " Attempts: " + "; ".join(
                f"{a['designation']!r} -> {a['status']}" + (f" ({str(a.get('error'))[:90]})" if a.get("error") else f" ({a.get('n_detections', 0)} detections)") for a in attempts)
    svc["evidence_ids"] = ev_ids
    return svc


# =========================================================================== logging a service step
def _interpret_service(svc: dict[str, Any], label: str) -> str:
    s = svc["service"]
    st = svc["status"]
    nearest = svc.get("nearest")
    r = svc.get("radius_arcsec")
    if s == "desi":
        return "DESI DR1 was not queried: it is a spectroscopic survey and the hub does not use a public positional TAP cone service for it. No DESI match or non-detection is claimed."
    if st == "failed":
        return f"The {svc['label']} query failed ({str(svc.get('error'))[:180]}). The failure is recorded in the evidence register and the dossier marks this service as failed; the other archives were still queried."
    if s == "exoplanet_archive":
        if nearest:
            p = nearest["properties"]
            return (f"{svc['n_matches']} confirmed-planet row(s) within {r:g} arcsec; nearest {nearest['id']} around {p.get('hostname')} at "
                    f"{nearest['separation_arcsec']:.3f} arcsec. This position is a known exoplanet system in the archive (P = {fmt_num(p.get('pl_orbper'))} d, "
                    f"depth = {fmt_num(p.get('pl_trandep'))} %, Rp = {fmt_num(p.get('pl_rade'))} R_earth, discovery method {p.get('discoverymethod')}).")
        return f"No confirmed planet in pscomppars within {r:g} arcsec of {label}: the position is not a known confirmed-planet system in the archive (which does not rule out unconfirmed candidates or planets outside the cone)."
    if s == "gaia_archive":
        if nearest:
            p = nearest["properties"]
            ruwe = p.get("ruwe")
            flag = ("RUWE > 1.4 flags a poor single-star fit (possible unresolved companion or blend) worth follow-up." if (ruwe is not None and float(ruwe) > 1.4)
                    else "RUWE <= 1.4 is consistent with a good single-star astrometric solution.")
            cap = (" The query hit its TOP-10 cap without an ORDER BY distance, so the count is a lower limit and the nearest reported is the nearest among "
                   "the returned rows, not necessarily the closest Gaia source in the cone." if svc["n_matches"] >= 10 else "")
            return (f"{svc['n_matches']} Gaia DR3 source(s) within {r:g} arcsec; nearest source_id {nearest['id']} at {nearest['separation_arcsec']:.3f} arcsec "
                    f"(G = {fmt_num(p.get('phot_g_mean_mag'))} mag, parallax = {fmt_num(p.get('parallax'))} +/- {fmt_num(p.get('parallax_error'))} mas, "
                    f"pmRA = {fmt_num(p.get('pmra'))}, pmDec = {fmt_num(p.get('pmdec'))} mas/yr, RUWE = {fmt_num(ruwe)}). {flag}{cap}")
        return f"No Gaia DR3 source within {r:g} arcsec of {label}; the cone centre has no optical astrometric counterpart in Gaia DR3."
    if s == "hip2_catalog":
        if nearest:
            p = nearest["properties"]
            return (f"{svc['n_matches']} Hipparcos-2 star(s) within {r:g} arcsec; nearest HIP {nearest['id']} at {nearest['separation_arcsec']:.2f} arcsec "
                    f"(Hpmag = {fmt_num(p.get('Hpmag'))}, parallax = {fmt_num(p.get('Plx'))} mas).")
        return (f"No Hipparcos-2 star within {r:g} arcsec of {label}. Hipparcos is complete only to about V ~ 7-9, so a faint (V ~ 12) exoplanet host "
                "is expected to be absent; this is an honest non-match, not a failure.")
    if s == "datalab":
        if nearest:
            p = nearest["properties"]
            return (f"{svc['n_results']} Tractor source(s) in the RA/Dec box and {svc['n_matches']} within {r:g} arcsec; nearest ls_id {nearest['id']} at "
                    f"{nearest['separation_arcsec']:.2f} arcsec (type {p.get('type')}, g = {fmt_num(p.get('mag_g'))}, r = {fmt_num(p.get('mag_r'))}, "
                    f"i = {fmt_num(p.get('mag_i'))}, z = {fmt_num(p.get('mag_z'))}, ref_cat = {p.get('ref_cat') or 'none'}).")
        return (f"Legacy Survey DR10 Tractor returned {svc['n_results']} source(s) in the box but none within {r:g} arcsec of {label}; the position may be "
                "outside the ~20,000 deg^2 DR10 footprint or the sources may be below the Tractor detection limit.")
    if s == "fink_lsst":
        if nearest:
            p = nearest["properties"]
            return (f"{svc['n_results']} Fink/LSST alert row(s) within {r:g} arcsec; nearest object {nearest['id']} at {nearest['separation_arcsec']:.2f} arcsec "
                    f"(band {p.get('band')}, psfFlux = {fmt_num(p.get('psfFlux'))} nJy, MJD {fmt_num(p.get('midpointMjdTai'))}). A positional coincidence with an "
                    "alert is a follow-up lead, not an identification.")
        return (f"Fink returned no Rubin/LSST alert rows within {r:g} arcsec at query time. Most positions have no alert; this does not mean the position "
                "has never been observed by Rubin.")
    if s == "mast":
        mast = svc.get("mast") or {}
        top = ", ".join(f"{c} {n}" for c, n in mast.get("by_collection", [])[:8])
        if nearest and nearest.get("separation_arcsec") is not None:
            return (f"{svc['n_results']} MAST CAOM observation(s) have footprints overlapping the {r:g} arcsec cone; counts by collection: {top}. "
                    f"The nearest field centre is {nearest['id']} ({nearest['properties'].get('obs_collection')}, {nearest['properties'].get('instrument_name')}) "
                    f"with s_ra/s_dec {nearest['separation_arcsec']:.2f} arcsec from the cone centre. These are archival observations of the field/target "
                    "(wide-field images such as TESS FFIs or PS1 skycells often have centres far from the cone), not detections of a new source.")
        if svc.get("n_results"):
            return (f"{svc['n_results']} MAST CAOM observation(s) have footprints overlapping the {r:g} arcsec cone; counts by collection: {top}. "
                    "No per-row s_ra/s_dec was available to rank field-centre separations. These are archival observations, not detections of a new source.")
        return f"No MAST CAOM observations overlap the {r:g} arcsec cone around {label}."
    if s == "jpl_sbdb":
        if nearest:
            p = nearest["properties"]
            return (f"SBDB resolves the designation to {nearest['name']} ({p.get('fullname')}), {p.get('orbit_class')}-class (NEO = {p.get('neo')}, PHA = {p.get('pha')}): "
                    f"H = {p.get('H')}, diameter = {p.get('diameter_km')} km, albedo = {p.get('albedo')}, rotation period = {p.get('rot_per_h')} h, spectral type {p.get('spec_B')}; "
                    f"orbit a = {p.get('a_au')} au, e = {p.get('e')}, i = {p.get('i_deg')} deg, period = {p.get('period_d')} d. SBDB gives physical/orbital parameters, not a sky position.")
        return "JPL SBDB did not resolve the designation; no orbital or physical parameters are available for this dossier."
    if s == "jpl_horizons":
        if nearest:
            p = nearest["properties"]
            return (f"Horizons predicts the geocentric astrometric position on {p.get('date_ut')} UT as RA {p.get('ra_hms')}, Dec {p.get('dec_dms')} "
                    f"(delta = {fmt_num(p.get('delta_au'))} au, range-rate = {fmt_num(p.get('deldot_km_s'))} km/s, S-T-O angle = {fmt_num(p.get('sto_angle_deg'))} deg). "
                    f"{svc['n_results']} daily row(s) span {HORIZONS_START} to {HORIZONS_STOP}; the object moves between them, so this position defines the cone centre only for the stated epoch.")
        return "Horizons returned no usable ephemeris row; no predicted position is available and the asteroid cone cannot be centred on the object."
    if s == "mpc":
        if nearest is None and svc["n_results"]:
            return (f"MPC returns {svc['n_results']:,} OBS80 observation lines; the observational arc runs from {svc['mpc'].get('first_date')} to {svc['mpc'].get('last_date')}. "
                    "The dossier records only the count and date range, not the individual observations.")
        return "MPC returned no OBS80 observation lines for this designation."
    if s == "fink_sso":
        atts = svc.get("attempts") or []
        att_txt = "; ".join(f"n_or_d={a['designation']!r}: {a['status']}" + (f" ({a.get('error', '')[:70]})" if a.get("error") else f" ({a.get('n_detections', 0)} detections)") for a in atts)
        if nearest:
            p = nearest["properties"]
            return (f"Fink /api/v1/sso returns {svc['n_results']} Rubin detection(s) for this object ({att_txt}); first detection at RA {nearest['ra']:.5f}, Dec {nearest['dec']:+.5f} "
                    f"(band {p.get('band')}, psfFlux = {fmt_num(p.get('psfFlux'))} nJy, MJD {fmt_num(p.get('midpointMjdTai'))}). These are direct Rubin detections of the moving object.")
        return (f"Fink /api/v1/sso returned no Rubin/LSST Solar System detections for this object (attempts: {att_txt}). This is an honest non-detection in Fink's current SSO database, "
                "not evidence that the object does not exist or was never observed by Rubin.")
    return f"Status {st}; {svc.get('n_results', 0)} row(s) returned."


def _log_service_step(log: RunLogger, svc: dict[str, Any], *, key: str, label: str, context_note: str = "",
                      field_context: bool = False) -> int:
    s = svc["service"]
    nearest = svc.get("nearest")
    result: dict[str, Any] = {
        "status": svc["status"], "n_results": svc.get("n_results", 0), "n_matches": svc.get("n_matches", 0),
        "radius_arcsec": svc.get("radius_arcsec"), "error": svc.get("error"),
    }
    if nearest:
        result["nearest"] = {"id": nearest.get("id"), "name": nearest.get("name"), "ra": nearest.get("ra"), "dec": nearest.get("dec"),
                             "separation_arcsec": nearest.get("separation_arcsec"), "properties": nearest.get("properties")}
    if s == "mast" and svc.get("mast"):
        result["by_collection"] = svc["mast"].get("by_collection")
    if s == "mpc" and svc.get("mpc"):
        result["mpc"] = {k: svc["mpc"].get(k) for k in ("n_observations", "first_date", "last_date", "first_observatory", "last_observatory")}
    if s == "fink_sso":
        result["attempts"] = svc.get("attempts")
    if s == "jpl_sbdb" and svc.get("sbdb"):
        result["sbdb"] = {"shortname": svc["sbdb"].get("shortname"), "fullname": svc["sbdb"].get("fullname"),
                          "orbit_class": svc["sbdb"].get("orbit_class"), "neo": svc["sbdb"].get("neo"), "pha": svc["sbdb"].get("pha"),
                          "elements": svc["sbdb"].get("elements"), "physical": {k: svc["sbdb"].get("physical", {}).get(k) for k in ("H", "diameter", "albedo", "rot_per", "spec_B")}}

    why = SERVICE_WHY[s]
    if field_context and s in ("exoplanet_archive", "gaia_archive", "hip2_catalog", "datalab", "fink_lsst", "mast"):
        why += (" For this asteroid dossier the cone is centred on the object's Horizons-predicted position at "
                f"{EPOCH_LABEL}: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.")
    caveats = list(SERVICE_CAVEATS[s])
    if context_note:
        caveats.append(context_note)
    how = svc.get("query")
    if isinstance(how, (dict, list)):
        how = _j(how, 1200)
    elif how is not None:
        how = str(how)
    if svc.get("notes"):
        how = (how or "") + " — " + svc["notes"]
    links = [svc["link"]] if svc.get("link") else []
    return log.step(
        key, f"{svc['label']}: {SERVICE_ACTION[s]}",
        why=why, how=how, inputs={"cone_centre": label, "radius_arcsec": svc.get("radius_arcsec"), "query": svc.get("query")},
        outputs={"evidence": svc.get("evidence_ids", []), "link": svc.get("link")},
        result=result, interpretation=_interpret_service(svc, label), caveats=caveats,
        evidence=svc.get("evidence_ids", []), links=links, explanation_keys=SERVICE_KEYS[s],
    )


# =========================================================================== dossier builders
def _run_cone_services(client: HttpClient, store: EvidenceStore, log: RunLogger, *, ra: float, dec: float,
                       radius_arcsec: float, cache_prefix: str, tag: str, label: str, field_context: bool = False) -> list[dict[str, Any]]:
    """Query the generic position services (and record the DESI note); returns the service records."""
    services: list[dict[str, Any]] = []
    ctx = (f"Cone centred on the Horizons-predicted position at {EPOCH_LABEL}; the asteroid moves, so positional matches are field context at that epoch, not the asteroid."
           if field_context else "")

    svc = query_nea(client, store, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"{cache_prefix}_nea", label=label, field_context=field_context)
    _log_service_step(log, svc, key=f"nea_{tag}", label=label, context_note=ctx, field_context=field_context)
    services.append(svc)

    svc = query_gaia(client, store, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"{cache_prefix}_gaia", label=label)
    _log_service_step(log, svc, key=f"gaia_{tag}", label=label, context_note=ctx, field_context=field_context)
    services.append(svc)

    svc = query_hip2(client, store, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"{cache_prefix}_hip2", label=label)
    _log_service_step(log, svc, key=f"hip2_{tag}", label=label, context_note=ctx, field_context=field_context)
    services.append(svc)

    svc = query_datalab(client, store, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"{cache_prefix}_datalab", label=label)
    _log_service_step(log, svc, key=f"datalab_{tag}", label=label, context_note=ctx, field_context=field_context)
    services.append(svc)

    svc = query_fink_cone(client, store, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"{cache_prefix}_fink_cone", label=label)
    _log_service_step(log, svc, key=f"fink_cone_{tag}", label=label, context_note=ctx, field_context=field_context)
    services.append(svc)

    svc = query_mast(client, store, ra=ra, dec=dec, radius_arcsec=radius_arcsec, cache_key=f"{cache_prefix}_mast", label=label)
    _log_service_step(log, svc, key=f"mast_{tag}", label=label, context_note=ctx, field_context=field_context)
    services.append(svc)

    svc = pl.not_queried_service("desi", notes=pl.DESI_NOT_QUERIED_NOTE, link=pl.desi_dr1_url())
    _log_service_step(log, svc, key=f"desi_{tag}", label=label, context_note="")
    services.append(svc)
    return services


def _finish_dossier(log: RunLogger, dossier: dict[str, Any], *, tag: str) -> None:
    target = dossier["target"]
    counts = dossier["counts"]
    log.step(
        f"dossier_{tag}", f"Assemble the dossier for {target.get('name')}",
        why=(
            "A dossier gathers every archive's answer for one sky position into a single, auditable record: per service the status "
            "(ok / empty / failed / not queried), how many rows came back, the nearest counterpart with its angular separation, key "
            "properties and a clickable link. Presenting all archives together makes it possible to see which counterparts agree and "
            "which archives simply do not cover this kind of object."
        ),
        how="Collect the per-service records produced by the logged queries, sort them into the standard service order and summarise counts.",
        inputs={"target": target},
        result={
            "counts": counts,
            "nearest_matches": dossier["nearest_matches"],
            "dossier_table": pl.dossier_table_markdown(dossier),
        },
        interpretation=(
            f"For {target.get('name')} the hub attempted {counts['total']} services: {counts['ok']} returned at least one positional/object match, "
            f"{counts['empty']} responded with zero rows, {counts['failed']} failed and {counts['not_queried']} was deliberately not queried (DESI). "
            "The nearest counterparts and their separations are listed in the dossier table; matches are positional candidates, not discovery claims."
        ),
        caveats=[
            "Different archives have different epochs, resolutions and passbands; a separation in arcseconds alone does not prove physical association.",
            "An empty result is not a failure and not evidence of absence: it can reflect magnitude limits (Hipparcos), footprint (Legacy Survey), or alert coverage (Fink).",
            "Failed services are recorded with their error and evidence; the dossier remains usable without them.",
        ],
        evidence=dossier.get("evidence_ids", []),
        links=[pl.legacysurvey_viewer_url(target["ra"], target["dec"])] if target.get("ra") is not None and target.get("dec") is not None else [],
        explanation_keys=["cone_search", "crossmatch_radius", "evidence_standard", "caveats_general"],
    )


def build_exoplanet_dossier(client: HttpClient, store: EvidenceStore, log: RunLogger, *, name: str, host: str,
                            ra: float, dec: float, radius_arcsec: float, cache_prefix: str, tag: str,
                            resolved_by: str = "NASA Exoplanet Archive pscomppars (demo target)") -> dict[str, Any]:
    radius = pl.clamp_radius(radius_arcsec)
    target = {
        "name": name, "host": host, "kind": "exoplanet_host", "ra": float(ra), "dec": float(dec),
        "ra_hms": pl.format_ra_hms(ra), "dec_dms": pl.format_dec_dms(dec),
        "ra_hms_colon": pl.format_sexagesimal(ra, dec).split()[0],
        "radius_arcsec": radius, "resolved_by": resolved_by,
        "position_note": "Cone centre is the host-star position reported by the NASA Exoplanet Archive (pscomppars).",
    }
    label = _target_label(target)
    log.step(
        f"target_{tag}", f"Target definition: {name}" + (f" around {host}" if host else ""),
        why=(
            "Before querying archives we fix the sky position and search radius. For a transiting planet the only observable position is "
            "the host star, so the planet's own name and the host's coordinates are used together; the radius sets how far a catalogue "
            "row may lie from the host and still be listed as a counterpart."
        ),
        how=f"Use RA = {ra}, Dec = {dec} (ICRS, degrees) from {resolved_by} with a {radius:g} arcsec cone; Gaia is capped to 30 arcsec and Fink is searched to 60 arcsec.",
        inputs={"name": name, "host": host, "ra": ra, "dec": dec, "radius_arcsec": radius},
        result={k: target[k] for k in ("name", "host", "ra", "dec", "ra_hms", "dec_dms", "radius_arcsec")},
        interpretation=f"{name} is a confirmed planet hosted by {host} at {pl.format_coords(ra, dec)}; the hub will now ask every archive what it has at this position within {radius:g} arcsec.",
        caveats=[
            "The planet itself is not at the host's position on the sky; matches are to the host star and to unrelated field objects.",
            "A 20 arcsec cone is wide enough to include nearby field stars as well as the host; separations are always reported so the reader can judge.",
        ],
        explanation_keys=["cone_search", "crossmatch_radius", "evidence_standard"],
    )
    services = _run_cone_services(client, store, log, ra=ra, dec=dec, radius_arcsec=radius, cache_prefix=cache_prefix, tag=tag, label=label)
    dossier = pl.assemble_dossier(target, services, notes=[
        "Cone centre is the host star's position from the NASA Exoplanet Archive.",
        "All positional matches are cross-references with quoted separations; no discovery is claimed.",
    ])
    _finish_dossier(log, dossier, tag=tag)
    return dossier


def build_asteroid_dossier(client: HttpClient, store: EvidenceStore, log: RunLogger, *, designation: str,
                           radius_arcsec: float, cache_prefix: str, tag: str,
                           sbdb_prefetched: dict[str, Any] | None = None) -> dict[str, Any]:
    radius = pl.clamp_radius(radius_arcsec)
    label = str(designation)

    # ---- 1. SBDB
    if sbdb_prefetched and sbdb_prefetched.get("sbdb_summary"):
        summary = sbdb_prefetched["sbdb_summary"]
        ev_ids = list(sbdb_prefetched.get("evidence_ids") or [])
        svc_sbdb = _sbdb_service_from_summary(summary, designation, ev_ids)
    else:
        svc_sbdb, summary = query_sbdb(client, store, designation=designation, cache_key=f"{cache_prefix}_sbdb")
        _log_service_step(log, svc_sbdb, key=f"sbdb_{tag}", label=label)
    command = str(summary.get("designation")) if summary and summary.get("designation") else str(designation)
    obj_name = (summary or {}).get("shortname") or str(designation)

    # ---- 2. Horizons (defines the cone centre for the epoch)
    svc_hor = query_horizons(client, store, command=command, cache_key=f"{cache_prefix}_horizons", label=obj_name)
    _log_service_step(log, svc_hor, key=f"horizons_{tag}", label=label)
    pos = svc_hor.get("nearest")
    if pos and pos.get("ra") is not None:
        ra, dec = float(pos["ra"]), float(pos["dec"])
        pos_props = pos.get("properties") or {}
    else:
        ra = dec = None
        pos_props = {}

    # ---- 3. MPC + Fink SSO (designation based, no position needed)
    svc_mpc = query_mpc(client, store, designation=command, cache_key=f"{cache_prefix}_mpc", label=obj_name)
    _log_service_step(log, svc_mpc, key=f"mpc_{tag}", label=label)
    short = obj_name
    if summary and summary.get("shortname"):
        short = str(summary["shortname"]).split(" ", 1)[1] if " " in str(summary["shortname"]) else str(summary["shortname"])
    fink_names = [str(command)] + ([short] if short and short != str(command) else [])
    svc_fink_sso = query_fink_sso(client, store, designations=fink_names, cache_key_prefix=f"{cache_prefix}_fink_sso", label=obj_name)
    _log_service_step(log, svc_fink_sso, key=f"fink_sso_{tag}", label=label)

    # ---- 4. Generic cone services at the Horizons position (field context at that epoch)
    if ra is not None and dec is not None:
        target = {
            "name": obj_name, "designation": command, "kind": "asteroid", "ra": ra, "dec": dec,
            "ra_hms": pl.format_ra_hms(ra), "dec_dms": pl.format_dec_dms(dec),
            "ra_hms_colon": pl.format_sexagesimal(ra, dec).split()[0],
            "radius_arcsec": radius, "epoch": EPOCH_LABEL,
            "resolved_by": f"JPL SBDB{' + JPL Horizons position' if pos else ''}",
            "position_note": (f"Cone centre is the JPL Horizons geocentric astrometric position at {EPOCH_LABEL} (RA {pos_props.get('ra_hms')}, "
                              f"Dec {pos_props.get('dec_dms')}); the asteroid moves, so generic-archive matches are field context at that epoch, not identifications of the asteroid."),
        }
        label = _target_label(target)
        log.step(
            f"target_{tag}", f"Target definition: {obj_name} at its {EPOCH_LABEL} Horizons position",
            why=(
                "An asteroid has no fixed sky position, so a cone search needs an epoch. We adopt the Horizons-predicted geocentric "
                "astrometric position for a fixed reproducible date (2026-12-01 00:00 UTC) as the cone centre. The generic archives "
                "(Exoplanet Archive, Gaia, Hipparcos, Legacy Survey, Fink conesearch, MAST) are then queried there as field context: "
                "they show which stars and observations occupy that line of sight, but they cannot identify the moving object."
            ),
            how=f"Horizons row 0 gives RA = {ra:.6f}, Dec = {dec:+.6f} deg; use it with a {radius:g} arcsec cone for the generic archives.",
            inputs={"designation": command, "epoch": EPOCH_LABEL, "ra": ra, "dec": dec, "radius_arcsec": radius},
            result={"name": obj_name, "ra": ra, "dec": dec, "ra_hms": target["ra_hms"], "dec_dms": target["dec_dms"],
                    "horizons_date_ut": pos_props.get("date_ut"), "delta_au": pos_props.get("delta_au"), "sto_angle_deg": pos_props.get("sto_angle_deg")},
            interpretation=(
                f"At {EPOCH_LABEL} Horizons places {obj_name} at RA {target['ra_hms']}, Dec {target['dec_dms']} (delta = {fmt_num(pos_props.get('delta_au'))} au). "
                "The generic cone queries below are therefore a snapshot of the field at that epoch; only the SBDB, Horizons, MPC and Fink SSO "
                "results describe the asteroid itself."
            ),
            caveats=[
                "The position is valid only for the stated epoch; the asteroid moves (Eros ~0.6 deg/day, Ceres ~0.5 deg/day near this date).",
                "Stars, galaxies and archival observations found in the cone are not counterparts of the asteroid.",
                "The fixed epoch (not today's date) is chosen so the dossier is reproducible from the cache.",
            ],
            evidence=[svc_hor.get("evidence_ids", [None])[0]] if svc_hor.get("evidence_ids") else [],
            explanation_keys=["sso", "ephemeris_residual", "cone_search"],
        )
        cone_services = _run_cone_services(client, store, log, ra=ra, dec=dec, radius_arcsec=radius, cache_prefix=cache_prefix,
                                           tag=tag, label=label, field_context=True)
    else:
        target = {
            "name": obj_name, "designation": command, "kind": "asteroid", "ra": None, "dec": None,
            "radius_arcsec": radius, "epoch": EPOCH_LABEL, "resolved_by": "JPL SBDB",
            "position_note": "No Horizons position was available, so the generic cone services could not be queried.",
        }
        cone_services = []
        for s in pl.CONE_SERVICES:
            if s == "desi":
                svc = pl.not_queried_service("desi", notes=pl.DESI_NOT_QUERIED_NOTE, link=pl.desi_dr1_url())
            else:
                svc = pl.failed_service(s, error="not attempted: no Horizons position available for this asteroid", link="")
            _log_service_step(log, svc, key=f"{s}_{tag}", label=str(designation))
            cone_services.append(svc)

    services = [svc_sbdb, svc_hor, svc_mpc, svc_fink_sso] + cone_services
    dossier = pl.assemble_dossier(target, services, notes=[
        f"SBDB, Horizons, MPC and Fink SSO describe the asteroid {obj_name}.",
        f"Generic-archive cone services (Exoplanet Archive, Gaia, Hipparcos-2, Legacy Survey DR10, Fink conesearch, MAST) were queried at the "
        f"Horizons-predicted position for {EPOCH_LABEL} and are field context at that epoch, not identifications of the asteroid.",
        "DESI DR1 is not queried (no public positional TAP cone service used here).",
    ])
    _finish_dossier(log, dossier, tag=tag)
    return dossier


def _sbdb_service_from_summary(summary: dict[str, Any], designation: str, ev_ids: list[str]) -> dict[str, Any]:
    el, ph = summary.get("elements", {}), summary.get("physical", {})
    des = str(summary.get("designation") or designation)
    props = {
        "fullname": summary.get("fullname"), "orbit_class": summary.get("orbit_class"), "neo": summary.get("neo"), "pha": summary.get("pha"),
        "H": ph.get("H"), "diameter_km": ph.get("diameter"), "albedo": ph.get("albedo"), "rot_per_h": ph.get("rot_per"),
        "spec_B": ph.get("spec_B"), "a_au": el.get("a"), "e": el.get("e"), "i_deg": el.get("i"), "q_au": el.get("q"), "period_d": el.get("per"),
    }
    match = {"id": des, "name": summary.get("shortname") or des, "ra": None, "dec": None, "separation_arcsec": None,
             "properties": props, "link": pl.sbdb_url(des)}
    svc = pl.assemble_service(
        service="jpl_sbdb", status="ok", n_results=1, matches=[match], link=pl.sbdb_url(des),
        query={"sstr": designation, "phys-par": 1, "ca-data": 1},
        notes="Physical and orbital parameters from JPL SBDB (resolved during name resolution); no sky position.",
        properties_line=(f"{summary.get('shortname')} ({summary.get('orbit_class')}); H={ph.get('H')}, D={ph.get('diameter')} km, "
                         f"a={el.get('a')} au, e={el.get('e')}, i={el.get('i')} deg, P={el.get('per')} d"),
        extra={"sbdb": summary},
    )
    svc["evidence_ids"] = ev_ids
    return svc


# =========================================================================== name resolution
def resolve_name(client: HttpClient, store: EvidenceStore, log: RunLogger, *, name: str, cache_prefix: str) -> dict[str, Any] | None:
    """Resolve an object name: NASA Exoplanet Archive (planets/hosts) first, then JPL SBDB (asteroids).

    Returns a resolution dict or None (after logging both failures).  Every query
    is evidenced, including the unsuccessful ones.
    """
    name = " ".join(str(name).split())
    escaped = name.replace("'", "''")
    cols = "pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag"
    adql = f"select {cols} from pscomppars where pl_name='{escaped}' or hostname='{escaped}'"
    nea_rows: list[dict[str, Any]] = []
    nea_err = ""
    nea_ev = None
    try:
        nea_rows, resp = cm.exoplanet_archive_tap(client, adql, timeout=90, cache_key=f"{cache_prefix}_resolve_nea")
        if nea_rows:
            exact = [r for r in nea_rows if str(r.get("pl_name", "")).lower() == name.lower()]
            row = exact[0] if exact else nea_rows[0]
            matched_on = "pl_name" if exact else "hostname"
            nea_ev = store.add(
                f"NASA Exoplanet Archive pscomppars resolves {name!r} to {row['pl_name']} around {row['hostname']} (matched on {matched_on}) at "
                f"RA {row['ra']}, Dec {row['dec']}; {len(nea_rows)} row(s) returned.",
                "exoplanet_archive", response=resp, query={"table": "pscomppars", "ADQL": adql}, excerpt=_j(nea_rows[:3]),
                interpretation=(
                    "Name resolution via the Exoplanet Archive uses the confirmed-planet table: an exact pl_name match identifies the planet, "
                    "while a hostname match identifies the system and its host-star coordinates. Those coordinates are the cone centre for the dossier."
                ),
                caveats="Hosts with several planets return several rows; the exact planet match is preferred, otherwise the first host row is used. SIMBAD is not reachable from this environment and is not used for resolution.",
                links=[pl.nea_overview_url(row["pl_name"])], tags=["exoplanet", "name-resolution"],
            )
            log.step(
                "resolve_name_nea", f"Resolve {name!r} with the NASA Exoplanet Archive",
                why=(
                    "The first step of a named-object dossier is to turn the name into coordinates and a verified identity. The Exoplanet "
                    "Archive's pscomppars table is authoritative for confirmed planets and their host stars, so it is queried first."
                ),
                how=f"TAP/ADQL: {adql}",
                inputs={"name": name},
                result={"matched_on": matched_on, "pl_name": row["pl_name"], "hostname": row["hostname"], "ra": row["ra"], "dec": row["dec"],
                        "n_rows": len(nea_rows), "planets_returned": [r.get("pl_name") for r in nea_rows]},
                interpretation=f"{name!r} resolved to the confirmed planet {row['pl_name']} around {row['hostname']} at {pl.format_coords(row['ra'], row['dec'])} (matched on {matched_on}).",
                caveats=[
                    "pscomppars lists confirmed planets only; unconfirmed candidates (TOI/KOI) are not resolved here.",
                    "If the name is a host with several planets, the first returned planet row supplies the coordinates; all returned planet names are logged.",
                ],
                evidence=[nea_ev], links=[pl.nea_overview_url(row["pl_name"])],
                explanation_keys=["cone_search", "crossmatch_radius"],
            )
            return {"kind": "exoplanet_host", "pl_name": row["pl_name"], "host": row["hostname"], "ra": float(row["ra"]), "dec": float(row["dec"]),
                    "planet": row, "resolved_by": "NASA Exoplanet Archive pscomppars", "evidence_ids": [nea_ev.id]}
        nea_ev = store.add(
            f"NASA Exoplanet Archive pscomppars returns no planet or host matching {name!r} (0 rows, HTTP 200).",
            "exoplanet_archive", response=resp, query={"table": "pscomppars", "ADQL": adql}, excerpt="[]",
            interpretation="The name is not a confirmed planet or host in pscomppars; resolution continues with the Solar System route (JPL SBDB).",
            caveats="A name absent from pscomppars may still be a star or an unconfirmed candidate; only the asteroid route is tried next.",
            tags=["exoplanet", "name-resolution", "empty"],
        )
    except Exception as exc:  # noqa: BLE001
        nea_err = f"{type(exc).__name__}: {exc}"
        nea_ev = _record_failure(
            store, claim=f"NASA Exoplanet Archive name-resolution query failed for {name!r}", source_key="exoplanet_archive",
            query_url=cm.EXOPLANET_ARCHIVE_TAP, query={"table": "pscomppars", "ADQL": adql}, error=nea_err,
            response=_cached_response(client, cm.EXOPLANET_ARCHIVE_TAP, {"query": adql, "format": "json"}, f"{cache_prefix}_resolve_nea"),
            interpretation="The Exoplanet Archive query failed; resolution falls through to the JPL SBDB asteroid route and both outcomes are evidenced.",
            tags=["exoplanet", "name-resolution"],
        )

    log.step(
        "resolve_name_nea_empty", f"{name!r} is not resolved by the NASA Exoplanet Archive; trying JPL SBDB",
        why=(
            "Names can refer to planets/hosts or to Solar System objects. When the Exoplanet Archive has no planet or host with this name "
            "the hub tries the JPL Small-Body Database, which is authoritative for asteroid and comet designations."
        ),
        how=f"TAP/ADQL pscomppars query returned no usable planet/host row ({nea_err or '0 rows'}); next: SBDB lookup sstr={name!r}.",
        inputs={"name": name},
        result={"nea_rows": 0, "nea_error": nea_err or None},
        interpretation=f"No confirmed planet or host named {name!r} was found in pscomppars. This is expected for asteroid names such as 'Ceres' or 'Eros'; it does not by itself mean the name is invalid.",
        caveats=["SIMBAD/Sesame are not reachable from this environment, so non-planet, non-asteroid names (e.g. arbitrary stars or galaxies) will not resolve and the hub will exit gracefully."],
        evidence=[nea_ev], explanation_keys=["cone_search", "sso"],
    )

    try:
        payload, resp = cm.sbdb_lookup(client, name, timeout=60, cache_key=f"{cache_prefix}_resolve_sbdb")
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {exc}"
        sbdb_ev = _record_failure(
            store, claim=f"JPL SBDB name-resolution lookup failed for {name!r}", source_key="jpl_sbdb", query_url=cm.SBDB_API,
            query={"sstr": name, "phys-par": 1, "ca-data": 1}, error=err,
            response=_cached_response(client, cm.SBDB_API, {"sstr": name, "phys-par": 1, "ca-data": 1}, f"{cache_prefix}_resolve_sbdb"),
            interpretation="Neither the Exoplanet Archive nor JPL SBDB could resolve this name; the run stops gracefully with both failures evidenced.",
            tags=["sbdb", "name-resolution"],
        )
        log.step(
            "resolve_name_failed", f"Name {name!r} could not be resolved by either the NASA Exoplanet Archive or JPL SBDB",
            why="Record the resolution failure explicitly so a reader can see which authorities were consulted and why the dossier was not built.",
            how=f"pscomppars: 0 rows ({nea_err or 'no error'}); SBDB: {err}",
            inputs={"name": name},
            result={"resolved": False, "nea_error": nea_err or None, "sbdb_error": err},
            interpretation=f"The name {name!r} is not a confirmed planet/host in pscomppars and not a Solar System object in JPL SBDB. No coordinates can be assigned, so no cone queries are made and no dossier is fabricated.",
            caveats=["SIMBAD is not reachable from this environment; a name that is only resolvable there will fail here.", "The failure is logged and evidenced; the process exits gracefully without a traceback."],
            evidence=[sbdb_ev], explanation_keys=["sso", "caveats_general"], level="warning",
        )
        return None

    summary = pl.parse_sbdb_summary(payload)
    des = str(summary.get("designation") or name)
    sbdb_ev = store.add(
        f"JPL SBDB resolves {name!r} to {summary.get('fullname')} (designation {des}, {summary.get('orbit_class')}-class, NEO={summary.get('neo')}, PHA={summary.get('pha')}).",
        "jpl_sbdb", response=resp, query={"sstr": name, "phys-par": 1, "ca-data": 1},
        excerpt=_j({"object": payload.get("object"), "orbit_class": payload.get("object", {}).get("orbit_class")}),
        interpretation=(
            "JPL SBDB is authoritative for asteroid and comet designations. A successful lookup supplies the canonical designation, orbit "
            "class and physical parameters; the asteroid route then uses Horizons to obtain the sky position at a fixed epoch."
        ),
        caveats="SBDB does not provide a sky position; the dossier position comes from a Horizons ephemeris at the fixed epoch 2026-12-01.",
        links=[pl.sbdb_url(des)], tags=["sbdb", "name-resolution", "sso"],
    )
    log.step(
        "resolve_name_sbdb", f"Resolve {name!r} with the JPL Small-Body Database",
        why=(
            "The name was not a confirmed planet or host, so the Solar System route is tried: SBDB resolves asteroid/comet designations and "
            "returns the canonical number/name, orbit class and physical parameters that the dossier needs."
        ),
        how=f"GET sbdb.api with sstr={name!r}, phys-par=1, ca-data=1.",
        inputs={"name": name},
        result={"designation": des, "shortname": summary.get("shortname"), "fullname": summary.get("fullname"),
                "orbit_class": summary.get("orbit_class"), "neo": summary.get("neo"), "pha": summary.get("pha")},
        interpretation=f"{name!r} resolved to {summary.get('fullname')} ({summary.get('orbit_class')}-class). Its sky position will be computed with JPL Horizons for {EPOCH_LABEL}.",
        caveats=["SBDB returns orbital/physical parameters, not a sky position.", "Asteroid designations can be numbers, names or provisional designations; SBDB accepts all of these."],
        evidence=[sbdb_ev], links=[pl.sbdb_url(des)], explanation_keys=["sso", "absolute_magnitude_h"],
    )
    return {"kind": "asteroid", "designation": des, "name": summary.get("shortname") or name, "sbdb_summary": summary,
            "resolved_by": "JPL SBDB", "evidence_ids": [sbdb_ev.id]}


# =========================================================================== master candidate ledger
def build_and_write_ledger(run_dir: Path) -> tuple[dict[str, Any], str, str]:
    """Scan other projects' latest results.json, write reports/candidate_ledger.md and a run-dir copy."""
    found = pl.scan_run_results(RUNS_DIR)
    entries = [pl.extract_ledger_entry(f["project"], f["run_id"], f["results"], evidence_count=f["evidence_count"]) for f in found]
    expected = pl.discover_projects(PROJECTS_DIR, RUNS_DIR)
    skipped = {f["project"]: f["skipped_runs"] for f in found if f.get("skipped_runs")}
    ledger = pl.build_ledger(entries, expected_projects=expected, generated_at=utc_now(), skipped_runs=skipped)
    md_reports = pl.render_ledger_markdown(ledger, link_prefix="../")
    md_run = pl.render_ledger_markdown(ledger, link_prefix="../../../")
    ensure_dir(REPORTS_DIR)
    (REPORTS_DIR / "candidate_ledger.md").write_text(md_reports, encoding="utf-8")
    (run_dir / "candidate_ledger.md").write_text(md_run, encoding="utf-8")
    return ledger, md_reports, md_run


def _log_ledger_steps(log: RunLogger, ledger: dict[str, Any], *, key_prefix: str = "ledger") -> None:
    entries = ledger.get("projects", [])
    rows = [[f"`{e['project']}`", e["run_id"], e["verdict"], ", ".join(e.get("objects") or []) or "—",
             "; ".join(f"{m['metric']}={fmt_num(m['value'], 4)}" for m in e.get("metrics", [])) or "—", e["evidence_count"]]
            for e in entries]
    log.step(
        f"{key_prefix}_scan", "Scan the workspace for every project's latest results.json",
        why=(
            "AstroScout is a workspace of independent pipelines, each writing its own run directory with a machine-readable "
            "results.json. A single master ledger that points at the latest run of every project lets a reader see all candidates "
            "and verdicts in one place and jump straight to the underlying report, evidence register and log for each one."
        ),
        how=(
            "Walk runs/<project>/<run_id>/results.json, exclude the crossmatch_hub's own runs and non-project directories (e.g. smoke), order "
            "run directories by name (UTC timestamps), and keep the newest readable results.json per project. Projects with no results are listed separately."
        ),
        inputs={"runs_dir": rel(RUNS_DIR), "excluded": ledger.get("excluded", [])},
        outputs={"reports/candidate_ledger.md": "written", "run copy": "candidate_ledger.md"},
        result={"projects_with_results": [e["project"] for e in entries], "projects_without_results": ledger.get("projects_without_results", []),
                "skipped_runs": ledger.get("skipped_runs", {})},
        interpretation=(
            f"{len(entries)} project(s) have results at ledger build time ({', '.join(e['project'] for e in entries) or 'none'}); "
            f"{len(ledger.get('projects_without_results', []))} known project(s) have no results yet "
            f"({', '.join(ledger.get('projects_without_results', [])) or 'none'}). The ledger is rebuilt from scratch on every hub run, so projects that "
            "finish later are picked up automatically the next time the hub (or the top-level run_all) runs."
        ),
        caveats=[
            "Only the latest run per project is included; earlier runs are not deleted and remain accessible in runs/<project>/.",
            "Verdict strings and metrics are copied verbatim from each project's results.json; the hub does not re-run or re-validate the analyses.",
            "Different projects store different fields; the generic extractor omits fields it cannot find rather than guessing.",
        ],
        explanation_keys=["evidence_standard", "caveats_general"],
    )
    if rows:
        log.step(
            f"{key_prefix}_aggregate", "Aggregate verdicts, candidate names, key metrics and evidence counts into the ledger",
            why=(
                "The summary table is the workspace-level view: project, latest run, verdict, object/candidate names, selected numeric "
                "metrics, evidence count and links to the run's report, evidence register, log and results. The per-project detail sections "
                "carry the normalised vetting checks so a reader can compare how each pipeline justified its verdict."
            ),
            how="Generic extraction: verdict/status, object names from target/targets/object/candidate fields, up to 10 selected numeric metrics found breadth-first in nested dicts, checks normalised to check/value/verdict, evidence count from evidence_ids / evidence_count / evidence.json.",
            inputs={"projects": [e["project"] for e in entries]},
            result={"table": md_table(["Project", "Latest run", "Verdict", "Object(s)", "Key metrics", "Evidence"], rows, max_col=160)},
            interpretation=(
                "Each row links back to the run directory that produced it. The ledger reports what the projects claim, with their "
                "evidence counts, as a triage index; it is not an independent verification of any candidate."
            ),
            caveats=[
                "Metric names are canonicalised by the extractor (e.g. period, depth_ppm, snr, chi2, residuals, ruwe, n_targets); the original JSON path is preserved in reports/candidate_ledger.md.",
                "A project whose results.json uses an unexpected schema still appears in the ledger with whatever fields could be extracted.",
            ],
            explanation_keys=["caveats_general"],
        )


# =========================================================================== reporting helpers
def _glance(dossier: dict[str, Any]) -> str:
    bits: list[str] = []
    for s in dossier["services"]:
        n = s.get("nearest")
        if s["service"] == "mast":
            if s["status"] == "ok" and s.get("n_results"):
                colls = (s.get("mast") or {}).get("by_collection") or []
                top = "/".join(f"{c} {k}" for c, k in colls[:3])
                bits.append(f"MAST {s['n_results']} obs" + (f" ({top})" if top else ""))
            continue
        if s["status"] == "ok" and n:
            if n.get("separation_arcsec") is not None:
                bits.append(f"{s['label'].split(' (')[0]} {n.get('name') or n.get('id')} ({n['separation_arcsec']:.2f}\")")
            else:
                bits.append(f"{s['label'].split(' (')[0]} {n.get('name') or n.get('id')}")
    return "; ".join(bits) or "no positional counterparts"


def _dossier_section_md(dossier: dict[str, Any], *, heading: str | None = None) -> str:
    target = dossier["target"]
    counts = dossier["counts"]
    lines: list[str] = []
    if heading:
        lines += [f"### {heading}", ""]
    lines += [
        f"- **Object:** {target.get('name')}" + (f" (host {target.get('host')})" if target.get("host") else "")
        + (f" · designation `{target.get('designation')}`" if target.get("designation") else ""),
        f"- **Kind:** {target.get('kind')} · **Resolved by:** {target.get('resolved_by')}",
    ]
    if target.get("ra") is not None and target.get("dec") is not None:
        lines.append(f"- **Cone centre (ICRS):** {pl.format_coords(target['ra'], target['dec'])} · **radius:** {target.get('radius_arcsec'):g} arcsec")
    if target.get("epoch"):
        lines.append(f"- **Position epoch:** {target['epoch']}")
    lines.append(f"- **Services:** {counts['ok']} ok · {counts['empty']} empty · {counts['failed']} failed · {counts['not_queried']} not queried (of {counts['total']})")
    if target.get("position_note"):
        lines.append(f"- **Position note:** {target['position_note']}")
    lines += ["", pl.dossier_table_markdown(dossier), ""]
    ev_ids = dossier.get("evidence_ids") or []
    if ev_ids:
        lines += [f"Evidence for this dossier: {', '.join(ev_ids)} (full URLs, raw responses and SHA-256 hashes in the evidence register).", ""]
    return "\n".join(lines)


def _strip_h1(md: str) -> str:
    """Drop a leading '# Title' and demote '##'/'###' headings so a standalone Markdown document embeds under a report section."""
    lines = md.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    out: list[str] = []
    for ln in lines:
        if ln.startswith("## ") or ln.startswith("### "):
            out.append("##" + ln)
        else:
            out.append(ln)
    return "\n".join(out).strip()


def _report_ledger_section(ledger: dict[str, Any]) -> str:
    entries = ledger.get("projects", [])
    rows = []
    for e in entries:
        links = e.get("links", {})
        link_cell = " · ".join(f"[{k}](../../../{links[k]})" for k in ("report", "evidence", "log") if k in links)
        rows.append([f"`{e['project']}`", e["run_id"], e["verdict"], ", ".join(e.get("objects") or []) or "—",
                     "; ".join(f"{m['metric']}={fmt_num(m['value'], 4)}" for m in e.get("metrics", [])) or "—", e["evidence_count"], link_cell])
    parts: list[str] = []
    if rows:
        # max_col is generous so that markdown links in the "Run links" column are never truncated
        parts.append(md_table(["Project", "Latest run (UTC)", "Verdict", "Object(s) / candidate(s)", "Key metrics", "Evidence items", "Run links"], rows, max_col=600))
    else:
        parts.append("_No other project results found at ledger build time._")
    parts.append("")
    if ledger.get("projects_without_results"):
        parts.append("**Projects with no results yet:** " + ", ".join(f"`{p}`" for p in ledger["projects_without_results"]))
        parts.append("")
    parts.append("The full per-project details (metrics with their JSON paths and normalised vetting checks) are in "
                 "[`reports/candidate_ledger.md`](../../../reports/candidate_ledger.md) and in the run-directory copy `candidate_ledger.md`.")
    return "\n".join(parts)


def _write_hub_report(run_dir: Path, title: str, log: RunLogger, store: EvidenceStore, *, mode: str, summary_md: str,
                      dossiers: list[dict[str, Any]], ledger: dict[str, Any], ledger_md_run: str,
                      results: dict[str, Any], findings_headers: list[str], findings_rows: list[list[Any]],
                      extra_limitations: list[str] | None = None, repro_steps: list[str] | None = None) -> Path:
    rep = ReportBuilder(PROJECT, title, run_dir, log, store)
    rep.summary(summary_md)
    if findings_rows:
        rep.findings_table(findings_headers, findings_rows)
    for i, d in enumerate(dossiers, start=1):
        t = d["target"]
        rep.section(f"Dossier {i}: {t.get('name')}" + (f" / {t.get('host')}" if t.get("host") else ""),
                    _dossier_section_md(d, heading=None))
    rep.section("Cross-archive agreement notes", "\n".join(
        f"**{d['target'].get('name')}**\n\n" + "\n".join(f"- {n}" for n in pl.cross_archive_notes(d)) for d in dossiers) or "_No dossiers in this run._")
    rep.section("Master candidate ledger", _report_ledger_section(ledger))
    rep.section("Master candidate ledger (full detail as written to reports/candidate_ledger.md)", _strip_h1(ledger_md_run), level=3)
    limitations = [
        "The hub is a cross-reference and triage tool: every match is a positional candidate with a quoted angular separation, not a discovery or a confirmed physical association.",
        "Catalogues differ in epoch, angular resolution, passband and depth. Gaia DR3 is at J2016.0, Hipparcos-2 at J1991.25, while Legacy Survey and MAST rows come from many epochs; no proper-motion propagation or epoch correction is applied.",
        "The match radius (default 20 arcsec) defines what is listed, not what is physically associated. At 20 arcsec a random field star has a small but non-zero chance of falling in the cone; crowded fields (e.g. the Galactic plane) have many chance alignments. Always judge a match by its separation relative to the astrometric uncertainties and the local source density.",
        "Archive values change over time (new planet parameters, updated astrometry, new observations and alerts); every evidence record keeps its retrieval timestamp, exact query URL, raw response bytes and SHA-256 hash so results can be reproduced from the cache.",
        "Some services can be slow or unavailable (Data Lab TAP, Fink); failures are caught per service, recorded as evidence with caveats, and marked `failed` in the dossier rather than hidden or retried indefinitely.",
        "For asteroid dossiers the generic-archive cone is centred on the Horizons-predicted position for a fixed epoch (2026-12-01T00:00 UTC); the asteroid moves, so generic-archive rows are field context at that epoch, not identifications of the asteroid. Only SBDB, Horizons, MPC and Fink SSO describe the asteroid itself.",
        "DESI DR1 is not queried: it is a spectroscopic survey with no public positional TAP cone service used here, and no DESI match or non-detection is claimed.",
        "SIMBAD/Sesame are not reachable from this environment; name resolution uses the NASA Exoplanet Archive (planets/hosts) and JPL SBDB (asteroids) only.",
        "The master candidate ledger copies each project's own verdict and numbers from its latest results.json without re-validation; verdict labels are project-specific.",
    ]
    rep.limitations(limitations + list(extra_limitations or []))
    rep.reproduction(repro_steps or [
        "`python projects/crossmatch_hub/run.py` (demo; add `--offline` to reuse the HTTP cache without network access).",
        "`python projects/crossmatch_hub/run.py cone --ra 217.3266477 --dec -3.4444994 --radius 20` for an arbitrary position.",
        "`python projects/crossmatch_hub/run.py dossier --name \"WASP-39 b\"` or `--name \"Ceres\"` to resolve a name first.",
        "`python projects/crossmatch_hub/run.py ledger` to rebuild only the master candidate ledger.",
        "`python -m pytest projects/crossmatch_hub/tests -q` runs the synthetic unit tests.",
        "`python scripts/verify_evidence.py` re-hashes every stored raw evidence file.",
    ])
    rep.add_json("mode", mode)
    rep.add_json("ledger", ledger)
    write_json(run_dir / "results.json", results)
    report_path = rep.write(results=results)
    return report_path


# =========================================================================== demo
def run_demo(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE_DEMO, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        "What do all the major archives know about WASP-39 b / WASP-39 and the asteroid (433) Eros, and what candidates and verdicts "
        "have the other AstroScout pipelines produced so far?",
        description=(
            "The crossmatch hub is the unified cross-matching and object-dossier layer of AstroScout. In one pass it queries every archive "
            "used by the other projects (NASA Exoplanet Archive, Gaia DR3, Hipparcos-2, Legacy Survey DR10, Fink/LSST alerts, MAST, and for "
            "asteroids JPL SBDB, JPL Horizons, MPC and Fink SSO) at a sky position, reports each counterpart with its angular separation and a "
            "link, and evidences every query. It then builds a master candidate ledger from the latest results.json of every other project. "
            "The hub is a cross-reference and triage tool: matches are positional candidates, not discoveries."
        ),
        targets=[{"dossier 1": "WASP-39 b / WASP-39 (exoplanet host)", "ra": DEMO_EXOPLANET["ra"], "dec": DEMO_EXOPLANET["dec"], "radius_arcsec": 20},
                 {"dossier 2": "(433) Eros (asteroid, resolved via JPL SBDB + Horizons at 2026-12-01T00:00 UTC)", "radius_arcsec": 20}],
        data_sources=[
            "NASA Exoplanet Archive TAP (pscomppars)", "Gaia DR3 TAP (gaiadr3.gaia_source)", "VizieR ASU (I/311/hip2, Harvard mirror)",
            "NOIRLab Astro Data Lab TAP (ls_dr10.tractor)", "Fink/LSST API (/api/v1/conesearch, /api/v1/sso)", "MAST CAOM (Mast.Caom.Cone)",
            "JPL SBDB API", "JPL Horizons API", "Minor Planet Center get-obs API", "Other AstroScout projects' runs/*/*/results.json (ledger)",
        ],
        astronomer_context=(
            "A single position carries information in many independent catalogues: which confirmed planets orbit there, which Gaia star "
            "sits at that astrometric position and whether its RUWE is normal, whether the star is bright enough for Hipparcos, what the "
            "Legacy Survey sees in deep imaging, whether Rubin alerts have been reported there, and which space telescopes have observed "
            "the field. For a Solar System object the sky position is epoch-dependent, so the dossier starts from the orbit (SBDB), the "
            "predicted position (Horizons), the observational record (MPC) and any Rubin detections (Fink SSO)."
        ),
        explanation_keys=["cone_search", "crossmatch_radius", "evidence_standard", "gaia_astrometry", "sso"],
    )

    try:
        # -------------------------------------------------------------- dossier 1: WASP-39 b / WASP-39
        log.step(
            "begin_dossiers", "Start the two demo dossiers: WASP-39 b / WASP-39 and (433) Eros",
            why=(
                "The demo exercises both halves of the hub. WASP-39 b is a bright, well-studied transiting hot Saturn around WASP-39 (V ~ 12.1): "
                "it should be recovered as a confirmed planet by the Exoplanet Archive, matched by Gaia DR3 and Legacy Survey, and be absent "
                "from Hipparcos (too faint). (433) Eros is a well-observed Amor-class near-Earth asteroid: SBDB, Horizons, MPC and (possibly) "
                "Fink SSO describe it, while the generic cone archives sample the sky at its predicted epoch position."
            ),
            how="Dossier 1: cone at RA 217.3266477, Dec -3.4444994 with radius 20 arcsec. Dossier 2: SBDB lookup '433' -> Horizons position at 2026-12-01 -> cone at that position with radius 20 arcsec + MPC + Fink SSO. Every service is attempted even if earlier ones fail.",
            result={"dossier_1": {"object": "WASP-39 b / WASP-39", "ra": DEMO_EXOPLANET["ra"], "dec": DEMO_EXOPLANET["dec"], "radius_arcsec": 20},
                    "dossier_2": {"object": "(433) Eros", "resolved_via": "JPL SBDB", "epoch": EPOCH_LABEL, "radius_arcsec": 20}},
            interpretation="Both dossiers use the same per-service query functions and the same evidence/logging machinery; only the target definition and the Solar System services differ.",
            caveats=["Each service is wrapped in its own try/except so a slow or failing archive cannot abort the demo; failures are logged and evidenced."],
            explanation_keys=["cone_search", "evidence_standard", "sso"],
        )
        d1 = build_exoplanet_dossier(client, store, log, name=DEMO_EXOPLANET["name"], host=DEMO_EXOPLANET["host"],
                                     ra=DEMO_EXOPLANET["ra"], dec=DEMO_EXOPLANET["dec"], radius_arcsec=DEMO_EXOPLANET["radius_arcsec"],
                                     cache_prefix="demo_wasp39_r20", tag="wasp39", resolved_by="demo target coordinates (NASA Exoplanet Archive pscomppars values)")
        d2 = build_asteroid_dossier(client, store, log, designation=DEMO_ASTEROID["designation"], radius_arcsec=DEMO_ASTEROID["radius_arcsec"],
                                    cache_prefix="demo_eros_r20", tag="eros")
        dossiers = [d1, d2]

        # -------------------------------------------------------------- master candidate ledger
        ledger, ledger_md_reports, ledger_md_run = build_and_write_ledger(run_dir)
        _log_ledger_steps(log, ledger)

        # -------------------------------------------------------------- report
        findings_headers = ["Dossier", "Object (kind)", "Cone centre (ICRS)", "Radius", "Services ok / empty / failed / n.q.", "Nearest counterparts (separation)"]
        findings_rows = []
        for d in dossiers:
            t = d["target"]
            c = d["counts"]
            findings_rows.append([
                t.get("name"), f"{t.get('kind')}" + (f" · epoch {t.get('epoch')}" if t.get("epoch") else ""),
                pl.format_coords(t["ra"], t["dec"]) if t.get("ra") is not None else "n/a",
                f"{t.get('radius_arcsec'):g}\"", f"{c['ok']} / {c['empty']} / {c['failed']} / {c['not_queried']}", _glance(d),
            ])

        def _nearest(d: dict[str, Any], service: str) -> str:
            s = next((x for x in d["services"] if x["service"] == service), None)
            if not s:
                return "not queried"
            if s["status"] == "failed":
                return "failed"
            n = s.get("nearest")
            if not n:
                return "empty"
            if n.get("separation_arcsec") is not None:
                return f"{n.get('name') or n.get('id')} ({n['separation_arcsec']:.3f}\")"
            return str(n.get("name") or n.get("id"))

        mast1 = next((x for x in d1["services"] if x["service"] == "mast"), {})
        mast2 = next((x for x in d2["services"] if x["service"] == "mast"), {})
        sbdb2 = next((x for x in d2["services"] if x["service"] == "jpl_sbdb"), {})
        hor2 = next((x for x in d2["services"] if x["service"] == "jpl_horizons"), {})
        mpc2 = next((x for x in d2["services"] if x["service"] == "mpc"), {})
        summary_md = (
            f"The hub built **{len(dossiers)} object dossiers** and the **master candidate ledger** in one run, recording "
            f"**{len(store.records)} evidence items** across {len({r.source_key for r in store.records})} sources.\n\n"
            f"**1. WASP-39 b / WASP-39** (RA 217.3266477, Dec -3.4444994; 20 arcsec cone). "
            f"NASA Exoplanet Archive: {_nearest(d1, 'exoplanet_archive')}. Gaia DR3: {_nearest(d1, 'gaia_archive')}. "
            f"Hipparcos-2: {_nearest(d1, 'hip2_catalog')}. Legacy Survey DR10: {_nearest(d1, 'datalab')}. "
            f"Fink alerts: {_nearest(d1, 'fink_lsst')}. MAST: {mast1.get('n_results', 0)} observations "
            f"({', '.join(f'{c} {n}' for c, n in (mast1.get('mast') or {}).get('by_collection', [])[:6])}). "
            f"DESI: not queried.\n\n"
            f"**2. (433) Eros** (Amor-class NEO; SBDB: {_nearest(d2, 'jpl_sbdb')}). "
            f"Horizons at {EPOCH_LABEL}: {_nearest(d2, 'jpl_horizons')}. "
            f"MPC: {mpc2.get('n_results', 0):,} OBS80 observation lines. Fink SSO: {_nearest(d2, 'fink_sso')}. "
            f"Field context at the Horizons position (20 arcsec cone): NASA Exoplanet Archive {_nearest(d2, 'exoplanet_archive')}; "
            f"Gaia DR3 {_nearest(d2, 'gaia_archive')}; Hipparcos-2 {_nearest(d2, 'hip2_catalog')}; Legacy Survey DR10 {_nearest(d2, 'datalab')}; "
            f"Fink alerts {_nearest(d2, 'fink_lsst')}; MAST {mast2.get('n_results', 0)} observations "
            f"({', '.join(f'{c} {n}' for c, n in (mast2.get('mast') or {}).get('by_collection', [])[:6])}).\n\n"
            f"**Master candidate ledger:** {ledger['n_projects_with_results']} project(s) with results "
            f"({', '.join(e['project'] for e in ledger['projects']) or 'none'}); "
            f"{len(ledger['projects_without_results'])} known project(s) without results yet "
            f"({', '.join(ledger['projects_without_results']) or 'none'}). Written to `reports/candidate_ledger.md` and copied into this run directory.\n\n"
            "All matches are positional cross-references with quoted separations; the hub makes no discovery claims."
        )

        results = {
            "project": PROJECT,
            "run_id": run_id,
            "mode": "demo",
            "verdict": "dossiers_built_and_ledger_aggregated",
            "targets": [d["target"] for d in dossiers],
            "dossiers": dossiers,
            "dossier_summaries": {
                d["target"]["name"]: {
                    "counts": d["counts"],
                    "services": {s["service"]: {"status": s["status"], "n_results": s["n_results"], "n_matches": s.get("n_matches", 0),
                                                "nearest": ({k: (s["nearest"] or {}).get(k) for k in ("id", "name", "ra", "dec", "separation_arcsec")}
                                                            if s.get("nearest") else None),
                                                "error": s.get("error"), "evidence_ids": s.get("evidence_ids", [])}
                                 for s in d["services"]},
                    "mast_by_collection": (next((x.get("mast") for x in d["services"] if x["service"] == "mast"), None) or {}).get("by_collection"),
                } for d in dossiers
            },
            "ledger": ledger,
            "artifacts": {"report": "report.md", "evidence": "evidence.md", "log": "log.md", "candidate_ledger": "candidate_ledger.md",
                          "reports_candidate_ledger": "reports/candidate_ledger.md"},
            "evidence_ids": store.ids(),
            "source_keys": sorted({r.source_key for r in store.records} | {"exoplanet_archive", "gaia_archive", "hip2_catalog", "datalab",
                                                                            "fink_lsst", "mast", "jpl_sbdb", "jpl_horizons", "mpc", "fink_sso", "desi_dr1"}),
        }
        report_path = _write_hub_report(run_dir, TITLE_DEMO, log, store, mode="demo", summary_md=summary_md, dossiers=dossiers,
                                        ledger=ledger, ledger_md_run=ledger_md_run, results=results,
                                        findings_headers=findings_headers, findings_rows=findings_rows)
        log.step(
            "write_report", "Write the evidence-backed report, dossier tables, master ledger and machine-readable results",
            why=(
                "A cross-match is only useful if an astronomer can audit where every counterpart came from. The report embeds the per-service "
                "dossier tables, cross-archive agreement notes, the master ledger, limitations, reproduction steps and the full evidence "
                "register (exact query URLs, retrieval times, raw response copies and SHA-256 hashes)."
            ),
            how="ReportBuilder writes report.md, report.json and copies the report to reports/crossmatch_hub.md; results.json holds both dossiers and the ledger; candidate_ledger.md is written to reports/ and to the run directory.",
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "candidate_ledger": "candidate_ledger.md", "reports_candidate_ledger": "reports/candidate_ledger.md"},
            result={"verdict": results["verdict"], "n_dossiers": len(dossiers), "evidence_count": len(store.records),
                    "ledger_projects": [e["project"] for e in ledger["projects"]]},
            interpretation=(
                f"The run directory is now self-contained: {len(dossiers)} dossier tables, cross-archive agreement notes, the master ledger "
                f"covering {ledger['n_projects_with_results']} project(s) and {len(store.records)} evidence items let a reader trace every row back "
                "to the exact query URL, raw response bytes and SHA-256 hash. The report states explicitly that matches are positional candidates "
                "and that DESI DR1 was not queried."
            ),
            caveats=[
                "Archive values change over time; each evidence record preserves the retrieval timestamp and raw bytes for this run.",
                "The report and ledger are a snapshot: re-running the hub refreshes cached values and picks up other projects' newest results.json.",
            ],
            evidence=store.records,
        )
        log.finish(
            "completed",
            summary=(
                f"Built {len(dossiers)} dossiers (WASP-39 b / WASP-39; 433 Eros) with {len(store.records)} evidence items; "
                f"dossier 1 services ok/empty/failed: {d1['counts']['ok']}/{d1['counts']['empty']}/{d1['counts']['failed']}; "
                f"dossier 2: {d2['counts']['ok']}/{d2['counts']['empty']}/{d2['counts']['failed']}; ledger covers {ledger['n_projects_with_results']} project(s)."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md", "results": "results.json",
                       "candidate ledger": "candidate_ledger.md", "reports/candidate_ledger.md": "../reports/candidate_ledger.md"},
            next_steps=[
                "Re-run the hub (or the top-level run_all) after other projects finish so the master ledger picks up their latest results.json.",
                "For a specific candidate, open its linked run report and evidence register from the ledger and check the separations and caveats quoted here.",
                "For an arbitrary position use `cone --ra ... --dec ... --radius ...`; for a named planet or asteroid use `dossier --name \"...\"`.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Crossmatch hub demo failed",
            why="Record the failure so the run directory still explains what happened and which evidence was already gathered.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
            interpretation="The hub demo did not complete; partial evidence and log entries are preserved for audit.",
            caveats=["A failure here is a bug or an unexpected response shape, not an astronomical result."],
            level="error",
        )
        try:
            store.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


# =========================================================================== cone / dossier runs
def _run_single_dossier(run_id: str | None, *, title: str, mode: str, offline: bool, console: bool,
                        exoplanet: dict[str, Any] | None = None, asteroid: dict[str, Any] | None = None,
                        resolve: str | None = None, radius_arcsec: float | None = None) -> Path:
    """Shared implementation for `cone` and `dossier` runs: one dossier + ledger + report.

    When ``resolve`` is given (the ``dossier --name`` path) the name is resolved first
    with the same run directory, logger and evidence store; the resolved target then
    replaces ``exoplanet``/``asteroid``.  If the name cannot be resolved the run ends
    gracefully with a logged, evidenced ``not_resolved`` result and no dossier.
    """
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, title, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)
    prefetched_resolution: dict[str, Any] | None = None
    target_desc = resolve or (exoplanet or asteroid or {}).get("name", "target")
    radius = pl.clamp_radius(radius_arcsec if radius_arcsec is not None else (exoplanet or asteroid or {}).get("radius_arcsec", DEFAULT_RADIUS_ARCSEC))

    log.begin(
        f"What do the AstroScout archives report for {target_desc}?",
        description=(
            "A single-object run of the crossmatch hub: query every archive used by the AstroScout projects at one sky position, record "
            "each query as evidence, and assemble an object dossier with per-service status, nearest counterpart, separation and link. "
            "For a named object the name is first resolved with the NASA Exoplanet Archive (planets/hosts) or JPL SBDB (asteroids). "
            "Matches are positional candidates, not discoveries."
        ),
        targets=[{"name": resolve, "radius_arcsec": radius}] if resolve else
                [{k: v for k, v in (exoplanet or asteroid or {}).items() if k in ("name", "host", "designation", "ra", "dec", "radius_arcsec", "kind")}],
        data_sources=["NASA Exoplanet Archive TAP", "Gaia DR3 TAP", "VizieR ASU I/311/hip2", "NOIRLab Data Lab TAP ls_dr10.tractor",
                      "Fink/LSST API", "MAST CAOM", "JPL SBDB / Horizons / MPC / Fink SSO (asteroids only)", "Other projects' results.json (ledger)"],
        astronomer_context=(
            "Cross-matching one position across independent archives shows which catalogues have a counterpart there, how far each "
            "counterpart lies from the cone centre, and which archives are simply blind to this kind of object. Every value is tied to "
            "an evidence item with a raw response and SHA-256 hash."
        ),
        explanation_keys=["cone_search", "crossmatch_radius", "evidence_standard"],
    )
    try:
        if resolve is not None:
            slug = _cache_slug(resolve)
            res = resolve_name(client, store, log, name=resolve, cache_prefix=f"dos_{slug}_r{radius:g}")
            if res is None:
                results = {
                    "project": PROJECT, "run_id": run_id, "mode": "dossier", "verdict": "name_not_resolved",
                    "query_name": resolve, "resolved": False, "dossiers": [], "evidence_ids": store.ids(),
                    "source_keys": sorted({r.source_key for r in store.records}),
                    "artifacts": {"evidence": "evidence.md", "log": "log.md", "results": "results.json"},
                }
                write_json(run_dir / "results.json", results)
                store.save()
                log.step(
                    "name_not_resolved", f"No dossier built: {resolve!r} could not be resolved",
                    why="A dossier needs a sky position. Without a resolution from the Exoplanet Archive or JPL SBDB there is no defensible coordinate to query, so the hub stops instead of guessing.",
                    how="Both resolution routes were queried and evidenced (pscomppars name query, SBDB sstr lookup); neither returned an object.",
                    inputs={"name": resolve},
                    result={"resolved": False, "dossiers": 0, "evidence": store.ids()},
                    interpretation=f"The name {resolve!r} was not found in the NASA Exoplanet Archive pscomppars table or in JPL SBDB. The run ends gracefully with the failed lookups logged and evidenced; no coordinates or matches were invented.",
                    caveats=["SIMBAD/Sesame are not reachable from this environment, so names resolvable only there are not supported.",
                             "A typo or an unconfirmed candidate designation would also produce this outcome."],
                    evidence=store.records, explanation_keys=["caveats_general"],
                )
                log.finish("not_resolved", summary=f"Name {resolve!r} could not be resolved by the NASA Exoplanet Archive or JPL SBDB; no dossier built.",
                           artifacts={"evidence register": "evidence.md", "run log": "log.md", "results": "results.json"},
                           next_steps=["Check the spelling, or supply coordinates directly with `cone --ra ... --dec ...`."])
                if console:
                    print(f"[{PROJECT}] could not resolve {resolve!r}; see {rel(run_dir / 'log.md')}")
                return run_dir
            prefetched_resolution = res
            if res["kind"] == "exoplanet_host":
                coords = f"ra{res['ra']:.5f}_dec{res['dec']:+.5f}_r{radius:g}".replace("+", "p").replace("-", "m").replace(".", "")
                exoplanet = {"name": res["pl_name"], "host": res["host"], "ra": res["ra"], "dec": res["dec"], "radius_arcsec": radius,
                             "kind": "exoplanet_host", "cache_prefix": f"dos_{slug}_{coords}", "tag": slug,
                             "resolved_by": "NASA Exoplanet Archive pscomppars (name resolution)"}
                asteroid = None
            else:
                asteroid = {"name": res["name"], "designation": res["designation"], "radius_arcsec": radius, "kind": "asteroid",
                            "cache_prefix": f"dos_{slug}_r{radius:g}", "tag": slug}
                exoplanet = None

        if exoplanet is not None:
            dossier = build_exoplanet_dossier(client, store, log, name=exoplanet["name"], host=exoplanet.get("host", ""),
                                              ra=exoplanet["ra"], dec=exoplanet["dec"], radius_arcsec=exoplanet["radius_arcsec"],
                                              cache_prefix=exoplanet["cache_prefix"], tag=exoplanet["tag"],
                                              resolved_by=exoplanet.get("resolved_by", "user-supplied coordinates"))
        else:
            assert asteroid is not None
            dossier = build_asteroid_dossier(client, store, log, designation=asteroid["designation"], radius_arcsec=asteroid["radius_arcsec"],
                                             cache_prefix=asteroid["cache_prefix"], tag=asteroid["tag"], sbdb_prefetched=prefetched_resolution)
        dossiers = [dossier]
        ledger, _ledger_md_reports, ledger_md_run = build_and_write_ledger(run_dir)
        _log_ledger_steps(log, ledger)

        t = dossier["target"]
        c = dossier["counts"]
        findings_rows = [[t.get("name"), f"{t.get('kind')}" + (f" · epoch {t.get('epoch')}" if t.get("epoch") else ""),
                          pl.format_coords(t["ra"], t["dec"]) if t.get("ra") is not None else "n/a", f"{t.get('radius_arcsec'):g}\"",
                          f"{c['ok']} / {c['empty']} / {c['failed']} / {c['not_queried']}", _glance(dossier)]]
        summary_md = (
            f"The hub built a dossier for **{t.get('name')}** at "
            f"{pl.format_coords(t['ra'], t['dec']) if t.get('ra') is not None else 'n/a'} with a {t.get('radius_arcsec'):g} arcsec cone, "
            f"recording **{len(store.records)} evidence items**. Services: {c['ok']} ok, {c['empty']} empty, {c['failed']} failed, "
            f"{c['not_queried']} not queried (of {c['total']}). Nearest counterparts: {_glance(dossier)}. "
            "All matches are positional candidates with quoted separations; no discovery is claimed."
        )
        results = {
            "project": PROJECT, "run_id": run_id, "mode": mode, "verdict": "dossier_built",
            "targets": [t], "dossiers": dossiers,
            "dossier_summaries": {t.get("name"): {
                "counts": c,
                "services": {s["service"]: {"status": s["status"], "n_results": s["n_results"], "n_matches": s.get("n_matches", 0),
                                            "nearest": ({k: (s["nearest"] or {}).get(k) for k in ("id", "name", "ra", "dec", "separation_arcsec")}
                                                        if s.get("nearest") else None),
                                            "error": s.get("error"), "evidence_ids": s.get("evidence_ids", [])}
                             for s in dossier["services"]},
                "mast_by_collection": (next((x.get("mast") for x in dossier["services"] if x["service"] == "mast"), None) or {}).get("by_collection"),
            }},
            "ledger": ledger,
            "artifacts": {"report": "report.md", "evidence": "evidence.md", "log": "log.md", "candidate_ledger": "candidate_ledger.md"},
            "evidence_ids": store.ids(),
            "source_keys": sorted({r.source_key for r in store.records}),
        }
        report_path = _write_hub_report(run_dir, title, log, store, mode=mode, summary_md=summary_md, dossiers=dossiers,
                                        ledger=ledger, ledger_md_run=ledger_md_run, results=results,
                                        findings_headers=["Dossier", "Object (kind)", "Cone centre (ICRS)", "Radius",
                                                          "Services ok / empty / failed / n.q.", "Nearest counterparts (separation)"],
                                        findings_rows=findings_rows)
        log.step(
            "write_report", "Write the evidence-backed report, dossier table, ledger copy and results.json",
            why="Every counterpart and every empty/failed service must be auditable from the report: query URLs, retrieval times, raw response copies and SHA-256 hashes are embedded alongside the dossier table.",
            how="ReportBuilder writes report.md/report.json and copies reports/crossmatch_hub.md; results.json holds the dossier and ledger; candidate_ledger.md is refreshed in reports/ and copied into the run directory.",
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json", "candidate_ledger": "candidate_ledger.md"},
            result={"verdict": results["verdict"], "counts": c, "evidence_count": len(store.records)},
            interpretation=(
                f"The run directory now holds the dossier table for {t.get('name')}, cross-archive agreement notes, a refreshed master ledger and "
                f"{len(store.records)} evidence items, so every status (ok/empty/failed/not queried), separation and link can be traced back to the "
                "exact query URL, raw response bytes and SHA-256 hash. Matches are positional candidates, not discovery claims."
            ),
            caveats=[
                "Archive values change over time; each evidence record preserves the retrieval timestamp and raw bytes for this run.",
                "The dossier is a snapshot at the stated cone centre, radius and (for asteroids) epoch; re-running refreshes values from the archives or cache.",
            ],
            evidence=store.records,
        )
        log.finish("completed", summary=f"Dossier for {t.get('name')}: {c['ok']} ok / {c['empty']} empty / {c['failed']} failed / {c['not_queried']} not queried; {len(store.records)} evidence items.",
                   artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md", "results": "results.json", "candidate ledger": "candidate_ledger.md"})
        return report_path
    except Exception as exc:  # noqa: BLE001
        log.step("error", "Crossmatch hub run failed", why="Record the failure so the run directory explains what happened.",
                 result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
                 interpretation="The run did not complete; partial evidence and log entries are preserved.", caveats=["A failure here is a bug or an unexpected response shape, not an astronomical result."], level="error")
        try:
            store.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


def run_cone(*, ra: float, dec: float, radius_arcsec: float = DEFAULT_RADIUS_ARCSEC, asteroid: str | None = None,
             label: str | None = None, run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    ra = float(ra) % 360.0
    dec = float(dec)
    radius = pl.clamp_radius(radius_arcsec)
    coords = f"ra{ra:.5f}_dec{dec:+.5f}_r{radius:g}".replace("+", "p").replace("-", "m").replace(".", "")
    if asteroid:
        slug = _cache_slug(asteroid)
        return _run_single_dossier(
            run_id, title=f"{TITLE_CONE} — {asteroid} at RA {ra:.5f}, Dec {dec:+.5f}", mode="cone", offline=offline, console=console,
            asteroid={"name": label or asteroid, "designation": asteroid, "radius_arcsec": radius, "kind": "asteroid",
                      "cache_prefix": f"cone_{slug}_{coords}", "tag": slug},
            exoplanet=None,
        )
    name = label or f"Position RA {ra:.6f}, Dec {dec:+.6f}"
    return _run_single_dossier(
        run_id, title=f"{TITLE_CONE} — RA {ra:.6f}, Dec {dec:+.6f} ({radius:g} arcsec)", mode="cone", offline=offline, console=console,
        exoplanet={"name": name, "host": "", "ra": ra, "dec": dec, "radius_arcsec": radius, "kind": "position",
                   "cache_prefix": f"cone_{coords}", "tag": "cone", "resolved_by": "user-supplied coordinates (cone subcommand)"},
    )


def run_dossier(*, name: str, radius_arcsec: float = DEFAULT_RADIUS_ARCSEC, run_id: str | None = None,
                offline: bool = False, console: bool = True) -> Path:
    """Resolve a named planet/host or asteroid and run the full cone dossier in one shared run directory."""
    radius = pl.clamp_radius(radius_arcsec)
    return _run_single_dossier(
        run_id, title=f"{TITLE_CONE} — named object {name!r} (resolved by name)", mode="dossier", offline=offline, console=console,
        resolve=name, radius_arcsec=radius,
    )


# =========================================================================== ledger-only run
def run_ledger(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE_LEDGER, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    log.begin(
        "What candidates and verdicts have all AstroScout projects produced in their latest runs?",
        description=(
            "Ledger-only run: scan runs/*/*/results.json for every project except crossmatch_hub, keep the latest run per project, extract "
            "verdicts, object/candidate names, selected numeric metrics, vetting checks, evidence counts and run links, and write "
            "reports/candidate_ledger.md plus a copy in this run directory. No external archive is queried, so no evidence items are created."
        ),
        targets=[{"scope": "runs/*/*/results.json (excluding crossmatch_hub)"}],
        data_sources=["Other AstroScout projects' results.json files (local workspace files; no external queries)"],
        astronomer_context=(
            "Each AstroScout project writes a self-contained run directory. The ledger is the workspace-level index that lets a reader "
            "see every project's latest verdict and candidate at a glance and follow the links to the underlying report, evidence register "
            "and log. It is a triage aid: the hub does not re-validate the projects' analyses."
        ),
        explanation_keys=["evidence_standard", "caveats_general"],
    )
    try:
        ledger, _md_reports, ledger_md_run = build_and_write_ledger(run_dir)
        _log_ledger_steps(log, ledger)
        entries = ledger.get("projects", [])
        summary_md = (
            f"The master candidate ledger was rebuilt from the latest `results.json` of each AstroScout project: "
            f"**{ledger['n_projects_with_results']} project(s) with results** ({', '.join(e['project'] for e in entries) or 'none'}) and "
            f"**{len(ledger['projects_without_results'])} project(s) without results yet** "
            f"({', '.join(ledger['projects_without_results']) or 'none'}). Written to `reports/candidate_ledger.md` and copied into this run "
            "directory. This run queried no external archive, so it has no evidence items; every project entry links to the run that holds "
            "its evidence."
        )
        results = {
            "project": PROJECT, "run_id": run_id, "mode": "ledger", "verdict": "ledger_built",
            "ledger": ledger, "evidence_ids": [], "source_keys": [],
            "artifacts": {"report": "report.md", "evidence": "evidence.md", "log": "log.md", "candidate_ledger": "candidate_ledger.md",
                          "reports_candidate_ledger": "reports/candidate_ledger.md"},
        }
        rep = ReportBuilder(PROJECT, TITLE_LEDGER, run_dir, log, store)
        rep.summary(summary_md)
        rep.section("Master candidate ledger", _strip_h1(ledger_md_run))
        rep.limitations(LEDGER_LIMITATIONS + ["This is a ledger-only run: no external archive was queried and no evidence items were created."])
        rep.reproduction([
            "`python projects/crossmatch_hub/run.py ledger` rebuilds `reports/candidate_ledger.md` from the latest `runs/*/*/results.json`.",
            "`python projects/crossmatch_hub/run.py` (demo) or `cone` / `dossier` also refresh the ledger as part of their run.",
            "`python -m pytest projects/crossmatch_hub/tests -q` runs the synthetic unit tests.",
        ])
        rep.add_json("mode", "ledger")
        rep.add_json("ledger", ledger)
        write_json(run_dir / "results.json", results)
        rep.write(results=results)
        log.step(
            "write_ledger", "Write reports/candidate_ledger.md, the run-directory copy and results.json",
            why="The ledger is the workspace-level deliverable of this run; it must be readable directly from reports/ and preserved inside the run directory for audit.",
            how="render_ledger_markdown writes reports/candidate_ledger.md with links relative to reports/ and candidate_ledger.md inside the run directory with links relative to runs/crossmatch_hub/<run>/; results.json stores the structured ledger.",
            outputs={"reports/candidate_ledger.md": "written", "candidate_ledger.md": "written in run directory", "results.json": "written", "report.md": "written"},
            result={"projects_with_results": [e["project"] for e in entries], "projects_without_results": ledger.get("projects_without_results", []),
                    "n_projects_with_results": ledger["n_projects_with_results"]},
            interpretation=f"The ledger now covers {ledger['n_projects_with_results']} project(s): {', '.join(e['project'] for e in entries) or 'none'}. Projects without results yet are listed explicitly so the absence is visible rather than silent.",
            caveats=LEDGER_LIMITATIONS,
            explanation_keys=["evidence_standard", "caveats_general"],
        )
        log.finish("completed", summary=f"Ledger covers {ledger['n_projects_with_results']} project(s); {len(ledger['projects_without_results'])} project(s) have no results yet.",
                   artifacts={"report": "report.md", "run log": "log.md", "results": "results.json", "candidate ledger": "candidate_ledger.md",
                              "reports/candidate_ledger.md": "../reports/candidate_ledger.md"})
        return run_dir / "report.md"
    except Exception as exc:  # noqa: BLE001
        log.step("error", "Crossmatch hub ledger run failed", why="Record the failure so the run directory explains what happened.",
                 result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
                 interpretation="The ledger run did not complete; the log is preserved.", caveats=["A failure here is a bug, not an astronomical result."], level="error")
        try:
            store.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


# =========================================================================== CLI
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="run.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = ap.add_subparsers(dest="command", metavar="{demo,cone,dossier,ledger}")

    def _common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--offline", action="store_true", help="use only cached HTTP responses (no network)")
        p.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
        p.add_argument("--no-console", action="store_true", help="suppress console progress output")

    p_demo = sub.add_parser("demo", help="build dossiers for WASP-39 b / WASP-39 and (433) Eros plus the master candidate ledger (default)")
    _common(p_demo)

    p_cone = sub.add_parser("cone", help="query all archives at an arbitrary sky position and save a dossier")
    p_cone.add_argument("--ra", type=float, required=True, help="ICRS right ascension in degrees [0, 360)")
    p_cone.add_argument("--dec", type=float, required=True, help="ICRS declination in degrees [-90, 90]")
    p_cone.add_argument("--radius", type=float, default=DEFAULT_RADIUS_ARCSEC, help=f"cone radius in arcsec (default {DEFAULT_RADIUS_ARCSEC:g}, clamped to 1-{pl.MAX_RADIUS_ARCSEC:g})")
    p_cone.add_argument("--asteroid", default=None, help="optional asteroid designation/name: adds SBDB, Horizons, MPC and Fink SSO services")
    p_cone.add_argument("--label", default=None, help="optional display name for the target")
    _common(p_cone)

    p_dos = sub.add_parser("dossier", help="resolve a named planet/host (NASA Exoplanet Archive) or asteroid (JPL SBDB) and run the cone dossier")
    p_dos.add_argument("--name", required=True, help='object name, e.g. "WASP-39 b", "WASP-39" or "Ceres"')
    p_dos.add_argument("--radius", type=float, default=DEFAULT_RADIUS_ARCSEC, help=f"cone radius in arcsec (default {DEFAULT_RADIUS_ARCSEC:g})")
    _common(p_dos)

    p_led = sub.add_parser("ledger", help="only aggregate other projects' latest results into reports/candidate_ledger.md")
    _common(p_led)
    return ap


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    commands = {"demo", "cone", "dossier", "ledger"}
    if not argv or (argv[0] not in commands and argv[0] not in ("-h", "--help")):
        argv = ["demo"] + argv
    parser = build_parser()
    args = parser.parse_args(argv)
    cmd = args.command or "demo"

    if cmd == "demo":
        run_demo(run_id=args.run_id, offline=args.offline, console=not args.no_console)
        return 0
    if cmd == "cone":
        if not (-90.0 <= args.dec <= 90.0):
            parser.error("--dec must be between -90 and 90 degrees")
        if not (0.0 <= args.ra < 360.0):
            parser.error("--ra must be between 0 (inclusive) and 360 (exclusive) degrees")
        if args.radius is None or args.radius <= 0:
            parser.error("--radius must be a positive number of arcseconds")
        run_cone(ra=args.ra, dec=args.dec, radius_arcsec=args.radius, asteroid=args.asteroid, label=args.label,
                 run_id=args.run_id, offline=args.offline, console=not args.no_console)
        return 0
    if cmd == "dossier":
        if not str(args.name).strip():
            parser.error("--name must not be empty")
        if args.radius is None or args.radius <= 0:
            parser.error("--radius must be a positive number of arcseconds")
        run_dossier(name=args.name, radius_arcsec=args.radius, run_id=args.run_id, offline=args.offline, console=not args.no_console)
        return 0
    if cmd == "ledger":
        run_ledger(run_id=args.run_id, offline=args.offline, console=not args.no_console)
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
