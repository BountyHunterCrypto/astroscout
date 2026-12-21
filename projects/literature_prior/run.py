#!/usr/bin/env python
"""Literature-prior check ("is this object already known?") with sentence-level grounding.

For each named object the pipeline searches arXiv, OpenAlex and Crossref for prior
work, records every query and raw response as evidence, deduplicates the hits
across sources, flags which works actually mention the object name (or an alias)
in the title or abstract, and builds a deterministic *grounded digest* in which
every sentence restates retrieved fields and carries a ``[W#]`` citation marker
mapped to a references table (or an explicit source status).  Catalogue prior
checks (NASA Exoplanet Archive, JPL SBDB, MPC) run alongside.  Zero-result
searches are recorded in the negative-evidence registry, and a non-existent
control name ("AstroScout-99999 b") validates the not-found path.

Usage:
    python projects/literature_prior/run.py [--offline] [--run-id RUNID] [--no-console]
        [--objects "WASP-39 b,pi Men c,(433) Eros"] [--max-results 10]
        [--control-name "AstroScout-99999 b"]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, NegativeStore, ReportBuilder, RunLogger, explain, md_table, new_run_dir,
    new_run_id, slugify, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "literature_prior"
TITLE = "Literature-prior check — is this object already known? (grounded digest)"
DEFAULT_OBJECTS = "WASP-39 b,pi Men c,(433) Eros"
DEFAULT_CONTROL = "AstroScout-99999 b"
DEFAULT_MAX_RESULTS = 10

#: fixed epoch/date label stored in negative records so that runs are comparable
SEARCH_DATE = "2026-12-21"

ARXIV_API = "https://export.arxiv.org/api/query"
OPENALEX_API = "https://api.openalex.org/works"
CROSSREF_API = "https://api.crossref.org/works"
OPENALEX_SELECT = "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"
CROSSREF_SELECT = "DOI,title,author,issued,container-title,type"

ARXIV_SLEEP_S = 3.0           # arXiv API asks for ~3 s between requests
OPENALEX_RETRY_WAITS = (5.0, 15.0)  # backoff for HTTP 429
CROSSREF_RETRY_WAITS = (3.0,)       # at most one polite retry


# =========================================================================== small helpers
def _clip(text: Any, n: int = 300) -> str:
    s = " ".join(str(text if text is not None else "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def _sleep_if_live(client: Any, seconds: float) -> None:
    """Sleep between polite API calls only when talking to the network (not offline/replay)."""
    if seconds > 0 and not getattr(client, "offline", False):
        time.sleep(seconds)


def _fmt(v: Any, sig: int = 5) -> str:
    if v is None:
        return "n/a"
    if isinstance(v, float):
        return f"{v:.{sig}g}"
    return str(v)


def _ev_link(rec: Any) -> str:
    return f"[{rec.id}]({rec.query_url or rec.source_url})"


# =========================================================================== arXiv
def _search_arxiv(client: Any, store: EvidenceStore, name: str, *, max_results: int, tags: list[str],
                  arxiv_state: dict[str, int]) -> dict[str, Any]:
    """Exact arXiv phrase query plus (if fewer than 3 entries) a broader fallback query.

    Every call is spaced by >= 3 s and recorded as evidence (raw Atom XML).
    """
    exact_q = f'all:"{name}"'
    fb = pl.fallback_query_name(name)

    def run_query(q: str, kind: str) -> dict[str, Any]:
        params = {"search_query": q, "start": 0, "max_results": int(max_results), "sortBy": "relevance"}
        if arxiv_state.get("calls", 0) > 0:
            _sleep_if_live(client, ARXIV_SLEEP_S)
        arxiv_state["calls"] = arxiv_state.get("calls", 0) + 1
        resp = None
        err: str | None = None
        try:
            resp = client.get(ARXIV_API, params=params, timeout=90, retries=2)
        except Exception as exc:  # noqa: BLE001 - recorded as evidence, run continues
            err = f"{type(exc).__name__}: {_clip(exc, 200)}"
        if resp is None:
            ev = store.add(
                f"arXiv {kind} query {q} failed before an HTTP response was received ({err}).",
                "arxiv",
                raw_bytes=json.dumps({"query": params, "error": err}, ensure_ascii=False).encode("utf-8"),
                raw_name="arxiv_error.json", query=params, excerpt=err,
                interpretation="No response was received, so this query contributes no entries; the failure is kept as evidence.",
                caveats="Network failure; the source status for this object is recorded as error/unavailable, not as zero results.",
                tags=list(tags) + ["arxiv", kind, "error"],
            )
            return {"search_query": q, "kind": kind, "params": params, "returned": 0, "http_status": None,
                    "status": "error", "error": err, "evidence": ev.id, "entries": [], "resp": None, "ev": ev}
        entries: list[dict[str, Any]] = []
        if resp.ok:
            try:
                entries = pl.parse_arxiv_atom(resp.content)
                status = "ok" if entries else "empty"
            except Exception as exc:  # noqa: BLE001
                entries = []
                status = "error"
                err = f"Atom XML parse error: {_clip(exc, 160)}"
        else:
            status = "rate_limited" if resp.status_code == 429 else "error"
            err = f"HTTP {resp.status_code}"
        titles = "; ".join(_clip(e.get("title"), 90) for e in entries[:3])
        if entries:
            claim = (f"arXiv {kind} query {q} (max_results={max_results}, sortBy=relevance) returned {len(entries)} "
                     f"entr{'y' if len(entries) == 1 else 'ies'}; top titles: {titles}.")
        else:
            claim = (f"arXiv {kind} query {q} (max_results={max_results}, sortBy=relevance) returned 0 entries "
                     f"(HTTP {resp.status_code}, status {status}).")
        ev = store.add(
            claim, "arxiv", response=resp, query=params, excerpt=_clip(resp.text, 600),
            interpretation=(
                f"This raw Atom XML feed is the complete response to the arXiv query {q}; it is the sole basis for the "
                f"arXiv counts, titles, abstracts/summaries, authors and identifiers attributed to arXiv for '{name}'."
            ),
            caveats=(
                "arXiv `all:` phrase search covers title, abstract, authors and comments metadata, not the full text of the PDFs, "
                "and arXiv is not the complete literature. Entries are relevance-sorted by arXiv, not by this pipeline."
                + (f" Error: {err}" if err else "")
            ),
            tags=list(tags) + ["arxiv", kind] + (["zero-result"] if status == "empty" else []),
            links=[f"https://arxiv.org/search/?query={name.replace(' ', '+')}&searchtype=all"],
        )
        return {"search_query": q, "kind": kind, "params": params, "returned": len(entries), "http_status": resp.status_code,
                "status": status, "error": err, "evidence": ev.id, "entries": entries, "resp": resp, "ev": ev}

    q1 = run_query(exact_q, "exact")
    calls = [q1]
    if q1["status"] in ("ok", "empty") and len(q1["entries"]) < 3 and fb and fb.lower() != name.lower():
        calls.append(run_query(f'all:"{fb}"', "fallback"))

    entries_by_id: dict[str, dict[str, Any]] = {}
    for c in calls:
        for e in c["entries"]:
            key = e.get("arxiv_id") or e.get("id") or e.get("title")
            entries_by_id.setdefault(key, e)

    statuses = [c["status"] for c in calls]
    if entries_by_id:
        status = "ok"
    elif all(s == "empty" for s in statuses):
        status = "empty"
    elif any(s == "rate_limited" for s in statuses):
        status = "rate_limited"
    else:
        status = "error"
    last = calls[-1]
    first = calls[0]
    queries = [{"search_query": c["search_query"], "kind": c["kind"], "returned": c["returned"], "status": c["status"],
                "http_status": c["http_status"], "error": c["error"], "evidence": c["evidence"]} for c in calls]
    error = None
    if status in ("error", "rate_limited"):
        error = next((c["error"] for c in calls if c["status"] in ("error", "rate_limited") and c["error"]), None)
    return {
        "source": "arxiv", "status": status, "returned": len(entries_by_id), "entries": list(entries_by_id.values()),
        "queries": queries, "attempts": len(calls), "http_status": last["http_status"], "error": error,
        "last_resp": last["resp"], "last_query": last["params"],
        "empty_resp": first["resp"], "empty_query": first["params"],
        "evidence_ids": [c["evidence"] for c in calls], "evidence_records": [c["ev"] for c in calls],
    }


# =========================================================================== OpenAlex
def _search_openalex(client: Any, store: EvidenceStore, name: str, *, max_results: int, tags: list[str]) -> dict[str, Any]:
    """OpenAlex works search with HTTP 429 retries (waits 5 s, 15 s); every attempt is evidence."""
    params = {"search": name, "per-page": int(max_results), "select": OPENALEX_SELECT}
    attempts: list[dict[str, Any]] = []
    ev_records: list[Any] = []
    final: dict[str, Any] | None = None
    for i in range(len(OPENALEX_RETRY_WAITS) + 1):
        attempt_no = i + 1
        resp = None
        err: str | None = None
        try:
            resp = client.get(OPENALEX_API, params=params, timeout=90, retries=0)
        except Exception as exc:  # noqa: BLE001
            err = f"{type(exc).__name__}: {_clip(exc, 200)}"
        if resp is None:
            ev = store.add(
                f"OpenAlex search '{name}' attempt {attempt_no}/3 failed before an HTTP response was received ({err}).",
                "openalex", raw_bytes=json.dumps({"query": params, "error": err}, ensure_ascii=False).encode("utf-8"),
                raw_name="openalex_error.json", query=params, excerpt=err,
                interpretation="No response was received, so this attempt contributes no works; the failure is kept as evidence.",
                caveats="Network failure; recorded as a caveat, not as zero results.",
                tags=list(tags) + ["openalex", "error"],
            )
            attempts.append({"attempt": attempt_no, "http_status": None, "status": "error", "returned": 0, "evidence": ev.id})
            ev_records.append(ev)
            final = {"resp": None, "err": err, "works": [], "status": "error", "http_status": None}
            break
        works: list[dict[str, Any]] = []
        parse_err: str | None = None
        if resp.ok:
            try:
                works = pl.parse_openalex_works(resp.json())
            except Exception as exc:  # noqa: BLE001
                parse_err = f"JSON parse error: {_clip(exc, 160)}"
        if resp.ok:
            status_i = "error" if parse_err else ("ok" if works else "empty")
        else:
            status_i = "rate_limited" if resp.status_code == 429 else "error"
        will_retry = resp.status_code == 429 and i < len(OPENALEX_RETRY_WAITS)
        if resp.ok and not parse_err:
            top = "; ".join(_clip(w.get("title"), 90) for w in works[:3])
            claim = (f"OpenAlex search '{name}' (per-page={max_results}) attempt {attempt_no}/3 returned {len(works)} works"
                     + (f"; top titles: {top}." if works else " (zero results)."))
        elif resp.status_code == 429:
            claim = (f"OpenAlex search '{name}' (per-page={max_results}) attempt {attempt_no}/3 returned HTTP 429 (rate limited)"
                     + ("; will retry after backoff." if will_retry else "; retries exhausted, recorded as a caveat."))
        else:
            claim = (f"OpenAlex search '{name}' (per-page={max_results}) attempt {attempt_no}/3 returned HTTP {resp.status_code} "
                     f"(status {status_i}).")
        caveats = (
            "OpenAlex `search` covers title, abstract and full-text indices: a hit may mention the object only in the full text, "
            "which this check does not see, and ambiguous names can return unrelated works. Abstracts are reconstructed from "
            "abstract_inverted_index and are absent for some works. Without an API key the shared free daily budget can return "
            "HTTP 429 (waits of 5 s and 15 s are tried before giving up)."
            + (f" Error: {parse_err}" if parse_err else "")
        )
        ev = store.add(
            claim, "openalex", response=resp, query=params, excerpt=_clip(resp.text, 600),
            interpretation=(
                "This raw OpenAlex JSON is the complete response to the works search for the exact string; it is the sole basis "
                f"for the OpenAlex counts, titles, reconstructed abstracts, authors, years and DOIs attributed to OpenAlex for '{name}'."
            ),
            caveats=caveats,
            tags=list(tags) + ["openalex"]
            + (["zero-result"] if status_i == "empty" else [])
            + (["rate-limited"] if resp.status_code == 429 else []),
            links=[f"https://openalex.org/works?search={name.replace(' ', '%20')}"],
        )
        attempts.append({"attempt": attempt_no, "http_status": resp.status_code, "status": status_i,
                         "returned": len(works), "evidence": ev.id})
        ev_records.append(ev)
        final = {"resp": resp, "err": parse_err, "works": works, "status": status_i, "http_status": resp.status_code}
        if will_retry:
            _sleep_if_live(client, OPENALEX_RETRY_WAITS[i])
            continue
        break
    assert final is not None
    status = final["status"]
    error = final["err"]
    if error is None and status in ("rate_limited", "error") and final["http_status"] not in (None, 200):
        error = f"HTTP {final['http_status']}"
    return {
        "source": "openalex", "status": status, "returned": len(final["works"]), "entries": final["works"],
        "attempts": len(attempts), "attempt_log": attempts, "http_status": final["http_status"], "error": error,
        "resp": final["resp"], "query": params, "evidence_ids": [a["evidence"] for a in attempts],
        "evidence_records": ev_records,
    }


# =========================================================================== Crossref
def _search_crossref(client: Any, store: EvidenceStore, name: str, *, max_results: int, tags: list[str]) -> dict[str, Any]:
    """Crossref bibliographic query with at most one polite retry on HTTP 429; every attempt is evidence."""
    params = {"query.bibliographic": name, "rows": int(max_results), "select": CROSSREF_SELECT}
    attempts: list[dict[str, Any]] = []
    ev_records: list[Any] = []
    final: dict[str, Any] | None = None
    for i in range(len(CROSSREF_RETRY_WAITS) + 1):
        attempt_no = i + 1
        resp = None
        err: str | None = None
        try:
            resp = client.get(CROSSREF_API, params=params, timeout=90, retries=0)
        except Exception as exc:  # noqa: BLE001
            err = f"{type(exc).__name__}: {_clip(exc, 200)}"
        if resp is None:
            ev = store.add(
                f"Crossref query.bibliographic '{name}' attempt {attempt_no}/2 failed before an HTTP response was received ({err}).",
                "crossref", raw_bytes=json.dumps({"query": params, "error": err}, ensure_ascii=False).encode("utf-8"),
                raw_name="crossref_error.json", query=params, excerpt=err,
                interpretation="No response was received, so this attempt contributes no works; the failure is kept as evidence.",
                caveats="Network failure; recorded as a caveat, not as zero results.",
                tags=list(tags) + ["crossref", "error"],
            )
            attempts.append({"attempt": attempt_no, "http_status": None, "status": "error", "returned": 0, "evidence": ev.id})
            ev_records.append(ev)
            final = {"resp": None, "err": err, "works": [], "status": "error", "http_status": None}
            break
        works: list[dict[str, Any]] = []
        parse_err: str | None = None
        if resp.ok:
            try:
                works = pl.parse_crossref_works(resp.json())
            except Exception as exc:  # noqa: BLE001
                parse_err = f"JSON parse error: {_clip(exc, 160)}"
        if resp.ok:
            status_i = "error" if parse_err else ("ok" if works else "empty")
        else:
            status_i = "rate_limited" if resp.status_code == 429 else "error"
        will_retry = resp.status_code == 429 and i < len(CROSSREF_RETRY_WAITS)
        if resp.ok and not parse_err:
            top = "; ".join(_clip(w.get("title"), 90) for w in works[:3])
            claim = (f"Crossref query.bibliographic '{name}' (rows={max_results}) attempt {attempt_no}/2 returned {len(works)} items"
                     + (f"; top titles: {top}." if works else " (zero results)."))
        elif resp.status_code == 429:
            claim = (f"Crossref query.bibliographic '{name}' (rows={max_results}) attempt {attempt_no}/2 returned HTTP 429 (rate limited)"
                     + ("; one polite retry will follow." if will_retry else "; recorded as a caveat, not as negative evidence."))
        else:
            claim = (f"Crossref query.bibliographic '{name}' (rows={max_results}) attempt {attempt_no}/2 returned HTTP "
                     f"{resp.status_code} (status {status_i}).")
        caveats = (
            "Crossref `query.bibliographic` is a fuzzy bibliographic search over DOI metadata, not an exact phrase search: it "
            "returns a ranked list even for strings that occur in no title, so hits must be filtered with the name/alias match "
            "flags. The selected fields exclude abstracts, so Crossref-only works have no abstract. Crossref can return HTTP 429 "
            "from shared IPs; at most one retry is attempted and a 429 is recorded as a caveat, never as zero results."
            + (f" Error: {parse_err}" if parse_err else "")
        )
        ev = store.add(
            claim, "crossref", response=resp, query=params, excerpt=_clip(resp.text, 600),
            interpretation=(
                "This raw Crossref JSON is the complete response to the bibliographic query; it is the sole basis for the Crossref "
                f"counts, titles, authors, years, venues and DOIs attributed to Crossref for '{name}'."
            ),
            caveats=caveats,
            tags=list(tags) + ["crossref"]
            + (["zero-result"] if status_i == "empty" else [])
            + (["rate-limited"] if resp.status_code == 429 else []),
            links=[f"https://api.crossref.org/works?query.bibliographic={name.replace(' ', '+')}"],
        )
        attempts.append({"attempt": attempt_no, "http_status": resp.status_code, "status": status_i,
                         "returned": len(works), "evidence": ev.id})
        ev_records.append(ev)
        final = {"resp": resp, "err": parse_err, "works": works, "status": status_i, "http_status": resp.status_code}
        if will_retry:
            _sleep_if_live(client, CROSSREF_RETRY_WAITS[i])
            continue
        break
    assert final is not None
    status = final["status"]
    error = final["err"]
    if error is None and status in ("rate_limited", "error") and final["http_status"] not in (None, 200):
        error = f"HTTP {final['http_status']}"
    return {
        "source": "crossref", "status": status, "returned": len(final["works"]), "entries": final["works"],
        "attempts": len(attempts), "attempt_log": attempts, "http_status": final["http_status"], "error": error,
        "resp": final["resp"], "query": params, "evidence_ids": [a["evidence"] for a in attempts],
        "evidence_records": ev_records,
    }


# =========================================================================== negative evidence
def _add_zero_result_negative(nstore: NegativeStore, name: str, src: str, res: dict[str, Any], *,
                              neg_tags: list[str], is_control: bool) -> Any:
    """Record one zero-result literature search as negative evidence (never called for errors)."""
    label = pl.SOURCE_LABELS[src]
    if src == "arxiv":
        catalogue = "arXiv (metadata search)"
        params = res.get("empty_query") or res.get("last_query")
        resp = res.get("empty_resp") or res.get("last_resp")
        queries = res.get("queries") or []
        if len(queries) > 1:
            completeness = (
                f"Phrase/metadata search of arXiv titles+abstracts for the exact string '{name}' returned zero entries, and the "
                f"broader fallback query '{queries[1].get('search_query')}' also returned zero entries; this validates the not-found "
                "path but does not prove absence from the full literature (full-text search/ADS not queried)."
            )
        else:
            completeness = (
                f"Phrase/metadata search of arXiv titles+abstracts for the exact string '{name}' returned zero entries; this does "
                "not prove absence from the full literature (full-text search/ADS not queried)."
            )
        caveats = (
            "arXiv metadata search is not exhaustive: name variants, Unicode/LaTeX forms and papers that mention the object only "
            "in the body text are not covered, and the arXiv index changes over time."
        )
        links = [f"https://arxiv.org/search/?query={name.replace(' ', '+')}&searchtype=all"]
    elif src == "openalex":
        catalogue = "OpenAlex (works search)"
        params = res.get("query")
        resp = res.get("resp")
        completeness = (
            f"OpenAlex works search for the exact string '{name}' returned zero works; OpenAlex is broad but not complete, and a "
            "zero here does not prove absence from the full literature (ADS/full-text search not queried)."
        )
        caveats = (
            "OpenAlex coverage and indexing change over time; the shared free daily budget can limit access (HTTP 429 is recorded "
            "as a caveat, not as a negative)."
        )
        links = [f"https://openalex.org/works?search={name.replace(' ', '%20')}"]
    else:
        catalogue = "Crossref (bibliographic query)"
        params = res.get("query")
        resp = res.get("resp")
        completeness = (
            f"Crossref query.bibliographic for '{name}' returned zero items; Crossref indexes DOI metadata only, so a zero here "
            "does not prove absence from the full literature."
        )
        caveats = "Crossref bibliographic search is fuzzy and its coverage is limited to works with registered DOIs."
        links = [f"https://api.crossref.org/works?query.bibliographic={name.replace(' ', '+')}"]
    question = f"No prior work retrieved from {label} for '{name}'" + (" (negative control)" if is_control else "")
    return nstore.add(
        question, catalogue, src, n_results=0, response=resp, query=params,
        search_center=None, search_radius_arcsec=None, epoch_or_date=SEARCH_DATE,
        excerpt=_clip(resp.text, 500) if resp is not None else "",
        completeness_note=completeness,
        interpretation=(
            f"The exact query for '{name}' returned zero results from {label}. Recorded as a non-detection with its exact query URL, "
            "raw empty response and SHA-256 so that 'no prior work retrieved' is auditable rather than an assertion."
        ),
        caveats=caveats,
        tags=list(neg_tags) + ["not-found"],
        links=links,
    )


# =========================================================================== literature check
def _literature_for(client: Any, store: EvidenceStore, nstore: NegativeStore, name: str, *, max_results: int,
                    arxiv_state: dict[str, int], ev_tags: list[str], neg_tags: list[str], slug: str,
                    is_control: bool = False) -> dict[str, Any]:
    """Search arXiv, OpenAlex and Crossref for *name*; dedupe, flag matches, record negatives, build digest."""
    aliases = pl.object_aliases(name)
    results = {
        "arxiv": _search_arxiv(client, store, name, max_results=max_results, tags=ev_tags, arxiv_state=arxiv_state),
        "openalex": _search_openalex(client, store, name, max_results=max_results, tags=ev_tags),
        "crossref": _search_crossref(client, store, name, max_results=max_results, tags=ev_tags),
    }
    records: list[dict[str, Any]] = []
    for s in pl.SOURCE_ORDER:
        records.extend(results[s]["entries"])
    merged = pl.deduplicate_works(records)
    rows = pl.assemble_rows(merged, aliases, object_name=name)
    summary = pl.summarise_rows(rows)

    source_status: dict[str, dict[str, Any]] = {}
    for s in pl.SOURCE_ORDER:
        r = results[s]
        st: dict[str, Any] = {"status": r["status"], "returned": r["returned"], "attempts": r["attempts"],
                              "http_status": r["http_status"], "error": r["error"]}
        if s == "arxiv":
            st["queries"] = [{k: q[k] for k in ("search_query", "kind", "returned", "status", "http_status", "evidence")}
                             for q in r["queries"]]
        source_status[s] = st

    negative_ids: dict[str, str] = {}
    neg_order: list[str] = []
    for s in pl.SOURCE_ORDER:
        if results[s]["status"] == "empty":
            rec = _add_zero_result_negative(nstore, name, s, results[s], neg_tags=neg_tags, is_control=is_control)
            negative_ids[s] = rec.id
            neg_order.append(rec.id)

    digest = pl.build_digest(name, rows, source_status, negative_ids=negative_ids)
    references = pl.build_references(rows)
    counts: dict[str, int] = {s: results[s]["returned"] for s in pl.SOURCE_ORDER}
    counts.update(summary)
    source_details: dict[str, dict[str, Any]] = {}
    for s in pl.SOURCE_ORDER:
        r = results[s]
        d: dict[str, Any] = {"status": r["status"], "returned": r["returned"], "attempts": r["attempts"],
                             "http_status": r["http_status"], "error": r["error"], "evidence_ids": list(r["evidence_ids"])}
        if s == "arxiv":
            d["queries"] = source_status["arxiv"]["queries"]
        else:
            d["attempt_log"] = list(r["attempt_log"])
        source_details[s] = d
    ev_records = [ev for s in pl.SOURCE_ORDER for ev in results[s]["evidence_records"]]
    return {
        "name": name,
        "aliases": aliases,
        "sources_status": {s: results[s]["status"] for s in pl.SOURCE_ORDER},
        "counts": counts,
        "source_details": source_details,
        "source_status": source_status,
        "rows": rows,
        "works": pl.rows_to_json(rows),
        "digest": digest,
        "references": references,
        "negative_ids": neg_order,
        "negative_by_source": negative_ids,
        "evidence_records": ev_records,
        "prior_work_found": summary["matched_any"] > 0,
    }


# =========================================================================== catalogue prior checks
def _catalogue_planet(client: Any, store: EvidenceStore, nstore: NegativeStore, name: str, *, ev_tags: list[str],
                      slug: str) -> dict[str, Any]:
    """NASA Exoplanet Archive pscomppars name/host substring query; zero rows become negative evidence."""
    lower = name.lower().replace("'", "''")
    host = pl.fallback_query_name(name).lower().replace("'", "''")
    adql = ("select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod "
            f"from pscomppars where lower(pl_name) like '%{lower}%' or lower(hostname) like '%{host}%'")
    params = {"query": adql, "format": "json"}
    link = f"https://exoplanetarchive.ipac.caltech.edu/overview/{name.replace(' ', '%20')}"
    resp = None
    err: str | None = None
    try:
        resp = client.get(cm.EXOPLANET_ARCHIVE_TAP, params=params, timeout=120, retries=1)
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {_clip(exc, 200)}"
    rows: list[dict[str, Any]] = []
    status = "error"
    ev = None
    if resp is None:
        ev = store.add(
            f"NASA Exoplanet Archive pscomppars query for '{name}' failed before an HTTP response was received ({err}).",
            "exoplanet_archive", raw_bytes=json.dumps({"query": params, "error": err}, ensure_ascii=False).encode("utf-8"),
            raw_name="nea_error.json", query=params, excerpt=err,
            interpretation="No response was received, so the catalogue prior check is unavailable for this object.",
            caveats="Network failure; recorded as a caveat, not as a non-detection.",
            tags=list(ev_tags) + ["catalogue", "exoplanet_archive", "error"], links=[link],
        )
    else:
        parse_err: str | None = None
        if resp.ok:
            try:
                rows = pl.parse_nea_rows(resp.json())
                status = "ok" if rows else "empty"
            except Exception as exc:  # noqa: BLE001
                parse_err = f"JSON parse error: {_clip(exc, 160)}"
                status = "error"
        else:
            status = "rate_limited" if resp.status_code == 429 else "error"
            err = f"HTTP {resp.status_code}"
        if rows:
            names = "; ".join(str(r.get("pl_name")) for r in rows[:6])
            claim = (f"NASA Exoplanet Archive pscomppars returns {len(rows)} row(s) for the name/host substring query on "
                     f"'{name}': {names}.")
        elif status == "empty":
            claim = (f"NASA Exoplanet Archive pscomppars returns 0 rows for the name/host substring query on '{name}' "
                     "(no matching confirmed planet).")
        else:
            claim = (f"NASA Exoplanet Archive pscomppars query for '{name}' returned HTTP {resp.status_code} "
                     f"(status {status}).")
        ev = store.add(
            claim, "exoplanet_archive", response=resp, query=params, excerpt=_clip(resp.text, 600),
            interpretation=(
                "The NASA Exoplanet Archive `pscomppars` table is the composite catalogue of confirmed exoplanets. A matching row "
                "establishes that the name belongs to a known planet and supplies the host, sky position, period, radius, transit "
                "depth, discovery facility and discovery method; zero rows are recorded as negative evidence."
            ),
            caveats=(
                "`pscomppars` holds one literature-composite row per confirmed planet and changes as new analyses are published. "
                "The query is a case-insensitive substring match on pl_name/hostname, so it can also return other planets in the "
                "same system or similarly named objects (returned names are listed verbatim, with an exact-name flag)."
                + (f" Error: {parse_err}" if parse_err else "")
            ),
            tags=list(ev_tags) + ["catalogue", "exoplanet_archive"]
            + (["zero-result"] if status == "empty" else []) + (["error"] if status == "error" else []),
            links=[link],
        )
    keep = ["pl_name", "hostname", "ra", "dec", "pl_orbper", "pl_rade", "pl_trandep", "disc_facility", "discoverymethod"]
    matches = [{k: r.get(k) for k in keep} for r in rows]
    exact = any(str(m.get("pl_name") or "").strip().lower() == name.strip().lower() for m in matches)
    negative_id = None
    if status == "empty" and resp is not None:
        neg = nstore.add(
            f"No matching planet in NASA Exoplanet Archive pscomppars for '{name}'",
            "NASA Exoplanet Archive pscomppars", "exoplanet_archive", n_results=0, response=resp, query=params,
            search_center=None, search_radius_arcsec=None, epoch_or_date=SEARCH_DATE,
            excerpt=_clip(resp.text, 400),
            completeness_note=(
                "No row in pscomppars matches the planet-name or host-name substring; the object is not listed as a confirmed "
                "planet in the NASA Exoplanet Archive composite table at retrieval time (it could still be an unconfirmed "
                "candidate, a false positive, or a non-planet object)."
            ),
            interpretation=(
                "A zero-row catalogue query is recorded as a non-detection with its exact ADQL, raw JSON response and SHA-256; "
                "it supports 'not a known confirmed planet', not 'does not exist'."
            ),
            caveats="pscomppars contains confirmed planets only; candidates live in other tables (TOI, KOI) that are not queried here.",
            tags=["zero-result", "not-found", "catalogue", "exoplanet_archive"], links=[link],
        )
        negative_id = neg.id
    return {
        "exoplanet_archive": {
            "queried": True, "status": status, "n_rows": len(matches), "exact_name_match": exact,
            "matches": matches, "evidence": ev.id if ev is not None else None, "negative_id": negative_id,
            "link": link, "adql": adql, "error": err,
        },
        "evidence_records": [ev] if ev is not None else [],
    }


def _catalogue_asteroid(client: Any, store: EvidenceStore, nstore: NegativeStore, name: str, designation: str, *,
                        ev_tags: list[str], slug: str) -> dict[str, Any]:
    """JPL SBDB lookup + MPC observation summary for an asteroid-like object."""
    ev_records: list[Any] = []
    # ---- JPL SBDB
    sbdb_link = f"https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr={designation}"
    sbdb_params = {"sstr": designation, "phys-par": 1, "ca-data": 1}
    sbdb: dict[str, Any] = {"queried": True, "designation": designation, "status": "error", "link": sbdb_link}
    try:
        payload, resp = cm.sbdb_lookup(client, designation)
        obj = pl.parse_sbdb(payload)
        h_txt = f"{obj['H']} {obj['H_units'] or ''}".strip() if obj.get("H") is not None else "n/a"
        d_txt = f"{obj['diameter']} {obj['diameter_units'] or ''}".strip() if obj.get("diameter") is not None else "n/a"
        ev = store.add(
            f"JPL SBDB lookup for designation '{designation}' returns object '{obj.get('fullname')}' "
            f"(orbit class {obj.get('orbit_class')} [{obj.get('orbit_class_code')}], NEO={obj.get('neo')}, PHA={obj.get('pha')}, "
            f"H = {h_txt}, diameter = {d_txt}).",
            "jpl_sbdb", response=resp, query=sbdb_params, excerpt=json.dumps(to_jsonable(obj), ensure_ascii=False),
            interpretation=(
                "The JPL Small-Body Database is an authoritative catalogue of Solar System objects: a successful lookup confirms "
                "that the designation belongs to a known asteroid and supplies its orbit class, absolute magnitude H and diameter. "
                "This is a catalogue prior, not a literature prior."
            ),
            caveats=(
                "SBDB physical parameters are compiled from the literature and may be absent or model-dependent (diameter, H); "
                "the lookup confirms prior identification of the object, not what has been published about it."
            ),
            tags=list(ev_tags) + ["catalogue", "jpl_sbdb", "asteroid"], links=[sbdb_link],
        )
        ev_records.append(ev)
        sbdb.update({"status": "ok", "object": obj, "evidence": ev.id, "error": None})
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {_clip(exc, 240)}"
        ev = store.add(
            f"JPL SBDB lookup for designation '{designation}' failed: {err}",
            "jpl_sbdb", raw_bytes=json.dumps({"sstr": designation, "error": err}, ensure_ascii=False).encode("utf-8"),
            raw_name="sbdb_error.json", query=sbdb_params, excerpt=_clip(err, 500),
            interpretation="The SBDB lookup did not return a usable object record, so no catalogue prior can be stated from SBDB.",
            caveats="Failure or unknown designation; recorded as a caveat, not as a non-detection.",
            tags=list(ev_tags) + ["catalogue", "jpl_sbdb", "asteroid", "error"], links=[sbdb_link],
        )
        ev_records.append(ev)
        sbdb.update({"status": "error", "object": None, "evidence": ev.id, "error": err})

    # ---- Minor Planet Center
    mpc_link = f"https://www.minorplanetcenter.net/db_search/show_object?object_id={designation}"
    mpc_params = {"desigs": [designation], "output_format": ["OBS80"]}
    mpc: dict[str, Any] = {"queried": True, "designation": designation, "status": "error", "link": mpc_link,
                           "negative_id": None}
    try:
        lines, resp = cm.mpc_get_obs(client, designation)
        summary = pl.parse_mpc_obs80(lines)
        n_obs = summary["n_observations"]
        if n_obs > 0:
            claim = (
                f"MPC get-obs returns {n_obs} OBS80 astrometric observations for designation '{designation}', spanning "
                f"{summary['earliest_date']} to {summary['latest_date']} ({summary['n_observatory_codes']} observatory codes; "
                "observation lines not reproduced here)."
            )
            status = "ok"
        else:
            claim = f"MPC get-obs returns 0 OBS80 astrometric observations for designation '{designation}'."
            status = "empty"
        ev = store.add(
            claim, "mpc", response=resp, query=mpc_params, excerpt=json.dumps(summary, ensure_ascii=False),
            interpretation=(
                "The Minor Planet Center's get-obs archive is the authoritative record of astrometric observations of Solar "
                "System objects. A non-empty record confirms the designation belongs to a known, observed object; only the "
                "count, date span and number of observatory codes are reported (never the full list of observation lines)."
            ),
            caveats=(
                "MPC observations come from many stations with heterogeneous astrometric quality; the count and date span confirm "
                "prior identification but say nothing about orbit quality or physical properties. The raw response (OBS80 lines "
                "for every observation) is large and is stored byte-exact as evidence."
            ),
            tags=list(ev_tags) + ["catalogue", "mpc", "asteroid"] + (["zero-result"] if status == "empty" else []),
            links=[mpc_link],
        )
        ev_records.append(ev)
        mpc.update({"status": status, "summary": summary, "evidence": ev.id, "error": None})
        if status == "empty":
            neg = nstore.add(
                f"No MPC observations retrieved for designation '{designation}'",
                "Minor Planet Center get-obs (OBS80)", "mpc", n_results=0, response=resp, query=mpc_params,
                search_center=None, search_radius_arcsec=None, epoch_or_date=SEARCH_DATE,
                excerpt=_clip(resp.text, 400),
                completeness_note=(
                    "MPC get-obs returned zero OBS80 observation lines for the designation; the object has no archived "
                    "observations under that designation in the MPC database at retrieval time."
                ),
                interpretation="Recorded as a non-detection with its exact query and raw response.",
                caveats="A different designation format (number vs provisional designation) may be required for some objects.",
                tags=["zero-result", "not-found", "catalogue", "mpc"], links=[mpc_link],
            )
            mpc["negative_id"] = neg.id
    except Exception as exc:  # noqa: BLE001
        err = f"{type(exc).__name__}: {_clip(exc, 240)}"
        ev = store.add(
            f"MPC get-obs for designation '{designation}' failed: {err}",
            "mpc", raw_bytes=json.dumps({"query": mpc_params, "error": err}, ensure_ascii=False).encode("utf-8"),
            raw_name="mpc_error.json", query=mpc_params, excerpt=_clip(err, 500),
            interpretation="The MPC get-obs request did not return a usable observation list.",
            caveats="Failure; recorded as a caveat, not as a non-detection.",
            tags=list(ev_tags) + ["catalogue", "mpc", "asteroid", "error"], links=[mpc_link],
        )
        ev_records.append(ev)
        mpc.update({"status": "error", "summary": None, "evidence": ev.id, "error": err})

    return {
        "exoplanet_archive": {"queried": False, "reason": "object classified as a Solar System body (asteroid designation)"},
        "jpl_sbdb": sbdb,
        "mpc": mpc,
        "evidence_records": ev_records,
    }


# =========================================================================== report fragments
def _prior_table_md(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "_No works retrieved for this object._"
    table_rows = []
    for w in rows:
        venue = w.get("venue") or ""
        aid = w.get("arxiv_id")
        if aid and aid not in venue and "arxiv" not in venue.lower():
            venue = f"{venue} · arXiv:{aid}" if venue else f"arXiv:{aid}"
        if w.get("doi"):
            ident = f"[{w['doi']}](https://doi.org/{w['doi']})"
        elif w.get("url"):
            ident = f"[link]({w['url']})"
        else:
            ident = "—"
        table_rows.append([
            w["id"], w.get("year") if w.get("year") is not None else "n/a", w.get("first_author") or "—",
            w.get("title") or "(no title in retrieved metadata)", venue or "—", ident,
            ", ".join(w.get("sources") or []), "yes" if w.get("matched_title") else "no",
            "yes" if w.get("matched_abstract") else "no", w.get("snippet") or "",
        ])
    return md_table(
        ["ID", "Year", "First author", "Title", "Venue / arXiv", "DOI / URL", "Sources", "In title?", "In abstract?",
         "Snippet (verbatim sentence from the retrieved abstract/summary, ≤ 300 chars; title only when no abstract was returned)"],
        table_rows, max_col=400,
    )


def _source_status_md(lit: dict[str, Any]) -> str:
    ev_by_id = {e.id: e for e in lit["evidence_records"]}
    rows = []
    for s in pl.SOURCE_ORDER:
        d = lit["source_details"][s]
        if s == "arxiv":
            q = "<br>".join(f"`{x['search_query']}` ({x['kind']}): {x['returned']} returned" for x in d.get("queries", []))
        else:
            key = "search" if s == "openalex" else "query.bibliographic"
            q = f"`{key}` = `{lit['name']}`"
        evs = " ".join(f"[{eid}]({ev_by_id[eid].query_url})" for eid in d.get("evidence_ids", []) if eid in ev_by_id)
        rows.append([pl.SOURCE_LABELS[s], d["status"], d["returned"], d["attempts"], q, evs or "—"])
    return md_table(["Source", "Status", "Returned (raw)", "Attempts", "Query", "Evidence (raw response)"], rows, max_col=400)


def _catalogue_md(cat: dict[str, Any], ev_by_id: dict[str, Any]) -> str:
    def link(ev_id: Any) -> str:
        rec = ev_by_id.get(ev_id)
        return _ev_link(rec) if rec is not None else "n/a"

    lines: list[str] = []
    nea = cat.get("exoplanet_archive") or {}
    if nea.get("queried"):
        if nea.get("matches"):
            rows = [[m.get("pl_name"), m.get("hostname"), _fmt(m.get("ra"), 7), _fmt(m.get("dec"), 7),
                     _fmt(m.get("pl_orbper"), 7), _fmt(m.get("pl_rade"), 6), _fmt(m.get("pl_trandep"), 6),
                     m.get("disc_facility"), m.get("discoverymethod")] for m in nea["matches"]]
            lines.append("**NASA Exoplanet Archive (`pscomppars`)** — name/host substring query returned "
                         f"{nea.get('n_rows')} row(s) (exact name match: {'yes' if nea.get('exact_name_match') else 'no'}):")
            lines.append("")
            lines.append(md_table(["pl_name", "hostname", "RA (deg)", "Dec (deg)", "P (d)", "Rp (R_earth)", "Depth (%)",
                                   "Discovery facility", "Method"], rows, max_col=200))
            lines.append("")
            lines.append(f"Evidence: {link(nea.get('evidence'))} · Archive link: <{nea.get('link')}>")
        else:
            neg = f" · Negative evidence: `{nea.get('negative_id')}`" if nea.get("negative_id") else ""
            lines.append(f"**NASA Exoplanet Archive (`pscomppars`)** — status `{nea.get('status')}`: no matching planet row "
                         f"(exact name match: no){neg}. Evidence: {link(nea.get('evidence'))} · Archive link: <{nea.get('link')}>")
    else:
        lines.append(f"**NASA Exoplanet Archive** — not queried: {nea.get('reason', 'n/a')}.")
    lines.append("")
    sbdb = cat.get("jpl_sbdb") or {}
    if sbdb.get("queried"):
        if sbdb.get("status") == "ok" and sbdb.get("object"):
            o = sbdb["object"]
            rows = [
                ["Full name", o.get("fullname")],
                ["Designation / SPK ID", f"{o.get('designation')} / {o.get('spkid')}"],
                ["Orbit class", f"{o.get('orbit_class')} ({o.get('orbit_class_code')})"],
                ["NEO / PHA", f"{o.get('neo')} / {o.get('pha')}"],
                ["Absolute magnitude H", f"{o.get('H')} {o.get('H_units') or ''}".strip() if o.get("H") is not None else "n/a"],
                ["Diameter", f"{o.get('diameter')} {o.get('diameter_units') or ''} ± {o.get('diameter_sigma') or 'n/a'}".strip()
                 if o.get("diameter") is not None else "n/a"],
                ["Orbit solution ID", o.get("orbit_id")],
            ]
            lines.append(f"**JPL Small-Body Database** — designation `{sbdb.get('designation')}`:")
            lines.append("")
            lines.append(md_table(["Field", "Retrieved value"], rows, max_col=200))
            lines.append("")
            lines.append(f"Evidence: {link(sbdb.get('evidence'))} · Lookup link: <{sbdb.get('link')}>")
        else:
            lines.append(f"**JPL Small-Body Database** — status `{sbdb.get('status')}`: {sbdb.get('error') or 'no object record'}. "
                         f"Evidence: {link(sbdb.get('evidence'))} · Lookup link: <{sbdb.get('link')}>")
        lines.append("")
    mpc = cat.get("mpc") or {}
    if mpc.get("queried"):
        if mpc.get("status") in ("ok", "empty") and mpc.get("summary"):
            s = mpc["summary"]
            lines.append(f"**Minor Planet Center (`get-obs`, OBS80)** — designation `{mpc.get('designation')}`: "
                         f"{s['n_observations']} observation line(s), dated {s['earliest_date']} to {s['latest_date']} "
                         f"({s['n_dated']} dated, {s['n_observatory_codes']} observatory code(s); lines not reproduced). "
                         f"Evidence: {link(mpc.get('evidence'))} · MPC link: <{mpc.get('link')}>")
            if mpc.get("negative_id"):
                lines.append("")
                lines.append(f"Zero MPC observations were returned; recorded as negative evidence `{mpc['negative_id']}`.")
        else:
            lines.append(f"**Minor Planet Center (`get-obs`, OBS80)** — status `{mpc.get('status')}`: "
                         f"{mpc.get('error') or 'no observations'}. Evidence: {link(mpc.get('evidence'))} · MPC link: <{mpc.get('link')}>")
    return "\n".join(lines).rstrip()


def _make_chart(path: Path, entries: list[dict[str, Any]]) -> None:
    """Simple grouped bar chart: raw returned counts per source, unique works and title-matched works."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = [e["name"] for e in entries]
    series = [
        ("arXiv returned", [e["counts"]["arxiv"] for e in entries], "#3b6ea5"),
        ("OpenAlex returned", [e["counts"]["openalex"] for e in entries], "#e08b3a"),
        ("Crossref returned", [e["counts"]["crossref"] for e in entries], "#6a9f58"),
        ("Unique works", [e["counts"]["unique_works"] for e in entries], "#5b4b8a"),
        ("Title-matched", [e["counts"]["matched_title"] for e in entries], "#c0392b"),
    ]
    n = len(entries)
    width = 0.16
    fig, ax = plt.subplots(figsize=(max(8.0, 2.4 * n + 2.0), 4.8))
    x = list(range(n))
    for j, (lab, vals, color) in enumerate(series):
        offs = [i + (j - 2) * width for i in x]
        bars = ax.bar(offs, vals, width=width, label=lab, color=color)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), str(v), ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Count")
    ax.set_title("Literature-prior check: retrieved works per source (metadata search, max-results cap per source)")
    ax.legend(fontsize=7, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# =========================================================================== main run
def run(run_id: str | None = None, offline: bool = False, console: bool = True,
        objects: list[str] | str | None = None, max_results: int = DEFAULT_MAX_RESULTS,
        control_name: str = DEFAULT_CONTROL) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    nstore = NegativeStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)
    max_results = max(1, int(max_results))

    if objects is None:
        object_list = [o.strip() for o in DEFAULT_OBJECTS.split(",")]
    elif isinstance(objects, str):
        object_list = [o.strip() for o in objects.split(",")]
    else:
        object_list = [str(o).strip() for o in objects]
    deduped: list[str] = []
    for o in object_list:
        if o and o not in deduped:
            deduped.append(o)
    object_list = deduped
    control_name = " ".join(str(control_name).split())
    if not object_list:
        raise ValueError("No objects supplied for the literature-prior check")

    log.begin(
        "Is each named object already known? For each object, what prior work and catalogue records exist, and can every "
        "statement in the resulting digest be traced to a retrieved title/abstract snippet with a DOI or arXiv link?",
        description=(
            "This pipeline performs a literature-prior check for named astronomical objects. It searches arXiv, OpenAlex and "
            "Crossref metadata, deduplicates the retrieved records across sources, flags which works actually mention the object "
            "name (or an alias) in the title or abstract, runs catalogue prior checks (NASA Exoplanet Archive for planets, JPL "
            "SBDB and MPC for asteroids) and builds a deterministic grounded digest in which every sentence restates retrieved "
            "fields and carries a [W#] citation marker or an explicit source status. Zero-result searches are recorded in the "
            "negative-evidence registry, and a non-existent control name validates the not-found path."
        ),
        targets={"objects": object_list, "control_name": control_name, "max_results": max_results,
                 "search_date_label": SEARCH_DATE},
        data_sources=[
            "arXiv API (Atom XML metadata search; 3 s between calls; broader fallback query when the exact phrase returns < 3 entries)",
            "OpenAlex works API (JSON; search + reconstructed abstracts; HTTP 429 retried after 5 s and 15 s)",
            "Crossref REST API (JSON; query.bibliographic; at most one polite retry on HTTP 429)",
            "NASA Exoplanet Archive TAP (pscomppars; planets)",
            "JPL Small-Body Database API (asteroids)",
            "Minor Planet Center get-obs API (asteroids; OBS80 summary only)",
        ],
        astronomer_context=(
            "Before claiming a new object, planet, or result, an astronomer has to establish what is already known. Automated "
            "literature searches return noisy lists: arXiv and OpenAlex index abstracts (OpenAlex also full text), Crossref's "
            "bibliographic search is fuzzy, names are ambiguous ('pi Men c' collides with medical papers in Crossref), and some "
            "sources rate-limit. A useful prior-work check therefore has to (1) keep the raw response of every query, (2) say "
            "which hits actually mention the object, (3) quote only retrieved text, and (4) distinguish 'zero results' from "
            "'the query failed'. That is what this pipeline records."
        ),
        explanation_keys=["evidence_standard", "caveats_general"],
    )

    try:
        # ------------------------------------------------------------------ 0. plan
        plan = []
        for name in object_list:
            kind = pl.classify_object(name)
            plan.append({"name": name, "kind": kind, "aliases": pl.object_aliases(name),
                         "arxiv_exact": f'all:"{name}"', "arxiv_fallback": f'all:"{pl.fallback_query_name(name)}"',
                         "asteroid_designation": pl.asteroid_designation(name) if kind == "asteroid" else None})
        control_kind = pl.classify_object(control_name)
        control_plan = {"name": control_name, "kind": control_kind, "aliases": pl.object_aliases(control_name),
                        "arxiv_exact": f'all:"{control_name}"', "arxiv_fallback": f'all:"{pl.fallback_query_name(control_name)}"'}
        log.step(
            "plan_queries",
            "Classify the target names, derive aliases and lay out the queries",
            why=(
                "The same string can name a planet or an asteroid, and literature searches fail on harmless spelling variants: "
                "'WASP-39 b' is often written 'WASP-39b' or 'WASP-39~b', 'pi Men c' appears as 'π Men c' or in LaTeX as "
                "'\\pi Men c', and '(433) Eros' is written '433 Eros'. The alias list drives the relevance flags and snippet "
                "selection, while the object class decides which catalogue prior checks apply (exoplanet archive vs SBDB/MPC)."
            ),
            how=(
                "Planet vs asteroid is decided from the designation syntax (a leading '(N)' or 'N Name' or a provisional "
                "designation such as '2015 QM18' is an asteroid; everything else is treated as a planet). For each object we "
                "plan an exact arXiv phrase query and a broader fallback (host name without the planet letter, or the asteroid "
                "number without parentheses), an OpenAlex works search and a Crossref bibliographic query, capped at "
                f"{max_results} results per source."
            ),
            inputs={"objects": object_list, "control_name": control_name, "max_results": max_results},
            result={"plan": plan, "control": control_plan},
            interpretation=(
                f"{sum(1 for p in plan if p['kind'] == 'planet')} object(s) are treated as planets (NASA Exoplanet Archive "
                f"catalogue prior) and {sum(1 for p in plan if p['kind'] == 'asteroid')} as asteroids (JPL SBDB + MPC catalogue "
                f"prior); the control name '{control_name}' is searched in the literature sources only."
            ),
            caveats=[
                "Classification is syntactic: an unusual designation (e.g. a comet or a star with a planet letter) may need manual adjustment.",
                "Aliases cover common variants only (spacing, Greek letter, LaTeX, parentheses); other catalogue names (e.g. HD 39091 c for pi Men c) are not searched automatically.",
                "The control name is searched with the same arXiv fallback rule as the real objects, so the not-found path is exercised identically.",
            ],
            explanation_keys=["sso", "caveats_general"],
        )

        arxiv_state = {"calls": 0}
        object_results: list[dict[str, Any]] = []
        object_blocks: list[dict[str, Any]] = []

        # ------------------------------------------------------------------ 1. per-object checks
        for idx, name in enumerate(object_list, start=1):
            kind = pl.classify_object(name)
            slug = slugify(name, 30)
            ev_tags = ["literature", f"obj{idx}", slug]
            neg_tags = ["zero-result", f"obj{idx}"]

            # ---- literature
            lit = _literature_for(client, store, nstore, name, max_results=max_results, arxiv_state=arxiv_state,
                                  ev_tags=ev_tags, neg_tags=neg_tags, slug=slug, is_control=False)
            top = lit["rows"][:5]
            log.step(
                f"literature_search_{slug}",
                f"Search arXiv, OpenAlex and Crossref for prior work on {name}",
                why=(
                    "This is the core prior-work check: has this object already been studied or even discovered? arXiv covers "
                    "preprints (titles and abstracts), OpenAlex covers journal and preprint metadata with reconstructed abstracts, "
                    "and Crossref covers DOI-registered works. Because the three overlap and each returns some noise, the raw "
                    "responses are kept as evidence, records are deduplicated by DOI / arXiv id / normalised title, and every "
                    "work is flagged for whether it actually mentions the object name or an alias in its title or abstract."
                ),
                how=(
                    f"arXiv: `all:\"{name}\"` (max_results={max_results}, sortBy=relevance), plus the broader fallback "
                    f"`all:\"{pl.fallback_query_name(name)}\"` when the exact phrase returns fewer than 3 entries; calls are spaced "
                    "by 3 s. OpenAlex: `search=<name>` with per-page cap, HTTP 429 retried after 5 s and 15 s. Crossref: "
                    "`query.bibliographic=<name>` with rows cap, at most one retry on HTTP 429. Records are merged when they share "
                    "a normalised DOI, arXiv identifier or normalised title (>= 12 characters); works are sorted by year "
                    "descending then title and numbered W1..Wn."
                ),
                inputs={"object": name, "aliases": lit["aliases"], "max_results": max_results},
                result={
                    "sources_status": lit["sources_status"],
                    "counts": lit["counts"],
                    "negative_ids": lit["negative_ids"],
                    "top_works": [{"id": w["id"], "year": w["year"], "first_author": w["first_author"], "title": w["title"],
                                   "sources": w["sources"], "matched_title": w["matched_title"],
                                   "matched_abstract": w["matched_abstract"]} for w in top],
                },
                interpretation=(
                    f"For '{name}', arXiv returned {lit['counts']['arxiv']} ({lit['sources_status']['arxiv']}), OpenAlex "
                    f"{lit['counts']['openalex']} ({lit['sources_status']['openalex']}) and Crossref {lit['counts']['crossref']} "
                    f"({lit['sources_status']['crossref']}) records; after deduplication there are {lit['counts']['unique_works']} "
                    f"unique works, of which {lit['counts']['matched_title']} mention the object in the title, "
                    f"{lit['counts']['matched_abstract']} in the abstract/summary and {lit['counts']['matched_any']} in either. "
                    + ("Prior literature on this object was retrieved." if lit["prior_work_found"] else
                       "No retrieved work mentions the object in its title or abstract, so no prior literature was established from these sources.")
                ),
                caveats=[
                    "Metadata search only: arXiv titles/abstracts, OpenAlex title/abstract/full-text index (only title and reconstructed abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text or tables are not detected.",
                    "The per-source result list is capped (max_results), so counts are 'returned', not total matches in each index; arXiv/OpenAlex report many more total matches.",
                    "Crossref query.bibliographic is fuzzy and can return works that do not mention the object at all; those are kept in the table with matched flags 'no' and are not counted as prior work.",
                    "Alias matching is lexical (spacing, Greek/LaTeX letter and parentheses variants); other catalogue designations of the same object are not matched automatically.",
                    "A source that returned zero results is recorded in the negative-evidence registry; a source that failed or was rate-limited is recorded as a caveat, not as a negative.",
                ],
                evidence=lit["evidence_records"],
                explanation_keys=["evidence_standard", "caveats_general"],
            )

            # ---- catalogue
            if kind == "asteroid":
                designation = pl.asteroid_designation(name)
                cat = _catalogue_asteroid(client, store, nstore, name, designation, ev_tags=ev_tags, slug=slug)
                sbdb = cat["jpl_sbdb"]
                mpc = cat["mpc"]
                obj_txt = (f"SBDB status {sbdb['status']}" + (f": {sbdb['object'].get('fullname')} ({sbdb['object'].get('orbit_class')}), "
                           f"H = {sbdb['object'].get('H')}, diameter = {sbdb['object'].get('diameter')} {sbdb['object'].get('diameter_units') or ''}"
                           if sbdb.get("status") == "ok" and sbdb.get("object") else f" ({sbdb.get('error')})"))
                if mpc.get("status") == "ok" and mpc.get("summary"):
                    s = mpc["summary"]
                    mpc_txt = (f"MPC status ok: {s['n_observations']} OBS80 observation line(s) from {s['earliest_date']} to "
                               f"{s['latest_date']} ({s['n_observatory_codes']} observatory code(s))")
                else:
                    mpc_txt = f"MPC status {mpc['status']}" + (f": {mpc.get('error')}" if mpc.get("error") else "")
                log.step(
                    f"catalogue_prior_{slug}",
                    f"Catalogue prior check for {name}: JPL SBDB and Minor Planet Center",
                    why=(
                        "Literature is not the only record of prior identification. For a Solar System object the authoritative "
                        "prior check is whether the designation is a known asteroid in the JPL Small-Body Database and whether the "
                        "Minor Planet Center already holds astrometric observations of it. A numbered object with a long "
                        "observation arc is unambiguously known."
                    ),
                    how=(
                        f"JPL SBDB lookup for designation '{designation}' (sstr={designation}, phys-par=1, ca-data=1) and MPC get-obs "
                        f"for the same designation (output_format=OBS80). Only the OBS80 line count, date span and number of "
                        "observatory codes are reported; the full observation lines are never printed. NASA Exoplanet Archive is "
                        "not queried for an asteroid designation."
                    ),
                    inputs={"object": name, "designation": designation},
                    result={"jpl_sbdb": sbdb, "mpc": mpc},
                    interpretation=f"For '{name}' (designation {designation}): {obj_txt}; {mpc_txt}.",
                    caveats=[
                        "Catalogue entries confirm prior identification of the object, not what has been published about it (that is the literature step).",
                        "SBDB physical parameters (H, diameter) are compiled from the literature and may be model-dependent; MPC observation counts include heterogeneous stations and do not measure orbit quality.",
                        "A missing SBDB or MPC record is recorded as an error/non-detection with its raw response, never silently ignored.",
                    ],
                    evidence=cat["evidence_records"],
                    explanation_keys=["sso", "absolute_magnitude_h"],
                )
            else:
                cat = _catalogue_planet(client, store, nstore, name, ev_tags=ev_tags, slug=slug)
                nea = cat["exoplanet_archive"]
                if nea.get("matches"):
                    first = nea["matches"][0]
                    cat_txt = (f"NASA Exoplanet Archive pscomppars returns {nea['n_rows']} row(s) (exact name match: "
                               f"{'yes' if nea['exact_name_match'] else 'no'}); first row: {first.get('pl_name')} around "
                               f"{first.get('hostname')}, P = {_fmt(first.get('pl_orbper'), 7)} d, Rp = {_fmt(first.get('pl_rade'), 6)} R_earth, "
                               f"depth = {_fmt(first.get('pl_trandep'), 6)} %, discovered by {first.get('disc_facility')} ({first.get('discoverymethod')}).")
                else:
                    cat_txt = (f"NASA Exoplanet Archive pscomppars status {nea.get('status')}: no matching confirmed-planet row"
                               + (f"; negative evidence {nea.get('negative_id')}" if nea.get("negative_id") else "") + ".")
                log.step(
                    f"catalogue_prior_{slug}",
                    f"Catalogue prior check for {name}: NASA Exoplanet Archive (pscomppars)",
                    why=(
                        "For a planet, the first question is whether it is already a confirmed planet in the NASA Exoplanet "
                        "Archive. The pscomppars table is the composite catalogue of confirmed exoplanets; a matching row gives "
                        "the host star, position, period, radius, transit depth and discovery facility, and establishes prior "
                        "identification independently of the literature search."
                    ),
                    how=(
                        "One TAP/ADQL query to pscomppars selecting pl_name, hostname, ra, dec, pl_orbper, pl_rade, pl_trandep, "
                        f"disc_facility, discoverymethod where lower(pl_name) like '%{name.lower()}%' or lower(hostname) like "
                        f"'%{pl.fallback_query_name(name).lower()}%'. Zero rows are recorded in the negative-evidence registry."
                    ),
                    inputs={"object": name, "ADQL": nea.get("adql")},
                    result={"exoplanet_archive": nea},
                    interpretation=f"For '{name}': {cat_txt}",
                    caveats=[
                        "pscomppars holds confirmed planets only; unconfirmed candidates (TOI/KOI tables) are not queried.",
                        "The substring match on pl_name/hostname can return other planets in the same system or similarly named objects; the returned names are listed verbatim and an exact-name flag is recorded.",
                        "Archive parameters are literature composites and change as new analyses are published.",
                    ],
                    evidence=cat["evidence_records"],
                    explanation_keys=["cone_search", "caveats_general"],
                )

            # ---- digest
            log.step(
                f"grounded_digest_{slug}",
                f"Build the grounded digest and references for {name}",
                why=(
                    "A prior-work summary is only useful if every claim in it can be checked. The grounding rule is 'no citation, "
                    "no claim': the digest is generated deterministically from retrieved fields only, and every sentence carries "
                    "either a [W#] marker that resolves in the references list to a title with DOI/arXiv link and source API, or "
                    "an explicit source status (including 'No prior work retrieved from <source>' sentences for zero results). "
                    "No free-form statements about the object are added."
                ),
                how=(
                    "pipeline.build_digest writes fixed sentence templates from the retrieved counts, titles, years and first "
                    "authors; snippets are the first sentence of the retrieved abstract/summary that contains the object name or "
                    "an alias (else the first sentence), capped at 300 characters, or the title plus 'abstract not available from "
                    "this source'. pipeline.build_references maps W# to authors, year, title, venue, DOI/arXiv URL and the APIs "
                    "that returned the work."
                ),
                inputs={"object": name, "n_works": len(lit["rows"]), "negative_ids": lit["negative_by_source"]},
                result={"digest": lit["digest"], "references": lit["references"]},
                interpretation=(
                    f"The digest for '{name}' is built from {lit['counts']['unique_works']} unique retrieved works and "
                    f"{len(lit['negative_ids'])} zero-result source(s); every sentence is either a [W#] citation or a source status."
                ),
                caveats=[
                    "The digest restates metadata only; it does not judge whether a retrieved paper is about the same physical object beyond the name/alias match flag.",
                    "Titles, years and author names are reproduced as returned by the source (LaTeX or accents may appear).",
                    "Zero results and rate limits describe what was retrieved at run time from these APIs, not the state of the literature.",
                ],
                evidence=lit["evidence_records"],
                explanation_keys=["evidence_standard"],
            )

            cat_result = {k: v for k, v in cat.items() if k != "evidence_records"}
            if kind == "asteroid":
                catalogue_prior_found = bool((cat.get("jpl_sbdb") or {}).get("status") == "ok" or (cat.get("mpc") or {}).get("status") == "ok")
            else:
                catalogue_prior_found = bool((cat.get("exoplanet_archive") or {}).get("exact_name_match"))
            obj_result = {
                "name": name,
                "kind": kind,
                "aliases": lit["aliases"],
                "sources_status": lit["sources_status"],
                "counts": lit["counts"],
                "source_details": lit["source_details"],
                "works": lit["works"],
                "digest": lit["digest"],
                "references": lit["references"],
                "catalogue": cat_result,
                "negative_ids": lit["negative_ids"] + ([cat_result["exoplanet_archive"]["negative_id"]]
                                                       if (cat_result.get("exoplanet_archive") or {}).get("negative_id") else []),
                "prior_work_found": lit["prior_work_found"],
                "catalogue_prior_found": catalogue_prior_found,
            }
            object_results.append(obj_result)
            object_blocks.append({"lit": lit, "cat": cat, "cat_evidence": cat["evidence_records"]})

        # ------------------------------------------------------------------ 2. negative control
        control_tags = ["negative-control", "control"]
        control_lit = _literature_for(client, store, nstore, control_name, max_results=max_results, arxiv_state=arxiv_state,
                                      ev_tags=control_tags, neg_tags=["negative-control"], slug="control", is_control=True)
        control_prior = control_lit["prior_work_found"]
        control_result = {
            "name": control_name,
            "aliases": control_lit["aliases"],
            "sources_status": control_lit["sources_status"],
            "counts": control_lit["counts"],
            "source_details": control_lit["source_details"],
            "works": control_lit["works"],
            "digest": control_lit["digest"],
            "references": control_lit["references"],
            "negative_ids": control_lit["negative_ids"],
            "prior_work_found": control_prior,
        }
        log.step(
            "negative_control",
            f"Negative control: search the non-existent name '{control_name}'",
            why=(
                "A not-found path is only trustworthy if it has been shown to return 'not found' for an object that certainly "
                "does not exist. Searching a fabricated name through the same arXiv, OpenAlex and Crossref queries checks that "
                "zero-result responses are recognised, recorded as negative evidence, and reported with explicit 'No prior work "
                "retrieved from <source>' sentences - while fuzzy sources such as Crossref are still filtered by the match flags."
            ),
            how=(
                f"The control name '{control_name}' is run through the identical literature search procedure (arXiv exact phrase "
                f"query plus broader fallback when fewer than 3 entries, OpenAlex search, Crossref query.bibliographic, same "
                "max_results). Every source returning zero results produces a NegativeStore record tagged 'negative-control'; "
                "a source that returns items none of which mention the control string is reported as unmatched, not as prior work."
            ),
            inputs={"control_name": control_name, "max_results": max_results},
            result={
                "sources_status": control_lit["sources_status"],
                "counts": control_lit["counts"],
                "negative_ids": control_lit["negative_ids"],
                "prior_work_found": control_prior,
                "digest": control_lit["digest"],
            },
            interpretation=(
                f"For the non-existent control '{control_name}', arXiv returned {control_lit['counts']['arxiv']} "
                f"({control_lit['sources_status']['arxiv']}), OpenAlex {control_lit['counts']['openalex']} "
                f"({control_lit['sources_status']['openalex']}) and Crossref {control_lit['counts']['crossref']} "
                f"({control_lit['sources_status']['crossref']}) records; {control_lit['counts']['matched_any']} of the "
                f"{control_lit['counts']['unique_works']} unique works mention the control string. "
                + ("The control unexpectedly matched prior work - investigate before trusting the match flags." if control_prior else
                   "No prior work was found for the control, validating the not-found path.")
            ),
            caveats=[
                "Zero results for a fabricated name validate the not-found path of these metadata queries; they do not measure the completeness of the sources for real objects.",
                "Crossref's fuzzy bibliographic search returns items even for a non-existent string; those items fail the name/alias match flag and are excluded from prior work, but they show why unflagged retrieval counts must not be read as prior work.",
                "The control is not a catalogue check (no NASA Exoplanet Archive, SBDB or MPC query is made for it).",
            ],
            evidence=control_lit["evidence_records"],
            explanation_keys=["evidence_standard", "caveats_general"],
        )

        # ------------------------------------------------------------------ 3. negative registry
        nstore.save()
        neg_rows = [[r.id, r.catalogue, r.source_key, r.question, r.status_code, (r.sha256 or "")[:12],
                     "negative-control" if "negative-control" in (r.tags or []) else "zero-result"]
                    for r in nstore.records]
        log.step(
            "negative_evidence_registry",
            "Save the negative-evidence registry",
            why=(
                "Astronomers record what they detect far more often than what they did not detect and how hard they looked. Every "
                "zero-result search here (arXiv/OpenAlex/Crossref for the control or for a real object, and NASA Exoplanet Archive "
                "pscomppars when no planet row matches) is stored with its exact query URL, the raw empty response, its SHA-256 and "
                "a completeness note stating what the non-detection does and does not imply."
            ),
            how=(
                "NegativeStore.add is called only when a source returned zero results without an error (HTTP 429 or other errors "
                "are recorded as evidence caveats instead). nstore.save() writes negatives.json, negatives.jsonl and negatives.md "
                "plus byte-exact raw copies in negatives_raw/; the registry markdown is embedded in the report."
            ),
            inputs={"negative_records": len(nstore.records)},
            result={"count": len(nstore.records), "by_source": {k: sum(1 for r in nstore.records if r.source_key == k)
                                                                for k in sorted({r.source_key for r in nstore.records})},
                    "records": neg_rows},
            interpretation=(
                f"{len(nstore.records)} non-detection(s) recorded: "
                + ", ".join(f"{sum(1 for r in nstore.records if r.source_key == k)} from {k}"
                            for k in sorted({r.source_key for r in nstore.records})) + "."
                if nstore.records else "No zero-result searches occurred in this run, so the negative registry is empty."
            ),
            caveats=[
                "A negative record documents a specific query at run time; it is not proof that no prior work exists.",
                "Rate-limited or failed queries are never recorded as negative evidence.",
            ],
            explanation_keys=["evidence_standard", "caveats_general"],
        )

        # ------------------------------------------------------------------ 4. artifacts
        art_dir = run_dir / "artifacts"
        all_rows: list[dict[str, Any]] = []
        roles: list[str] = []
        for obj, blk in zip(object_results, object_blocks):
            all_rows.extend(blk["lit"]["rows"])
            roles.extend(["object"] * len(blk["lit"]["rows"]))
        all_rows.extend(control_lit["rows"])
        roles.extend(["control"] * len(control_lit["rows"]))
        csv_text = pl.rows_to_csv(all_rows, roles=roles)
        csv_path = art_dir / "prior_works.csv"
        csv_path.write_text(csv_text, encoding="utf-8")
        json_payload = {
            "objects": {obj["name"]: {"rows": pl.rows_to_json(blk["lit"]["rows"]), "digest": blk["lit"]["digest"],
                                      "references": blk["lit"]["references"]}
                        for obj, blk in zip(object_results, object_blocks)},
            "control": {"name": control_name, "rows": pl.rows_to_json(control_lit["rows"]),
                        "digest": control_lit["digest"], "references": control_lit["references"]},
        }
        (art_dir / "prior_works.json").write_text(json.dumps(to_jsonable(json_payload), indent=2, ensure_ascii=False),
                                                  encoding="utf-8")
        chart_path = art_dir / "literature_prior.png"
        chart_entries = [{"name": o["name"], "counts": o["counts"]} for o in object_results]
        chart_entries.append({"name": control_name, "counts": control_lit["counts"]})
        chart_ok = True
        try:
            _make_chart(chart_path, chart_entries)
        except Exception as exc:  # noqa: BLE001 - chart is optional
            chart_ok = False
            log.note(f"Chart could not be drawn: {type(exc).__name__}: {exc}")
        log.step(
            "write_artifacts",
            "Export the prior-work tables (CSV/JSON) and the summary chart",
            why=(
                "The prior-work rows are the data behind every digest sentence: one row per unique work with its W# id, year, "
                "first author, title, venue, identifiers, contributing sources, match flags and the verbatim snippet. A flat CSV "
                "and JSON export let an astronomer re-check or filter the table without parsing the report."
            ),
            how=(
                "pipeline.rows_to_csv writes artifacts/prior_works.csv (one row per work for all objects plus the control, with "
                "role/object columns); artifacts/prior_works.json stores the same rows with the digest and references per object; "
                "artifacts/literature_prior.png is a grouped bar chart of returned, unique and title-matched counts."
            ),
            inputs={"rows": len(all_rows)},
            result={"prior_works_csv": "artifacts/prior_works.csv", "prior_works_json": "artifacts/prior_works.json",
                    "chart": "artifacts/literature_prior.png" if chart_ok else None, "n_rows": len(all_rows)},
            interpretation=f"Exported {len(all_rows)} prior-work row(s) across {len(object_results)} object(s) and the control.",
            caveats=["Snippets are capped at 300 characters; the complete abstract is in the raw evidence response.",
                     "The chart is a visual summary only; the table and results.json are authoritative."],
            explanation_keys=["evidence_standard"],
        )

        # ------------------------------------------------------------------ 5. report
        findings_headers = ["Object", "Kind", "arXiv", "OpenAlex", "Crossref", "Unique works", "Title-matched",
                            "Abstract-matched", "Catalogue prior", "Negative records"]
        findings_rows: list[list[Any]] = []

        def _cell(counts: dict[str, Any], status: dict[str, str], s: str) -> str:
            st = status.get(s, "error")
            return f"{counts.get(s, 0)} ({st})" if st != "ok" else str(counts.get(s, 0))

        for obj, blk in zip(object_results, object_blocks):
            cat = blk["cat"]
            if obj["kind"] == "asteroid":
                sbdb = cat.get("jpl_sbdb") or {}
                mpc = cat.get("mpc") or {}
                cat_cell = []
                if sbdb.get("status") == "ok" and sbdb.get("object"):
                    cat_cell.append(f"SBDB: {sbdb['object'].get('fullname')}")
                else:
                    cat_cell.append(f"SBDB: {sbdb.get('status')}")
                if mpc.get("status") == "ok" and mpc.get("summary"):
                    cat_cell.append(f"MPC: {mpc['summary']['n_observations']} obs ({mpc['summary']['earliest_date']} to {mpc['summary']['latest_date']})")
                else:
                    cat_cell.append(f"MPC: {mpc.get('status')}")
                cat_txt = "; ".join(cat_cell)
            else:
                nea = cat.get("exoplanet_archive") or {}
                if nea.get("matches"):
                    m0 = nea["matches"][0]
                    cat_txt = (f"NEA pscomppars: {m0.get('pl_name')} around {m0.get('hostname')} (exact: "
                               f"{'yes' if nea.get('exact_name_match') else 'no'})")
                else:
                    cat_txt = f"NEA pscomppars: {nea.get('status')} (0 rows)"
            findings_rows.append([obj["name"], obj["kind"], _cell(obj["counts"], obj["sources_status"], "arxiv"),
                                  _cell(obj["counts"], obj["sources_status"], "openalex"),
                                  _cell(obj["counts"], obj["sources_status"], "crossref"), obj["counts"]["unique_works"],
                                  obj["counts"]["matched_title"], obj["counts"]["matched_abstract"], cat_txt,
                                  ", ".join(obj["negative_ids"]) or "—"])
        findings_rows.append([f"{control_name} (control)", control_kind,
                              _cell(control_lit["counts"], control_lit["sources_status"], "arxiv"),
                              _cell(control_lit["counts"], control_lit["sources_status"], "openalex"),
                              _cell(control_lit["counts"], control_lit["sources_status"], "crossref"),
                              control_lit["counts"]["unique_works"], control_lit["counts"]["matched_title"],
                              control_lit["counts"]["matched_abstract"], "not queried",
                              ", ".join(control_lit["negative_ids"]) or "—"])

        total_unique = sum(o["counts"]["unique_works"] for o in object_results)
        total_matched = sum(o["counts"]["matched_any"] for o in object_results)
        summary_bits = []
        for obj in object_results:
            summary_bits.append(
                f"**{obj['name']}**: {obj['counts']['unique_works']} unique works "
                f"(arXiv {obj['counts']['arxiv']}, OpenAlex {obj['counts']['openalex']}, Crossref {obj['counts']['crossref']}), "
                f"{obj['counts']['matched_any']} mentioning the object"
            )
        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            "A literature-prior check was run for "
            + ", ".join(f"**{o['name']}**" for o in object_results)
            + f" against arXiv, OpenAlex and Crossref (metadata search, max {max_results} results per source per object), with "
            "catalogue prior checks (NASA Exoplanet Archive `pscomppars` for planets; JPL SBDB and MPC for asteroids) and a "
            f"negative control (`{control_name}`). " + "; ".join(summary_bits) + ". "
            f"Across the {len(object_results)} object(s), {total_unique} unique works were retrieved and {total_matched} mention "
            f"the object name or an alias in the title or abstract. The control returned "
            f"{control_lit['counts']['matched_any']} matching works, and {len(nstore.records)} zero-result search(es) were "
            "recorded in the negative-evidence registry. Every statement in the per-object digests is a [W#] citation to a "
            "retrieved title/abstract snippet or an explicit source status. **Verdict: `literature_prior_check_completed`.**"
        )
        rep.findings_table(findings_headers, findings_rows)

        rep.section("Methods: sources, queries, rate limits and the grounding rule", "\n".join([
            "**What was searched.** Three literature APIs were queried per object (metadata search, not full-text search of PDFs):",
            "",
            "- **arXiv API** (<https://export.arxiv.org/api/query>) with `search_query=all:\"<name>\"`, `start=0`, "
            "`max_results=<N>`, `sortBy=relevance`; when the exact phrase returned fewer than 3 entries a broader fallback phrase "
            "was also run (planet letter dropped, e.g. `WASP-39 b` -> `WASP-39`; asteroid parentheses dropped, e.g. `(433) Eros` "
            "-> `433 Eros`). Requests were spaced by 3 s. The Atom XML feed (titles, abstracts/summaries, authors, dates, DOI, "
            "journal_ref, primary_category, links) is stored raw.",
            "- **OpenAlex works API** (<https://api.openalex.org/works>) with `search=<name>`, `per-page=<N>` and "
            "`select=id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index`. Abstracts are "
            "reconstructed from `abstract_inverted_index` when present. OpenAlex's shared free daily budget can return HTTP 429; "
            "the request was retried after 5 s and 15 s, and a persistent 429 is recorded as a caveat (not as zero results).",
            "- **Crossref REST API** (<https://api.crossref.org/works>) with `query.bibliographic=<name>`, `rows=<N>`, "
            "`select=DOI,title,author,issued,container-title,type` and a polite User-Agent. Crossref's bibliographic query is a "
            "fuzzy search; at most one retry was made on HTTP 429, and a 429 is recorded as a caveat (never as negative evidence).",
            "",
            "**Catalogue prior checks.** Planets: NASA Exoplanet Archive TAP `pscomppars` name/host substring query "
            "(<https://exoplanetarchive.ipac.caltech.edu/>). Asteroids: JPL SBDB lookup (<https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>) "
            "and MPC `get-obs` OBS80 observation summary (<https://www.minorplanetcenter.net/>); NEA is skipped for asteroids.",
            "",
            "**Deduplication and match flags.** Records from the three sources are merged when they share a normalised DOI, an "
            "arXiv identifier or a normalised title (>= 12 characters; accents, punctuation and small number words such as "
            "'two' vs '2' are folded); a merged work lists all contributing sources and prefers "
            "arXiv > OpenAlex > Crossref for shared fields. Each work is flagged `matched_title` / `matched_abstract` when the "
            "object name or an alias (spacing, Greek/LaTeX letter, parentheses variants) occurs in the retrieved title / "
            "abstract. Works are sorted by year descending then title and numbered `W1..Wn` per object.",
            "",
            "**Grounding rule - no citation, no claim.** The digest is generated deterministically from retrieved fields only. "
            "Every sentence restates retrieved counts, titles, years, authors or identifiers and carries either a `[W#]` marker "
            "(resolved in the References list to a full citation with DOI/arXiv URL and the source API) or an explicit source "
            "status, including `No prior work retrieved from <source> ...` sentences for zero-result and rate-limited sources. "
            "Snippets are verbatim sentences from the retrieved abstract/summary: the first sentence containing the object name "
            "or an alias, else the first sentence, capped at 300 characters; when a source returned no abstract the snippet is the "
            "title plus `[abstract not available from this source]`.",
            "",
            "**Negative evidence.** A source that returned zero results without an error produces a `NegativeStore` record with "
            "the exact query URL, raw empty response, SHA-256 and a completeness note; rate-limited or failed queries are recorded "
            "as evidence caveats instead.",
            "",
            explain("evidence_standard").markdown(),
            "",
            explain("caveats_general").markdown(),
        ]))

        for obj, blk in zip(object_results, object_blocks):
            lit = blk["lit"]
            cat = blk["cat"]
            ev_by_id = {e.id: e for e in (lit["evidence_records"] + blk["cat_evidence"])}
            md_parts = [
                "**Source status and queries**",
                "",
                _source_status_md(lit),
                "",
                "**Catalogue prior**",
                "",
                _catalogue_md(cat, ev_by_id),
                "",
                "**Prior-work table**",
                "",
                _prior_table_md(lit["rows"]),
                "",
                "**Grounded digest** (deterministic; every sentence is a [W#] citation or a source status)",
                "",
                lit["digest"],
                "",
                "**References** (`W#` -> full citation with DOI/arXiv URL and the source API that returned it)",
                "",
                "\n".join(f"- {r}" for r in lit["references"]) if lit["references"] else "_No references: no works were retrieved._",
            ]
            rep.section(f"Prior-work check — {obj['name']} ({obj['kind']})", "\n".join(md_parts))

        control_refs_md = ("\n".join(f"- {r}" for r in control_lit["references"]) if control_lit["references"]
                           else "_No references: no prior work was retrieved for the control._")
        rep.section(f"Negative control — {control_name}", "\n".join([
            f"The fabricated name `{control_name}` was run through the identical arXiv, OpenAlex and Crossref searches. "
            f"Source status: arXiv `{control_lit['sources_status']['arxiv']}`, OpenAlex `{control_lit['sources_status']['openalex']}`, "
            f"Crossref `{control_lit['sources_status']['crossref']}`. Negative records: "
            + (", ".join(f"`{n}`" for n in control_lit["negative_ids"]) or "none") + ".",
            "",
            "**Source status and queries**",
            "",
            _source_status_md(control_lit),
            "",
            "**Retrieved items**",
            "",
            _prior_table_md(control_lit["rows"]),
            "",
            "**Grounded digest**",
            "",
            control_lit["digest"],
            "",
            "**References**",
            "",
            control_refs_md,
        ]))

        rep.section("Negative-evidence registry", "\n".join([
            f"The {len(nstore.records)} non-detection(s) recorded in this run are listed below (full copy: `negatives.md`; "
            "raw empty responses: `negatives_raw/`). Each record stores the exact query URL, query parameters, raw response "
            "and SHA-256, plus a completeness note describing what the non-detection does and does not imply.",
            "",
            nstore.markdown(detailed=True),
        ]))

        interp_lines: list[str] = []
        for obj, blk in zip(object_results, object_blocks):
            cat = blk["cat"]
            lit = blk["lit"]
            if obj["kind"] == "asteroid":
                sbdb = cat.get("jpl_sbdb") or {}
                mpc = cat.get("mpc") or {}
                if sbdb.get("status") == "ok" and sbdb.get("object"):
                    o = sbdb["object"]
                    cat_s = (f"JPL SBDB lists it as **{o.get('fullname')}** (orbit class {o.get('orbit_class')}, H = {o.get('H')}, "
                             f"diameter = {o.get('diameter')} {o.get('diameter_units') or ''})".strip())
                else:
                    cat_s = f"JPL SBDB lookup status `{sbdb.get('status')}`"
                if mpc.get("status") == "ok" and mpc.get("summary"):
                    s = mpc["summary"]
                    cat_s += (f"; the MPC archive holds {s['n_observations']} OBS80 observation line(s) spanning {s['earliest_date']} "
                              f"to {s['latest_date']}")
                elif mpc.get("status") == "empty":
                    cat_s += "; MPC get-obs returned zero observations (negative evidence)"
            else:
                nea = cat.get("exoplanet_archive") or {}
                if nea.get("matches"):
                    m0 = nea["matches"][0]
                    cat_s = (f"NASA Exoplanet Archive `pscomppars` lists **{m0.get('pl_name')}** around {m0.get('hostname')} "
                             f"(P = {_fmt(m0.get('pl_orbper'), 7)} d, Rp = {_fmt(m0.get('pl_rade'), 6)} R_earth, depth = "
                             f"{_fmt(m0.get('pl_trandep'), 6)} %, discovered by {m0.get('disc_facility')} via {m0.get('discoverymethod')}"
                             + ("" if nea.get("exact_name_match") else "; note: no exact planet-name match, substring only") + ")")
                else:
                    cat_s = f"NASA Exoplanet Archive `pscomppars` returned no matching confirmed planet (status `{nea.get('status')}`)"
            lit_s = (f"{lit['counts']['unique_works']} unique works retrieved, {lit['counts']['matched_title']} mentioning the object "
                     f"in the title and {lit['counts']['matched_abstract']} in the abstract/summary")
            if lit["rows"]:
                dated = [w for w in lit["rows"] if (w.get("matched_title") or w.get("matched_abstract")) and isinstance(w.get("year"), int)]
                if dated:
                    e = min(dated, key=lambda w: (w["year"], pl.normalize_title(w.get("title")), w["id"]))
                    l = max(dated, key=lambda w: (w["year"], pl.normalize_title(w.get("title")), w["id"]))
                    lit_s += (f"; earliest dated matching work {e['year']} ({e.get('first_author')}) [{e['id']}], most recent "
                              f"{l['year']} ({l.get('first_author')}) [{l['id']}]")
            status_bits = ", ".join(f"{pl.SOURCE_LABELS[s]} `{lit['sources_status'][s]}`" for s in pl.SOURCE_ORDER)
            if obj["catalogue_prior_found"] and obj["prior_work_found"]:
                verdict_s = "**Already known** on both catalogue and literature evidence - any novelty claim would be unfounded."
            elif obj["catalogue_prior_found"] or obj["prior_work_found"]:
                verdict_s = "**Prior evidence exists** in one of the two checks; see the digest and catalogue table above."
            else:
                verdict_s = ("**No prior work retrieved** from these sources - this is not proof of novelty (metadata search only; "
                             "zero results are recorded as negative evidence).")
            interp_lines.append(f"- **{obj['name']}:** {cat_s}. Literature: {lit_s} (source status: {status_bits}). {verdict_s}")
        if control_prior:
            interp_lines.append(f"- **Control `{control_name}`:** unexpectedly matched {control_lit['counts']['matched_any']} "
                                "work(s); the not-found path needs investigation.")
        else:
            interp_lines.append(
                f"- **Control `{control_name}`:** {control_lit['counts']['unique_works']} retrieved records, "
                f"{control_lit['counts']['matched_any']} mentioning the control string (source status: "
                + ", ".join(f"{pl.SOURCE_LABELS[s]} `{control_lit['sources_status'][s]}`" for s in pl.SOURCE_ORDER)
                + "). The not-found path is validated: zero-result sources are recorded as negative evidence and every "
                "zero-result/failed source gets an explicit 'No prior work retrieved from <source>' sentence."
            )
        interp_lines.append(
            "- **How to use this for a new candidate:** run the same check on the candidate name. A non-zero `matched_title` count "
            "or a catalogue match means the object is already known; a zero count is a recorded non-detection of these metadata "
            "queries, not evidence of novelty. Follow up with ADS full-text search and a dedicated orbit/position cross-match "
            "before making any claim."
        )
        rep.section("Interpretation for astronomers", "\n".join(interp_lines))

        rep.limitations([
            "Metadata search only: arXiv titles/abstracts, OpenAlex titles plus reconstructed abstracts (OpenAlex itself searches full text, but only title and abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text, tables or figures are not detected; ADS full-text search was not available (no ADS token).",
            "arXiv, OpenAlex and Crossref cover different literatures: arXiv is preprint-heavy, OpenAlex mixes journals and preprints with variable abstract coverage, and Crossref indexes DOI metadata only (no abstracts in the selected fields) and returns fuzzy bibliographic matches.",
            "Name ambiguity: 'pi Men c' collides with medical/other papers in OpenAlex and Crossref, and '(433) Eros' or 'WASP-39 b' can appear in unrelated contexts. The matched_title / matched_abstract flags are lexical (name or alias as a whole word/phrase) and do not by themselves prove a paper is about the same physical object; unrelated retrieved records are kept in the table but excluded from prior work.",
            "Alias coverage is limited to spacing, Greek/LaTeX letter and parentheses variants; other catalogue designations (e.g. HD 39091 c for pi Men c) are not matched automatically.",
            "Rate limits: arXiv requests are spaced by 3 s; OpenAlex shares a free daily budget without an API key and may return HTTP 429 (retried after 5 s and 15 s); Crossref may return HTTP 429 (at most one retry). A persistent rate limit is recorded as a caveat and leaves that source's status as rate_limited, not zero results.",
            "Per-source result lists are capped at max_results, so counts are 'returned', not total matches; arXiv relevance ranking is used as returned and Crossref ranking is fuzzy.",
            "Catalogue checks are name-substring queries: NASA Exoplanet Archive pscomppars holds confirmed planets only; SBDB and MPC confirm prior identification of asteroids but say nothing about the literature; MPC observation lines are summarised (count and date span), not reproduced.",
            "A zero-result search is a documented non-detection at run time, not proof that no prior work exists; each source's index and coverage change over time.",
        ])
        rep.reproduction([
            "`python -u projects/literature_prior/run.py` (add `--offline` to reuse cached HTTP responses; `--objects`, `--max-results` and `--control-name` override the defaults).",
            "`python -m pytest projects/literature_prior/tests -q` runs synthetic parser, dedupe, snippet, digest-grounding and export tests (plus an optional cached-real-data test).",
            "`python -u scripts/replay_run.py --project literature_prior` re-executes this run from `evidence_raw/` only and compares `results.json` field by field.",
            "`python scripts/verify_evidence.py --project literature_prior` re-hashes every stored raw evidence and negative-evidence file.",
        ])

        source_keys: list[str] = []
        for rec in store.records:
            if rec.source_key not in source_keys:
                source_keys.append(rec.source_key)
        order = ["arxiv", "openalex", "crossref", "exoplanet_archive", "jpl_sbdb", "mpc"]
        source_keys = sorted(source_keys, key=lambda k: (order.index(k) if k in order else len(order), k))

        results = {
            "project": PROJECT,
            "objects": object_results,
            "control": control_result,
            "negatives_count": len(nstore.records),
            "verdict": "literature_prior_check_completed",
            "artifacts": {
                "prior_works_csv": "artifacts/prior_works.csv",
                "prior_works_json": "artifacts/prior_works.json",
                "chart": "artifacts/literature_prior.png" if chart_ok else None,
            },
            "source_keys": source_keys,
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("verdict", "literature_prior_check_completed")
        rep.add_json("findings_rows", findings_rows)
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why=(
                "The report must let an astronomer audit every statement of prior work without trusting the pipeline: the "
                "grounded digest cites [W#] works, the references give DOI/arXiv links and source APIs, the catalogue tables cite "
                "their evidence, the negative-evidence registry is embedded, and the full evidence register (exact query URLs, "
                "retrieval times, raw files and SHA-256 hashes) is appended."
            ),
            how=(
                "ReportBuilder writes report.md, report.json and copies the report to reports/literature_prior.md; results.json "
                "holds the per-object statuses, counts, works, digest, references, catalogue matches, control results and "
                "negative ids; nstore.markdown() is embedded as the negative-evidence registry section."
            ),
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "negatives": "negatives.md", "prior_works_csv": "artifacts/prior_works.csv"},
            result={"verdict": "literature_prior_check_completed", "objects": len(object_results),
                    "negatives": len(nstore.records), "evidence_items": len(store.records)},
            interpretation=(
                f"The report covers {len(object_results)} object(s), the negative control '{control_name}', "
                f"{len(store.records)} evidence items and {len(nstore.records)} negative-evidence record(s)."
            ),
            caveats=[
                "The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.",
                "Digest and interpretation text is generated from retrieved values; if the sources change, re-run rather than editing the report.",
            ],
            evidence=store.records,
            explanation_keys=["evidence_standard"],
        )

        log.finish(
            "completed",
            summary=(
                f"Literature-prior check completed for {len(object_results)} object(s) and control '{control_name}': "
                f"{total_unique} unique works retrieved, {total_matched} mentioning their object; "
                f"{len(nstore.records)} zero-result search(es) recorded as negative evidence; {len(store.records)} evidence items."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "negatives": "negatives.md", "prior works CSV": "artifacts/prior_works.csv",
                       "prior works JSON": "artifacts/prior_works.json",
                       "chart": "artifacts/literature_prior.png" if chart_ok else None},
            next_steps=[
                "Repeat with ADS full-text search (requires an ADS token) to cover papers that mention an object only in the body text.",
                "Add an OpenAlex API key to avoid the shared free daily budget and HTTP 429 responses.",
                "For new candidates, add positional cross-matching (Gaia/Legacy/Exoplanet Archive cone search) so that name ambiguity is resolved by sky position.",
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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="use only cached HTTP responses")
    ap.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
    ap.add_argument("--no-console", action="store_true")
    ap.add_argument("--objects", default=DEFAULT_OBJECTS,
                    help=f"comma-separated object names (default: {DEFAULT_OBJECTS!r})")
    ap.add_argument("--max-results", type=int, default=DEFAULT_MAX_RESULTS,
                    help=f"max results per source per object (default: {DEFAULT_MAX_RESULTS})")
    ap.add_argument("--control-name", default=DEFAULT_CONTROL,
                    help=f"non-existent control name (default: {DEFAULT_CONTROL!r})")
    args = ap.parse_args(argv)
    run(args.run_id, offline=args.offline, console=not args.no_console, objects=args.objects,
        max_results=args.max_results, control_name=args.control_name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
