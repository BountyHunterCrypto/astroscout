"""Replayable claims: re-execute a project's pipeline from stored raw evidence.

Hash verification proves that the raw evidence bytes have not changed. Replay
goes further: it re-runs the project's own ``run.py`` against a
:class:`ReplayClient` that serves every HTTP request from ``evidence_raw/``
(no network, no cache) and then compares the newly computed ``results.json``
with the original one, field by field.

The output is a *reproducibility receipt* (``replay_receipt.json`` and
``replay_receipt.md`` in the original run directory) recording:

* the code commit and package versions used for the replay,
* whether every original evidence file still matches its recorded SHA-256,
* how many requests were served from evidence (and any request that could not
  be matched — a replay miss is a failure, never a silent network call),
* the number of result fields compared and any mismatches beyond tolerance,
* the final status: ``reproduced``, ``mismatch`` or ``error``.

Project-specific hooks
----------------------
Most projects need nothing beyond monkeypatching ``HttpClient``. Two projects
have extra local caches derived from range reads or other runs:

* ``desi_spectra`` reconstructs its local spectrum/FIBERMAP/extra-tile cache
  from the evidence CSV/JSON files before re-running;
* ``crossmatch_hub`` scans other projects' ``results.json`` for its ledger, so
  copies of those files are placed in the temporary replay runs directory.

Run with ``python scripts/replay_run.py --all`` (each project is replayed in a
fresh subprocess so that every project's ``pipeline`` module is imported
cleanly).
"""
from __future__ import annotations

import csv
import glob
import importlib.util
import io
import json
import math
import os
import platform
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit

import requests

from .config import PROJECT_PREFIXES, ROOT, RUNS_DIR, ensure_dir, new_run_id, rel, utc_now
from .evidence import EvidenceRecord
from .net import HttpClient, HttpError, HttpResponse
from .util import read_json, sha256_bytes, sha256_file, to_jsonable, write_json

REPLAY_PROJECTS = [
    "tess_exoplanets", "kepler_exoplanets", "jwst_followup", "rubin_asteroids", "legacysurvey_asteroids",
    "desi_spectra", "gaia_astrometry", "hipparcos_astrometry", "crossmatch_hub",
    "host_catalog", "injection_recovery", "time_audit", "alert_dossier", "literature_prior",
]

# result keys that are timestamps/provenance flags rather than scientific values
IGNORED_KEY_EXACT = {
    "run_id", "generated_at", "generated_at_utc", "retrieved_at", "retrieved_at_utc", "recorded_at_utc",
    "created_at", "timestamp", "from_local_cache", "replay", "run_dir", "artifacts_dir", "elapsed_s",
}
IGNORED_KEY_SUBSTRINGS = ("_utc", "retrieved_at", "generated_at", "timestamp")


class ReplayMiss(HttpError):
    """Raised when the replayed pipeline makes a request that has no evidence record."""


def _canon(obj: Any) -> str:
    return json.dumps(to_jsonable(obj), sort_keys=True, ensure_ascii=False, default=str)


def _url_key(url: str) -> tuple[str, tuple[tuple[str, str], ...]]:
    parts = urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}{parts.path}"
    q = tuple(sorted(parse_qsl(parts.query, keep_blank_values=True)))
    return base, q


class ReplayClient:
    """HttpClient-compatible object that serves responses from evidence_raw only."""

    def __init__(self, records: list[EvidenceRecord], source_dir: Path):
        self.records = records
        self.source_dir = Path(source_dir)
        self.used: set[str] = set()
        self.served: list[str] = []
        self.by_request: dict[str, list[EvidenceRecord]] = {}
        self.by_query: dict[str, list[EvidenceRecord]] = {}
        self.by_key: dict[tuple[str, tuple[tuple[str, str], ...]], list[EvidenceRecord]] = {}
        for r in records:
            if not r.raw_file:
                continue
            if r.request_url:
                self.by_request.setdefault(r.request_url, []).append(r)
            if r.query_url:
                self.by_query.setdefault(r.query_url, []).append(r)
            for u in {r.request_url, r.query_url}:
                if u:
                    self.by_key.setdefault(_url_key(u), []).append(r)
        # convenience attributes some project code reads from the client
        self.project = "replay"
        self.cache_dir = Path("replay")
        self.offline = True

    @staticmethod
    def _parse_body(json_body: Any, data: Any) -> Any:
        if json_body is not None:
            return json_body
        if data is None:
            return None
        if isinstance(data, dict) and set(data.keys()) == {"request"} and isinstance(data["request"], (str, bytes)):
            try:
                return json.loads(data["request"])
            except Exception:
                return data
        if isinstance(data, (str, bytes)):
            try:
                return json.loads(data)
            except Exception:
                return data
        return data

    @staticmethod
    def _body_matches(body: Any, rec: EvidenceRecord) -> bool:
        if body is None or rec.query is None:
            return False
        if _canon(body) == _canon(rec.query):
            return True
        if isinstance(body, dict) and isinstance(rec.query, dict):
            common = set(body.keys()) & set(rec.query.keys())
            if common and all(_canon(body[k]) == _canon(rec.query[k]) for k in common):
                return True
        return False

    def request(self, method: str, url: str, *, params: Any = None, data: Any = None, json_body: Any = None,
                headers: dict[str, str] | None = None, timeout: float | None = None, retries: int | None = None,
                cache_key: str | None = None, allow_cached_on_error: bool = True, cache: bool = True) -> HttpResponse:
        prepared = requests.Request(method, url, params=params).prepare()
        prepared_url = prepared.url or url
        body = self._parse_body(json_body, data)

        def unused(cands: list[EvidenceRecord]) -> list[EvidenceRecord]:
            seen: set[str] = set()
            out = []
            for c in cands:
                if c.id not in self.used and c.id not in seen:
                    seen.add(c.id)
                    out.append(c)
            return out

        cands = unused(self.by_request.get(prepared_url, []))
        if not cands:
            cands = unused(self.by_query.get(prepared_url, []))
        if not cands:
            cands = unused(self.by_key.get(_url_key(prepared_url), []))
        if not cands:
            raise ReplayMiss(f"no unused evidence record matches {method} {prepared_url} (body={str(body)[:200]})")
        chosen = None
        if len(cands) > 1:
            for c in cands:
                if self._body_matches(body, c):
                    chosen = c
                    break
        if chosen is None:
            chosen = cands[0]
        self.used.add(chosen.id)
        self.served.append(chosen.id)
        content = (self.source_dir / chosen.raw_file).read_bytes() if chosen.raw_file else b""
        return HttpResponse(
            method=method, request_url=prepared_url, url=chosen.query_url or prepared_url,
            status_code=chosen.status_code or 200, content=content,
            headers={"content-type": chosen.content_type or ""}, retrieved_at=chosen.retrieved_at_utc or utc_now(),
            params=params, body=json_body if json_body is not None else data, from_cache=False, raw_path=None,
            sha256=sha256_bytes(content), cache_key="replay:" + chosen.id,
        )

    def get(self, url: str, params: Any = None, **kw: Any) -> HttpResponse:
        return self.request("GET", url, params=params, **kw)

    def post(self, url: str, data: Any = None, json_body: Any = None, **kw: Any) -> HttpResponse:
        return self.request("POST", url, data=data, json_body=json_body, **kw)


# --------------------------------------------------------------------------- helpers
def load_project_module(project: str, root: Path = ROOT):
    """Import projects/<project>/run.py in a clean namespace (one project per process)."""
    proj_dir = root / "projects" / project
    run_py = proj_dir / "run.py"
    if not run_py.exists():
        raise FileNotFoundError(run_py)
    for p in (str(proj_dir), str(root)):
        if p not in sys.path:
            sys.path.insert(0, p)
    sys.modules.pop("pipeline", None)
    mod_name = f"astroscout_replay_{project}"
    spec = importlib.util.spec_from_file_location(mod_name, run_py)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _prepare_desi(mod, records: list[EvidenceRecord], original_run_dir: Path, tmp: Path,
                  root: Path) -> dict[str, Any]:
    """Reconstruct DESI's local range-read caches from evidence CSV/JSON files."""
    import numpy as np

    extract_dir = ensure_dir(tmp / "desi_extracted")
    info: dict[str, Any] = {"spectra": 0, "fibermap": False, "extratile": False}
    for rec in records:
        if not rec.raw_file:
            continue
        name = rec.raw_file.split("/")[-1]
        q = rec.query if isinstance(rec.query, dict) else {}
        if "spectrum_" in name and name.endswith(".csv"):
            row = q.get("row_index")
            tid = q.get("targetid")
            if row is None or tid is None:
                continue
            text = (root / rec.raw_file).read_text(encoding="utf-8")
            rows = list(csv.DictReader(io.StringIO(text)))
            if not rows:
                continue
            arrays = {
                "wavelength": np.array([float(r["wavelength_A"]) for r in rows]),
                "flux": np.array([float(r["flux"]) for r in rows]),
                "ivar": np.array([float(r["ivar"]) for r in rows]),
                "mask": np.array([int(float(r["mask"])) for r in rows], dtype=np.int64),
                "camera": np.array([str(r["camera"]) for r in rows]),
            }
            tile = getattr(mod, "TILE_ID", q.get("tileid", 1))
            petal = getattr(mod, "PETAL", q.get("petal", 0))
            npz = extract_dir / f"spectrum_tile{tile}_petal{petal}_row{int(row)}_{int(tid)}.npz"
            np.savez_compressed(npz, **arrays)
            meta = {
                "url": q.get("url"), "tileid": tile, "petal": petal, "night": getattr(mod, "NIGHT", q.get("night")),
                "row": int(row), "targetid": int(tid), "hdus": q.get("hdus"),
                "range_reads": ["reconstructed from stored evidence CSV for replay"],
                "byte_range_note": q.get("byte_ranges"),
                "retrieved_at_utc": rec.retrieved_at_utc, "n_pixels": int(len(rows)),
            }
            npz.with_suffix(".json").write_text(json.dumps(to_jsonable(meta), indent=2), encoding="utf-8")
            info["spectra"] += 1
        elif "fibermap_tile" in name and name.endswith(".json") and "probe" not in name:
            payload = json.loads((root / rec.raw_file).read_text(encoding="utf-8"))
            rows_data = payload.get("rows_data", payload if isinstance(payload, list) else [])
            tile = getattr(mod, "TILE_ID", 1)
            petal = getattr(mod, "PETAL", 0)
            (extract_dir / f"fibermap_tile{tile}_petal{petal}.json").write_text(
                json.dumps(to_jsonable(rows_data), indent=1), encoding="utf-8")
            fm_meta = {"url": payload.get("url"), "hdu": payload.get("hdu", "FIBERMAP"), "rows": payload.get("rows"),
                       "columns": payload.get("columns"), "retrieved_at_utc": payload.get("retrieved_at_utc")}
            (extract_dir / f"fibermap_tile{tile}_petal{petal}_meta.json").write_text(
                json.dumps(to_jsonable(fm_meta), indent=2), encoding="utf-8")
            info["fibermap"] = True
        elif name.endswith("extratile_fibermap_probe.json"):
            probe = json.loads((root / rec.raw_file).read_text(encoding="utf-8"))
            tiles = probe.get("tiles", {}) if isinstance(probe, dict) else {}
            cache = {}
            for tid, entry in tiles.items():
                if isinstance(entry, dict) and entry.get("n_petals_ok") == 10:
                    cache[f"{tid}_{entry.get('night')}"] = entry
            (extract_dir / "extratile_probe.json").write_text(json.dumps(to_jsonable(cache), indent=1), encoding="utf-8")
            info["extratile"] = bool(cache)

    mod.EXTRACT_DIR = extract_dir
    mod.EXTRATILE_CACHE = extract_dir / "extratile_probe.json"

    # guard: any direct FITS range read during replay is a replay miss, not a network call
    class _FitsShim:
        def __getattr__(self, item: str):
            def _miss(*a: Any, **k: Any):
                raise ReplayMiss(f"unexpected remote FITS range read during replay: {item}{a[:2]}")
            return _miss

    mod.fits_http = _FitsShim()
    return info


def compare_results(original: Any, replay: Any, path: str = "") -> tuple[list[dict[str, Any]], int]:
    """Recursively compare two results structures. Returns (mismatches, n_fields_compared)."""
    mismatches: list[dict[str, Any]] = []
    compared = 0

    def ignored(key: str) -> bool:
        if key in IGNORED_KEY_EXACT:
            return True
        return any(s in key for s in IGNORED_KEY_SUBSTRINGS)

    def walk(a: Any, b: Any, p: str) -> None:
        nonlocal compared
        if isinstance(a, dict) and isinstance(b, dict):
            keys = (set(a.keys()) | set(b.keys()))
            for k in sorted(keys):
                if ignored(str(k)):
                    continue
                kp = f"{p}.{k}" if p else str(k)
                if k not in a:
                    mismatches.append({"path": kp, "reason": "only in replay", "replay": _short(b[k])})
                elif k not in b:
                    mismatches.append({"path": kp, "reason": "missing in replay", "original": _short(a[k])})
                else:
                    walk(a[k], b[k], kp)
        elif isinstance(a, list) and isinstance(b, list):
            compared += 1
            if len(a) != len(b):
                mismatches.append({"path": p, "reason": f"list length {len(a)} vs {len(b)}"})
                return
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{p}[{i}]")
        elif isinstance(a, bool) or isinstance(b, bool):
            compared += 1
            if a is not b:
                mismatches.append({"path": p, "reason": "bool differs", "original": a, "replay": b})
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
            compared += 1
            # relative 1e-5 / absolute 1e-8: exact for most projects, and absorbs the 6-decimal
            # rounding of the DESI extracted-spectrum CSVs (the evidence copies of the spectra)
            if not math.isclose(float(a), float(b), rel_tol=1e-5, abs_tol=1e-8):
                mismatches.append({"path": p, "reason": "numeric difference", "original": _short(a), "replay": _short(b)})
        elif a is None or b is None:
            compared += 1
            if a is not b:
                mismatches.append({"path": p, "reason": "null mismatch", "original": a, "replay": b})
        else:
            compared += 1
            if a != b:
                mismatches.append({"path": p, "reason": "value differs", "original": _short(a), "replay": _short(b)})

    def _short(v: Any, n: int = 300) -> Any:
        s = v if isinstance(v, (int, float, bool)) or v is None else str(v)
        return s if not isinstance(s, str) or len(s) <= n else s[:n - 1] + "…"

    walk(original, replay, path)
    return mismatches, compared


def _package_versions() -> dict[str, str]:
    out = {"python": platform.python_version(), "platform": platform.platform()}
    for mod in ("numpy", "scipy", "astropy", "pandas", "matplotlib", "requests", "pyarrow", "fsspec"):
        try:
            out[mod] = __import__(mod).__version__
        except Exception:
            out[mod] = "not installed"
    return out


def _git_commit(root: Path) -> str:
    import subprocess

    try:
        out = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def receipt_markdown(r: dict[str, Any]) -> str:
    lines = [
        f"# Replay receipt — {r['project']} / {r['run_id']}",
        "",
        f"- **Status:** `{r['status']}`",
        f"- **Replayed (UTC):** {r.get('replayed_at_utc')} · **Runtime:** {r.get('runtime_s')} s",
        f"- **Code commit:** `{r.get('code_commit')}` · **Python:** {r.get('packages', {}).get('python')}",
        f"- **Original run:** `{r.get('run_dir')}`",
        "",
        "## What was checked",
        "",
        f"- Evidence items in original run: {r.get('evidence_items')} · raw-file hashes verified: "
        f"{r.get('evidence_hashes_verified')} ({r.get('evidence_hashes_ok')})",
        f"- HTTP requests served from stored evidence (no network): {r.get('requests_served_from_evidence')}",
        f"- Result fields compared: {r.get('fields_compared')} · mismatches: {r.get('n_mismatches')} "
        "(numeric tolerance: relative 1e-5, absolute 1e-8)",
        f"- Ignored (non-scientific) keys: {', '.join(sorted(IGNORED_KEY_EXACT))}",
        "",
    ]
    if r.get("error"):
        lines += ["## Error", "", "```", str(r["error"])[:2000], "```", ""]
    if r.get("mismatches"):
        lines += ["## Mismatches", "", "| Path | Reason | Original | Replay |", "| --- | --- | --- | --- |"]
        for m in r["mismatches"][:40]:
            lines.append(f"| `{m.get('path')}` | {m.get('reason')} | {str(m.get('original', ''))[:80]} | {str(m.get('replay', ''))[:80]} |")
        lines.append("")
    if r.get("notes"):
        lines += ["## Notes", ""] + [f"- {n}" for n in r["notes"]] + [""]
    lines += [
        "## How to reproduce this replay",
        "",
        "```bash",
        f"python scripts/replay_run.py --project {r['project']}",
        "```",
        "",
        "The replay re-executes `projects/<project>/run.py` in a temporary directory using a `ReplayClient` that serves "
        "every HTTP response from `evidence_raw/` of this run; no network is used. The temporary replay run is deleted "
        "after the comparison; only this receipt is kept.",
        "",
    ]
    return "\n".join(lines)


def replay_run(project: str, run_dir: str | Path, *, root: str | Path = ROOT, keep_temp: bool = False,
               write_receipt: bool = True) -> dict[str, Any]:
    """Replay one run and return (and optionally write) its reproducibility receipt."""
    root = Path(root)
    run_dir = Path(run_dir)
    t0 = time.time()
    run_id = run_dir.name
    receipt: dict[str, Any] = {
        "project": project, "run_id": run_id, "run_dir": rel(run_dir, root), "replayed_at_utc": utc_now(),
        "code_commit": _git_commit(root), "packages": _package_versions(), "status": "error",
        "evidence_items": 0, "evidence_hashes_verified": 0, "evidence_hashes_ok": False,
        "requests_served_from_evidence": 0, "fields_compared": 0, "n_mismatches": 0, "mismatches": [],
        "ignored_keys": sorted(IGNORED_KEY_EXACT), "notes": [], "runtime_s": None,
    }
    tmp: Path | None = None
    try:
        ev_payload = read_json(run_dir / "evidence.json")
        records = [EvidenceRecord(**r) for r in ev_payload.get("records", [])]
        orig_results = read_json(run_dir / "results.json")
        receipt["evidence_items"] = len(records)
        # verify the original evidence hashes before replaying
        ok = 0
        bad: list[str] = []
        for r in records:
            if not r.raw_file:
                continue
            p = root / r.raw_file
            if p.exists() and sha256_file(p) == r.sha256:
                ok += 1
            else:
                bad.append(r.id)
        receipt["evidence_hashes_verified"] = ok
        receipt["evidence_hashes_ok"] = not bad
        if bad:
            receipt["notes"].append(f"original evidence hash failures: {bad[:10]}")

        tmp = Path(tempfile.mkdtemp(prefix=f"astroscout_replay_{project}_"))
        tmp_runs = ensure_dir(tmp / "runs")
        tmp_reports = ensure_dir(tmp / "reports")
        client = ReplayClient(records, root)

        import astroscout_core.config as core_config
        import astroscout_core.report as core_report

        saved_runs, saved_reports = core_config.RUNS_DIR, core_report.REPORTS_DIR
        mod = load_project_module(project, root)
        try:
            core_config.RUNS_DIR = tmp_runs
            core_report.REPORTS_DIR = tmp_reports
            mod.HttpClient = lambda *a, **kw: client  # type: ignore[assignment]
            for attr in ("RUNS_DIR", "REPORTS_DIR"):
                if hasattr(mod, attr):
                    setattr(mod, attr, tmp_runs if attr == "RUNS_DIR" else tmp_reports)
            if project == "crossmatch_hub":
                # the hub's ledger scans other projects' results.json; copy them so the ledger matches
                for pdir in sorted((root / "runs").iterdir()):
                    if not pdir.is_dir() or pdir.name.startswith("_") or pdir.name == project:
                        continue
                    for rd in sorted(pdir.iterdir()):
                        if (rd / "results.json").exists():
                            dest = ensure_dir(tmp_runs / pdir.name / rd.name)
                            for fname in ("results.json", "evidence.json", "negatives.json"):
                                if (rd / fname).exists():
                                    shutil.copyfile(rd / fname, dest / fname)
            if project == "desi_spectra":
                info = _prepare_desi(mod, records, run_dir, tmp, root)
                receipt["notes"].append(f"DESI local caches reconstructed from evidence: {info}")
            entry = getattr(mod, "run", None) or getattr(mod, "run_demo", None)
            if entry is None:
                raise AttributeError(f"{project}/run.py defines neither run() nor run_demo()")
            entry(run_id="replay", offline=False, console=False)
        finally:
            core_config.RUNS_DIR, core_report.REPORTS_DIR = saved_runs, saved_reports

        replay_dir = tmp_runs / project / "replay"
        replay_results = read_json(replay_dir / "results.json")
        mismatches, compared = compare_results(orig_results, replay_results)
        receipt["requests_served_from_evidence"] = len(client.served)
        receipt["fields_compared"] = compared
        receipt["mismatches"] = mismatches[:100]
        receipt["n_mismatches"] = len(mismatches)
        receipt["replay_results_sha256"] = sha256_file(replay_dir / "results.json")
        receipt["original_results_sha256"] = sha256_file(run_dir / "results.json")
        try:
            replay_ev = read_json(replay_dir / "evidence.json")
            receipt["replay_evidence_items"] = replay_ev.get("count", len(replay_ev.get("records", [])))
        except Exception:
            receipt["replay_evidence_items"] = None
        if mismatches:
            receipt["status"] = "mismatch"
        elif not receipt["evidence_hashes_ok"]:
            receipt["status"] = "error"
            receipt["error"] = "original evidence hashes failed before replay"
        else:
            receipt["status"] = "reproduced"
        if len(client.served) < len([r for r in records if r.raw_file]):
            unused_ids = [r.id for r in records if r.raw_file and r.id not in client.used]
            receipt["notes"].append(f"evidence records not requested during replay: {unused_ids[:20]}"
                                    + (" …" if len(unused_ids) > 20 else ""))
    except Exception as exc:  # noqa: BLE001
        receipt["status"] = "error"
        receipt["error"] = f"{type(exc).__name__}: {exc}"
        receipt["traceback"] = traceback.format_exc()[-4000:]
        try:
            receipt["requests_served_from_evidence"] = len(client.served)  # type: ignore[possibly-undefined]
        except Exception:
            pass
    finally:
        receipt["runtime_s"] = round(time.time() - t0, 2)
        if tmp is not None and not keep_temp:
            shutil.rmtree(tmp, ignore_errors=True)

    if write_receipt:
        write_json(run_dir / "replay_receipt.json", receipt)
        (run_dir / "replay_receipt.md").write_text(receipt_markdown(receipt), encoding="utf-8")
    return receipt


def latest_run_dir(project: str, runs_dir: str | Path = RUNS_DIR) -> Path | None:
    cands = [Path(p).parent for p in glob.glob(str(Path(runs_dir) / project / "*" / "results.json"))]
    if not cands:
        return None
    return max(cands, key=lambda d: ((d / "results.json").stat().st_mtime, d.name))


def build_replay_index(root: str | Path = ROOT, runs_dir: str | Path | None = None) -> dict[str, Any]:
    """Collect replay receipts of the latest runs and write reports/replay_index.md/json."""
    from .config import REPORTS_DIR
    from .util import md_table

    root = Path(root)
    runs_dir = Path(runs_dir) if runs_dir is not None else root / "runs"
    rows: list[dict[str, Any]] = []
    for project in REPLAY_PROJECTS:
        rd = latest_run_dir(project, runs_dir)
        if rd is None:
            continue
        receipt_path = rd / "replay_receipt.json"
        if receipt_path.exists():
            r = read_json(receipt_path)
        else:
            r = {"project": project, "run_id": rd.name, "status": "not-replayed", "n_mismatches": None,
                 "fields_compared": None, "requests_served_from_evidence": None, "evidence_items": None}
        r["run_dir_rel"] = rd.relative_to(root).as_posix()
        rows.append(r)
    table_rows = []
    for r in rows:
        status = r.get("status")
        icon = {"reproduced": "reproduced", "mismatch": "MISMATCH", "error": "ERROR"}.get(status, status)
        table_rows.append([
            f"`{r['project']}`", r.get("run_id"), icon, r.get("fields_compared"), r.get("n_mismatches"),
            f"{r.get('evidence_hashes_verified', '—')}/{r.get('evidence_items', '—')}",
            r.get("requests_served_from_evidence"), r.get("runtime_s"),
            f"[receipt](../{r['run_dir_rel']}/replay_receipt.md)" if status != "not-replayed" else "—",
        ])
    md = [
        "# AstroScout replay index — reproducibility receipts",
        "",
        f"Generated (UTC): {utc_now()}",
        "",
        "Each project's latest run was re-executed offline from its stored raw evidence (`evidence_raw/`) with the "
        "`ReplayClient` and compared field-by-field with the committed `results.json`. A `reproduced` status means every "
        "scientific field matched within tolerance (relative 1e-5 / absolute 1e-8) with zero network requests. "
        "See `docs/REPLAY.md` for the method and each run's `replay_receipt.md` for details.",
        "",
        md_table(["Project", "Run", "Status", "Fields compared", "Mismatches", "Evidence hashes", "Requests served from evidence", "Runtime (s)", "Receipt"], table_rows, max_col=400),
        "",
        "Regenerate with `python scripts/replay_run.py --all`.",
        "",
    ]
    out = {"generated_at_utc": utc_now(), "projects": rows, "all_reproduced": all(r.get("status") == "reproduced" for r in rows) and bool(rows)}
    (Path(REPORTS_DIR) / "replay_index.md").write_text("\n".join(md), encoding="utf-8")
    write_json(Path(REPORTS_DIR) / "replay_index.json", out)
    return out
