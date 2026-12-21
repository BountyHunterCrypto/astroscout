#!/usr/bin/env python
"""Aggregate every run's negative-evidence registry into one workspace-level report.

Reads ``runs/<project>/<run_id>/negatives.json`` (written by ``NegativeStore``
in projects such as ``host_catalog``, ``literature_prior``, ``alert_dossier``
and any other project that records non-detections) and writes:

* ``reports/negative_evidence_registry.md`` -- human-readable registry:
  summary per project/run, per-catalogue counts, and every non-detection with
  its search centre/radius, exact query URL, completeness note and raw empty
  response hash;
* ``reports/negative_evidence_registry.json`` -- machine-readable version.

Every non-detection keeps its own evidence: query URL, retrieval timestamp,
byte-exact raw empty response in ``negatives_raw/`` and SHA-256. Run
``python scripts/verify_evidence.py`` to re-hash both evidence and negative raw
files.

Usage:
    python scripts/build_negative_registry.py [--json]
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core.config import REPORTS_DIR, ensure_dir, utc_now  # noqa: E402
from astroscout_core.util import md_table, to_jsonable, write_json  # noqa: E402


def collect(root: Path = ROOT) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for p in sorted(glob.glob(str(root / "runs" / "*" / "*" / "negatives.json"))):
        path = Path(p)
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            out.append({"project": path.parent.parent.name, "run_id": path.parent.name, "error": str(exc), "records": []})
            continue
        out.append({
            "project": payload.get("project", path.parent.parent.name),
            "run_id": path.parent.name,
            "run_dir": path.parent.relative_to(root).as_posix(),
            "generated_at_utc": payload.get("generated_at_utc"),
            "count": payload.get("count", len(payload.get("records", []))),
            "records": payload.get("records", []),
        })
    return out


def build_markdown(runs: list[dict[str, Any]]) -> str:
    all_recs: list[dict[str, Any]] = []
    for r in runs:
        for rec in r.get("records", []):
            all_recs.append({**rec, "_project": r["project"], "_run_id": r["run_id"], "_run_dir": r.get("run_dir", "")})
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for rec in all_recs:
        by_cat.setdefault(rec.get("catalogue", "unknown"), []).append(rec)

    lines = [
        "# AstroScout negative-evidence registry",
        "",
        f"Generated (UTC): {utc_now()} · {len(runs)} run(s) with a negatives registry · {len(all_recs)} non-detection(s) across "
        f"{len(by_cat)} catalogue(s)",
        "",
        "This registry collects searches that returned **zero** results. Each record keeps its exact query URL, search centre "
        "and radius (or search description), the epoch/date, a byte-exact copy of the raw empty response (in the run's "
        "`negatives_raw/` directory) and its SHA-256, plus a **completeness note** stating what the non-detection does and "
        "does not imply. Absence of a detection in a catalogue is not proof of absence of the object: the catalogue's sky "
        "footprint, depth, resolution and selection function always limit the inference.",
        "",
        "## Runs contributing negatives",
        "",
        md_table(
            ["Project", "Run", "Non-detections", "Negatives register", "Run report"],
            [[f"`{r['project']}`", r["run_id"], r.get("count", len(r.get("records", []))),
              f"[negatives.md](../{r.get('run_dir', '')}/negatives.md)" if r.get("run_dir") else "—",
              f"[report](../{r.get('run_dir', '')}/report.md)" if r.get("run_dir") else "—"] for r in runs],
            max_col=300,
        ),
        "",
        "## Non-detections by catalogue",
        "",
    ]
    if by_cat:
        rows = []
        for cat in sorted(by_cat, key=lambda c: (-len(by_cat[c]), c)):
            recs = by_cat[cat]
            projects = sorted({x["_project"] for x in recs})
            rows.append([cat, len(recs), ", ".join(f"`{p}`" for p in projects)])
        lines += [md_table(["Catalogue / service", "Non-detections", "Projects"], rows, max_col=300), ""]
    else:
        lines += ["_No negative records found yet._", ""]

    lines += ["## All negative-evidence records", ""]
    if all_recs:
        rows = []
        for rec in all_recs:
            c = rec.get("search_center") or {}
            pos = f"{c.get('ra')}, {c.get('dec')}" if c.get("ra") is not None else "—"
            rad = f"{rec.get('search_radius_arcsec'):g}" if rec.get("search_radius_arcsec") is not None else "—"
            qurl = rec.get("query_url") or rec.get("source_url") or ""
            rows.append([rec.get("id"), rec.get("_project"), rec.get("catalogue"), pos, rad, rec.get("question"),
                         (rec.get("completeness_note") or "")[:160],
                         f"[query]({qurl})" if qurl else "—",
                         f"`{(rec.get('sha256') or '')[:12]}`"])
        lines += [md_table(["ID", "Project", "Catalogue", "Search centre", "Radius (arcsec)", "Question / non-detection",
                            "Completeness note (what it implies)", "Query", "SHA-256"], rows, max_col=260), ""]
        lines += ["## Details per project", ""]
        for r in runs:
            lines.append(f"### `{r['project']}` — run `{r['run_id']}` ({r.get('count', len(r.get('records', [])))} non-detections)")
            lines.append("")
            for rec in r.get("records", []):
                lines.append(f"- **{rec.get('id')} — {rec.get('catalogue')}:** {rec.get('question')}")
                c = rec.get("search_center") or {}
                if c or rec.get("search_radius_arcsec") is not None:
                    lines.append(f"  - Search: RA {c.get('ra', '—')}, Dec {c.get('dec', '—')}"
                                 + (f", radius {rec.get('search_radius_arcsec'):g} arcsec" if rec.get("search_radius_arcsec") is not None else ""))
                if rec.get("epoch_or_date"):
                    lines.append(f"  - Epoch/date: {rec['epoch_or_date']}")
                if rec.get("completeness_note"):
                    lines.append(f"  - Completeness: {rec['completeness_note']}")
                if rec.get("caveats"):
                    lines.append(f"  - Caveats: {rec['caveats']}")
                if rec.get("query_url"):
                    lines.append(f"  - Query: <{rec['query_url']}>")
                if rec.get("raw_file"):
                    lines.append(f"  - Raw empty response: `{rec['raw_file']}` · SHA-256 `{rec.get('sha256')}`")
            lines.append("")
    else:
        lines += ["_No negative records found yet._", ""]
    lines += [
        "## How to regenerate",
        "",
        "```bash",
        "python scripts/build_negative_registry.py",
        "python scripts/verify_evidence.py   # also verifies negatives_raw hashes",
        "```",
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"


def build(root: Path = ROOT) -> dict[str, Any]:
    runs = collect(root)
    ensure_dir(Path(root) / "reports")
    md = build_markdown(runs)
    (Path(root) / "reports" / "negative_evidence_registry.md").write_text(md, encoding="utf-8")
    payload = {"generated_at_utc": utc_now(), "n_runs": len(runs),
               "n_negatives": sum(len(r.get("records", [])) for r in runs), "runs": to_jsonable(runs)}
    write_json(Path(root) / "reports" / "negative_evidence_registry.json", payload)
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    payload = build(ROOT)
    if args.json:
        print(json.dumps({k: payload[k] for k in ("generated_at_utc", "n_runs", "n_negatives")}, indent=2))
    else:
        print(f"Wrote {REPORTS_DIR / 'negative_evidence_registry.md'}: {payload['n_negatives']} non-detection(s) across {payload['n_runs']} run(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
