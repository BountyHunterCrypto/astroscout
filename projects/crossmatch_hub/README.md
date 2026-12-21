# Crossmatch hub (`crossmatch_hub`)

**What it does.** The unified cross-matching and "object dossier" layer of AstroScout. Given a sky position or a named planet/asteroid, the hub queries every archive used by the other projects in one pass — NASA Exoplanet Archive, Gaia DR3, Hipparcos-2 (VizieR), Legacy Survey DR10 (NOIRLab Data Lab), Fink/LSST alerts, MAST, and for Solar System objects JPL SBDB, JPL Horizons, the Minor Planet Center and Fink SSO — reports each counterpart with its angular separation and a clickable link, logs and evidences every query with astronomer-facing explanations, and assembles a **master candidate ledger** from the latest `results.json` of every other project.

It is a **cross-reference and triage tool**: every match is a positional candidate with a quoted separation, not a discovery or a confirmed physical association. DESI DR1 is explicitly *not* queried (spectroscopic survey, no public positional TAP cone service used here) and no DESI result is claimed.

## Subcommands

| Command | What it does |
|---|---|
| `demo` *(default)* | Builds dossiers for **(1) WASP-39 b / WASP-39** at RA 217.3266477, Dec −3.4444994 (20 arcsec cone) and **(2) asteroid (433) Eros** (resolved via JPL SBDB, position from JPL Horizons at the fixed epoch 2026-12-01T00:00 UTC, 20 arcsec cone + MPC + Fink SSO), then builds the master candidate ledger from the other projects' latest results. |
| `cone --ra R --dec D [--radius ARCSEC] [--asteroid NAME] [--label NAME]` | Queries all archives at an arbitrary ICRS position and saves/prints a dossier (same logging, evidence and report machinery; own run directory). Radius defaults to 20 arcsec (clamped 1–300). `--asteroid NAME` additionally runs the SBDB, Horizons, MPC and Fink SSO services for that designation. |
| `dossier --name "WASP-39 b"` / `--name "Ceres"` | Resolves the name — NASA Exoplanet Archive `pscomppars` for confirmed planets and hosts, then JPL SBDB for asteroids — and runs the cone dossier at the resolved position (asteroids: Horizons position at 2026-12-01T00:00 UTC). If neither authority resolves the name, both lookups are logged and evidenced and the run ends gracefully with `verdict: name_not_resolved` and no dossier. |
| `ledger` | Only aggregates the other projects' latest `results.json` into `reports/candidate_ledger.md` (plus a logged, evidence-free run directory). |

All subcommands accept `--offline` (reuse the HTTP cache only), `--run-id RUNID` and `--no-console`. With no subcommand the hub runs `demo`; `python projects/crossmatch_hub/run.py --offline` is therefore the same as `demo --offline`.

```bash
# from the astroscout/ workspace root
python -u projects/crossmatch_hub/run.py                       # demo (live archives, cache fallback)
python -u projects/crossmatch_hub/run.py --offline             # demo from cache only
python -u projects/crossmatch_hub/run.py cone --ra 217.3266477 --dec -3.4444994 --radius 20
python -u projects/crossmatch_hub/run.py dossier --name "WASP-39 b"
python -u projects/crossmatch_hub/run.py dossier --name "Ceres"
python -u projects/crossmatch_hub/run.py ledger                # only rebuild reports/candidate_ledger.md
python -m pytest projects/crossmatch_hub/tests -q
```

## Services queried

| Service (dossier label) | Evidence source key | What is queried | Link |
|---|---|---|---|
| NASA Exoplanet Archive `pscomppars` | `exoplanet_archive` | ADQL `CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', ra, dec, radius_deg))` for confirmed planets/hosts; if that errors, a small RA/Dec box filtered in Python with `angular_sep_arcsec` | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| Gaia DR3 `gaiadr3.gaia_source` | `gaia_archive` | ADQL `CONTAINS/CIRCLE`, `TOP 10` rows of `source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp`; radius = user radius capped to 30 arcsec | <https://gea.esac.esa.int/archive/> |
| Hipparcos-2 (VizieR `I/311/hip2`) | `hip2_catalog` | VizieR ASU TSV on the Harvard mirror: `-c=<ra> <dec> -c.rs=<radius_arcsec> -out=HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag -out.max=5` | <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2> |
| Legacy Survey DR10 Tractor | `datalab` | NOIRLab Data Lab TAP on `ls_dr10.tractor`: RA/Dec box with a `1/cos(dec)` margin, `TOP 200` rows, filtered by angular separation in Python | <https://www.legacysurvey.org/viewer> · <https://datalab.noirlab.edu/> |
| Fink/LSST alerts | `fink_lsst` | `GET /api/v1/conesearch?ra&dec&radius&n=20&output-format=json`; radius = max(cone radius, 60 arcsec) | <https://lsst.fink-portal.org/> · <https://api.lsst.fink-portal.org/> |
| MAST observations | `mast` | `POST /api/v0/invoke` with `Mast.Caom.Cone` (`ra`, `dec`, `radius` in degrees); fallback `Mast.Caom.Filtered` on `s_ra`/`s_dec`; counts by `obs_collection` | <https://mast.stsci.edu/> · [API docs](https://mast.stsci.edu/api/v0/) |
| JPL Small-Body Database | `jpl_sbdb` | `GET sbdb.api?sstr=<designation>&phys-par=1&ca-data=1`: identity, orbit class, elements, H, diameter, albedo, rotation period | <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html> |
| JPL Horizons | `jpl_horizons` | Observer ephemeris, geocentric `500@399`, `COMMAND=<designation>`, `2026-12-01` → `2026-12-02`, step `1d`, quantities `1,20,24` (astrometric ICRF RA/Dec, range and range-rate, S-T-O angle) | <https://ssd.jpl.nasa.gov/horizons/> |
| Minor Planet Center | `mpc` | `get-obs` API with `desigs=[<designation>]`, `output_format=["OBS80"]`; only the number of OBS80 lines and their date range are summarised | <https://www.minorplanetcenter.net/> |
| Fink Solar System detections | `fink_sso` | `GET /api/v1/sso?n_or_d=<designation>&output-format=json`; the bare number is tried first, then the object name as a fallback | <https://api.lsst.fink-portal.org/api/v1/sso> |
| DESI DR1 | `desi_dr1` (source list only) | **Not queried**: "DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here". Recorded explicitly as `not_queried` in every dossier | <https://data.desi.lbl.gov/public/dr1/> |

**Asteroid dossiers.** An asteroid has no fixed sky position, so the dossier starts from the orbit (SBDB) and the Horizons-predicted geocentric astrometric position for the fixed, reproducible epoch **2026-12-01T00:00 UTC**. SBDB, Horizons, MPC and Fink SSO describe the asteroid itself. The generic position services (Exoplanet Archive, Gaia, Hipparcos-2, Legacy Survey, Fink conesearch, MAST) are then queried at that position as **field context at that epoch** — the stars and archival observations along that line of sight, not identifications of the moving object. The asteroid moves (~0.59 deg/day for Eros at this epoch), so the cone centre is valid only for the stated date. The hub does not use SBDB as a cone-search service.

## Dossier output

Each dossier is a JSON record (`results.json`) and a Markdown table (`report.md`) with one row per service:

- **status** — `ok` (rows/matches returned), `empty` (HTTP 200, zero rows), `failed` (query error, recorded with evidence) or `not_queried` (DESI);
- **matches / rows** — rows inside the cone / raw rows returned by the archive (for Data Lab the box rows, for MAST the overlapping observations, for MPC the OBS80 line count);
- **nearest match** — name/id, RA/Dec and angular separation in arcsec (for MAST: the observation whose *field centre* `s_ra`/`s_dec` is closest to the cone centre);
- **key properties** — e.g. planet period/depth/radius, Gaia parallax/RUWE/G, Tractor magnitudes and type, SBDB H/diameter/orbit, Horizons range and phase angle, MAST collection counts;
- **link** — NEA overview, Gaia archive, VizieR `HIP=` page, Legacy Survey viewer at the position, Fink portal, MAST portal, SBDB lookup, MPC object page, Horizons.

Example (from the demo run):

| Service | Status | Matches / rows | Nearest match (RA, Dec deg) | Sep (arcsec) | Key properties |
|---|---|---|---|---|---|
| NASA Exoplanet Archive (pscomppars) | ok | 1 / 1 | WASP-39 b (217.326648, -3.444499) | 0.00 | hostname=WASP-39; pl_orbper=4.055; pl_trandep=2.343; pl_trandur=2.803; pl_rade=14.34 |
| Gaia DR3 (gaiadr3.gaia_source) | ok | 1 / 1 | 3643098875168270592 (217.326645, -3.444499) | 0.01 | parallax=4.643; parallax_error=0.01435; pmra=-19.04; pmdec=0.4373; ruwe=1.059 |
| Hipparcos-2 (VizieR I/311/hip2) | empty | 0 / 0 | — | — | |
| Legacy Survey DR10 (Data Lab Tractor) | ok | 15 / 18 | 10995442468783549 (217.326645, -3.444499) | 0.01 | brickname=2174m035; objid=1469; type=PSF; mag_g=12.49; mag_r=12.01 |
| Fink/LSST alert conesearch | empty | 0 / 0 | — | — | |
| MAST observations (CAOM cone) | ok | 777 / 777 | hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc (217.326648, -3.444499) | 0.00 | collections: HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2 |
| DESI DR1 | not_queried | 0 / 0 | — | — | not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here |

## Master candidate ledger

`ledger` (and every other hub run) scans `runs/*/*/results.json`, **excludes `crossmatch_hub`'s own runs** and non-project directories (`smoke`, `_orchestrator`, ...), orders run directories by name (UTC timestamps) and keeps the **latest readable run per project**. For each project it extracts, defensively with `.get`:

- `verdict` (top-level, else unique nested `verdict` values with their JSON path, else `n/a`);
- object / candidate names from `target`/`targets`/`object`/`candidate`/`planet`/`hosts`/`flagged_hosts`/... (strings, dicts, lists of dicts, role-keyed dicts; purely numeric designations skipped);
- up to 10 selected numeric metrics found breadth-first in nested dicts — `period`, `depth` (unit-neutral; the JSON path is always printed), `snr`, `chi2`, `residuals`, `ruwe`, `n_flagged`, `n_targets`, `n_detections`, `n_hosts`, `redshift`, `parallax_mas`, `duration`, `mass`, `radius`;
- `checks` normalised to `check` / `value` / `verdict` (list of dicts, list of lists or dict-of-dicts);
- evidence count (`evidence_ids` length, else `evidence_count`, else `evidence.json` `count`);
- links to `runs/<project>/<run>/report.md`, `evidence.md`, `log.md` and `results.json`.

It writes `reports/candidate_ledger.md` (links relative to `reports/`) and a copy `candidate_ledger.md` inside the run directory (links relative to `runs/crossmatch_hub/<run>/`), with a summary table, a list of known projects that have **no results yet**, skipped unreadable runs, and per-project details (metrics with their JSON paths, checks tables, links). Because it is rebuilt from scratch on every hub run, projects that finish later are picked up automatically the next time the hub (or `run_all.py`) runs.

## Outputs

Each run creates `runs/crossmatch_hub/<UTC timestamp>/`:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | Step-by-step run log: every step has astronomer-facing `why`, `how`, inputs, result, `interpretation`, `caveats`, `explanation_keys` (valid glossary keys) and evidence links |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: source registry entry, exact query URL/parameters, UTC retrieval time, HTTP status, raw-response copy, SHA-256, excerpt, interpretation, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (JSON, TSV, VOTable, OBS80 text, error payloads) |
| `report.md` / `report.json` | Summary, findings at a glance, one dossier table per object, cross-archive agreement notes, master candidate ledger, limitations, reproduction steps, full evidence register |
| `results.json` | Machine-readable dossiers, per-service statuses/matches/evidence ids, ledger, evidence ids, source keys |
| `candidate_ledger.md` | Run-directory copy of the master candidate ledger |

A copy of the latest report is written to `reports/crossmatch_hub.md`; the ledger is written to `reports/candidate_ledger.md`.

## Evidence standard

Every external query — successful, empty or failed — becomes an evidence item (`EV-HUB-0001`, ...) via `EvidenceStore.add(...)` with:

- the exact query URL / API request and the source registry key (valid keys only: `exoplanet_archive`, `gaia_archive`, `hip2_catalog`, `datalab`, `fink_lsst`, `mast`, `jpl_sbdb`, `jpl_horizons`, `mpc`, `fink_sso`);
- the UTC retrieval time, HTTP status, and a **byte-exact copy** of the raw response in `evidence_raw/` with its SHA-256;
- a short excerpt, an interpretation of why it is evidence, and caveats.

Failures are evidence too: per-service `try/except` blocks catch slow or failing services, record the raw error response when one exists (e.g. Fink's HTTP 400 for `n_or_d=433`, Data Lab's JDBC pool-timeout VOTable, or the error text when no response was obtained), mark the service `failed` in the dossier, and continue with the other archives. Data Lab sometimes returns errors inside an HTTP 200 VOTable; such a payload is preserved as evidence but removed from the HTTP cache so a later run retries the service live. `python scripts/verify_evidence.py` re-hashes every stored raw file.

The demo run records **17 evidence items** (`EV-HUB-0001` … `EV-HUB-0017`) across **10 source keys**: `exoplanet_archive`, `gaia_archive`, `hip2_catalog`, `datalab`, `fink_lsst`, `mast`, `jpl_sbdb`, `jpl_horizons`, `mpc`, `fink_sso`.

## Result of the demo run

From the live run `runs/crossmatch_hub/20261221T091034Z` (live archives, 2026-12-21; 26 log steps, 17 evidence items). The offline replay `runs/crossmatch_hub/20261221T091505Z` (`run.py demo --offline`) reproduces the same 17 evidence items and dossier numbers from the HTTP cache. Re-running live may change individual values (archives are updated continuously; Gaia's `TOP 10` query is not ordered by distance; Data Lab can be slow or fail) — the latest run directory and `reports/crossmatch_hub.md` are authoritative.

### Dossier 1 — WASP-39 b / WASP-39 (RA 217.3266477, Dec −3.4444994; 20 arcsec cone)

Services: **4 ok · 2 empty · 0 failed · 1 not queried**.

| Service | Status | Matches / rows | Nearest match | Separation | Key properties |
|---|---|---|---|---|---|
| NASA Exoplanet Archive | **ok** | 1 / 1 | **WASP-39 b** around WASP-39 | 0.000 arcsec | P = 4.0552941 d, transit depth = 2.34348052 % (= 23,435 ppm), duration = 2.8032 h, Rp = 14.336 R_earth, discovery method Transit, V = 12.095 |
| Gaia DR3 | **ok** | 1 / 1 | source_id `3643098875168270592` | **0.009 arcsec** | G = 11.88 mag, parallax = 4.643 ± 0.014 mas, pmRA = −19.04, pmDec = +0.437 mas/yr, RUWE = 1.059 (normal single-star solution), BP−RP = 0.964 |
| Hipparcos-2 (VizieR I/311/hip2) | empty | 0 / 0 | — | — | HTTP 200, zero rows: V ≈ 12 host is far below Hipparcos' completeness limit (~V 7–9) — an honest non-match |
| Legacy Survey DR10 (Data Lab) | **ok** | 15 within 20″ / 18 in box | ls_id `10995442468783549` (brick 2174m035, objid 1469) | **0.009 arcsec** | type PSF, g = 12.49, r = 12.01, i = 11.89, z = 11.89 mag, `ref_cat = GE` (Gaia EDR3 counterpart) |
| Fink/LSST alert conesearch | empty | 0 / 0 | — | — | HTTP 200, empty list within 60 arcsec |
| MAST CAOM (`Mast.Caom.Cone`) | **ok** | **777 observations** | nearest field centre: `hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc` | 0.000 arcsec | **HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2, SDSS 2, OPO 1** (e.g. HST program 14169 WFC3/IR F139M and G102; JWST observations including the ERS 1366 programme of WASP-39 b; TESS sectors 51 and 91; Pan-STARRS, GALEX, SDSS) |
| DESI DR1 | not_queried | — | — | — | no public positional TAP cone service used here |

**Agreement notes.** The Exoplanet Archive host position, the Gaia DR3 source and the Legacy Survey Tractor PSF source agree to **0.009 arcsec** — the same star seen by three independent catalogues (Gaia G = 11.88, Tractor r = 12.01). The Tractor `ref_cat = GE` confirms the Gaia EDR3 counterpart. RUWE = 1.059 is consistent with a single-star astrometric solution. MAST shows the field is extremely well observed (HST, JWST ERS 1366, TESS), which is expected for this benchmark JWST exoplanet host.

### Dossier 2 — (433) Eros (SBDB designation 433; Horizons position at 2026-12-01T00:00 UTC: RA 18h25m30.51s, Dec −25°04′42.1″ = 276.377125, −25.078361; 20 arcsec cone)

Services: **5 ok · 5 empty · 0 failed · 1 not queried**.

**The asteroid itself:**

| Service | Status | Result | Key properties |
|---|---|---|---|
| JPL SBDB | **ok** | **433 Eros (A898 PA)** | Amor-class near-Earth asteroid (NEO = true, PHA = false); H = 10.40, diameter = 16.84 km, albedo = 0.25, rotation period = 5.27 h, Tholen/SMASSII type S; a = 1.46 au, e = 0.223, i = 10.8°, q = 1.13 au, orbital period = 643 d (orbit id 659, epoch JD 2461200.5) |
| JPL Horizons | **ok** | 2 daily rows | 2026-Dec-01 00:00 UT: RA 18 25 30.51, Dec −25 04 42.1 (ICRF, geocentric), Δ = 2.587 au, range-rate = 9.897 km/s, S-T-O angle = 14.86°; 2026-Dec-02: RA 18 28 06.03, Dec −25 00 06.2 (the object moves 2,131 arcsec ≈ 0.59° on the sky per day) |
| Minor Planet Center | **ok** | **21,303 OBS80 observation lines** | arc from 1893 10 29.4132 (first observatory code 802) to 2026 09 19.038792 (last code W68) — a 133-year observational history |
| Fink SSO | empty | 0 Rubin detections | `n_or_d="433"` → **HTTP 400** (Fink's quaero resolver: "0 packed designation in the aliases for the object 433") recorded as failure evidence; fallback `n_or_d="Eros"` → HTTP 200, empty list. No Rubin SSO detections, so no O−C residual from Rubin data |

**Field context at the Horizons position (not identifications of the asteroid):**

| Service | Status | Matches / rows | Nearest | Separation | Key properties |
|---|---|---|---|---|---|
| NASA Exoplanet Archive | empty | 0 / 0 | — | — | no confirmed planet in this cone |
| Gaia DR3 | ok | 10 / 10 | source_id `4077169229589136256` | 11.28 arcsec | G = 19.21 mag, parallax = 0.447 ± 0.341 mas, pmRA = −5.81, pmDec = −5.89 mas/yr, RUWE = 1.048, BP−RP = 1.31 (faint field star). The query is `TOP 10` without `ORDER BY` distance, so in this crowded field the count is a lower limit and the nearest is the nearest among the returned rows — three live runs returned different nearest rows (5.51″, 9.16″ and 11.28″, source_ids `4077169229589222656`, `4077168851632005760` and `4077169229589136256`), all within the 20″ cone |
| Hipparcos-2 | empty | 0 / 0 | — | — | zero rows |
| Legacy Survey DR10 (Data Lab) | empty | 0 / 0 | — | — | zero Tractor rows in the box (position outside the DR10 footprint or below the detection limit) |
| Fink/LSST conesearch | empty | 0 / 0 | — | — | no alerts within 60 arcsec |
| MAST CAOM | ok | **9 observations** | nearest field centre: `rings.v3.skycell.0777.075.stk.g` (PS1) | 300.98 arcsec | **PS1 5, HLSP 2, TESS 2** — wide-field/skycell observations whose footprints overlap the cone (the PS1 skycell centre is ~301 arcsec away, TESS FFIs further) |
| DESI DR1 | not_queried | — | — | — | — |

**Agreement notes.** SBDB, Horizons, MPC and Fink SSO are the asteroid-specific evidence: Eros is an Amor-class NEO with a 133-year MPC arc, and Fink currently holds no Rubin detections for it. The generic cone at the 2026-12-01 position finds only field stars (Gaia, G ≈ 20) and archival PS1/TESS observations of the field; none of these is a counterpart of Eros, and the Legacy Survey DR10 Tractor catalogue has no rows there.

### Master candidate ledger at demo time

7 projects with results, 1 known project without results yet (`legacysurvey_asteroids` had not finished when the demo ran; it is picked up automatically by the next hub or `run_all.py` run):

| Project | Latest run | Verdict | Object(s) / candidate(s) | Key metrics | Evidence |
|---|---|---|---|---|---|
| `desi_spectra` | `offline_check` | no_known_exoplanet_host_in_tile (`exoplanet_hosts.verdict`); consistent (`targets.qso.verdict`) | qso, galaxy, star | chi2 = 31175 (`targets.qso.redrock.CHI2`); redshift = 2.252 (`targets.qso.redrock.Z`) | 21 |
| `gaia_astrometry` | `20261221Tfinal_offline` | n/a (no verdict field in `results.json`) | 51 Peg, 55 Cnc, HD 142, HD 162020, HD 189733, HD 206893, HD 209458, HD 39091, … | residuals = 0.349 (`sso.residual_stats.rms_sep_arcsec`); n_flagged = 7 (`hosts.summary.n_ruwe_flagged`); n_hosts = 16 | 22 |
| `hipparcos_astrometry` | `20261221T084400Z` | screening_of_known_hosts_acceleration_candidates_no_new_discoveries | gam Cep, tau Boo, HD 206893, HD 39091, eps Eri, HR 8799, bet Pic, ups And | n_flagged = 8 (`counts.n_flagged`); n_hosts = 15 | 22 |
| `jwst_followup` | `20261221T083636Z` | co2_band_detected_characterisation_of_known_planet | WASP-39 b, WASP-39 | period = 4.055 d; depth = 2.343 (%); duration = 2.803 h; radius = 14.34 R_earth (`archive.planet.*`) | 24 |
| `kepler_exoplanets` | `20261221T083500Z` | recovered_known_planet | Kepler-2 b, HAT-P-7 b, HAT-P-7 | period = 2.2046 d; depth = 5902.9 ppm; SNR = 2728.6; residuals = 1528.7 ppm; duration = 0.15 d; radius = 16.93 R_earth; 7 checks | 6 |
| `rubin_asteroids` | `20261221T084500Z_offline` | verified_known_solar_system_objects | 2006 KC102, 2003 BU55, 2010 LD94, 2001 ON57, 2001 TB192 | residuals = 0.2694 arcsec (`aggregate.max_residual_arcsec_worst`); n_targets = 5; n_detections = 437 | 32 |
| `tess_exoplanets` | `20261221T082652Z` | recovered_known_planet | pi Men c, HD 39091 | period = 6.2683 d; depth = 270.3 ppm; SNR = 62.2; duration = 0.12 d; radius = 2.107 R_earth; 7 checks | 4 |

The authoritative, current ledger is [`reports/candidate_ledger.md`](../../reports/candidate_ledger.md) (with per-project metrics, JSON paths, normalised vetting checks and links to every run's report, evidence register, log and results). Other projects may have produced newer runs since this demo; the next hub run picks them up.

## Tests

`python -m pytest projects/crossmatch_hub/tests -q` runs 26 tests with synthetic/mocked data and no network access:

- separation math (haversine vs astropy `SkyCoord`, `cos(dec)` scaling, unusable inputs), coordinate formatting, radius clamping, box bounds including RA wrap and pole clamping;
- link builders (NEA overview, VizieR `HIP=`, Legacy Survey viewer, Fink, SBDB, MPC, MAST, Horizons, DESI);
- synthetic catalogue matching (radius filter, nearest-first sorting, `max_matches`, property extraction, link callback), service statuses (`ok`/`empty`/`failed`/`not_queried`) and counts;
- archive parsers: Fink rows with `r:`/`i:` prefixes, MAST CAOM payload/summary (counts by collection, nearest, duplicate collapse), SBDB summary, MPC OBS80 date/observatory parsing, Horizons sexagesimal RA (hours → degrees)/Dec parsing and per-day motion, Fink SSO summary;
- dossier assembly, ordering, counts, Markdown table, `cross_archive_notes` (host-star agreement, MAST-observation semantics, asteroid field-context wording, empty/failed/not-queried notes), MAST field-centre ranking and `_glance`, failure/empty interpretation texts;
- master ledger: object-name extraction from varied shapes, generic metric extraction (breadth-first, pattern priority, no list descent, no bools), check normalisation, ledger entries from TESS-like/minimal/broken/differently shaped results, `scan_run_results` (latest readable run, unreadable newest fallback, evidence count from `evidence.json`, exclusion of `crossmatch_hub`, `smoke`, `_orchestrator`, `empty_project`), ledger rendering and link prefixes, `count_evidence`, `discover_projects`;
- failure-evidence recording with and without a raw HTTP response (raw error copied, SHA-256, tags, caveats);
- CLI parsing for all subcommands, defaults, validation errors and `main()` dispatch (including the default-to-`demo` rewrite and `--offline`/`--no-console`/`--run-id` flags);
- one optional regression test that reads the cached real demo `results.json` when present (skips before the first demo run).

## Limitations and caveats

- **Positional candidates only.** A match is a catalogue row within the search radius; agreement in position is not proof of physical association. Judge each separation against the astrometric uncertainties and the local source density (chance alignments matter, especially in crowded fields). No discovery is claimed.
- **Different epochs, resolutions and passbands.** Gaia DR3 is at J2016.0, Hipparcos-2 at J1991.25, Legacy Survey and MAST rows span many epochs, Fink alerts are at their own detection epochs. No proper-motion propagation or epoch correction is applied.
- **Match radius.** The default 20 arcsec cone defines what is listed, not what is associated; Gaia is capped to 30 arcsec and Fink is searched to 60 arcsec, so Fink separations can exceed the cone radius. Report separations, not just membership.
- **Gaia `TOP 10` without ordering.** In crowded fields (e.g. the Eros field) the 10 returned Gaia rows are an arbitrary subset: the count is a lower limit and the nearest reported is the nearest among the returned rows. Faint sources may have no RUWE or parallax.
- **Hipparcos is magnitude-limited** (complete to V ≈ 7–9): an empty result for a V ≈ 12 host is expected and is recorded as `empty`, not `failed`.
- **Data Lab is slow and flaky.** Queries can take 1–2 minutes and occasionally return JDBC connection-pool errors; the helper retries, a failure is recorded as evidence and the dossier continues. The query is a `TOP 200` RA/Dec box filtered in Python, so in extremely crowded fields the cap could omit sources.
- **MAST counts are observation-level CAOM rows** whose footprint overlaps the cone (HST, HLA, JWST, TESS FFIs, PS1 skycells, ...), not unique targets and not detections; no data products are downloaded or analysed. Field centres of wide-field images can lie far from the cone centre (Eros: PS1 skycell ~301 arcsec).
- **Asteroid dossiers are epoch-specific.** The cone is centred on the Horizons-predicted position for the fixed date 2026-12-01T00:00 UTC (not today); the object moves, so generic-archive matches are field context at that epoch, not the asteroid. Only SBDB, Horizons, MPC and Fink SSO describe the asteroid itself.
- **Fink SSO alias resolution.** Fink's quaero resolver rejects bare numbers such as `433` (HTTP 400) and the name fallback `Eros` currently returns no Rubin detections; both outcomes are evidenced. Fink's SSO coverage depends on Rubin's footprint and processing — an empty result is not evidence of absence.
- **DESI DR1 is not queried** (no public positional TAP cone service used here); no DESI match or non-detection is claimed.
- **Name resolution is limited to two authorities.** NASA Exoplanet Archive `pscomppars` (confirmed planets/hosts) and JPL SBDB (asteroids/comets); SIMBAD/Sesame are not reachable from this environment, so arbitrary star/galaxy names are not resolved (the hub logs both failures and exits gracefully).
- **Archive values change over time** (planet parameters, astrometry, new observations and alerts). Every evidence item keeps its retrieval timestamp, exact query URL, raw bytes and SHA-256; an `--offline` re-run replays the cached responses (and reproduces recorded failures if a service was down).
- **Ledger caveats.** The ledger copies each project's own verdict and numbers from its latest `results.json` without re-validation; verdict labels are project-specific and not comparable one-to-one; only the lexicographically latest run directory per project is used (offline verification runs count if they contain `results.json`); projects without results are listed explicitly rather than treated as failures.
- **Tests and demo were run on Windows/PowerShell** with `python -u`; paths in reports are POSIX-style relative to the workspace root.

## Reproducing

```bash
# from the astroscout/ workspace root
python -u projects/crossmatch_hub/run.py                  # live demo (uses cache as fallback, populates data/cache/crossmatch_hub/)
python -u projects/crossmatch_hub/run.py --offline        # replay the demo from the HTTP cache only
python -u projects/crossmatch_hub/run.py ledger           # rebuild reports/candidate_ledger.md only
python -u projects/crossmatch_hub/run.py cone --ra 217.3266477 --dec -3.4444994 --radius 20
python -u projects/crossmatch_hub/run.py dossier --name "Ceres"
python -m pytest projects/crossmatch_hub/tests -q
python scripts/verify_evidence.py                         # re-hash every stored raw evidence file
```
