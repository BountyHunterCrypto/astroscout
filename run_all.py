#!/usr/bin/env python
"""Run every AstroScout project end-to-end and build the master index.

Each project is an independent CLI under ``projects/<name>/run.py``. This
orchestrator runs them in a deterministic order (cross-match hub last, so its
candidate ledger sees every other project's latest results), verifies the
SHA-256 hash of every stored evidence file, and writes:

* ``reports/index.md``   -- master dashboard: status, verdict, evidence counts, links
* ``reports/index.json`` -- machine-readable version of the same
* ``runs/_orchestrator/<run_id>/<project>.out`` -- captured console output per project

Usage:
    python run_all.py [--offline] [--only proj1,proj2] [--skip proj3] [--no-verify]
"""
from __future__ import annotations

import argparse
import glob
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core.config import REPORTS_DIR, RUNS_DIR, ensure_dir, new_run_id, utc_now  # noqa: E402
from astroscout_core.util import md_table, write_json  # noqa: E402

PROJECTS = [
    "tess_exoplanets",
    "kepler_exoplanets",
    "jwst_followup",
    "rubin_asteroids",
    "legacysurvey_asteroids",
    "desi_spectra",
    "gaia_astrometry",
    "hipparcos_astrometry",
    "host_catalog",
    "injection_recovery",
    "time_audit",
    "alert_dossier",
    "literature_prior",
    "crossmatch_hub",
]

TITLES = {
    "tess_exoplanets": "TESS — exoplanet transit search",
    "kepler_exoplanets": "Kepler — exoplanet transit search",
    "jwst_followup": "JWST — exoplanet atmosphere follow-up",
    "rubin_asteroids": "Rubin/LSST — asteroid cross-match & light curves",
    "legacysurvey_asteroids": "Legacy Survey — known-object cross-match & imaging triage",
    "desi_spectra": "DESI — spectra, redshifts & cross-match",
    "gaia_astrometry": "Gaia — astrometric companion indicators & asteroid astrometry",
    "hipparcos_astrometry": "Hipparcos–Gaia — proper-motion anomalies",
    "host_catalog": "Host Dossier Catalog — cross-facility exoplanet-host dossiers & negative evidence",
    "injection_recovery": "Injection–recovery — calibrated transit-search sensitivity for pi Men c",
    "time_audit": "Time-standard audit — TAI/UTC/TDB/BTJD/BKJD/epochs and their impact",
    "alert_dossier": "Alert-to-dossier — Rubin/Fink alert cross-match service",
    "literature_prior": "Literature-prior check — is this object already known? (grounded snippets)",
    "crossmatch_hub": "Cross-match hub — object dossiers & candidate ledger",
}


def latest_run(project: str) -> Path | None:
    """Most recently written run with a results.json (by file mtime, then name)."""
    candidates = [Path(p).parent for p in glob.glob(str(RUNS_DIR / project / "*" / "results.json"))]
    if not candidates:
        return None
    return max(candidates, key=lambda d: ((d / "results.json").stat().st_mtime, d.name))


def verify_latest(project: str) -> dict:
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        from verify_evidence import verify_run  # type: ignore
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"cannot import verify_evidence: {exc}"}
    run_dir = latest_run(project)
    if run_dir is None:
        return {"ok": False, "error": "no run with results.json"}
    ev = run_dir / "evidence.json"
    if not ev.exists():
        return {"ok": False, "error": "evidence.json missing"}
    return verify_run(ev)


def summarise_run(project: str, run_dir: Path | None) -> dict:
    info: dict = {"project": project, "run_dir": None, "verdict": None, "summary": "", "evidence_count": None,
                  "artifacts": [], "ok": False}
    if run_dir is None:
        info["summary"] = "no results.json found (project has not completed a run)"
        return info
    info["run_dir"] = run_dir.relative_to(ROOT).as_posix()
    try:
        res = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        info["summary"] = f"cannot read results.json: {exc}"
        return info
    info["ok"] = True
    info["verdict"] = res.get("verdict") or res.get("verdicts") or None
    if not info["verdict"]:
        # projects differ in where they store verdicts; collect nested "verdict" strings generically
        found: list[str] = []

        def _walk(o) -> None:
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "verdict" and isinstance(v, str) and v not in found:
                        found.append(v)
                    elif isinstance(v, (dict, list)):
                        _walk(v)
            elif isinstance(o, list):
                for x in o:
                    _walk(x)

        _walk(res)
        if found:
            joined = "; ".join(found)
            info["verdict"] = joined if len(joined) <= 170 else joined[:167] + "…"
    arts = res.get("artifacts") or {}
    if isinstance(arts, dict):
        info["artifacts"] = [f"{run_dir.relative_to(ROOT).as_posix()}/{v}" for v in arts.values() if isinstance(v, str)]
    elif isinstance(arts, list):
        info["artifacts"] = [f"{run_dir.relative_to(ROOT).as_posix()}/{v}" for v in arts if isinstance(v, str)]
    try:
        rep = json.loads((run_dir / "report.json").read_text(encoding="utf-8"))
        summary = (rep.get("summary") or "").strip()
    except Exception:
        summary = ""
    info["summary"] = summary.replace("\n", " ")
    try:
        ev = json.loads((run_dir / "evidence.json").read_text(encoding="utf-8"))
        info["evidence_count"] = ev.get("count", len(ev.get("records", [])))
    except Exception:
        pass
    return info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="run every project against the HTTP cache only")
    ap.add_argument("--only", default=None, help="comma-separated subset of projects to run")
    ap.add_argument("--skip", default=None, help="comma-separated projects to skip")
    ap.add_argument("--timeout", type=int, default=1800, help="per-project timeout in seconds (default 1800)")
    ap.add_argument("--no-verify", action="store_true", help="skip SHA-256 verification of evidence")
    ap.add_argument("--index-only", action="store_true",
                    help="do not run any project; only rebuild reports/index.md from existing latest runs and verify them")
    args = ap.parse_args(argv)

    projects = list(PROJECTS)
    if args.index_only:
        projects = []
    elif args.only:
        wanted = [p.strip() for p in args.only.split(",") if p.strip()]
        unknown = [p for p in wanted if p not in PROJECTS]
        if unknown:
            ap.error(f"unknown project(s): {unknown}. Choose from {PROJECTS}")
        projects = [p for p in PROJECTS if p in wanted]
    if args.skip:
        skipped = {p.strip() for p in args.skip.split(",") if p.strip()}
        projects = [p for p in projects if p not in skipped]

    orch_id = new_run_id()
    orch_dir = ensure_dir(RUNS_DIR / "_orchestrator" / orch_id)
    started = utc_now()
    run_status: dict[str, dict] = {}

    print(f"AstroScout run_all — orchestrator run {orch_id} — {'OFFLINE' if args.offline else 'LIVE'} — {len(projects)} project(s)")
    for project in projects:
        run_py = ROOT / "projects" / project / "run.py"
        if not run_py.exists():
            print(f"  [MISSING] {project}: {run_py} does not exist")
            run_status[project] = {"status": "missing", "returncode": None, "elapsed_s": 0.0}
            continue
        cmd = [sys.executable, "-u", str(run_py)] + (["--offline"] if args.offline else [])
        t0 = time.time()
        print(f"\n=== [{project}] {' '.join(cmd[1:])} ===", flush=True)
        out_path = orch_dir / f"{project}.out"
        try:
            proc = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", timeout=args.timeout)
            out = proc.stdout or ""
            rc = proc.returncode
        except subprocess.TimeoutExpired as exc:
            out = (exc.stdout or "") + f"\n[TIMEOUT after {args.timeout} s]"
            rc = -9
        except Exception as exc:  # noqa: BLE001
            out = f"[orchestrator error] {type(exc).__name__}: {exc}"
            rc = -1
        elapsed = round(time.time() - t0, 1)
        out_path.write_text(out, encoding="utf-8")
        # echo the tail of the captured output
        tail = "\n".join(out.strip().splitlines()[-6:])
        print(tail)
        status = "ok" if rc == 0 else "failed"
        print(f"--- [{project}] {status} in {elapsed:.1f} s (full output: {out_path.relative_to(ROOT).as_posix()}) ---", flush=True)
        run_status[project] = {"status": status, "returncode": rc, "elapsed_s": elapsed,
                               "output_file": out_path.relative_to(ROOT).as_posix()}

    # ------------------------------------------------------------------ collect + verify
    rows: list[dict] = []
    for project in PROJECTS:
        run_dir = latest_run(project)
        info = summarise_run(project, run_dir)
        info["executed_this_pass"] = run_status.get(project, {}).get("status", "not-run")
        if not args.no_verify and run_dir:
            info["verification"] = verify_latest(project)
        else:
            info["verification"] = None
        rows.append(info)

    # ------------------------------------------------------------------ master index
    ensure_dir(REPORTS_DIR)
    now = utc_now()
    md_rows = []
    for r in rows:
        ver = r.get("verification")
        if ver is None:
            hash_cell = "not checked"
        elif ver.get("ok"):
            hash_cell = f"OK ({ver.get('verified_ok', 0)}/{ver.get('records', 0)} hashes)"
        else:
            hash_cell = f"FAIL: {ver.get('error') or ver.get('failed', '?')}"
        run_dir_rel = r.get("run_dir") or ""
        # index.md lives in reports/, so links to run directories need one level up
        report_link = f"[report](../{run_dir_rel}/report.md)" if run_dir_rel else "—"
        evidence_link = f"[evidence](../{run_dir_rel}/evidence.md)" if run_dir_rel else "—"
        log_link = f"[log](../{run_dir_rel}/log.md)" if run_dir_rel else "—"
        verdict = r.get("verdict") or ("—" if r["ok"] else "not run/failed")
        pass_cell = "existing run" if args.index_only else r.get("executed_this_pass", "not-run")
        md_rows.append([f"**{TITLES.get(r['project'], r['project'])}**", r["project"],
                        pass_cell, verdict, r.get("evidence_count") or "—",
                        hash_cell, report_link, evidence_link, log_link])

    lines = [
        "# AstroScout — master index",
        "",
        f"Generated (UTC): {now} · orchestrator run `{orch_id}` · mode: **{'offline (cache only)' if args.offline else 'live archives'}**",
        "",
        "Every project below is an independent, runnable pipeline. Each latest report embeds its full evidence register "
        "(exact query URLs, retrieval timestamps, raw response copies and SHA-256 hashes). The `evidence` link opens the "
        "standalone register; the `log` link opens the astronomer-facing step-by-step log.",
        "",
        "## Project dashboard",
        "",
        md_table(["Project", "ID", "This pass", "Verdict", "Evidence items", "Hash verification", "Report", "Evidence", "Log"], md_rows, max_col=600),
        "",
        "## One-line findings (from each latest report summary)",
        "",
    ]
    for r in rows:
        if r["ok"]:
            s = r["summary"]
            if len(s) > 700:
                s = s[:697] + "…"
            lines.append(f"- **{TITLES.get(r['project'], r['project'])}** (`{r['run_dir']}`): {s}")
        else:
            lines.append(f"- **{TITLES.get(r['project'], r['project'])}**: not available ({r['summary']})")
    lines += [
        "",
        "## Artifacts (plots and derived tables)",
        "",
    ]
    any_art = False
    for r in rows:
        for a in r.get("artifacts", []):
            any_art = True
            lines.append(f"- `{a}`")
    if not any_art:
        lines.append("- none recorded")
    # aggregate the negative-evidence registry and note replay status (both are local, fast)
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        from build_negative_registry import build as _build_negatives  # type: ignore
        neg_payload = _build_negatives(ROOT)
    except Exception as exc:  # noqa: BLE001
        neg_payload = {"n_negatives": "error", "n_runs": 0, "error": str(exc)}
    try:
        replay_idx = json.loads((REPORTS_DIR / "replay_index.json").read_text(encoding="utf-8"))
        n_rep = sum(1 for r in replay_idx.get("projects", []) if r.get("status") == "reproduced")
        n_tot = len(replay_idx.get("projects", []))
    except Exception:
        n_rep, n_tot = 0, 0
    lines += [
        "",
        "## Verification, replay and negative evidence",
        "",
        "- `python scripts/verify_evidence.py` re-hashes every evidence file (and every negative-evidence raw file) in "
        "every run. The table above reports the verification of each project's latest run.",
        f"- **Negative-evidence registry:** [`reports/negative_evidence_registry.md`](negative_evidence_registry.md) — "
        f"{neg_payload.get('n_negatives', 0)} non-detection(s) across {neg_payload.get('n_runs', 0)} run(s), each with its "
        "search footprint, query URL, raw empty response and completeness note.",
        f"- **Replay receipts:** [`reports/replay_index.md`](replay_index.md) — {n_rep}/{n_tot} replayed project(s) "
        "reproduced their committed `results.json` offline from `evidence_raw/` (run `python scripts/replay_run.py --all`).",
        "",
        "## Reproduction",
        "",
        "```bash",
        "pip install -r requirements.txt",
        "python run_all.py              # run every project live",
        "python run_all.py --offline    # rerun everything from the HTTP cache",
        "python scripts/verify_evidence.py",
        "python scripts/verify_citations.py",
        "python scripts/replay_run.py --all",
        "python scripts/build_negative_registry.py",
        "python -m pytest tests projects -q",
        "```",
        "",
    ]
    index_md = "\n".join(lines).rstrip() + "\n"
    (REPORTS_DIR / "index.md").write_text(index_md, encoding="utf-8")
    write_json(REPORTS_DIR / "index.json", {
        "generated_at_utc": now, "orchestrator_run": orch_id, "offline": args.offline,
        "projects": rows, "run_status": run_status,
    })
    print(f"\nWrote {REPORTS_DIR / 'index.md'}")
    n_ok = sum(1 for r in rows if r["ok"])
    n_verify_fail = sum(1 for r in rows if r.get("verification") is not None and not r["verification"].get("ok"))
    print(f"Projects with results: {n_ok}/{len(rows)}; verification failures: {n_verify_fail}; "
          f"executed-this-pass failures: {sum(1 for s in run_status.values() if s['status'] != 'ok')}")
    if (args.only or args.skip) and not args.index_only:
        return 0
    return 0 if n_ok == len(rows) and n_verify_fail == 0 and all(s["status"] == "ok" for s in run_status.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
