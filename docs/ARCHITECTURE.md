# AstroScout architecture

AstroScout is a workspace of **independent, runnable astronomy pipelines** that share one evidence/logging core. Each pipeline is a small project under `projects/<name>/` with its own `run.py` CLI, `pipeline.py` numerical core, tests and README. Running a project writes a self-contained, auditable run directory under `runs/<project>/<UTC timestamp>/`.

```
astroscout/
├── astroscout_core/            shared library (no astronomy-specific I/O assumptions)
│   ├── config.py               paths, run ids, slugs, project prefixes
│   ├── provenance.py           registry of archives/missions/papers (URLs, citations, DOIs)
│   ├── citations.py            verified bibliography + source->citation + project->conclusion citations
│   ├── glossary.py             astronomer-facing explanations of every method/quantity/caveat
│   ├── net.py                  cached, retrying HTTP client with provenance for every response
│   ├── evidence.py             EvidenceStore: evidence records + byte-exact raw copies + SHA-256
│   ├── negatives.py            NegativeStore: non-detections with search footprints & completeness notes
│   ├── replay.py               ReplayClient + replay_run: re-execute a run from evidence_raw, compare results, receipt
│   ├── time_audit.py           UTC/TAI/TT/TDB/TCB, BTJD/BKJD/MJD, Gaia/Hipparcos epochs & offsets
│   ├── runlog.py               RunLogger: JSONL + Markdown log with why/result/interpretation/caveats
│   ├── report.py               ReportBuilder: Markdown + JSON report with citations and embedded evidence register
│   ├── crossmatch.py           TAP / VizieR / MAST / SBDB / Horizons / MPC / Fink query helpers
│   ├── fits_http.py            HTTP-Range partial FITS reads (rows of huge DESI coadd files)
│   └── util.py                 JSON sanitising, hashing, Markdown tables, angular separations
├── projects/
│   ├── tess_exoplanets/        reference implementation (read this first)
│   ├── kepler_exoplanets/
│   ├── jwst_followup/
│   ├── rubin_asteroids/
│   ├── legacysurvey_asteroids/
│   ├── desi_spectra/
│   ├── gaia_astrometry/
│   ├── hipparcos_astrometry/
│   └── crossmatch_hub/         unified object dossiers + master candidate ledger
├── scripts/
│   ├── verify_evidence.py      re-hashes every evidence file (and negatives_raw) in every run
│   ├── verify_citations.py     validates the citation registry and its use (--online resolves DOIs)
│   ├── replay_run.py           replays runs from evidence_raw (no network) and writes reproducibility receipts
│   ├── build_negative_registry.py  aggregates negatives.json into reports/negative_evidence_registry.md
│   ├── refresh_reports.py      re-renders evidence/reports of existing runs (no network) after core changes
│   └── build_docs.py           regenerates GLOSSARY, SOURCES, BIBLIOGRAPHY, references.bib/json
├── tests/test_core.py          tests for the shared core (local HTTP server, no external network)
├── docs/                       ARCHITECTURE, EVIDENCE_STANDARD, RUNBOOK, GLOSSARY, SOURCES, BIBLIOGRAPHY,
│                               REPLAY, NEGATIVE_EVIDENCE, references.bib, references.json
├── run_all.py                  orchestrator: runs every project, verifies hashes, writes reports/index.md
├── data/cache/<project>/       HTTP cache (gitignored; rebuilt on demand, supports --offline)
├── runs/<project>/<run_id>/    run outputs (committed for the reference runs)
└── reports/                    latest copy of each report, master index, candidate ledger
```

## Run directory layout

Every project produces the same structure:

| Path | Contents |
|---|---|
| `log.md` | Astronomer-facing run log: scientific question, numbered steps, **Why (for astronomers)**, **How**, inputs, outputs, result, interpretation, astronomer notes, caveats, evidence links |
| `log.jsonl` | The same log as machine-readable JSON lines (one object per step) |
| `evidence.json` / `evidence.jsonl` | Evidence register: one record per external fact, with exact query URL, source registry entry, citations for the data/source, retrieval timestamp, HTTP status, raw file path, SHA-256, excerpt, interpretation, caveats, links, tags |
| `evidence.md` | Human-readable evidence register (summary table + full records incl. data citations) |
| `evidence_raw/` | Byte-exact copies of every raw response, named `EV-<PREFIX>-NNNN_<name>.<ext>` |
| `report.md` / `report.json` | Final report: summary, findings table, methods/data sections, comparison with known-object catalogues, interpretation, limitations, **citations for data used and conclusions made**, sources, reproduction, **full evidence register** |
| `results.json` | All numeric results, checks, verdict, artifact list, evidence IDs, source keys |
| `artifacts/` | Plots (PNG) and derived tables (CSV) referenced by the report |
| `negatives.md` / `negatives.json` / `negatives.jsonl` | Negative-evidence registry (when the project records non-detections): zero-result searches with query URL, search centre/radius, raw empty response copy in `negatives_raw/`, SHA-256 and a completeness note |
| `negatives_raw/` | Byte-exact copies of raw empty responses for negative-evidence records |
| `replay_receipt.md` / `replay_receipt.json` | Reproducibility receipt written by `scripts/replay_run.py`: status, fields compared, mismatches, evidence hashes verified, requests served from evidence, code/package versions |

A copy of the latest report is written to `reports/<project>.md`; `reports/index.md` is the master dashboard; `reports/candidate_ledger.md` is built by the hub from every project's latest `results.json`.

## Data flow

```
archive API  ──► HttpClient (retry, cache, sha256)  ──► HttpResponse
                                                         │
                     ┌───────────────────────────────────┤
                     ▼                                   ▼
              EvidenceStore.add(...)             pipeline.py functions
              (raw copy + hash + metadata)       (pure numerical analysis)
                     │                                   │
                     ▼                                   ▼
              evidence.json/md                   results.json + artifacts/
              (+ SOURCE_CITATIONS)                        │
                     │                                   │
                     └──────────────► ReportBuilder ◄────┘
                                        │  (+ PROJECT_CITATIONS:
                                        │   data + conclusion citations, software)
                                        ▼
                                   report.md/json
                     RunLogger.step(...) ──► log.md / log.jsonl
```

## Design principles

1. **Every external fact is evidence.** Queries go through `HttpClient`; the response object is passed to `EvidenceStore.add`, which copies the bytes into `evidence_raw/` and records the exact URL, timestamp and SHA-256. Derived artefacts that matter (e.g., an extracted DESI spectrum) are also stored as raw bytes.
2. **Interpretation is separate from raw data.** Each evidence record stores a short excerpt of the raw response plus an explicit interpretation and caveats. A reader can check the claim against the bytes.
3. **Logs explain the astronomy.** `log.step` requires a `why` aimed at an astronomer, and can embed explanations from `glossary.py` (e.g., BLS, RUWE, proper-motion anomaly, transmission spectroscopy) with references.
4. **Cache for reproducibility, not for hiding failures.** Live requests refresh the cache; if the network fails and a cached copy exists, the cached copy is used and marked `from_cache=True` with `stale_reason`, while evidence keeps the original retrieval timestamp. `--offline` runs use the cache only.
5. **Known vs candidate is always explicit.** Pipelines label results as recovered known objects, cross-matched known objects, or unvetted candidates, and never claim a new discovery from an automated match.
6. **Independent projects, shared standards.** Projects do not import each other; they share only `astroscout_core`. The hub reads their `results.json` files to build a ledger.

## Project map

| Project | Facilities / archives | Known-object cross-match | Primary outputs |
|---|---|---|---|
| `tess_exoplanets` | MAST (TESS SPOC), NASA Exoplanet Archive `pscomppars`, `toi` | TESS TOI + confirmed planet archive | BLS transit recovery, vetting, folded light curve plot |
| `kepler_exoplanets` | MAST (Kepler long cadence), NASA Exoplanet Archive `pscomppars`, `CUMULATIVE` KOI | Kepler KOI + confirmed planet archive | BLS recovery of a Kepler planet, vetting |
| `jwst_followup` | MAST (JWST program 1366), Zenodo 6959427, NASA Exoplanet Archive | Known planet WASP-39 b | Transmission spectrum, CO2 band metric, model comparison |
| `rubin_asteroids` | Fink/LSST API (`/ssoft`, `/sso`), JPL SBDB, MPC, JPL Horizons | Rubin SSO designations vs SBDB/MPC/Horizons | Light curves, O-C residuals, H-G phase curve |
| `legacysurvey_asteroids` | Legacy Survey DR10 cutouts, NOIRLab Data Lab TAP, Gaia, JPL SBDB/Horizons | WASP-39 host in DR10; asteroid track vs bricks | Cutouts, source detection, blend analysis, archival triage |
| `desi_spectra` | DESI DR1 data portal (redrock, emline, coadd via HTTP Range), NASA Exoplanet Archive, Gaia | DESI targets vs exoplanet hosts in tile footprint | Extracted spectra, line verification, redshift/type check |
| `gaia_astrometry` | Gaia TAP (`gaia_source`, `nss_two_body_orbit`, `sso_observation`, `hipparcos2_best_neighbour`), NASA Exoplanet Archive, Horizons | Known exoplanet hosts; asteroid 433/4/2 | RUWE/excess-noise/NSS table, asteroid residuals |
| `hipparcos_astrometry` | VizieR I/311/hip2 (Harvard mirror), Gaia TAP, NASA Exoplanet Archive | Known exoplanet hosts with Hipparcos entries | Hipparcos-Gaia proper-motion anomaly significances |
| `crossmatch_hub` | NEA, Gaia, VizieR, Data Lab, Fink, MAST cone, SBDB/MPC/Horizons | Object dossiers; aggregates all project results | Dossiers, `reports/candidate_ledger.md` |
| `host_catalog` | NEA, Gaia DR3 (source + NSS), Hipparcos-2 (VizieR), Legacy Survey DR10 (Data Lab), MAST cone | ~10 bright confirmed transiting-planet hosts | Host Dossier Catalog CSV/JSON + negative-evidence registry (search footprints & completeness notes) |
| `injection_recovery` | MAST (TESS SPOC light curve of pi Men c), NEA | Injects synthetic transits at known depths, re-runs the identical BLS search | Completeness curve, 50%/90% completeness depths and Rp, calibrated sensitivity |
| `time_audit` | Astropy time scales, Fink/LSST SSO light curves, JPL Horizons, NEA ephemerides | Rubin/Fink TAI→UTC residuals before/after; BJD→BTJD/BKJD and epoch audits | Time-scale audit table, residuals before/after, epoch audit |
| `alert_dossier` | Fink/LSST alerts, Gaia DR3, Legacy Survey DR10, NEA, MAST cone | Alert position → cross-matched dossier + time normalisation | Dossier report, negative records, optional local HTTP API (`--serve`) |
| `literature_prior` | arXiv API, OpenAlex, Crossref, NEA, JPL SBDB, MPC | Named object prior-work search + catalogue prior check + negative control | Grounded digest with sentence-level citations, prior-work table, negative evidence |

## Adding a new project

1. Copy the structure of `projects/tess_exoplanets/` (`run.py`, `pipeline.py`, `README.md`, `tests/test_pipeline.py`).
2. Put pure numerical/parsing code in `pipeline.py` so it can be unit-tested without network.
3. In `run.py`: create `RunLogger`, `EvidenceStore`, `HttpClient(project=PROJECT)`, call `log.begin(...)`, then `log.step(...)` for every action with `why`/`result`/`interpretation`/`caveats`/`evidence`; pass every `HttpResponse` to `store.add(...)`.
4. Finish with `ReportBuilder` and `write_json(run_dir / "results.json", results)`; wrap the body in `try/except` that logs the failure and finishes with status `failed`.
5. Add `"<project>": "<PREFIX>"` to `PROJECT_PREFIXES` in `astroscout_core/config.py`, the project to `PROJECTS`/`TITLES` in `run_all.py` (and `REPLAY_PROJECTS` in `astroscout_core/replay.py`), and an entry in `PROJECT_CITATIONS` in `astroscout_core/citations.py`.
6. Record non-detections with `NegativeStore` (with a completeness note); keep `results.json` deterministic so `scripts/replay_run.py --project <name>` reports `reproduced`.
7. Add tests, run live, run offline, run `python scripts/verify_evidence.py`, `python scripts/verify_citations.py`, `python scripts/replay_run.py --project <name>`.
