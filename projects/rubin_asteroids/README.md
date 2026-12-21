# Rubin/LSST Solar System objects (`rubin_asteroids`)

**What it does.** Pulls real Rubin Observatory difference-image detections of known asteroids from the public Fink/LSST API, builds per-band light curves, independently cross-matches each object against JPL SBDB, MPC archived observations and JPL Horizons topocentric ephemerides, computes observed-minus-computed (O−C) astrometric residuals, converts fluxes (nJy) to AB magnitudes and fits H-G phase curves.

**What it is not.** This is an *independent verification of known Solar System objects* that Rubin Solar System Processing (SSP) has already associated and Fink republishes on `/api/v1/sso`. It is **not** a search for new objects and makes **no discovery claim**. A mode for unassociated alerts is described in the report as the next step and is deliberately not implemented or claimed here.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| Fink/LSST SSoFT | `GET /api/v1/ssoft?schema=True` (column descriptions) and a slim 7-column JSON extract (`sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase`; 79,027 rows, 11.44 MB) | <https://api.lsst.fink-portal.org/api/v1/ssoft> |
| Fink/LSST SSoFT per object | Full SSoFT row for each selected target (H/G per band, `err_H_r`, `chi2red`, `mean_astrometry`, `version`, ...) | <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&sso_name=...> |
| Fink/LSST SSO light curves | Per-detection Rubin diaSources already matched by Rubin SSP: `psfFlux`/`psfFluxErr` (nJy), `band`, `midpointMjdTai` (TAI), `ra`/`dec` (ICRF), plus ephemeris columns | <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=...&output-format=json> |
| JPL Small-Body Database API | Identity, orbit class/elements, physical parameters (H, diameter, albedo), close approaches | <https://ssd-api.jpl.nasa.gov/sbdb.api> · <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html> |
| MPC `get-obs` API | Archived 80-column astrometric observations (count, observatory codes, date range, packed designations) | <https://data.minorplanetcenter.net/api/get-obs> · <https://www.minorplanetcenter.net/> |
| JPL Horizons API | Topocentric observer ephemerides at every detection epoch (`CENTER='X05@399'`, `QUANTITIES='1,20,24'`, `TLIST=...`) | <https://ssd.jpl.nasa.gov/api/horizons.api> · <https://ssd.jpl.nasa.gov/horizons/> |

References: Rubin alerts and brokers (<https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers>, doi:10.71929/rubin/3020139); Fink broker (Møller et al. 2021, MNRAS 501, 3272, doi:10.1093/mnras/staa3385); LSST overview (Ivezić et al. 2019, ApJ 873, 111, doi:10.3847/1538-4357/ab042c); H-G phase system (Bowell et al. 1989).

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/rubin_asteroids/run.py                  # live run (new UTC run id)
python -u projects/rubin_asteroids/run.py --offline        # reuse cached HTTP responses only
python -m pytest projects/rubin_asteroids/tests -q         # 22 tests (synthetic + cached-real-data)
```

Options: `--offline`, `--run-id RUNID`, `--no-console`. Fink endpoints are given 180 s timeouts with 4 retries; every request uses a deterministic cache key under `data/cache/rubin_asteroids/`, so `--offline` reproduces the live run byte-for-byte (verified: 32/32 evidence items served from cache, identical aggregate numbers). If a target fails at any external query it is logged with a caveat and skipped; at least 3 targets must complete.

Each run creates `runs/rubin_asteroids/<run_id>/`:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | 25 step-by-step astronomer-facing log entries (`why`, `how`, `inputs`, `result`, `interpretation`, `caveats`, glossary `explanation_keys`, evidence links) |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URL, retrieval UTC, HTTP status, raw-response copy, SHA-256, excerpt, interpretation, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (SSoFT schema/table/rows, SSO light curves, SBDB, MPC, Horizons) |
| `report.md` / `report.json` | Evidence-backed report: findings table, selection, light curves, cross-match, residuals, phase curves, interpretation, caveats, full evidence register |
| `results.json` | Every per-target number, selected SSoFT rows, aggregate statistics, skipped targets, TAI sensitivity, evidence ids |
| `artifacts/lightcurve_phase_residuals.png` | One row per target: light curve (mag vs MJD per band), H-G phase curve (reduced mag vs α with fits), O−C residuals vs MJD |

A copy of the latest report is written to `reports/rubin_asteroids.md`.

## Pipeline steps

1. **Fetch and inspect the SSoFT schema** (79 columns: per-band `H_*`, `G_*`, `err_H_*`, `err_G_*`, `n_obs*`, `n_days*`, `min/max_phase*`, `chi2red`, `rms`, `median_error_phot*`, astrometry stats, `fit`, `status`, `version`, `designation`).
2. **Download a slim SSoFT table** (7 columns, 79,027 rows, 11.44 MB JSON; a 19-column JSON extract was measured at ~29 MB, so the 7-column subset stays under the 12 MB ceiling).
3. **Select 5 targets deterministically**: non-empty `sso_name`, non-null `H_r` (5–25 mag), numbered, `n_obs >= 50`, phase-angle span `max_phase - min_phase >= 5 deg`; sorted by `last_jd` descending. 141 of 79,027 rows pass; the 5 most recent are used.
4. **Per target — Fink SSO light curve + SSoFT row.** `GET /api/v1/sso?n_or_d=<name>&output-format=json` (no `withEphem` needed: the standard response already carries `r:phaseAngle`, `r:helioRange`, `r:topoRange`, `r:ephRa`, `r:ephDec`, `r:ephOffset`). Parse with `pipeline.parse_fink_sso`.
5. **Per target — independent identity cross-match.** JPL SBDB lookup by number; MPC `get-obs` (OBS80); checks: Fink `r:designation` and `f:sso_name` vs SSoFT name; SBDB `des`/`fullname` vs SSoFT number/name; MPC packed number (`H4505`, `l0000`, ...) and/or provisional-designation stem (`K03B`, `K06K`, ...; used for numbers ≥ 620000 whose extended packing is not implemented); MPC earliest calendar date vs SBDB `first_obs`.
6. **Per target — JPL Horizons ephemerides and O−C residuals.** Observer table at every detection epoch via `TLIST` in batches of 60 (Horizons truncates TLIST at ~80 epochs), `CENTER='X05@399'` (Simonyi Survey Telescope, Rubin Observatory — topocentric), `QUANTITIES='1,20,24'` → `R.A._(ICRF)` (HMS hours × 15), `DEC__(ICRF)`, `delta` (au), `S-T-O` (deg). Rubin `midpointMjdTai` is **TAI**; converted to UTC with `JD_UTC = midpointMjdTai + 2400000.5 − 37/86400`. Residuals: great-circle separation, ΔRA·cosδ, ΔDec (O−C). One-off sensitivity query treats TAI as UTC for the first 20 epochs of the first target.
7. **Per target — H-G phase curve.** `m = −2.5 log10(psfFlux_nJy) + 31.4`, `σ_m = 1.0857 σ_F/F`; `m_red = m − 5 log10(r·Δ)` using Fink `r:helioRange`/`r:topoRange`/`r:phaseAngle` (cross-checked against Horizons). Grid `G ∈ [0,1]` step 0.01; for each G, H by inverse-variance weighted least squares; pick min χ²; 1σ G interval = grid with χ² ≤ χ²_min + 1. Two fits: **joint multi-band** (one shared G, free H per band) and **single-band** for each band with ≥ 5 valid points spanning > 5 deg. Fit is attempted only with ≥ 5 valid detections spanning > 5 deg. Reference band = r if it has a single-band fit, else the best-sampled band.
8. **Plot, report, results, evidence.**

### Empirical findings about the data (documented in the log)

- **Band-prefix schema.** Every Rubin field in `/api/v1/sso` carries the schema prefix `r:` (`r:psfFlux`, `r:band`, `r:ra`, ...), and Fink adds `f:sso_name`. The prefix is **not** the filter: the physical band is the *value* of `r:band` (e.g. a record with `r:band = "g"` still has `r:`-prefixed keys). Records have 151 columns for these targets; `r:psfFlux`/`r:psfFluxErr` are used (all PSF flags false), falling back to `apFlux` if absent.
- **Ephemeris columns are already in the standard response.** No `withEphem=True` call is needed; `r:phaseAngle`, `r:helioRange` (au), `r:topoRange` (au), `r:ephRa`, `r:ephDec`, `r:ephOffset` (arcsec) are present. Our Horizons `S-T-O` phase angle agrees with Fink's to ≤ 0.0076 deg and Horizons `delta` to Fink's `topoRange` to ≤ 4.5×10⁻⁷ au. Fink's `ephOffset` matches the haversine separation of its own `ra/dec` vs `ephRa/ephDec` to < 1e-6 arcsec.
- **Time scale.** `midpointMjdTai` is MJD in TAI. Horizons TLIST is UTC. Subtracting 37 s reduces the median O−C from 0.303″ to 0.080″ for the first 20 epochs of 2006 KC102 (RMS 0.371″ → 0.086″).
- **Horizons RA is in hours.** `R.A._(ICRF)` parsed as sexagesimal must be multiplied by 15; `DEC__(ICRF)` is degrees. `TLIST` works alongside START/STOP/STEP (ignored) but returns at most ~79–80 epochs per call, so batching is required.
- **Horizons site X05** is the Simonyi Survey Telescope, Rubin Obs. (geocentric would leave ~1–4″ of parallax).
- **MPC archive** returns 108–1,581 OBS80 lines per target, matching SBDB `first_obs` dates, but **zero X05 (Rubin) lines** at run time.

## Actual results (live run `20261221T083930Z`, SSoFT version 202612)

5/5 targets completed, 5/5 identities `verified_known_object`, 437 Rubin detections, 32 evidence items (all SHA-256 verified; offline run `20261221T084500Z_offline` reproduces the same numbers with 32/32 cached responses).

| Target (SSoFT) | IAU no. | Detections (bands) | Arc (d) | α range (deg) | O−C median (″) | O−C RMS (″) | O−C max (″) | Fink ephOffset median / RMS (″) |
|---|---|---|---|---|---|---|---|---|
| 2006 KC102 | 470000 | 53 (i:46, z:5, r:2) | 138.6 | 21.22–32.89 | 0.084 | 0.095 | 0.216 | 0.065 / 0.081 |
| 2003 BU55 | 174505 | 104 (u:32, z:21, r:21, i:18, g:12) | 54.0 | 12.52–18.99 | 0.051 | 0.067 | 0.269 | 0.019 / 0.043 |
| 2010 LD94 | 833837 | 84 (i:25, r:21, g:20, z:18) | 51.0 | 11.21–16.93 | 0.074 | 0.092 | 0.254 | 0.054 / 0.076 |
| 2001 ON57 | 249834 | 98 (i:28, g:24, z:24, r:19, u:3) | 45.0 | 13.48–20.07 | 0.052 | 0.060 | 0.163 | 0.029 / 0.038 |
| 2001 TB192 | 252444 | 98 (i:25, g:24, z:24, r:23, u:2) | 45.0 | 12.58–18.16 | 0.051 | 0.065 | 0.182 | 0.021 / 0.038 |

Identity cross-match (all checks true for every target): Fink designation = `f:sso_name` = SSoFT name; SBDB `des` = SSoFT number and `fullname` contains the designation; MPC packed number and provisional stem both match; MPC earliest date = SBDB `first_obs`.

| Target | SBDB fullname / class | SBDB H (V) | D (km) / albedo | SBDB n_obs_used | MPC lines (first → last) | Packed no. / stem matches | MPC X05 lines |
|---|---|---|---|---|---|---|---|
| 2006 KC102 | 470000 (2006 KC102) / Main-belt Asteroid | 18.74 | — / — | 153 | 191 (2006-05-23 → 2026-10-01) | 191 / 71 | 0 |
| 2003 BU55 | 174505 (2003 BU55) / Main-belt Asteroid | 14.35 | 4.636 / 0.226 | 1916 | 1581 (1999-09-08 → 2026-05-14) | 1581 / 107 | 0 |
| 2010 LD94 | 833837 (2010 LD94) / Main-belt Asteroid | 16.62 | — / — | 93 | 108 (2009-01-26 → 2026-03-15) | 0 (n ≥ 620000, not implemented) / 64 | 0 |
| 2001 ON57 | 249834 (2001 ON57) / Main-belt Asteroid | 16.26 | — / — | 515 | 518 (2001-07-16 → 2026-03-12) | 518 / 58 | 0 |
| 2001 TB192 | 252444 (2001 TB192) / Main-belt Asteroid | 15.88 | 2.002 / 0.305 | 830 | 850 (2001-10-14 → 2026-04-19) | 850 / 162 | 0 |

H-G phase curves (all 5 fitted; reference band r, except 2006 KC102 → i because r has only 2 detections):

| Target | N phot | α span (deg) | Ref band | Joint G (1σ grid) | Joint H_ref ± | Single-band H_ref ± (G) | Single-band rms / χ²_red | SSoFT H_ref ± (G_ref) | Δ single − SSoFT | Δ joint − SSoFT | SBDB H (V) | H_ref − H_V |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2006 KC102 | 53 | 11.67 | i | 0.00 (0.00–0.00, boundary) | 17.944 ± 0.006 | 17.944 ± 0.006 (0.00) | 0.104 mag / 8.10 | H_i 17.929 (G_i n/a); H_r 18.455 ± 1.03e5 (G_r 0.132) | +0.015 (i) | +0.015 (i) | 18.74 | −0.796 |
| 2003 BU55 | 104 | 6.46 | r | 0.01 (0.01–0.02) | 13.968 ± 0.001 | 13.981 ± 0.001 (0.02) | 0.021 mag / 9.48 | 13.954 ± 0.105 (0.00) | +0.027 | +0.014 | 14.35 | −0.382 |
| 2010 LD94 | 84 | 5.72 | r | 0.00 (0.00–0.04, boundary) | 16.272 ± 0.012 | 16.272 ± 0.012 (0.00) | 0.103 mag / 4.80 | 16.263 ± 0.281 (≈0) | +0.009 | +0.009 | 16.62 | −0.348 |
| 2001 ON57 | 98 | 6.58 | r | 0.14 (0.12–0.16) | 16.051 ± 0.005 | 15.873 ± 0.005 (0.00) | 0.088 mag / 17.84 | 15.878 ± 0.199 (≈0) | −0.005 | +0.173 | 16.26 | −0.209 |
| 2001 TB192 | 98 | 5.58 | r | 0.00 (0.00–0.01, boundary) | 15.432 ± 0.004 | 15.798 ± 0.004 (0.34) | 0.275 mag / 133.5 | 15.762 ± 0.741 (0.223) | +0.037 | −0.330 | 15.88 | −0.448 |

Key readings:

- **Astrometry.** Median O−C separations vs JPL Horizons (topocentric X05) are 0.051–0.084″, RMS 0.060–0.095″, worst single detection 0.269″. Median offsets are near zero (|ΔRA·cosδ| ≤ 0.023″, |ΔDec| ≤ 0.063″); the residuals are a few times larger than Fink's own `ephOffset` (0.019–0.065″ median), as expected for a different orbit/ephemeris solution.
- **Time scale matters.** Treating `midpointMjdTai` as UTC gives median 0.303″ / RMS 0.371″ on the first 20 epochs of 2006 KC102 versus 0.080″ / 0.086″ with the 37 s TAI−UTC correction.
- **H-G fits.** Single-band reference fits reproduce Fink's SSoFT H in the same band to **0.037 mag or better** (2006 KC102 i +0.015; 2003 BU55 r +0.027; 2010 LD94 r +0.009; 2001 ON57 r −0.005; 2001 TB192 r +0.037). Joint shared-G fits agree to 0.330 mag or better; the larger joint offsets occur where the shared G is pulled away from the per-band G by high-scatter bands (2001 ON57 r: joint +0.173 vs single −0.005; 2001 TB192 r: joint −0.330 vs single +0.037).
- **Scatter.** 2003 BU55 is the cleanest (single-band rms 0.012–0.024 mag across g, r, i, z; χ²_red 2.8–9.5). The fainter targets (2006 KC102, 2010 LD94, 2001 ON57, 2001 TB192; median formal errors 0.027–0.068 mag) show 0.07–0.28 mag rms scatter, so G is only weakly constrained (often at the G = 0 boundary) and formal H errors are lower bounds.
- **SBDB comparison.** H_ref − H_V ranges from −0.80 (i band, 2006 KC102) to −0.21 mag (r band, 2001 ON57): the fitted LSST H is brighter than the V-band H, consistent with the expected V − r / V − i colour term plus fit-convention differences, not a discrepancy.
- **2006 KC102 caveat.** 46 of 53 detections are in i; only 2 are in r, so no single-band r fit is attempted and SSoFT's H_r = 18.455 ± 1.03e5 (G_r = 0.132 from 2 points) is essentially unconstrained; the joint H_r from the same 2 points with shared G = 0 is 18.202 ± 0.019.

## Evidence standard

Every external fact is an evidence item (`EV-RUBIN-0001` … `EV-RUBIN-0032`) with: exact query URL and parameters, source registry entry (landing page, citation, DOI where verified), UTC retrieval timestamp, HTTP status, byte-exact raw copy in `evidence_raw/`, SHA-256, excerpt, interpretation and caveats. In this run: 7 `fink_ssoft` (schema, table, 5 per-object rows), 5 `fink_sso`, 5 `jpl_sbdb`, 5 `mpc`, 10 `jpl_horizons` (9 TLIST batches + 1 TAI-as-UTC sensitivity). All 32 hashes were re-verified; the offline run served 32/32 from cache.

## Tests

`python -m pytest projects/rubin_asteroids/tests -q` → **22 passed** (19 synthetic + 3 optional cached-real-data). Synthetic tests cover nJy→AB magnitude conversion and error propagation, invalid fluxes, reduced magnitudes, H-G phase functions, single-band H-G recovery on a synthetic curve (H and G recovered within 0.03), boundary/insufficient-data cases, joint multi-band shared-G recovery, phase-coverage criterion, O−C residual signs/statistics/wrap-around, sexagesimal and time helpers, Fink SSO parsing (prefix detection, band-in-value, psf→ap fallback, sorting, missing ephemeris columns), SBDB parsing, MPC packed-number/stem helpers and OBS80 parsing, SSoFT schema/selection, Horizons JSON/record parsing (HMS RA × 15, signed Dec, JD), and plotting. The cached tests parse the real cached Fink SSO light curve, SSoFT table and Horizons response when `data/cache/rubin_asteroids/` is populated (they skip otherwise).

## Limitations and caveats

- **Known objects only.** `/api/v1/sso` returns detections already associated by Rubin SSP; the pipeline verifies associations and makes no discovery claim. Unassociated-alert triage is described in the report as future work.
- **Snapshot data.** SSoFT (version 202612 here), Fink SSO, SBDB, MPC and Horizons are living services; values and counts change. Some SSoFT per-band fits rest on 2 points with huge formal errors.
- **Small, non-random sample.** Five recently observed, numbered, well-covered main-belt asteroids selected by explicit criteria; not a statistical sample.
- **Photometric scatter.** Median formal psfFlux errors are 0.009–0.068 mag, while per-band scatter around the phase curve is 0.012–0.281 mag rms; χ²_red > 1 and H_err values are formal lower bounds. AB zero point taken as 31.4 (exact 31.4086, 0.009 mag).
- **Band-prefix schema.** Fink SSO columns carry the `r:` prefix regardless of filter; the band is the value of `r:band`. Reading the prefix as the band would mix filters.
- **H-G systematics.** Joint fit assumes one shared G across LSST bands with free per-band H; single-band fits need ≥ 5 points spanning > 5 deg. G at 0 or 1 is a boundary/limit. LSST H is not V-band H, so SBDB comparison includes a colour term.
- **Ephemeris frame/time.** Horizons predictions are topocentric at X05 in ICRF astrometric RA/Dec from the current JPL orbit (which may already include Rubin astrometry), so residuals measure consistency rather than an independent orbit. `midpointMjdTai` is TAI; a constant 37 s offset is applied (valid since 2017, no leap second since). S-T-O differs from true phase angle by a few arcsec. Fink's ephemeris columns are used for reduced magnitudes and cross-checked against Horizons.
- **MPC archive coverage.** No X05 (Rubin) lines appear in MPC `get-obs` for these objects at run time; MPC matching rests on packed designations and earliest dates. Counts are living values and differ from SBDB's fitted-observation counts.
- **SSoFT is not independent.** Fink computes SSoFT H from the same Rubin detections, so agreement validates the implementation and Fink's product, not an independent H measurement.

## Files

- `pipeline.py` — pure numerical/parsing functions (no network, no logging).
- `run.py` — CLI pipeline using `astroscout_core` (HttpClient, EvidenceStore, RunLogger, ReportBuilder).
- `tests/test_pipeline.py` — pytest suite.
- `README.md` — this file.
