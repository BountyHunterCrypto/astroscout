"""Evidence store: every external fact with URL, timestamp, raw bytes and SHA-256.

An :class:`EvidenceRecord` is created for every query result a pipeline relies
on.  The raw response is copied byte-for-byte into ``<run_dir>/evidence_raw/``
so the evidence is self-contained inside the run directory (and inside the git
repository), independent of the HTTP cache.

Identifiers look like ``EV-TESS-0001``: ``EV-`` + project prefix + sequence.
Reports and logs cite these identifiers inline, and ``evidence.md`` contains the
full, human-readable register.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .citations import citations_for_source, get_ref, refs_markdown
from .config import PROJECT_PREFIXES, ROOT, ensure_dir, rel, slugify, utc_now
from .net import HttpResponse
from .provenance import SOURCES, source as get_source
from .util import md_table, sha256_bytes, sha256_file, to_jsonable


@dataclass
class EvidenceRecord:
    id: str
    project: str
    claim: str
    source_key: str
    source_name: str
    source_url: str
    query_url: str | None = None
    request_url: str | None = None   # URL actually requested (before redirects), used by replay
    query: Any = None
    doi: str | None = None
    citation: str | None = None
    retrieved_at_utc: str | None = None
    status_code: int | None = None
    from_cache: bool = False
    stale_reason: str | None = None
    raw_file: str | None = None
    sha256: str | None = None
    bytes: int | None = None
    content_type: str | None = None
    excerpt: str | None = None
    interpretation: str | None = None
    caveats: str | None = None
    links: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)   # citation keys from astroscout_core.citations
    recorded_at_utc: str = field(default_factory=utc_now)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def link_md(self) -> str:
        """Compact inline citation used in reports."""
        if self.query_url:
            return f"[{self.id}]({self.query_url})"
        return f"[{self.id}]({self.source_url})"


class EvidenceStore:
    def __init__(self, project: str, run_dir: str | Path, prefix: str | None = None,
                 logger: Any = None, base_dir: str | Path | None = None):
        self.project = project
        self.prefix = prefix or PROJECT_PREFIXES.get(project, project[:4].upper())
        self.run_dir = Path(run_dir)
        self.base_dir = Path(base_dir) if base_dir is not None else ROOT
        self.raw_dir = ensure_dir(self.run_dir / "evidence_raw")
        self.logger = logger
        self.records: list[EvidenceRecord] = []
        self._counter = 0
        self._jsonl_path = self.run_dir / "evidence.jsonl"
        if self._jsonl_path.exists():
            self._jsonl_path.unlink()

    # ------------------------------------------------------------------ add
    def add(
        self,
        claim: str,
        source: str,
        *,
        url: str | None = None,
        query: Any = None,
        response: HttpResponse | None = None,
        raw_path: str | Path | None = None,
        raw_bytes: bytes | None = None,
        raw_name: str | None = None,
        excerpt: str | None = None,
        interpretation: str | None = None,
        caveats: str | None = None,
        links: list[str] | None = None,
        doi: str | None = None,
        citation: str | None = None,
        tags: list[str] | None = None,
        source_url: str | None = None,
        citations: list[str] | None = None,
    ) -> EvidenceRecord:
        """Record an evidence item and return it.

        Provide exactly one of *response*, *raw_path*, *raw_bytes* (or none for
        a pure citation).  The raw bytes are copied into ``evidence_raw/`` and
        hashed.  ``citations`` defaults to the references registered for the
        evidence source in ``astroscout_core.citations.SOURCE_CITATIONS``.
        """
        src = get_source(source)
        self._counter += 1
        evid = f"EV-{self.prefix}-{self._counter:04d}"
        if citations is None:
            cite_keys = citations_for_source(src.key)
        else:
            cite_keys = list(citations)
        for _k in cite_keys:
            get_ref(_k)  # validate citation keys early

        raw_file: str | None = None
        digest: str | None = None
        nbytes: int | None = None
        content_type: str | None = None
        retrieved_at: str | None = None
        status_code: int | None = None
        from_cache = False
        stale_reason: str | None = None
        query_url = url
        request_url: str | None = None

        data: bytes | None = None
        name_hint = raw_name
        if response is not None:
            data = response.content
            query_url = url or response.url
            request_url = response.request_url or response.url
            retrieved_at = response.retrieved_at
            status_code = response.status_code
            from_cache = response.from_cache
            stale_reason = response.stale_reason
            content_type = response.content_type or None
            if name_hint is None:
                path_part = (response.url or "response").split("?")[0].rstrip("/").split("/")[-1] or "response"
                name_hint = path_part
        elif raw_path is not None:
            p = Path(raw_path)
            data = p.read_bytes()
            if name_hint is None:
                name_hint = p.name
        elif raw_bytes is not None:
            data = raw_bytes
            if name_hint is None:
                name_hint = "response.bin"

        if data is not None:
            # Keep the extension, prefix with the evidence id for readability.
            hint = slugify(name_hint or "response", 70)
            if "." not in hint:
                ext = _guess_ext(content_type)
                hint = hint + ext
            dest = self.raw_dir / f"{evid}_{hint}"
            dest.write_bytes(data)
            raw_file = rel(dest, self.base_dir)
            digest = sha256_bytes(data)
            nbytes = len(data)
            if retrieved_at is None:
                # locally supplied raw file: timestamp when it entered evidence
                retrieved_at = utc_now()

        rec = EvidenceRecord(
            id=evid,
            project=self.project,
            claim=claim,
            source_key=src.key,
            source_name=src.name,
            source_url=source_url or src.url,
            query_url=query_url,
            request_url=request_url,
            query=to_jsonable(query),
            doi=doi or src.doi,
            citation=citation or src.citation,
            retrieved_at_utc=retrieved_at,
            status_code=status_code,
            from_cache=from_cache,
            stale_reason=stale_reason,
            raw_file=raw_file,
            sha256=digest,
            bytes=nbytes,
            content_type=content_type,
            excerpt=(excerpt[:1500] if isinstance(excerpt, str) and len(excerpt) > 1500 else excerpt),
            interpretation=interpretation,
            caveats=caveats,
            links=list(links or []),
            tags=list(tags or []),
            citations=cite_keys,
        )
        self.records.append(rec)
        with open(self._jsonl_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(to_jsonable(rec.as_dict()), ensure_ascii=False) + "\n")
        if self.logger is not None:
            self.logger.debug(f"evidence {evid}: {claim}")
        return rec

    def get(self, evid: str) -> EvidenceRecord:
        for r in self.records:
            if r.id == evid:
                return r
        raise KeyError(evid)

    def ids(self) -> list[str]:
        return [r.id for r in self.records]

    def ensure_citations(self) -> int:
        """Attach the source's registered citations to any record that lacks them.

        Used when loading evidence written before the citation registry existed
        (e.g. by ``scripts/refresh_reports.py``). Returns the number of records
        updated.
        """
        changed = 0
        for r in self.records:
            if not r.citations:
                keys = citations_for_source(r.source_key)
                for k in keys:
                    get_ref(k)
                if keys:
                    r.citations = keys
                    changed += 1
        return changed

    def ensure_request_urls(self) -> int:
        """Populate ``request_url`` for records written before that field existed.

        Redirected downloads (e.g. MAST -> S3) stored the final URL in
        ``query_url`` and the originally requested URL in ``query['download_url']``;
        everything else was requested at ``query_url``.
        """
        changed = 0
        for r in self.records:
            if not r.request_url:
                q = r.query
                if isinstance(q, dict) and isinstance(q.get("download_url"), str):
                    r.request_url = q["download_url"]
                else:
                    r.request_url = r.query_url
                changed += 1
        return changed

    # ------------------------------------------------------------------ rendering
    def markdown(self, detailed: bool = True) -> str:
        if not self.records:
            return "_No evidence recorded._"
        if not detailed:
            rows = [[r.id, r.claim, f"[{r.source_name}]({r.query_url or r.source_url})",
                     r.retrieved_at_utc or "", (r.sha256 or "")[:12]] for r in self.records]
            return md_table(["ID", "Claim", "Source / query link", "Retrieved (UTC)", "SHA-256 (short)"], rows)
        out: list[str] = []
        for r in self.records:
            out.append(f"### {r.id} — {r.claim}")
            out.append("")
            out.append(f"- **Source:** {r.source_name}" + (f" — {r.citation}" if r.citation else ""))
            if r.doi:
                out.append(f"- **DOI:** [{r.doi}](https://doi.org/{r.doi})")
            if r.citations:
                out.append(f"- **Citations for this data/source:** {refs_markdown(r.citations)}")
            out.append(f"- **Landing page:** <{r.source_url}>")
            if r.request_url and r.request_url != r.query_url:
                out.append(f"- **Request URL (before redirects):** <{r.request_url}>")
            if r.query_url:
                out.append(f"- **Exact query / download URL:** <{r.query_url}>")
            if r.query:
                q = r.query if isinstance(r.query, str) else json.dumps(to_jsonable(r.query), ensure_ascii=False)
                if len(q) > 700:
                    q = q[:697] + "…"
                out.append(f"- **Query parameters:** `{q}`")
            if r.retrieved_at_utc:
                out.append(f"- **Retrieved (UTC):** {r.retrieved_at_utc}"
                           + (f" *(served from cache; live refresh failed: {r.stale_reason})*" if r.from_cache and r.stale_reason else ""))
            if r.status_code is not None:
                out.append(f"- **HTTP status:** {r.status_code}")
            if r.raw_file:
                out.append(f"- **Raw response (byte-exact copy):** `{r.raw_file}` · {r.bytes:,} bytes · `{r.content_type or 'unknown'}`")
                out.append(f"- **SHA-256:** `{r.sha256}`")
            if r.excerpt:
                out.append(f"- **Excerpt from the raw response:** `{r.excerpt}`")
            if r.interpretation:
                out.append(f"- **Interpretation (why this is evidence):** {r.interpretation}")
            if r.caveats:
                out.append(f"- **Caveats:** {r.caveats}")
            extra = list(r.links)
            out.append("- **Links:** " + " · ".join([f"<{u}>" for u in ([r.query_url] if r.query_url else []) + extra if u]))
            out.append("")
        return "\n".join(out).rstrip()

    def save(self) -> dict[str, Any]:
        """Write evidence.json, evidence.md and return the summary dict."""
        self.ensure_citations()
        self.ensure_request_urls()
        payload = {
            "project": self.project,
            "prefix": self.prefix,
            "generated_at_utc": utc_now(),
            "count": len(self.records),
            "records": [to_jsonable(r.as_dict()) for r in self.records],
        }
        (self.run_dir / "evidence.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        # keep the JSON-lines register in sync with the in-memory records
        with open(self._jsonl_path, "w", encoding="utf-8") as fh:
            for rec in self.records:
                fh.write(json.dumps(to_jsonable(rec.as_dict()), ensure_ascii=False) + "\n")
        md = [
            f"# Evidence register — {self.project}",
            "",
            f"Run directory: `{rel(self.run_dir, self.base_dir)}` · {len(self.records)} evidence items · generated {payload['generated_at_utc']}",
            "",
            "Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. "
            "The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.",
            "",
            "## Summary table",
            "",
            self.markdown(detailed=False),
            "",
            "## Full evidence records",
            "",
            self.markdown(detailed=True),
            "",
        ]
        (self.run_dir / "evidence.md").write_text("\n".join(md), encoding="utf-8")
        return payload

    # ------------------------------------------------------------------ verification
    def verify(self, base_dir: str | Path | None = None) -> list[dict[str, Any]]:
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
            ok = (actual == r.sha256)
            results.append({"id": r.id, "status": "ok" if ok else "HASH-MISMATCH", "ok": ok,
                            "path": r.raw_file, "expected": r.sha256, "actual": actual})
        return results


def _guess_ext(content_type: str | None) -> str:
    ct = (content_type or "").lower()
    if "json" in ct:
        return ".json"
    if "fits" in ct:
        return ".fits"
    if "csv" in ct:
        return ".csv"
    if "html" in ct:
        return ".html"
    if "xml" in ct or "votable" in ct:
        return ".xml"
    if "parquet" in ct:
        return ".parquet"
    if "zip" in ct:
        return ".zip"
    if ct.startswith("text/"):
        return ".txt"
    return ".bin"
