# Time-standard audit (`time_audit`)

**What it does.** Quantifies the time scales and epochs used across the archives AstroScout cross-matches — UTC, TAI, TT, TDB, TCB; BTJD, BKJD, MJD; Gaia DR3 J2016.0 (TCB) and Hipparcos J1991.25 — at the fixed reference epoch **2026-12-21T00:00:00 UTC**, and demonstrates their real impact on two kinds of cross-match:

1. **Rubin/Fink asteroid astrometry.** Rubin/Fink `midpointMjdTai` is an MJD in **TAI**, while JPL Horizons `TLIST` is **JD(UTC)**. For four known Solar System objects the pipeline compares the observed Fink ICRF positions with topocentric Horizons predictions (`CENTER='X05@399'`, Rubin Observatory) evaluated twice: with `midpointMjdTai + 2400000.5` treated naively as UTC, and after the `tai_to_utc_jd` conversion (37 s removed).
2. **Transit-epoch and proper-motion cross-matches.** It audits the Exoplanet Archive BJD transit mid-times of **pi Men c** (→ TESS BTJD = BJD − 2457000) and **HAT-P-7 b** (→ Kepler BKJD = BJD − 2454833) against the measured transit epochs of the reference `tess_exoplanets` and `kepler_exoplanets` runs, computes the Hipparcos → Gaia baseline (J1991.25 → J2016.0), and converts the 37 s / 69.184 s offsets into sky-plane displacements for moving asteroids.

This is an **audit of conventions on known objects**, not a discovery pipeline. Every external response is cached, copied byte-for-byte into `evidence_raw/`, hashed, cited and replayable.

## Time scales and epochs

Values computed with `astropy.time` via `astroscout_core.time_audit` at **2026-12-21T00:00:00 UTC** (JD 2461395.5):

| Scale / epoch | Used by | Definition | Offset or epoch at the reference epoch |
|---|---|---|---|
| UTC | MPC observations, ground-based logs, calendar dates | Coordinated Universal Time (leap seconds) | 0 s (reference) |
| TAI | Rubin/LSST alert `midpointMjdTai`; leap-second-free atomic time | International Atomic Time | **UTC + 37.000000 s** (constant since 2017-01-01) |
| TT | ephemeris time argument, Gaia reference epochs | TT = TAI + 32.184 s | **UTC + 69.184014 s** |
| TDB | JPL Horizons ephemerides, BJD (TESS BTJD, Kepler BKJD) | TT + periodic relativistic terms (~1.7 ms amplitude) | **UTC + 69.183612 s**; TDB − TT = **−0.402 ms** |
| TCB | Gaia astrometry reference scale | Barycentric Coordinate Time | **UTC + 93.633610 s** (TCB − TT = 24.4496 s; TCB − TDB = 24.4500 s) |
| BTJD | TESS SPOC light-curve `TIME` column | BJD − 2457000 | BJD = BTJD + 2457000 |
| BKJD | Kepler light-curve `TIME` column | BJD − 2454833 | BJD = BKJD + 2454833; BTJD − BKJD = **2167 d** |
| MJD | Fink/Rubin detections (MJD TAI); Tractor `mjd_min/mjd_max` (MJD UTC) | JD − 2400000.5 | JD = MJD + 2400000.5 |
| J2016.0 | Gaia DR3 astrometry | Julian year 2016.0, Julian year = 365.25 d | **JD 2457389.0** (TCB) |
| J1991.25 | Hipparcos-2 astrometry | Julian year 1991.25 | **JD 2448349.0625**; Hipparcos → Gaia baseline = **24.75 yr = 9039.9375 d** |

**Notes on epoch conventions (computed values agree with the core audit table and with Gaia DR3 documentation):**

- `time_audit.julian_year_to_jd(2016.0)` = J2000.0 (JD 2451545.0) + 16 × 365.25 = **JD 2457389.0**; `julian_year_to_jd(1991.25)` = **JD 2448349.0625**; baseline = 2457389.0 − 2448349.0625 = **9039.9375 d** = 24.75 × 365.25 d. These values agree with the core audit-table note text (Gaia DR3 J2016.0 = JD 2457389.0 TCB; baseline 24.75 yr = 9039.9375 d) and with Gaia DR3 documentation.
- **TCB − UTC = 93.634 s** at the reference epoch (not ~69.186 s): TCB is already offset from TT by ~24.45 s at 2026, while the TCB/TDB rate difference is only 1.55 × 10⁻⁸. The absolute offset is a time-tag shift that cancels in differences of TCB epochs.
- For an asteroid at 0.6 deg/day (= 90 arcsec/h), the 69.184 s TT − UTC offset gives **90 × 69.184 / 3600 = 1.730″** (37 s gives 0.925″), not ~0.05″. A ~0.05″ shift corresponds to a slow mover (~0.0173 deg/day, e.g. a TNO at 0.02 deg/day → 0.058″) or to a ~2 s timing error for the 0.6 deg/day object.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| Astropy `time` via `astroscout_core.time_audit` | UTC/TAI/TT/TDB/TCB conversions; Julian-year epochs; linear shift formula (no network) | <https://www.astropy.org/> · [time docs](https://docs.astropy.org/en/stable/time/) |
| Fink/LSST public API `/api/v1/sso` | Rubin difference-imaging detections for 2003 BU55, 2006 KC102, 2010 LD94, 2015 QM18 (`r:ra`, `r:dec`, `r:midpointMjdTai`, `r:band`, `r:psfFlux`, `r:ephRa/ephDec/ephOffset`, ...) | <https://api.lsst.fink-portal.org/> · [SSO endpoint](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003%20BU55&output-format=json) |
| JPL Horizons API | Topocentric observer ephemerides at `CENTER='X05@399'`, `QUANTITIES='1,20'`, `EXTRA_PREC='YES'`, `TLIST` in JD(UTC), both naive (TAI as UTC) and corrected | <https://ssd.jpl.nasa.gov/horizons/> · [API](https://ssd.jpl.nasa.gov/api/horizons.api) |
| JPL Small-Body Database API | Orbit-quality context for each asteroid (orbit solution, `n_obs_used`, fit RMS, arc, last observation) | <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html> · [API](https://ssd-api.jpl.nasa.gov/sbdb.api) |
| NASA Exoplanet Archive TAP | `pscomppars` rows for pi Men c and HAT-P-7 b (`pl_tranmid`, `pl_orbper`, ...) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| Reference AstroScout runs (read-only) | `runs/tess_exoplanets/*/results.json` (pi Men c measured BTJD) and `runs/kepler_exoplanets/*/results.json` (HAT-P-7 b measured BKJD, KOI epoch) | `runs/tess_exoplanets/`, `runs/kepler_exoplanets/` |
| Gaia DR3 / Hipparcos-2 (catalogue citations) | Reference epochs J2016.0 (TCB) and J1991.25 | <https://www.cosmos.esa.int/web/gaia/dr3> · <https://www.cosmos.esa.int/web/hipparcos> |

Mission and method references: Fink (Moller et al. 2021, MNRAS 501, 3272, doi:10.1093/mnras/staa3385); Rubin alert packets (doi:10.71929/rubin/3020139); TESS (Ricker et al. 2015, doi:10.1117/1.JATIS.1.1.014003); Kepler (Borucki et al. 2010, doi:10.1126/science.1185402); Gaia DR3 (doi:10.1051/0004-6361/202243940); Hipparcos-2 (van Leeuwen 2007, doi:10.1051/0004-6361:20078357); Astropy (doi:10.3847/1538-4357/ac7c74). `ReportBuilder` attaches the `PROJECT_CITATIONS["time_audit"]` references automatically.

## How to run

```bash
# from the astroscout workspace root
python projects/time_audit/run.py                          # live (uses cache when present); creates runs/time_audit/<UTC timestamp>/
python projects/time_audit/run.py --offline                # reuse cached HTTP responses only
python projects/time_audit/run.py --run-id my_run_id       # explicit run directory
python -m pytest projects/time_audit/tests -q              # unit tests
python scripts/replay_run.py --project time_audit          # replay the latest run from evidence_raw/ and compare results.json
python scripts/verify_evidence.py                          # re-hash every stored raw evidence file
```

The run reads `runs/tess_exoplanets/*/results.json` and `runs/kepler_exoplanets/*/results.json` (latest run per project, read-only) for the measured transit epochs; those reference runs must be present.

## Outputs

Each run creates `runs/time_audit/<run_id>/` containing:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | 22-step run log: `why`, `how`, inputs, results, interpretation, caveats, evidence links, glossary explanations |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval times, raw file copies, SHA-256 hashes, excerpts, interpretations, caveats, citations |
| `evidence_raw/` | Byte-exact copies of all raw responses (Fink SSO JSON, Horizons JSON, NASA Exoplanet Archive TAP JSON, SBDB JSON) and of the locally computed tables/CSV |
| `report.md` / `report.json` | Final report: summary, findings table, time-scale audit table, Rubin/Fink before/after residuals, epoch-audit table, interpretation for astronomers, limitations, citations, full evidence register |
| `results.json` | Deterministic machine-readable results (no timestamps/retrieval times; replay-compatible) |
| `artifacts/time_offsets.png` | Bar chart of TAI−UTC, TT−UTC, TDB−UTC, TCB−UTC at the reference epoch with an epoch-definition panel (BTJD/BKJD/MJD, J2016.0/J1991.25) |
| `artifacts/rubin_residuals_before_after.png` | Per-detection O−C separations uncorrected (open) vs corrected (filled) with median lines, and median before/after bars |
| `artifacts/rubin_residuals.csv` | Per-detection table: epochs (TAI naive, UTC), observed RA/Dec, both Horizons predictions, separations, ΔRA·cosδ, ΔDec, improvement |
| `replay_receipt.json` / `.md` | Written by `scripts/replay_run.py` (status, fields compared, mismatches, hash check, requests served from evidence) |

A copy of the latest report is written to `reports/time_audit.md`.

## Evidence standard

Every external fact is an evidence item (`EV-TIME-0001` … `EV-TIME-0026` in the final run) with:

- the exact query URL / API request and query parameters,
- the source registry entry (landing page, citation, DOI when verified) plus source-specific citations,
- the UTC retrieval timestamp, HTTP status and content type for live requests,
- a byte-exact copy of the raw response (or of a computed table/CSV, stored via `raw_bytes` with source `astropy` / `jpl_horizons`) in `evidence_raw/` and its SHA-256,
- an excerpt, an interpretation of why it is evidence, and honest caveats.

`results.json` cites the evidence IDs and `source_keys` (`astropy`, `fink_sso`, `jpl_horizons`, `jpl_sbdb`, `exoplanet_archive`, `tess_mission`, `kepler_mission`, `gaia`, `gaia_archive`, `hipparcos`, `hip2_catalog`, `rubin_alerts`, `fink_lsst`). `scripts/replay_run.py --project time_audit` re-executes the pipeline against `evidence_raw/` with no network and compares `results.json` field by field.

## Actual results of the final run

Run directory: `runs/time_audit/20261221T190935Z` (26 evidence items; 22 HTTP requests; verdict **`time_standard_audit_completed`**).

### Time-scale offsets at 2026-12-21T00:00:00 UTC

| Quantity | Value |
|---|---|
| TAI − UTC | **37.000000 s** (37.0000005 s with double-precision JD rounding) |
| TT − UTC | **69.184014 s** |
| TDB − UTC | **69.183612 s** |
| TDB − TT | **−0.402 ms** (within the ±1.7 ms periodic term) |
| TCB − UTC | **93.633610 s** (TCB − TT = 24.449596 s; TCB − TDB = 24.449998 s) |
| BTJD / BKJD / MJD | BJD − 2457000 / BJD − 2454833 / JD − 2400000.5 (BTJD − BKJD = 2167 d) |
| Gaia DR3 J2016.0 / Hipparcos J1991.25 | JD 2457389.0 (TCB) / JD 2448349.0625; baseline 9039.9375 d = 24.75 yr |

### Rubin/Fink SSO astrometry vs JPL Horizons (topocentric X05, 253 detections)

| Object | N | Arc (d) | Bands | Median uncorr. (″) | Median corr. (″) | RMS uncorr. (″) | RMS corr. (″) | Max uncorr. (″) | Max corr. (″) | Predicted 37 s shift (″) | Median improvement (″) | Ratio corr/uncorr | Detections improved | Apparent rate (deg/day) | Fink eph vs corr. Horizons (″) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2003 BU55 | 104 | 54.0 | g:12, i:18, r:21, u:32, z:21 | 0.144 | **0.016** | 0.159 | 0.041 | 0.297 | 0.206 | 0.146 | +0.128 | 0.114 | 98.1% | 0.095 | 0.013 |
| 2006 KC102 | 53 | 138.6 | i:46, r:2, z:5 | 0.204 | **0.064** | 0.269 | 0.076 | 0.558 | 0.191 | 0.197 | +0.140 | 0.312 | 100.0% | 0.128 | 0.019 |
| 2010 LD94 | 84 | 51.0 | g:20, i:25, r:21, z:18 | 0.136 | **0.057** | 0.142 | 0.081 | 0.306 | 0.249 | 0.125 | +0.079 | 0.419 | 83.3% | 0.081 | 0.027 |
| 2015 QM18 | 12 | 20.9 | i:4, z:8 | 0.114 | 0.228 | 0.125 | 0.239 | 0.201 | 0.307 | 0.242 | −0.114 | 1.997 | 0.0% | 0.157 | 0.174 |

- **3 of 4 objects improve clearly.** For 2003 BU55, 2006 KC102 and 2010 LD94 the 37 s TAI→UTC correction collapses the median residual from 0.14–0.20″ to 0.016–0.064″ (ratios 0.11–0.42), and the improvement matches the predicted 37 s sky-plane displacement (0.125–0.197″ from the separation between the corrected and uncorrected Horizons predictions). Fink's own Miriade-style ephemeris (`r:ephRa/ephDec`) agrees with the corrected Horizons predictions to 0.013–0.027″, confirming the improvement is not an artefact of one ephemeris.
- **2015 QM18 is a documented exception, not dropped.** Here the correction *increases* the median residual from 0.114″ to 0.228″. Fink's own ephemeris differs from the corrected Horizons prediction by **0.174″** (and from the uncorrected one by 0.113″; Fink's reported `ephOffset` median is 0.057″): an orbit-level offset between the Fink/Miriade and JPL solutions comparable to the 0.242″ predicted 37 s shift and pointing roughly opposite to it, so the naive epoch accidentally lands closer. Its SBDB orbit (solution 23, 198 observations, fit RMS 0.58″, last observation 2024-06-03) is older and sparser than those of the other three objects (1916, 153 and 93 observations, last observations 2026-03-20, 2025-03-03 and 2026-02-23). The object is retained in every table, the CSV and the plot.
- All four objects were selected because Fink lists Rubin detections for them; all have ≥ 5 astrometric detections and none was dropped on the basis of its residual outcome.

### Epoch audit

| Object | Archive epoch (time system) | Converted epoch | Measured / reference | Predicted epoch (archive period) | Measured − predicted | Error if mis-converted |
|---|---|---|---|---|---|---|
| pi Men c | `pl_tranmid` = 2458325.5041 BJD (TDB); P = 6.267823 d | **BTJD 1325.5041** (= BJD − 2457000) | TESS sector 89 measured **BTJD 3719.811745** | cycle **382**: **BTJD 3719.812486** | **−0.000741 d = −64.0 s (−0.0178 h)** | Kepler offset 2454833 → converted epoch 3492.5041 (+2167 d), nearest-transit phase error **+1.666 d = +39.98 h**; raw BJD vs BTJD differs by 2,454,605.7 d |
| HAT-P-7 b | `pl_tranmid` = 2454954.358572 BJD (TDB); P = 2.20474 d | **BKJD 121.358572** (= BJD − 2454833) | Kepler Q2 measured **BKJD 174.274157** | cycle **24**: **BKJD 174.272332**; cycle 44 (mid-quarter): 218.367132 | **+0.001825 d = +157.7 s (+0.0438 h = +2.63 min)** | TESS offset 2457000 → converted epoch −2045.6414 (−2167 d), nearest-transit phase error **−0.258 d = −6.18 h**; raw BJD vs BKJD differs by 2,454,780.1 d |
| Gaia DR3 − Hipparcos | J2016.0 (TCB) − J1991.25 | JD 2457389.0 − 2448349.0625 | 24.75 Julian yr × 365.25 d | — | **9039.9375 d = 24.75 yr** (consistent) | No mis-conversion: computed and documented values agree (J2016.0 = JD 2457389.0 TCB, J1991.25 = JD 2448349.0625, baseline 9039.9375 d = 24.75 yr) |
| Rubin/Fink SSOs | `midpointMjdTai` = MJD(TAI) | JD(UTC) = JD(TAI) − 37 s | corrected medians 0.016 / 0.064 / 0.057 / 0.228″ | uncorrected medians 0.144 / 0.204 / 0.136 / 0.114″ | −37 s = 0.146 / 0.197 / 0.125 / 0.242″ along track | TAI treated as UTC = +37 s epoch error; matches the residual improvement for 3 of 4 objects, masked by an orbit offset for 2015 QM18 |

**Reconciliation with the reference TESS/Kepler runs.** Both reference runs stored a `t0_diff_hours` that is reproduced *exactly* when the epoch difference is wrapped with their **measured** period rather than the archive period:

- TESS pi Men c: the reference run compared against its mid-sector cycle **384** (BTJD 3732.348132) and stored `t0_diff_hours` = **+0.005846 h**. Wrapping the 2-cycle difference with the measured period 6.268315 d (79 ppm longer than the archive period) gives +0.005846 h; wrapping with the archive period 6.267823 d gives **−64.0 s**. The ~85 s difference is period-error leakage (79 ppm × 2 cycles ≈ 0.00098 d), not a time-standard effect.
- Kepler HAT-P-7 b: 44 cycles give BKJD 218.367132, consistent with the archive ephemeris. The measured transit at BKJD 174.274157 is at cycle **24** (20 cycles = 44.093 d before cycle 44). The run's stored `t0_diff_hours` = **−0.021546 h** is reproduced exactly by wrapping the 20-cycle difference with its measured period 2.204604 d; wrapping with the archive period 2.20474 d gives **+157.7 s** (the −62 ppm period error over 20 cycles ≈ −236 s flips the sign). The Kepler KOI ephemeris (`koi_time0bk` 121.3585417, `koi_period` 2.204735417 d) predicts BKJD 174.272192 at cycle 24, +169.8 s from the measurement.

**Gaia SSO / Horizons TT−UTC illustration.** `shift_arcsec_for_time_offset(69.184 s, 90 arcsec/h)` = **1.730″** at 0.6 deg/day; 37 s gives **0.925″**. A ~0.05″ shift corresponds to ~0.0173 deg/day or a ~2.0 s timing error at 0.6 deg/day. Table of shifts for 37 s / 69.184 s and rates 0.02–0.6 deg/day is in `results.json` (`epoch_audit.shift_examples`) and the report.

### Verification

- **Tests:** `python -m pytest projects/time_audit/tests -q` → **22 passed** (time-scale offsets, TDB−TT within ±2 ms across the year, BTJD/BKJD/MJD round trips, catalogue epochs/baseline, shift formula, synthetic asteroid residual improvement with direct predictions and with a 360°→0° RA-wrapped Horizons-style grid, Fink/Horizons parsing, transit-epoch arithmetic and reconciliation, residual CSV, plot smoke tests, and optional cached-real-data tests on the cached Fink/Horizons responses).
- **Replay:** `python scripts/replay_run.py --project time_audit` → `[reproduced] time_audit/20261221T190935Z: fields_compared=824, mismatches=0, requests_from_evidence=22, evidence_hashes=26/26`. (The four evidence records not requested during replay are the locally computed `raw_bytes` items — the astropy audit table, baseline, epoch-audit conversions and residual CSV.)
- **Evidence hashes:** `python scripts/verify_evidence.py --project time_audit` → `[OK ] time_audit/20261221T190935Z: 26 evidence items, 26 hashes verified, 0 failed, 0 citation-only`.

## Limitations and caveats

- **Leap seconds.** TAI − UTC is 37 s only because no leap second has been inserted since 2017-01-01; the Rubin/Fink detections here are from 2026. astropy applies the historical leap-second table for earlier epochs (e.g. TAI − UTC = 26 s in 1991). A future leap second would change the offset for new alerts.
- **TDB − TT is periodic** (~1.7 ms amplitude; −0.402 ms at the reference epoch). It is far below the arcsecond-level tests here but matters for pulse timing.
- **Horizons time argument.** `TLIST` is interpreted by Horizons as JD(UTC), while the orbit integration is in TDB; the ~69.184 s UTC→TDB conversion happens inside Horizons. Passing JD(TDB) directly to `TLIST` would introduce a ~69.184 s error.
- **Horizons orbits are not independent truth.** Predictions use the current JPL orbit solution, which may already include some Rubin astrometry; the O−C residuals test consistency with that orbit. For 2015 QM18 the JPL orbit and Fink's Miriade ephemeris disagree by ~0.17″, which masks the 37 s effect in the raw residual — an honest reminder that a time-standard error can be hidden by orbit systematics in a single object.
- **Fink astrometry precision.** Fink RA/Dec are delivered as rounded floats (`raErr`/`decErr` are sub-mas formal errors); rounding, centroiding and difference-imaging systematics set the corrected-residual floor (~0.02–0.1″), not the time-scale conversion.
- **Gaia TCB vs TDB.** The relative rate is ~1.55 × 10⁻⁸, which accumulates to ~12.1 s of *elapsed coordinate time* over the 24.75-yr Hipparcos–Gaia baseline, but the fractional baseline error is only 1.55 × 10⁻⁸, so proper-motion propagation changes by ~4 × 10⁻⁸ arcsec for a 100 mas/yr star (negligible at arcsecond level). The absolute TCB − TDB tag offset (~24.45 s in 2026; ~19.08 s at J2016.0; ~6.97 s at J1991.25) cancels in epoch differences.
- **Catalogue epochs.** Gaia DR3 astrometry refers to J2016.0 = JD 2457389.0 (TCB) and Hipparcos to J1991.25 = JD 2448349.0625, a baseline of 24.75 Julian years = 9039.9375 d; the computed values agree with the core audit-table note text and with Gaia DR3 documentation.
- **Transit-epoch residuals** are limited by the precision of the reference TESS/Kepler BLS measurements (single sector/quarter, box model, Kepler 29.4-minute long cadence) and by literature-composite archive ephemerides, not by the time-scale conversions; the audit isolates the conversion and cycle-arithmetic contributions.
- **Sample size.** The Rubin/Fink sample is four known objects already associated by Rubin Solar System Processing; it demonstrates the TAI − UTC effect rather than providing a statistical sample of asteroids or unassociated alerts.
- **Brief arithmetic.** The brief's illustrative estimate of ~0.05″ for 69.184 s at 0.6 deg/day is arithmetically 1.730″; 0.05″ corresponds to ~0.017 deg/day or a ~2 s timing error at 0.6 deg/day. Computed values are reported.
