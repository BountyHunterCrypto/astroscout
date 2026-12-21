#!/usr/bin/env python
"""Replay AstroScout runs from stored evidence and verify their claims.

Usage:
    python scripts/replay_run.py --project tess_exoplanets
    python scripts/replay_run.py --all
    python scripts/replay_run.py --index-only

``--project`` replays the latest run (or ``--run-id``) of one project in this
process: the project's ``run.py`` is re-executed against a ``ReplayClient``
that serves every HTTP response from ``evidence_raw/`` (no network, no cache),
and the new ``results.json`` is compared field by field with the committed one.
A reproducibility receipt is written to the run directory
(``replay_receipt.json`` / ``replay_receipt.md``).

``--all`` replays every project in its own subprocess (so each project's
``pipeline`` module is imported cleanly) and rebuilds ``reports/replay_index.md``.

Exit code 0 if every replayed project is ``reproduced``, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core.config import RUNS_DIR  # noqa: E402
from astroscout_core.replay import REPLAY_PROJECTS, build_replay_index, latest_run_dir, replay_run  # noqa: E402


def _find_run(project: str, run_id: str | None) -> Path | None:
    if run_id:
        rd = RUNS_DIR / project / run_id
        return rd if (rd / "results.json").exists() else None
    return latest_run_dir(project)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--project", help="replay one project")
    g.add_argument("--all", action="store_true", help="replay every project with a run (fresh subprocess each) and rebuild the index")
    g.add_argument("--index-only", action="store_true", help="only rebuild reports/replay_index.md/json from existing receipts")
    ap.add_argument("--run-id", default=None, help="with --project: specific run id (default: latest)")
    ap.add_argument("--keep-temp", action="store_true", help="keep the temporary replay run directory for debugging")
    ap.add_argument("--json", action="store_true", help="with --project: print the receipt JSON")
    args = ap.parse_args(argv)

    if args.index_only:
        out = build_replay_index(ROOT)
        print(f"replay index rebuilt: {len(out['projects'])} project(s), all_reproduced={out['all_reproduced']}")
        return 0 if out["all_reproduced"] else 1

    if args.project:
        rd = _find_run(args.project, args.run_id)
        if rd is None:
            print(f"no run found for project {args.project!r} (run-id={args.run_id})")
            return 1
        receipt = replay_run(args.project, rd, root=ROOT, keep_temp=args.keep_temp)
        if args.json:
            print(json.dumps(receipt, indent=2, default=str))
        else:
            print(f"[{receipt['status']}] {args.project}/{rd.name}: fields_compared={receipt.get('fields_compared')}, "
                  f"mismatches={receipt.get('n_mismatches')}, requests_from_evidence={receipt.get('requests_served_from_evidence')}, "
                  f"evidence_hashes={receipt.get('evidence_hashes_verified')}/{receipt.get('evidence_items')}, "
                  f"runtime={receipt.get('runtime_s')} s")
            for m in receipt.get("mismatches", [])[:15]:
                print("   mismatch:", m)
            if receipt.get("error"):
                print("   error:", str(receipt["error"])[:600])
            for n in receipt.get("notes", []):
                print("   note:", str(n)[:300])
        return 0 if receipt.get("status") == "reproduced" else 1

    # --all: each project in a fresh subprocess
    results = []
    for project in REPLAY_PROJECTS:
        rd = latest_run_dir(project)
        if rd is None:
            print(f"[skip] {project}: no run with results.json")
            continue
        with tempfile.NamedTemporaryFile(prefix=f"replay_{project}_", suffix=".json", delete=False) as tf:
            tmp_json = Path(tf.name)
        cmd = [sys.executable, "-u", str(Path(__file__).resolve()), "--project", project, "--json"]
        proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            if proc.stdout.strip():
                receipt = json.loads(proc.stdout)
            else:
                receipt = {"project": project, "run_id": rd.name, "status": "error",
                           "error": (proc.stderr or proc.stdout or "no output")[-2000:]}
        except Exception as exc:  # noqa: BLE001
            receipt = {"project": project, "run_id": rd.name, "status": "error",
                       "error": f"could not parse child output: {exc}; stdout tail: {proc.stdout[-800:]!r}; stderr tail: {proc.stderr[-800:]!r}"}
        results.append(receipt)
        tmp_json.unlink(missing_ok=True)
        print(f"[{receipt.get('status')}] {project}/{rd.name}: fields={receipt.get('fields_compared')}, "
              f"mismatches={receipt.get('n_mismatches')}, requests={receipt.get('requests_served_from_evidence')}, "
              f"runtime={receipt.get('runtime_s')} s", flush=True)
        for m in receipt.get("mismatches", [])[:8]:
            print("   mismatch:", m)
        if receipt.get("error"):
            print("   error:", str(receipt["error"])[:500])

    out = build_replay_index(ROOT)
    print(f"\nWrote {ROOT / 'reports' / 'replay_index.md'} — all_reproduced={out['all_reproduced']} ({len(out['projects'])} projects)")
    return 0 if out["all_reproduced"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
