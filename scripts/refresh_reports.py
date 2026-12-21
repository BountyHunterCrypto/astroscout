#!/usr/bin/env python
"""Re-render reports and evidence registers from existing run data (no network).

Use this after a change to the shared reporting/evidence core (for example,
adding the citation registry) when you want every committed run to pick up the
new sections without re-querying the archives.  The raw evidence files are not
touched, so their SHA-256 hashes remain valid.

For each project's latest run (most recently written ``results.json``):

* loads ``evidence.json`` into an EvidenceStore, attaches source citations to
  any record that lacks them, and rewrites ``evidence.json`` / ``evidence.md``;
* loads ``report.json`` + ``results.json`` and rebuilds the ReportBuilder state
  (summary, sections, findings, limitations, reproduction, extra) to rewrite
  ``report.md`` / ``report.json`` (including the citations section and the full
  evidence register) and the copy in ``reports/<project>.md``.

Usage:
    python scripts/refresh_reports.py [--project PROJECT]
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import EvidenceRecord, EvidenceStore, ReportBuilder  # noqa: E402
from astroscout_core.config import RUNS_DIR  # noqa: E402
from astroscout_core.util import to_jsonable  # noqa: E402

PROJECTS = [
    "tess_exoplanets", "kepler_exoplanets", "jwst_followup", "rubin_asteroids", "legacysurvey_asteroids",
    "desi_spectra", "gaia_astrometry", "hipparcos_astrometry",
    "host_catalog", "injection_recovery", "time_audit", "alert_dossier", "literature_prior",
    "crossmatch_hub",
]


def latest_run(project: str) -> Path | None:
    cands = [Path(p).parent for p in glob.glob(str(RUNS_DIR / project / "*" / "results.json"))]
    if not cands:
        return None
    return max(cands, key=lambda d: ((d / "results.json").stat().st_mtime, d.name))


def reproduction_from_markdown(text: str) -> list[str]:
    m = re.search(r"^## Reproducibility\s*$(.*?)^## ", text, re.S | re.M)
    if not m:
        return []
    steps = []
    for ln in m.group(1).splitlines():
        s = ln.strip()
        if s.startswith("- "):
            steps.append(s[2:].strip())
    return steps


def refresh(project: str) -> dict:
    run_dir = latest_run(project)
    if run_dir is None:
        return {"project": project, "ok": False, "error": "no run found"}
    ev_payload = json.loads((run_dir / "evidence.json").read_text(encoding="utf-8"))
    store = EvidenceStore(project, run_dir)
    store.records = [EvidenceRecord(**r) for r in ev_payload.get("records", [])]
    store._counter = len(store.records)
    updated = store.ensure_citations()
    store.save()

    rep_json = json.loads((run_dir / "report.json").read_text(encoding="utf-8"))
    results = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    old_md = (run_dir / "report.md").read_text(encoding="utf-8") if (run_dir / "report.md").exists() else ""

    rb = ReportBuilder(project, rep_json.get("title", project), run_dir, None, store)
    rb.summary_md = rep_json.get("summary", "")
    rb.sections = rep_json.get("sections", [])
    findings = rep_json.get("findings") or {}
    rb.findings_headers = findings.get("headers", [])
    rb.findings_rows = findings.get("rows", [])
    rb.limitations_list = rep_json.get("limitations", [])
    rb.extra_json = rep_json.get("extra", {})
    rb.repro_steps = rep_json.get("reproduction") or reproduction_from_markdown(old_md)
    path = rb.write(results=results)

    pc = json.loads((run_dir / "report.json").read_text(encoding="utf-8")).get("citations", {})
    return {
        "project": project, "ok": True, "run": run_dir.name, "report": str(path.relative_to(ROOT)).replace("\\", "/"),
        "evidence_items": len(store.records), "evidence_citations_added": updated,
        "data_citations": len(pc.get("data", [])), "conclusion_citations": len(pc.get("conclusions", [])),
        "evidence_without_citations": [r.id for r in store.records if not r.citations],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=None, help="only refresh this project")
    args = ap.parse_args(argv)
    projects = [args.project] if args.project else PROJECTS
    ok = True
    for p in projects:
        try:
            info = refresh(p)
        except Exception as exc:  # noqa: BLE001
            print(f"[FAIL] {p}: {type(exc).__name__}: {exc}")
            ok = False
            continue
        if not info.get("ok"):
            print(f"[FAIL] {p}: {info.get('error')}")
            ok = False
            continue
        print(f"[OK] {p} ({info['run']}): {info['evidence_items']} evidence items, "
              f"{info['evidence_citations_added']} citation lists added, "
              f"{info['data_citations']} data refs, {info['conclusion_citations']} conclusion citations"
              + (f", evidence without citations: {info['evidence_without_citations']}" if info["evidence_without_citations"] else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
