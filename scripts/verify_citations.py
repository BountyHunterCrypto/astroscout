#!/usr/bin/env python
"""Verify the AstroScout citation registry and its use by projects/evidence.

Offline checks (default, run in CI):
  * every reference has the required fields and a plausible DOI or URL;
  * no two references share a DOI;
  * every citation key used in SOURCE_CITATIONS, PROJECT_CITATIONS and
    SOFTWARE_CITATIONS exists in REFERENCES;
  * every SOURCE_CITATIONS key is a real provenance source key;
  * every project has data and conclusion citations, and all referenced keys exist;
  * every project report produced by the refresh pipeline contains the citation section
    (checked for runs/*/*/report.json where present).

Optional online check (``--online``):
  * resolves every unique DOI through the doi.org handle API
    (https://doi.org/api/handles/<doi>); skipped/failed lookups are reported.

Exit code 0 if all checks pass, 1 otherwise.

Usage:
    python scripts/verify_citations.py [--online] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core.citations import (  # noqa: E402
    PROJECT_CITATIONS, REFERENCES, SOFTWARE_CITATIONS, SOURCE_CITATIONS, all_citation_keys_used, get_ref,
)
from astroscout_core.provenance import SOURCES  # noqa: E402

ALLOWED_TYPES = {"paper", "preprint", "data", "software", "archive"}
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def offline_checks() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    seen_dois: dict[str, str] = {}
    for key, r in REFERENCES.items():
        if r.key != key:
            errors.append(f"reference {key}: .key field is {r.key!r}")
        for fld in ("short", "authors", "title", "venue", "type"):
            if not getattr(r, fld):
                errors.append(f"reference {key}: missing field {fld}")
        if not isinstance(r.year, int) or not (1800 <= r.year <= 2030):
            errors.append(f"reference {key}: implausible year {r.year!r}")
        if r.type not in ALLOWED_TYPES:
            errors.append(f"reference {key}: unknown type {r.type!r}")
        if r.doi:
            if not DOI_RE.match(r.doi):
                errors.append(f"reference {key}: malformed DOI {r.doi!r}")
            d = r.doi.lower()
            if d in seen_dois:
                errors.append(f"reference {key}: DOI {r.doi} duplicates {seen_dois[d]}")
            seen_dois[d] = key
        elif not r.url:
            errors.append(f"reference {key}: has neither DOI nor URL")
        if r.doi and r.url:
            warnings.append(f"reference {key}: both doi and url set (url ignored in favour of DOI)")
        if not r.verified_via:
            warnings.append(f"reference {key}: no verified_via note")

    def check_keys(where: str, keys: list[str]) -> None:
        for k in keys:
            if k not in REFERENCES:
                errors.append(f"{where}: unknown citation key {k!r}")

    for sk, keys in SOURCE_CITATIONS.items():
        if sk not in SOURCES:
            errors.append(f"SOURCE_CITATIONS: unknown provenance source key {sk!r}")
        check_keys(f"SOURCE_CITATIONS[{sk}]", keys)

    for proj, spec in PROJECT_CITATIONS.items():
        data = spec.get("data", [])
        concl = spec.get("conclusions", [])
        if not data:
            errors.append(f"PROJECT_CITATIONS[{proj}]: no data citations")
        if not concl:
            errors.append(f"PROJECT_CITATIONS[{proj}]: no conclusion citations")
        check_keys(f"PROJECT_CITATIONS[{proj}].data", data)
        for i, c in enumerate(concl):
            if not c.get("claim"):
                errors.append(f"PROJECT_CITATIONS[{proj}].conclusions[{i}]: empty claim")
            if not c.get("refs"):
                errors.append(f"PROJECT_CITATIONS[{proj}].conclusions[{i}]: no refs")
            check_keys(f"PROJECT_CITATIONS[{proj}].conclusions[{i}]", c.get("refs", []))
        # resolve every reference to be sure
        for k in data:
            if k in REFERENCES:
                get_ref(k)

    check_keys("SOFTWARE_CITATIONS", SOFTWARE_CITATIONS)

    # projects present in the workspace but missing from the citation registry
    projects_dir = ROOT / "projects"
    if projects_dir.exists():
        for d in sorted(projects_dir.iterdir()):
            if d.is_dir() and (d / "run.py").exists() and d.name not in PROJECT_CITATIONS:
                errors.append(f"project {d.name!r} has no entry in PROJECT_CITATIONS")

    used = all_citation_keys_used()
    unused = sorted(set(REFERENCES) - used)
    if unused:
        warnings.append("references defined but not used in any mapping: " + ", ".join(unused))

    # provenance sources without a citation mapping (informational)
    unmapped = sorted(set(SOURCES) - set(SOURCE_CITATIONS))
    if unmapped:
        warnings.append("provenance sources without SOURCE_CITATIONS mapping: " + ", ".join(unmapped))

    # reports (if present) must contain the citation section
    for rj in sorted((ROOT / "runs").glob("*/*/report.json")):
        try:
            payload = json.loads(rj.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{rj}: cannot read report.json: {exc}")
            continue
        proj = payload.get("project")
        if proj in PROJECT_CITATIONS:
            cites = payload.get("citations") or {}
            if not cites.get("data") or not cites.get("conclusions"):
                errors.append(f"{rj.parent.relative_to(ROOT)}: report.json lacks resolved citations "
                              "(run scripts/refresh_reports.py or re-run the project)")
            md = rj.parent / "report.md"
            if md.exists() and "## Citations for data used and conclusions made" not in md.read_text(encoding="utf-8"):
                errors.append(f"{rj.parent.relative_to(ROOT)}/report.md lacks the citations section")

    return errors, warnings


def online_doi_checks() -> tuple[list[str], list[str]]:
    """Resolve every unique DOI via the doi.org handle API."""
    import requests

    errors: list[str] = []
    warnings: list[str] = []
    seen: dict[str, list[str]] = {}
    for key, r in REFERENCES.items():
        if r.doi:
            seen.setdefault(r.doi, []).append(key)
    ok = 0
    for doi, keys in seen.items():
        try:
            resp = requests.get(f"https://doi.org/api/handles/{doi}", timeout=30,
                                headers={"User-Agent": "AstroScout-citation-verify/0.1"})
            if resp.status_code == 200 and resp.json().get("responseCode") == 1:
                ok += 1
            elif resp.status_code == 429:
                warnings.append(f"doi.org rate-limited while checking {doi} ({', '.join(keys)})")
            else:
                errors.append(f"DOI {doi} ({', '.join(keys)}) did not resolve: HTTP {resp.status_code} {resp.text[:100]}")
        except Exception as exc:  # noqa: BLE001
            warnings.append(f"DOI {doi} ({', '.join(keys)}) lookup error: {type(exc).__name__}: {exc}")
        time.sleep(0.1)
    print(f"doi.org handle API: {ok}/{len(seen)} DOIs resolved")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--online", action="store_true", help="also resolve every DOI via the doi.org handle API")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    errors, warnings = offline_checks()
    if args.online:
        e2, w2 = online_doi_checks()
        errors += e2
        warnings += w2

    n_used = len(all_citation_keys_used())
    n_doi = sum(1 for r in REFERENCES.values() if r.doi)
    summary = {
        "references": len(REFERENCES),
        "references_with_doi": n_doi,
        "references_used": n_used,
        "source_citation_mappings": len(SOURCE_CITATIONS),
        "projects_with_citations": len(PROJECT_CITATIONS),
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"AstroScout citation verification: {len(REFERENCES)} references ({n_doi} with DOI), "
              f"{n_used} used, {len(SOURCE_CITATIONS)} source mappings, {len(PROJECT_CITATIONS)} projects")
        for w in warnings:
            print("  [warn]", w)
        for e in errors:
            print("  [FAIL]", e)
        print("Result:", "OK" if not errors else f"{len(errors)} error(s)")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
