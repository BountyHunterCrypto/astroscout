# AstroScout evidence standard

The user requirement for this workspace is: **log everything, with detailed explanations for astronomers, full evidence for everything, and links tying to sources.** This document defines precisely what that means and how it is enforced.

## 1. What is an evidence item?

Every external fact a pipeline relies on is recorded as an `EvidenceRecord` (see `astroscout_core/evidence.py`). It is created by calling:

```python
ev = store.add(
    claim="MAST CAOM returns 24 TESS SPOC 2-minute light curves for TIC 261136679; selected sector 89.",
    source="mast",                       # key into astroscout_core/provenance.py
    response=resp,                       # HttpResponse from HttpClient
    query={"service": "Mast.Caom.Filtered", "params": {...}},   # what was asked
    excerpt='[{"obs_id": "tess2025042113628-s0089-...", ...}]', # short quote of raw response
    interpretation="The CAOM index is the authoritative product list; filtering to SPOC 2-min *_lc.fits selects the official light curve.",
    caveats="A single sector covers ~4 transits; aliases are checked explicitly.",
    tags=["TESS", "MAST", "product-list"],
)
```

The record contains:

| Field | Meaning |
|---|---|
| `id` | `EV-<PREFIX>-NNNN` (e.g., `EV-TESS-0001`) — cited inline in logs and reports |
| `claim` | The specific factual statement this evidence supports |
| `source_key`, `source_name`, `source_url` | Registry entry: canonical landing page, citation, DOI (when verified) |
| `query_url` | The **exact** URL requested, including query parameters (or the download URL) |
| `query` | Structured query parameters / API request body |
| `doi`, `citation` | DOI and citation when verified; otherwise the archive URL is the citation |
| `retrieved_at_utc` | UTC timestamp when the live response was received (kept on cache fallback) |
| `status_code`, `from_cache`, `stale_reason` | HTTP status; whether served from cache; why live refresh failed |
| `raw_file`, `sha256`, `bytes`, `content_type` | Byte-exact copy in `evidence_raw/`, its SHA-256, size and MIME type |
| `excerpt` | Short excerpt from the raw response (max 1500 chars) |
| `interpretation` | Why this is evidence and what it means |
| `caveats` | Known limitations that affect how the evidence should be read |
| `links`, `tags` | Additional reader links (archive portals, viewers) and searchable tags |
| `citations` | Citation keys (from `astroscout_core/citations.py`) for the data/source, attached automatically from the evidence source key (e.g. `mast` → `mast_archive`, `zenodo_6959427` → `zenodo_6959427` + `wasp39b_co2_2023`) |
| `recorded_at_utc` | When the record was written |

## 2. Where does the raw evidence live?

`runs/<project>/<run_id>/evidence_raw/EV-<PREFIX>-NNNN_<name>.<ext>`

The file is a copy of the exact bytes returned by the server (JSON, FITS, TSV, HTML error page, ZIP, ...). For derived evidence that does not come from a single HTTP response (e.g., a spectrum extracted from a 223 MB DESI coadd via HTTP Range requests), the pipeline stores the derived table as `raw_bytes` and explains the derivation (URL, HDUs, row indices) in the claim/interpretation.

The HTTP cache under `data/cache/<project>/` is separate and gitignored; it exists so pipelines can be re-run without network access (`--offline`). Evidence copies live inside the run directory and are committed with the reports.

## 3. Integrity verification

`python scripts/verify_evidence.py` walks every `runs/*/*/evidence.json`, recomputes the SHA-256 of every raw file and reports:

- total evidence items, verified hashes, failures, citation-only items,
- stale-cache fallbacks (records where live refresh failed and a cached copy was used — the original retrieval timestamp is preserved),
- exit code 1 if any raw file is missing or its hash differs.

The orchestrator `run_all.py` runs the same verification for each project's latest run and records the result in `reports/index.md`. GitHub Actions CI (`.github/workflows/ci.yml`) also runs it on every push.

## 4. Linking

Every report and log entry ties back to sources at three levels:

1. **Exact query link** — the URL that was actually fetched (`query_url`), clickable in Markdown.
2. **Source landing page / citation / DOI** — from `astroscout_core/provenance.py`; `docs/SOURCES.md` is generated from the registry. DOIs are included only where a stable DOI was verified (mission papers, catalogue papers, Zenodo archives, data DOIs); otherwise the canonical archive URL is cited and no DOI is invented.
3. **Reader links** — portal/viewer links where a human can inspect the object (NASA Exoplanet Archive overview, Gaia archive, VizieR, Legacy Survey viewer, Fink, SBDB, MPC, MAST portal, Zenodo records, Nature articles).

## 4b. Citations for the data used and the conclusions made

Citations are a first-class part of the evidence chain, in three layers (all defined in `astroscout_core/citations.py`):

1. **Reference registry (`REFERENCES`).** 57 full bibliographic records: mission/survey papers (TESS, Kepler, JWST, LSST, Legacy Surveys, DESI, Gaia, Hipparcos), discovery papers (pi Men c, HAT-P-7 b, WASP-39 b), JWST ERS WASP-39 b papers (CO₂, PRISM, G395H, NIRISS, NIRCam, benchmark), method papers (BLS, TLS, Mandel & Agol, H–G phase curves, proper-motion anomaly/HGCA, VizieR), software (Astropy, NumPy, SciPy, Matplotlib, Tractor) and data records (Zenodo DOIs, Rubin alert-packet DOI, DESI DR1, NASA Exoplanet Archive, MAST, MPC, SBDB, Horizons). Every DOI (45 of them) was resolved against OpenAlex/DataCite and the doi.org handle API on 2026-12-21; entries without a DOI cite the official archive page, ADS bibcode, arXiv or ASCL record. No DOI or citation is invented.
2. **Evidence-level citations (`SOURCE_CITATIONS`).** Every evidence record automatically receives the citation keys registered for its source key (`EvidenceStore.add` → `citations` field). `evidence.md` prints a **Citations for this data/source** line for each item, so a raw response from Zenodo 6959427 is tied to the Zenodo DOI and the Nature 2023 CO₂ paper, a MAST light curve to MAST and the SPOC/TESS papers, a VizieR Hipparcos query to van Leeuwen (2007) and VizieR, and so on.
3. **Conclusion-level citations (`PROJECT_CITATIONS`).** Each project declares its data references and a list of `{claim, refs}` entries that tie specific conclusions or methods in the report (e.g. "Blind BLS detection", "PDCSAP systematics correction", "CO₂ band detected", "Full model preferred over no-CO₂", "H–G phase-curve fit", "O−C residuals against Horizons", "RUWE/NSS screening", "Hipparcos–Gaia proper-motion anomaly", "Line-based verification of Redrock redshifts", "TESS/Kepler transit depth → radius") to the supporting papers. `ReportBuilder` renders these automatically as the **Citations for data used and conclusions made** section of every report (data table, conclusion table, software list) and stores the resolved citations in `report.json`.

**Generated artefacts and verification**

- `docs/BIBLIOGRAPHY.md`, `docs/references.bib` (BibTeX) and `docs/references.json` are generated from the registry by `python scripts/build_docs.py`.
- `python scripts/verify_citations.py` (run in CI) checks the registry offline: required fields, DOI format, duplicate DOIs, every key used exists, every source key is a real provenance source, every project has data and conclusion citations, and every committed report contains the citations section. `--online` additionally resolves every DOI through the doi.org handle API (45/45 resolved on 2026-12-21).
- `python scripts/refresh_reports.py` re-renders the evidence registers and reports of existing runs (attaching source citations and adding the citations section) without re-querying archives; raw evidence files are untouched, so their SHA-256 hashes remain valid.

## 4c. Negative evidence (non-detections)

Non-detections are recorded with `NegativeStore` (`astroscout_core/negatives.py`) as `NEG-<PREFIX>-NNNN` records in `negatives.json`/`negatives.md`, with raw empty responses in `negatives_raw/`. Each record requires: the question, catalogue, provenance source, exact query URL/parameters, search centre/radius or search description, epoch/date, `n_results = 0` (the store refuses anything else), a byte-exact raw response copy with SHA-256, a **completeness note** stating what the non-detection does and does not imply (footprint, depth, selection function), caveats and automatically attached citations. `scripts/verify_evidence.py` re-hashes `negatives_raw/`; `scripts/build_negative_registry.py` aggregates all runs into `reports/negative_evidence_registry.md`. Full standard: [`docs/NEGATIVE_EVIDENCE.md`](NEGATIVE_EVIDENCE.md).

## 4d. Replayable claims (reproducibility receipts)

Hashes prove the evidence bytes are unchanged; replay proves the numbers follow from them. `scripts/replay_run.py` re-executes a project's `run.py` against a `ReplayClient` that serves every HTTP response from `evidence_raw/` (no network, no cache) and compares the recomputed `results.json` field-by-field with the committed one (numeric tolerance relative 1e-5 / absolute 1e-8; timestamps and provenance flags ignored). A `replay_receipt.json` / `replay_receipt.md` is written into the run directory with status (`reproduced` / `mismatch` / `error`), fields compared, mismatches, evidence hashes verified, requests served from evidence, code commit and package versions. `reports/replay_index.md` summarises all projects; CI runs `python scripts/replay_run.py --all`. Full method: [`docs/REPLAY.md`](REPLAY.md).

## 5. Astronomer-facing explanations

- Every `log.step` requires a `why` written for an astronomer: what physical quantity or method is involved and why the step matters.
- `explanation_keys` attach definitions from `astroscout_core/glossary.py` (e.g., `bls`, `pdcsap`, `odd_even`, `secondary_eclipse`, `ruwe`, `nss_two_body_orbit`, `proper_motion_anomaly`, `transmission_spectroscopy`, `co2_feature`, `chi2_bic`, `absolute_magnitude_h`, `ephemeris_residual`, `redshift`, `range_read`, ...). The glossary has ~45 entries with references; it is also rendered to `docs/GLOSSARY.md`.
- Each step records `inputs`, `outputs`, `result`, `interpretation`, `astronomer_notes` and `caveats`.
- Reports contain an "Interpretation for astronomers" section and a "Limitations and caveats" list; every project README repeats the key caveats.

## 6. Honesty rules

- **No discovery claims from automated matching.** Pipelines label results as recovered known objects (`recovered_known_planet`), cross-matched known objects, or unvetted candidates. The TESS/Kepler projects recover known planets to validate the method; the JWST project characterises a known planet; Rubin/Fink SSO data are already associated with known objects and are independently verified; Legacy Survey asteroid triage reports non-detections as non-detections.
- **No fabricated citations or DOIs.** Only verified DOIs appear in the registry; anything uncertain is cited by its archive URL.
- **Uncertainty and caveats are explicit.** Every quantitative result carries its uncertainty, the assumptions behind it (e.g., uncorrelated PDCSAP errors, box-model depth, simplified PMa, single-sector coverage) and a note on what would be needed to confirm it.
- **Negative results are recorded.** Empty cross-matches (e.g., a host not in Hipparcos, no exoplanet host in a DESI tile) are logged and evidenced like positive results.
- **Cached/stale responses are flagged.** If a live refresh fails and a cached response is used, the evidence record says so.

## 7. Checklist for a pipeline author

- [ ] Every HTTP call goes through `HttpClient(project=...)` with a deterministic `cache_key`.
- [ ] Every external response used is passed to `store.add(...)` with claim, source key, query, excerpt, interpretation, caveats.
- [ ] Derived evidence (extracted rows, computed tables) is stored with `raw_bytes`.
- [ ] Every external source used has a `SOURCE_CITATIONS` mapping (data citations attach automatically to evidence).
- [ ] Every project has `PROJECT_CITATIONS` with data references and conclusion/method citations; `python scripts/verify_citations.py` passes.
- [ ] Empty cross-matches are recorded with `NegativeStore`, including a completeness note; `negatives.md` is embedded in the report.
- [ ] `python scripts/replay_run.py --project <name>` reports `reproduced` (results deterministic; all HTTP via the patched `HttpClient`).
- [ ] Every `log.step` has `why`, `result`, `interpretation`, and `caveats`.
- [ ] `explanation_keys` only use valid glossary keys.
- [ ] `ReportBuilder` summary, findings table, methods, comparison, interpretation, limitations, reproduction are filled in.
- [ ] `results.json` includes verdict, metrics, evidence IDs and `source_keys`.
- [ ] `--offline` works after a live run; tests pass; `verify_evidence.py` passes.
