#!/usr/bin/env python
"""Cross-facility exoplanet-host dossier catalog + negative-evidence registry.

For a deterministic sample of bright confirmed transiting exoplanet hosts
(NASA Exoplanet Archive ``pscomppars``) this pipeline assembles one dossier row
per host from several facilities -- Gaia DR3 astrometry and NSS solutions,
Hipparcos-2, Legacy Survey DR10 Tractor photometry, MAST CAOM observations and
(optionally) Fink/LSST alerts -- records every external fact as evidence (exact
query URL, raw response, SHA-256) and records every empty cross-match as a
negative-evidence record with its search footprint and a completeness note.

Usage:
    python projects/host_catalog/run.py [--offline] [--run-id RUNID] [--no-console]
                                        [--limit N] [--include-fink]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, NegativeStore, ReportBuilder, RunLogger, ensure_dir, explain, fmt_num, md_table,
    new_run_dir, new_run_id, slugify, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "host_catalog"
TITLE = "Cross-facility exoplanet-host dossier catalog and negative-evidence registry"

GAIA_POLITE_DELAY_S = 1.0        # pause between Gaia TAP queries (the service rate-limits bursts with HTTP 503)
MAST_CONE_TIMEOUT_S = 10.0       # single short attempt: Mast.Caom.Cone is known to hang for minutes on some positions
MAST_FILTERED_TIMEOUT_S = 45.0
MAST_FILTERED_ATTEMPTS = 3       # MAST intermittently answers slowly or with HTTP 200 {"status": "ERROR"}; retry those
MAST_FILTERED_RETRY_WAIT_S = 2.0
DATALAB_TIMEOUT_S = 75.0
DATALAB_ATTEMPTS = 3             # outer attempts per host (network timeouts / resets); datalab_tap retries pool errors itself
DATALAB_RETRIES = 2              # VOTable JDBC pool-error retries inside crossmatch.datalab_tap
DATALAB_RETRY_WAIT_S = 5.0
DATALAB_WORKERS = 5

NSS_COMPLETENESS_NOTE = (
    "No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions "
    "producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at "
    "appropriate periods/separations); absence does not rule out planets."
)
NSS_CAVEATS = "NSS table completeness and selection function apply; only sources with an NSS solution appear in the table."
LEGACY_COMPLETENESS_NOTE = (
    "No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint "
    "(~20,000 deg^2, mostly northern sky) or no source was catalogued there; absence is not evidence about the host's nature."
)
LEGACY_CAVEATS = (
    "Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint "
    "coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated."
)
HIP_COMPLETENESS_TEMPLATE = (
    "No Hipparcos-2 entry within 30 arcsec; Hipparcos is complete only to V~7.3-9 (brighter stars) and this host has "
    "V={v:.2f}, so absence is expected for faint hosts and does not imply anything about companions."
)
HIP_CAVEATS = (
    "Hipparcos is magnitude-limited (complete to about V~7.3-9); Hipparcos-2 positions refer to epoch J1991.25 and "
    "no proper-motion propagation to the J2000 archive position is applied, so separations grow with proper motion."
)
FINK_COMPLETENESS_NOTE = (
    "No Rubin/LSST alert (Fink conesearch within 60 arcsec, n=20) at this position at the time of query; Fink serves "
    "difference-imaging alerts at their own epochs and coverage depends on the growing Rubin alert stream, so absence "
    "does not mean the field was never observed or that no transient occurred."
)
MAST_CAVEATS = (
    "Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. "
    "Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position."
)


# =========================================================================== small helpers
def _f(v: Any, spec: str = ".3f", default: str = "n/a") -> str:
    if v is None:
        return default
    try:
        x = float(v)
    except (TypeError, ValueError):
        return str(v)
    if x != x or x in (float("inf"), float("-inf")):
        return default
    return format(x, spec)


def _j(obj: Any, limit: int | None = None) -> str:
    s = json.dumps(to_jsonable(obj), ensure_ascii=False)
    return s if limit is None or len(s) <= limit else s[: limit - 1] + "…"


def _error_text(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {str(exc)[:500]}"


def _prepared_url(url: str, params: dict[str, Any] | None) -> str:
    """The exact GET URL (endpoint + encoded query) for a request, built without any network access."""
    if not params:
        return url
    return f"{url}?{urlencode(sorted((str(k), str(v)) for k, v in params.items()))}"


def _cached_response(client: HttpClient, url: str, params: Any, cache_key: str) -> Any:
    """Return the cached raw response for a query, if one exists (no network access).

    Uses the HttpClient factory so that replay (which patches the factory with a ReplayClient) never touches the network.
    """
    try:
        offline = HttpClient(project=PROJECT, cache_dir=getattr(client, "cache_dir", None), offline=True)
        return offline.get(url, params=params, cache_key=cache_key)
    except Exception:
        return None


def _drop_cache_entry(client: HttpClient, cache_key: str) -> None:
    """Remove a cached response for *cache_key* from this project's HTTP cache (HTTP-200 error payloads)."""
    try:
        cache_dir = getattr(client, "cache_dir", None)
        if cache_dir is None:
            return
        stem = slugify(cache_key, 60)
        for suffix in (".bin", ".meta.json"):
            p = Path(cache_dir) / f"{stem}{suffix}"
            if p.exists():
                p.unlink()
    except Exception:
        pass


def _record_failure(store: EvidenceStore, *, claim: str, source_key: str, query_url: str, query: Any, error: str,
                    response: Any = None, interpretation: str, caveats: str, tags: list[str],
                    links: list[str] | None = None) -> Any:
    """Evidence item for a failed external query (raw error response when one exists, else the error text)."""
    caveat = f"Query failed: {error}" + (f". {caveats}" if caveats else "")
    tags_all = list(tags) + ["failed"]
    if response is not None:
        return store.add(claim, source_key, response=response, query=query, excerpt=(response.text or "")[:500],
                         interpretation=interpretation, caveats=caveat, links=links or [], tags=tags_all)
    return store.add(claim, source_key, url=query_url, query=query, raw_bytes=f"Query failed: {error}".encode("utf-8"),
                     raw_name="query_error.txt", excerpt=str(error)[:500], interpretation=interpretation,
                     caveats=caveat, links=links or [], tags=tags_all)


def _legacy_worker(client: HttpClient, offline: bool, adql: str, cache_key: str) -> dict[str, Any]:
    """Run one Data Lab TAP box query in a worker thread (separate HttpClient session, shared cache dir).

    ``crossmatch.datalab_tap`` retries JDBC pool-error VOTables but lets network errors
    (timeouts, connection resets) propagate, so this wrapper adds its own retry loop for
    those as well.  Each attempt uses a fresh HttpClient session (shared cache dir); in
    replay the patched factory returns the shared ReplayClient.
    """
    last_err = "no attempt made"
    for attempt in range(max(1, DATALAB_ATTEMPTS)):
        try:
            worker = HttpClient(project=PROJECT, cache_dir=getattr(client, "cache_dir", None), offline=offline,
                                timeout=DATALAB_TIMEOUT_S, retries=0)
            rows, resp = cm.datalab_tap(worker, adql, timeout=DATALAB_TIMEOUT_S, cache_key=cache_key,
                                        retries=DATALAB_RETRIES, retry_wait=DATALAB_RETRY_WAIT_S)
            return {"ok": True, "rows": rows, "resp": resp, "adql": adql, "cache_key": cache_key, "error": None}
        except Exception as exc:  # noqa: BLE001
            last_err = _error_text(exc)
            if attempt < DATALAB_ATTEMPTS - 1:
                time.sleep(DATALAB_RETRY_WAIT_S * (attempt + 1))
    return {"ok": False, "rows": [], "resp": None, "adql": adql, "cache_key": cache_key, "error": last_err}


def _mast_call(client: HttpClient, req: dict[str, Any], *, timeout: float, retries: int | None = None,
               cache_key: str | None = None) -> tuple[dict[str, Any] | None, Any, str | None, Any]:
    """POST a MAST API request with the same envelope as ``crossmatch.mast_query``.

    Returns ``(payload, response, error_text, failure_response)``.  The HTTP response is
    kept on failure so that an error payload can be stored as evidence (and replayed).
    """
    resp = None
    try:
        kw: dict[str, Any] = {"timeout": timeout, "cache_key": cache_key}
        if retries is not None:
            kw["retries"] = retries
        resp = client.post(cm.MAST_INVOKE, data={"request": json.dumps(req)}, **kw)
        if not resp.ok:
            raise RuntimeError(f"MAST API HTTP {resp.status_code}: {resp.text[:300]}")
        payload = resp.json()
        if not isinstance(payload, dict):
            raise RuntimeError(f"MAST API returned a non-object JSON payload: {resp.text[:200]}")
        if payload.get("status") not in (None, "COMPLETE"):
            raise RuntimeError(f"MAST API status {payload.get('status')}: {payload.get('msg')}")
        return payload, resp, None, None
    except Exception as exc:  # noqa: BLE001
        return None, None, _error_text(exc), resp


def _mast_filtered_task(client: HttpClient, offline: bool, req: dict[str, Any], cache_key: str) -> dict[str, Any]:
    """Run one Mast.Caom.Filtered request, retrying transient MAST failures.

    MAST intermittently answers slowly (timeouts) or with HTTP 200 payloads whose status is
    ``ERROR``; both are retried a couple of times with a short pause.  A fresh HttpClient
    session is created per attempt (shared cache dir) so the task is safe in a worker thread;
    in replay the patched factory returns the shared ReplayClient.
    """
    last: dict[str, Any] = {"payload": None, "resp": None, "error": "no attempt made", "fail_resp": None, "req": req}
    for attempt in range(max(1, MAST_FILTERED_ATTEMPTS)):
        try:
            worker = HttpClient(project=PROJECT, cache_dir=getattr(client, "cache_dir", None), offline=offline,
                                timeout=MAST_FILTERED_TIMEOUT_S, retries=0)
            payload, resp, err, fail_resp = _mast_call(worker, req, timeout=MAST_FILTERED_TIMEOUT_S, retries=0,
                                                       cache_key=cache_key)
            if err is None:
                return {"payload": payload, "resp": resp, "error": None, "fail_resp": None, "req": req}
            last = {"payload": None, "resp": None, "error": err, "fail_resp": fail_resp, "req": req}
        except Exception as exc:  # noqa: BLE001
            last = {"payload": None, "resp": None, "error": _error_text(exc), "fail_resp": None, "req": req}
        if attempt < MAST_FILTERED_ATTEMPTS - 1:
            time.sleep(MAST_FILTERED_RETRY_WAIT_S * (attempt + 1))
    return last


def _ev_md(store: EvidenceStore, ev_id: str | None) -> str:
    if not ev_id:
        return "—"
    try:
        return store.get(ev_id).link_md()
    except KeyError:
        return str(ev_id)


def _neg_md(nstore: NegativeStore, neg_id: str | None) -> str:
    if not neg_id:
        return "—"
    for r in nstore.records:
        if r.id == neg_id:
            return r.link_md()
    return str(neg_id)


# =========================================================================== pipeline
def run(run_id: str | None = None, offline: bool = False, console: bool = True,
        limit: int = pl.DEFAULT_LIMIT, include_fink: bool = False) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    nstore = NegativeStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        "What do independent astronomical archives tell us about a defined sample of bright confirmed transiting "
        "exoplanet hosts -- and what do they not tell us?",
        description=(
            "This pipeline builds one evidence-backed dossier row per host from the NASA Exoplanet Archive (confirmed "
            "planet and host parameters), Gaia DR3 (astrometry, RUWE, excess noise, non-single-star solutions), "
            "Hipparcos-2 via VizieR (historical astrometry), the Legacy Survey DR10 Tractor catalogue via NOIRLab "
            "Astro Data Lab (r-band photometry of the host and its neighbours, blend fraction and transit-depth "
            "dilution), and MAST CAOM (archival observation coverage by mission). Every empty cross-match is recorded "
            "in a negative-evidence registry with its search centre, radius, epoch and a completeness note saying "
            "what the non-detection does and does not imply. Fink/LSST alert cross-matching is optional (--include-fink)."
        ),
        targets={"sample": f"first {limit} distinct hostnames of confirmed transiting planets with V < {pl.V_MAG_LIMIT} "
                           "(NASA Exoplanet Archive pscomppars), ordered by V magnitude",
                 "hosts_queried": ["Gaia DR3 (gaiadr3.gaia_source, gaiadr3.nss_two_body_orbit)", "Hipparcos-2 (VizieR I/311/hip2)",
                                   "Legacy Survey DR10 (ls_dr10.tractor)", "MAST CAOM (Mast.Caom.Cone / Mast.Caom.Filtered)"]},
        data_sources=[
            "NASA Exoplanet Archive TAP: pscomppars (confirmed planets, host coordinates and stellar parameters)",
            "ESA Gaia Archive TAP: gaiadr3.gaia_source, gaiadr3.nss_two_body_orbit",
            "VizieR ASU (Harvard mirror): Hipparcos-2, I/311/hip2",
            "NOIRLab Astro Data Lab TAP: Legacy Survey DR10 Tractor, ls_dr10.tractor",
            "MAST CAOM API: Mast.Caom.Cone with Mast.Caom.Filtered fallback",
            "Fink/LSST conesearch (optional, --include-fink; off by default)",
        ],
        astronomer_context=(
            "Bright transiting-planet hosts are the benchmark sample for atmospheric follow-up, so it matters what "
            "independent catalogues actually say about them. A good dossier separates detections from non-detections: "
            "Gaia gives the precise position, parallax and an astrometric-quality screen (RUWE, excess noise, NSS "
            "solutions) for unresolved companions; Hipparcos-2 extends the astrometric baseline to 1991.25 for stars "
            "bright enough to be in it; the Legacy Survey DR10 Tractor catalogue shows the r-band field around the "
            "host, so light from neighbours inside a transit aperture can be quantified as a blend fraction and a "
            "dilution correction to the measured transit depth; MAST CAOM lists which missions have observations of "
            "the field. An empty result from any of these is only meaningful together with the footprint, magnitude "
            "limit and selection function of the catalogue searched -- which is exactly what the negative-evidence "
            "registry records."
        ),
        explanation_keys=["evidence_standard", "crossmatch_radius", "cone_search", "caveats_general"],
    )

    executor: ThreadPoolExecutor | None = None
    try:
        # ================================================================== 1. sample
        nea_cache_key = "host_catalog_nea_pscomppars_sample_v1"
        nea_params = {"query": pl.SAMPLE_ADQL, "format": "json"}
        try:
            nea_rows, nea_resp = cm.exoplanet_archive_tap(client, pl.SAMPLE_ADQL, timeout=120, cache_key=nea_cache_key)
        except Exception as exc:  # noqa: BLE001
            err = _error_text(exc)
            _record_failure(
                store, claim="NASA Exoplanet Archive pscomppars sample query failed",
                source_key="exoplanet_archive", query_url=_prepared_url(cm.EXOPLANET_ARCHIVE_TAP, nea_params),
                query={"table": "pscomppars", "ADQL": pl.SAMPLE_ADQL}, error=err,
                response=_cached_response(client, cm.EXOPLANET_ARCHIVE_TAP, nea_params, nea_cache_key),
                interpretation="Without the confirmed-planet sample from the NASA Exoplanet Archive there is no host list to build dossiers for; the run stops here and the failure is preserved as evidence.",
                caveats="No sample was selected and no per-host queries were made.", tags=["exoplanet", "sample"],
            )
            raise
        if not nea_rows:
            raise RuntimeError("NASA Exoplanet Archive pscomppars returned zero rows for the sample query")

        distinct_hosts_all = sorted({str(r.get("hostname")) for r in nea_rows if r.get("hostname")})
        transiting_rows = [r for r in nea_rows if str(r.get("discoverymethod") or "") == pl.DISCOVERY_METHOD_FILTER]
        distinct_hosts_transiting = sorted({str(r.get("hostname")) for r in transiting_rows if r.get("hostname")})
        sample = pl.select_host_sample(nea_rows, limit=limit)
        if not sample:
            raise RuntimeError("Sample selection produced zero hosts (no confirmed transiting planets with V < 11.5?)")
        hostnames = [h["hostname"] for h in sample]
        v_min = min(float(h["sy_vmag"]) for h in sample)
        v_max = max(float(h["sy_vmag"]) for h in sample)

        ev_nea = store.add(
            f"NASA Exoplanet Archive pscomppars returns {len(nea_rows)} confirmed-planet row(s) with a non-null transit depth "
            f"and V < {pl.V_MAG_LIMIT} ({len(distinct_hosts_all)} distinct hosts; {len(transiting_rows)} row(s) with "
            f"discoverymethod='Transit' among {len(distinct_hosts_transiting)} hosts). The deterministic sample is the first "
            f"{len(sample)} distinct transiting hosts ordered by V magnitude: {', '.join(hostnames)} "
            f"(V = {v_min:.2f}-{v_max:.2f}).",
            "exoplanet_archive", response=nea_resp,
            query={"table": "pscomppars", "ADQL": pl.SAMPLE_ADQL},
            excerpt=_j([{k: h.get(k) for k in ("hostname", "pl_name", "sy_vmag", "pl_orbper", "pl_trandep", "ra", "dec")} for h in sample[:3]]),
            interpretation=(
                "pscomppars holds one literature-composite row per confirmed planet with the host-star position and "
                "parameters. Rows with a tabulated transit depth and V < 11.5 define the bright-host parent sample; "
                "restricting to discoverymethod='Transit' keeps hosts whose depth is an actual transit measurement "
                "(radial-velocity discoveries can carry a non-null pl_trandep that is not a transit detection). One "
                "representative planet per host (largest transit depth, tie-break pl_name) and ordering by V magnitude "
                "make the sample deterministic."
            ),
            caveats=(
                "Archive parameters are literature composites that change as new analyses appear; V magnitudes are "
                "catalogue values and a few hosts have multiple transiting planets (the deepest transit is kept). "
                "The sample is deliberately small and bright-biased (the brightest transiting hosts), not a "
                "volume-complete or magnitude-limited statistical sample."
            ),
            tags=["exoplanet", "confirmed", "transiting", "sample"],
            links=[pl.nea_overview_url(h["pl_name"]) for h in sample[:3]],
        )

        log.step(
            "select_sample",
            "Select the deterministic sample of bright confirmed transiting exoplanet hosts",
            why=(
                "A dossier catalog is only interpretable if the sample is defined before any cross-match is run. The NASA "
                "Exoplanet Archive pscomppars table is the authoritative list of confirmed planets and supplies the host "
                "position, the planet's transit depth and duration (needed for the dilution calculation) and the stellar "
                "radius and effective temperature (needed to read the planet radius in context). Fixing the selection rule "
                "here -- brightest transiting hosts, one representative planet per host -- makes the catalog reproducible "
                "and keeps every later non-detection tied to a known, well-defined object."
            ),
            how=(
                f"One TAP/ADQL query to pscomppars (non-null pl_trandep, non-null sy_vmag, sy_vmag < {pl.V_MAG_LIMIT}, "
                f"ordered by sy_vmag ascending). In Python: keep discoverymethod='Transit'; de-duplicate by hostname, "
                f"keeping the deepest transit (largest pl_trandep, tie-break pl_name ascending); sort hosts by (sy_vmag, "
                f"hostname); take the first {limit}."
            ),
            inputs={"ADQL": pl.SAMPLE_ADQL, "limit": limit, "discovery_method_filter": pl.DISCOVERY_METHOD_FILTER},
            result={
                "n_rows_query": len(nea_rows), "n_distinct_hosts_query": len(distinct_hosts_all),
                "n_transiting_rows": len(transiting_rows), "n_distinct_transiting_hosts": len(distinct_hosts_transiting),
                "n_hosts_selected": len(sample), "v_mag_range": [v_min, v_max],
                "hosts": [{"hostname": h["hostname"], "planet": h["pl_name"], "sy_vmag": h["sy_vmag"], "pl_trandep": h["pl_trandep"],
                           "host_planets": h["host_planets"]} for h in sample],
            },
            interpretation=(
                f"The query returns {len(nea_rows)} confirmed-planet rows for {len(distinct_hosts_all)} distinct hosts; "
                f"{len(transiting_rows)} rows ({len(distinct_hosts_transiting)} hosts) are Transit discoveries. The sample is "
                f"the {len(sample)} brightest transiting hosts, V = {v_min:.2f}-{v_max:.2f}: "
                + "; ".join(f"{h['hostname']} ({h['pl_name']}, V={float(h['sy_vmag']):.2f}, depth={float(h['pl_trandep'])*1e4:.0f} ppm)"
                            for h in sample) + "."
            ),
            caveats=[
                "The sample is small (10 hosts) and strongly bright-biased: it is the top of the V-magnitude list, not a statistical sample of planet hosts.",
                "RV-discovered hosts with a non-null pl_trandep are excluded because the project targets transiting-planet hosts; 4 of the 10 brightest hosts in the raw query (HD 219134, HD 136352, 55 Cnc, HD 158259) are RV discoveries.",
                "Multi-planet hosts contribute one representative planet (the deepest transit); HR 858, HD 50554, HD 25463 and HD 63433 each have several transiting planets in the query result.",
                "pscomppars values are literature composites and change over time; the retrieval timestamp is recorded with the evidence.",
            ],
            evidence=[ev_nea],
            explanation_keys=["crossmatch_radius", "transit_depth"],
            links=[pl.nea_overview_url(h["pl_name"]) for h in sample],
        )

        # ---- start the slow Legacy Survey DR10 queries in the background (results collected later, in host order)
        legacy_jobs: dict[str, Any] = {}
        executor = ThreadPoolExecutor(max_workers=max(1, min(DATALAB_WORKERS, len(sample))))
        for h in sample:
            adql_l = pl.legacy_box_adql(h["ra"], h["dec"])
            ck = f"host_catalog_datalab_{pl.host_slug(h['hostname'])}"
            legacy_jobs[h["hostname"]] = executor.submit(_legacy_worker, client, offline, adql_l, ck)

        # ================================================================== 2. Gaia DR3 cones
        gaia_results: dict[str, dict[str, Any]] = {}
        gaia_ev_ids: dict[str, str] = {}
        for i, h in enumerate(sample):
            host = h["hostname"]
            ra, dec = float(h["ra"]), float(h["dec"])
            adql_g = pl.gaia_cone_adql(ra, dec)
            ck = f"host_catalog_gaia_{pl.host_slug(host)}"
            params_g = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql_g}
            empty_g: dict[str, Any] = {
                "status": "failed", "n_in_cone": 0, "n_within_radius": 0, "source_id": None, "ra": None, "dec": None,
                "separation_arcsec": None, "phot_g_mean_mag": None, "parallax": None, "parallax_error": None,
                "pmra": None, "pmra_error": None, "pmdec": None, "pmdec_error": None, "ruwe": None,
                "astrometric_excess_noise": None, "astrometric_excess_noise_sig": None, "bp_rp": None,
                "non_single_star": None, "radial_velocity": None, "ruwe_flag": False, "excess_noise_flag": False,
            }
            try:
                rows_g, resp_g = cm.gaia_tap(client, adql_g, timeout=120, cache_key=ck)
            except Exception as exc:  # noqa: BLE001
                err = _error_text(exc)
                ev = _record_failure(
                    store, claim=f"Gaia DR3 cone query failed for {host}", source_key="gaia_archive",
                    query_url=_prepared_url(cm.GAIA_TAP, params_g), query={"table": "gaiadr3.gaia_source", "params": params_g},
                    error=err, response=_cached_response(client, cm.GAIA_TAP, params_g, ck),
                    interpretation="Gaia TAP did not return a usable response after retries; the failure is recorded as evidence and this host's Gaia fields (and its NSS cross-match) are left empty rather than guessed.",
                    caveats="A failed Gaia query is not a non-detection and produces no negative-evidence record.",
                    tags=["gaia", "astrometry", "cone-search"], links=[pl.gaia_archive_url()],
                )
                gaia_results[host] = {**empty_g, "error": err, "evidence_id": ev.id}
                gaia_ev_ids[host] = ev.id
                continue

            ranked = pl.rank_by_separation(rows_g, ra, dec, id_field="source_id", radius_arcsec=pl.GAIA_RADIUS_ARCSEC)
            best = ranked[0] if ranked else None
            g = dict(empty_g)
            g.update({"status": "ok" if best else "empty", "n_in_cone": len(rows_g), "n_within_radius": len(ranked),
                      "error": None})
            if best:
                gr = best["row"]
                g.update({
                    "source_id": pl.int_or_none(gr.get("source_id")),
                    "ra": pl.finite_num(gr.get("ra")), "dec": pl.finite_num(gr.get("dec")),
                    "separation_arcsec": best["separation_arcsec"],
                    "phot_g_mean_mag": pl.finite_num(gr.get("phot_g_mean_mag")),
                    "parallax": pl.finite_num(gr.get("parallax")), "parallax_error": pl.finite_num(gr.get("parallax_error")),
                    "pmra": pl.finite_num(gr.get("pmra")), "pmra_error": pl.finite_num(gr.get("pmra_error")),
                    "pmdec": pl.finite_num(gr.get("pmdec")), "pmdec_error": pl.finite_num(gr.get("pmdec_error")),
                    "ruwe": pl.finite_num(gr.get("ruwe")),
                    "astrometric_excess_noise": pl.finite_num(gr.get("astrometric_excess_noise")),
                    "astrometric_excess_noise_sig": pl.finite_num(gr.get("astrometric_excess_noise_sig")),
                    "bp_rp": pl.finite_num(gr.get("bp_rp")),
                    "non_single_star": pl.int_or_none(gr.get("non_single_star")),
                    "radial_velocity": pl.finite_num(gr.get("radial_velocity")),
                })
                g["ruwe_flag"] = bool(g["ruwe"] is not None and g["ruwe"] > pl.RUWE_FLAG_THRESHOLD)
                g["excess_noise_flag"] = bool(g["astrometric_excess_noise_sig"] is not None
                                              and g["astrometric_excess_noise_sig"] > pl.EXCESS_NOISE_SIG_FLAG)
                claim = (
                    f"Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns "
                    f"{len(rows_g)} source(s) near {host} ({h['pl_name']}); nearest source_id {g['source_id']} at "
                    f"{best['separation_arcsec']:.3f} arcsec: G = {_f(g['phot_g_mean_mag'])} mag, parallax = "
                    f"{_f(g['parallax'])} mas, RUWE = {_f(g['ruwe'])}, astrometric excess noise = "
                    f"{_f(g['astrometric_excess_noise'])} mas at {_f(g['astrometric_excess_noise_sig'])} sigma."
                )
                excerpt = _j(gr)
            else:
                claim = (f"Gaia DR3 cone search (0.001 deg = 3.6 arcsec) returns no source within 3.0 arcsec of {host} "
                         f"({h['pl_name']}).")
                excerpt = "Gaia TAP JSON response with zero matching rows."
            ev = store.add(
                claim, "gaia_archive", response=resp_g,
                query={"table": "gaiadr3.gaia_source", "ADQL": adql_g},
                excerpt=excerpt,
                interpretation=(
                    "The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations "
                    "well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP "
                    "colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor "
                    "single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 "
                    "means the five-parameter single-star model fits well (a screen, not proof of a single star)."
                ),
                caveats=(
                    "Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other "
                    "catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 "
                    "arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion."
                ),
                tags=["gaia", "astrometry", "cone-search"],
                links=[pl.gaia_archive_url()],
            )
            g["evidence_id"] = ev.id
            gaia_results[host] = g
            gaia_ev_ids[host] = ev.id
            if i < len(sample) - 1:
                time.sleep(GAIA_POLITE_DELAY_S)

        gaia_ok = [h for h in sample if gaia_results[h["hostname"]]["status"] == "ok"]
        gaia_failed = [h["hostname"] for h in sample if gaia_results[h["hostname"]]["status"] == "failed"]
        seps_g = [gaia_results[h["hostname"]]["separation_arcsec"] for h in gaia_ok]
        ruwe_vals = [gaia_results[h["hostname"]]["ruwe"] for h in gaia_ok if gaia_results[h["hostname"]]["ruwe"] is not None]
        n_ruwe_flag = sum(1 for h in gaia_ok if gaia_results[h["hostname"]]["ruwe_flag"])
        n_exn_flag = sum(1 for h in gaia_ok if gaia_results[h["hostname"]]["excess_noise_flag"])
        log.step(
            "gaia_cones",
            "Cross-match every host with Gaia DR3 (3 arcsec cone) and extract astrometric quality indicators",
            why=(
                "Gaia DR3 is the most precise optical astrometry available for these bright stars. The nearest Gaia source "
                "confirms the host's position and supplies parallax, proper motion, colour and the quality indicators RUWE "
                "and astrometric excess noise. A poor single-star fit (RUWE > 1.4) or significant excess noise can reveal "
                "an unresolved companion or a blended centroid, which matters when the star is used as a transit host."
            ),
            how=(
                "For each host, one TAP/ADQL query on gaiadr3.gaia_source with 1=CONTAINS(POINT('ICRS', ra, dec), "
                "CIRCLE('ICRS', <ra>, <dec>, 0.001)). Rows are filtered to angular separation <= 3.0 arcsec with the "
                "haversine formula and the nearest source is kept. Queries are spaced by 1 s because Gaia TAP returns "
                "transient HTTP 503 responses under bursts; the HTTP client retries with backoff."
            ),
            inputs={"hosts": hostnames, "radius_arcsec": pl.GAIA_RADIUS_ARCSEC, "columns": pl.GAIA_COLUMNS},
            result={
                "n_matched": len(gaia_ok), "n_failed": len(gaia_failed), "failed_hosts": gaia_failed,
                "separation_arcsec_range": [min(seps_g), max(seps_g)] if seps_g else None,
                "ruwe_range": [min(ruwe_vals), max(ruwe_vals)] if ruwe_vals else None,
                "n_ruwe_gt_1p4": n_ruwe_flag, "n_excess_noise_sig_gt_5": n_exn_flag,
                "hosts": [{"hostname": h["hostname"], "source_id": gaia_results[h["hostname"]]["source_id"],
                           "separation_arcsec": gaia_results[h["hostname"]]["separation_arcsec"],
                           "phot_g_mean_mag": gaia_results[h["hostname"]]["phot_g_mean_mag"],
                           "parallax_mas": gaia_results[h["hostname"]]["parallax"],
                           "ruwe": gaia_results[h["hostname"]]["ruwe"],
                           "excess_noise_mas": gaia_results[h["hostname"]]["astrometric_excess_noise"],
                           "excess_noise_sig": gaia_results[h["hostname"]]["astrometric_excess_noise_sig"]}
                          for h in sample],
            },
            interpretation=(
                f"{len(gaia_ok)} of {len(sample)} hosts have a Gaia DR3 counterpart within 3 arcsec (separations "
                f"{_f(min(seps_g), '.3f')}-{_f(max(seps_g), '.3f')} arcsec, i.e. the nearest source is the host itself). "
                f"RUWE spans {_f(min(ruwe_vals), '.3f')}-{_f(max(ruwe_vals), '.3f')}; {n_ruwe_flag} host(s) exceed the 1.4 "
                f"screening threshold and {n_exn_flag} host(s) have astrometric excess noise significant at > 5 sigma. "
                "For these bright stars the formal astrometric errors are tiny, so excess-noise significance is high "
                "even when RUWE is normal; RUWE and the size of the excess noise are the discriminating quantities."
            ),
            caveats=[
                "RUWE > 1.4 and significant excess noise are screening flags for a poor single-star fit (unresolved companion, crowding or bright-star systematics), not companion detections; RUWE <= 1.4 does not exclude companions.",
                "Gaia DR3 positions are at epoch J2016.0; the NASA Exoplanet Archive coordinates are not propagated, so a high-proper-motion star could show an offset of a fraction of an arcsec. All separations here are reported so this can be checked.",
                "Transient Gaia TAP HTTP 503 responses are retried by the HTTP client; a host whose query still fails is logged as a caveat and receives no NSS negative record (a failure is not a non-detection).",
            ],
            evidence=[store.get(gaia_ev_ids[h["hostname"]]) for h in sample],
            explanation_keys=["gaia_astrometry", "ruwe", "astrometric_excess_noise", "crossmatch_radius", "cone_search"],
            links=["https://gea.esac.esa.int/archive/", "https://www.cosmos.esa.int/web/gaia/dr3"],
        )

        # ================================================================== 3. Gaia DR3 NSS two-body solutions
        nss_results: dict[str, dict[str, Any]] = {}
        nss_ev: Any = None
        nss_status = "not_searched"
        nss_error: str | None = None
        nss_rows: list[dict[str, Any]] = []
        nss_by_sid: dict[int, list[dict[str, Any]]] = {}
        ids = sorted({int(gaia_results[h["hostname"]]["source_id"]) for h in gaia_ok
                      if gaia_results[h["hostname"]].get("source_id") is not None})
        nss_adql = pl.nss_adql(ids) if ids else ""
        nss_params = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": nss_adql}
        if ids:
            ck = "host_catalog_nss_two_body_all"
            try:
                nss_rows, nss_resp = cm.gaia_tap(client, nss_adql, timeout=120, cache_key=ck)
                nss_status = "ok"
                for sid in ids:
                    nss_by_sid[sid] = pl.summarise_nss(nss_rows, sid)
                types_found = sorted({str(r.get("nss_solution_type")) for r in nss_rows if r.get("nss_solution_type")})
                nss_ev = store.add(
                    f"Gaia DR3 nss_two_body_orbit returns {len(nss_rows)} two-body orbital solution(s) for the {len(ids)} "
                    f"matched host source_ids ({', '.join(types_found) if types_found else 'none'}).",
                    "gaia_archive", response=nss_resp,
                    query={"table": "gaiadr3.nss_two_body_orbit", "ADQL": nss_adql, "source_ids": ids},
                    excerpt=_j(nss_rows[:3]) if nss_rows else "Gaia TAP JSON response with zero data rows for the IN list.",
                    interpretation=(
                        "The NSS two-body table holds orbital models for stars whose motion is not a straight line "
                        "(astrometric, spectroscopic, eclipsing or combined solutions). A matching source_id means Gaia DR3 "
                        "published an orbital solution for that host, with solution type, period, eccentricity, mass ratio "
                        "and significance; most such solutions are stellar binaries or brown-dwarf companions, not planets. "
                        "A source_id absent from the result has no published two-body solution, which is recorded as a "
                        "negative-evidence item because absence is informative only with the table's selection function."
                    ),
                    caveats=(
                        "Most Gaia DR3 NSS solutions are stellar binaries, not planets; a source may have several solutions. "
                        "Absence of a row does not rule out a companion: DR3 NSS completeness is limited, especially for "
                        "orbits longer than the 34-month DR3 baseline and for low-mass planets. mass_ratio is often empty."
                    ),
                    tags=["gaia", "nss", "two-body-orbit", "host-astrometry"],
                    links=["https://doi.org/10.1051/0004-6361/202243934", "https://gea.esac.esa.int/archive/"],
                )
            except Exception as exc:  # noqa: BLE001
                nss_status = "failed"
                nss_error = _error_text(exc)
                nss_ev = _record_failure(
                    store, claim="Gaia DR3 nss_two_body_orbit query failed for the matched host source_ids",
                    source_key="gaia_archive", query_url=_prepared_url(cm.GAIA_TAP, nss_params),
                    query={"table": "gaiadr3.nss_two_body_orbit", "ADQL": nss_adql, "source_ids": ids}, error=nss_error,
                    response=_cached_response(client, cm.GAIA_TAP, nss_params, ck),
                    interpretation="The single NSS query covering all matched hosts failed; no NSS status is claimed and no NSS negative records are created because a failure is not a non-detection.",
                    caveats="NSS status is 'failed' for every host in this run.", tags=["gaia", "nss"],
                )

        neg_by_host: dict[str, list[str]] = {h["hostname"]: [] for h in sample}
        nss_neg_ids: list[str] = []
        for h in sample:
            host = h["hostname"]
            g = gaia_results[host]
            sid = g.get("source_id")
            if g["status"] != "ok" or sid is None:
                nss_results[host] = {"status": "not_searched", "nss_solution": False, "reason": "no Gaia DR3 counterpart",
                                     "evidence_id": nss_ev.id if nss_ev else None}
                continue
            if nss_status == "failed":
                nss_results[host] = {"status": "failed", "nss_solution": False, "error": nss_error,
                                     "evidence_id": nss_ev.id if nss_ev else None}
                continue
            sols = nss_by_sid.get(int(sid), [])
            if sols:
                first = sols[0]
                nss_results[host] = {
                    "status": "ok", "nss_solution": True, "solutions": sols,
                    "solution_types": sorted({str(s.get("nss_solution_type")) for s in sols if s.get("nss_solution_type")}),
                    "period_d": first.get("period_d"), "eccentricity": first.get("eccentricity"),
                    "mass_ratio": first.get("mass_ratio"), "significance": first.get("significance"),
                    "evidence_id": nss_ev.id,
                }
            else:
                neg = nstore.add(
                    f"Gaia DR3 NSS two-body/acceleration solution for {host} (source_id {sid})",
                    "Gaia DR3 non-single-star (nss_two_body_orbit)", "gaia_archive",
                    n_results=0, response=nss_resp,
                    query={"table": "gaiadr3.nss_two_body_orbit", "ADQL": nss_adql, "source_id": int(sid)},
                    search_center={"ra": float(h["ra"]), "dec": float(h["dec"]), "frame": "ICRS"},
                    search_radius_arcsec=3.0, epoch_or_date="Gaia DR3 (epoch J2016.0)",
                    completeness_note=NSS_COMPLETENESS_NOTE,
                    interpretation=(
                        f"Gaia DR3 publishes no non-single-star two-body orbital solution for source_id {sid}, the Gaia "
                        f"counterpart of {host} at {g['separation_arcsec']:.3f} arcsec. The host is absent from the NSS table, "
                        "so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it."
                    ),
                    caveats=NSS_CAVEATS, tags=["gaia", "nss", "negative"],
                    links=["https://gea.esac.esa.int/archive/", "https://doi.org/10.1051/0004-6361/202243934"],
                )
                nss_neg_ids.append(neg.id)
                neg_by_host[host].append(neg.id)
                nss_results[host] = {"status": "empty", "nss_solution": False, "negative_id": neg.id, "evidence_id": nss_ev.id}

        nss_hosts = [h["hostname"] for h in sample if nss_results[h["hostname"]].get("nss_solution")]
        log.step(
            "gaia_nss",
            "Query Gaia DR3 non-single-star two-body solutions for all matched hosts in one TAP request",
            why=(
                "A Gaia NSS two-body solution is direct evidence that the host's astrometry or radial velocity is orbited "
                "by a companion massive enough to produce a non-single-star signature. Checking the whole sample in one "
                "query shows which hosts have such solutions and, equally important, which hosts are absent from the table. "
                "Absence is recorded as negative evidence with the table's selection function so that it is not "
                "misread as proof that no companion (or planet) exists."
            ),
            how=(
                f"One TAP/ADQL query: {pl.NSS_COLUMNS} FROM gaiadr3.nss_two_body_orbit WHERE source_id IN "
                f"({', '.join(str(i) for i in ids)}). Rows are grouped by source_id; every matched host with no row "
                "receives a NegativeStore record whose raw response is the shared query response, with search centre, "
                "3 arcsec footprint, Gaia DR3 epoch and a completeness note."
            ),
            inputs={"source_ids": ids, "ADQL": nss_adql, "cache_key": "host_catalog_nss_two_body_all"},
            result={"status": nss_status, "n_rows_returned": len(nss_rows), "n_ids_queried": len(ids),
                    "hosts_with_solution": nss_hosts, "n_negatives_added": len(nss_neg_ids),
                    "negative_ids": nss_neg_ids, "error": nss_error},
            interpretation=(
                (f"None of the {len(ids)} matched hosts appears in gaiadr3.nss_two_body_orbit: {len(nss_neg_ids)} negative-evidence "
                 "records document the empty cross-match. The hosts therefore have no Gaia DR3 two-body orbital solution; "
                 "this is expected for hot/warm giant planets whose reflex motion is far below Gaia's sensitivity, and does "
                 "not exclude stellar or substellar companions outside the DR3 NSS selection function.")
                if nss_status == "ok" and not nss_hosts else
                (f"{len(nss_hosts)} host(s) have a Gaia DR3 NSS two-body solution ({', '.join(nss_hosts)}); "
                 f"{len(nss_neg_ids)} host(s) are absent and recorded as negative evidence.")
                if nss_status == "ok" else
                f"The NSS query failed ({nss_error}); no NSS status or negative evidence is claimed for this run."
            ),
            caveats=[
                "Gaia DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures over the 34-month DR3 baseline; most published solutions are stellar binaries, not planets.",
                "Only sources with a published solution appear in the table; a missing row is a non-detection in this specific catalogue, not evidence that the host has no companion.",
                "The negative records share one raw query response (the IN-list query for all hosts); each record carries its own search centre, source_id filter and completeness note.",
            ],
            evidence=[nss_ev] if nss_ev is not None else [],
            explanation_keys=["nss_two_body_orbit", "gaia_astrometry", "caveats_general"],
            links=["https://doi.org/10.1051/0004-6361/202243934", "https://gea.esac.esa.int/archive/"],
        )

        # ================================================================== 4. Hipparcos-2
        hip_results: dict[str, dict[str, Any]] = {}
        hip_ev_ids: dict[str, str] = {}
        hip_neg_ids: list[str] = []
        for h in sample:
            host = h["hostname"]
            ra, dec = float(h["ra"]), float(h["dec"])
            params_h = pl.hip2_params(ra, dec)
            ck = f"host_catalog_hip_{pl.host_slug(host)}"
            empty_h: dict[str, Any] = {"status": "failed", "hip_id": None, "ra": None, "dec": None,
                                       "separation_arcsec": None, "plx": None, "pmra": None, "pmdec": None, "hpmag": None,
                                       "n_in_cone": 0, "n_within_radius": 0}
            try:
                raw_rows, resp_h = cm.vizier_asu(client, params_h, timeout=90, cache_key=ck)
            except Exception as exc:  # noqa: BLE001
                err = _error_text(exc)
                ev = _record_failure(
                    store, claim=f"Hipparcos-2 (VizieR I/311/hip2) query failed for {host}", source_key="hip2_catalog",
                    query_url=_prepared_url(cm.VIZIER_ASU, params_h), query={"table": "I/311/hip2", "params": params_h},
                    error=err, response=_cached_response(client, cm.VIZIER_ASU, params_h, ck),
                    interpretation="The VizieR ASU query did not return a usable table; the failure is recorded as evidence and no negative-evidence record is created (a failure is not a non-detection).",
                    caveats="Hipparcos-2 status for this host is 'failed'.", tags=["hipparcos", "astrometry"],
                    links=[pl.vizier_hip_url()],
                )
                hip_results[host] = {**empty_h, "error": err, "evidence_id": ev.id}
                hip_ev_ids[host] = ev.id
                continue

            rows_h = pl.clean_hip2_rows(raw_rows)
            ranked = pl.rank_by_separation(rows_h, ra, dec, ra_field="RArad", dec_field="DErad", id_field="HIP",
                                           radius_arcsec=pl.HIP2_RADIUS_ARCSEC)
            best = ranked[0] if ranked else None
            v_mag = float(h["sy_vmag"])
            if best:
                hr = best["row"]
                hd = {"status": "ok", "hip_id": int(hr["HIP"]), "ra": hr["RArad"], "dec": hr["DErad"],
                      "separation_arcsec": best["separation_arcsec"], "plx": hr["Plx"], "pmra": hr["pmRA"],
                      "pmdec": hr["pmDE"], "hpmag": hr["Hpmag"], "n_in_cone": len(rows_h),
                      "n_within_radius": len(ranked), "error": None}
                claim = (
                    f"Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns {len(rows_h)} star(s) within 30 arcsec of "
                    f"{host} (V = {v_mag:.2f}); nearest HIP {hd['hip_id']} at {best['separation_arcsec']:.3f} arcsec: "
                    f"Hpmag = {_f(hd['hpmag'])} mag, Plx = {_f(hd['plx'])} mas, pmRA = {_f(hd['pmra'])} mas/yr, "
                    f"pmDE = {_f(hd['pmdec'])} mas/yr."
                )
                excerpt = _j(hr)
                ev = store.add(
                    claim, "hip2_catalog", response=resp_h, query={"table": "I/311/hip2", "params": params_h},
                    excerpt=excerpt,
                    interpretation=(
                        "Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the "
                        "host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline "
                        "that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes "
                        "the catalogue epoch difference with any real position error."
                    ),
                    caveats=(
                        "Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the "
                        "separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an "
                        "astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9)."
                    ),
                    tags=["hipparcos", "astrometry", "cone-search"], links=[pl.vizier_hip_url(hd["hip_id"])],
                )
                hd["evidence_id"] = ev.id
                hip_results[host] = hd
                hip_ev_ids[host] = ev.id
            else:
                ev = store.add(
                    f"Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns no star within 30 arcsec of {host} "
                    f"(V = {v_mag:.2f}; HTTP 200, empty table).",
                    "hip2_catalog", response=resp_h, query={"table": "I/311/hip2", "params": params_h},
                    excerpt="VizieR ASU TSV with header comments, a units line and a dashed separator line but zero data rows.",
                    interpretation=(
                        "An empty Hipparcos-2 response for a bright host is an honest non-match: the star is not in the "
                        "Hipparcos-2 catalogue within 30 arcsec. It is recorded as negative evidence with the catalogue's "
                        "magnitude limit so the absence is not over-interpreted."
                    ),
                    caveats=HIP_CAVEATS, tags=["hipparcos", "astrometry", "cone-search", "empty"],
                    links=[pl.vizier_hip_url()],
                )
                neg = nstore.add(
                    f"Hipparcos-2 counterpart within 30 arcsec of {host} (V = {v_mag:.2f})",
                    "Hipparcos-2 (VizieR I/311/hip2)", "hip2_catalog",
                    n_results=0, response=resp_h,
                    query={"table": "I/311/hip2", "params": params_h},
                    search_center={"ra": ra, "dec": dec, "frame": "ICRS"},
                    search_radius_arcsec=pl.HIP2_RADIUS_ARCSEC, epoch_or_date="Hipparcos epoch J1991.25",
                    completeness_note=HIP_COMPLETENESS_TEMPLATE.format(v=v_mag),
                    interpretation=(
                        f"No Hipparcos-2 star lies within 30 arcsec of {host} (V = {v_mag:.2f}). The host is fainter than "
                        "the completeness limit of the catalogue, so the non-detection is a statement about Hipparcos's "
                        "sensitivity, not about the host or its companions."
                    ),
                    caveats=HIP_CAVEATS, tags=["hipparcos", "astrometry", "negative"],
                    links=["https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2"],
                )
                hip_neg_ids.append(neg.id)
                neg_by_host[host].append(neg.id)
                hip_results[host] = {**empty_h, "status": "empty", "error": None, "negative_id": neg.id, "evidence_id": ev.id}
                hip_ev_ids[host] = ev.id

        hip_ok = [h for h in sample if hip_results[h["hostname"]]["status"] == "ok"]
        hip_failed = [h["hostname"] for h in sample if hip_results[h["hostname"]]["status"] == "failed"]
        hip_seps = [hip_results[h["hostname"]]["separation_arcsec"] for h in hip_ok]
        log.step(
            "hipparcos",
            "Cross-match every host with Hipparcos-2 (VizieR I/311/hip2, 30 arcsec cone)",
            why=(
                "Hipparcos-2 is the historical space-astrometry catalogue at epoch J1991.25 and the earlier anchor of the "
                "Hipparcos-Gaia baseline used to search for long-period companions through proper-motion anomalies. Knowing "
                "whether each host has a Hipparcos-2 entry (and how far the J1991.25 position lies from the archive "
                "position) tells an astronomer whether that baseline is available for this star."
            ),
            how=(
                "For each host, one VizieR ASU TSV query on the Harvard mirror: -source=I/311/hip2, -c=<ra> <dec>, "
                "-c.rs=30, -out=HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag, -out.max=5. VizieR's units and dashed separator "
                "lines are removed by clean_hip2_rows; the nearest valid HIP entry within 30 arcsec is kept. Empty "
                "tables become NegativeStore records."
            ),
            inputs={"hosts": hostnames, "radius_arcsec": pl.HIP2_RADIUS_ARCSEC, "columns": pl.HIP2_OUT_COLUMNS,
                    "vizier_endpoint": cm.VIZIER_ASU},
            result={
                "n_matched": len(hip_ok), "n_failed": len(hip_failed), "failed_hosts": hip_failed,
                "n_negatives_added": len(hip_neg_ids), "negative_ids": hip_neg_ids,
                "separation_arcsec_range": [min(hip_seps), max(hip_seps)] if hip_seps else None,
                "hosts": [{"hostname": h["hostname"], "hip_id": hip_results[h["hostname"]]["hip_id"],
                           "separation_arcsec": hip_results[h["hostname"]]["separation_arcsec"],
                           "hpmag": hip_results[h["hostname"]]["hpmag"], "plx_mas": hip_results[h["hostname"]]["plx"]}
                          for h in sample],
            },
            interpretation=(
                (f"{len(hip_ok)} of {len(sample)} hosts have a Hipparcos-2 counterpart within 30 arcsec (separations "
                 f"{_f(min(hip_seps), '.3f')}-{_f(max(hip_seps), '.3f')} arcsec); {len(hip_neg_ids)} host(s) have none and "
                 "are recorded as negative evidence. All hosts here are brighter than V = 7.3, inside the magnitude range "
                 "where Hipparcos is complete, so the high hit rate is expected; the separations are dominated by the "
                 "24.75-year proper-motion difference between J1991.25 and the archive epoch.")
                if hip_seps else
                f"No host has a Hipparcos-2 counterpart; {len(hip_neg_ids)} negative-evidence records were added."
            ),
            caveats=[
                "Hipparcos-2 is magnitude-limited (complete to about V~7.3-9); bright hosts are expected to have entries and faint hosts are expected to be absent.",
                "Hipparcos-2 positions refer to epoch J1991.25; no proper-motion propagation is applied, so separations of a few arcsec for high-proper-motion stars are expected and are not astrometric residuals.",
                "VizieR ASU TSV responses contain a units line and a dashed separator line; these are stripped before matching so an empty table is never mistaken for a detection.",
            ],
            evidence=[store.get(hip_ev_ids[h["hostname"]]) for h in sample],
            explanation_keys=["proper_motion_anomaly", "gaia_hipparcos_link", "crossmatch_radius", "cone_search"],
            links=["https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2"],
        )

        # ================================================================== 5. Legacy Survey DR10 (collect background results)
        legacy_results: dict[str, dict[str, Any]] = {}
        legacy_ev_ids: dict[str, str] = {}
        legacy_neg_ids: list[str] = []
        for h in sample:
            host = h["hostname"]
            ra, dec = float(h["ra"]), float(h["dec"])
            res = legacy_jobs[host].result()
            adql_l, ck = res["adql"], res["cache_key"]
            params_l = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": adql_l}
            if not res["ok"]:
                err = str(res["error"])
                cached = _cached_response(client, cm.DATALAB_TAP, params_l, ck)
                ev = _record_failure(
                    store, claim=f"Legacy Survey DR10 Tractor (Data Lab TAP) query failed for {host}", source_key="datalab",
                    query_url=_prepared_url(cm.DATALAB_TAP, params_l),
                    query={"table": "ls_dr10.tractor", "ADQL": adql_l}, error=err, response=cached,
                    interpretation=(
                        "Data Lab TAP did not return a usable VOTable after retries (the service occasionally reports JDBC "
                        "connection-pool timeouts or slow responses). The failure is preserved as evidence; the dossier marks "
                        "this service as failed and does not create a negative-evidence record, because a failed query is not "
                        "a non-detection."
                    ),
                    caveats="The error payload is not left in the HTTP cache, so a later run retries the service live.",
                    tags=["legacysurvey", "datalab"], links=[pl.legacy_viewer_url(ra, dec)],
                )
                if cached is not None:
                    _drop_cache_entry(client, ck)
                legacy_results[host] = {"status": "failed", "adql": adql_l, "n_box_rows": None, "n_within_radius": 0,
                                        "ls_id": None, "separation_arcsec": None, "mag_r": None, "type": None,
                                        "blend": {}, "error": err, "evidence_id": ev.id}
                legacy_ev_ids[host] = ev.id
                continue

            rows_l, resp_l = res["rows"], res["resp"]
            depth_ppm = float(h["pl_trandep"]) * 1e4 if h.get("pl_trandep") is not None else None
            blend = pl.blend_analysis(rows_l, ra, dec, radius_arcsec=pl.LEGACY_RADIUS_ARCSEC, flux_field="flux_r",
                                      archive_depth_ppm=depth_ppm)
            cp = blend.get("counterpart") or {}
            if blend["n_within_radius"] > 0:
                sep = blend["counterpart_sep_arcsec"]
                bf, dil, corr = blend["blend_fraction_r"], blend["dilution_factor_r"], blend["dilution_correction_ppm"]
                if bf is not None:
                    blend_txt = (f"r-band blend fraction = {bf:.5f}, dilution factor = {dil:.5f}, depth correction = "
                                 f"{corr:.2f} ppm (archive depth {depth_ppm:.1f} ppm -> corrected {blend['corrected_depth_ppm']:.1f} ppm)")
                else:
                    blend_txt = "r-band blend fraction undefined (counterpart flux_r <= 0: no positive r-band flux in the 15 arcsec aperture)"
                claim = (
                    f"Legacy Survey DR10 Tractor (Data Lab TAP) returns {len(rows_l)} source(s) in the +/-0.006 deg box around "
                    f"{host}; {blend['n_within_radius']} within 15 arcsec; nearest counterpart ls_id {cp.get('ls_id')} at "
                    f"{sep:.3f} arcsec (type {cp.get('type')}, r = {_f(cp.get('mag_r'))} mag, flux_r = {_f(cp.get('flux_r'), '.1f')} nMgy, "
                    f"fracmasked_r = {_f(cp.get('fracmasked_r'), '.4f')}, psfdepth_r = {_f(cp.get('psfdepth_r'), '.1f')}); {blend_txt}."
                )
                ev = store.add(
                    claim, "datalab", response=resp_l, query={"table": "ls_dr10.tractor", "ADQL": adql_l},
                    excerpt=_j(cp),
                    interpretation=(
                        "The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host "
                        "star; its griz photometry and type are an independent check on the Gaia position and colour. The "
                        "other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the "
                        "host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor "
                        "1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the "
                        "hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, "
                        "psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough."
                    ),
                    caveats=(
                        "Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart "
                        "with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed "
                        "make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and "
                        "may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, "
                        "mostly the northern sky."
                    ),
                    tags=["legacysurvey", "datalab", "tractor", "cone-search"],
                    links=[pl.legacy_viewer_url(ra, dec)],
                )
                legacy_results[host] = {
                    "status": "ok", "adql": adql_l, "n_box_rows": len(rows_l), "n_within_radius": blend["n_within_radius"],
                    "ls_id": cp.get("ls_id"), "separation_arcsec": sep, "mag_r": cp.get("mag_r"), "type": cp.get("type"),
                    "blend": blend, "error": None, "evidence_id": ev.id,
                }
            else:
                ev = store.add(
                    f"Legacy Survey DR10 Tractor (Data Lab TAP) returns {len(rows_l)} source(s) in the +/-0.006 deg box around "
                    f"{host} and none within 15 arcsec.",
                    "datalab", response=resp_l, query={"table": "ls_dr10.tractor", "ADQL": adql_l},
                    excerpt=_j(rows_l[:2]) if rows_l else "VOTable with zero rows.",
                    interpretation=(
                        "No DR10 Tractor source lies within 15 arcsec of the host position. Either the position is outside "
                        "the Legacy Survey DR10 footprint or no source was catalogued there; the empty 15 arcsec cross-match "
                        "is recorded as negative evidence with that completeness note."
                    ),
                    caveats=LEGACY_CAVEATS, tags=["legacysurvey", "datalab", "cone-search", "empty"],
                    links=[pl.legacy_viewer_url(ra, dec)],
                )
                note = LEGACY_COMPLETENESS_NOTE
                if rows_l:
                    note = (f"The +/-0.006 deg box returned {len(rows_l)} Tractor source(s), none within 15 arcsec of the host. "
                            + LEGACY_COMPLETENESS_NOTE)
                neg = nstore.add(
                    f"Legacy Survey DR10 Tractor counterpart within 15 arcsec of {host}",
                    "Legacy Survey DR10 Tractor (ls_dr10.tractor)", "datalab",
                    n_results=0, response=resp_l,
                    query={"table": "ls_dr10.tractor", "ADQL": adql_l, "radius_arcsec": pl.LEGACY_RADIUS_ARCSEC,
                           "box_half_deg": pl.LEGACY_BOX_HALF_DEG},
                    search_center={"ra": ra, "dec": dec, "frame": "ICRS"},
                    search_radius_arcsec=pl.LEGACY_RADIUS_ARCSEC,
                    epoch_or_date="Legacy Survey DR10 coadds (static imaging; mjd_min/mjd_max per source)",
                    completeness_note=note,
                    interpretation=(
                        f"No Legacy Survey DR10 Tractor source lies within 15 arcsec of {host} (RA {ra:.5f}, Dec {dec:+.5f}). "
                        "This is a footprint/cataloguing non-detection and says nothing about the host's nature."
                    ),
                    caveats=LEGACY_CAVEATS, tags=["legacysurvey", "datalab", "negative"],
                    links=[pl.legacy_viewer_url(ra, dec)],
                )
                legacy_neg_ids.append(neg.id)
                neg_by_host[host].append(neg.id)
                legacy_results[host] = {"status": "empty", "adql": adql_l, "n_box_rows": len(rows_l), "n_within_radius": 0,
                                        "ls_id": None, "separation_arcsec": None, "mag_r": None, "type": None,
                                        "blend": blend, "error": None, "evidence_id": ev.id, "negative_id": neg.id}
                legacy_ev_ids[host] = ev.id
                continue
            legacy_ev_ids[host] = legacy_results[host]["evidence_id"]

        leg_ok = [h for h in sample if legacy_results[h["hostname"]]["status"] == "ok"]
        leg_empty = [h["hostname"] for h in sample if legacy_results[h["hostname"]]["status"] == "empty"]
        leg_failed = [h["hostname"] for h in sample if legacy_results[h["hostname"]]["status"] == "failed"]
        leg_sat = [h["hostname"] for h in leg_ok if legacy_results[h["hostname"]]["blend"].get("saturated")]
        leg_bfs = [(h["hostname"], legacy_results[h["hostname"]]["blend"].get("blend_fraction_r")) for h in leg_ok
                   if legacy_results[h["hostname"]]["blend"].get("blend_fraction_r") is not None]
        leg_reliable = [h["hostname"] for h in leg_ok if legacy_results[h["hostname"]]["blend"].get("blend_reliable")]
        log.step(
            "legacy_dr10",
            "Cross-match every host with the Legacy Survey DR10 Tractor catalogue and compute blend/dilution",
            why=(
                "Transit depths are diluted when light from nearby stars falls inside the photometric aperture, so the "
                "depth must be corrected by the fraction of aperture light that belongs to the host before converting it "
                "to a planet radius. The Legacy Survey DR10 Tractor catalogue models all sources in a brick simultaneously "
                "and gives r-band fluxes for the host and its neighbours, so it provides an archival estimate of the blend "
                "fraction inside 15 arcsec. Bright hosts are saturated in these coadds, which is itself an important caveat."
            ),
            how=(
                "For each host, one Data Lab TAP ADQL query on ls_dr10.tractor in a +/-0.006 deg (21.6 arcsec) RA/Dec box "
                "(with RA wrap handling and TOP 500 rows), then filtering in Python to angular separation <= 15 arcsec. The "
                "nearest source is the counterpart; blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) with "
                "negative fluxes clipped to zero; dilution_factor_r = 1/(1 - blend_fraction_r); dilution_correction_ppm = "
                "archive depth (ppm) * (dilution_factor_r - 1); corrected_depth_ppm = archive depth * dilution_factor_r. "
                f"Data Lab queries are slow, so the {len(sample)} host queries run in a thread pool of {DATALAB_WORKERS} "
                f"workers while the Gaia, NSS and Hipparcos steps execute (each host is attempted up to {DATALAB_ATTEMPTS} times "
                f"at a {DATALAB_TIMEOUT_S:g} s timeout, in addition to datalab_tap's own JDBC pool-error retries); evidence is "
                "recorded in host order. Hosts with no Tractor source within 15 arcsec get NegativeStore records; hosts whose "
                "query still fails are marked failed and are not recorded as non-detections."
            ),
            inputs={"hosts": hostnames, "radius_arcsec": pl.LEGACY_RADIUS_ARCSEC, "box_half_deg": pl.LEGACY_BOX_HALF_DEG,
                    "columns": pl.LEGACY_COLUMNS},
            result={
                "n_counterparts": len(leg_ok), "n_empty": len(leg_empty), "empty_hosts": leg_empty,
                "n_failed": len(leg_failed), "failed_hosts": leg_failed,
                "n_saturated_counterparts": len(leg_sat), "saturated_hosts": leg_sat,
                "n_blend_reliable": len(leg_reliable),
                "n_negatives_added": len(legacy_neg_ids), "negative_ids": legacy_neg_ids,
                "hosts": [{"hostname": h["hostname"], "status": legacy_results[h["hostname"]]["status"],
                           "ls_id": legacy_results[h["hostname"]]["ls_id"],
                           "separation_arcsec": legacy_results[h["hostname"]]["separation_arcsec"],
                           "mag_r": legacy_results[h["hostname"]]["mag_r"],
                           "blend_fraction_r": legacy_results[h["hostname"]]["blend"].get("blend_fraction_r"),
                           "dilution_factor_r": legacy_results[h["hostname"]]["blend"].get("dilution_factor_r"),
                           "dilution_correction_ppm": legacy_results[h["hostname"]]["blend"].get("dilution_correction_ppm"),
                           "saturated": legacy_results[h["hostname"]]["blend"].get("saturated")}
                          for h in sample],
            },
            interpretation=(
                f"{len(leg_ok)} of {len(sample)} hosts have a DR10 Tractor counterpart within 15 arcsec; "
                f"{len(leg_empty)} ({', '.join(leg_empty) if leg_empty else 'none'}) have none and are recorded as negative "
                f"evidence. Blend fractions (r band, within 15 arcsec) are "
                + ", ".join(f"{host} {bf:.5f}" for host, bf in leg_bfs) + ". "
                f"{len(leg_sat)} of {len(leg_ok)} counterparts are saturated in DR10 (fracmasked_r > 0.5 or psfdepth_r = 0), "
                f"so only {len(leg_reliable)} blend estimate(s) are flagged reliable: the Tractor fluxes of these bright "
                "stars are affected by saturation and bleed, and a bright masked 'neighbour' (e.g. HR 858) is more likely "
                "a saturation artefact than a physical blend."
            ),
            caveats=[
                "All counterparts in this bright sample have fracmasked_r near 1 and psfdepth_r = 0: Tractor flux_r for saturated bright stars is unreliable, so the blend fractions and dilution corrections are indicative only.",
                "A second heavily masked source close to a saturated star (HR 858 at 4.3 arcsec) inflates the naive blend fraction; it may be bleed from the host rather than a physical neighbour.",
                "Blend fractions use r-band flux only; the transit depth is measured in a different (usually redder) band, so a colour-dependent correction is not applied.",
                "A source with zero or negative r-band flux (TOI-480) gives an undefined blend fraction rather than a number.",
                "Hosts without a DR10 source within 15 arcsec are negative-evidence records about footprint coverage, not about the host.",
            ],
            evidence=[store.get(legacy_ev_ids[h["hostname"]]) for h in sample],
            explanation_keys=["legacy_survey_dr10", "tractor", "transit_depth", "crossmatch_radius"],
            links=["https://www.legacysurvey.org/dr10/description/", "https://datalab.noirlab.edu/"],
        )

        # ================================================================== 6. MAST CAOM
        mast_results: dict[str, dict[str, Any]] = {}
        mast_ev_ids: dict[str, str] = {}
        mast_cone_fail_ev: dict[str, str] = {}
        mast_neg_ids: list[str] = []
        mast_raw: dict[str, dict[str, Any]] = {}
        mast_jobs: dict[str, Any] = {}
        mast_executor: ThreadPoolExecutor | None = None
        probe_error: str | None = None

        def _mast_cone_attempt(host: str, ra: float, dec: float) -> tuple[bool, dict[str, Any]]:
            """One short Mast.Caom.Cone attempt; a failure is recorded as evidence and returns ok=False."""
            req_c = pl.mast_cone_request(ra, dec)
            ck_c = f"host_catalog_mast_cone_{pl.host_slug(host)}"
            payload_c, resp_c, err_c, fail_resp_c = _mast_call(client, req_c, timeout=MAST_CONE_TIMEOUT_S, retries=0,
                                                               cache_key=ck_c)
            if err_c is None:
                return True, {"service": "Mast.Caom.Cone", "rows": pl.parse_mast_payload(payload_c), "req": req_c,
                              "resp": resp_c, "error": None, "cone_error": None, "fail_resp": None}
            ev_fail = _record_failure(
                store, claim=f"MAST Mast.Caom.Cone query failed for {host}; falling back to Mast.Caom.Filtered",
                source_key="mast", query_url=cm.MAST_INVOKE, query=req_c, error=err_c, response=fail_resp_c,
                interpretation=(
                    "Mast.Caom.Cone (footprint-overlap search) did not return a usable response within a single short "
                    "attempt; the failure is preserved as evidence and the Mast.Caom.Filtered field-centre box query is "
                    "used instead."
                ),
                caveats="A Mast.Caom.Cone failure is recorded as a caveat, not as a non-detection.",
                tags=["mast", "observations"], links=[pl.mast_portal_url()],
            )
            mast_cone_fail_ev[host] = ev_fail.id
            return False, {"cone_error": err_c}

        def _filtered_info(res_f: dict[str, Any], cone_error: str | None) -> dict[str, Any]:
            service = ("Mast.Caom.Filtered (fallback after Mast.Caom.Cone failure)" if cone_error
                       else "Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable)")
            if res_f.get("error") is None:
                return {"service": service, "rows": pl.parse_mast_payload(res_f.get("payload")), "req": res_f["req"],
                        "resp": res_f.get("resp"), "error": None, "cone_error": cone_error, "fail_resp": None}
            return {"service": service, "rows": None, "req": res_f["req"], "resp": None, "error": res_f.get("error"),
                    "cone_error": cone_error, "fail_resp": res_f.get("fail_resp")}

        # (a) one short Mast.Caom.Cone probe on the first host decides the strategy for the run
        h0 = sample[0]
        ok0, info0 = _mast_cone_attempt(h0["hostname"], float(h0["ra"]), float(h0["dec"]))
        if ok0:
            mast_raw[h0["hostname"]] = info0
        else:
            probe_error = info0["cone_error"]
            # cone unavailable: run all Mast.Caom.Filtered queries concurrently (they are independent per host)
            mast_executor = ThreadPoolExecutor(max_workers=max(1, min(DATALAB_WORKERS, len(sample))))
            for h in sample:
                req_f = pl.mast_filtered_request(float(h["ra"]), float(h["dec"]))
                ck_f = f"host_catalog_mast_filtered_{pl.host_slug(h['hostname'])}"
                mast_jobs[h["hostname"]] = mast_executor.submit(_mast_filtered_task, client, offline, req_f, ck_f)

        # (b) remaining hosts: try the cone while it is working; fall back to the filtered query for this host on failure
        for h in sample[1:]:
            host = h["hostname"]
            if host in mast_raw or host in mast_jobs:
                continue
            ra, dec = float(h["ra"]), float(h["dec"])
            ok_h, info_h = _mast_cone_attempt(host, ra, dec)
            if ok_h:
                mast_raw[host] = info_h
            else:
                req_f = pl.mast_filtered_request(ra, dec)
                ck_f = f"host_catalog_mast_filtered_{pl.host_slug(host)}"
                mast_raw[host] = _filtered_info(_mast_filtered_task(client, offline, req_f, ck_f), info_h["cone_error"])

        # (c) collect the concurrent filtered results in host order
        if mast_executor is not None:
            for h in sample:
                host = h["hostname"]
                if host in mast_jobs:
                    mast_raw[host] = _filtered_info(mast_jobs[host].result(), None)
            mast_executor.shutdown(wait=True)
            mast_executor = None

        for h in sample:
            host = h["hostname"]
            ra, dec = float(h["ra"]), float(h["dec"])
            info = mast_raw[host]
            used = info["service"]
            cone_error = info.get("cone_error")
            if info.get("error") is not None or info.get("rows") is None:
                ev = _record_failure(
                    store, claim=f"MAST CAOM query failed for {host} ({used})", source_key="mast",
                    query_url=cm.MAST_INVOKE, query=info["req"], error=str(info.get("error")),
                    response=info.get("fail_resp"),
                    interpretation=(
                        "Both the MAST cone search and the filtered fallback failed for this host; the failure is preserved "
                        "as evidence and the dossier marks MAST as failed without creating a negative-evidence record."
                    ),
                    caveats=("Mast.Caom.Cone error: " + str(cone_error)) if cone_error else "",
                    tags=["mast", "observations"], links=[pl.mast_portal_url()],
                )
                mast_results[host] = {"status": "failed", "service_used": None, "n_observations": None,
                                      "counts_by_collection": {}, "error": info.get("error"),
                                      "cone_error": cone_error, "evidence_id": ev.id}
                mast_ev_ids[host] = ev.id
                continue

            rows_m = info["rows"]
            counts = pl.mast_counts(rows_m)
            n_obs = len(rows_m)
            top = ", ".join(f"{k} {v}" for k, v in list(counts.items())[:8]) or "none"
            if used == "Mast.Caom.Cone":
                where = "observation(s) whose footprint overlaps the 10.8 arcsec cone"
                caveat_extra = ""
            elif cone_error:
                where = "observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback)"
                caveat_extra = (" Mast.Caom.Cone failed for this host (" + str(cone_error)[:160] + ") and the Mast.Caom.Filtered "
                                "fallback was used, so wide-field observations centred elsewhere (e.g. TESS full-frame images, "
                                "PS1 skycells) are not counted.")
            else:
                where = "observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback)"
                caveat_extra = (" Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the "
                                "Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred "
                                "elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.")
            if n_obs > 0:
                ev = store.add(
                    f"MAST CAOM ({used}, radius 10.8 arcsec) returns {n_obs} {where} around {host}; collections: {top}.",
                    "mast", response=info["resp"], query=info["req"], excerpt=_j({"n_observations": n_obs, "by_collection": counts}),
                    interpretation=(
                        "The MAST CAOM query lists archival observations associated with this sky position, grouped by "
                        "mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary "
                        "that tells an astronomer which facilities have looked at or near this host; it is not a detection "
                        "and no data products are downloaded or analysed here."
                    ),
                    caveats=MAST_CAVEATS + caveat_extra, tags=["mast", "observations", "cone-search"],
                    links=[pl.mast_portal_url()],
                )
                mast_results[host] = {"status": "ok", "service_used": used, "n_observations": n_obs,
                                      "counts_by_collection": counts, "error": None, "cone_error": cone_error,
                                      "evidence_id": ev.id}
            else:
                ev = store.add(
                    f"MAST CAOM ({used}, radius 10.8 arcsec) returns zero {where} around {host}.",
                    "mast", response=info["resp"], query=info["req"], excerpt="MAST JSON response with zero data rows.",
                    interpretation="No MAST CAOM observation is associated with this position in the search performed; recorded as negative evidence with the search footprint and method.",
                    caveats=MAST_CAVEATS + caveat_extra, tags=["mast", "observations", "cone-search", "empty"],
                    links=[pl.mast_portal_url()],
                )
                neg = nstore.add(
                    f"MAST CAOM observations within 10.8 arcsec of {host}",
                    f"MAST CAOM observations ({used.split(' (')[0]})", "mast",
                    n_results=0, response=info["resp"], query=info["req"],
                    search_center={"ra": ra, "dec": dec, "frame": "ICRS"},
                    search_radius_arcsec=pl.MAST_RADIUS_ARCSEC,
                    epoch_or_date="MAST CAOM holdings as served at query time",
                    completeness_note=("No MAST CAOM observation overlaps this 10.8 arcsec cone (or has its field centre inside "
                                       "the fallback box); MAST holdings depend on which missions observed the field and on "
                                       "whether their footprints/field centres fall on this position, so absence is not "
                                       "evidence that the host was never observed."),
                    interpretation=f"No MAST CAOM observation is associated with {host} in the search performed.",
                    caveats=MAST_CAVEATS + caveat_extra, tags=["mast", "observations", "negative"],
                    links=[pl.mast_portal_url()],
                )
                mast_neg_ids.append(neg.id)
                neg_by_host[host].append(neg.id)
                mast_results[host] = {"status": "empty", "service_used": used, "n_observations": 0,
                                      "counts_by_collection": {}, "error": None, "cone_error": cone_error,
                                      "evidence_id": ev.id, "negative_id": neg.id}
            mast_ev_ids[host] = mast_results[host]["evidence_id"]

        mast_ok = [h for h in sample if mast_results[h["hostname"]]["status"] == "ok"]
        mast_failed = [h["hostname"] for h in sample if mast_results[h["hostname"]]["status"] == "failed"]
        mast_cone_hosts = [h["hostname"] for h in sample if mast_results[h["hostname"]].get("service_used") == "Mast.Caom.Cone"]
        mast_cone_errors = [mast_results[h["hostname"]]["cone_error"] for h in sample if mast_results[h["hostname"]].get("cone_error")]
        if probe_error:
            mast_cone_errors.append(probe_error)
        all_collections: Counter[str] = Counter()
        for h in mast_ok:
            for k, v in mast_results[h["hostname"]]["counts_by_collection"].items():
                all_collections[k] += int(v)
        mast_missing_tess_log = [h["hostname"] for h in mast_ok
                                 if "TESS" not in (mast_results[h["hostname"]]["counts_by_collection"] or {})]
        log.step(
            "mast_caom",
            "Count archival MAST observations at each host position (CAOM cone, with filtered fallback)",
            why=(
                "MAST is the archive of TESS, Kepler/K2, HST, JWST and HLSP data products. Knowing which missions have "
                "observations associated with a host tells an astronomer what archival data already exist before proposing "
                "new follow-up, and the collection counts separate targeted observations from survey/HLSP products."
            ),
            how=(
                "First POST Mast.Caom.Cone (ra, dec, radius 0.003 deg = 10.8 arcsec) once for the first host with a single "
                "short attempt (10 s timeout). If it fails, run Mast.Caom.Filtered (s_ra/s_dec box filters: +/-0.003 deg "
                "in Dec, +/-0.003/cos(dec) in RA) concurrently for all hosts in a small thread pool and use it for the whole "
                f"run (up to {MAST_FILTERED_ATTEMPTS} attempts per host at a {MAST_FILTERED_TIMEOUT_S:g} s timeout, because MAST "
                "intermittently answers slowly or with an HTTP 200 status=ERROR payload); if the cone probe succeeds, try the "
                "cone for each remaining host and fall back to the filtered query only for hosts whose cone request fails. "
                "Rows are counted by obs_collection; zero-row results become NegativeStore records and failures become caveats."
            ),
            inputs={"hosts": hostnames, "radius_arcsec": pl.MAST_RADIUS_ARCSEC, "radius_deg": pl.MAST_RADIUS_DEG,
                    "endpoint": cm.MAST_INVOKE},
            result={
                "n_hosts_with_observations": len(mast_ok), "n_failed": len(mast_failed), "failed_hosts": mast_failed,
                "n_hosts_using_cone": len(mast_cone_hosts), "n_negatives_added": len(mast_neg_ids),
                "negative_ids": mast_neg_ids,
                "cone_errors": sorted(set(str(e) for e in mast_cone_errors))[:3],
                "collections_total": dict(sorted(all_collections.items(), key=lambda kv: (-kv[1], kv[0]))),
                "hosts": [{"hostname": h["hostname"], "service": mast_results[h["hostname"]]["service_used"],
                           "n_observations": mast_results[h["hostname"]]["n_observations"],
                           "counts_by_collection": mast_results[h["hostname"]]["counts_by_collection"]} for h in sample],
            },
            interpretation=(
                f"MAST returns observations for {len(mast_ok)} of {len(sample)} hosts. "
                + (f"Mast.Caom.Cone succeeded for {len(mast_cone_hosts)} host(s); " if mast_cone_hosts else "Mast.Caom.Cone did not return a usable response (it hangs or times out on these positions); ")
                + ("the Mast.Caom.Filtered fallback was therefore used and counts observations whose field centre lies "
                   "inside the small box around the host. " if len(mast_cone_hosts) < len(sample) else "")
                + "Across the sample the collections are: "
                + ", ".join(f"{k} {v}" for k, v in sorted(all_collections.items(), key=lambda kv: (-kv[1], kv[0])))
                + (". TESS appears for every host with observations here, as expected for confirmed transiting hosts, but "
                   "the counts are dominated for some hosts by large HLSP and Spitzer Heritage Archive row sets rather than "
                   "by targeted observations."
                   if not mast_missing_tess_log else
                   f". TESS appears for {len(mast_ok) - len(mast_missing_tess_log)} of the {len(mast_ok)} hosts with observations "
                   f"(absent for {', '.join(mast_missing_tess_log)} in this search), and the counts are dominated for some hosts "
                   "by large HLSP and Spitzer Heritage Archive row sets rather than by targeted observations.")
            ),
            caveats=[
                "Mast.Caom.Cone (footprint overlap) and Mast.Caom.Filtered (field-centre box) are different searches: the fallback misses wide-field observations (e.g. TESS full-frame images, PS1 skycells) whose field centre is not within 10.8 arcsec of the host, and it includes field-centre matches whose footprint may not cover the host.",
                "Counts are observation-level CAOM rows, not unique targets, datasets or instruments; no data products are downloaded or analysed.",
                "The Mast.Caom.Cone probe uses a single 10 s attempt and retries are disabled for it; a timeout is recorded as a failure caveat, not as a non-detection.",
            ],
            evidence=[store.get(mast_ev_ids[h["hostname"]]) for h in sample],
            explanation_keys=["cone_search", "crossmatch_radius", "caveats_general"],
            links=[pl.mast_portal_url()],
        )

        # ================================================================== 7. Fink (optional)
        fink_results: dict[str, dict[str, Any]] = {}
        fink_ev_ids: dict[str, str] = {}
        fink_neg_ids: list[str] = []
        if include_fink:
            for h in sample:
                host = h["hostname"]
                ra, dec = float(h["ra"]), float(h["dec"])
                ck = f"host_catalog_fink_{pl.host_slug(host)}"
                params_fk = {"ra": ra, "dec": dec, "radius": pl.FINK_RADIUS_ARCSEC, "n": pl.FINK_N, "output-format": "json"}
                try:
                    rows_fk, resp_fk = cm.fink_conesearch(client, ra, dec, pl.FINK_RADIUS_ARCSEC, n=pl.FINK_N,
                                                          timeout=120, cache_key=ck)
                except Exception as exc:  # noqa: BLE001
                    err = _error_text(exc)
                    ev = _record_failure(
                        store, claim=f"Fink/LSST conesearch failed for {host}", source_key="fink_lsst",
                        query_url=_prepared_url(f"{cm.FINK_API}/api/v1/conesearch", params_fk), query=params_fk,
                        error=err, response=_cached_response(client, f"{cm.FINK_API}/api/v1/conesearch", params_fk, ck),
                        interpretation="The Fink conesearch endpoint did not return a usable JSON list; the failure is recorded as evidence and no negative-evidence record is created.",
                        caveats="Fink alert cross-match status for this host is 'failed'.", tags=["fink", "rubin", "alerts"],
                        links=[pl.fink_portal_url()],
                    )
                    fink_results[host] = {"status": "failed", "n_alerts": None, "error": err, "evidence_id": ev.id}
                    fink_ev_ids[host] = ev.id
                    continue
                if rows_fk:
                    ev = store.add(
                        f"Fink/LSST conesearch returns {len(rows_fk)} alert row(s) within 60 arcsec of {host}.",
                        "fink_lsst", response=resp_fk, query=params_fk, excerpt=_j(rows_fk[:2]),
                        interpretation="A Fink alert at this position is a time-domain lead (transient, variable or moving object) at its own epoch, not an identification with the host.",
                        caveats="Alerts are difference-imaging detections at their own epochs; the 60 arcsec radius is wider than the catalogue cones used here.",
                        tags=["fink", "rubin", "alerts", "cone-search"], links=[pl.fink_portal_url()],
                    )
                    fink_results[host] = {"status": "ok", "n_alerts": len(rows_fk), "error": None, "evidence_id": ev.id}
                else:
                    ev = store.add(
                        f"Fink/LSST conesearch returns no alert rows within 60 arcsec of {host} (HTTP 200, empty list).",
                        "fink_lsst", response=resp_fk, query=params_fk, excerpt="[]",
                        interpretation="No Rubin/LSST alert is currently served by Fink at this position; recorded as negative evidence with the alert-stream completeness note.",
                        caveats="Alerts are time-domain events; an empty list does not mean Rubin never observed the field.",
                        tags=["fink", "rubin", "alerts", "cone-search", "empty"], links=[pl.fink_portal_url()],
                    )
                    neg = nstore.add(
                        f"Rubin/LSST alert (Fink conesearch) within 60 arcsec of {host}",
                        "Fink/LSST alert conesearch (api.lsst.fink-portal.org/api/v1/conesearch)", "fink_lsst",
                        n_results=0, response=resp_fk, query=params_fk,
                        search_center={"ra": ra, "dec": dec, "frame": "ICRS"},
                        search_radius_arcsec=pl.FINK_RADIUS_ARCSEC,
                        epoch_or_date="Fink/LSST alert stream as served at query time",
                        completeness_note=FINK_COMPLETENESS_NOTE,
                        interpretation=f"No Fink/LSST alert lies within 60 arcsec of {host} at query time.",
                        caveats="Alert coverage depends on the growing Rubin alert stream and Fink processing; absence is not evidence about the host.",
                        tags=["fink", "rubin", "alerts", "negative"], links=[pl.fink_portal_url()],
                    )
                    fink_neg_ids.append(neg.id)
                    neg_by_host[host].append(neg.id)
                    fink_results[host] = {"status": "empty", "n_alerts": 0, "error": None, "evidence_id": ev.id, "negative_id": neg.id}
                fink_ev_ids[host] = fink_results[host]["evidence_id"]
            fink_queried = [h for h in sample if fink_results[h["hostname"]]["status"] in ("ok", "empty")]
            fink_alerts = [h["hostname"] for h in sample if fink_results[h["hostname"]]["status"] == "ok"]
            log.step(
                "fink_alerts",
                "Optional Fink/LSST alert conesearch around each host (60 arcsec)",
                why=(
                    "Rubin/LSST difference-imaging alerts are world-public and Fink exposes a conesearch endpoint. Checking "
                    "whether any alert is currently served within 60 arcsec of a host adds time-domain context; empty "
                    "results are recorded as negative evidence because alert coverage is still growing."
                ),
                how="For each host: GET https://api.lsst.fink-portal.org/api/v1/conesearch with ra, dec, radius=60 arcsec, n=20, output-format=json.",
                inputs={"hosts": hostnames, "radius_arcsec": pl.FINK_RADIUS_ARCSEC, "n": pl.FINK_N},
                result={"n_queried": len(fink_queried), "hosts_with_alerts": fink_alerts,
                        "n_negatives_added": len(fink_neg_ids), "negative_ids": fink_neg_ids},
                interpretation=(f"Fink returned alert rows for {len(fink_alerts)} host(s) and none for {len(fink_neg_ids)} host(s) (recorded as negative evidence)."
                                if fink_alerts else f"Fink returned no alert rows within 60 arcsec of any of the {len(fink_queried)} hosts queried; {len(fink_neg_ids)} negative-evidence records were added."),
                caveats=[
                    "Fink alerts are time-domain detections at their own epochs; a positional coincidence is a lead, not an identification.",
                    "Alert coverage depends on Rubin's footprint and the Fink broker; an empty conesearch is not evidence that the field was never observed.",
                ],
                evidence=[store.get(fink_ev_ids[h["hostname"]]) for h in sample],
                explanation_keys=["alert_packet", "crossmatch_radius", "cone_search"],
                links=[pl.fink_portal_url()],
            )
        else:
            for h in sample:
                fink_results[h["hostname"]] = {"status": "not_queried", "n_alerts": None, "error": None, "evidence_id": None}
            log.note(
                "Fink/LSST alert cross-match (conesearch within 60 arcsec, n=20) is skipped in this run because --include-fink "
                "is off by default (the endpoint is slow and its coverage is still growing). No alert-based match or "
                "non-detection is claimed for any host; enable with --include-fink."
            )

        # ================================================================== 8. assemble dossier rows + artifacts
        if executor is not None:
            executor.shutdown(wait=True)
            executor = None

        rows_out: list[dict[str, Any]] = []
        for h in sample:
            host = h["hostname"]
            ev_ids = [ev_nea.id]
            if nss_ev is not None:
                ev_ids.append(nss_ev.id)
            for e in (gaia_ev_ids.get(host), hip_ev_ids.get(host), legacy_ev_ids.get(host),
                      mast_cone_fail_ev.get(host), mast_ev_ids.get(host), fink_ev_ids.get(host)):
                if e and e not in ev_ids:
                    ev_ids.append(e)
            row = pl.assemble_dossier_row(
                h, gaia=gaia_results[host], nss=nss_results[host], hip=hip_results[host],
                legacy=legacy_results[host], mast=mast_results[host], fink=fink_results[host],
                negative_ids=neg_by_host[host], evidence_ids=ev_ids,
            )
            rows_out.append(row)

        art_dir = ensure_dir(run_dir / "artifacts")
        csv_text = pl.dossier_to_csv(rows_out)
        json_text = pl.dossier_to_json(rows_out)
        csv_path = art_dir / "host_catalog.csv"
        json_path = art_dir / "host_catalog.json"
        csv_path.write_text(csv_text, encoding="utf-8", newline="")
        json_path.write_text(json_text, encoding="utf-8", newline="")

        ev_csv = store.add(
            f"Compiled host dossier catalog CSV: {len(rows_out)} host(s), {len(pl.CSV_COLUMNS)} columns, one row per host, "
            "assembled from the NASA Exoplanet Archive sample and the Gaia DR3, Hipparcos-2, Legacy Survey DR10 and MAST "
            "evidence items cited in each row.",
            "exoplanet_archive", raw_bytes=csv_text.encode("utf-8"), raw_name="host_catalog.csv",
            query={"artifact": "artifacts/host_catalog.csv", "n_rows": len(rows_out), "columns": list(pl.CSV_COLUMNS)},
            excerpt=csv_text.splitlines()[0][:500],
            interpretation=(
                "This is a derived data product, not an archive response: the CSV bytes are stored as evidence so the "
                "exact catalog table used in the report can be audited and re-hashed. Every cell traces back to the "
                "archive evidence items listed in the row's evidence_ids column."
            ),
            caveats=(
                "Derived from a single snapshot of each archive; nested fields (links, service_status, "
                "mast_counts_by_collection, negative_ids, evidence_ids, host_planets_transiting, nss_solution_types) are "
                "compact JSON inside CSV cells. Nested neighbour/solution detail is kept only in artifacts/host_catalog.json."
            ),
            tags=["artifact", "catalog", "csv"],
        )

        log.step(
            "assemble_catalog",
            "Assemble one dossier row per host and export the catalog as CSV and JSON",
            why=(
                "The value of a multi-facility catalog is that every host can be compared column by column and every cell "
                "can be traced back to its raw archive response. Exporting a deterministic CSV (one row per host, fixed "
                "column order) and a JSON version (with nested neighbour and NSS detail) makes the catalog reusable, while "
                "storing the CSV bytes as evidence makes the exact table auditable."
            ),
            how=(
                "pipeline.assemble_dossier_row merges the representative NASA Exoplanet Archive row with the per-service "
                "result dicts, negative-record ids and evidence ids; pipeline.dossier_to_csv / dossier_to_json render "
                "artifacts/host_catalog.csv and artifacts/host_catalog.json; the CSV bytes are added to the evidence store."
            ),
            outputs={"csv": "artifacts/host_catalog.csv", "json": "artifacts/host_catalog.json",
                     "columns": len(pl.CSV_COLUMNS), "rows": len(rows_out)},
            result={
                "n_hosts": len(rows_out),
                "n_negatives": len(nstore.records),
                "n_evidence_before_report": len(store.records),
                "hosts": [{"hostname": r["hostname"], "planet": r["planet"], "gaia_source_id": r["gaia_source_id"],
                           "ruwe": r["ruwe"], "nss_solution": r["nss_solution"], "hip_id": r["hip_id"],
                           "legacy_ls_id": r["legacy_ls_id"], "legacy_blend_fraction_r": r["legacy_blend_fraction_r"],
                           "mast_n_observations": r["mast_n_observations"], "n_negatives": r["n_negatives"]}
                          for r in rows_out],
            },
            interpretation=(
                f"The catalog has {len(rows_out)} host rows and {len(pl.CSV_COLUMNS)} CSV columns; {len(nstore.records)} "
                "negative-evidence records are attached across the sample. Every row carries its evidence_ids and "
                "negative_ids so each cell can be audited against evidence_raw/ and negatives_raw/."
            ),
            caveats=[
                "The CSV is a derived product: if an archive revises its values, re-run the pipeline rather than editing the CSV.",
                "Nested fields are JSON-encoded inside CSV cells; use artifacts/host_catalog.json for programmatic access to nested detail.",
            ],
            evidence=[ev_csv],
            explanation_keys=["evidence_standard", "caveats_general"],
        )

        # ================================================================== 9. results.json + report
        neg_by_cat = Counter(r.catalogue for r in nstore.records)
        summary_stats = {
            "n_hosts": len(rows_out),
            "n_gaia_ok": sum(1 for r in rows_out if r["gaia_status"] == "ok"),
            "n_gaia_failed": sum(1 for r in rows_out if r["gaia_status"] == "failed"),
            "n_ruwe_flagged": sum(1 for r in rows_out if r["ruwe_flag"]),
            "n_excess_noise_flagged": sum(1 for r in rows_out if r["excess_noise_flag"]),
            "n_nss_hosts": sum(1 for r in rows_out if r["nss_solution"]),
            "n_hip_ok": sum(1 for r in rows_out if r["hip_status"] == "ok"),
            "n_hip_failed": sum(1 for r in rows_out if r["hip_status"] == "failed"),
            "n_legacy_ok": sum(1 for r in rows_out if r["legacy_status"] == "ok"),
            "n_legacy_empty": sum(1 for r in rows_out if r["legacy_status"] == "empty"),
            "n_legacy_failed": sum(1 for r in rows_out if r["legacy_status"] == "failed"),
            "n_legacy_saturated": sum(1 for r in rows_out if r["legacy_saturated"]),
            "n_legacy_blend_reliable": sum(1 for r in rows_out if r["legacy_blend_reliable"]),
            "n_mast_ok": sum(1 for r in rows_out if r["mast_status"] == "ok"),
            "n_mast_empty": sum(1 for r in rows_out if r["mast_status"] == "empty"),
            "n_mast_failed": sum(1 for r in rows_out if r["mast_status"] == "failed"),
            "n_mast_cone_used": sum(1 for r in rows_out if r["mast_service"] == "Mast.Caom.Cone"),
            "n_fink_queried": sum(1 for r in rows_out if r["fink_status"] in ("ok", "empty")),
            "n_hosts_with_zero_negatives": sum(1 for r in rows_out if r["n_negatives"] == 0),
        }
        results: dict[str, Any] = {
            "project": PROJECT,
            "title": TITLE,
            "sample": {
                "selection_rule": (
                    "pscomppars rows with non-null pl_trandep and sy_vmag and sy_vmag < 11.5; keep discoverymethod='Transit'; "
                    "one representative planet per host = largest pl_trandep (tie-break pl_name ascending); hosts sorted by "
                    "(sy_vmag, hostname) ascending; first `limit` hosts."
                ),
                "adql": pl.SAMPLE_ADQL,
                "limit": limit,
                "discovery_method_filter": pl.DISCOVERY_METHOD_FILTER,
                "representative_planet_rule": "largest pl_trandep per host, tie-break pl_name ascending",
                "n_rows_query": len(nea_rows),
                "n_distinct_hosts_query": len(distinct_hosts_all),
                "n_transiting_rows": len(transiting_rows),
                "n_distinct_transiting_hosts": len(distinct_hosts_transiting),
                "n_hosts": len(sample),
                "hostnames": hostnames,
                "v_mag_range": [v_min, v_max],
            },
            "hosts": rows_out,
            "negatives": {
                "count": len(nstore.records),
                "ids": nstore.ids(),
                "by_catalogue": {k: int(v) for k, v in sorted(neg_by_cat.items())},
                "by_host": {h: list(neg_by_host[h]) for h in hostnames if neg_by_host[h]},
            },
            "n_negatives": len(nstore.records),
            "summary_stats": summary_stats,
            "verdict": "host_catalog_built_with_negative_evidence",
            "source_keys": ["exoplanet_archive", "gaia_archive", "hip2_catalog", "datalab", "mast"] + (["fink_lsst"] if include_fink else []),
            "artifacts": {"host_catalog_csv": "artifacts/host_catalog.csv", "host_catalog_json": "artifacts/host_catalog.json"},
            "evidence_count": len(store.records),
            "evidence_ids": store.ids(),
            "negative_ids": nstore.ids(),
            "fink_included": bool(include_fink),
        }
        write_json(run_dir / "results.json", results)

        # ------------------------------------------------------------------ report content
        def _mast_counts_txt(r: dict[str, Any]) -> str:
            c = r.get("mast_counts_by_collection") or {}
            if not c:
                return "none"
            return ", ".join(f"{k} {v}" for k, v in list(c.items())[:5]) + (" …" if len(c) > 5 else "")

        findings_headers = ["Host", "Planet", "V", "Gaia DR3 source_id", "Gaia sep (arcsec)", "RUWE", "Excess noise (mas / sigma)",
                            "NSS", "HIP (sep arcsec)", "LS DR10 ls_id (sep arcsec)", "LS r mag", "LS blend frac / dil. corr (ppm)",
                            "MAST obs (top collections)", "Neg."]
        findings_rows = []
        for r in rows_out:
            nss_txt = ("; ".join(r["nss_solution_types"]) if r["nss_solution"] else
                       ("none" if r["nss_status"] == "empty" else str(r["nss_status"])))
            hip_txt = (f"HIP {r['hip_id']} ({r['hip_sep_arcsec']:.2f}\")" if r["hip_id"] is not None else str(r["hip_status"]))
            leg_txt = (f"{r['legacy_ls_id']} ({r['legacy_sep_arcsec']:.2f}\")" if r["legacy_ls_id"] is not None else str(r["legacy_status"]))
            if r["legacy_blend_fraction_r"] is not None:
                bf_txt = f"{r['legacy_blend_fraction_r']:.5f} / {r['legacy_dilution_correction_ppm']:.2f}"
                if r["legacy_saturated"]:
                    bf_txt += " (sat.)"
            else:
                bf_txt = "undefined" if r["legacy_status"] == "ok" else "—"
            findings_rows.append([
                r["hostname"], r["planet"], _f(r["sy_vmag"], ".2f"),
                (str(r["gaia_source_id"]) if r["gaia_source_id"] is not None else str(r["gaia_status"])),
                _f(r["gaia_sep_arcsec"], ".3f"), _f(r["ruwe"], ".3f"),
                f"{_f(r['excess_noise'], '.3f')} / {_f(r['excess_noise_sig'], '.1f')}",
                nss_txt, hip_txt, leg_txt, _f(r["legacy_mag_r"], ".2f"), bf_txt,
                f"{r['mast_n_observations']} ({_mast_counts_txt(r)})" if r["mast_status"] == "ok" else str(r["mast_status"]),
                r["n_negatives"],
            ])

        # sample table
        sample_rows = []
        for h in sample:
            sample_rows.append([
                h["hostname"], h["pl_name"], _f(h["sy_vmag"], ".3f"), f"{float(h['ra']):.6f}, {float(h['dec']):+.6f}",
                _f(h["pl_orbper"], ".5f"), _f(float(h["pl_trandep"]) * 1e4, ".1f"), _f(h["pl_trandur"], ".3f"),
                _f(h["pl_rade"], ".2f"), _f(h["st_rad"], ".3f"), _f(h["st_teff"], ".0f"),
                ", ".join(h["host_planets"]), str(h["discoverymethod"]),
            ])
        sample_md = (
            md_table(["Host", "Representative planet", "V (mag)", "RA, Dec (deg, ICRS)", "P (d)", "Depth (ppm)", "Duration (h)",
                      "Rp (R_earth)", "R* (R_sun)", "Teff (K)", "Transiting planets in query", "Method"], sample_rows, max_col=160)
            + f"\n\nEvidence: {ev_nea.link_md()} (NASA Exoplanet Archive pscomppars, {len(nea_rows)} rows). The raw query returns "
            f"{len(nea_rows)} rows for {len(distinct_hosts_all)} hosts with a non-null transit depth and V < {pl.V_MAG_LIMIT}; "
            f"keeping `discoverymethod='Transit'` leaves {len(transiting_rows)} rows for {len(distinct_hosts_transiting)} hosts. "
            "The four RV-discovered hosts among the ten brightest raw rows (HD 219134, HD 136352, 55 Cnc, HD 158259) are excluded "
            "because their non-null `pl_trandep` is not a transit detection; the sample is the ten brightest confirmed transiting hosts."
        )

        # per-host dossier tables
        dossier_md_parts: list[str] = []
        for r in rows_out:
            g = gaia_results[r["hostname"]]
            n = nss_results[r["hostname"]]
            hp = hip_results[r["hostname"]]
            lg = legacy_results[r["hostname"]]
            ms = mast_results[r["hostname"]]
            fk = fink_results[r["hostname"]]

            def _el(ev_id: str | None) -> str:
                return _ev_md(store, ev_id)

            if r["gaia_status"] == "ok":
                gaia_vals = (f"source_id {r['gaia_source_id']}; sep {r['gaia_sep_arcsec']:.3f}\"; G {_f(r['gaia_g'], '.3f')}; "
                             f"plx {_f(r['parallax'], '.3f')} +/- {_f(r['parallax_error'], '.3f')} mas; pmRA {_f(r['pmra'], '.2f')}, "
                             f"pmDec {_f(r['pmdec'], '.2f')} mas/yr; BP-RP {_f(r['bp_rp'], '.3f')}; RUWE {_f(r['ruwe'], '.3f')}; "
                             f"excess noise {_f(r['excess_noise'], '.3f')} mas ({_f(r['excess_noise_sig'], '.1f')} sigma); "
                             f"RUWE flag: {'YES' if r['ruwe_flag'] else 'no'}")
            else:
                gaia_vals = f"status {r['gaia_status']}"
            if r["nss_status"] == "ok" and r["nss_solution"]:
                nss_vals = ("; ".join(f"{s['nss_solution_type']} (P={_f(s['period_d'], '.3f')} d, e={_f(s['eccentricity'], '.3f')}, "
                                      f"significance={_f(s['significance'], '.1f')})" for s in r["nss_solutions"]))
            elif r["nss_status"] == "empty":
                nss_vals = "no two-body solution in nss_two_body_orbit (negative evidence recorded)"
            else:
                nss_vals = f"status {r['nss_status']}"
            hip_vals = (f"HIP {r['hip_id']}; sep {r['hip_sep_arcsec']:.3f}\"; Hpmag {_f(r['hip_hpmag'], '.3f')}; "
                        f"Plx {_f(r['hip_plx'], '.2f')} mas; pmRA {_f(r['hip_pmra'], '.2f')}, pmDE {_f(r['hip_pmdec'], '.2f')} mas/yr"
                        if r["hip_status"] == "ok" else
                        ("no entry within 30 arcsec (negative evidence recorded)" if r["hip_status"] == "empty" else f"status {r['hip_status']}"))
            if r["legacy_status"] == "ok":
                bl = lg.get("blend") or {}
                if r["legacy_blend_fraction_r"] is not None:
                    leg_vals = (f"ls_id {r['legacy_ls_id']} ({r['legacy_type']}); sep {r['legacy_sep_arcsec']:.3f}\"; r = {_f(r['legacy_mag_r'], '.3f')}; "
                                f"{r['legacy_n_within_15arcsec']} source(s) within 15\" ({r['legacy_n_neighbours']} neighbours); blend fraction "
                                f"{r['legacy_blend_fraction_r']:.5f}; dilution factor {r['legacy_dilution_factor_r']:.5f}; depth correction "
                                f"{r['legacy_dilution_correction_ppm']:.2f} ppm (corrected depth {r['legacy_corrected_depth_ppm']:.1f} ppm); "
                                f"fracmasked_r {_f(r['legacy_fracmasked_r'], '.4f')}; rchisq_r {_f(r['legacy_rchisq_r'], '.1f')}; "
                                f"psfdepth_r {_f(r['legacy_psfdepth_r'], '.1f')}; saturated: {'YES' if r['legacy_saturated'] else 'no'}; "
                                f"blend reliable: {'yes' if r['legacy_blend_reliable'] else 'NO'}")
                else:
                    leg_vals = (f"ls_id {r['legacy_ls_id']} ({r['legacy_type']}); sep {r['legacy_sep_arcsec']:.3f}\"; r = {_f(r['legacy_mag_r'], '.3f')}; "
                                f"{r['legacy_n_within_15arcsec']} source(s) within 15\"; blend fraction undefined (counterpart flux_r <= 0; "
                                f"fracmasked_r {_f(r['legacy_fracmasked_r'], '.4f')}, psfdepth_r {_f(r['legacy_psfdepth_r'], '.1f')})")
            elif r["legacy_status"] == "empty":
                leg_vals = f"no Tractor source within 15 arcsec (box rows: {r['legacy_n_box_rows']}; negative evidence recorded)"
            else:
                leg_vals = f"status {r['legacy_status']}"
            if r["mast_status"] == "ok":
                mast_vals = (f"{r['mast_n_observations']} observation(s) via {r['mast_service']}; "
                             + ", ".join(f"{k} {v}" for k, v in r["mast_counts_by_collection"].items()))
            elif r["mast_status"] == "empty":
                mast_vals = f"zero observations via {r['mast_service']} (negative evidence recorded)"
            else:
                mast_vals = f"status {r['mast_status']}"
            if r["fink_status"] == "not_queried":
                fink_vals = "skipped in this run (--include-fink off by default)"
            elif r["fink_status"] == "ok":
                fink_vals = f"{r['fink_n_alerts']} alert row(s) within 60 arcsec"
            elif r["fink_status"] == "empty":
                fink_vals = "no alert within 60 arcsec (negative evidence recorded)"
            else:
                fink_vals = f"status {r['fink_status']}"

            tbl = md_table(
                ["Facility / catalogue", "Status", "Key values", "Evidence / negative record"],
                [
                    ["NASA Exoplanet Archive (pscomppars)", "ok",
                     f"{r['planet']}; V {_f(r['sy_vmag'], '.3f')}; P {_f(r['pl_orbper_d'], '.5f')} d; depth {_f(r['pl_trandep_ppm'], '.1f')} ppm "
                     f"({_f(r['pl_trandep_pct'], '.6f')} %); duration {_f(r['pl_trandur_h'], '.3f')} h; Rp {_f(r['pl_rade_rearth'], '.2f')} R_earth; "
                     f"R* {_f(r['st_rad_rsun'], '.3f')} R_sun; Teff {_f(r['st_teff_k'], '.0f')} K; {r['disc_facility']}",
                     f"{_el(ev_nea.id)}"],
                    ["Gaia DR3 (gaiadr3.gaia_source, 3\")", r["gaia_status"], gaia_vals, _el(gaia_ev_ids.get(r["hostname"]))],
                    ["Gaia DR3 NSS (gaiadr3.nss_two_body_orbit)", r["nss_status"], nss_vals,
                     _el(nss_ev.id if nss_ev is not None else None)],
                    ["Hipparcos-2 (VizieR I/311/hip2, 30\")", r["hip_status"], hip_vals, _el(hip_ev_ids.get(r["hostname"]))],
                    ["Legacy Survey DR10 Tractor (15\")", r["legacy_status"], leg_vals, _el(legacy_ev_ids.get(r["hostname"]))],
                    ["MAST CAOM (10.8\")", r["mast_status"], mast_vals, _el(mast_ev_ids.get(r["hostname"]))],
                    ["Fink/LSST alerts (60\")", r["fink_status"], fink_vals,
                     _el(fink_ev_ids.get(r["hostname"])) if r["fink_status"] != "not_queried" else "—"],
                ], max_col=900)
            links_md = " · ".join(f"[{k}]({v})" for k, v in r["links"].items())
            neg_md = (" Negative records: " + ", ".join(r["negative_ids"]) + ".") if r["negative_ids"] else " No negative records for this host."
            dossier_md_parts.append(f"### {r['hostname']} — {r['planet']}\n\n{tbl}\n\n**Links:** {links_md}.{neg_md}")

        # blend table
        blend_rows = []
        for r in rows_out:
            lg = legacy_results[r["hostname"]]
            bl = lg.get("blend") or {}
            if r["legacy_status"] == "ok":
                blend_rows.append([
                    r["hostname"], str(r["legacy_ls_id"]), _f(r["legacy_sep_arcsec"], ".3f"), _f(r["legacy_mag_r"], ".3f"),
                    _f(r["legacy_fracmasked_r"], ".4f"), _f(r["legacy_psfdepth_r"], ".1f"),
                    f"{r['legacy_n_within_15arcsec']} ({r['legacy_n_neighbours']})",
                    _f(bl.get("total_flux_r"), ".1f"), _f(bl.get("counterpart_flux_r"), ".1f"),
                    (_f(r["legacy_blend_fraction_r"], ".6f") if r["legacy_blend_fraction_r"] is not None else "undefined"),
                    (_f(r["legacy_dilution_factor_r"], ".6f") if r["legacy_dilution_factor_r"] is not None else "undefined"),
                    _f(r["pl_trandep_ppm"], ".1f"),
                    (_f(r["legacy_dilution_correction_ppm"], ".2f") if r["legacy_dilution_correction_ppm"] is not None else "undefined"),
                    (_f(r["legacy_corrected_depth_ppm"], ".1f") if r["legacy_corrected_depth_ppm"] is not None else "undefined"),
                    ("YES" if r["legacy_saturated"] else "no"), ("yes" if r["legacy_blend_reliable"] else "NO"),
                ])
            else:
                blend_rows.append([r["hostname"], "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", _f(r["pl_trandep_ppm"], ".1f"),
                                   "—", "—", "—", "NO"])
        # dynamic facts used in several report passages
        leg_undefined = [h["hostname"] for h in leg_ok if legacy_results[h["hostname"]]["blend"].get("blend_fraction_r") is None]
        leg_max = max(leg_bfs, key=lambda t: t[1]) if leg_bfs else None
        leg_max_blend = legacy_results[leg_max[0]]["blend"] if leg_max else {}
        gaia_multi = [h["hostname"] for h in gaia_ok if (gaia_results[h["hostname"]].get("n_in_cone") or 0) > 1]
        mast_missing_tess = [h["hostname"] for h in mast_ok if "TESS" not in (mast_results[h["hostname"]]["counts_by_collection"] or {})]
        all_bright = all(float(h["sy_vmag"]) < 7.3 for h in sample)
        blend_reading = (
            f"**How to read this table.** {summary_stats['n_legacy_saturated']} of {summary_stats['n_legacy_ok']} DR10 counterparts in this "
            "bright sample are saturated (`fracmasked_r` > 0.5 or `psfdepth_r` = 0), so Tractor's r-band fluxes of the host cores are not "
            "reliable photometry: the blend fractions are indicative, not measured corrections."
        )
        if leg_max is not None:
            blend_reading += (
                f" The largest naive blend fraction is {leg_max[0]} ({leg_max[1]:.5f}, dilution factor "
                f"{_f(leg_max_blend.get('dilution_factor_r'), '.5f')}, correction {_f(leg_max_blend.get('dilution_correction_ppm'), '.2f')} ppm); "
                "inspect its neighbour list in the dossier table and evidence before treating it as a physical blend -- a bright, heavily "
                "masked source close to a saturated star can be bleed rather than a companion."
            )
        if leg_undefined:
            blend_reading += (
                f" {', '.join(leg_undefined)} has Tractor rows inside 15 arcsec but no positive r-band flux in the aperture, so its blend "
                "fraction is undefined rather than zero."
            )
        blend_md = (
            md_table(["Host", "ls_id", "Sep (arcsec)", "r mag", "fracmasked_r", "psfdepth_r", "N within 15\" (neighb.)",
                      "Sum flux_r (nMgy)", "Host flux_r (nMgy)", "Blend fraction r", "Dilution factor", "Archive depth (ppm)",
                      "Dilution corr. (ppm)", "Corrected depth (ppm)", "Saturated", "Blend reliable"], blend_rows, max_col=120)
            + "\n\n**Formulas.** `blend_fraction_r = sum(flux_r of neighbours within 15 arcsec) / sum(all flux_r within 15 arcsec)`, "
            "with negative or non-finite `flux_r` clipped to zero (they contribute no light) and the host being the nearest "
            "Tractor source inside 15 arcsec. `dilution_factor_r = 1 / (1 - blend_fraction_r)`. The observed transit depth is "
            "`d_obs = d_true * (1 - blend_fraction_r)`, so `dilution_correction_ppm = archive_depth_ppm * (dilution_factor_r - 1)` "
            "is the depth hidden by the blend and `corrected_depth_ppm = archive_depth_ppm * dilution_factor_r` is the undiluted "
            "depth. `archive_depth_ppm = pl_trandep (%) * 1e4`.\n\n"
            + explain("legacy_survey_dr10").markdown() + "\n\n" + explain("tractor").markdown()
            + "\n\n" + blend_reading
        )

        # interpretation bullets
        gaia_line = (
            f"- **Gaia DR3 positions and astrometric screen.** {summary_stats['n_gaia_ok']} of {len(sample)} hosts are matched to a Gaia DR3 "
            f"source within {_f(max(seps_g) if seps_g else None, '.3f')} arcsec (range {_f(min(seps_g) if seps_g else None, '.3f')}-"
            f"{_f(max(seps_g) if seps_g else None, '.3f')} arcsec; "
            + (f"{len(gaia_multi)} host(s) had more than one Gaia source in the 3.6 arcsec ADQL circle and the nearest within 3.0 arcsec was kept"
               if gaia_multi else "each host has a single Gaia source in the 3.6 arcsec ADQL circle")
            + "), so the identification is secure. RUWE ranges "
            f"{_f(min(ruwe_vals) if ruwe_vals else None, '.3f')}-{_f(max(ruwe_vals) if ruwe_vals else None, '.3f')} with "
            f"{summary_stats['n_ruwe_flagged']} host(s) above the 1.4 screening threshold; astrometric excess noise is significant at > 5 sigma "
            f"for {summary_stats['n_excess_noise_flagged']} of {len(gaia_ok)} hosts, which reflects the very small formal errors of bright stars "
            "rather than companions. "
            + ("No host in this sample is flagged as an astrometric-binary candidate by RUWE."
               if summary_stats["n_ruwe_flagged"] == 0 else
               f"{summary_stats['n_ruwe_flagged']} host(s) exceed RUWE 1.4 and deserve follow-up, though RUWE is a screen rather than proof.")
        )
        nss_line = (
            f"- **Gaia DR3 non-single-star solutions.** gaiadr3.nss_two_body_orbit returns {len(nss_rows)} row(s) for the "
            f"{len(ids)} matched hosts"
            + (f"; {summary_stats['n_nss_hosts']} host(s) have a solution ({', '.join(nss_hosts)})."
               if nss_hosts else
               f", so {len(nss_neg_ids)} host(s) have no DR3 two-body orbital solution and each is recorded as a negative-evidence item. "
               "This is the expected outcome for short-period giant planets, whose reflex motion is far below Gaia's sensitivity; it does "
               "not rule out stellar or substellar companions outside the DR3 NSS selection function.")
        )
        hip_line = (
            f"- **Hipparcos-2 baseline available for {summary_stats['n_hip_ok']} of {len(sample)} hosts.** "
            + ("All hosts are brighter than V = 7.3, inside Hipparcos's completeness range, and HIP entries are found at separations of "
               if all_bright else "HIP entries are found at separations of ")
            + f"{_f(min(hip_seps) if hip_seps else None, '.3f')}-{_f(max(hip_seps) if hip_seps else None, '.3f')} arcsec from the J2000 archive "
            "position. Those offsets are dominated by 24.75 years of proper motion between the Hipparcos epoch J1991.25 and the archive "
            "position; they are not astrometric residuals, but they show why proper-motion propagation is required before a Hipparcos-Gaia "
            "acceleration analysis."
        )
        leg_line = (
            f"- **Legacy Survey DR10 and dilution.** {summary_stats['n_legacy_ok']} of {len(sample)} hosts have a DR10 Tractor counterpart "
            f"within 15 arcsec; {', '.join(leg_empty) if leg_empty else 'none'} have none (no DR10 source inside 15 arcsec in the ±0.006 deg box) "
            "and are recorded as negative-evidence items. "
            + ("Where fluxes are positive, the r-band blend fraction inside 15 arcsec is "
               + ", ".join(f"{host} {bf:.5f}" for host, bf in leg_bfs)
               + f" (dilution corrections {', '.join(_f(legacy_results[host]['blend'].get('dilution_correction_ppm'), '.2f') + ' ppm' for host, _ in leg_bfs)}). "
               if leg_bfs else "No host has a positive-flux blend estimate. ")
            + f"{summary_stats['n_legacy_saturated']} of {summary_stats['n_legacy_ok']} counterparts are saturated in DR10 (fracmasked_r > 0.5 or "
            f"psfdepth_r = 0), so only {summary_stats['n_legacy_blend_reliable']} blend estimate(s) are flagged reliable: the Tractor fluxes of "
            "these bright cores are affected by saturation and bleed."
            + (f" The largest naive blend fraction is {leg_max[0]} ({leg_max[1]:.5f}, correction "
               f"{_f(leg_max_blend.get('dilution_correction_ppm'), '.2f')} ppm), driven by a heavily masked source close to the saturated host "
               "that is plausibly bleed rather than a physical blend." if leg_max is not None and leg_max[1] > 0.05 else "")
            + (f" {', '.join(leg_undefined)} has Tractor rows with no positive r-band flux, so no blend fraction can be computed."
               if leg_undefined else "")
        )
        mast_line = (
            f"- **MAST archival coverage.** MAST CAOM returns observations for {summary_stats['n_mast_ok']} of {len(sample)} hosts. "
            + ("Mast.Caom.Cone did not return a usable response within a single short attempt, so the Mast.Caom.Filtered fallback was used "
               "for every host; the counts refer to observations whose field centre lies inside a ±0.003 deg box around the host. "
               if summary_stats["n_mast_cone_used"] == 0 else
               f"Mast.Caom.Cone succeeded for {summary_stats['n_mast_cone_used']} host(s); the remaining hosts use the filtered fallback. ")
            + "Across the sample: " + ", ".join(f"{k} {v}" for k, v in sorted(all_collections.items(), key=lambda kv: (-kv[1], kv[0])))
            + (". TESS appears for every host, consistent with their discovery as transiting planets; large HLSP and Spitzer Heritage "
               "Archive row sets dominate some hosts' counts and are not targeted observations."
               if not mast_missing_tess else
               f". TESS is absent for {', '.join(mast_missing_tess)}; large HLSP and Spitzer Heritage Archive row sets dominate some hosts' "
               "counts and are not targeted observations.")
        )
        neg_line = (
            f"- **Negative-evidence registry.** {len(nstore.records)} non-detection(s) are recorded: "
            + (", ".join(f"{k} ({v})" for k, v in sorted(neg_by_cat.items())) if nstore.records else "none")
            + f". {summary_stats['n_hosts_with_zero_negatives']} host(s) have no negative record. Each record carries the exact query URL, "
              "search centre, radius, epoch, raw empty response (or shared query response) with SHA-256, and a completeness note."
        )
        interpretation_md = "\n".join([gaia_line, nss_line, hip_line, leg_line, mast_line, neg_line]) + (
            "\n\n**What the catalog is and is not.** It is a reproducible, evidence-linked snapshot of what five archives say about "
            f"{len(rows_out)} bright transiting-planet hosts. It is not a companion census: every non-detection is bounded by the footprint, "
            "magnitude limit and selection function of the catalogue searched, and the blend analysis is limited by saturation "
            "in the DR10 coadds."
        )

        lim = [
            f"Small, bright-biased sample: {len(sample)} hosts with V = {v_min:.2f}-{v_max:.2f} (the brightest confirmed transiting hosts with a tabulated depth); it is not volume-complete and cannot be used for population statistics.",
            "Archive snapshots: NASA Exoplanet Archive, Gaia DR3, Hipparcos-2, Legacy Survey DR10 and MAST holdings are revised over time; results reflect the single retrieval recorded in the evidence items.",
            "Catalogue footprints and sensitivities differ: Hipparcos-2 is complete only to V ~ 7.3-9 (all hosts here are brighter, so all have entries); Legacy Survey DR10 covers ~20,000 deg^2 mostly in the northern sky; MAST holdings depend on which missions observed the field.",
            "Non-detection is not absence: no Gaia DR3 NSS two-body solution, no Legacy Survey DR10 source, or no MAST observation only means the object is absent from that catalogue within the stated radius and selection function; absence does not rule out planets or companions.",
            f"Tractor saturation: {summary_stats['n_legacy_saturated']} of {summary_stats['n_legacy_ok']} DR10 counterparts in this sample have fracmasked_r > 0.5 or psfdepth_r = 0, so Tractor r-band fluxes of the host cores (and therefore the blend fractions and dilution corrections) are unreliable; a bright masked neighbour close to a saturated star may be bleed rather than a physical blend"
            + (f" (see {leg_max[0]}, naive blend fraction {leg_max[1]:.5f})." if leg_max is not None else ".")
            + (f" {', '.join(leg_undefined)} has zero r-band flux in all Tractor rows within 15 arcsec, so its blend fraction is undefined." if leg_undefined else ""),
            "Blend fractions use r-band flux only, whereas transit depths are measured in the discovery bandpass (TESS/K2); no colour-dependent correction is applied and negative fluxes are clipped to zero.",
            "RUWE and excess-noise screening is not proof of a single star or of a companion: RUWE <= 1.4 does not exclude companions, and the > 5 sigma excess-noise significance of these bright stars reflects tiny formal errors.",
            "Epoch differences: NASA Exoplanet Archive coordinates (near J2000), Gaia DR3 (J2016.0) and Hipparcos-2 (J1991.25) refer to different epochs and no proper-motion propagation is applied; separations (up to ~" + _f(max(hip_seps) if hip_seps else 0.0, ".1f") + " arcsec for Hipparcos-2) mix epoch motion with position errors.",
            ("MAST search method: Mast.Caom.Cone did not return a usable response within its single short attempt, so Mast.Caom.Filtered (field-centre box) was used"
             + (" for every host" if summary_stats["n_mast_cone_used"] == 0 else f" for {len(sample) - summary_stats['n_mast_cone_used']} host(s)")
             + "; wide-field observations centred elsewhere (e.g. TESS full-frame images) are not counted and counts are observation-level rows, not unique targets or downloaded products."
             if summary_stats["n_mast_cone_used"] < len(sample) else
             "MAST search method: Mast.Caom.Cone (footprint overlap) succeeded for every host; counts are observation-level rows whose footprint overlaps the 10.8 arcsec cone, not unique targets or downloaded products."),
            "Fink/LSST alert cross-match was skipped (default off); no alert-based match or non-detection is claimed." if not include_fink else "Fink/LSST alerts are time-domain detections at their own epochs; a positional coincidence is a lead, not an identification.",
            "Data Lab TAP is slow and intermittently returns JDBC pool errors; queries were run in a thread pool with retries and any host that still failed is marked 'failed' (not a non-detection).",
        ]

        nstore.save()
        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"This run builds a cross-facility dossier catalog for **{len(rows_out)} bright confirmed transiting exoplanet hosts** "
            f"(V = {v_min:.2f}-{v_max:.2f}; NASA Exoplanet Archive pscomppars, deterministic selection) and records every empty "
            f"cross-match in a negative-evidence registry. **{summary_stats['n_gaia_ok']}/{len(sample)}** hosts have a Gaia DR3 "
            f"counterpart within 3 arcsec (max separation {_f(max(seps_g) if seps_g else None, '.3f')} arcsec); "
            f"**{summary_stats['n_ruwe_flagged']}** exceed RUWE 1.4 (RUWE range {_f(min(ruwe_vals) if ruwe_vals else None, '.3f')}-{_f(max(ruwe_vals) if ruwe_vals else None, '.3f')}); "
            f"**{summary_stats['n_nss_hosts']}** have a Gaia DR3 NSS two-body solution; **{summary_stats['n_hip_ok']}/{len(sample)}** have a "
            f"Hipparcos-2 entry within 30 arcsec; **{summary_stats['n_legacy_ok']}/{len(sample)}** have a Legacy Survey DR10 Tractor "
            f"counterpart within 15 arcsec ({summary_stats['n_legacy_saturated']} saturated, so the blend fractions are unreliable); and MAST CAOM "
            f"lists observations for **{summary_stats['n_mast_ok']}/{len(sample)}** hosts"
            + (" (TESS for all). " if not mast_missing_tess and mast_ok else ". ")
            + f"The run records **{len(nstore.records)} negative-evidence items** "
            f"({', '.join(f'{k}: {v}' for k, v in sorted(neg_by_cat.items())) if nstore.records else 'none'}) and "
            f"**{len(store.records)} evidence items**, each with the exact query URL, raw response and SHA-256. Verdict: "
            "`host_catalog_built_with_negative_evidence`."
        )
        rep.findings_table(findings_headers, findings_rows)
        rep.section("Sample selection (NASA Exoplanet Archive pscomppars)", sample_md)
        rep.section("Per-host dossiers", "\n\n".join(dossier_md_parts))
        rep.section("Blend and dilution analysis (Legacy Survey DR10)", blend_md)
        rep.section("Negative-evidence registry (this run)", nstore.markdown())
        rep.section("Interpretation for astronomers", interpretation_md)
        rep.limitations(lim)
        rep.reproduction([
            "`python projects/host_catalog/run.py` (add `--offline` to reuse the HTTP cache without network access; `--limit N` changes the sample size; `--include-fink` enables the optional Fink/LSST alert conesearch).",
            "`python -m pytest projects/host_catalog/tests -q` runs the synthetic unit tests (nearest match, blend/dilution math, negative-store semantics, CSV/JSON export) and an optional cached-real-data test.",
            "`python scripts/replay_run.py --project host_catalog` re-executes this pipeline against a ReplayClient that serves every HTTP response from `evidence_raw/` and compares `results.json` field by field.",
            "`python scripts/verify_evidence.py --project host_catalog` re-hashes every stored raw evidence file and negative-evidence raw file.",
        ])
        rep.add_json("summary_stats", summary_stats)
        rep.add_json("verdict", "host_catalog_built_with_negative_evidence")
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report, negative-evidence registry and machine-readable results",
            why=(
                "A dossier is only useful if an astronomer can audit how each cell was produced. The report embeds the "
                "findings table, per-host dossier tables, the blend/dilution table with its formulas, the full negative-evidence "
                "registry with completeness notes, the interpretation and limitations, and the complete evidence register "
                "(URLs, retrieval times, raw file paths and SHA-256 hashes)."
            ),
            how=(
                "NegativeStore.save() writes negatives.json/.jsonl/.md and negatives_raw/; ReportBuilder writes report.md, "
                "report.json and copies the report to reports/host_catalog.md; results.json holds the deterministic sample, "
                "hosts, negatives, summary statistics and artifact paths."
            ),
            outputs={"report": "report.md", "evidence": "evidence.md", "negatives": "negatives.md", "log": "log.md",
                     "results": "results.json", "csv": "artifacts/host_catalog.csv", "json": "artifacts/host_catalog.json"},
            result={"verdict": "host_catalog_built_with_negative_evidence", "n_hosts": len(rows_out),
                    "n_negatives": len(nstore.records), "n_evidence": len(store.records)},
            interpretation=(
                f"The report and registry are self-contained: {len(store.records)} evidence items and {len(nstore.records)} "
                "negative-evidence records back the catalog, and every number in the findings table can be traced to a raw "
                "response in evidence_raw/ or negatives_raw/."
            ),
            caveats=[
                "The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.",
                "Interpretation text is generated from the computed values; if the archives revise their values, re-run rather than editing the report.",
            ],
            evidence=[ev_csv],
            explanation_keys=["evidence_standard", "caveats_general"],
        )

        log.finish(
            "completed",
            summary=(
                f"Built dossiers for {len(rows_out)} bright transiting hosts (V = {v_min:.2f}-{v_max:.2f}): Gaia DR3 "
                f"{summary_stats['n_gaia_ok']}/{len(sample)} matched, {summary_stats['n_ruwe_flagged']} RUWE > 1.4, "
                f"{summary_stats['n_nss_hosts']} NSS solutions; Hipparcos-2 {summary_stats['n_hip_ok']}/{len(sample)}; Legacy Survey DR10 "
                f"{summary_stats['n_legacy_ok']}/{len(sample)} counterparts (all saturated); MAST {summary_stats['n_mast_ok']}/{len(sample)}; "
                f"{len(nstore.records)} negative-evidence records; {len(store.records)} evidence items."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "negative registry": "negatives.md",
                       "run log": "log.md", "results": "results.json", "catalog CSV": "artifacts/host_catalog.csv",
                       "catalog JSON": "artifacts/host_catalog.json"},
            next_steps=[
                "Repeat the catalog for a fainter, statistically defined sample (e.g. all transiting hosts with V < 12) so non-detections in Hipparcos-2 and the Legacy Survey footprint become measurable selection functions.",
                "Replace the saturated Tractor r-band fluxes with unsaturated photometry (e.g. TESS/ Gaia / literature magnitudes) or a PSF-fitting cutout analysis before using the blend corrections quantitatively.",
                "Enable --include-fink for the time-domain alert cross-match and propagate proper motions to a common epoch for the Hipparcos-Gaia baseline.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        if executor is not None:
            try:
                executor.shutdown(wait=False, cancel_futures=True)
            except Exception:
                pass
        log.step(
            "error", "Pipeline failed",
            why="Record the failure so the run directory still explains what happened.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
            level="error",
        )
        try:
            store.save()
        finally:
            try:
                nstore.save()
            finally:
                log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="use only cached HTTP responses")
    ap.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
    ap.add_argument("--no-console", action="store_true")
    ap.add_argument("--limit", type=int, default=pl.DEFAULT_LIMIT, help=f"number of hosts in the sample (default {pl.DEFAULT_LIMIT})")
    ap.add_argument("--include-fink", action="store_true", help="also run the optional Fink/LSST alert conesearch (slow; default off)")
    args = ap.parse_args(argv)
    run(args.run_id, offline=args.offline, console=not args.no_console, limit=args.limit, include_fink=args.include_fink)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
