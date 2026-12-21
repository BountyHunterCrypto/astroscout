# JWST exoplanet atmosphere follow-up — the 4.3 μm CO2 band in the transmission spectrum of WASP-39 b (ERS programme 1366, NIRSpec PRISM)

**Project:** `jwst_followup` · **Run:** `runs/jwst_followup/20261221T095750Z` · **Generated (UTC):** 2026-12-21T14:53:24Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

Four published reductions of the JWST NIRSpec PRISM transmission spectrum of the known hot Jupiter **WASP-39 b** (Zenodo 6959427; ERS programme 1366) all show a ~1,000 ppm absorption bump at **4.2-4.4 μm**. In the combined spectrum the CO2 band depth is **1,035 ± 61 ppm** above the adjacent continuum (3.9-4.1 + 4.5-4.7 μm), a **17.0σ** excess with the conservative correlated-reduction error; the individual reductions give 920-1052 ppm (14.3-19.7σ). A published remove-one-gas model comparison on the FIREFLY reduction over 3.7-4.9 μm gives **χ² = 85.02** for the full ScCHIMERA model versus **χ² = 873.24** for the same model without CO2 (N = 51): **Δχ² = 788.2 (≈28.1σ), ΔBIC = 788.2**, strongly preferring the model that contains CO2. Over the full PRISM range the full model has χ²/N = 1.29 (reproducing the published header value 1.29) versus χ² = 911.7 for no-CO2 (Δχ² = 789.1). Two negative-control windows show no comparable excess (-91 ± 98 ppm, -0.9σ at 4.95-5.15 μm; +62 ± 44 ppm, +1.4σ at 3.50-3.70 μm). This is **atmospheric characterisation of a known planet** (discovered by SuperWASP), not a planet discovery, and the band-depth/model-comparison diagnostic is **not a full atmospheric retrieval**.

## Findings at a glance

| Quantity | Result | Reference / comparison | Notes |
| --- | --- | --- | --- |
| Spectra analysed | 4 reductions: EUREKA (94), FIREFLY (95), TIBERIUS (225 good of 243), TSHIRT (67) | Zenodo 6959427; common grid 95 points, 3.014-5.548 μm | 3.0-5.3 μm NIRSpec PRISM; TIBERIUS bad-pixel flags excluded |
| CO2 band excess depth (4.20-4.40 μm vs 3.90-4.10 + 4.50-4.70 μm) | 1,035 ± 61 ppm (17.0σ), combined conservative error | per reduction: 920-1052 ppm (14.3-19.7σ) | band mean 22,365 ppm vs continuum 21,331 ppm |
| Model comparison in 3.7-4.9 μm (FIREFLY, N=51) | χ²(full) = 85.02 vs χ²(no-CO2) = 873.24 | Δχ² = 788.2 (≈28.1σ); ΔBIC = 788.2 | fixed published models, k = 0; full model preferred |
| Full-range model comparison (3.01-5.55 μm, N=95) | χ²(full) = 122.60 (χ²/N = 1.29) vs χ²(no-CO2) = 911.66 | Δχ² = 789.1; header χ²/N = 1.29 | χ²/N reproduces the published ScCHIMERA header |
| Negative control: 4.95-5.15 μm vs 4.75-4.90 + 5.18-5.28 μm | -91 ± 98 ppm (-0.93σ) | all reductions within ±1.7σ | no excess: method not trivially positive |
| Negative control: 3.50-3.70 μm vs 3.30-3.45 + 3.75-3.90 μm | +62 ± 44 ppm (+1.41σ) | all reductions within ±1.7σ | featureless window; consistent with zero |
| Verdict | CO2 4.3 μm band detected in WASP-39 b's NIRSpec PRISM transmission spectrum; full model strongly preferred over no-CO2 | Consistent with the 2023 Nature CO2 paper; 2024 benchmark only cited | Atmospheric characterisation of a known planet, not a new planet discovery; not a full retrieval |

## Target and archive parameters

| Field | Value (NASA Exoplanet Archive pscomppars) |
| --- | --- |
| Planet / host | WASP-39 b / WASP-39 |
| RA, Dec (deg) | 217.3266477, -3.4444994 |
| Orbital period P (d) | 4.0552941 |
| Transit depth pl_trandep | 2.34348052 % = 23,434.8 ppm |
| Radius ratio pl_ratror | 0.1457 -> (Rp/Rs)^2 = 0.021228 = 21,228 ppm |
| Transit duration (h) | 2.8032 |
| Planet radius (R_earth) | 14.336311 |
| Stellar radius (R_sun) / Teff (K) | 0.939 / 5485.0 |
| V magnitude | 12.095 |
| Discovery facility / method | SuperWASP / Transit |
| Known planets in system (sy_pnum) | 1 |

Evidence: [EV-JWST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json) (pscomppars, queried via TAP). The archive transit depth (23,435 ppm) and the squared radius ratio (21,228 ppm) are literature composites from different fits; the NIRSpec PRISM spectrum's continuum (~21,200-21,400 ppm) lies between them. **WASP-39 b was discovered by SuperWASP from the ground**; JWST's role is follow-up atmospheric characterisation, not planet discovery.

## JWST programme 1366 observations from MAST

MAST CAOM (`Mast.Caom.Filtered`, obs_collection=JWST, proposal_id=1366) returns **20 observations**: MIRI/SLITLESS (1), NIRCAM/GRISM (1), NIRCAM/IMAGE (8), NIRISS/SOSS (4), NIRSPEC/SLIT (6); targets WASP-18 (2), WASP-39 (17), WASP-43 (1).

| obs_id | Target | Instrument | t_exptime (s) | Type | dataURL |
| --- | --- | --- | --- | --- | --- |
| jw01366-o002_t001_nircam_f322w2-grismr-subgrism256 | WASP-39 | NIRCAM/GRISM | 29080.424 | timeseries | mast:JWST/product/jw01366-o002_t001_nircam_f322w2-grismr-subgrism256_x1dints.fits |
| jw01366021001_04102_00001-seg001_nis | WASP-18 | NIRISS/SOSS | 99.63 | timeseries | mast:JWST/product/jw01366021001_04102_00001-seg001_nis_rateints.fits |
| jw01366001001_04102_00001-seg001_nis | WASP-39 | NIRISS/SOSS | 494.46 | timeseries | mast:JWST/product/jw01366001001_04102_00001-seg001_nis_rateints.fits |
| jw01366-o003_t001_nirspec_f290lp-g395h-s1600a1-sub2048 | WASP-39 | NIRSPEC/SLIT | 176160.6 | timeseries | mast:JWST/product/jw01366-o003_t001_nirspec_f290lp-g395h-s1600a1-sub2048_x1dints.fits |
| jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512 | WASP-39 | NIRSPEC/SLIT | 97248.8 | timeseries | mast:JWST/product/jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512_x1dints.fits |
| jw01366004001_04101_00001-seg002_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg002_nrs2_rateints.fits |
| jw01366004001_04101_00001-seg001_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg001_nrs2_rateints.fits |
| jw01366004001_04101_00001-seg003_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg003_nrs2_rateints.fits |
| jw01366004001_04101_00001-seg004_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg004_nrs2_rateints.fits |
| jw01366-o001_t001_niriss_clear-gr700xd-substrip256 | WASP-39 | NIRISS/SOSS | 106210.008 | timeseries | mast:JWST/product/jw01366-o001_t001_niriss_clear-gr700xd-substrip256_x1dints.fits |
| jw01366-o021_t003_niriss_clear-gr700xd-substrip96 | WASP-18 | NIRISS/SOSS | 108397.44 | timeseries | mast:JWST/product/jw01366-o021_t003_niriss_clear-gr700xd-substrip96_x1dints.fits |
| jw01366-o011_t002_miri_p750l-slitlessprism | WASP-43 | MIRI/SLITLESS | 952708.4399999998 | timeseries | mast:JWST/product/jw01366-o011_t002_miri_p750l-slitlessprism_x1dints.fits |
| jw01366002001_04103_00001-seg003_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg003_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg002_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg002_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg001_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg001_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg004_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg004_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg002_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg002_nrca3_rateints.fits |
| jw01366002001_04103_00001-seg001_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg001_nrca3_rateints.fits |
| jw01366002001_04103_00001-seg003_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg003_nrca3_rateints.fits |
| jw01366002001_04103_00001-seg004_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.424 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg004_nrca3_rateints.fits |

The WASP-39 b NIRSpec PRISM observation is `jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512` (t_exptime = 97248.8 s total, delivered as four segment files of 24,312.2 s each). These are level-2 rateints products; the large `*_x1dints.fits` files (100+ MB) were **not** downloaded. The reduced spectra analysed here come from the compact Zenodo 6959427 archive. Evidence: [EV-JWST-0002](https://mast.stsci.edu/api/v0/invoke) (CAOM response), [EV-JWST-0024](https://www.stsci.edu/jwst/science-execution/program-information?id=1366) (programme citation).

## Data provenance and checksums (Zenodo 6959427)

- **Record:** [Data & model products from "Identification of carbon dioxide in an exoplanet atmosphere"](https://zenodo.org/records/6959427) — DOI [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427) — evidence [EV-JWST-0003](https://zenodo.org/api/records/6959427)
- **Archive file:** `JWST_ERS_1st_LOOK_PAPER_DATA.zip`, 375,091 bytes
- **MD5:** `578368eb0c86014462f109d1e8699693` (verified against the Zenodo record checksum `578368eb0c86014462f109d1e8699693` and the expected size 375,091 bytes) — evidence [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- **SHA-256 (computed here):** `5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb`
- **README units:** *"Wavelength units for the above files are in microns, transit depth is in \"absolute\" (Rp/Rs)^2 (e.g., not ppm nor percent)."* — evidence [EV-JWST-0005](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)

The archive also contains `data-behind-figure1.csv` (light curves behind the paper's Figure 1), which is not used here. macOS resource-fork (`__MACOSX/`, `._*`) and `.DS_Store` entries are ignored. Each file used is extracted to `artifacts/extracted/` and stored byte-exact in the evidence register:

| Extracted file (in artifacts/extracted/) | Kind | Points | Bytes | SHA-256 (short) | Evidence |
| --- | --- | --- | --- | --- | --- |
| TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt | transmission spectrum | 94 | 10,653 | 18ab790d131d28f4 | EV-JWST-0006 |
| TRANSMISSION_SPECTRA_DATA/FIREFLY_REDUCTION.txt | transmission spectrum | 95 | 7,833 | 83e5e45d5867f1ab | EV-JWST-0007 |
| TRANSMISSION_SPECTRA_DATA/TIBERIUS_REDUCTION.txt | transmission spectrum | 225 | 7,357 | 1025b98443d870a7 | EV-JWST-0008 |
| TRANSMISSION_SPECTRA_DATA/TSHIRT_REDUCTION.txt | transmission spectrum | 67 | 2,015 | 5b789c6558209ca9 | EV-JWST-0009 |
| MODEL_FITS/ScCHIMERA_MODEL.txt | model spectrum | 217 | 10,985 | 45d014400577a520 | EV-JWST-0010 |
| MODEL_FITS/ScCHIMERA_MODEL_noCO2.txt | model spectrum | 95 | 4,778 | 7d41ab15efb4350e | EV-JWST-0011 |
| MODEL_FITS/ScCHIMERA_MODEL_noH2O.txt | model spectrum | 95 | 4,778 | 759c9bf54f5a6dd3 | EV-JWST-0012 |
| MODEL_FITS/ScCHIMERA_MODEL_noCO.txt | model spectrum | 95 | 4,778 | 7185d9a6cdad35fc | EV-JWST-0013 |
| MODEL_FITS/ScCHIMERA_MODEL_noCH4.txt | model spectrum | 95 | 4,778 | 881b0ed401f714c1 | EV-JWST-0014 |
| MODEL_FITS/ScCHIMERA_MODEL_noH2S.txt | model spectrum | 95 | 4,778 | e384f355bf77b2f3 | EV-JWST-0015 |
| MODEL_FITS/ScCHIMERA_MODEL_noCloud.txt | model spectrum | 95 | 4,778 | f0542e25f98a643f | EV-JWST-0016 |
| MODEL_FITS/PICASO_MODEL.txt | model spectrum | 95 | 4,901 | b24416fdef57135a | EV-JWST-0017 |
| MODEL_FITS/ATMO_MODEL.txt | model spectrum | 95 | 3,451 | d35313f3f3cc8136 | EV-JWST-0018 |
| MODEL_FITS/PHOENIX_MODEL.txt | model spectrum | 93 | 4,151 | 7dbb7b3c1057259e | EV-JWST-0019 |

The archive checksum, the extracted-file hashes and the evidence-register hashes can be re-verified from `evidence.json` without network access.

## Methods

**Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds.

**Units: (Rp/Rs)^2 and ppm.** Transmission spectra are commonly tabulated as (Rp/R*)^2, the wavelength-dependent ratio of planet to stellar area, or equivalently as transit depth in parts per million (1% = 10,000 ppm). For WASP-39 b, (Rp/R*)^2 is ~0.014 (1.4%, 14,000 ppm) in the optical and varies by hundreds of ppm across infrared absorption bands. The absolute level is set by the planet's radius at the reference pressure; the wavelength-dependent shape carries the atmospheric information. All spectra in the Zenodo archive are tabulated as absolute (Rp/Rs)^2; we multiply by 10^6 to quote ppm and never mix in the archive's percent-valued transit depth.

**The 4.3 μm CO2 band and the band-depth metric.** CO2 has a strong fundamental asymmetric-stretch absorption band centred near 4.3 micron. In WASP-39 b's JWST NIRSpec PRISM spectrum the 4.3 micron region shows a clear bump in transit depth of several hundred ppm above the surrounding continuum, which is the basis of the 2023 Nature paper reporting the first unambiguous detection of CO2 in an exoplanet atmosphere. A 'remove-one-gas' model spectrum computed without CO2 (included in the Zenodo archive) provides a direct visual and statistical comparison. For a spectrum with depths y_i and errors σ_i, the mean depth in a window is the inverse-variance weighted mean Σ(y_i/σ_i²)/Σ(1/σ_i²) with error (Σ 1/σ_i²)^(-1/2). The CO2 band metric is Δ = <y>_[4.20,4.40] − <y>_continuum, where the continuum is the inverse-variance weighted combination of the blue window [3.90,4.10] μm and the red window [4.50,4.70] μm. The uncertainty is the quadrature sum of the band and continuum errors and σ = Δ/σ_Δ. All three CO2 windows are covered by every reduction. Two negative controls use the same recipe: a smooth long-wavelength region (band [4.95,5.15], continuum [4.75,4.90] + [5.18,5.28] μm) and a featureless short-wavelength window (band [3.50,3.70], continuum [3.30,3.45] + [3.75,3.90] μm).

**Common grid and combination.** The four reductions are on different wavelength grids. Because the remove-one-gas models are tabulated on the 95-point FIREFLY grid (3.014-5.548 μm), we adopt that grid for the combined spectrum and the model comparison; EUREKA, TIBERIUS and TSHIRT are linearly interpolated onto it (no extrapolation; points outside a reduction's coverage are dropped). The combined depth is the inverse-variance weighted mean of the available reductions. Because the four reductions reduce the *same* JWST observation, their errors are correlated; the headline combined error is therefore the weighted mean of the individual sigmas (no 1/√N improvement). The textbook formal error (Σ1/σ_i²)^(-1/2) is also reported to show how optimistic it would be. Band metrics for individual reductions are computed on their native grids.

**Model comparison: χ², Δχ² and BIC.** Given data points y_i with uncertainties sigma_i and a model m_i, chi-square = sum((y_i - m_i)^2 / sigma_i^2). The Bayesian Information Criterion BIC = chi-square + k ln(N) penalises model complexity (k parameters, N points). When comparing a full model with a model in which one gas has been removed (same number of parameters), a lower chi-square for the full model is evidence that the gas is required; AstroScout reports Delta chi-square = chi2(no-gas) - chi2(full) and the corresponding significance. This is a model-comparison diagnostic, not a full Bayesian retrieval. Here the published model spectra are used as fixed predictions (k = 0 free parameters fitted to the data). χ² = Σ((y_i − m_i)/σ_i)² is evaluated on the FIREFLY reduction in the CO2 window 3.7-4.9 μm (N = 51) and over the full PRISM range 3.0-5.6 μm (N = 95, except PHOENIX N = 93). The full ScCHIMERA model (native grid 2.805-6.643 μm) is linearly interpolated onto the data wavelengths. Δχ² = χ²(no-CO2) − χ²(full); with equal k, ΔBIC = Δχ², and √Δχ² is quoted as the equivalent Gaussian significance. The same comparison is repeated for each reduction and the combined spectrum as a cross-check.

**JWST's role.** JWST has a small field of view and is heavily oversubscribed; it is not used to blindly search for transiting planets. Its exoplanet role is to characterise planets already found by surveys such as TESS, Kepler, WASP and K2 -- measuring transmission/emission spectra, phase curves and eclipse mapping. The AstroScout JWST pipeline therefore cross-matches a known planet and analyses its public JWST spectra rather than claiming new planet discoveries.

## Results — transmission spectra parsed

| Reduction | Format | Coverage (μm) | Points used | Bad-pixel flags excluded | SHA-256 (short) | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| EUREKA | eureka_ecsv | 3.0085-5.2880 | 94 | 0 | 18ab790d131d | EV-JWST-0006 |
| FIREFLY | firefly | 3.0139-5.5476 | 95 | 0 | 83e5e45d5867 | EV-JWST-0007 |
| TIBERIUS | tiberius | 3.0007-5.3405 | 225 | 18 | 1025b98443d8 | EV-JWST-0008 |
| TSHIRT | tshirt | 3.0170-5.4650 | 67 | 0 | 5b789c655820 | EV-JWST-0009 |

All four reductions span the CO2 band and both continuum windows (3.9-4.7 μm). TIBERIUS has 18 points flagged as bad pixel columns, which are excluded; EUREKA's asymmetric errors are symmetrised. On the 95-point FIREFLY grid, EUREKA covers 92 points, TIBERIUS and TSHIRT 93 points and FIREFLY all 95 (the last FIREFLY bin at 5.548 μm is 0.327 μm wide).

## Results — CO2 band depth (4.20-4.40 μm vs 3.90-4.10 + 4.50-4.70 μm)

| Dataset | Band mean (ppm) | Continuum (ppm) | Δ depth (ppm) | Δ err (ppm) | Significance σ | N band/cont |
| --- | --- | --- | --- | --- | --- | --- |
| EUREKA | 22,344 | 21,320 | 1,024 | 52 | +19.68 | 9/17 |
| FIREFLY | 22,400 | 21,369 | 1,032 | 57 | +17.98 | 7/18 |
| TIBERIUS | 22,376 | 21,325 | 1,052 | 67 | +15.78 | 19/36 |
| TSHIRT | 22,276 | 21,356 | 920 | 64 | +14.27 | 6/11 |
| Combined (conservative correlated error) | 22,365 | 21,331 | 1,035 | 61 | +17.04 | 7/18 |
| Combined (formal independent-reduction error) | 22,365 | 21,329 | 1,036 | 31 | +33.25 | 7/18 |

The band mean depth is 22,365 ppm versus a continuum of 21,331 ppm in the combined spectrum, an excess of **+1035 ± 61 ppm (17.0σ)** using the conservative correlated-reduction error. Each reduction on its native grid gives a consistent excess between 920 and 1052 ppm (14.3-19.7σ): EUREKA +1024 ± 52 ppm (19.7σ); FIREFLY +1032 ± 57 ppm (18.0σ); TIBERIUS +1052 ± 67 ppm (15.8σ); TSHIRT +920 ± 64 ppm (14.3σ). Treating the four reductions as independent measurements would shrink the combined error to 31 ppm (33.3σ), which is optimistic because they share the same JWST data. The red continuum window is ~430 ppm deeper than the blue window (CO absorption at 4.6 μm and a rising continuum), which raises the baseline and makes the CO2 excess estimate conservative. Evidence: [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content) (archive), [EV-JWST-0006](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content) (EUREKA), [EV-JWST-0007](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content) (FIREFLY), [EV-JWST-0008](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content) (TIBERIUS), [EV-JWST-0009](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content) (TSHIRT).

## Results — negative control windows

| Dataset | Control 4.95-5.15 μm Δ (ppm) | σ | Control 3.50-3.70 μm Δ (ppm) | σ |
| --- | --- | --- | --- | --- |
| EUREKA | -68.3 +/- 78.7 | -0.87 | +33.4 +/- 44.0 | +0.76 |
| FIREFLY | -65.2 +/- 87.4 | -0.75 | +20.2 +/- 44.0 | +0.46 |
| TIBERIUS | -22.5 +/- 103.2 | -0.22 | +70.5 +/- 44.3 | +1.59 |
| TSHIRT | -166.8 +/- 98.4 | -1.70 | +92.1 +/- 56.4 | +1.63 |
| Combined (conservative) | -90.7 +/- 97.6 | -0.93 | +61.7 +/- 43.9 | +1.41 |

Neither control window shows a significant excess in any reduction: for the long-wavelength control (4.95-5.15 μm) the combined value is -91 ± 98 ppm (-0.93σ) and every reduction lies within ±1.7σ; for the featureless short-wavelength control (3.50-3.70 μm) the combined value is +62 ± 44 ppm (+1.41σ). The same estimator that returns ~15-20σ at 4.3 μm returns values consistent with zero elsewhere, so the detection is not an artefact of a trivially positive method. (The long-wavelength region is dominated by smooth H2O absorption that varies slowly with wavelength, so it has little band-vs-adjacent-continuum contrast even though H2O is present.)

## Results — model comparison (χ², Δχ², BIC)

**CO2 window 3.7-4.9 μm, FIREFLY reduction, N = 51.**

| Model | χ² | χ²/N | Δχ² vs full | √Δχ² (σ) | ΔBIC vs full | N |
| --- | --- | --- | --- | --- | --- | --- |
| ScCHIMERA full | 85.02 | 1.67 | +0.00 | 0.00 | +0.00 | 51 |
| ScCHIMERA no-CO2 | 873.24 | 17.12 | +788.22 | 28.08 | +788.22 | 51 |
| ScCHIMERA no-H2O | 141.70 | 2.78 | +56.68 | 7.53 | +56.68 | 51 |
| ScCHIMERA no-CO | 99.71 | 1.96 | +14.69 | 3.83 | +14.69 | 51 |
| ScCHIMERA no-CH4 | 90.99 | 1.78 | +5.96 | 2.44 | +5.96 | 51 |
| ScCHIMERA no-H2S | 112.64 | 2.21 | +27.61 | 5.25 | +27.61 | 51 |
| ScCHIMERA no-cloud | 343.63 | 6.74 | +258.60 | 16.08 | +258.60 | 51 |
| PICASO | 85.28 | 1.67 | +0.26 | 0.51 | +0.26 | 51 |
| ATMO | 85.38 | 1.67 | +0.36 | 0.60 | +0.36 | 51 |
| PHOENIX | 962.19 | 18.87 | +877.17 | 29.62 | +877.17 | 51 |

**Full PRISM range 3.01-5.55 μm, FIREFLY reduction.**

| Model | χ² | χ²/N | Δχ² vs full | N |
| --- | --- | --- | --- | --- |
| ScCHIMERA full | 122.60 | 1.29 | +0.00 | 95 |
| ScCHIMERA no-CO2 | 911.66 | 9.60 | +789.05 | 95 |
| ScCHIMERA no-H2O | 927.43 | 9.76 | +804.82 | 95 |
| ScCHIMERA no-CO | 140.07 | 1.47 | +17.46 | 95 |
| ScCHIMERA no-CH4 | 128.88 | 1.36 | +6.27 | 95 |
| ScCHIMERA no-H2S | 164.96 | 1.74 | +42.35 | 95 |
| ScCHIMERA no-cloud | 599.35 | 6.31 | +476.75 | 95 |
| PICASO | 126.18 | 1.33 | +3.58 | 95 |
| ATMO | 130.44 | 1.39 | +7.84 | 94 |
| PHOENIX | 2440.94 | 26.25 | +2318.34 | 93 |

The full ScCHIMERA model is strongly preferred over the no-CO2 model: **Δχ² = 788.22 (≈28.08σ) and ΔBIC = 788.22** in the CO2 window, and Δχ² = 789.05 over the full range. With k = 0 for both fixed models, ΔBIC = Δχ²; assigning the same non-zero k to both would not change ΔBIC. Removing H2O barely changes the fit inside the CO2 window (χ² = 141.70, Δχ² = 56.68) but is catastrophic over the full range (χ² = 927.43, Δχ² = 804.82), which is exactly the signature expected if the 4.3 μm bump is CO2 while H2O shapes the rest of the PRISM spectrum. Removing clouds gives χ² = 343.63 (Δχ² = 258.60) in the window; removing CO, CH4 and H2S costs much less (Δχ² = 14.69, 5.96, 27.61). PICASO (χ² = 85.28) and ATMO (χ² = 85.38) fit the window as well as the full ScCHIMERA model (χ² = 85.02), so the CO2 detection is robust to the model grid.

**Cross-check across reductions (3.7-4.9 μm, models interpolated to the FIREFLY grid):**

| Dataset (3.7-4.9 μm) | N | χ² full | χ² no-CO2 | Δχ² | √Δχ² (σ) |
| --- | --- | --- | --- | --- | --- |
| EUREKA | 51 | 99.96 | 793.13 | 693.17 | 26.33 |
| FIREFLY | 51 | 85.02 | 873.24 | 788.22 | 28.08 |
| TIBERIUS | 51 | 51.24 | 265.01 | 213.76 | 14.62 |
| TSHIRT | 51 | 124.14 | 797.09 | 672.95 | 25.94 |
| Combined (conservative correlated error) | 51 | 73.80 | 699.21 | 625.41 | 25.01 |
| Combined (formal independent-reduction error) | 51 | 281.07 | 2649.18 | 2368.11 | 48.66 |

**Validation against published model headers (full range):**

| Model | Header χ²/N (published) | Recomputed χ²/N (full range) | N |
| --- | --- | --- | --- |
| ScCHIMERA full | 1.29 | 1.291 | 95 |
| PICASO | 1.34 | 1.328 | 95 |
| ATMO | 1.39 | 1.388 | 94 |

The recomputed full-range χ²/N of the full ScCHIMERA model (1.2906) reproduces the value quoted in the model header (1.29), confirming that the parsing and interpolation are faithful. The PHOENIX model is tabulated -572 ppm above the FIREFLY data (raw χ² = 2440.9); after a single constant offset its χ² is 122.35 (χ²/N = 1.316, matching its header 1.316), so it is not ranked without a zero-point correction. Note that the full model's χ²/N inside the narrow window is 1.67, indicating that the formal FIREFLY errors are slightly optimistic or that ~100 ppm of model mismatch remains.

![WASP-39 b NIRSpec PRISM transmission spectrum with full and no-CO2 models](artifacts/wasp39b_transmission_co2.png)

*Figure: `artifacts/wasp39b_transmission_co2.png` — individual reductions (faint), combined spectrum with conservative error bars (black), full ScCHIMERA model (red), no-CO2 model (blue dashed), shaded 4.2-4.4 μm band; lower panel: residuals relative to the full and no-CO2 models.*

## Interpretation for astronomers

- **A coherent ~1,000 ppm bump at 4.3 μm.** All four published reductions of the JWST NIRSpec PRISM spectrum of WASP-39 b show a band depth excess of 920-1,052 ppm at 14.3-19.7σ (native grids); the combined spectrum gives 1035 ± 61 ppm (17.0σ) with the conservative correlated-reduction error. This is the 4.3 μm CO2 absorption band.
- **The bump requires CO2 in the model comparison.** On the FIREFLY reduction in 3.7-4.9 μm, the full ScCHIMERA model fits with χ² = 85.0 (N = 51) while the same model without CO2 gives χ² = 873.2: Δχ² = 788.2 (≈28.1σ), ΔBIC = 788.2. The full-range comparison agrees (Δχ² = 789.1), and every reduction individually prefers the full model (Δχ² = 214-788).
- **The signal is specific, not generic.** Removing H2O is nearly harmless inside the CO2 window (Δχ² = 56.7) but catastrophic across the full PRISM range (Δχ² = 804.8), so the 4.3 μm feature is not an H2O artefact. Removing clouds costs Δχ² = 258.6; removing CO, CH4 or H2S costs much less. PICASO and ATMO reproduce the window as well as ScCHIMERA, so the conclusion does not hinge on one model grid. The two negative-control windows are null (-0.9σ and +1.4σ).
- **Consistency with the literature.** These numbers independently reproduce, with a transparent and much simpler diagnostic, the 2023 Nature result that WASP-39 b's transmission spectrum contains a CO2 absorption band at 4.3 μm. The published ScCHIMERA header χ²/N = 1.29 is recovered exactly from the archived files.
- **What this is not.** It is not a retrieval: no abundances, temperature-pressure profile, cloud properties or stellar-contamination parameters are inferred, and no new planet or new atmospheric species is claimed. The current best combined four-instrument (0.5-5.2 μm) spectrum is the 2024 Carter et al. benchmark, which is cited here but not downloaded or analysed.

## Limitations and caveats

- **Not a retrieval.** The analysis is a band-depth diagnostic plus a comparison of fixed published model spectra. It does not fit abundances, a temperature-pressure profile, clouds or stellar contamination; the equivalent Gaussian √Δχ² is an effect size, not a calibrated Bayesian evidence.
- **Fixed models, not fits.** The ScCHIMERA/PICASO/ATMO/PHOENIX spectra are published best fits used as-is (k = 0). Remove-one-gas spectra are self-consistent recomputations, not linear subtractions. The full model has χ²/N = 1.67 inside 3.7-4.9 μm, so the formal FIREFLY errors are slightly optimistic or ~100 ppm of model mismatch remains.
- **Correlated reductions.** All four reductions analyse the same JWST NIRSpec PRISM observation and share photon noise and systematics. The combined formal error (65 ppm per point; 33σ on the band) is optimistic; the headline uses the conservative correlated-reduction error (17σ on the band). Either way, the reductions are not four independent detections.
- **Interpolation and grid choices.** EUREKA, TIBERIUS and TSHIRT are linearly interpolated onto the 95-point FIREFLY grid for the combined spectrum and cross-checks (92, 93 and 93 of 95 points in range). The full ScCHIMERA model is interpolated from its native 217-point grid. The last FIREFLY bin is very wide (0.327 μm).
- **Window choice.** The 4.2-4.4 μm band and the 3.9-4.1 / 4.5-4.7 μm continuum windows were fixed a priori and not optimised. The red continuum contains CO absorption at ~4.6 μm, which raises the baseline and makes the CO2 excess estimate conservative.
- **No stellar or instrumental modelling here.** Stellar limb darkening, unocculted starspots/faculae (stellar contamination), clouds/hazes, spot-crossing and instrument systematics are treated only as far as the published reductions and models handle them; stellar contamination can dilute or mimic features in transmission spectra.
- **TIBERIUS flags and EUREKA errors.** 18 TIBERIUS points flagged as bad pixel columns are excluded; EUREKA's asymmetric errors are symmetrised. Different treatments could shift individual reduction metrics slightly.
- **PHOENIX model caveat.** The PHOENIX file labels its wavelength column 'Angstrom' although the values are microns, and its tabulated spectrum sits ~572 ppm above the FIREFLY data; it only matches its published χ² after a constant offset and is not directly ranked.
- **Only the PRISM archive is analysed.** NIRISS/SOSS, NIRCam/GRISM and NIRSpec/G395H spectra of WASP-39 b exist (and appear in the MAST listing) but are not analysed. The 2024 benchmark reanalysis (Carter et al. 2024; Zenodo 10161743, ~1.7 GB) is the current best combined spectrum and is cited only, not downloaded.
- **Archive and literature limits.** NASA Exoplanet Archive parameters are literature composites; MAST CAOM lists observations only and no large x1dints FITS files were downloaded; literature citations were not downloaded as full texts.
- **Characterisation, not discovery.** WASP-39 b was discovered by SuperWASP. This run reproduces and diagnoses a known atmospheric feature in public JWST data; it is not a planet or atmosphere discovery claim.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Gardner, J. P., Mather, J. C., Clampin, M., et al. (2006). *The James Webb Space Telescope*. Space Science Reviews 123, 485 | paper | [10.1007/s11214-006-8315-7](https://doi.org/10.1007/s11214-006-8315-7) |
| Bean, J. L., Stevenson, K. B., Batalha, N. M., et al. (2018). *The Transiting Exoplanet Community Early Release Science Program for JWST*. Publications of the Astronomical Society of the Pacific 130, 114402 | paper | [10.1088/1538-3873/aadbf3](https://doi.org/10.1088/1538-3873/aadbf3) |
| JWST Transiting Exoplanet Community Early Release Science Team (2022). *Data & model products from 'Identification of carbon dioxide in an exoplanet atmosphere'*. Zenodo dataset, record 6959427 | data | [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427) |
| JWST Transiting Exoplanet Community Early Release Science Team (2023). *Identification of carbon dioxide in an exoplanet atmosphere*. Nature 614, 649 | paper | [10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w) |
| Carter, A. L., May, E. M., Espinoza, N., et al. (2024). *A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b*. Nature Astronomy 8, 1008 | paper | [10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x) |
| Carter, A. L., May, E. M., Espinoza, N., et al. (2024). *Products and Models for 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'*. Zenodo dataset, record 10161743 (1.7 GB; cited, not downloaded) | data | [10.5281/zenodo.10161743](https://doi.org/10.5281/zenodo.10161743) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| 4.2-4.4 micron CO2 absorption band detected in the WASP-39 b NIRSpec PRISM transmission spectrum | JWST Transiting Exoplanet Community ERS Team 2023 ([10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w)); Rustamkulov et al. 2023 ([10.1038/s41586-022-05677-y](https://doi.org/10.1038/s41586-022-05677-y)); JWST ERS Team 2022 (Zenodo 6959427) ([10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)) |
| Full ScCHIMERA model preferred over the no-CO2 model (Delta chi2 / BIC) | JWST Transiting Exoplanet Community ERS Team 2023 ([10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w)); JWST ERS Team 2022 (Zenodo 6959427) ([10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)) |
| Consistency across independent reductions and comparison with the four-instrument benchmark | Carter et al. 2024 ([10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x)); Feinstein et al. 2023 ([10.1038/s41586-022-05674-1](https://doi.org/10.1038/s41586-022-05674-1)); Alderson et al. 2023 ([10.1038/s41586-022-05591-3](https://doi.org/10.1038/s41586-022-05591-3)); Ahrer et al. 2023 ([10.1038/s41586-022-05590-4](https://doi.org/10.1038/s41586-022-05590-4)); Carter et al. 2024 (Zenodo 10161743) ([10.5281/zenodo.10161743](https://doi.org/10.5281/zenodo.10161743)) |
| Transmission spectroscopy method and (Rp/R*)^2 units; JWST as follow-up/characterisation | Bean et al. 2018 ([10.1088/1538-3873/aadbf3](https://doi.org/10.1088/1538-3873/aadbf3)); Gardner et al. 2006 ([10.1007/s11214-006-8315-7](https://doi.org/10.1007/s11214-006-8315-7)); JWST Transiting Exoplanet Community ERS Team 2023 ([10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w)) |
| WASP-39 b is a known transiting planet (discovery reference) | Faedi et al. 2011 ([10.1051/0004-6361/201116671](https://doi.org/10.1051/0004-6361/201116671)); NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/)** — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute · API: `https://mast.stsci.edu/api/v0/invoke`
  - *Note:* API requests are JSON POSTs to /api/v0/invoke with {'request': <json string>}. Product files are fetched from https://mast.stsci.edu/api/v0.1/Download/file?uri=<dataURL>.
- **[JWST Transiting Exoplanet Community ERS programme 1366](https://www.stsci.edu/jwst/science-execution/program-information?id=1366)** — JWST Transiting Exoplanet Community Early Release Science Team; STScI program 1366 · API: `https://mast.stsci.edu/api/v0/invoke`
  - *Note:* MAST products for program 1366 are public immediately (ERS data have no proprietary period).
- **[James Webb Space Telescope mission overview (Gardner et al. 2006)](https://doi.org/10.1007/s11214-006-8315-7)** — Gardner, J. P. et al. 2006, Space Science Reviews 123, 485 · DOI: [10.1007/s11214-006-8315-7](https://doi.org/10.1007/s11214-006-8315-7)
- **[Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM)](https://zenodo.org/records/6959427)** — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo · DOI: [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427) · API: `https://zenodo.org/api/records/6959427`
- **['Identification of carbon dioxide in an exoplanet atmosphere' (Nature, 2023)](https://www.nature.com/articles/s41586-022-05269-w)** — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 · DOI: [10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w)
- **[Products and models for 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'](https://zenodo.org/records/10161743)** — Carter, A. L. et al. 2024, Nature Astronomy 8, 1008 -- data via Zenodo · DOI: [10.5281/zenodo.10161743](https://doi.org/10.5281/zenodo.10161743)
- **['A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' (Nature Astronomy, 2024)](https://www.nature.com/articles/s41550-024-02292-x)** — Carter, A. L. et al. 2024, Nature Astronomy 8, 1008 · DOI: [10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x)

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/jwst_followup/20261221T095750Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python -u projects/jwst_followup/run.py` from the astroscout workspace root (live queries; HTTP responses are cached under `data/cache/jwst_followup/`).
- `python -u projects/jwst_followup/run.py --offline` re-runs the full analysis from cached HTTP responses without network access.
- `python -m pytest projects/jwst_followup/tests -q` runs parser unit tests, synthetic CO2-bump injection tests, chi-square/BIC model-comparison tests and an optional cached real-data test.
- Re-hash the stored evidence files with `EvidenceStore.verify()` (or `python scripts/verify_evidence.py` when the workspace script is present).

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-JWST-0001 — NASA Exoplanet Archive (pscomppars) lists WASP-39 b around WASP-39 as a confirmed transiting planet: P = 4.0552941 d, transit depth = 2.34348052 % (23434.8 ppm), Rp/R* = 0.1457, duration = 2.8032 h, Rp = 14.336311 R_earth, discovered by SuperWASP (Transit).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='WASP-39 b'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:51Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0001_sync.bin` · 387 bytes · `unknown`
- **SHA-256:** `d9ff26874cf66a27808d522428f54a2abee5bc00686a745cffc31b32ee2fc0b3`
- **Excerpt from the raw response:** `{"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.0552941, "pl_trandep": 2.34348052, "pl_trandur": 2.8032, "pl_rade": 14.336311, "pl_ratror": 0.1457, "pl_tranmid": 2455342.96913, "sy_pnum": 1, "st_rad": 0.939, "st_teff": 5485.0, "disc_facility": "SuperWASP", "discoverymethod": "Transit", "sy_vmag": 12.095}`
- **Interpretation (why this is evidence):** Reference ('ground truth') row for the known planet. It supplies the coordinates, period, stellar radius/Teff and the archive transit depth / radius ratio against which the PRISM spectrum level can be sanity-checked. It also shows that the planet was discovered by SuperWASP, so JWST's role here is follow-up characterisation rather than discovery.
- **Caveats:** Archive parameters are literature composites that can disagree at the few-percent level; pl_trandep is in percent while the transmission spectra are absolute (Rp/Rs)^2. The composite depth (2.343 %) and pl_ratror^2 (2.123 %) differ slightly, bracketing the PRISM continuum level (~2.13-2.14 %).
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json>

### EV-JWST-0002 — MAST CAOM returns 20 JWST observations for ERS programme 1366: MIRI/SLITLESS (1), NIRCAM/GRISM (1), NIRCAM/IMAGE (8), NIRISS/SOSS (4), NIRSPEC/SLIT (6); targets: WASP-18 (2), WASP-39 (17), WASP-43 (1). The WASP-39 b NIRSpec PRISM observation is jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512 (t_exptime = 97248.8 s).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,proposal_id,instrument_name,dataproduct_type,obs_collection,t_exptime,dataURL", "filters": [{"paramName": "obs_collection", "values": ["JWST"]}, {"paramName": "proposal_id", "values": ["1366"]}]}}`
- **Retrieved (UTC):** 2026-12-21T09:57:52Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0002_invoke.bin` · 6,386 bytes · `unknown`
- **SHA-256:** `b3992d132de58a6749af1328d35305cff083f6a0f6d0c7d7dada49f256d4ff8a`
- **Excerpt from the raw response:** `[{"proposal_id": "1366", "obs_collection": "JWST", "dataproduct_type": "timeseries", "instrument_name": "NIRCAM/GRISM", "t_exptime": 29080.424, "dataURL": "mast:JWST/product/jw01366-o002_t001_nircam_f322w2-grismr-subgrism256_x1dints.fits", "target_name": "WASP-39", "obs_id": "jw01366-o002_t001_nircam_f322w2-grismr-subgrism256"}, {"proposal_id": "1366", "obs_collection": "JWST", "dataproduct_type": "timeseries", "instrument_name": "NIRISS/SOSS", "t_exptime": 99.63, "dataURL": "mast:JWST/product/jw01366021001_04102_00001-seg001_nis_rateints.fits", "target_name": "WASP-18", "obs_id": "jw01366021001_04102_00001-seg001_nis"}, {"proposal_id": "1366", "obs_collection": "JWST", "dataproduct_type": "timeseries", "instrument_name": "NIRISS/SOSS", "t_exptime": 494.46, "dataURL": "mast:JWST/product/jw01366001001_04102_00001-seg001_nis_rateints.fits", "target_name": "WASP-39", "obs_id": "jw01366001001_04102_00001-seg001_nis"}]`
- **Interpretation (why this is evidence):** The MAST CAOM index is the authoritative list of JWST observations taken under programme 1366. It shows the ERS programme's panchromatic coverage of WASP-39 b (NIRISS/SOSS, NIRCam/GRISM, NIRSpec/G395H and NIRSpec/PRISM) plus observations of other planets (WASP-18 b, WASP-43 b). The NIRSpec PRISM observation listed here is the dataset whose reduced transmission spectrum is published in the Zenodo 6959427 archive analysed in this run.
- **Caveats:** The CAOM rows list level-2 rateints products and per-segment files (e.g. four NIRSpec PRISM segments of 24,312.2 s each); the *_x1dints.fits files are 100+ MB and were NOT downloaded. t_exptime is the total exposure time of the row, not a single integration.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>

### EV-JWST-0003 — Zenodo record 6959427: 'Data & model products from "Identification of carbon dioxide in an exoplanet atmosphere"', DOI 10.5281/zenodo.6959427, file JWST_ERS_1st_LOOK_PAPER_DATA.zip (375091 bytes, checksum md5:578368eb0c86014462f109d1e8699693).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427>
- **Query parameters:** `{"record": "6959427", "api": "https://zenodo.org/api/records/6959427"}`
- **Retrieved (UTC):** 2026-12-21T09:57:53Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0003_6959427.json` · 5,610 bytes · `application/json`
- **SHA-256:** `60fbe969e7f67cc0d99e47a47c9906aca78330af8b1053bd45006b5b62ba30d0`
- **Excerpt from the raw response:** `{"title": "Data & model products from \"Identification of carbon dioxide in an exoplanet atmosphere\"", "doi": "10.5281/zenodo.6959427", "publication_date": "2022-08-03", "files": [{"key": "JWST_ERS_1st_LOOK_PAPER_DATA.zip", "size": 375091, "checksum": "md5:578368eb0c86014462f109d1e8699693"}]}`
- **Interpretation (why this is evidence):** The Zenodo record metadata is the provenance anchor for the spectra and models: it gives the DOI (10.5281/zenodo.6959427), the archive filename, its expected size (375,091 bytes) and MD5 checksum. The metadata is checked against the downloaded bytes before any analysis.
- **Caveats:** Zenodo metadata describes the archive as deposited; the record can be versioned or updated, so the retrieval timestamp and raw JSON are stored. The paper itself is cited separately.
- **Links:** <https://zenodo.org/api/records/6959427> · <https://zenodo.org/records/6959427>

### EV-JWST-0004 — Downloaded JWST_ERS_1st_LOOK_PAPER_DATA.zip from Zenodo 6959427: 375,091 bytes, MD5 578368eb0c86014462f109d1e8699693 verified against the record checksum, SHA-256 5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb. Contains README, four transmission-spectrum reductions, ten model spectra and the light-curve data behind Figure 1.

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"record": "6959427", "file": "JWST_ERS_1st_LOOK_PAPER_DATA.zip", "url": "https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0004_content.bin` · 375,091 bytes · `application/octet-stream, application/octet-stream`
- **SHA-256:** `5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb`
- **Excerpt from the raw response:** `[{"name": "ZENODO/data-behind-figure1.csv", "size": 893036}, {"name": "ZENODO/README", "size": 548}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO2.txt", "size": 4778}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2O.txt", "size": 4778}, {"name": "ZENODO/MODEL_FITS/PICASO_MODEL.txt", "size": 4901}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCloud.txt", "size": 4778}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCH4.txt", "size": 4778}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL.txt", "size": 10985}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO.txt", "size": 4778}, {"name": "ZENODO/MODEL_FITS/PHOENIX_MODEL.txt", "size": 4151}, {"name": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2S.txt", "size": 4778}, {"name": "ZENODO/MODEL_FITS/ATMO_MODEL.txt", "size": 3451}, {"name": "ZENODO/TRANSMISSION_SPECTRA_DATA/TIBERIUS_REDUCTION.txt", "size": 7357}, {"name": "ZENODO/TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt", "size": 10653}, {"name": "ZENODO/TRANSMISSION_SPECTRA_DATA/FIREFLY_REDUCTION.txt", "size": 7833}, {"name": "ZENODO/TRANSMISSION_SPECTRA_DATA/TSHIRT_REDUCTION.txt", "size": 2015}]`
- **Interpretation (why this is evidence):** This is the primary data evidence for the analysis: the byte-exact Zenodo archive containing the published NIRSpec PRISM transmission spectra (EUREKA, FIREFLY, TIBERIUS, TSHIRT reductions) and the ScCHIMERA/PICASO/ATMO/PHOENIX model spectra including the remove-one-gas ('no-CO2', 'no-H2O', ...) models. The MD5 matches the Zenodo record, so the downloaded bytes are exactly the deposited archive.
- **Caveats:** The archive is a curated data release, not raw JWST frames; the reduction choices are those of the ERS team and are not re-derived here. The four reductions are not independent observations.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content> · <https://zenodo.org/records/6959427> · <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0005 — README of Zenodo 6959427: 'Wavelength units for the above files are in microns, transit depth is in "absolute" (Rp/Rs)^2 (e.g., not ppm nor percent)'; TRANSMISSION_SPECTRA_DATA holds each reduction and MODEL_FITS holds the best-fitting models and the remove-one-gas spectra.

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/README"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0005_README.bin` · 548 bytes · `unknown`
- **SHA-256:** `563b0359d82b57f07bed82c278195348ed7dac203aef736d272b4d07e6e2be31`
- **Excerpt from the raw response:** `Contains the files to recreate the main text figures. 

TRANSMISSION_SPECTRA_DATA contains the data from each reduction.  

MODEL_FITS contains the best fitting model spectra from each of the four model grids described in the manuscript.
It also contains the "remove one gas at a time" spectra to recreate the top panel of Figure 3.

Wavelength units for the above files are in microns, transit depth is in "absolute" (Rp/Rs)^2 (e.g., not ppm nor percent).

The CSV file contains the data necessary to reproduce the lightcurves shown in Figure 1.

`
- **Interpretation (why this is evidence):** The README fixes the units used throughout: wavelengths in microns and transit depths as absolute (Rp/Rs)^2 (so 0.0213 = 2.13 % = 21,300 ppm). It also explains that MODEL_FITS contains the remove-one-gas spectra used to recreate Figure 3 of the paper, which is exactly the full-vs-no-CO2 comparison performed here.
- **Caveats:** The README is brief and gives no per-file column dictionary; column meanings were inferred from the file headers and verified against the values.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0006 — EUREKA reduction of the WASP-39 b NIRSpec PRISM transmission spectrum from Zenodo 6959427 (94 points used, 3.008-5.288 um, depth in absolute (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0006_EUREKA_REDUCTION.txt` · 10,653 bytes · `unknown`
- **SHA-256:** `18ab790d131d28f4ad97d5a19dc3c5787ecc12269685823bbfd0d38dfe8619a8`
- **Excerpt from the raw response:** `# %ECSV 1.0 | # --- | # datatype:`
- **Interpretation (why this is evidence):** This is the EUREKA independent reduction of the JWST NIRSpec PRISM spectrum of WASP-39 b, one of the published reductions behind the 2023 Nature CO2 paper. It supplies wavelength (um), transit depth (Rp/Rs)^2 and uncertainty on its own wavelength grid.
- **Caveats:** Reductions are not independent measurements: all four reduce the same JWST observation and share correlated noise and systematics. TIBERIUS points flagged as bad pixel columns are excluded; EUREKA's asymmetric errors are symmetrised as 0.5*(errneg+errpos).
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0007 — FIREFLY reduction of the WASP-39 b NIRSpec PRISM transmission spectrum from Zenodo 6959427 (95 points used, 3.014-5.548 um, depth in absolute (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/TRANSMISSION_SPECTRA_DATA/FIREFLY_REDUCTION.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0007_FIREFLY_REDUCTION.txt` · 7,833 bytes · `unknown`
- **SHA-256:** `83e5e45d5867f1abe6a8776469d4284daf2630f66b7f67736453d912a6bfdd27`
- **Excerpt from the raw response:** `wv_center transit_depth wv_wdth tran_unc | 3.0138621609024936 0.02168091515897785 0.02639022284644632 7.585050663189385e-05 | 3.0401438964688188 0.021698804593578525 0.026173248286204487 7.368139431728155e-05`
- **Interpretation (why this is evidence):** This is the FIREFLY independent reduction of the JWST NIRSpec PRISM spectrum of WASP-39 b, one of the published reductions behind the 2023 Nature CO2 paper. It supplies wavelength (um), transit depth (Rp/Rs)^2 and uncertainty on its own wavelength grid.
- **Caveats:** Reductions are not independent measurements: all four reduce the same JWST observation and share correlated noise and systematics. TIBERIUS points flagged as bad pixel columns are excluded; EUREKA's asymmetric errors are symmetrised as 0.5*(errneg+errpos).
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0008 — TIBERIUS reduction of the WASP-39 b NIRSpec PRISM transmission spectrum from Zenodo 6959427 (225 points used, 3.001-5.340 um, depth in absolute (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/TRANSMISSION_SPECTRA_DATA/TIBERIUS_REDUCTION.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0008_TIBERIUS_REDUCTION.txt` · 7,357 bytes · `unknown`
- **SHA-256:** `1025b98443d870a7c99e944d03a7e33f50c79ac0274c50c63aef9fdd6b679e5d`
- **Excerpt from the raw response:** `# Wavelength (um), (Rp/Rs)^2, sigma((Rp/Rs)^2), Bad pixel column?  | 3.000667 0.021309 0.000094 0  | 3.013890 0.021338 0.000098 0 `
- **Interpretation (why this is evidence):** This is the TIBERIUS independent reduction of the JWST NIRSpec PRISM spectrum of WASP-39 b, one of the published reductions behind the 2023 Nature CO2 paper. It supplies wavelength (um), transit depth (Rp/Rs)^2 and uncertainty on its own wavelength grid.
- **Caveats:** Reductions are not independent measurements: all four reduce the same JWST observation and share correlated noise and systematics. TIBERIUS points flagged as bad pixel columns are excluded; EUREKA's asymmetric errors are symmetrised as 0.5*(errneg+errpos).
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0009 — TSHIRT reduction of the WASP-39 b NIRSpec PRISM transmission spectrum from Zenodo 6959427 (67 points used, 3.017-5.465 um, depth in absolute (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/TRANSMISSION_SPECTRA_DATA/TSHIRT_REDUCTION.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0009_TSHIRT_REDUCTION.txt` · 2,015 bytes · `unknown`
- **SHA-256:** `5b789c6558209ca99e43896726771f9cd9a6779b4b44f945be9035f6f2334b12`
- **Excerpt from the raw response:** `wave	depth	depth err | 3.017	0.021611142	7.09E-05 | 3.068	0.021493965	7.36E-05`
- **Interpretation (why this is evidence):** This is the TSHIRT independent reduction of the JWST NIRSpec PRISM spectrum of WASP-39 b, one of the published reductions behind the 2023 Nature CO2 paper. It supplies wavelength (um), transit depth (Rp/Rs)^2 and uncertainty on its own wavelength grid.
- **Caveats:** Reductions are not independent measurements: all four reduce the same JWST observation and share correlated noise and systematics. TIBERIUS points flagged as bad pixel columns are excluded; EUREKA's asymmetric errors are symmetrised as 0.5*(errneg+errpos).
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0010 — ScCHIMERA full atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (217 points, 2.805-6.643 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0010_ScCHIMERA_MODEL.txt` · 10,985 bytes · `unknown`
- **SHA-256:** `45d014400577a5208f9f699a7811c0cc95aeb2c4f308583db9e90297f35cca1d`
- **Excerpt from the raw response:** `# redist=full, Metallicity = 10 solar ([M/H]=+1 dex) , C/O= 0.35, log(K_cld)=-2.15 cm2/g , Chi_sq/N = 1.29 | # wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA full) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0011 — ScCHIMERA no-CO2 atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO2.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0011_ScCHIMERA_MODEL_noCO2.txt` · 4,778 bytes · `unknown`
- **SHA-256:** `7d41ab15efb4350ecce93f7e646d86cf4bd0fdab559f567d8e3dac51374ff004`
- **Excerpt from the raw response:** `# wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA no-CO2) from the 2023 ERS analysis. The 'no-CO2' model is the same self-consistent atmospheric model computed with CO2 removed; comparing it with the full model isolates the spectral signature of CO2.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0012 — ScCHIMERA no-H2O atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2O.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0012_ScCHIMERA_MODEL_noH2O.txt` · 4,778 bytes · `unknown`
- **SHA-256:** `759c9bf54f5a6dd368411d6d8b54de87c00b77c1d806d51eda2a4f900ea60f04`
- **Excerpt from the raw response:** `# wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA no-H2O) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0013 — ScCHIMERA no-CO atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0013_ScCHIMERA_MODEL_noCO.txt` · 4,778 bytes · `unknown`
- **SHA-256:** `7185d9a6cdad35fc24a044d9be346f435dba484739dda31d04dcc1ea4333f191`
- **Excerpt from the raw response:** `# wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA no-CO) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0014 — ScCHIMERA no-CH4 atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCH4.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0014_ScCHIMERA_MODEL_noCH4.txt` · 4,778 bytes · `unknown`
- **SHA-256:** `881b0ed401f714c141ac048bde8875a627239fcf8615c74fc6a9cac1c9ea730f`
- **Excerpt from the raw response:** `# wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA no-CH4) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0015 — ScCHIMERA no-H2S atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2S.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0015_ScCHIMERA_MODEL_noH2S.txt` · 4,778 bytes · `unknown`
- **SHA-256:** `e384f355bf77b2f3f1935ed37032576d32c7f41e375ab5552ca3c58ca2e57034`
- **Excerpt from the raw response:** `# wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA no-H2S) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0016 — ScCHIMERA no-cloud atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCloud.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0016_ScCHIMERA_MODEL_noCloud.txt` · 4,778 bytes · `unknown`
- **SHA-256:** `f0542e25f98a643f7119b700c8c32dccaaad1fd2422e80f7b0778faa56688b86`
- **Excerpt from the raw response:** `# wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ScCHIMERA no-cloud) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0017 — PICASO atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/PICASO_MODEL.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0017_PICASO_MODEL.txt` · 4,901 bytes · `unknown`
- **SHA-256:** `b24416fdef57135a3d7a4c209c0d7b2dd8e5abcf377d24b4ea13cfd5967d959e`
- **Excerpt from the raw response:** `#redist=full, Metallicity = 10 solar , C/O= 0.5xsolar, fsed=0.6, log(kzz) = 9 (cgs) , Chi_sq/N = 1.34, Chi_sq/(N-#) = 1.44 | # wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (PICASO) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0018 — ATMO atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (95 points, 3.014-5.548 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/ATMO_MODEL.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0018_ATMO_MODEL.txt` · 3,451 bytes · `unknown`
- **SHA-256:** `d35313f3f3cc8136c649bda882121fb8bdf5ec4233710280f4df8b69a5b0c115`
- **Excerpt from the raw response:** `#redist=0.75, Metallicity = 10 solar , C/O= 0.7, haze factor=10, cloud factor=5 , Chi_sq/N = 1.39 | # wl [um]           Depth`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (ATMO) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric structure self-consistently, so the no-gas model is not a linear subtraction.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0019 — PHOENIX atmospheric model spectrum for WASP-39 b from Zenodo 6959427 (93 points, 3.014-5.322 um, depth in (Rp/Rs)^2).

- **Source:** Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **Citations for this data/source:** [JWST ERS Team 2022 (Zenodo 6959427)](https://doi.org/10.5281/zenodo.6959427); [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://zenodo.org/records/6959427>
- **Exact query / download URL:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>
- **Query parameters:** `{"zip_entry": "ZENODO/MODEL_FITS/PHOENIX_MODEL.txt"}`
- **Retrieved (UTC):** 2026-12-21T09:57:54Z
- **Raw response (byte-exact copy):** `runs/jwst_followup/20261221T095750Z/evidence_raw/EV-JWST-0019_PHOENIX_MODEL.txt` · 4,151 bytes · `unknown`
- **SHA-256:** `7dbb7b3c1057259ef98ce074b4dcabbd442ea998104b0ec010759f2e85b4a83f`
- **Excerpt from the raw response:** `#Transit Spectrum (binned to PRISM Firefly obs, trimmed at 3.0 microns and last two data points (model only calulated to 5.35 um) | #Chi_square (per point):1.3158494393693982 | #Total chi:122.37399786135404 | #Wavelength (Angstrom), Transit Depth (Rp/Rs)^2`
- **Interpretation (why this is evidence):** Published best-fit model spectrum (PHOENIX) from the 2023 ERS analysis. It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.
- **Caveats:** These are fixed published model spectra, not refitted here. Remove-one-gas models are self-consistent recomputations (opacity removed), not simple subtractions. The PHOENIX file labels its wavelength column as Angstrom although the values are on the micron FIREFLY grid, and its tabulated spectrum carries a vertical offset relative to the data.
- **Links:** <https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content>

### EV-JWST-0020 — JWST Transiting Exoplanet Community Early Release Science Team (2023), Nature 614, 649, 'Identification of carbon dioxide in an exoplanet atmosphere' (DOI 10.1038/s41586-022-05269-w): reports the detection of CO2 at 4.3 μm in the transmission spectrum of WASP-39 b from JWST NIRSpec PRISM.

- **Source:** 'Identification of carbon dioxide in an exoplanet atmosphere' (Nature, 2023) — JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649
- **DOI:** [10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w)
- **Citations for this data/source:** [JWST Transiting Exoplanet Community ERS Team 2023](https://doi.org/10.1038/s41586-022-05269-w)
- **Landing page:** <https://www.nature.com/articles/s41586-022-05269-w>
- **Exact query / download URL:** <https://www.nature.com/articles/s41586-022-05269-w>
- **Excerpt from the raw response:** `JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649`
- **Interpretation (why this is evidence):** Primary literature reference for the CO2 detection and for the Zenodo 6959427 data release analysed here. It is cited (not downloaded) and the quantitative results of this run come from the public data products, not from the paper text.
- **Caveats:** Citation only: the paper PDF/HTML was not downloaded or parsed in this run; all numbers reported here were computed independently from the Zenodo data.
- **Links:** <https://www.nature.com/articles/s41586-022-05269-w>

### EV-JWST-0021 — Carter, A. L. et al. (2024), Nature Astronomy 8, 1008, 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' (DOI 10.1038/s41550-024-02292-x): uniform re-analysis combining NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H into a 0.5-5.2 μm transmission spectrum.

- **Source:** 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' (Nature Astronomy, 2024) — Carter, A. L. et al. 2024, Nature Astronomy 8, 1008
- **DOI:** [10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x)
- **Citations for this data/source:** [Carter et al. 2024](https://doi.org/10.1038/s41550-024-02292-x)
- **Landing page:** <https://www.nature.com/articles/s41550-024-02292-x>
- **Exact query / download URL:** <https://www.nature.com/articles/s41550-024-02292-x>
- **Excerpt from the raw response:** `Carter, A. L. et al. 2024, Nature Astronomy 8, 1008`
- **Interpretation (why this is evidence):** The 2024 benchmark reanalysis is the current best combined four-instrument spectrum of WASP-39 b and supersedes the single-instrument PRISM-only reductions for retrieval work. It is cited here for context; this run deliberately analyses the compact 2023 PRISM archive only.
- **Caveats:** Citation only: neither the paper nor its 1.7 GB Zenodo archive (record 10161743) was downloaded in this run.
- **Links:** <https://www.nature.com/articles/s41550-024-02292-x>

### EV-JWST-0022 — Zenodo record 10161743: 'Products and models for A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' (Carter et al. 2024), DOI 10.5281/zenodo.10161743; a ~1.7 GB archive that was NOT downloaded in this run.

- **Source:** Products and models for 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' — Carter, A. L. et al. 2024, Nature Astronomy 8, 1008 -- data via Zenodo
- **DOI:** [10.5281/zenodo.10161743](https://doi.org/10.5281/zenodo.10161743)
- **Citations for this data/source:** [Carter et al. 2024 (Zenodo 10161743)](https://doi.org/10.5281/zenodo.10161743); [Carter et al. 2024](https://doi.org/10.1038/s41550-024-02292-x)
- **Landing page:** <https://zenodo.org/records/10161743>
- **Exact query / download URL:** <https://zenodo.org/records/10161743>
- **Excerpt from the raw response:** `Zenodo record 10161743, DOI 10.5281/zenodo.10161743 (1.7 GB; cited only, not downloaded)`
- **Interpretation (why this is evidence):** Documents the existence and location of the current benchmark data release so a reader can move from this PRISM-only diagnostic to the full four-instrument spectrum.
- **Caveats:** Not downloaded: the 1.7 GB archive is cited only, so no checksums or contents from it are verified in this run.
- **Links:** <https://zenodo.org/records/10161743>

### EV-JWST-0023 — Gardner, J. P. et al. (2006), Space Science Reviews 123, 485, 'The James Webb Space Telescope' (DOI 10.1007/s11214-006-8315-7): 6.5 m infrared space observatory; for exoplanets it is a follow-up and characterisation facility rather than a wide-field transit discovery survey.

- **Source:** James Webb Space Telescope mission overview (Gardner et al. 2006) — Gardner, J. P. et al. 2006, Space Science Reviews 123, 485
- **DOI:** [10.1007/s11214-006-8315-7](https://doi.org/10.1007/s11214-006-8315-7)
- **Citations for this data/source:** [Gardner et al. 2006](https://doi.org/10.1007/s11214-006-8315-7)
- **Landing page:** <https://doi.org/10.1007/s11214-006-8315-7>
- **Exact query / download URL:** <https://doi.org/10.1007/s11214-006-8315-7>
- **Excerpt from the raw response:** `Gardner, J. P. et al. 2006, Space Science Reviews 123, 485`
- **Interpretation (why this is evidence):** Supports the framing that JWST characterises known planets found by surveys such as SuperWASP/TESS; it is not a planet-discovery claim.
- **Caveats:** Citation only: mission overview cited for context, not downloaded.
- **Links:** <https://doi.org/10.1007/s11214-006-8315-7>

### EV-JWST-0024 — JWST Transiting Exoplanet Community Early Release Science programme 1366 (STScI): panchromatic transmission spectroscopy of WASP-39 b with NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H, plus observations of other transiting planets; ERS data are public immediately.

- **Source:** JWST Transiting Exoplanet Community ERS programme 1366 — JWST Transiting Exoplanet Community Early Release Science Team; STScI program 1366
- **Citations for this data/source:** [Bean et al. 2018](https://doi.org/10.1088/1538-3873/aadbf3); [Gardner et al. 2006](https://doi.org/10.1007/s11214-006-8315-7)
- **Landing page:** <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>
- **Exact query / download URL:** <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>
- **Excerpt from the raw response:** `JWST ERS programme 1366; STScI program information page`
- **Interpretation (why this is evidence):** Programme context for the observations listed from MAST and for the Zenodo data release. The actual observations are evidenced by the MAST CAOM query (EV for the 20 rows), not by this citation.
- **Caveats:** Programme page cited for context (not fetched in this run); the MAST CAOM response is the observational evidence.
- **Links:** <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>
