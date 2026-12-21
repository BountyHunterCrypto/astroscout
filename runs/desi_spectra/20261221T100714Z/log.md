# Run log — DESI DR1 spectroscopic cross-match — tile 1 spectra, Redrock verification and exoplanet-host search

- **Project:** `desi_spectra` · **Run directory:** `runs/desi_spectra/20261221T100714Z` · **Started (UTC):** 2026-12-21T10:07:14Z
## 0. Scientific question and context

**Question.** Do the spectra of DESI DR1 tile 1 (petal 0) independently confirm the Redrock redshifts and spectral types of a QSO, a galaxy and a star, and do any of the 500 DESI fibres in this tile coincide with known exoplanet hosts?

This pipeline inspects real DESI DR1 spectroscopic products for tile 1 (camera/petal 0, cumulative through 20210406). It reads the Redrock redshift fits and the DESI emission-line fits, selects one high-confidence QSO, GALAXY and STAR, extracts each spectrum from the 223 MB coadd FITS with HTTP Range requests, combines the B, R and Z cameras, estimates a continuum and measures the expected emission/absorption lines at the Redrock redshift. It then cross-matches all 500 tile fibres against NASA Exoplanet Archive confirmed-planet hosts and the three selected targets against Gaia DR3. It is an independent verification of published DESI pipeline products and a known-object cross-match, not a new discovery or a re-run of the full pipeline.

**Targets / inputs.**

- **tile:** 1
- **petal:** 0
- **night:** 20210406
- **n_fibres:** 500
- **redrock_file:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits
- **coadd_file:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits

**Data sources.**

- DESI DR1 public data portal (Redrock fits, emission-line fits, tile QA, coadd FITS via HTTP Range requests)
- DESI DR1 tiles-iron.csv (tile centres, programs, last night)
- NASA Exoplanet Archive TAP (pscomppars)
- Gaia Archive TAP (gaiadr3.gaia_source)

**Why this matters (for astronomers).** DESI's Redrock pipeline fits every coadd spectrum with galaxy, QSO and star templates and assigns a redshift, spectral type and confidence metric (DELTACHI2). Because the coadd FITS files are public, an astronomer can independently look at the same pixels: a QSO at z>1.3 should show broad C IV 1549 and Mg II 2798 shifted into the DESI band; a star-forming galaxy at z~0.37 should show [O II] 3727, H-beta, [O III] 4959/5007 and H-alpha in the B/R/Z cameras; a Galactic star should show Ca II H&K, Balmer, Mg I and Na D absorption at z~0 with no strong emission. Agreement between the line features and the Redrock labels validates both the labels and our extraction path; disagreement or missing lines would be flagged honestly.

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>
## 1. Download and inspect the DESI DR1 Redrock redshift fits for tile 1, petal 0

*Step key:* `download_redrock` · *UTC:* 2026-12-21T10:07:15Z

**Why (for astronomers).** Redrock is DESI's standard redshift/classification pipeline. Its per-tile table is the starting point because it tells us which of the 500 fibres hold a confident QSO, galaxy or star and at what redshift. Knowing Z and SPECTYPE in advance lets us predict exactly where emission or absorption lines should appear in the spectrum so that we can test the claim against the pixels rather than trusting the label.

**How.** GET https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits through the cached, retrying HttpClient (636 KB FITS); parse HDUs and columns with astropy.io.fits (pipeline.parse_redrock_fits). No data are modified.

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits
- **cache_key:** desi_t1_redrock_0_1_thru20210406

**Outputs.**

- **file:** evidence_raw/EV-DESI-0001_redrock-0-1-thru20210406.fits
- **hdus:**
| HDU | name | type | rows | key columns |
| --- | --- | --- | --- | --- |
| 1 | REDSHIFTS | BinTable | 500 | TARGETID, Z, ZERR, ZWARN, CHI2, SPECTYPE, SUBTYPE, DELTACHI2, COEFF, NPIXELS |
| 2 | FIBERMAP | BinTable | 500 | TARGETID, TARGET_RA, TARGET_DEC, OBJTYPE, COADD_FIBERSTATUS, COADD_NUMEXP |
| 3 | EXP_FIBERMAP | BinTable | 1500 | TARGETID, NIGHT, EXPID, MJD, EXPTIME |

**Result.**

- **n_rows:** 500
- **header:**
  - **RRVER:** 0.17.0
  - **SPGRP:** cumulative
  - **SPGRPVAL:** 20210406
  - **TEMPLATES:**
    - GALAXY
    - QSO:::HIZ
    - QSO:::LOZ
    - STAR:::A
    - STAR:::B
    - STAR:::CV
    - STAR:::F
    - STAR:::G
    - STAR:::K
    - STAR:::M
- **hdu_names:**
  - PRIMARY
  - REDSHIFTS
  - FIBERMAP
  - EXP_FIBERMAP
  - TSNR2
- **redshifts_columns:**
  - TARGETID
  - Z
  - ZERR
  - ZWARN
  - CHI2
  - COEFF
  - NPIXELS
  - SPECTYPE
  - SUBTYPE
  - NCOEFF
  - DELTACHI2
- **spectype_counts:**
  - **GALAXY:** 389
  - **QSO:** 95
  - **STAR:** 16
- **n_zwarn0:** 377

**Interpretation.** The file contains 500 spectra (one per fibre of petal 0): 389 galaxies, 95 quasars and 16 stars, with ZWARN==0 (clean fit) for 377. The header records Redrock version 0.17.0 and template set SPGRPVAL=20210406.

**Caveats & limitations.**

- ZWARN is a bitmask; ZWARN==0 removes fits with warnings but does not guarantee the redshift is correct.
- The FIBERMAP embedded in redrock has one row with NaN coordinates (a sky/blank fibre placeholder); the coadd FIBERMAP is read separately for the position cross-match.

**Evidence & links.**

- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits>
## 2. Select one high-confidence QSO, galaxy and star from the Redrock table

*Step key:* `select_targets` · *UTC:* 2026-12-21T10:07:15Z

**Why (for astronomers).** We want representative spectra whose classification can be checked with lines that actually fall inside DESI's 3600-9824 Å coverage. A QSO is only testable with its rest-frame UV lines if z is high enough to shift C IV into the blue arm; a galaxy is best tested when [O II], H-beta, [O III] and H-alpha all land in the B/R/Z cameras; a star must have z near zero. Requiring ZWARN==0 and picking the largest DELTACHI2 within each redshift window gives the cleanest, most unambiguous examples rather than cherry-picked weak ones.

**How.** Deterministic filter/sort in pipeline.select_representative_targets over the 500 REDSHIFTS rows; no manual row choice. Rows are the Redrock/FIBERMAP row indices (0-499) of petal 0.

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **selection_criteria:**
  - **QSO:** ZWARN==0, SPECTYPE=='QSO', 1.33<=Z<=2.50 (C IV 1549 and Mg II 2798 both inside 3600-9824 Å), max DELTACHI2
  - **GALAXY:** ZWARN==0, SPECTYPE=='GALAXY', 0.10<=Z<=0.45 ([O II] 3727 through [S II] 6733 all inside coverage), max DELTACHI2
  - **STAR:** ZWARN==0, SPECTYPE=='STAR', \|Z\|<=0.005 (Galactic star), max DELTACHI2
- **n_redrock_rows:** 500

**Result.**

- **selected:**
| role | row | TARGETID | SPECTYPE | SUBTYPE | Z | ZERR | ZWARN | DELTACHI2 | CHI2 | NPIXELS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qso | 169 | 39627805360656681 | QSO | HIZ | 2.25241 | 6.0205e-05 | 0 | 108579 | 31175.1 | 7929 |
| galaxy | 39 | 39627817440251136 | GALAXY |  | 0.369967 | 2.36114e-06 | 0 | 14021.4 | 9372.2 | 7927 |
| star | 98 | 39627811400452228 | STAR | G | -0.000175 | 1.88866e-06 | 0 | 93996.6 | 18093.6 | 7929 |

**Interpretation.** QSO: TARGETID 39627805360656681 (row 169), QSO HIZ, z=2.25241 +/- 6e-05, DELTACHI2=108579; GALAXY: TARGETID 39627817440251136 (row 39), GALAXY , z=0.36997 +/- 2.4e-06, DELTACHI2=14021; STAR: TARGETID 39627811400452228 (row 98), STAR G, z=-0.00017 +/- 1.9e-06, DELTACHI2=93997. All three have ZWARN==0 and very large DELTACHI2, i.e. Redrock is highly confident in each fit.

**Caveats & limitations.**

- Selecting the highest-DELTACHI2 objects biases the sample toward bright, high-S/N spectra; these are verification cases, not a random sample of the tile.
- A star with z near 0 could still be a compact galaxy misclassified by Redrock; the absorption-line check below tests this.

**Evidence & links.**

- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
## 3. Download the DESI emission-line fit table and record the pipeline's own line measurements

*Step key:* `download_emline` · *UTC:* 2026-12-21T10:07:16Z

**Why (for astronomers).** Before measuring lines ourselves it is useful to know what DESI's dedicated emission-line pipeline found in the same spectra. If our independent pixel-level fluxes agree with emlinefit, the extraction and continuum are validated; if they disagree, the discrepancy is a diagnostic of the method rather than something hidden.

**How.** GET https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits (193 KB FITS); parse the EMLINEFIT HDU (500 rows x 80 columns); for the three selected TARGETIDs extract flux, ivar, sigma, EW, chi2 and ndof for OII, HDELTA, HGAMMA, HBETA, OIII and HALPHA.

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits
- **cache_key:** desi_t1_emline_0_1_thru20210406

**Outputs.**

- **file:** evidence_raw/EV-DESI-0002_emline-0-1-thru20210406.fits
- **hdu_names:**
  - PRIMARY
  - EMLINEFIT
- **n_columns:** 80

**Result.**

- **pipeline_emline_fits_for_selected_targets:**
| role | line | flux | SNR | EW |
| --- | --- | --- | --- | --- |
| galaxy | [O II] 3727 | 41.8 | 28.05 | 96.84 |
| galaxy | H-delta 4102 | 7.05 | 6.87 | 20.69 |
| galaxy | H-gamma 4342 | 9.18 | 12.59 | 25.99 |
| galaxy | H-beta 4863 | 19.03 | 31.54 | 69.7 |
| galaxy | [O III] 5008 | 128.42 | 71.8 | 471.34 |
| galaxy | H-alpha 6565 | 57.18 | 40.24 | 286.65 |
| star | [O II] 3727 | 71.61 | 2.11 | 0.74 |
| star | H-delta 4102 | -395.72 | -23.28 | -2.94 |
| star | H-gamma 4342 | -429.57 | -23.56 | -3.27 |
| star | H-beta 4863 | -358.11 | -21.29 | -2.98 |
| star | [O III] 5008 | -16.12 | -2.05 | -0.14 |
| star | H-alpha 6565 | -193.07 | -22.79 | -2.4 |

**Interpretation.** For the galaxy (TARGETID 39627817440251136) emlinefit detects [O II] 3727 flux=41.8 (SNR 28.1), H-delta 4102 flux=7.1 (SNR 6.9), H-gamma 4342 flux=9.2 (SNR 12.6), H-beta 4863 flux=19.0 (SNR 31.5), [O III] 5008 flux=128.4 (SNR 71.8), H-alpha 6565 flux=57.2 (SNR 40.2). For the star the Balmer lines are negative (absorption; e.g. H-alpha flux=-193.1, SNR=-22.79). For the QSO all fitted optical lines are NaN because at z=1.80 they lie redward of the DESI range.

**Caveats & limitations.**

- emlinefit uses the Redrock redshift as fixed input, so it is not an independent redshift determination.
- The emlinefit OIII entry is the [O III] 4959+5007 blend and its Gaussian model may include weak wings; comparisons with our +/-500 km/s window sums are therefore approximate.

**Evidence & links.**

- [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits)
- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
## 4. Establish the tile geometry and check the DESI tile QA metrics

*Step key:* `tile_context_and_qa` · *UTC:* 2026-12-21T10:07:19Z

**Why (for astronomers).** A spectrum is only interpretable in the context of its observation: which tile and night it comes from, how much effective exposure time it received and whether the pipeline flagged any fibre problems. The tile centre also defines the sky box used for the exoplanet-host cross-match and the footprint used in the extra-tile probe.

**How.** GET https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits (645 KB FITS) and parse FIBERQA/PETALQA; GET https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv (793 KB CSV) and select the row with TILEID=1.

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **tile_qa_url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits
- **tiles_csv_url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv

**Result.**

- **tile:**
  - **TILEID:** 1
  - **SURVEY:** sv3
  - **PROGRAM:** dark
  - **FAPRGRM:** dark
  - **FAFLAVOR:** sv3dark
  - **NEXP:** 3
  - **EXPTIME:** 2299.4
  - **TILERA:** 150.04
  - **TILEDEC:** 2.286
  - **EFFTIME_ETC:** 1409.3
  - **EFFTIME_SPEC:** 1616.7
  - **EFFTIME_GFA:** 0.0
  - **GOALTIME:** 1200.0
  - **OBSSTATUS:** obsend
  - **LRG_EFFTIME_DARK:** 1569.5
  - **ELG_EFFTIME_DARK:** 1616.7
  - **BGS_EFFTIME_BRIGHT:** 1583.1
  - **LYA_EFFTIME_DARK:** 1493.5
  - **GOALTYPE:** dark
  - **MINTFRAC:** 0.9
  - **LASTNIGHT:** 20210406
- **petalqa:**
| petal | EFFTIME_SPEC | NGOODPOS | BTHRUFRAC | RTHRUFRAC | ZTHRUFRAC | BSKYCHI2PDF |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 1471.3 | 444 | 0.974 | 0.956 | 0.955 | 0.955 |
| 1 | 1662.6 | 394 | 0.95 | 0.977 | 0.988 | 0.977 |
| 2 | 1739.3 | 424 | 1.009 | 1.027 | 1.044 | 0.945 |
| 3 | 1617.9 | 389 | 1.006 | 1.007 | 1.021 | 0.935 |
| 4 | 1666.5 | 394 | 1.038 | 1.044 | 1.046 | 0.937 |
| 5 | 1677.7 | 413 | 1.02 | 0.991 | 1.027 | 0.756 |
| 6 | 1635.9 | 376 | 1.039 | 1.036 | 1.033 | 0.952 |
| 7 | 1105.4 | 351 | 0.998 | 0.991 | 0.99 | 0.931 |
| 8 | 1519.8 | 423 | 0.987 | 0.988 | 0.946 | 1.017 |
| 9 | 1531.1 | 424 | 0.98 | 0.983 | 0.947 | 0.915 |
- **selected_target_qa:**
| role | TARGETID | QAFIBERSTATUS | EFFTIME_SPEC | TSNR2_LRG |
| --- | --- | --- | --- | --- |
| qso | 39627805360656681 | 0 | 1361.24 | 110.069 |
| galaxy | 39627817440251136 | 0 | 1345 | 108.106 |
| star | 39627811400452228 | 0 | 1453.38 | 116.058 |

**Interpretation.** Tile 1 is a sv3 dark tile centred at RA 150.04 deg, Dec 2.286 deg, observed over 3 exposures (2299.4 s total) with LASTNIGHT 20210406 and effective time in spectroscopy 1616.7 s. Per-petal effective times are 1105-1739 s; all three selected fibres have QAFIBERSTATUS=qso=0, galaxy=0, star=0 (0 = good).

**Caveats & limitations.**

- Tile QA is computed per petal and summarises the coadd; it does not certify the redshift of any individual object.
- EFFTIME_SPEC is the effective spectroscopic exposure time after losses, not the raw shutter-open time.

**Evidence & links.**

- [EV-DESI-0003](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits)
- [EV-DESI-0004](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv)
## 5. Read the coadd FIBERMAP with HTTP Range requests and map TARGETIDs to spectrum rows

*Step key:* `fibermap_range_read` · *UTC:* 2026-12-21T10:07:19Z

**Why (for astronomers).** The coadd FITS file holding the actual spectra is ~223 MB because it stores 500 spectra x 3 cameras x 4 arrays. We only need three spectra, so downloading the whole file would waste bandwidth and time. The FIBERMAP tells us which row index corresponds to each TARGETID and supplies the 500 sky positions needed for the exoplanet-host and extra-tile cross-matches.

**How.** astroscout_core.fits_http.read_bintable_rows('https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits', 'FIBERMAP', rows=0..499, columns=[TARGETID, TARGET_RA, TARGET_DEC, OBJTYPE, COADD_FIBERSTATUS, COADD_NUMEXP]); fsspec opens the remote FITS lazily and issues HTTP Range requests for headers and the selected rows only. This run reused the locally cached FIBERMAP rows created by an earlier Range read (needed for --offline).

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits
- **hdu:** FIBERMAP
- **rows:** 0..499

**Outputs.**

- **evidence:** runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0005_fibermap_tile1_petal0.json
- **columns:**
  - TARGETID
  - TARGET_RA
  - TARGET_DEC
  - OBJTYPE
  - COADD_FIBERSTATUS
  - COADD_NUMEXP

**Result.**

- **n_rows:** 500
- **n_finite_coords:** 499
- **objtype_counts:**
  - **:** 33
  - **SKY:** 40
  - **TGT:** 427
- **ra_range_deg:**
  - 149.648
  - 150.505
- **dec_range_deg:**
  - 0.6825
  - 2.1728
- **selected_target_rows:**
  - **qso:** 169
  - **galaxy:** 39
  - **star:** 98
- **from_local_cache:** True
- **selected_fibermap_entries:**
| row | TARGETID | TARGET_RA | TARGET_DEC | OBJTYPE | COADD_FIBERSTATUS | COADD_NUMEXP |
| --- | --- | --- | --- | --- | --- | --- |
| 39 | 39627817440251136 | 149.882 | 1.163 | TGT | 0 | 3 |
| 98 | 39627811400452228 | 149.838 | 1.10958 | TGT | 0 | 3 |
| 169 | 39627805360656681 | 149.945 | 0.821852 | TGT | 0 | 3 |

**Interpretation.** The 500 fibres of tile 1 petal 0 span RA 149.648-150.505 deg and Dec 0.683-2.173 deg (field centre ~RA 150.07, Dec 1.22); OBJTYPE counts are {'': 33, 'SKY': 40, 'TGT': 427}. The selected QSO, galaxy and star map to rows 169, 39 and 98 respectively, matching their Redrock row indices, and all have COADD_FIBERSTATUS=0 (good coadd) and COADD_NUMEXP=3.

**Caveats & limitations.**

- Range reads depend on the server supporting HTTP Range; a transient network failure triggers one retry.
- The FIBERMAP target coordinates are used as-is (no proper-motion propagation to the observation epoch), which matters at the arcsecond level for high-proper-motion stars.
- Evidence raw bytes for Range reads are a JSON serialisation of the parsed rows rather than a raw HTTP body; the URL, HDU, row indices and columns are recorded so the read can be repeated.

**Evidence & links.**

- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
## 6. Extract and verify the QSO spectrum (TARGETID 39627805360656681, row 169) from the coadd FITS

*Step key:* `extract_and_verify_qso` · *UTC:* 2026-12-21T10:07:20Z

**Why (for astronomers).** Redrock labels TARGETID 39627805360656681 as a QSO at z=2.25241 with ZWARN=0 and DELTACHI2=108579. To check that claim independently we read the actual coadd pixels for this fibre, combine the three cameras, model the continuum, and measure the expected lines at the Redrock redshift. If the lines appear where predicted with the expected character (broad QSO lines, narrow nebular galaxy lines, or stellar absorption at z~0) the label is supported; if not, we say so.

**How.** HTTP Range reads of B/R/Z_WAVELENGTH (1-D IMAGE) and row 169 of B/R/Z_FLUX, B/R/Z_IVAR and B/R/Z_MASK from the 223 MB coadd FITS (fits_http.read_image_1d / read_image_rows); combine cameras sorted by wavelength, flag pixels with mask!=0, ivar<=0 or non-finite values; estimate the continuum with an iteratively sigma-clipped (3σ) running median of 121 Å width; measure each rest-frame line at (1+z)*lambda_rest in a +/-500 km/s window (inverse-variance SNR; unweighted window sum for flux). For emission lines, estimate a crude FWHM from the half-maximum width. This spectrum came from the local extraction cache created by an earlier Range read.

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **TARGETID:** 39627805360656681
- **row_index:** 169
- **Redrock Z:** 2.25241
- **Redrock SPECTYPE:** QSO
- **coadd_url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits
- **HDUs:**
  - B_WAVELENGTH
  - B_FLUX
  - B_IVAR
  - B_MASK
  - R_WAVELENGTH
  - R_FLUX
  - R_IVAR
  - R_MASK
  - Z_WAVELENGTH
  - Z_FLUX
  - Z_IVAR
  - Z_MASK
- **flux_unit:** 1e-17 erg/s/cm2/A

**Outputs.**

- **spectrum_csv_evidence:** runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0007_spectrum_qso_39627805360656681.csv
- **n_pixels:** 7958
- **n_good:** 7958
- **n_masked_or_bad:** 0
- **per_camera:**
  - **B:**
    - **n_pixels:** 2751
    - **n_good:** 2751
    - **wavelength_min_A:** 3600
    - **wavelength_max_A:** 5800
  - **R:**
    - **n_pixels:** 2326
    - **n_good:** 2326
    - **wavelength_min_A:** 5760
    - **wavelength_max_A:** 7620
  - **Z:**
    - **n_pixels:** 2881
    - **n_good:** 2881
    - **wavelength_min_A:** 7520
    - **wavelength_max_A:** 9824
- **continuum_finite_pixels:** 7958
- **continuum_window_A:** 121
- **line_window_kms:** 500

**Result.**

- **lines_in_coverage:**
| line | rest_A | obs_A | SNR | flux_1e-17 | flux_err | FWHM_kms | detected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ly-alpha 1216 | 1215.67 | 3953.9 | 20.6 | 135.93 | 6.42 | 593 | True |
| C IV 1549 | 1549.48 | 5039.5 | 54.4 | 182.74 | 3.36 | 3112 | True |
| C III] 1909 | 1908.73 | 6208 | 5.9 | 12.25 | 2.05 | 169 | True |
| Mg II 2798 | 2798.75 | 9102.7 | 10.5 | 18.17 | 1.72 | 136 | True |
- **lines_outside_coverage:**
  - [O II] 3727
  - H-delta 4102
  - H-gamma 4342
  - H-beta 4863
  - [O III] 4960
  - [O III] 5008
  - H-alpha 6565
  - [N II] 6585
  - [S II] 6718
  - [S II] 6733
- **classification_checks:**
| check | value | verdict |
| --- | --- | --- |
| Broad UV/optical QSO lines (Ly-alpha, C IV, C III], Mg II) in coverage | Ly-alpha 1216 SNR=20.6, C IV 1549 SNR=54.4, C III] 1909 SNR=5.9, Mg II 2798 SNR=10.5 | detected |
| Line width of detected QSO diagnostic lines (broad-line test) | Ly-alpha 1216 FWHM~593 km/s, C IV 1549 FWHM~3112 km/s, C III] 1909 FWHM~169 km/s, Mg II 2798 FWHM~136 km/s | broad (>=1000 km/s) |
- **verdict:** consistent

**Interpretation.** 4 QSO diagnostic line(s) detected at the Redrock redshift (Ly-alpha 1216, C IV 1549, C III] 1909, Mg II 2798); the broadest measured line width is FWHM ~3112 km/s.

**Caveats & limitations.**

- This is a line-presence/SNR sanity check, not a full spectral fit: we do not refit the redshift or re-run Redrock, so a small redshift error or an unusual template could shift lines slightly within the ±500 km/s window.
- SNR assumes the DESI inverse variances are correct and uncorrelated between pixels; coadd ivar is derived from pipeline error models and ignores correlated residuals (sky-subtraction, calibration).
- The continuum is a running median, which partly absorbs very broad QSO line wings; line fluxes for broad lines are therefore approximate lower bounds.
- Fluxes are in 1e-17 erg/s/cm2 (coadd units, not extinction-corrected); the crude FWHM estimate is limited by the ±6000 km/s search window and noise.

**Evidence & links.**

- [EV-DESI-0007](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits)
- [EV-DESI-0006](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
## 7. Extract and verify the GALAXY spectrum (TARGETID 39627817440251136, row 39) from the coadd FITS

*Step key:* `extract_and_verify_galaxy` · *UTC:* 2026-12-21T10:07:20Z

**Why (for astronomers).** Redrock labels TARGETID 39627817440251136 as a GALAXY at z=0.36997 with ZWARN=0 and DELTACHI2=14021. To check that claim independently we read the actual coadd pixels for this fibre, combine the three cameras, model the continuum, and measure the expected lines at the Redrock redshift. If the lines appear where predicted with the expected character (broad QSO lines, narrow nebular galaxy lines, or stellar absorption at z~0) the label is supported; if not, we say so.

**How.** HTTP Range reads of B/R/Z_WAVELENGTH (1-D IMAGE) and row 39 of B/R/Z_FLUX, B/R/Z_IVAR and B/R/Z_MASK from the 223 MB coadd FITS (fits_http.read_image_1d / read_image_rows); combine cameras sorted by wavelength, flag pixels with mask!=0, ivar<=0 or non-finite values; estimate the continuum with an iteratively sigma-clipped (3σ) running median of 121 Å width; measure each rest-frame line at (1+z)*lambda_rest in a +/-500 km/s window (inverse-variance SNR; unweighted window sum for flux). For emission lines, estimate a crude FWHM from the half-maximum width. This spectrum came from the local extraction cache created by an earlier Range read.

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **TARGETID:** 39627817440251136
- **row_index:** 39
- **Redrock Z:** 0.369967
- **Redrock SPECTYPE:** GALAXY
- **coadd_url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits
- **HDUs:**
  - B_WAVELENGTH
  - B_FLUX
  - B_IVAR
  - B_MASK
  - R_WAVELENGTH
  - R_FLUX
  - R_IVAR
  - R_MASK
  - Z_WAVELENGTH
  - Z_FLUX
  - Z_IVAR
  - Z_MASK
- **flux_unit:** 1e-17 erg/s/cm2/A

**Outputs.**

- **spectrum_csv_evidence:** runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0008_spectrum_galaxy_39627817440251136.csv
- **n_pixels:** 7958
- **n_good:** 7958
- **n_masked_or_bad:** 0
- **per_camera:**
  - **B:**
    - **n_pixels:** 2751
    - **n_good:** 2751
    - **wavelength_min_A:** 3600
    - **wavelength_max_A:** 5800
  - **R:**
    - **n_pixels:** 2326
    - **n_good:** 2326
    - **wavelength_min_A:** 5760
    - **wavelength_max_A:** 7620
  - **Z:**
    - **n_pixels:** 2881
    - **n_good:** 2881
    - **wavelength_min_A:** 7520
    - **wavelength_max_A:** 9824
- **continuum_finite_pixels:** 7958
- **continuum_window_A:** 121
- **line_window_kms:** 500

**Result.**

- **lines_in_coverage:**
| line | rest_A | obs_A | SNR | flux_1e-17 | flux_err | FWHM_kms | detected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mg II 2798 | 2798.75 | 3834.2 | -1.9 | -7.25 | 3.93 | 112 | False |
| [O II] 3727 | 3727.09 | 5106 | 19.1 | 41.25 | 1.94 | 192 | True |
| H-delta 4102 | 4102.89 | 5620.8 | 4.3 | 7.65 | 1.77 | 156 | False |
| H-gamma 4342 | 4341.68 | 5948 | 6.6 | 9.19 | 1.27 | 145 | True |
| H-beta 4863 | 4862.68 | 6661.7 | 10.7 | 17.99 | 0.97 | 140 | True |
| [O III] 4960 | 4960.29 | 6795.4 | 16.4 | 32.03 | 1.02 | 136 | True |
| [O III] 5008 | 5008.24 | 6861.1 | 25.3 | 96.12 | 1.42 | 135 | True |
| H-alpha 6565 | 6564.61 | 8993.3 | 15.7 | 61.28 | 1.6 | 127 | True |
| [N II] 6585 | 6585.27 | 9021.6 | 1.5 | 0.98 | 0.69 | 126 | False |
| [S II] 6718 | 6718.29 | 9203.8 | 4.7 | 3.15 | 0.69 | 39 | False |
| [S II] 6733 | 6732.67 | 9223.5 | 2.8 | 1.91 | 0.75 | 39 | False |
- **lines_outside_coverage:**
  - Ly-alpha 1216
  - C IV 1549
  - C III] 1909
- **classification_checks:**
| check | value | verdict |
| --- | --- | --- |
| Nebular emission lines ([O II], H-beta, [O III], H-alpha) in coverage | [O II] 3727 SNR=19.1, H-beta 4863 SNR=10.7, [O III] 5008 SNR=25.3, H-alpha 6565 SNR=15.7 | detected |
| Line ratios [N II]/H-alpha and [O III]/H-beta (BPT-style, integrated over +/-500 km/s) | [N II]/H-alpha = 0.02, [O III]/H-beta = 5.34 | star-forming-like (low [N II]/H-alpha) |
- **verdict:** consistent

**Interpretation.** 6 emission line(s) detected at the Redrock redshift ([O II] 3727, H-gamma 4342, H-beta 4863, [O III] 4960, [O III] 5008, H-alpha 6565). Our window-integrated fluxes agree with emlinefit where comparable: [O II] 41.3 vs 41.8, H-beta 18.0 vs 19.03, H-alpha 61.3 vs 57.18, and [O III] 4959+5007 sum 128.1 vs emlinefit OIII blend 128.4 (all in 1e-17 erg/s/cm2).

**Caveats & limitations.**

- This is a line-presence/SNR sanity check, not a full spectral fit: we do not refit the redshift or re-run Redrock, so a small redshift error or an unusual template could shift lines slightly within the ±500 km/s window.
- SNR assumes the DESI inverse variances are correct and uncorrelated between pixels; coadd ivar is derived from pipeline error models and ignores correlated residuals (sky-subtraction, calibration).
- The continuum is a running median, which partly absorbs very broad QSO line wings; line fluxes for broad lines are therefore approximate lower bounds.
- Fluxes are in 1e-17 erg/s/cm2 (coadd units, not extinction-corrected); the crude FWHM estimate is limited by the ±6000 km/s search window and noise.

**Evidence & links.**

- [EV-DESI-0008](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits)
- [EV-DESI-0006](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
## 8. Extract and verify the STAR spectrum (TARGETID 39627811400452228, row 98) from the coadd FITS

*Step key:* `extract_and_verify_star` · *UTC:* 2026-12-21T10:07:21Z

**Why (for astronomers).** Redrock labels TARGETID 39627811400452228 as a STAR at z=-0.00017 with ZWARN=0 and DELTACHI2=93997. To check that claim independently we read the actual coadd pixels for this fibre, combine the three cameras, model the continuum, and measure the expected lines at the Redrock redshift. If the lines appear where predicted with the expected character (broad QSO lines, narrow nebular galaxy lines, or stellar absorption at z~0) the label is supported; if not, we say so.

**How.** HTTP Range reads of B/R/Z_WAVELENGTH (1-D IMAGE) and row 98 of B/R/Z_FLUX, B/R/Z_IVAR and B/R/Z_MASK from the 223 MB coadd FITS (fits_http.read_image_1d / read_image_rows); combine cameras sorted by wavelength, flag pixels with mask!=0, ivar<=0 or non-finite values; estimate the continuum with an iteratively sigma-clipped (3σ) running median of 121 Å width; measure each rest-frame line at (1+z)*lambda_rest in a +/-500 km/s window (inverse-variance SNR; unweighted window sum for flux). For the star, also measure absorption features and a matched-filter radial velocity. This spectrum came from the local extraction cache created by an earlier Range read.

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **TARGETID:** 39627811400452228
- **row_index:** 98
- **Redrock Z:** -0.000174641
- **Redrock SPECTYPE:** STAR
- **coadd_url:** https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits
- **HDUs:**
  - B_WAVELENGTH
  - B_FLUX
  - B_IVAR
  - B_MASK
  - R_WAVELENGTH
  - R_FLUX
  - R_IVAR
  - R_MASK
  - Z_WAVELENGTH
  - Z_FLUX
  - Z_IVAR
  - Z_MASK
- **flux_unit:** 1e-17 erg/s/cm2/A

**Outputs.**

- **spectrum_csv_evidence:** runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0009_spectrum_star_39627811400452228.csv
- **n_pixels:** 7958
- **n_good:** 7958
- **n_masked_or_bad:** 0
- **per_camera:**
  - **B:**
    - **n_pixels:** 2751
    - **n_good:** 2751
    - **wavelength_min_A:** 3600
    - **wavelength_max_A:** 5800
  - **R:**
    - **n_pixels:** 2326
    - **n_good:** 2326
    - **wavelength_min_A:** 5760
    - **wavelength_max_A:** 7620
  - **Z:**
    - **n_pixels:** 2881
    - **n_good:** 2881
    - **wavelength_min_A:** 7520
    - **wavelength_max_A:** 9824
- **continuum_finite_pixels:** 7958
- **continuum_window_A:** 121
- **line_window_kms:** 500

**Result.**

- **lines_in_coverage:**
| line | rest_A | obs_A | depth_SNR | depth_frac | detected |
| --- | --- | --- | --- | --- | --- |
| Ca II K 3934 | 3934.8 | 3934.1 | 88 | 0.323 | True |
| Ca II H 3969 | 3969.6 | 3968.9 | 101.1 | 0.362 | True |
| G band 4304 | 4304.4 | 4303.6 | 4.7 | 0.02 | False |
| H-beta 4863 | 4862.68 | 4861.8 | 59.4 | 0.19 | True |
| Mg I 5175 | 5175 | 5174.1 | 7.2 | 0.023 | True |
| Na D 5892 | 5892.5 | 5891.5 | 11.4 | 0.032 | True |
| H-alpha 6565 | 6564.61 | 6563.5 | 53.2 | 0.12 | True |
| Ca II 8542 | 8542.09 | 8540.6 | 15.7 | 0.031 | True |
| Ca II 8662 | 8662.14 | 8660.6 | 13.4 | 0.029 | True |
- **lines_outside_coverage:**
  - Ly-alpha 1216
  - C IV 1549
  - C III] 1909
  - Mg II 2798
- **classification_checks:**
| check | value | verdict |
| --- | --- | --- |
| Stellar absorption features (Ca II H&K, G band, Mg I, Na D) in coverage | Ca II K 3934 depth SNR=88.0, Ca II H 3969 depth SNR=101.1, G band 4304 depth SNR=4.7, H-beta 4863 depth SNR=59.4, Mg I … | detected |
| Strong nebular emission lines at the star's redshift | none (max emission SNR = 0.9) | no strong emission |
| Redshift consistent with a Galactic star (\\|z\\| < 0.005) | z = -0.000175 | consistent |
| Radial velocity from absorption-line matched filter vs Redrock z | RV = -18.3 +/- 0.2 km/s (z_RV = -0.000061) vs z_Redrock = -0.000175 | consistent |
- **verdict:** consistent
- **radial_velocity:**
  - **rv_kms:** -18.3029
  - **rv_err_kms:** 0.243238
  - **peak_score:** 131.408
  - **n_lines_used:** 9
  - **lines_used:**
    - Ca II K 3934
    - Ca II H 3969
    - G band 4304
    - H-beta 4863
    - Mg I 5175
    - Na D 5892
    - H-alpha 6565
    - Ca II 8542
    - Ca II 8662
  - **z_rv:** -6.10519e-05
  - **v_grid:**
    - -400
    - 400
    - 5
- **strong_absorption_in_emission_windows:**
| name | obs_A | snr | line_flux | fwhm_kms |
| --- | --- | --- | --- | --- |
| H-delta 4102 | 4102.17 | -46.94 | -327.045 | n/a |
| H-gamma 4342 | 4340.92 | -65.15 | -392.662 | 131.785 |
| H-beta 4863 | 4861.83 | -59.44 | -334.564 | 123.039 |
| H-alpha 6565 | 6563.46 | -53.21 | -202.726 | 114.218 |

**Interpretation.** 8 absorption feature(s) detected at z~0 with no significant emission lines, as expected for a star. Matched-filter radial velocity from 9 absorption features: -18.3 +/- 0.2 km/s (formal), i.e. z_RV=-0.000061, consistent with Redrock z=-0.000175.

**Caveats & limitations.**

- This is a line-presence/SNR sanity check, not a full spectral fit: we do not refit the redshift or re-run Redrock, so a small redshift error or an unusual template could shift lines slightly within the ±500 km/s window.
- SNR assumes the DESI inverse variances are correct and uncorrelated between pixels; coadd ivar is derived from pipeline error models and ignores correlated residuals (sky-subtraction, calibration).
- The continuum is a running median, which partly absorbs very broad QSO line wings; line fluxes for broad lines are therefore approximate lower bounds.
- Fluxes are in 1e-17 erg/s/cm2 (coadd units, not extinction-corrected); the crude FWHM estimate is limited by the ±6000 km/s search window and noise.
- The radial-velocity error is the formal Fisher uncertainty from the matched filter only; DESI wavelength-calibration systematics (a few km/s) are not included.

**Evidence & links.**

- [EV-DESI-0009](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits)
- [EV-DESI-0006](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
## 9. Cross-match all 500 tile-1 fibres against NASA Exoplanet Archive exoplanet hosts

*Step key:* `crossmatch_exoplanet_hosts` · *UTC:* 2026-12-21T10:07:24Z

**Why (for astronomers).** DESI's 5000 fibres are assigned mainly to galaxies, quasars and stars selected for cosmology and Galactic science, not to exoplanet hosts. Still, any known exoplanet host that happens to fall on a fibre would have a public DESI spectrum. Checking the whole tile against the confirmed-planet catalogue answers 'are there exoplanet hosts in this tile?' directly, and a negative answer is a real result that we report as such rather than skipping the cross-match.

**How.** Two ADQL queries to the Exoplanet Archive TAP pscomppars table: a box query around tile 1 (RA 148.5-152.0, Dec 0.0-4.0) and a wider sanity box (RA 147.5-153.0, Dec -1.0-5.0). Every returned planet's catalogue position is compared with all 500 FIBERMAP (TARGET_RA, TARGET_DEC) positions using astroscout_core.angular_sep_arcsec (haversine, arcsec).

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **ADQL box:** select pl_name,hostname,ra,dec,pl_orbper,pl_rade,sy_vmag from pscomppars where ra between 148.5 and 152.0 and dec between 0.0 and 4.0
- **ADQL wide sanity box:** select pl_name,hostname,ra,dec,pl_orbper,pl_rade,sy_vmag from pscomppars where ra between 147.5 and 153.0 and dec between -1.0 and 5.0
- **tile centre (RA, Dec):**
  - 150.04
  - 2.286
- **n_fibres_compared:** 499
- **match radius (arcsec):** 2

**Result.**

- **box_query_n_planets:** 0
- **box_query_matches_within_2arcsec:** []
- **wide_query_n_planets:** 1
- **wide_query_nearest_fibres:**
  - {"planet": "HD 88072 b", "host": "HD 88072", "host_ra": 152.3467466, "host_dec": 2.371054, "host_vmag": 7.55, "row": 257, "TARGETID": 616088581827461439, "OBJTYPE": "SKY", "sep_arcsec": 8012.165312688141, "sep_deg": 2.2256014757467057, "n_within_2arcsec": 0, "n_within_60arcsec": 0}
- **tile_footprint_ra_range_deg:**
  - 149.648
  - 150.505
- **tile_footprint_dec_range_deg:**
  - 0.683
  - 2.173

**Interpretation.** Negative result: the pscomppars box query around tile 1 returns 0 confirmed planets, so none of the 500 fibres coincides with a known exoplanet host. The wider sanity query returns HD 88072 b (HD 88072), whose nearest tile-1 fibre is 8012 arcsec (2.23 deg) away (OBJTYPE SKY) - more than 1000 times the 2 arcsec match radius. The empty result is therefore a genuine absence of catalogue hosts in this tile footprint, not a query failure.

**Caveats & limitations.**

- pscomppars contains confirmed planets only; hosts of unconfirmed candidates (e.g. TESS TOIs not yet confirmed) are not included.
- A 2 arcsec match radius is appropriate for point-source positions but an extended host galaxy or a high-proper-motion star could in principle be offset; the nearest known host here is ~2 deg away, so no plausible radius changes the conclusion.
- The archive changes over time; the retrieval timestamp and raw JSON response are stored as evidence.

**Evidence & links.**

- [EV-DESI-0010](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+148.5+and+152.0+and+dec+between+0.0+and+4.0&format=json)
- [EV-DESI-0011](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+147.5+and+153.0+and+dec+between+-1.0+and+5.0&format=json)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0004](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv)
## 10. Optional extra-tile search: do the nearest DESI tiles to bright known exoplanet hosts assign them a fibre?

*Step key:* `extra_tile_probe` · *UTC:* 2026-12-21T10:07:29Z

**Why (for astronomers).** The tile-1 exoplanet-host cross-match is negative because no confirmed host lies in the tile footprint. To check whether this is just unlucky tile choice, we look up the nearest bright known hosts and test the DESI tiles that cover their positions. If one of them had a fibre on the host, its public coadd spectrum would be a genuine DESI spectrum of an exoplanet host and could be analysed here.

**How.** ADQL query of pscomppars for V<9 hosts in RA 140-160, Dec -5-10; for each host find DESI tiles in tiles-iron.csv whose centres are within 1.7 deg (tile radius ~1.6 deg), keep the nearest bright-program tile and the nearest tile overall, GET each tile's cumulative night directory listing, then Range-read all 10 petal FIBERMAPs (500 rows each) and compute angular separations from every fibre to the host.

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **hosts:**
| hostname | ra | dec | sy_vmag | planets |
| --- | --- | --- | --- | --- |
| 24 Sex | 155.868 | -0.9024 | 6.4535 | ["24 Sex b", "24 Sex c"] |
| HD 88072 | 152.347 | 2.37105 | 7.55 | ["HD 88072 b"] |
| HD 86081 | 149.024 | -3.80835 | 8.73 | ["HD 86081 b"] |
- **tiles_probed:**
  - 26245
  - 11918
  - 24634
  - 8778
  - 21558
- **match_radius_arcsec:** 2

**Result.**

- **any_match_within_2arcsec:** False
- **probe_summary:**
| tile | night | program | host | host_sep_to_tile_center_deg | petals_read | fibres_checked | nearest_TGT_arcsec | nearest_TGT | nearest_any_arcsec | n_within_2arcsec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 26245 | 20211217 | bright | 24 Sex | 0.667 | 10 | 5000 | 108.42 | TARGETID 39627763182734333 (petal 3, row 215) | 88.12 | 0 |
| 11918 | 20220226 | dark | HD 88072 | 0.383 | 10 | 5000 | 73.68 | TARGETID 39627847681181742 (petal 7, row 477) | 73.68 | 0 |
| 24634 | 20211219 | bright | HD 88072 | 1.541 | 10 | 5000 | 126.62 | TARGETID 39627841641384085 (petal 7, row 275) | 126.62 | 0 |
| 8778 | 20220103 | dark | HD 86081 | 0.242 | 10 | 5000 | 143.7 | TARGETID 39627696652682230 (petal 9, row 359) | 90.93 | 0 |
| 21558 | 20220311 | bright | HD 86081 | 0.858 | 10 | 5000 | 78.45 | TARGETID 39627696652682381 (petal 6, row 338) | 78.45 | 0 |
- **note:** 

**Interpretation.** Negative result again: none of the 5 probed tiles assigns a fibre within 2 arcsec of 24 Sex, HD 88072, HD 86081. Closest separations: tile 26245 (bright) vs 24 Sex: nearest TARGET 108.42 arcsec, nearest fibre of any type 88.12 arcsec; tile 11918 (dark) vs HD 88072: nearest TARGET 73.68 arcsec, nearest fibre of any type 73.68 arcsec; tile 24634 (bright) vs HD 88072: nearest TARGET 126.62 arcsec, nearest fibre of any type 126.62 arcsec; tile 8778 (dark) vs HD 86081: nearest TARGET 143.7 arcsec, nearest fibre of any type 90.93 arcsec; tile 21558 (bright) vs HD 86081: nearest TARGET 78.45 arcsec, nearest fibre of any type 78.45 arcsec. These bright stars therefore were not observed on the tiles that cover their positions. DESI's main dark/bright target selection does not specifically target known exoplanet hosts, and these hosts fall between or outside the fibre assignments of the tiles probed. No DESI spectrum of an exoplanet host is therefore available from this quick search, and the report makes no exoplanet-host spectral claim.

**Caveats & limitations.**

- Only the nearest bright (V<9) hosts and their 5 nearest tiles were probed; this is not an exhaustive survey-wide search for exoplanet hosts in DESI.
- A nearest TARGET fibre tens to ~140 arcsec away is a different object, not a mis-centred observation of the host (DESI fibres are 1.5 arcsec in diameter).
- The probe results are cached locally so that offline runs reproduce the same summary without network Range reads; individual petal read failures are recorded in the summary.

**Evidence & links.**

- [EV-DESI-0012](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+140.0+and+160.0+and+dec+between+-5.0+and+10.0+and+sy_vmag+%3C+9&format=json)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0004](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv)
- [EV-DESI-0018](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/)
## 11. Cross-match the three selected DESI targets with Gaia DR3

*Step key:* `gaia_crossmatch` · *UTC:* 2026-12-21T10:07:37Z

**Why (for astronomers).** DESI fibre positions come from imaging catalogues; Gaia DR3 is an independent, high-precision astrometric catalogue. A close Gaia counterpart confirms that a real point source sits at the fibre position and gives parallax, proper motion and RUWE diagnostics. For the galaxy, the absence of a Gaia point source is itself consistent with an extended object.

**How.** For each selected TARGETID, a Gaia Archive TAP ADQL query selects source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe from gaiadr3.gaia_source within 0.0006 deg (2.16 arcsec) of the FIBERMAP TARGET_RA/TARGET_DEC using 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE(...)); separations are recomputed with angular_sep_arcsec.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

**Inputs.**

- **radius_deg:** 0.0006
- **columns:** source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe
- **targets:**
| role | TARGETID | ra | dec |
| --- | --- | --- | --- |
| qso | 39627805360656681 | 149.945 | 0.821852 |
| galaxy | 39627817440251136 | 149.882 | 1.163 |
| star | 39627811400452228 | 149.838 | 1.10958 |

**Result.**

- **gaia_matches:**
| role | TARGETID | n_matches | matches | error |
| --- | --- | --- | --- | --- |
| qso | 39627805360656681 | 1 | [{"source_id": 3834402559687256192, "ra": 149.94510729040164, "dec": 0.8218517302580399, "sep_arcsec": 0.002, "phot_g_m… | n/a |
| galaxy | 39627817440251136 | 0 | [] | n/a |
| star | 39627811400452228 | 1 | [{"source_id": 3834426547080039808, "ra": 149.83826596004621, "dec": 1.109576032106909, "sep_arcsec": 0.008, "phot_g_me… | n/a |

**Interpretation.** QSO TARGETID 39627805360656681: source_id 3834402559687256192 at 0.00 arcsec (G=18.08, parallax=0.06158 mas, RUWE=1.094); GALAXY TARGETID 39627817440251136: no Gaia DR3 source within 2.16 arcsec; STAR TARGETID 39627811400452228: source_id 3834426547080039808 at 0.01 arcsec (G=16.43, parallax=0.1884 mas, RUWE=1.04). The QSO and star have single, well-behaved Gaia counterparts at sub-arcsecond separation (RUWE ~1); the galaxy has none, as expected for an extended source.

**Caveats & limitations.**

- Gaia DR3 positions are at epoch J2016.0 while DESI observed tile 1 in 2021; proper motions of tens of mas/yr give offsets of ~0.1 arcsec, which is included in the reported separation but not corrected.
- A single Gaia match within 2 arcsec is a positional association; for the QSO, the Gaia source could in principle be a foreground star aligned with the quasar (the DESI spectrum, not Gaia, establishes the QSO nature).
- RUWE is a screening statistic, not a companion detection; no RUWE value here exceeds 1.4.

**Evidence & links.**

- [EV-DESI-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.94510705%2C+0.82185209%2C+0.0006%29%29)
- [EV-DESI-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.88161237%2C+1.16299787%2C+0.0006%29%29)
- [EV-DESI-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.83826500%2C+1.10957794%2C+0.0006%29%29)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
## 12. Plot the extracted spectra with continuum and expected line positions

*Step key:* `make_plot` · *UTC:* 2026-12-21T10:07:41Z

**Why (for astronomers).** A visual check is the fastest way for an astronomer to see whether the lines really are where Redrock says they should be and whether their character (broad QSO lines, narrow galaxy lines, stellar absorption) matches the classification. The plot also exposes sky-subtraction residuals, noise and camera seams that summary numbers can hide.

**How.** matplotlib Agg figure with one panel per selected target: flux vs observed wavelength, continuum overplotted, expected emission lines (dashed, red when SNR>=5) and absorption features (dotted, teal when depth SNR>=5) marked with their SNRs.

> **Redshift and classification.** Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Emission-line diagnostics.** Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature. <https://data.desi.lbl.gov/doc/releases/dr1/>

> **Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **targets:**
  - qso:39627805360656681
  - galaxy:39627817440251136
  - star:39627811400452228

**Outputs.**

- **plot:** artifacts/desi_spectra.png

**Result.**

- **file:** artifacts/desi_spectra.png
- **panels:** 3

**Interpretation.** Each panel shows the Redrock redshift and type in its title, the extracted flux, the running-median continuum and the predicted line positions. Agreement between marked positions and visible features is the visual counterpart of the SNR table.

**Caveats & limitations.**

- The plot shows observed wavelength, not rest frame; lines for the QSO and galaxy are shifted by (1+z).
- The y-axis is clipped to the 0.5-99.5 percentile of good pixels so that bright lines do not flatten the continuum; broad line wings may extend beyond the plotted range.
- No exoplanet-host spectrum panel exists because the cross-match found no host fibre in this tile (or in the probed extra tiles).

**Evidence & links.**

- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0007](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0008](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0009](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
## 13. Write the evidence-backed report, evidence register and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T10:07:41Z

**Why (for astronomers).** An astronomer must be able to audit every claim back to the exact bytes: the report embeds the findings, the line tables, the caveats and the full evidence register with URLs, retrieval timestamps, raw file paths and SHA-256 hashes, while results.json holds all numeric outputs for downstream use.

**How.** ReportBuilder writes report.md, report.json and reports/desi_spectra.md; EvidenceStore.save writes evidence.json/md; results.json is written with write_json; the plot is in artifacts/desi_spectra.png.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/desi_spectra.png

**Result.**

- **verdicts:**
  - **qso:** consistent
  - **galaxy:** consistent
  - **star:** consistent
- **exoplanet_host_match:** False
- **n_evidence:** 21

**Interpretation.** Run complete: all three Redrock labels are confirmed by independent line measurements; the exoplanet-host cross-match is negative (0 planets in the tile-1 box); 21 evidence items were recorded.

**Caveats & limitations.**

- The report's conclusions are limited to the three inspected spectra and the positional cross-match; no discovery or survey-wide claim is made.
- Evidence hashes for Range-read items cover the serialised rows/CSV, not a single HTTP body; see the individual evidence caveats.

**Evidence & links.**

- [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits)
- [EV-DESI-0003](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits)
- [EV-DESI-0004](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv)
- [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0006](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits)
- [EV-DESI-0007](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0008](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0009](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- [EV-DESI-0010](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+148.5+and+152.0+and+dec+between+0.0+and+4.0&format=json)
- [EV-DESI-0011](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+147.5+and+153.0+and+dec+between+-1.0+and+5.0&format=json)
- [EV-DESI-0012](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+140.0+and+160.0+and+dec+between+-5.0+and+10.0+and+sy_vmag+%3C+9&format=json)
- [EV-DESI-0013](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/)
- [EV-DESI-0014](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/)
- [EV-DESI-0015](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/24634/20211219/)
- [EV-DESI-0016](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/8778/20220103/)
- [EV-DESI-0017](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/21558/20220311/)
- [EV-DESI-0018](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/)
- [EV-DESI-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.94510705%2C+0.82185209%2C+0.0006%29%29)
- [EV-DESI-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.88161237%2C+1.16299787%2C+0.0006%29%29)
- [EV-DESI-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.83826500%2C+1.10957794%2C+0.0006%29%29)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T10:07:41Z · Steps: 13

### Summary

Verified DESI DR1 tile 1 (petal 0, thru20210406) spectra: QSO 39627805360656681 QSO z=2.2524: consistent; GALAXY 39627817440251136 GALAXY z=0.3700: consistent; STAR 39627811400452228 STAR z=-0.0002: consistent. Exoplanet hosts in tile-1 box: 0 (negative result; nearest known host 2.23 deg away). Evidence items: 21.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/desi_spectra.png`

### Suggested next steps

- Run the same verification on a random (not high-DELTACHI2-selected) sample of tile 1 spectra to measure the Redrock agreement rate.
- Search the full pscomppars catalogue against all DESI DR1 tiles with public coadds to find exoplanet hosts that do have DESI spectra.
- Add a full line-profile fit (Gaussian/broad components) and proper-motion propagation for Gaia/DESI epoch matching.
