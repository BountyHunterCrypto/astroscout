#!/usr/bin/env python
"""Generate docs/GLOSSARY.md and docs/SOURCES.md from the shared core registries.

Run from anywhere:
    python scripts/build_docs.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402

from astroscout_core.citations import bibliography_markdown, bibtex_all, references_json  # noqa: E402
from astroscout_core.config import DOCS_DIR, ensure_dir  # noqa: E402
from astroscout_core.glossary import glossary_markdown  # noqa: E402
from astroscout_core.provenance import SOURCES  # noqa: E402


def sources_markdown() -> str:
    lines = [
        "# AstroScout source registry",
        "",
        "Every evidence record cites one of these sources. The registry is defined in "
        "`astroscout_core/provenance.py`; DOIs are included only where a stable DOI was verified "
        "(mission/catalogue papers and data archives). Where no DOI is listed, the canonical archive "
        "URL is the citation.",
        "",
    ]
    for key, s in SOURCES.items():
        lines.append(f"## `{key}` — {s.name}")
        lines.append("")
        lines.append(f"- **Landing page:** <{s.url}>")
        if s.api and s.api != s.url:
            lines.append(f"- **API endpoint used:** `{s.api}`")
        if s.citation:
            lines.append(f"- **Citation:** {s.citation}")
        if s.doi:
            lines.append(f"- **DOI:** [{s.doi}](https://doi.org/{s.doi})")
        lines.append(f"- **What it is:** {s.description}")
        if s.notes:
            lines.append(f"- **Access notes:** {s.notes}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ensure_dir(DOCS_DIR)
    (DOCS_DIR / "GLOSSARY.md").write_text(glossary_markdown(), encoding="utf-8")
    (DOCS_DIR / "SOURCES.md").write_text(sources_markdown(), encoding="utf-8")
    (DOCS_DIR / "BIBLIOGRAPHY.md").write_text(bibliography_markdown(), encoding="utf-8")
    (DOCS_DIR / "references.bib").write_text(bibtex_all(), encoding="utf-8")
    (DOCS_DIR / "references.json").write_text(json.dumps(references_json(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote docs/GLOSSARY.md, docs/SOURCES.md, docs/BIBLIOGRAPHY.md, docs/references.bib, docs/references.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
