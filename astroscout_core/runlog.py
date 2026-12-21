"""Astronomer-facing run log: JSONL for machines, Markdown for humans.

Every step records *what was done*, *why it matters* (astronomer explanation),
*inputs*, *outputs*, the *result*, its *interpretation*, *caveats*, and the
*evidence* identifiers and links that back it up.

The Markdown log is appended incrementally so a crash still leaves a readable
record of everything that happened up to that point.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import ROOT, PROJECT_PREFIXES, ensure_dir, rel, utc_now
from .evidence import EvidenceRecord
from .glossary import explain
from .util import md_table, to_jsonable


def _fmt_value(v: Any, indent: int = 0) -> str:
    """Render a value for the Markdown log."""
    pad = "  " * indent
    if v is None:
        return "n/a"
    if isinstance(v, str):
        return v
    if isinstance(v, (int, float, bool)):
        return str(v)
    if isinstance(v, dict):
        lines = []
        for k, val in v.items():
            if isinstance(val, (dict, list)) and val:
                lines.append(f"{pad}- **{k}:**")
                lines.append(_fmt_value(val, indent + 1))
            else:
                lines.append(f"{pad}- **{k}:** {_scalar(val)}")
        return "\n".join(lines)
    if isinstance(v, (list, tuple)):
        if not v:
            return f"{pad}(empty)"
        if all(isinstance(x, dict) for x in v) and len(v) > 1:
            # render list of records as a compact markdown table
            keys: list[str] = []
            for item in v:
                for k in item:
                    if k not in keys:
                        keys.append(k)
            rows = [[_scalar(item.get(k)) for k in keys] for item in v]
            return md_table(keys, rows)
        lines = []
        for item in v:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}- {json.dumps(to_jsonable(item), ensure_ascii=False)[:500]}")
            else:
                lines.append(f"{pad}- {_scalar(item)}")
        return "\n".join(lines)
    return str(v)


def _scalar(v: Any) -> str:
    if v is None:
        return "n/a"
    if isinstance(v, float):
        return f"{v:.6g}"
    if isinstance(v, (dict, list)):
        s = json.dumps(to_jsonable(v), ensure_ascii=False)
        return s if len(s) < 300 else s[:297] + "…"
    return str(v).replace("|", "\\|")


class RunLogger:
    def __init__(self, project: str, title: str, run_dir: str | Path, prefix: str | None = None,
                 console: bool = True, base_dir: str | Path | None = None):
        self.project = project
        self.title = title
        self.prefix = prefix or PROJECT_PREFIXES.get(project, project[:4].upper())
        self.run_dir = Path(run_dir)
        ensure_dir(self.run_dir)
        self.base_dir = Path(base_dir) if base_dir is not None else ROOT
        self.console = console
        self.started_at = utc_now()
        self.step_count = 0
        self.status = "running"
        self._md_path = self.run_dir / "log.md"
        self._jsonl_path = self.run_dir / "log.jsonl"
        self._md_path.write_text("", encoding="utf-8")
        self._jsonl_path.write_text("", encoding="utf-8")
        self._write_md([
            f"# Run log — {title}",
            "",
            f"- **Project:** `{project}` · **Run directory:** `{rel(self.run_dir, self.base_dir)}` · **Started (UTC):** {self.started_at}",
            "",
        ])

    # ------------------------------------------------------------------ internal writers
    def _write_md(self, lines: list[str]) -> None:
        with open(self._md_path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines).rstrip() + "\n")

    def _append_jsonl(self, obj: dict[str, Any]) -> None:
        with open(self._jsonl_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(to_jsonable(obj), ensure_ascii=False) + "\n")

    # ------------------------------------------------------------------ public API
    def begin(self, question: str, *, description: str | None = None, targets: Any = None,
              data_sources: Any = None, astronomer_context: str | None = None,
              explanation_keys: list[str] | None = None) -> None:
        """Record the scientific question and context at the start of a run."""
        lines = ["## 0. Scientific question and context", ""]
        lines.append(f"**Question.** {question}")
        lines.append("")
        if description:
            lines.append(description)
            lines.append("")
        if targets is not None:
            lines.append("**Targets / inputs.**")
            lines.append("")
            lines.append(_fmt_value(targets))
            lines.append("")
        if data_sources is not None:
            lines.append("**Data sources.**")
            lines.append("")
            lines.append(_fmt_value(data_sources))
            lines.append("")
        if astronomer_context:
            lines.append(f"**Why this matters (for astronomers).** {astronomer_context}")
            lines.append("")
        for k in explanation_keys or []:
            e = explain(k)
            lines.append(f"> **{e.title}.** {e.text}" + (" " + " ".join(f"<{r}>" for r in e.refs) if e.refs else ""))
            lines.append("")
        self._write_md(lines)
        self._append_jsonl({"type": "run_started", "project": self.project, "title": self.title,
                            "started_at_utc": self.started_at, "question": question, "targets": to_jsonable(targets),
                            "data_sources": to_jsonable(data_sources)})
        if self.console:
            print(f"[{self.project}] {self.title}\n  Q: {question}")

    def step(self, key: str, action: str, *, why: str, how: str | None = None, inputs: Any = None,
             outputs: Any = None, result: Any = None, interpretation: str | None = None,
             evidence: list[Any] | None = None, links: list[str] | None = None,
             caveats: Any = None, astronomer_notes: str | None = None,
             explanation_keys: list[str] | None = None, level: str = "info") -> int:
        """Append a fully explained step to the log. Returns the step number."""
        self.step_count += 1
        n = self.step_count
        ts = utc_now()
        ev_ids: list[str] = []
        ev_links: list[tuple[str, str]] = []
        for e in evidence or []:
            if isinstance(e, EvidenceRecord):
                ev_ids.append(e.id)
                ev_links.append((e.id, e.query_url or e.source_url))
            elif isinstance(e, dict):
                ev_ids.append(e.get("id", ""))
                ev_links.append((e.get("id", ""), e.get("query_url") or e.get("source_url") or ""))
            else:
                ev_ids.append(str(e))

        lines = [f"## {n}. {action}", "", f"*Step key:* `{key}` · *UTC:* {ts}", ""]
        lines.append(f"**Why (for astronomers).** {why}")
        lines.append("")
        if how:
            lines.append(f"**How.** {how}")
            lines.append("")
        for k in explanation_keys or []:
            e = explain(k)
            lines.append(f"> **{e.title}.** {e.text}" + (" " + " ".join(f"<{r}>" for r in e.refs) if e.refs else ""))
            lines.append("")
        if inputs is not None:
            lines.append("**Inputs.**")
            lines.append("")
            lines.append(_fmt_value(inputs))
            lines.append("")
        if outputs is not None:
            lines.append("**Outputs.**")
            lines.append("")
            lines.append(_fmt_value(outputs))
            lines.append("")
        if result is not None:
            lines.append("**Result.**")
            lines.append("")
            lines.append(_fmt_value(result))
            lines.append("")
        if interpretation:
            lines.append(f"**Interpretation.** {interpretation}")
            lines.append("")
        if astronomer_notes:
            lines.append(f"**Astronomer notes.** {astronomer_notes}")
            lines.append("")
        if caveats:
            if isinstance(caveats, (list, tuple)):
                lines.append("**Caveats & limitations.**")
                lines.append("")
                for c in caveats:
                    lines.append(f"- {c}")
                lines.append("")
            else:
                lines.append(f"**Caveats & limitations.** {caveats}")
                lines.append("")
        if ev_ids or links:
            lines.append("**Evidence & links.**")
            lines.append("")
            for eid, url in ev_links:
                lines.append(f"- [{eid}]({url})" if url else f"- {eid}")
            for eid in ev_ids:
                if not any(eid == x[0] for x in ev_links):
                    lines.append(f"- {eid}")
            for u in links or []:
                lines.append(f"- <{u}>")
            lines.append("")
        self._write_md(lines)
        self._append_jsonl({
            "type": "step", "n": n, "key": key, "action": action, "ts_utc": ts, "level": level,
            "why": why, "how": how, "inputs": to_jsonable(inputs), "outputs": to_jsonable(outputs),
            "result": to_jsonable(result), "interpretation": interpretation, "caveats": to_jsonable(caveats),
            "astronomer_notes": astronomer_notes, "explanation_keys": explanation_keys or [],
            "evidence": ev_ids, "links": links or [],
        })
        if self.console:
            res = _scalar(result) if not isinstance(result, (dict, list)) else ""
            if len(res) > 140:
                res = res[:137] + "…"
            print(f"  [{n:02d}] {action}" + (f" -> {res}" if res else ""))
        return n

    def note(self, text: str) -> None:
        """Append a free-form note to the log (not a numbered step)."""
        self._write_md(["", f"> **Note:** {text}", ""])
        self._append_jsonl({"type": "note", "ts_utc": utc_now(), "text": text})

    def debug(self, text: str) -> None:
        self._append_jsonl({"type": "debug", "ts_utc": utc_now(), "text": text})

    def finish(self, status: str = "completed", *, summary: Any = None, artifacts: Any = None,
               next_steps: Any = None) -> None:
        self.status = status
        ts = utc_now()
        lines = ["---", "", f"## Run finished — status: **{status}**", "", f"- Finished (UTC): {ts} · Steps: {self.step_count}"]
        if summary:
            lines.append("")
            lines.append("### Summary")
            lines.append("")
            lines.append(_fmt_value(summary))
        if artifacts:
            lines.append("")
            lines.append("### Artifacts")
            lines.append("")
            if isinstance(artifacts, dict):
                for k, v in artifacts.items():
                    lines.append(f"- **{k}:** `{v}`")
            else:
                lines.append(_fmt_value(artifacts))
        if next_steps:
            lines.append("")
            lines.append("### Suggested next steps")
            lines.append("")
            for s in (next_steps if isinstance(next_steps, (list, tuple)) else [next_steps]):
                lines.append(f"- {s}")
        lines.append("")
        self._write_md(lines)
        self._append_jsonl({"type": "run_finished", "status": status, "finished_at_utc": ts,
                            "steps": self.step_count, "summary": to_jsonable(summary),
                            "artifacts": to_jsonable(artifacts), "next_steps": to_jsonable(next_steps)})
        if self.console:
            print(f"[{self.project}] finished: {status} ({self.step_count} steps)")
