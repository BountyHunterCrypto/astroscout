#!/usr/bin/env python
"""Verify the integrity of every evidence file recorded by AstroScout runs.

For each ``runs/<project>/<run_id>/evidence.json`` this script:

* checks that every record's raw file exists under ``evidence_raw/`` (path is
  stored relative to the workspace root),
* recomputes its SHA-256 and compares it with the recorded hash,
* reports the number of evidence items, cached/stale responses and any failures.

Exit code 0 if everything verifies, 1 otherwise.

Usage:
    python scripts/verify_evidence.py [--json] [--project PROJECT]
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core.util import sha256_file  # noqa: E402


def verify_run(evidence_json: Path) -> dict:
    payload = json.loads(evidence_json.read_text(encoding="utf-8"))
    run_dir = evidence_json.parent
    records = payload.get("records", [])
    results = []
    n_ok = n_fail = n_no_raw = 0
    for r in records:
        raw_file = r.get("raw_file")
        if not raw_file:
            n_no_raw += 1
            results.append({"id": r.get("id"), "status": "no-raw-file", "ok": True})
            continue
        p = ROOT / raw_file
        if not p.exists():
            n_fail += 1
            results.append({"id": r.get("id"), "status": "MISSING", "ok": False, "path": raw_file})
            continue
        actual = sha256_file(p)
        ok = actual == r.get("sha256")
        n_ok += 1 if ok else 0
        n_fail += 0 if ok else 1
        results.append({"id": r.get("id"), "status": "ok" if ok else "HASH-MISMATCH", "ok": ok,
                        "path": raw_file, "expected": r.get("sha256"), "actual": actual})
    # also verify the negative-evidence registry (negatives_raw/) when present
    neg_path = run_dir / "negatives.json"
    neg_records = json.loads(neg_path.read_text(encoding="utf-8")).get("records", []) if neg_path.exists() else []
    n_neg_ok = n_neg_fail = 0
    neg_details: list[dict] = []
    for n in neg_records:
        raw_file = n.get("raw_file")
        if not raw_file:
            neg_details.append({"id": n.get("id"), "status": "no-raw-file", "ok": True})
            continue
        p = ROOT / raw_file
        if not p.exists():
            n_neg_fail += 1
            neg_details.append({"id": n.get("id"), "status": "MISSING", "ok": False, "path": raw_file})
            continue
        actual = sha256_file(p)
        ok = actual == n.get("sha256")
        n_neg_ok += 1 if ok else 0
        n_neg_fail += 0 if ok else 1
        neg_details.append({"id": n.get("id"), "status": "ok" if ok else "HASH-MISMATCH", "ok": ok,
                            "path": raw_file, "expected": n.get("sha256"), "actual": actual})
    return {
        "project": payload.get("project", run_dir.parent.name),
        "run": run_dir.name,
        "run_dir": str(run_dir.relative_to(ROOT)).replace("\\", "/"),
        "evidence_json": str(evidence_json.relative_to(ROOT)).replace("\\", "/"),
        "records": len(records),
        "verified_ok": n_ok,
        "failed": n_fail,
        "no_raw_file": n_no_raw,
        "negatives": len(neg_records),
        "negatives_verified_ok": n_neg_ok,
        "negatives_failed": n_neg_fail,
        "negatives_details": neg_details,
        "stale_cache_records": sum(1 for r in records if r.get("from_cache") and r.get("stale_reason")),
        "ok": n_fail == 0 and n_neg_fail == 0,
        "details": results,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="emit JSON instead of text")
    ap.add_argument("--project", default=None, help="only verify runs of this project")
    ap.add_argument("--run", default=None, help="only verify runs whose directory name contains this substring")
    args = ap.parse_args(argv)

    pattern = str(ROOT / "runs" / "*" / "*" / "evidence.json")
    files = sorted(Path(p) for p in glob.glob(pattern))
    reports = []
    for f in files:
        if args.project and f.parent.parent.name != args.project:
            continue
        if args.run and args.run not in f.parent.name:
            continue
        try:
            reports.append(verify_run(f))
        except Exception as exc:  # noqa: BLE001
            reports.append({"project": f.parent.parent.name, "run": f.parent.name, "ok": False,
                            "error": f"{type(exc).__name__}: {exc}", "records": 0, "verified_ok": 0,
                            "failed": 1, "no_raw_file": 0, "stale_cache_records": 0, "details": []})

    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        print(f"AstroScout evidence verification — {len(reports)} run(s) found under {ROOT / 'runs'}")
        total_records = total_ok = total_fail = 0
        for r in reports:
            if "error" in r:
                print(f"  [ERROR] {r['project']}/{r['run']}: {r['error']}")
                total_fail += 1
                continue
            status = "OK " if r["ok"] else "FAIL"
            print(f"  [{status}] {r['project']}/{r['run']}: {r['records']} evidence items, "
                  f"{r['verified_ok']} hashes verified, {r['failed']} failed, {r['no_raw_file']} citation-only"
                  + (f", {r['stale_cache_records']} stale-cache fallback(s)" if r["stale_cache_records"] else "")
                  + (f"; negatives: {r.get('negatives', 0)} ({r.get('negatives_verified_ok', 0)} verified, {r.get('negatives_failed', 0)} failed)" if r.get("negatives") else ""))
            for d in list(r["details"]) + list(r.get("negatives_details", [])):
                if not d.get("ok"):
                    print(f"          -> {d.get('id')}: {d.get('status')} {d.get('path', '')}")
            total_records += r["records"]
            total_ok += r["verified_ok"]
            total_fail += r["failed"] + r.get("negatives_failed", 0)
        total_neg = sum(r.get("negatives", 0) for r in reports if "error" not in r)
        print(f"Total: {total_records} evidence items (+ {total_neg} negative-evidence records) across {len(reports)} run(s); "
              f"{total_ok} raw-file hashes verified; {total_fail} failure(s).")
    return 0 if reports and all(r.get("ok") for r in reports) else (1 if any(not r.get("ok") for r in reports) else 0)


if __name__ == "__main__":
    raise SystemExit(main())
