# AstroScout

**Evidence-first astronomy pipelines that scour public observatory archives for exoplanets and asteroids, cross-reference everything with known-object catalogues, and log every step, every number and every source.**

AstroScout is a workspace of nine independent, runnable projects covering the facilities named in the brief — **TESS, Kepler, JWST, Rubin Observatory (LSST), LegacySurvey.org, DESI, Gaia and Hipparcos** — plus a **cross-match hub** that ties them together into object dossiers and a master candidate ledger.

It is built for astronomers: every run produces a step-by-step log explaining *why* each operation matters physically, and a report in which **every external fact is backed by an evidence record containing the exact query URL, the retrieval timestamp, a byte-exact copy of the raw response and its SHA-256 hash**, plus links to the source archive, paper and DOI.

> **Honesty note.** These are automated recovery, characterisation and cross-matching pipelines. They recover known planets to validate the methods, characterise a known JWST target, and independently cross-match known asteroids — they do **not** claim new discoveries. Every result is labelled `recovered known object`, `cross-matched known object`, or `candidate (unvetted)`, with its caveats.

## Projects

| Project | Facility / archive | What it does | Report |
|---|---|---|---|
| [`tess_exoplanets`](projects/tess_exoplanets/) | TESS (MAST SPOC), NASA Exoplanet Archive | Blind BLS transit search on a public 2-minute light curve; recovers **pi Men c** (TOI-144.01); odd–even, secondary-eclipse and alias vetting; comparison with archive | [report](reports/tess_exoplanets.md) |
| [`kepler_exoplanets`](projects/kepler_exoplanets/) | Kepler (MAST long cadence), NASA Exoplanet Archive, KOI table | Blind BLS recovery of a known Kepler planet with long-cadence vetting and KOI cross-match | [report](reports/kepler_exoplanets.md) |
| [`jwst_followup`](projects/jwst_followup/) | JWST ERS programme 1366 (MAST), Zenodo 6959427 | Transmission spectrum of **WASP-39 b** (NIRSpec PRISM); 4.3 µm CO₂ band metric and full-vs-no-CO₂ model comparison | [report](reports/jwst_followup.md) |
| [`rubin_asteroids`](projects/rubin_asteroids/) | Rubin/LSST alerts via Fink public API, JPL SBDB, MPC, JPL Horizons | Light curves of Rubin-detected Solar System objects; independent SBDB/MPC/Horizons cross-match; (O−C) residuals; H–G phase curve | [report](reports/rubin_asteroids.md) |
| [`legacysurvey_asteroids`](projects/legacysurvey_asteroids/) | Legacy Survey DR10 (cutouts + NOIRLab Data Lab Tractor), Gaia, JPL | WASP-39 host cross-match and blend/dilution analysis in DR10 imaging; asteroid ephemeris triage across DR10 bricks | [report](reports/legacysurvey_asteroids.md) |
| [`desi_spectra`](projects/desi_spectra/) | DESI DR1 data portal (redrock, emline, coadd via HTTP Range), NASA Exoplanet Archive, Gaia | Independent line/redshift verification of DESI spectra and cross-match of DESI targets with known exoplanet hosts and Gaia | [report](reports/desi_spectra.md) |
| [`gaia_astrometry`](projects/gaia_astrometry/) | Gaia DR3 TAP (`gaia_source`, `nss_two_body_orbit`, `sso_observation`, `hipparcos2_best_neighbour`), Horizons | RUWE / excess-noise / orbital-solution companion indicators for known exoplanet hosts; Gaia asteroid astrometry vs Horizons residuals | [report](reports/gaia_astrometry.md) |
| [`hipparcos_astrometry`](projects/hipparcos_astrometry/) | Hipparcos-2 (VizieR I/311/hip2), Gaia DR3 | Hipparcos–Gaia long-baseline proper-motion anomalies of known exoplanet hosts and acceleration significance | [report](reports/hipparcos_astrometry.md) |
| [`crossmatch_hub`](projects/crossmatch_hub/) | All of the above | Positional/name dossiers across NASA Exoplanet Archive, Gaia, Hipparcos, Legacy Survey, Fink, MAST, SBDB/MPC/Horizons; master candidate ledger | [report](reports/crossmatch_hub.md) |

**Master dashboard:** [`reports/index.md`](reports/index.md) · **Candidate ledger:** [`reports/candidate_ledger.md`](reports/candidate_ledger.md)

## Reference run snapshot (2026-12-21, live archives)

All nine projects ran end-to-end against the live public archives: **9/9 completed, 184 evidence items (179 raw-file SHA-256 hashes verified + 5 citation-only), 0 verification failures, 181 tests passing**. The committed runs are the authoritative outputs:

| Project | Committed run | Verdict | Headline result | Evidence |
|---|---|---|---|---|
| TESS | [`runs/tess_exoplanets/20261221T095710Z`](runs/tess_exoplanets/20261221T095710Z/report.md) | `recovered_known_planet` | pi Men c recovered: P = 6.268315 d (+79 ppm vs archive 6.267823 d), depth 270.9 ± 4.3 ppm (archive 267.6), epoch +0.01 h, Rp 2.14 R⊕ (archive 2.11); odd–even 2.18σ | 4 |
| Kepler | [`runs/kepler_exoplanets/20261221T095732Z`](runs/kepler_exoplanets/20261221T095732Z/report.md) | `recovered_known_planet` | HAT-P-7 b (Kepler-2 b) recovered: P = 2.204604 d (−62 ppm vs archive), depth 5947.5 ppm (99.1% of archive 6000), Rp 16.82 R⊕ (archive 16.93), epoch −0.02 h | 6 |
| JWST | [`runs/jwst_followup/20261221T095750Z`](runs/jwst_followup/20261221T095750Z/report.md) | `co2_band_detected_characterisation_of_known_planet` | WASP-39 b 4.2–4.4 µm CO₂ band excess +1035 ± 61 ppm (17.0σ, conservative correlated error); negative controls −0.93σ / +1.41σ; Δχ² = 788.2 (full vs no-CO₂ model, N = 51) | 24 |
| Rubin/LSST | [`runs/rubin_asteroids/20261221T095757Z`](runs/rubin_asteroids/20261221T095757Z/report.md) | `verified_known_solar_system_objects` | 5 Solar System objects, 437 Rubin detections, 5/5 identities verified (Fink ↔ SBDB ↔ MPC); median O−C residuals 0.051–0.084″; H–G fits agree with SSoFT H within 0.037 mag | 32 |
| Legacy Survey | [`runs/legacysurvey_asteroids/20261221T095826Z`](runs/legacysurvey_asteroids/20261221T095826Z/report.md) | host identified; Eros non-detection expected | WASP-39 host = Tractor ls_id 10995442468783549 = Gaia DR3 3643098875168270592 at 0.009″; r-band blend fraction 1.5×10⁻⁴ (dilution negligible, +3.5 ppm); Eros: 4 bricks triaged, 0 detections because no contemporaneous exposure (visits 145–547 d from crossings) | 36 |
| DESI | [`runs/desi_spectra/20261221T100714Z`](runs/desi_spectra/20261221T100714Z/report.md) | 3/3 spectra consistent; no exoplanet host in tile | QSO z = 2.2524 (Lyα, C IV, C III], Mg II), galaxy z = 0.3700 ([O II], Hβ, [O III], Hα), star (Ca II, Mg I, Na D absorption; RV −18.3 km/s); QSO and star match Gaia DR3 within 0.008″; no known exoplanet host within 2″ in tile 1 or 5 nearby tiles | 21 |
| Gaia | [`runs/gaia_astrometry/20261221T100743Z`](runs/gaia_astrometry/20261221T100743Z/report.md) | 16/16 hosts matched | 7 hosts RUWE > 1.4, 3 hosts with Gaia NSS two-body solutions (HD 81040, HD 162020, HD 142), union 8; (433) Eros: 128 Gaia observations vs Horizons, median residual 0.184″, RMS 0.349″ | 22 |
| Hipparcos–Gaia | [`runs/hipparcos_astrometry/20261221T100903Z`](runs/hipparcos_astrometry/20261221T100903Z/report.md) | acceleration screening of known hosts | 15/15 hosts in Hipparcos-2, 14/15 in Gaia DR3; 8 acceleration candidates: gam Cep 111σ, tau Boo 102σ, HD 206893 21σ, HD 39091 9.2σ, eps Eri 7.4σ, HR 8799 7.1σ, bet Pic 6.2σ, ups And 4.3σ (marginal) | 22 |
| Cross-match hub | [`runs/crossmatch_hub/20261221T101856Z`](runs/crossmatch_hub/20261221T101856Z/report.md) | dossiers + ledger built | WASP-39 b: NEA 0.000″, Gaia 0.009″, Legacy DR10 0.009″, MAST 777 observations, Fink/Hipparcos empty; (433) Eros: SBDB + Horizons + 21,303 MPC observations; master ledger over all 8 other projects | 17 |

## Quick start

```bash
pip install -r requirements.txt

# run everything live, verify every evidence hash, build the master index
python run_all.py

# or rerun from the HTTP cache with no network
python run_all.py --offline

# run one project
python projects/tess_exoplanets/run.py

# tests
python -m pytest tests projects -q

# verify the SHA-256 of every stored raw evidence file
python scripts/verify_evidence.py

# verify the citation registry (add --online to resolve every DOI via doi.org)
python scripts/verify_citations.py
```

Requires Python 3.11+ (verified on Python 3.15 / Windows 11). See [`docs/RUNBOOK.md`](docs/RUNBOOK.md) for subcommands, cache behaviour and troubleshooting.

## What each run produces

Every project writes a self-contained run directory `runs/<project>/<UTC timestamp>/`:

| File | What it contains |
|---|---|
| `log.md` / `log.jsonl` | Astronomer-facing run log: scientific question, numbered steps with **Why (for astronomers)**, **How**, inputs, result, interpretation, caveats and evidence links |
| `evidence.md` / `evidence.json` / `evidence.jsonl` | Full evidence register: every external fact with exact query URL, source citation/DOI, **citations for the data/source**, retrieval time, HTTP status, raw file path, SHA-256, excerpt, interpretation and caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (JSON, FITS, TSV, ZIP, extracted tables) |
| `report.md` / `report.json` | Final report: summary, findings, methods, comparison with known-object catalogues, interpretation for astronomers, limitations, **citations for data used and conclusions made**, sources, reproduction, **full evidence register** |
| `results.json` | Machine-readable results, vetting checks, verdict, artifact list, evidence IDs |
| `artifacts/` | Plots and derived tables |

The latest report of each project is copied to `reports/<project>.md`; `reports/index.md` is the master dashboard with status, verdict, evidence counts and hash-verification results for every project.

## The evidence standard

- **Every external fact is an evidence item** (`EV-<PREFIX>-NNNN`) created from the actual HTTP response: raw bytes are copied into `evidence_raw/` and hashed with SHA-256; the exact request URL and UTC retrieval time are stored.
- **Integrity is verifiable**: `scripts/verify_evidence.py` re-hashes every raw file in every run; `run_all.py` and GitHub Actions CI run the same check.
- **Links at three levels**: exact query/download URL · archive landing page + citation + DOI (only verified DOIs; see [`docs/SOURCES.md`](docs/SOURCES.md)) · reader links (NASA Exoplanet Archive overview, Gaia archive, VizieR, Legacy Survey viewer, Fink, JPL SBDB, MPC, MAST portal, Zenodo, Nature).
- **Astronomer explanations everywhere**: each log step carries a physical/methodological `why`; ~45 glossary entries ([`docs/GLOSSARY.md`](docs/GLOSSARY.md), generated from `astroscout_core/glossary.py`) explain BLS, transit depth/SNR, limb darkening, odd–even tests, secondary eclipses, PDCSAP, transmission spectroscopy, the 4.3 µm CO₂ band, Δχ²/BIC, Rubin alerts, SSOs, H–G phase curves, ephemeris residuals, tracklets, precovery, Legacy Survey DR10, the Tractor, DESI redshifts/emission lines, HTTP Range reads, Gaia astrometry, RUWE, excess noise, NSS orbital solutions, proper-motion anomalies and Hipparcos–Gaia linking.
- **Cached ≠ hidden**: live requests refresh the cache; if the network fails and a cached response is used, it is flagged `from_cache` with `stale_reason` while the original retrieval timestamp is preserved.
- **Citations for data and conclusions**: every evidence item automatically carries the references registered for its source (e.g. MAST → MAST archive; Zenodo 6959427 → Zenodo DOI + the Nature 2023 CO₂ paper). Every report has a **Citations for data used and conclusions made** section that lists the data references, then maps each conclusion/method (e.g. "4.2–4.4 µm CO₂ band detected", "Blind BLS detection", "RUWE screening", "H–G phase-curve fit", "Hipparcos–Gaia proper-motion anomaly") to the papers that support it, plus software citations (Astropy, NumPy, SciPy, Matplotlib). The registry lives in `astroscout_core/citations.py`; all **45 DOIs were resolved via OpenAlex/DataCite and the doi.org handle API**, and entries without a DOI cite the official archive, ADS bibcode or arXiv/ASCL record. Machine-readable bibliography: [`docs/BIBLIOGRAPHY.md`](docs/BIBLIOGRAPHY.md), [`docs/references.bib`](docs/references.bib) (BibTeX), [`docs/references.json`](docs/references.json). `scripts/verify_citations.py` checks the registry offline (and with `--online` resolves every DOI); CI runs it.

Read the full standard in [`docs/EVIDENCE_STANDARD.md`](docs/EVIDENCE_STANDARD.md) and the architecture in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Repository layout

```
astroscout_core/      shared library: HTTP cache, evidence store, run logger, report builder,
                      provenance registry, citation registry, glossary, archive query helpers, partial FITS reads
projects/             nine independent pipelines (each with run.py, pipeline.py, tests, README)
scripts/              verify_evidence.py, verify_citations.py, refresh_reports.py, build_docs.py
docs/                 ARCHITECTURE, EVIDENCE_STANDARD, RUNBOOK, GLOSSARY, SOURCES, BIBLIOGRAPHY,
                      references.bib, references.json
tests/                shared-core tests (local HTTP server; no external network)
run_all.py            orchestrator + master index builder
data/cache/           HTTP cache (gitignored, supports --offline)
runs/                 reference run outputs incl. byte-exact evidence copies (committed)
reports/              latest reports, master index, candidate ledger
```

## Sources and attribution

All data come from public archives and missions. The canonical archive links, citations and DOIs are listed in [`docs/SOURCES.md`](docs/SOURCES.md) (generated from `astroscout_core/provenance.py`), and the full verified bibliography — mission and discovery papers, method papers, data releases and software — is in [`docs/BIBLIOGRAPHY.md`](docs/BIBLIOGRAPHY.md) with [`docs/references.bib`](docs/references.bib) and [`docs/references.json`](docs/references.json) (generated from `astroscout_core/citations.py`). Key sources include:

- **NASA Exoplanet Archive** (Caltech/IPAC) — <https://exoplanetarchive.ipac.caltech.edu/>
- **MAST** (TESS, Kepler, JWST) — <https://mast.stsci.edu/>
- **Rubin Observatory / LSST alerts** — <https://rubinobservatory.org/> · **Fink/LSST public API** — <https://api.lsst.fink-portal.org/>
- **Legacy Survey DR10** — <https://www.legacysurvey.org/> · **NOIRLab Astro Data Lab** — <https://datalab.noirlab.edu/>
- **DESI DR1** — <https://data.desi.lbl.gov/public/dr1/>
- **Gaia Archive (ESA/DPAC)** — <https://gea.esac.esa.int/archive/>
- **Hipparcos-2 via VizieR I/311** — <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **JPL SBDB / Horizons** — <https://ssd.jpl.nasa.gov/> · **Minor Planet Center** — <https://www.minorplanetcenter.net/>
- **Zenodo 6959427** (WASP-39 b JWST data) — <https://doi.org/10.5281/zenodo.6959427>

Mission/catalogue papers cited with DOIs include Ricker et al. 2015 (TESS), Borucki et al. 2010 (Kepler), Gardner et al. 2006 (JWST), the JWST ERS CO₂ paper (Nature 2023), Carter et al. 2024 (WASP-39 b benchmark), Ivezić et al. 2019 (LSST), Dey et al. 2019 (Legacy Surveys), Gaia Collaboration 2023 (DR3), Halbwachs et al. 2023 (Gaia NSS), van Leeuwen 2007 (Hipparcos-2) and Brandt 2021 (HGCA).

## Limitations

- Pipelines are validated on a small number of representative targets; they are research scaffolding and triage tools, not a substitute for a full survey pipeline.
- Automated cross-matches are positional candidates with reported separations; chance alignments, crowding, epoch differences and catalogue systematics must be considered (each report lists its specific caveats).
- Archive contents and parameters change; every evidence record keeps its retrieval timestamp and raw copy.
- Some services were unavailable from the build environment (CDS Strasbourg hosts including SIMBAD; the Rubin Science Platform requires an account). Alternatives used are documented in [`docs/RUNBOOK.md`](docs/RUNBOOK.md).

## License

MIT — see [`LICENSE`](LICENSE). Astronomy data in `evidence_raw/` remain subject to their archives' terms and citation requirements.
