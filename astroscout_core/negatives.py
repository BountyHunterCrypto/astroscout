"""Negative-evidence registry: non-detections recorded with their exact search footprints.

Astronomers routinely record what they detect but rarely record, in a reusable
machine-readable form, what they *did not* detect and how hard they looked.
This module makes non-detections first-class evidence:

* every :class:`NegativeRecord` stores the exact query URL, the search centre,
  radius, epoch/date and the number of results (must be 0), together with a
  byte-exact copy of the raw (empty) response and its SHA-256;
* a ``completeness_note`` explains what the non-detection does and does not
  imply (e.g. "catalog is complete to G=21; source is fainter", "coadd has no
  contemporaneous exposure", "catalogue has no all-sky coverage here");
* a ``caveat`` states the limits of the search (catalogue version, sensitivity,
  footprint, selection function);
* citations for the catalogue/source are attached automatically from
  ``astroscout_core.citations.SOURCE_CITATIONS``.

Records get identifiers ``NEG-<PREFIX>-NNNN`` and are written to
``negatives.json``, ``negatives.jsonl`` and ``negatives.md`` in the run
directory, alongside ``negatives_raw/`` with the raw response copies.
``scripts/build_negative_registry.py`` aggregates these across runs into
``reports/negative_evidence_registry.md``.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .citations import citations_for_source, get_ref, refs_markdown
from .config import PROJECT_PREFIXES, ROOT, ensure_dir, rel, slugify, utc_now
from .net import HttpResponse
from .provenance import source as get_source
from .util import md_table, sha256_bytes, to_jsonable


@dataclass
class NegativeRecord:
    id: str
    project: str
    question: str
    catalogue: str
    source_key: str
    source_name: str
    source_url: str
    query_url: str | None = None
    query: Any = None
    search_center: dict[str, Any] | None = None
    search_radius_arcsec: float | None = None
    epoch_or_date: str | None = None
    n_results: int = 0
    retrieved_at_utc: str | None = None
    status_code: int | None = None
    from_cache: bool = False
    stale_reason: str | None = None
    raw_file: str | None = None
    sha256: str | None = None
    bytes: int | None = None
    content_type: str | None = None
    excerpt: str | None = None
    completeness_note: str | None = None
    interpretation: str | None = None
    caveats: str | None = None
    links: list[str] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    recorded_at_utc: str = field(default_factory=utc_now)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def link_md(self) -> str:
        if self.query_url:
            return f"[{self.id}]({self.query_url})"
        return f"[{self.id}]({self.source_url})"


class NegativeStore:
    """Collects non-detection records for one run directory."""

    def __init__(self, project: str, run_dir: str | Path, prefix: str | None = None,
                 logger: Any = None, base_dir: str | Path | None = None):
        self.project = project
        self.prefix = prefix or PROJECT_PREFIXES.get(project, project[:4].upper())
        self.run_dir = Path(run_dir)
        self.base_dir = Path(base_dir) if base_dir is not None else ROOT
        self.raw_dir = ensure_dir(self.run_dir / "negatives_raw")
        self.logger = logger
        self.records: list[NegativeRecord] = []
        self._counter = 0

    def add(
        self,
        question: str,
        catalogue: str,
        source: str,
        *,
        n_results: int = 0,
        response: HttpResponse | None = None,
        raw_bytes: bytes | None = None,
        raw_name: str | None = None,
        query_url: str | None = None,
        query: Any = None,
        search_center: dict[str, Any] | None = None,
        search_radius_arcsec: float | None = None,
        epoch_or_date: str | None = None,
        excerpt: str | None = None,
        completeness_note: str | None = None,
        interpretation: str | None = None,
        caveats: str | None = None,
        links: list[str] | None = None,
        tags: list[str] | None = None,
        citations: list[str] | None = None,
    ) -> NegativeRecord:
        """Record a non-detection. ``n_results`` must be 0 (use evidence, not this store, for detections)."""
        if int(n_results) != 0:
            raise ValueError(f"NegativeStore.add requires n_results == 0 (got {n_results}); record detections as evidence instead")
        if not completeness_note:
            raise ValueError("NegativeStore.add requires a completeness_note explaining what the non-detection implies")
        src = get_source(source)
        self._counter += 1
        nid = f"NEG-{self.prefix}-{self._counter:04d}"
        cite_keys = list(citations) if citations is not None else citations_for_source(src.key)
        for k in cite_keys:
            get_ref(k)

        raw_file = None
        digest = None
        nbytes = None
        content_type = None
        retrieved_at = None
        status_code = None
        from_cache = False
        stale_reason = None
        qurl = query_url

        data: bytes | None = None
        name_hint = raw_name
        if response is not None:
            data = response.content
            qurl = query_url or response.request_url or response.url
            retrieved_at = response.retrieved_at
            status_code = response.status_code
            from_cache = response.from_cache
            stale_reason = response.stale_reason
            content_type = response.content_type or None
            if name_hint is None:
                name_hint = (response.url or "response").split("?")[0].rstrip("/").split("/")[-1] or "response"
        elif raw_bytes is not None:
            data = raw_bytes
            name_hint = name_hint or "response.bin"
        if data is not None:
            hint = slugify(name_hint or "response", 70)
            if "." not in hint:
                hint += ".json" if (content_type and "json" in content_type) else ".bin"
            dest = self.raw_dir / f"{nid}_{hint}"
            dest.write_bytes(data)
            raw_file = rel(dest, self.base_dir)
            digest = sha256_bytes(data)
            nbytes = len(data)
            if retrieved_at is None:
                retrieved_at = utc_now()

        rec = NegativeRecord(
            id=nid,
            project=self.project,
            question=question,
            catalogue=catalogue,
            source_key=src.key,
            source_name=src.name,
            source_url=src.url,
            query_url=qurl,
            query=to_jsonable(query),
            search_center=to_jsonable(search_center),
            search_radius_arcsec=search_radius_arcsec,
            epoch_or_date=epoch_or_date,
            n_results=0,
            retrieved_at_utc=retrieved_at,
            status_code=status_code,
            from_cache=from_cache,
            stale_reason=stale_reason,
            raw_file=raw_file,
            sha256=digest,
            bytes=nbytes,
            content_type=content_type,
            excerpt=excerpt,
            completeness_note=completeness_note,
            interpretation=interpretation,
            caveats=caveats,
            links=list(links or []),
            citations=cite_keys,
            tags=list(tags or []),
        )
        self.records.append(rec)
        if self.logger is not None:
            self.logger.debug(f"negative {nid}: {catalogue} — {question}")
        return rec

    def ids(self) -> list[str]:
        return [r.id for r in self.records]

    # ------------------------------------------------------------------ rendering
    def markdown(self, detailed: bool = True) -> str:
        if not self.records:
            return "_No negative results recorded._"
        if not detailed:
            rows = []
            for r in self.records:
                c = r.search_center or {}
                pos = f"{c.get('ra')}, {c.get('dec')}" if c.get("ra") is not None else "—"
                rad = f"{r.search_radius_arcsec:g}" if r.search_radius_arcsec is not None else "—"
                rows.append([r.id, r.catalogue, pos, rad, r.question,
                             f"[{r.source_name}]({r.query_url or r.source_url})", r.retrieved_at_utc or ""])
            return md_table(["ID", "Catalogue", "Search centre (RA, Dec)", "Radius (arcsec)", "Non-detection", "Source / query link", "Retrieved (UTC)"], rows)
        out: list[str] = []
        for r in self.records:
            out.append(f"### {r.id} — {r.catalogue}: {r.question}")
            out.append("")
            out.append(f"- **Catalogue / source:** {r.source_name} ({r.source_url})")
            if r.citations:
                out.append(f"- **Citations:** {refs_markdown(r.citations)}")
            c = r.search_center or {}
            if c:
                out.append(f"- **Search centre:** RA {c.get('ra')}, Dec {c.get('dec')} ({c.get('frame', 'ICRS')})"
                           + (f" · radius {r.search_radius_arcsec:g} arcsec" if r.search_radius_arcsec is not None else ""))
            elif r.search_radius_arcsec is not None:
                out.append(f"- **Search radius:** {r.search_radius_arcsec:g} arcsec")
            if r.epoch_or_date:
                out.append(f"- **Epoch / date of search:** {r.epoch_or_date}")
            out.append(f"- **Results returned:** {r.n_results}")
            if r.query_url:
                out.append(f"- **Exact query URL:** <{r.query_url}>")
            if r.query:
                q = r.query if isinstance(r.query, str) else json.dumps(to_jsonable(r.query), ensure_ascii=False)
                out.append(f"- **Query parameters:** `{q[:700]}`")
            if r.retrieved_at_utc:
                out.append(f"- **Retrieved (UTC):** {r.retrieved_at_utc}"
                           + (f" *(served from cache; live refresh failed: {r.stale_reason})*" if r.from_cache and r.stale_reason else ""))
            if r.raw_file:
                out.append(f"- **Raw empty response:** `{r.raw_file}` · {r.bytes:,} bytes · SHA-256 `{r.sha256}`")
            if r.excerpt:
                out.append(f"- **Excerpt:** `{r.excerpt[:400]}`")
            if r.completeness_note:
                out.append(f"- **Completeness note (what this non-detection implies):** {r.completeness_note}")
            if r.interpretation:
                out.append(f"- **Interpretation:** {r.interpretation}")
            if r.caveats:
                out.append(f"- **Caveats:** {r.caveats}")
            if r.links:
                out.append("- **Links:** " + " · ".join(f"<{u}>" for u in r.links))
            out.append("")
        return "\n".join(out).rstrip()

    def save(self) -> dict[str, Any]:
        payload = {
            "project": self.project,
            "prefix": self.prefix,
            "generated_at_utc": utc_now(),
            "count": len(self.records),
            "records": [to_jsonable(r.as_dict()) for r in self.records],
        }
        (self.run_dir / "negatives.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        with open(self.run_dir / "negatives.jsonl", "w", encoding="utf-8") as fh:
            for r in self.records:
                fh.write(json.dumps(to_jsonable(r.as_dict()), ensure_ascii=False) + "\n")
        md = [
            f"# Negative-evidence registry — {self.project}",
            "",
            f"Run directory: `{rel(self.run_dir, self.base_dir)}` · {len(self.records)} non-detection(s) · generated {payload['generated_at_utc']}",
            "",
            "Each item records a search that returned **zero** results, with its exact query URL, search centre/radius, "
            "a byte-exact copy of the raw empty response (in `negatives_raw/`) and its SHA-256, plus a completeness note "
            "stating what the non-detection does and does not imply.",
            "",
            "## Summary table",
            "",
            self.markdown(detailed=False),
            "",
            "## Full negative-evidence records",
            "",
            self.markdown(detailed=True),
            "",
        ]
        (self.run_dir / "negatives.md").write_text("\n".join(md), encoding="utf-8")
        return payload

    def verify(self, base_dir: str | Path | None = None) -> list[dict[str, Any]]:
        from .util import sha256_file

        base = Path(base_dir) if base_dir is not None else self.base_dir
        results = []
        for r in self.records:
            if not r.raw_file:
                results.append({"id": r.id, "status": "no-raw-file", "ok": True})
                continue
            p = base / r.raw_file
            if not p.exists():
                results.append({"id": r.id, "status": "MISSING", "ok": False, "path": str(p)})
                continue
            actual = sha256_file(p)
            ok = actual == r.sha256
            results.append({"id": r.id, "status": "ok" if ok else "HASH-MISMATCH", "ok": ok, "path": r.raw_file,
                            "expected": r.sha256, "actual": actual})
        return results
