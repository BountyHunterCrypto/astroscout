# Injection-recovery sensitivity calibration (`injection_recovery`)

**What it does.** A Box Least Squares (BLS) signal-to-noise ratio tells you how confidently a transit was detected, not how shallow a transit the same search could have found. This project calibrates that sensitivity empirically for the TESS search that recovers the confirmed planet **pi Men c** (TIC 261136679, host HD 39091). Synthetic box transits of known depth, the archive transit duration and a random epoch are injected one at a time into copies of the real TESS SPOC 2-minute light curve; the identical local BLS search is re-run for every injection; and the fraction recovered as a function of depth gives completeness curves, the depths at 50% and 90% completeness, and the corresponding minimum detectable planet radii at the candidate period (P0 = 6.267823 d).

Two complementary calibrations are computed with the same depths, random epochs, BLS grid and recovery criterion:

- **Planet present** — the light curve is used as delivered, so the real pi Men c transits remain in every injected copy. Completeness measures the detectability of an *additional* transit train at P0 alongside the known planet.
- **Planet removed (planet-free sensitivity)** — the real pi Men c transits are masked out at the baseline BLS ephemeris first (cadences removed from the arrays, never injected into). Completeness then measures the intrinsic sensitivity of this light curve and search: the minimum detectable depth and planet radius at P0 without the real planet competing.

A small period-dependence probe at 3.0, 6.27 and 10.0 d (planet present) is also run. The project follows the AstroScout pattern of the reference implementation (`projects/tess_exoplanets`): every external query is cached, logged, hashed and cited as evidence, and every step is explained for astronomers.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| NASA Exoplanet Archive TAP | `pscomppars` row for pi Men c: P0, transit depth, duration, Rp, stellar radius, coordinates | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| MAST CAOM API | TESS time-series product list for TIC 261136679 (`Mast.Caom.Filtered`) | <https://mast.stsci.edu/> · [API docs](https://mast.stsci.edu/api/v0/) |
| MAST Download API | SPOC 2-minute PDCSAP light curve FITS (`*_lc.fits`, sector with the longest baseline; sector 89 in this run) | <https://archive.stsci.edu/missions-and-data/tess> |

Mission and method references: Ricker et al. 2015, JATIS 1, 014003, [doi:10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003); Jenkins et al. 2016, SPIE 9913, 99133E, [doi:10.1117/12.2233418](https://doi.org/10.1117/12.2233418); Kovacs et al. 2002, A&A 391, 369, [doi:10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802); Huang et al. 2018, ApJL 868, L39, [doi:10.3847/2041-8213/aaef91](https://doi.org/10.3847/2041-8213/aaef91). Full citations (data, conclusions, software) are added automatically to the report from `astroscout_core/citations.py` (`PROJECT_CITATIONS["injection_recovery"]`).

## How to run

```bash
# from the astroscout/ workspace root
python projects/injection_recovery/run.py                       # live (uses the HTTP cache when present)
python projects/injection_recovery/run.py --offline             # reuse cached HTTP responses only
python projects/injection_recovery/run.py --n-injections 20 --seed 42
python -m pytest projects/injection_recovery/tests -q
python scripts/replay_run.py --project injection_recovery       # replay from stored evidence, compare results.json
```

CLI flags: `--offline`, `--run-id RUNID`, `--no-console`, `--n-injections N` (default 10), `--seed` (default 42).

One default run takes about **21 s** on a laptop (live run `elapsed_s = 20.76`; the replay takes ~17.5 s), dominated by 207 BLS evaluations (90 planet-present + 90 planet-removed + 27 period-probe injections, plus baseline searches) on the 405-period local grid. Each run creates `runs/injection_recovery/<UTC timestamp>/` containing:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | Step-by-step run log (10 steps) with astronomer-facing why / how / inputs / result / interpretation / caveats / evidence links and glossary explanations |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval timestamps, raw response copies, SHA-256 hashes, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response: archive JSON, MAST product-list JSON, FITS light curve, planet-present CSV table + summary JSON, planet-removed CSV table + summary JSON (with mask stats), period-probe CSV table |
| `report.md` / `report.json` | Final report with summary, combined findings table, baseline recovery, method, planet-present results, planet-removed light curve and mask rule/stats, planet-removed results, thresholds comparison, period probe, interpretation, limitations, citations, full evidence register |
| `results.json` | All numeric outputs: baseline BLS solution, alias check, `planet_mask`, `bls_planet_removed`, both curves (design, per-injection rows, completeness table, 50%/90% thresholds, real-planet reference), period probe, evidence IDs |
| `artifacts/completeness_curve.png` | Two-panel plot: planet-present and planet-removed completeness vs injected depth (ppm) with binomial error bars, 50%/90% lines, pi Men c depth marker, threshold annotations, and twin top axes in Rp (R_earth) |
| `replay_receipt.json` / `replay_receipt.md` | Reproducibility receipt written by `scripts/replay_run.py` |

A copy of the latest report is written to `reports/injection_recovery.md`.

## Pipeline steps

1. **Resolve target.** Query `pscomppars` for pi Men c: P0 = 6.267823 d, depth 0.026759 % = 267.59 ppm, duration 2.969 h (0.123708 d), Rp = 2.107 R_earth, R* = 1.19 R_sun.
2. **Find the TESS light curve.** `Mast.Caom.Filtered` for `obs_collection=TESS`, `target_name=261136679`, `dataproduct_type=timeseries`; keep `provenance_name=SPOC`, `t_exptime=120 s`, `*_lc.fits`; pick the sector with the longest `t_max - t_min` (sector 89).
3. **Download and parse FITS.** `TIME`, `PDCSAP_FLUX`, `PDCSAP_FLUX_ERR`, `SAP_FLUX`, `QUALITY` plus header keywords (`TICID`, `SECTOR`, `TESSMAG`, `CROWDSAP`, `RADIUS`, `TIMEDEL`, ...).
4. **Prepare light curve.** Keep `QUALITY == 0`, finite positive flux and errors; normalise by the median; MAD-clip 5σ outliers; report per-cadence and 1-hour-binned scatter.
5. **Baseline BLS.** `astropy.timeseries.BoxLeastSquares` on the unmodified light curve with a local period grid around P0 (5.5–7.0 d via `autoperiod(..., frequency_factor=1.0)`), durations `[0.08, 0.10, 0.12, 0.15, 0.18]` d, likelihood objective. Records best period, box depth and error, SNR, duration, top distinct peaks and the P/2 / P / 2P alias check.
6. **Injection–recovery, planet present.** Depths `[50, 75, 100, 150, 200, 270, 350, 450, 600]` ppm × `n_injections` (10) random epochs `t0 ~ U[0, P0)` from `numpy.random.default_rng(seed)`; a box transit of depth d, duration 0.123708 d and period P0 is subtracted from a copy of the cleaned flux; the identical BLS power evaluation is run on the precomputed grid (405 periods × 5 durations). Recovered = `|P_rec - P0|/P0 < 0.01` **and** `|depth_rec - depth_inj|/depth_inj < 0.25`. Completeness = recovered/n with binomial error `sqrt(p(1-p)/n)`; 50% and 90% depths are linearly interpolated on the depth grid (upper bound if already reached at the shallowest depth tested, lower limit if never reached); radii use `Rp = R* sqrt(depth)` with `1 R_sun = 109.076 R_earth`.
7. **Mask the real planet.** Using the baseline BLS ephemeris (P, t0) and archive duration, remove every cadence with `|phase × P| <= duration/2 + 1.5 × cadence` from the TIME/flux/error arrays (the BLS helpers also drop non-finite cadences defensively). Report cadences removed, % of data, window, baseline and RMS before/after, and run a baseline BLS on the planet-removed light curve to see what remains.
8. **Injection–recovery, planet removed.** Same depths, epochs (same seed → paired t0), duration, BLS grid (rebuilt on the masked timestamps) and recovery criterion, applied to the planet-removed light curve. Injections only touch kept cadences and never land in masked gaps.
9. **Period-dependence probe (planet present).** Periods `[3.0, 6.267823, 10.0]` d × depths `[150, 300, 450]` ppm × 3 injections, same seed, each period with its own local grid `P*(1 ± 10%)` and the same duration and recovery criterion.
10. **Plot, report, evidence.** Two-panel completeness plot; both CSV tables + summary JSONs (+ probe CSV) stored as raw-bytes evidence; report and results written.

## Results of the calibration run

Run directory: `runs/injection_recovery/20261221T190251Z` (sector 89, seed 42, 10 injections per depth). Values below are from that run's `results.json`.

### Light curve and baseline recovery

- 20,745 raw cadences → 20,251 after `QUALITY == 0` and finite-value cuts → **20,250 clean cadences** (1 outlier clipped); baseline **28.806 d**, cadence **2.00 min**.
- Per-cadence scatter **170.5 ppm**; 1-hour-binned scatter **77.9 ppm**. CROWDSAP = 0.9996, TESSMAG = 5.105, TIMEDEL = 0.0013889 d.

| Quantity | This run (local BLS, 5.5–7.0 d, 405 periods × 5 durations) | NASA Exoplanet Archive (`pscomppars`) |
|---|---|---|
| Period (d) | **6.267722** | 6.267823 (−16 ppm) |
| BLS box depth (ppm) | **269.4 ± 4.3** | 267.59 (ratio 1.007) |
| Duration (h) | 2.88 (trial grid 0.12 d) | 2.969 |
| Mid-transit (BTJD) | 3719.8137 | — |
| BLS power / depth SNR | 1969.4 / **62.1** | — |
| Rp from depth (R_earth) | 2.13 (BLS depth) / 2.12 (archive depth) | 2.107 |

Alias check (depth SNR): P/2 = 3.1339 d → 47.9 (depth 156 ppm, 9 predicted transits); P = 6.2677 d → 62.1 (269 ppm, 5 transits); 2P = 12.5354 d → 49.2 (274 ppm, 3 transits). Next strongest distinct peaks: 5.8015 d (power 414.7), 6.7184 d (330.1), 6.9386 d (297.9).

### Planet-present completeness (light curve as delivered; additional transit train at P0 alongside pi Men c)

| Injected depth (ppm) | Rp (R_earth) | Injections | Recovered | Completeness | Binomial error | Mean recovered depth (ppm) | Mean BLS SNR |
|---|---|---|---|---|---|---|---|
| 50 | 0.92 | 10 | 0 | 0% | 0 pp | 268.4 | 61.9 |
| 75 | 1.12 | 10 | 0 | 0% | 0 pp | 267.9 | 61.8 |
| 100 | 1.30 | 10 | 0 | 0% | 0 pp | 267.5 | 61.6 |
| 150 | 1.59 | 10 | 0 | 0% | 0 pp | 266.4 | 61.4 |
| 200 | 1.84 | 10 | 1 | 10% | 9.5 pp | 261.6 | 61.5 |
| 270 | 2.13 | 10 | 10 | 100% | 0 pp | 274.2 | 63.3 |
| 350 | 2.43 | 10 | 10 | 100% | 0 pp | 327.6 | 72.5 |
| 450 | 2.75 | 10 | 10 | 100% | 0 pp | 436.8 | 99.4 |
| 600 | 3.18 | 10 | 10 | 100% | 0 pp | 588.0 | 130.4 |

- **50% completeness: 231.1 ppm → Rp = 1.97 R_earth** (interpolated between 10% at 200 ppm and 100% at 270 ppm).
- **90% completeness: 262.2 ppm → Rp = 2.10 R_earth** (same bracket).
- Real planet: 270 ppm bin **10/10 = 100%** (interpolated 97% at archive depth, 99% at BLS depth).

### Planet-removed light curve: mask rule and statistics

**Rule:** using the baseline BLS ephemeris (P = 6.267722 d, t0 = 1.676000 d relative to the first clean cadence) and the archive transit duration 0.123708 d, every cadence with `|phase × P| <= duration/2 + 1.5 × cadence` is removed from the TIME, PDCSAP_FLUX and PDCSAP_FLUX_ERR arrays. Cadence = 0.0013889 d, margin = 1.5 × cadence = 0.002083 d, half-window = **0.063938 d**, full window = **0.127875 d**. Removed cadences are absent from the arrays, so injections never land in masked gaps.

| Mask statistic | Value |
|---|---|
| Cadences before masking | 20,250 |
| Cadences masked | **459 (2.27% of the light curve)** across 5 predicted transits |
| Cadences after masking | **19,791** |
| Baseline before / after (d) | 28.806 / 28.806 (no transit at the array edges) |
| RMS scatter before / after (ppm) | 170.5 / 165.9 (drops because the transit dips are removed) |
| Strongest peak in baseline BLS on planet-removed light curve | P = 6.7183 d, box duration 4.42 h, depth 105.2 ± 3.9 ppm, formal SNR 26.9 (power 371.8) |

That 6.718 d feature was already the third-strongest peak in the baseline search on the unmodified light curve (power 330.1 vs 1969.4 for pi Men c). It is correlated noise / a residual systematic in the PDCSAP light curve, not a planet, and it becomes the limiting background for shallow injections once the real planet is masked. Other residual peaks on the masked curve: 6.9386 d (100.4 ppm, power 337.5), 6.5076 d (98.8 ppm, power 326.7).

### Planet-removed completeness (planet-free sensitivity; 19,791 cadences, paired t0 epochs)

| Injected depth (ppm) | Rp (R_earth) | Injections | Recovered | Completeness | Binomial error | Mean recovered depth (ppm) | Mean BLS SNR |
|---|---|---|---|---|---|---|---|
| 50 | 0.92 | 10 | 0 | 0% | 0 pp | 107.0 | 27.3 |
| 75 | 1.12 | 10 | 0 | 0% | 0 pp | 105.3 | 27.2 |
| 100 | 1.30 | 10 | 0 | 0% | 0 pp | 119.8 | 30.0 |
| 150 | 1.59 | 10 | 4 | 40% | 15.5 pp | 135.2 | 31.0 |
| 200 | 1.84 | 10 | 9 | 90% | 9.5 pp | 189.2 | 40.8 |
| 270 | 2.13 | 10 | 10 | 100% | 0 pp | 269.9 | 58.7 |
| 350 | 2.43 | 10 | 10 | 100% | 0 pp | 333.6 | 73.8 |
| 450 | 2.75 | 10 | 10 | 100% | 0 pp | 441.6 | 96.6 |
| 600 | 3.18 | 10 | 10 | 100% | 0 pp | 594.0 | 131.7 |

- **50% completeness: 160.0 ppm → Rp = 1.64 R_earth** (interpolated between 40% at 150 ppm and 90% at 200 ppm).
- **90% completeness: 200.0 ppm → Rp = 1.84 R_earth** (same bracket).
- At 50–100 ppm the search does not recover the injection: the mean recovered depth is 105–120 ppm and the recovered period is near the residual 6.718 d feature, i.e. BLS locks onto the correlated-noise/systematic background rather than the injection. At 150 ppm the injection at P0 wins in 4/10 injections, at 200 ppm in 9/10, and at 270, 350, 450 and 600 ppm in 10/10 each.
- Real planet reference: 270 ppm bin **10/10 = 100%** (interpolated 100% at both archive and BLS depth).

### Comparison of the two calibrations

| Quantity | Planet present (additional transit train at P0) | Planet removed (planet-free sensitivity) |
|---|---|---|
| 50% completeness depth | 231.1 ppm (Rp = 1.97 R_earth) | **160.0 ppm (Rp = 1.64 R_earth)** |
| 90% completeness depth | 262.2 ppm (Rp = 2.10 R_earth) | **200.0 ppm (Rp = 1.84 R_earth)** |
| Recovery at the 270 ppm depth bin | 10/10 = 100% | 10/10 = 100% |
| Light-curve state | As delivered (20,250 cadences) | 459 cadences (2.27%) masked; 19,791 remain |

**Calibrated meaning of the SNR 62 detection.** A pi Men c-like transit (270 ppm, 2.97 h, P = 6.27 d) in this sector is recovered in 10 of 10 injections on both curves: the SNR 62 detection is a high-completeness detection, not a marginal one. The planet-present search would have been 50% complete for an *additional* transit train at P0 only at 231 ppm (Rp ≈ 1.97 R_earth) or deeper, because below the planet's own depth BLS keeps returning the real ~268 ppm planet. Removing the planet's transits lowers the intrinsic 50%/90% thresholds to 160 ppm (Rp ≈ 1.64 R_earth) and 200 ppm (Rp ≈ 1.84 R_earth), but not lower: the sector's real correlated noise — dominated by the ~105 ppm, 4.4 h residual feature at P ≈ 6.72 d — sets the planet-free detection floor.

### Period-dependence probe (planet present; 3 injections per cell, indicative only)

| Injected period (d) | 150 ppm (Rp = 1.59 R_earth) | 300 ppm (Rp = 2.25 R_earth) | 450 ppm (Rp = 2.75 R_earth) |
|---|---|---|---|
| 3.000 | 1/3 (33%) | 3/3 (100%) | 3/3 (100%) |
| 6.268 | 0/3 (0%) | 3/3 (100%) | 3/3 (100%) |
| 10.000 | 0/3 (0%) | 2/3 (67%) | 3/3 (100%) |

At 6.27 d the probe agrees with the main planet-present grid. At 3.0 d the local window 2.7–3.3 d contains the real planet's P/2 harmonic at 3.134 d (156 ppm), which competes with shallow injections. At 10.0 d only ~2–3 transits fit in the 28.8 d sector, so one 300 ppm injection is lost. The probe is coarse (33-percentage-point granularity), was run on the planet-present light curve only, and does not replace a full period × depth calibration.

## Evidence standard

Every external fact is an evidence item (`EV-INJ-0001`, ...) with the exact query URL / API request, the source registry entry (landing page, citation, DOI when verified), the UTC retrieval timestamp and HTTP status, a byte-exact copy of the raw response in `evidence_raw/` with its SHA-256, a short excerpt, an interpretation and caveats. The run has **8 evidence items**:

| ID | Source key | Content |
|---|---|---|
| `EV-INJ-0001` | `exoplanet_archive` | NASA Exoplanet Archive `pscomppars` JSON row for pi Men c |
| `EV-INJ-0002` | `mast` | MAST CAOM product-list JSON for TIC 261136679 |
| `EV-INJ-0003` | `tess_spoc` | TESS SPOC sector 89 light-curve FITS (2,105,280 bytes) |
| `EV-INJ-0004` | `tess_spoc` | `injection_recovery_table.csv` — 90 planet-present per-injection rows (depth_inj_ppm, t0, P_rec, depth_rec_ppm, snr, recovered) |
| `EV-INJ-0005` | `tess_spoc` | `injection_completeness_summary.json` — planet-present completeness table, thresholds, real-planet position |
| `EV-INJ-0006` | `tess_spoc` | `injection_recovery_table_planet_removed.csv` — 90 planet-removed per-injection rows (same columns, same t0 sequence) |
| `EV-INJ-0007` | `tess_spoc` | `injection_completeness_summary_planet_removed.json` — planet-removed completeness table, thresholds, mask rule/statistics, real-planet reference |
| `EV-INJ-0008` | `tess_spoc` | `injection_period_probe_table.csv` — 27 period-probe rows |

`python scripts/verify_evidence.py --project injection_recovery` re-hashes every stored raw file. The full evidence register is appended to `report.md` and lives separately in `evidence.md`.

## Tests and replay

- `python -m pytest projects/injection_recovery/tests -q` → **15 passed** (synthetic BLS recovery of an injected strong transit, fixed-grid helpers, completeness table and interpolation including lower-limit / shallowest-bin / censored edge cases, binomial errors, depth→radius and round-trip, cleaning of bad-quality/NaN/non-positive cadences, deterministic injection sequence and non-mutating box injection, transit masking removing cadences near transit times with correct stats, NaN-masked cadences giving identical BLS results to pre-filtered arrays and masking removing the synthetic planet, planet-removed injection-recovery driver returning a completeness table, deterministic full driver on synthetic data, single-panel and two-panel plot outputs, and parsing the cached real sector 89 FITS light curve when present).
- `python scripts/replay_run.py --project injection_recovery` → **`[reproduced]`**: `fields_compared=2080, mismatches=0, requests_from_evidence=3, evidence_hashes=8/8` (runtime ~17.5 s). The replay re-executes `run.py` against `ReplayClient` using the stored raw evidence; the 3 HTTP items are served from evidence and the 5 computed-evidence items (4 CSV/JSON tables + probe) are regenerated deterministically and hashed. Replay uses the default parameters (`n_injections=10`, `seed=42`), so a run with non-default `--n-injections` or `--seed` is not expected to match a default replay.

## Limitations and caveats

- **Single sector, single baseline.** Both curves are calibrated for TESS sector 89 (28.8 d, 20,250 cadences); other sectors or a multi-sector light curve have different noise, gaps and systematics.
- **Single period and duration in the main grids.** Completeness is calibrated at P0 = 6.267823 d and at the archive duration 0.123708 d only. The period probe (3 injections per cell, planet present only) is indicative and shows that completeness is not strictly period-independent.
- **Planet present is not a planet-free sensitivity limit.** pi Men c (267.6 ppm) is present in every planet-present injection; at injected depths below ~200 ppm BLS recovers the real planet rather than the injection, so low-depth planet-present completeness reflects competition with the real signal and is not the sensitivity to an independent co-periodic second planet. Use the planet-removed curve for the intrinsic sensitivity limit and the planet-present curve for how detectable an additional transit train at P0 would be alongside pi Men c.
- **Masking caveats (planet removed).** The mask removes 459 cadences (2.27% of the light curve) within ±0.063938 d of the baseline BLS mid-transit times, which slightly reduces the effective in-transit coverage and SNR relative to an ideal planet-free observation. The mask is tied to the baseline BLS ephemeris (P, t0) and the archive duration, so any baseline variation correlated with transit times is removed too. The planet-removed light curve is a calibration construct, not a physical planet-free star.
- **Residual noise background.** The transit-masked light curve still contains the sector's real correlated noise and systematics. Its strongest residual BLS peak is a ~105 ppm, 4.4 h feature at P ≈ 6.72 d (formal SNR 26.9; already the third-strongest peak in the unmodified baseline search). This background limits recovery of 50–100 ppm injections, so the planet-free thresholds (160 ppm at 50%, 200 ppm at 90%) are set by the real noise of this sector, not by an idealised white-noise floor. The formal BLS SNR of that feature treats correlated noise as white and overstates its true significance.
- **Box injections.** Transits are rectangular boxes with no limb darkening, ingress/egress or exposure smearing. A real limb-darkened transit with the same (Rp/R*)^2 has a slightly different shape and BLS box depth, so `Rp = R* sqrt(depth)` is an approximation.
- **Finite injections and fixed seed.** With 10 injections per depth the binomial error is up to ~16 percentage points at p = 0.5; bins with 0/10 or 10/10 have zero binomial error by construction, but their 95% confidence intervals are roughly 0–30% (rule of three) and 70–100%. A different seed would shift individual bins by a count or two; the interpolated thresholds (planet present: 231/262 ppm; planet removed: 160/200 ppm) depend on the adjacent grid-point counts and the coarse depth spacing (50–70 ppm steps near the thresholds).
- **Correlated noise.** Real correlated noise and systematics in the sector are retained in every injection on both curves, but the injection itself adds only a white box signal; no extra red noise or astrophysical variability is simulated.
- **Recovery criterion only.** Recovery requires period agreement (<1%) and depth agreement (<25%) with the injection. The experiment does not calibrate false-alarm rates, period-alias rejection or vetting (odd–even, secondary eclipse, centroid), and the local 5.5–7.0 d window does not test unrelated periods.
- **Archive values.** Reference period, depth, duration and stellar radius are literature composites and may change; retrieved values are stored as evidence with their timestamps.
