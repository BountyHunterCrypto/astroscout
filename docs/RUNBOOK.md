# AstroScout runbook

## Setup

Requirements: Python 3.11+ (verified with 3.15 on Windows 11), internet access to the astronomy archives listed in `docs/SOURCES.md`.

```bash
cd astroscout
pip install -r requirements.txt
```

`requirements.txt`: numpy, scipy, astropy, pandas, matplotlib, requests, pyarrow, fsspec, aiohttp, pytest. (`astroquery` is optional and not required by the pipelines.)

## Run everything

```bash
python run_all.py                 # live: run all 9 projects, verify hashes, write reports/index.md
python run_all.py --offline       # reuse cached HTTP responses only
python run_all.py --only tess_exoplanets,jwst_followup
python run_all.py --skip crossmatch_hub
python run_all.py --timeout 2400  # per-project timeout in seconds
```

The orchestrator runs projects in this order: `tess_exoplanets`, `kepler_exoplanets`, `jwst_followup`, `rubin_asteroids`, `legacysurvey_asteroids`, `desi_spectra`, `gaia_astrometry`, `hipparcos_astrometry`, `crossmatch_hub`. The hub runs last so its `reports/candidate_ledger.md` sees every other project's latest `results.json`. Console output for each project is saved to `runs/_orchestrator/<run_id>/<project>.out`.

## Run a single project

```bash
python projects/<project>/run.py              # live (uses cache when the network is unavailable)
python projects/<project>/run.py --offline    # cache only
python projects/<project>/run.py --run-id myrun
python projects/<project>/run.py --no-console
```

Each run creates `runs/<project>/<run_id>/` and copies the report to `reports/<project>.md`.

### Cross-match hub subcommands

```bash
python projects/crossmatch_hub/run.py                                   # demo dossiers (WASP-39 b, 433 Eros) + ledger
python projects/crossmatch_hub/run.py cone --ra 217.3266 --dec -3.4445 --radius 60
python projects/crossmatch_hub/run.py dossier --name "WASP-39 b"
python projects/crossmatch_hub/run.py ledger
```

## Tests

```bash
python -m pytest tests -q                      # shared core tests (local HTTP server, no external network)
python -m pytest projects -q                   # all project tests (synthetic; cached-data tests skip if cache absent)
python -m pytest tests projects -q             # everything
```

## Verify evidence integrity

```bash
python scripts/verify_evidence.py
python scripts/verify_evidence.py --project tess_exoplanets
python scripts/verify_evidence.py --json
```

Every `evidence.json` under `runs/` is checked: each raw file must exist and its SHA-256 must match the recorded hash. Exit code 1 on any mismatch.

## Verify citations

```bash
python scripts/verify_citations.py           # offline: registry fields, key mappings, report sections (run in CI)
python scripts/verify_citations.py --online  # also resolve every DOI through the doi.org handle API (45/45 resolved)
python scripts/verify_citations.py --json
```

## Replay claims from stored evidence (no network)

```bash
python scripts/replay_run.py --project tess_exoplanets     # one project: re-execute from evidence_raw, compare results
python scripts/replay_run.py --all                         # every project in a fresh subprocess + reports/replay_index.md
python scripts/replay_run.py --index-only                  # rebuild the replay index from existing receipts
```

Each replay writes `replay_receipt.json` / `replay_receipt.md` into the run directory and prints
`[reproduced]` (0 mismatches) or the mismatch paths. Exit code 0 only if every replayed project reproduced.
See [`docs/REPLAY.md`](REPLAY.md).

## Negative-evidence registry

```bash
python scripts/build_negative_registry.py   # aggregate runs/*/*/negatives.json -> reports/negative_evidence_registry.md/json
python scripts/verify_evidence.py           # also re-hashes negatives_raw/
```

See [`docs/NEGATIVE_EVIDENCE.md`](NEGATIVE_EVIDENCE.md).

## New cross-facility projects

```bash
python projects/host_catalog/run.py            # host dossiers + negative evidence (Gaia, NSS, Hipparcos, Legacy DR10, MAST)
python projects/injection_recovery/run.py      # BLS injection-recovery completeness for the TESS pi Men c light curve
python projects/time_audit/run.py              # time scales/epochs and the TAI->UTC impact on asteroid residuals
python projects/alert_dossier/run.py           # Fink/Rubin alert -> cross-matched dossier; --serve PORT for local HTTP API
python projects/literature_prior/run.py        # arXiv/OpenAlex/Crossref prior-work check with grounded snippets
```

## Refresh reports after a core change (no network)

```bash
python scripts/refresh_reports.py                    # all projects' latest runs
python scripts/refresh_reports.py --project jwst_followup
```

This re-renders `evidence.json`/`evidence.md` (attaching source citations) and `report.md`/`report.json` (adding the citations section) from the existing run data; raw evidence files are untouched, so SHA-256 hashes remain valid.

## Regenerate docs

```bash
python scripts/build_docs.py     # writes docs/GLOSSARY.md, SOURCES.md, BIBLIOGRAPHY.md, references.bib, references.json
```

## Where to look

| What | Where |
|---|---|
| Master dashboard | `reports/index.md` (machine-readable: `reports/index.json`) |
| Latest report per project | `reports/<project>.md` |
| Master candidate ledger (built by hub) | `reports/candidate_ledger.md` |
| Replay index (reproducibility receipts) | `reports/replay_index.md` · `reports/replay_index.json` · run-level `replay_receipt.md` |
| Negative-evidence registry (all runs) | `reports/negative_evidence_registry.md` · `.json` |
| Host Dossier Catalog | `runs/host_catalog/<run>/artifacts/host_catalog.csv` / `.json` |
| Full run outputs | `runs/<project>/<run_id>/{report.md,report.json,evidence.json,evidence.md,evidence_raw/,log.md,log.jsonl,results.json,artifacts/}` |
| Glossary for astronomers | `docs/GLOSSARY.md` |
| Source registry (archives, URLs, citations) | `docs/SOURCES.md` |
| Verified bibliography for data and conclusions | `docs/BIBLIOGRAPHY.md` · `docs/references.bib` (BibTeX) · `docs/references.json` |
| Evidence standard (incl. citations, negatives, replay) | `docs/EVIDENCE_STANDARD.md` · `docs/REPLAY.md` · `docs/NEGATIVE_EVIDENCE.md` |
| Architecture | `docs/ARCHITECTURE.md` |

## Cache behaviour and offline mode

- Cache location: `data/cache/<project>/<slug>_<hash16>.bin` + `.meta.json` (URL, status, headers, retrieval timestamp, SHA-256).
- Cache key: hash of method + URL + sorted query parameters + body, or an explicit `cache_key`.
- Online mode tries the network first; on repeated failure (connection errors, 429/5xx after retries) it falls back to a cached copy and marks it `from_cache=True` with `stale_reason`. Evidence keeps the original retrieval timestamp and notes the fallback.
- Offline mode (`--offline`) reads the cache only and raises `CacheMissError` for anything not cached.
- The cache is gitignored; the reference runs' evidence copies (`runs/**/evidence_raw/`) are committed so every claim can be audited without re-downloading.

## Known operational caveats

- **Data Lab TAP** occasionally returns JDBC connection-pool timeouts; `crossmatch.datalab_tap` retries with backoff.
- **CDS Strasbourg hosts** (`*.cds.unistra.fr`) were unreachable from the build environment; the Hipparcos-2 query uses the Harvard VizieR mirror (`vizier.cfa.harvard.edu`) and the evidence record says so. SIMBAD was not reachable; name resolution uses the NASA Exoplanet Archive and JPL SBDB.
- **Rubin Science Platform** (`data.lsst.cloud`) requires an account with data rights; the Rubin project uses the public Fink/LSST broker API instead. Fink's `ssobulk` endpoint returns only documentation on GET; use `ssoft` + `sso?n_or_d=...`.
- **DESI coadd files** are 200-300 MB; the DESI project uses HTTP Range partial reads (`astroscout_core.fits_http`) and small per-tile `redrock`/`emline` files.
- **Zenodo 10161743** (WASP-39 b benchmark archive) is 1.7 GB and is cited, not downloaded.
- **Archive values change over time**; every evidence item records its retrieval timestamp.
- **Timeouts**: Gaia TAP and Fink endpoints can take tens of seconds; per-request timeouts are 60-240 s with retries. `run_all.py --timeout` defaults to 1800 s per project.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `CacheMissError` in `--offline` mode | Run the project once online (or `python run_all.py`) to populate `data/cache/<project>/` |
| `Unknown glossary key` | Use a key from `astroscout_core/glossary.py` (`GLOSSARY.keys()`) |
| `Unknown source key` | Use a key from `astroscout_core/provenance.py` (`SOURCES.keys()`) |
| `verify_evidence.py` reports HASH-MISMATCH | A raw evidence file was modified; re-run the project to regenerate the run directory |
| Data Lab pool error | Re-run; the helper retries automatically with increasing waits |
| Project fails midway | See `runs/<project>/<run_id>/log.md` (the error step includes the traceback) and `runs/_orchestrator/<run_id>/<project>.out` |
