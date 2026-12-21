# JWST exoplanet atmosphere follow-up (`jwst_followup`)

**What it does.** Characterises the transmission spectrum of the known hot Jupiter **WASP-39 b** using the public JWST Early Release Science programme 1366 data products (NIRSpec PRISM) archived on Zenodo (record 6959427, the data behind the 2023 *Nature* paper "Identification of carbon dioxide in an exoplanet atmosphere"). The pipeline resolves the planet in the NASA Exoplanet Archive, lists the programme 1366 observations in MAST, downloads and checksum-verifies the 375 KB Zenodo archive, parses the four published reductions (EUREKA, FIREFLY, TIBERIUS, TSHIRT) and ten atmospheric model spectra, measures the **4.2–4.4 μm CO₂ band depth** against adjacent continuum windows (with negative-control windows), and compares the full ScCHIMERA model with a **no-CO₂** model (and other remove-one-gas models) using χ², Δχ² and BIC.

This is **atmospheric characterisation of a known planet** (WASP-39 b was discovered by SuperWASP), not a planet discovery, and the band-depth / fixed-model comparison is **not a full atmospheric retrieval**.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| NASA Exoplanet Archive TAP | `pscomppars` row for WASP-39 b (period, depth, Rp/R*, stellar radius/Teff, discovery facility) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| MAST CAOM API | JWST observations for `proposal_id=1366` (20 rows; NIRCam/GRISM, NIRISS/SOSS, NIRSpec/SLIT, MIRI; WASP-39, WASP-18, WASP-43) | <https://mast.stsci.edu/> · [API docs](https://mast.stsci.edu/api/v0/) |
| JWST ERS programme 1366 | Programme context and observation listing | <https://www.stsci.edu/jwst/science-execution/program-information?id=1366> |
| Zenodo record 6959427 | Record metadata + `JWST_ERS_1st_LOOK_PAPER_DATA.zip` (375,091 bytes; MD5 `578368eb0c86014462f109d1e8699693`; SHA-256 `5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb`) containing the four reductions and the model spectra | <https://zenodo.org/records/6959427> · DOI [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427) |
| Nature 2023 CO₂ paper | Primary literature reference (cited, not downloaded) | [doi:10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w) |
| 2024 benchmark (Carter et al.) | Current best combined four-instrument (0.5–5.2 μm) spectrum — **cited only**; the 1.7 GB archive Zenodo 10161743 was not downloaded | [doi:10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x) · <https://zenodo.org/records/10161743> |
| JWST mission overview | Gardner et al. 2006 — JWST as a follow-up/characterisation facility | [doi:10.1007/s11214-006-8315-7](https://doi.org/10.1007/s11214-006-8315-7) |

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/jwst_followup/run.py            # live (uses cache when present)
python -u projects/jwst_followup/run.py --offline  # reuse cached HTTP responses only
python -m pytest projects/jwst_followup/tests -q
```

Each run creates `runs/jwst_followup/<UTC timestamp>/` containing:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | Step-by-step run log with astronomer `why`, `how`, inputs, results, interpretation, caveats, evidence links and glossary explanations |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval timestamps, raw response copies, SHA-256 hashes, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (NEA JSON, MAST JSON, Zenodo record JSON, the 375 KB zip, README, 4 spectra, 10 models) |
| `report.md` / `report.json` | Final report: summary, findings table, target & archive parameters, MAST table, provenance & checksums, methods, results, plot, interpretation, limitations, full evidence register |
| `results.json` | All numeric results (band metrics, control bands, χ²/Δχ²/BIC for every model, cross-checks, validation) |
| `artifacts/wasp39b_transmission_co2.png` | Two-panel figure: reductions + combined spectrum + full/no-CO₂ models + shaded 4.2–4.4 μm band + Δχ² annotation; residuals panel |
| `artifacts/extracted/` | Extracted README, four reductions (`TRANSMISSION_SPECTRA_DATA/`) and ten model spectra (`MODEL_FITS/`) |

A copy of the latest report is written to `reports/jwst_followup.md`.

## Pipeline steps

1. **Resolve WASP-39 b in the NASA Exoplanet Archive.** `pscomppars` TAP query → P = 4.0552941 d, pl_trandep = 2.34348052 % (23,434.8 ppm), pl_ratror = 0.1457 ((Rp/Rs)² = 21,228 ppm), duration 2.8032 h, Rp = 14.336 R_earth, R* = 0.939 R_sun, Teff = 5485 K, V = 12.095, RA/Dec = 217.3266477 / −3.4444994, discovered by SuperWASP (transit).
2. **List JWST programme 1366 observations in MAST.** `Mast.Caom.Filtered` with `obs_collection=JWST`, `proposal_id=1366` → 20 rows: MIRI/SLITLESS (1), NIRCAM/GRISM (1), NIRCAM/IMAGE (8), NIRISS/SOSS (4), NIRSPEC/SLIT (6); targets WASP-18 (2), WASP-39 (17), WASP-43 (1). The WASP-39 b NIRSpec PRISM observation is `jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512` (97,248.8 s total = four 24,312.2 s segments). The 100+ MB `*_x1dints.fits` files were **not** downloaded.
3. **Fetch the Zenodo record metadata.** GET `https://zenodo.org/api/records/6959427` → title, DOI, file name, size 375,091 bytes, MD5.
4. **Download and checksum the archive.** GET the file content (timeout 120 s) → 375,091 bytes, MD5 verified against the record, SHA-256 computed. Zip inventory ignores `__MACOSX/`, `._*` and `.DS_Store`.
5. **Extract and parse.** README units: wavelength in **microns**, transit depth in **absolute (Rp/Rs)²**. Parse EUREKA (ECSV header, asymmetric errors symmetrised), FIREFLY (whitespace table), TIBERIUS (comment header; 18 bad-pixel-flagged points excluded), TSHIRT (tab-separated), and the 10 models (2-column tables with header metadata such as published χ²/N). Each extracted file is recorded byte-exact as evidence.
6. **Measure band depths.** For each reduction on its native grid, and for the combined spectrum on the 95-point FIREFLY grid (inverse-variance weighted mean of linearly interpolated reductions):
   - CO₂ band: 4.20–4.40 μm; blue continuum 3.90–4.10 μm; red continuum 4.50–4.70 μm. Δ = band mean − inverse-variance weighted mean of the two continuum windows; errors propagated in quadrature.
   - Negative controls: long-wavelength band 4.95–5.15 μm vs [4.75, 4.90] + [5.18, 5.28] μm; featureless window 3.50–3.70 μm vs [3.30, 3.45] + [3.75, 3.90] μm.
   - The combined error is **conservative**: the weighted mean of the individual sigmas (no 1/√N gain), because all four reductions analyse the same JWST observation. The formal independent-reduction error is also reported to show how optimistic it would be.
7. **Compare models.** Primary comparison on the FIREFLY reduction (the remove-one-gas models are tabulated on its grid): full ScCHIMERA model (interpolated from its native 217-point 2.805–6.643 μm grid) vs no-CO₂, no-H₂O, no-CO, no-CH₄, no-H₂S, no-cloud, PICASO, ATMO and PHOENIX models, in the CO₂ window 3.7–4.9 μm (N = 51) and over the full range 3.0–5.6 μm (N = 95; PHOENIX N = 93, ATMO N = 94). Published spectra are fixed predictions (k = 0), so Δχ² = χ²(no-CO₂) − χ²(full) = ΔBIC and √Δχ² is the equivalent Gaussian significance. The comparison is repeated for every reduction and the combined spectrum, and the PHOENIX model is tested with a constant offset.
8. **Plot, cite, report.** Writes the two-panel figure, adds pure-citation evidence for the Nature 2023 paper, the 2024 benchmark, Zenodo 10161743 (explicitly not downloaded), the JWST mission paper and ERS 1366, and writes the report and `results.json`.

## Result of the reference run

Reference live run: `runs/jwst_followup/20261221T083628Z` (10 steps, 24 evidence items: 19 raw-byte files + 5 pure citations; all SHA-256 hashes verify). Offline run: `runs/jwst_followup/20261221T083636Z` (identical numbers, 4 HTTP responses served from cache).

### Spectra parsed

| Reduction | Format | Coverage (μm) | Points used | Bad-pixel flags excluded |
|---|---|---|---|---|
| EUREKA | eureka_ecsv | 3.0085–5.2880 | 94 | 0 |
| FIREFLY | firefly | 3.0139–5.5476 | 95 | 0 |
| TIBERIUS | tiberius | 3.0007–5.3405 | 225 (of 243) | 18 |
| TSHIRT | tshirt | 3.0170–5.4650 | 67 | 0 |

Combined grid: FIREFLY grid, 95 points, 3.0139–5.5476 μm (EUREKA covers 92/95, TIBERIUS and TSHIRT 93/95). Median per-point error: 65.5 ppm formal vs 127.9 ppm conservative; median inter-reduction scatter 115.2 ppm.

### CO₂ band-depth metric (4.20–4.40 μm vs 3.90–4.10 + 4.50–4.70 μm)

| Dataset | Band mean (ppm) | Continuum (ppm) | Δ depth (ppm) | Δ err (ppm) | Significance |
|---|---|---|---|---|---|
| EUREKA | 22,344 | 21,320 | **+1,024** | 52 | +19.68σ |
| FIREFLY | 22,400 | 21,369 | **+1,032** | 57 | +17.98σ |
| TIBERIUS | 22,376 | 21,325 | **+1,052** | 67 | +15.78σ |
| TSHIRT | 22,276 | 21,356 | **+920** | 64 | +14.27σ |
| **Combined (conservative correlated error)** | 22,365 | 21,331 | **+1,035** | **61** | **+17.04σ** |
| Combined (formal independent-reduction error) | 22,365 | 21,329 | +1,036 | 31 | +33.25σ (optimistic) |

### Negative control windows

| Dataset | 4.95–5.15 μm Δ (ppm) | σ | 3.50–3.70 μm Δ (ppm) | σ |
|---|---|---|---|---|
| EUREKA | −68.3 ± 78.7 | −0.87 | +33.4 ± 44.0 | +0.76 |
| FIREFLY | −65.2 ± 87.4 | −0.75 | +20.2 ± 44.0 | +0.46 |
| TIBERIUS | −22.5 ± 103.2 | −0.22 | +70.5 ± 44.3 | +1.59 |
| TSHIRT | −166.8 ± 98.4 | −1.70 | +92.1 ± 56.4 | +1.63 |
| **Combined (conservative)** | **−90.7 ± 97.6** | **−0.93** | **+61.7 ± 43.9** | **+1.41** |

Both controls are consistent with zero in every reduction (|σ| ≤ 1.7), whereas the CO₂ band is 14–20σ per reduction: the estimator is not trivially positive.

### Model comparison (FIREFLY reduction)

**CO₂ window 3.7–4.9 μm, N = 51:**

| Model | χ² | χ²/N | Δχ² vs full | √Δχ² (σ) | ΔBIC vs full |
|---|---|---|---|---|---|
| **ScCHIMERA full** | **85.02** | 1.67 | 0.00 | 0.00 | 0.00 |
| **ScCHIMERA no-CO₂** | **873.24** | 17.12 | **+788.22** | **28.08** | **+788.22** |
| ScCHIMERA no-H₂O | 141.70 | 2.78 | +56.68 | 7.53 | +56.68 |
| ScCHIMERA no-CO | 99.71 | 1.96 | +14.69 | 3.83 | +14.69 |
| ScCHIMERA no-CH₄ | 90.99 | 1.78 | +5.96 | 2.44 | +5.96 |
| ScCHIMERA no-H₂S | 112.64 | 2.21 | +27.61 | 5.25 | +27.61 |
| ScCHIMERA no-cloud | 343.63 | 6.74 | +258.60 | 16.08 | +258.60 |
| PICASO | 85.28 | 1.67 | +0.26 | 0.51 | +0.26 |
| ATMO | 85.38 | 1.67 | +0.36 | 0.60 | +0.36 |
| PHOENIX (raw; needs offset) | 962.19 | 18.87 | +877.17 | 29.62 | +877.17 |

**Full PRISM range 3.01–5.55 μm:** full ScCHIMERA χ² = **122.60** (χ²/N = **1.2906**, reproducing the published header `Chi_sq/N = 1.29`) vs no-CO₂ χ² = **911.66** (Δχ² = **789.05**); no-H₂O χ² = 927.43 (Δχ² = 804.82); no-cloud χ² = 599.35 (Δχ² = 476.75); PICASO 126.18 (χ²/N = 1.328 vs header 1.34); ATMO 130.44 (χ²/N = 1.388 vs header 1.39, N = 94); PHOENIX 2440.94 raw → **122.35** after a constant offset of −571.7 ppm (χ²/N = 1.3155, matching its header 1.316).

**Cross-check across reductions (3.7–4.9 μm, models interpolated to the FIREFLY grid):**

| Dataset | N | χ² full | χ² no-CO₂ | Δχ² | √Δχ² (σ) |
|---|---|---|---|---|---|
| EUREKA | 51 | 99.96 | 793.13 | 693.17 | 26.33 |
| FIREFLY | 51 | 85.02 | 873.24 | 788.22 | 28.08 |
| TIBERIUS | 51 | 51.24 | 265.01 | 213.76 | 14.62 |
| TSHIRT | 51 | 124.14 | 797.09 | 672.95 | 25.94 |
| Combined (conservative correlated error) | 51 | 73.80 | 699.21 | 625.41 | 25.01 |
| Combined (formal independent-reduction error) | 51 | 281.07 | 2649.18 | 2368.11 | 48.66 |

**Verdict: `co2_band_detected_characterisation_of_known_planet`.** All four reductions show a coherent ~1,000 ppm bump at 4.2–4.4 μm (combined 1,035 ± 61 ppm, 17.0σ with the conservative correlated error). The full ScCHIMERA model is strongly preferred over the same model without CO₂: Δχ² = 788.2 (≈28.1σ), ΔBIC = 788.2 in the CO₂ window, and Δχ² = 789.1 over the full range. Removing H₂O is nearly harmless inside the CO₂ window (Δχ² = 56.7) but catastrophic across the full PRISM range (Δχ² = 804.8), so the 4.3 μm bump is CO₂-specific; PICASO and ATMO fit the window as well as ScCHIMERA, so the result does not depend on one model grid. Both negative controls are null (−0.9σ and +1.4σ). The recomputed full-range χ²/N = 1.2906 reproduces the published ScCHIMERA header value 1.29, validating the parsing and interpolation. These results independently reproduce, with a simpler and transparent diagnostic, the 2023 *Nature* CO₂ detection.

> Exact numbers are in `runs/jwst_followup/20261221T083628Z/results.json` and `reports/jwst_followup.md`.

## Evidence standard

Every external fact is an evidence item (`EV-JWST-0001`, ...) with the exact query URL / API request, the source registry entry (landing page, citation, DOI when verified), the UTC retrieval timestamp and HTTP status, a byte-exact copy of the raw response in `evidence_raw/` and its SHA-256, plus an excerpt, an interpretation of why it is evidence, and caveats. This run records **24 evidence items**:

- `EV-JWST-0001` NASA Exoplanet Archive TAP response (WASP-39 b row)
- `EV-JWST-0002` MAST CAOM response (20 JWST programme 1366 observations)
- `EV-JWST-0003` Zenodo record 6959427 metadata JSON
- `EV-JWST-0004` Zenodo archive bytes (375,091 bytes, MD5 verified, SHA-256 recorded)
- `EV-JWST-0005` README (units statement)
- `EV-JWST-0006`–`0009` the four reduction files (EUREKA, FIREFLY, TIBERIUS, TSHIRT)
- `EV-JWST-0010`–`0019` the ten model spectra (ScCHIMERA full + seven remove-one-gas/no-cloud, PICASO, ATMO, PHOENIX)
- `EV-JWST-0020`–`0024` pure citations: Nature 2023 CO₂ paper, 2024 benchmark paper, Zenodo 10161743 (1.7 GB, **not downloaded**), JWST mission overview, ERS programme 1366

All raw evidence files re-hash cleanly (`EvidenceStore.verify()`; 19 raw files, 0 mismatches). The archive MD5 is `578368eb0c86014462f109d1e8699693`; SHA-256 is `5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb`.

## Tests

`python -m pytest projects/jwst_followup/tests -q` → **21 passed**. Tests cover:

- format-aware parsing of all four reduction layouts (EUREKA ECSV with asymmetric errors, FIREFLY, TIBERIUS with bad-pixel exclusion, TSHIRT TSV), model-header metadata, zip junk filtering;
- band-depth metric on synthetic spectra: a Gaussian CO₂ bump (amplitude 1.2 × 10⁻³, σ = 0.09 μm) injected at 4.3 μm is recovered at >8σ, a flat spectrum gives zero, and the negative-control windows stay null; uncovered windows raise;
- interpolation without extrapolation and inverse-variance spectrum combination (formal vs conservative correlated error);
- χ²/Δχ²/BIC model comparison: injected bump → full model preferred (Δχ² > 50, √Δχ² > 7); no bump → no-CO₂ model preferred; BIC formula and equal-k ΔBIC invariance; constant-offset χ²;
- plotting to PNG;
- optional cached-real-data test (runs because the Zenodo archive is cached): point counts 94/95/225/67, CO₂ band Δ = 1,032 ppm at 18.0σ for FIREFLY, Δχ² = 788.2 in the window, full-range χ²/N = 1.29.

## Limitations and caveats

- **Not a retrieval.** Band-depth diagnostic plus fixed published model comparison; no abundances, T–P profile, clouds or stellar contamination are inferred. The equivalent √Δχ² is an effect size, not a calibrated Bayesian evidence.
- **Fixed models, not fits.** Published spectra are used as-is (k = 0); remove-one-gas models are self-consistent recomputations, not subtractions. The full model has χ²/N = 1.67 inside 3.7–4.9 μm, so formal FIREFLY errors are slightly optimistic or ~100 ppm of model mismatch remains.
- **Correlated reductions.** All four reductions analyse the same JWST NIRSpec PRISM observation and share photon noise/systematics. The combined formal error (65 ppm per point; 33σ on the band) is optimistic; the headline uses the conservative correlated error (17σ). They are not four independent detections.
- **Interpolation and grid choices.** EUREKA/TIBERIUS/TSHIRT are linearly interpolated onto the FIREFLY grid for the combined spectrum and cross-checks; the full ScCHIMERA model is interpolated from its native 217-point grid; the last FIREFLY bin is very wide (0.327 μm).
- **Window choice.** Windows were fixed a priori and not optimised. The red continuum contains CO absorption at ~4.6 μm, raising the baseline (~430 ppm above the blue window) and making the CO₂ excess estimate conservative.
- **No stellar/instrumental modelling here.** Limb darkening, unocculted spots/faculae (stellar contamination), clouds/hazes, spot-crossing and instrument systematics are treated only as far as the published reductions/models handle them.
- **TIBERIUS flags and EUREKA errors.** 18 bad-pixel-flagged TIBERIUS points are excluded; EUREKA's asymmetric errors are symmetrised.
- **PHOENIX caveat.** Its wavelength column is labelled "Angstrom" but the values are on the micron FIREFLY grid, and the tabulated spectrum sits ~572 ppm above the data; it only matches its published χ² after a constant offset and is not directly ranked.
- **Only the PRISM archive is analysed.** NIRISS/SOSS, NIRCam/GRISM and NIRSpec/G395H spectra exist (listed in MAST) but are not analysed. The 2024 benchmark reanalysis (Carter et al. 2024; Zenodo 10161743, ~1.7 GB) is the current best combined four-instrument spectrum and is **cited only, not downloaded**.
- **Archive and literature limits.** NEA parameters are literature composites; MAST CAOM lists observations only and no large FITS files were downloaded; literature citations were not downloaded as full texts.
- **Characterisation, not discovery.** WASP-39 b was discovered by SuperWASP; this run reproduces and diagnoses a known atmospheric feature in public JWST data.
