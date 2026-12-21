"""Evidence-backed Markdown + JSON report builder for every AstroScout pipeline."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .citations import project_citations, project_citations_markdown
from .config import REPORTS_DIR, ROOT, ensure_dir, rel, utc_now
from .evidence import EvidenceStore
from .provenance import SOURCES, sources_markdown
from .util import md_table, to_jsonable


class ReportBuilder:
    def __init__(self, project: str, title: str, run_dir: str | Path, logger: Any,
                 evidence: EvidenceStore, *, base_dir: str | Path | None = None,
                 repo_url: str = "https://github.com/BountyHunterCrypto/astroscout"):
        self.project = project
        self.title = title
        self.run_dir = Path(run_dir)
        self.logger = logger
        self.evidence = evidence
        self.base_dir = Path(base_dir) if base_dir is not None else ROOT
        self.repo_url = repo_url
        self.summary_md: str = ""
        self.sections: list[dict[str, Any]] = []
        self.limitations_list: list[str] = []
        self.repro_steps: list[str] = []
        self.findings_rows: list[list[Any]] = []
        self.findings_headers: list[str] = []
        self.extra_json: dict[str, Any] = {}

    # ------------------------------------------------------------------ content
    def summary(self, md: str) -> None:
        self.summary_md = md.strip()

    def section(self, title: str, md: str, level: int = 2) -> None:
        self.sections.append({"title": title, "markdown": md.strip(), "level": level})

    def key_values(self, mapping: dict[str, Any]) -> str:
        return "\n".join(f"- **{k}:** {v}" for k, v in mapping.items())

    def table(self, headers: list[str], rows: list[list[Any]]) -> str:
        return md_table(headers, rows)

    def findings_table(self, headers: list[str], rows: list[list[Any]]) -> None:
        self.findings_headers = headers
        self.findings_rows = rows

    def limitations(self, items: list[str]) -> None:
        self.limitations_list = list(items)

    def reproduction(self, steps: list[str]) -> None:
        self.repro_steps = list(steps)

    def add_json(self, key: str, value: Any) -> None:
        self.extra_json[key] = to_jsonable(value)

    # ------------------------------------------------------------------ write
    def write(self, results: dict[str, Any] | None = None) -> Path:
        self.evidence.save()
        used_keys = {r.source_key for r in self.evidence.records}
        # also include sources explicitly linked in the results payload
        for k in (results or {}).get("source_keys", []) or []:
            used_keys.add(k)
        now = utc_now()
        run_rel = rel(self.run_dir, self.base_dir)
        lines: list[str] = [
            f"# {self.title}",
            "",
            f"**Project:** `{self.project}` · **Run:** `{run_rel}` · **Generated (UTC):** {now}",
            "",
            f"**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)",
            "",
            "## Summary",
            "",
            self.summary_md or "_No summary provided._",
            "",
        ]
        if self.findings_rows:
            lines += ["## Findings at a glance", "", md_table(self.findings_headers, self.findings_rows), ""]
        for s in self.sections:
            lines += [f"{'#' * s['level']} {s['title']}", "", s["markdown"], ""]
        if self.limitations_list:
            lines += ["## Limitations and caveats", ""]
            lines += [f"- {x}" for x in self.limitations_list]
            lines.append("")
        pc = project_citations(self.project)
        lines += ["## Citations for data used and conclusions made", "", project_citations_markdown(self.project), ""]
        lines += ["## Sources and further reading", "", sources_markdown(used_keys) or "_No external sources cited._", ""]
        lines += ["## Reproducibility", "",
                  "All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into "
                  f"`{run_rel}/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be "
                  "re-verified with `python scripts/verify_evidence.py`.", ""]
        for s in self.repro_steps:
            lines.append(f"- {s}")
        lines.append("")
        lines += ["## Evidence register (full)", "",
                  "Each item below was retrieved during this run. The linked URL is the exact query or download; the raw "
                  "response copy and its SHA-256 are listed so every statement in this report can be audited.", "",
                  self.evidence.markdown(detailed=True), ""]
        report_md = "\n".join(lines).rstrip() + "\n"
        report_path = self.run_dir / "report.md"
        report_path.write_text(report_md, encoding="utf-8")

        # machine-readable report
        payload = {
            "project": self.project,
            "title": self.title,
            "run_dir": run_rel,
            "generated_at_utc": now,
            "summary": self.summary_md,
            "sections": self.sections,
            "findings": {"headers": self.findings_headers, "rows": to_jsonable(self.findings_rows)},
            "limitations": self.limitations_list,
            "reproduction": self.repro_steps,
            "citations": pc,
            "sources": [SOURCES[k].as_dict() for k in sorted(used_keys) if k in SOURCES],
            "evidence_count": len(self.evidence.records),
            "results": to_jsonable(results or {}),
            "extra": self.extra_json,
        }
        (self.run_dir / "report.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

        # latest copy for the top-level index
        ensure_dir(REPORTS_DIR)
        latest = REPORTS_DIR / f"{self.project}.md"
        shutil.copyfile(report_path, latest)
        return report_path
