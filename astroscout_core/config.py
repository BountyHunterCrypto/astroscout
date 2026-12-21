"""Shared configuration and paths for AstroScout.

AstroScout is a workspace of independent, evidence-first astronomy pipelines.
Every pipeline writes a self-contained run directory under ``runs/<project>/<run_id>/``
containing:

* ``log.md`` / ``log.jsonl``       -- step-by-step astronomer-facing run log
* ``evidence.json`` / ``.md``/``.jsonl`` -- every external fact with URL + SHA-256
* ``evidence_raw/``                -- byte-exact copies of the raw responses
* ``report.md`` / ``report.json``  -- final findings report with citations
* ``results.json``                 -- machine-readable results
* ``artifacts/``                   -- plots and derived tables

Paths are resolved relative to the ``astroscout`` workspace root so the whole
repository is relocatable.
"""
from __future__ import annotations

import datetime as _dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT / "data" / "cache"
RUNS_DIR = ROOT / "runs"
REPORTS_DIR = ROOT / "reports"
DOCS_DIR = ROOT / "docs"
PROJECTS_DIR = ROOT / "projects"

USER_AGENT = "AstroScout/0.1 (open-source astronomy evidence pipeline; https://github.com/BountyHunterCrypto/astroscout)"

PROJECT_PREFIXES = {
    "tess_exoplanets": "TESS",
    "kepler_exoplanets": "KEPLER",
    "jwst_followup": "JWST",
    "rubin_asteroids": "RUBIN",
    "legacysurvey_asteroids": "LEGACY",
    "desi_spectra": "DESI",
    "gaia_astrometry": "GAIA",
    "hipparcos_astrometry": "HIP",
    "crossmatch_hub": "HUB",
    "host_catalog": "HOST",
    "injection_recovery": "INJ",
    "time_audit": "TIME",
    "alert_dossier": "ALERT",
    "literature_prior": "LIT",
}


def utc_now() -> str:
    """Current UTC time as an ISO-8601 string with a trailing Z."""
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def new_run_id() -> str:
    """Filesystem-safe UTC timestamp used as a run identifier."""
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def slugify(text: str, max_len: int = 60) -> str:
    """Turn arbitrary text into a short, filesystem-safe slug."""
    text = re.sub(r"[^A-Za-z0-9._-]+", "_", str(text)).strip("_.")
    return (text or "item")[:max_len]


def rel(path: str | Path, base: str | Path | None = None) -> str:
    """Return *path* relative to *base* (default: workspace root) using forward slashes."""
    base = Path(base) if base is not None else ROOT
    p = Path(path)
    try:
        return p.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def new_run_dir(project: str, run_id: str | None = None, base: str | Path | None = None) -> Path:
    """Create and return ``runs/<project>/<run_id>/``."""
    run_id = run_id or new_run_id()
    root = Path(base) if base is not None else RUNS_DIR
    d = root / project / run_id
    (d / "artifacts").mkdir(parents=True, exist_ok=True)
    (d / "evidence_raw").mkdir(parents=True, exist_ok=True)
    return d
