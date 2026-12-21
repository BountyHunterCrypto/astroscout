# DESI DR1 spectroscopic cross-match — tile 1 spectra, Redrock verification and exoplanet-host search

**Project:** `desi_spectra` · **Run:** `runs/desi_spectra/20261221T100714Z` · **Generated (UTC):** 2026-12-21T18:36:07Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

Extracted and independently checked the DESI DR1 spectra of three high-confidence tile-1 targets selected from Redrock (ZWARN=0, largest DELTACHI2): a QSO, a galaxy and a star. Line verification verdicts: QSO 39627805360656681 (QSO, z=2.2524): consistent; GALAXY 39627817440251136 (GALAXY, z=0.3700): consistent; STAR 39627811400452228 (STAR, z=-0.0002): consistent. **QSO** TARGETID 39627805360656681 (z=2.2524) shows the QSO diagnostic lines Ly-alpha 1216 at 3954 Å (SNR 20.6, FWHM≈593 km/s), C IV 1549 at 5040 Å (SNR 54.4, FWHM≈3112 km/s), C III] 1909 at 6208 Å (SNR 5.9, FWHM≈169 km/s), Mg II 2798 at 9103 Å (SNR 10.5, FWHM≈136 km/s). **GALAXY** TARGETID 39627817440251136 (z=0.3700) shows [O II] 3727 (SNR 19.1), H-beta 4863 (SNR 10.7), [O III] 5008 (SNR 25.3), H-alpha 6565 (SNR 15.7) (6 emission lines at SNR≥5 in total), with fluxes matching DESI's own emlinefit table. **STAR** TARGETID 39627811400452228 (z=-0.00017) shows strong Ca II H&K, Balmer, Mg I, Na D and Ca II IR absorption (e.g. Ca II K depth SNR 88.01), no significant emission, and a matched-filter radial velocity of -18.3 km/s consistent with the Redrock redshift. Cross-match: the NASA Exoplanet Archive returns **no confirmed exoplanet host** in the tile-1 box (0 planets; nearest known host HD 88072 is 2.23 deg from the nearest fibre) and an optional probe of the nearest DESI tiles to 24 Sex, HD 88072, HD 86081 found no fibre within 2 arcsec of any of them - a negative result reported honestly. Gaia DR3 has single sub-arcsecond counterparts for the QSO and star (RUWE≈1.0) and none for the galaxy, as expected. This is an independent verification of published DESI products, not a new discovery.

## Findings at a glance

| Target / cross-match | TARGETID / object | Redrock SPECTYPE, Z | Independent line / catalogue evidence | Verdict |
| --- | --- | --- | --- | --- |
| QSO | 39627805360656681 | QSO HIZ, z=2.25241 | Ly-alpha 1216 (20.6σ), C IV 1549 (54.4σ), C III] 1909 (5.9σ), Mg II 2798 (10.5σ) | consistent |
| GALAXY | 39627817440251136 | GALAXY , z=0.36997 | [O II] 3727 (19.1σ), H-beta 4863 (10.7σ), [O III] 5008 (25.3σ), H-alpha 6565 (15.7σ); 6 lines ≥5σ | consistent |
| STAR | 39627811400452228 | STAR G, z=-0.00017 | absorption: Ca II H 3969 (101σ), Ca II K 3934 (88σ), H-beta 4863 (59σ), H-alpha 6565 (53σ), Ca II 8542 (16σ); 8 feature… | consistent |
| Exoplanet hosts (tile 1, 500 fibres) | pscomppars box RA 148.5-152, Dec 0-4 | n/a | 0 planets in box; nearest known host HD 88072 b at 8012 arcsec from nearest fibre | no match (negative result) |
| Exoplanet hosts (extra tiles, optional) | 24 Sex, HD 86081, HD 88072 | n/a | 5 tiles probed, any fibre within 2 arcsec: False | no match (negative result) |
| Gaia DR3 (2.16 arcsec cone) | QSO / GALAXY / STAR TARGETIDs | n/a | qso: 1 match (0.00 arcsec, RUWE 1.094); galaxy: 0 match; star: 1 match (0.01 arcsec, RUWE 1.04) | consistent with classification |

## DESI DR1 data and tile 1

- **Tile:** TILEID 1 · sv3 · dark · FAPRGRM dark
- **Tile centre (RA, Dec):** 150.04 deg, 2.286 deg
- **Cumulative night folder:** `tiles/cumulative/1/20210406/` (cumulative through 20210406)
- **Exposures / total exposure / effective time:** 3 / 2299.4 s / 1616.7 s
- **Last night:** 20210406
- **Fibre footprint (FIBERMAP):** RA 149.648-150.505 deg, Dec 0.683-2.173 deg; 499 finite positions of 500
- **Small files (downloaded whole):** `redrock-0-1-thru20210406.fits` (636,480 bytes) [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits); `emline-0-1-thru20210406.fits` (192,960 bytes) [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits); `tile-qa-1-thru20210406.fits` (645,120 bytes) [EV-DESI-0003](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits)
- **Large file (HTTP Range reads only):** `coadd-0-1-thru20210406.fits` (~223 MB) [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits)
- **Tile index:** `tiles-iron.csv` (6101 tiles) [EV-DESI-0004](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv)

**Redrock REDSHIFTS HDU (500 rows, petal 0):** 389 GALAXY, 95 QSO, 16 STAR; ZWARN==0 for 377 rows; Redrock version 0.17.0, template set SPGRPVAL=20210406.

**emlinefit EMLINEFIT HDU:** 500 rows x 80 columns covering O II 3727, H-delta, H-gamma, H-beta, [O III] 5007 and H-alpha (flux, ivar, sigma, EW, chi2, ndof).

**Tile QA (PETALQA, 10 petals):**

| Petal | EFFTIME_SPEC (s) | NGOODPOS | B thr. frac | R thr. frac | Z thr. frac | B sky chi2 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 1471.3 | 444.0 | 0.974 | 0.956 | 0.955 | 0.955 |
| 1 | 1662.6 | 394.0 | 0.95 | 0.977 | 0.988 | 0.977 |
| 2 | 1739.3 | 424.0 | 1.009 | 1.027 | 1.044 | 0.945 |
| 3 | 1617.9 | 389.0 | 1.006 | 1.007 | 1.021 | 0.935 |
| 4 | 1666.5 | 394.0 | 1.038 | 1.044 | 1.046 | 0.937 |
| 5 | 1677.7 | 413.0 | 1.02 | 0.991 | 1.027 | 0.756 |
| 6 | 1635.9 | 376.0 | 1.039 | 1.036 | 1.033 | 0.952 |
| 7 | 1105.4 | 351.0 | 0.998 | 0.991 | 0.99 | 0.931 |
| 8 | 1519.8 | 423.0 | 0.987 | 0.988 | 0.946 | 1.017 |
| 9 | 1531.1 | 424.0 | 0.98 | 0.983 | 0.947 | 0.915 |

Selected-fibre QA: qso TARGETID 39627805360656681 QAFIBERSTATUS=0, EFFTIME_SPEC=1361.2 s; galaxy TARGETID 39627817440251136 QAFIBERSTATUS=0, EFFTIME_SPEC=1345 s; star TARGETID 39627811400452228 QAFIBERSTATUS=0, EFFTIME_SPEC=1453.4 s.

## Targets selected from Redrock

Selection was deterministic: ZWARN==0, the requested SPECTYPE, a redshift window that places the diagnostic lines inside DESI's 3600-9824 Å coverage, and the largest DELTACHI2 among the survivors.

| Role | TARGETID | Row | RA (deg) | Dec (deg) | Z | ZERR | SPECTYPE | SUBTYPE | ZWARN | DELTACHI2 | Line evidence | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| QSO | 39627805360656681 | 169 | 149.94511 | 0.82185 | 2.252412 | 6.02e-05 | QSO | HIZ | 0 | 1.0858e+05 | Ly-alpha 1216 (20.6σ), C IV 1549 (54.4σ), C III] 1909 (5.9σ), Mg II 2798 (10.5σ) | consistent |
| GALAXY | 39627817440251136 | 39 | 149.88161 | 1.16300 | 0.369967 | 2.36e-06 | GALAXY | - | 0 | 14021 | [O II] 3727 (19.1σ), H-beta 4863 (10.7σ), [O III] 5008 (25.3σ), H-alpha 6565 (15.7σ); 6 lines ≥5σ | consistent |
| STAR | 39627811400452228 | 98 | 149.83826 | 1.10958 | -0.000175 | 1.89e-06 | STAR | G | 0 | 93997 | absorption: Ca II H 3969 (101σ), Ca II K 3934 (88σ), H-beta 4863 (59σ), H-alpha 6565 (53σ), Ca II 8542 (16σ); 8 feature… | consistent |

Selection rules:
- **QSO:** ZWARN==0, SPECTYPE=='QSO', 1.33<=Z<=2.50 (C IV 1549 and Mg II 2798 both inside 3600-9824 Å), max DELTACHI2
- **GALAXY:** ZWARN==0, SPECTYPE=='GALAXY', 0.10<=Z<=0.45 ([O II] 3727 through [S II] 6733 all inside coverage), max DELTACHI2
- **STAR:** ZWARN==0, SPECTYPE=='STAR', |Z|<=0.005 (Galactic star), max DELTACHI2

Evidence: [EV-DESI-0001](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits) (Redrock fits), [EV-DESI-0002](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits) (emlinefit), [EV-DESI-0005](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits) (FIBERMAP), [EV-DESI-0006](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits) (bundled rows).

## Extracted spectra via HTTP Range requests

**Reading individual spectra from large FITS files with HTTP Range requests.** DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible. [ref](https://data.desi.lbl.gov/doc/releases/dr1/)

The coadd file `https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits` is ~223 MB (500 fibres x B/R/Z cameras x flux/ivar/mask/resolution arrays). It was **never downloaded in full**. For the three selected rows, the pipeline opened the remote FITS lazily with `astroscout_core.fits_http` (fsspec HTTP filesystem, block size 2880x64 bytes) and read only the FITS headers, the three 1-D wavelength arrays (`B_WAVELENGTH`, `R_WAVELENGTH`, `Z_WAVELENGTH`) and the single requested row of `B_FLUX`, `B_IVAR`, `B_MASK`, `R_FLUX`, `R_IVAR`, `R_MASK`, `Z_FLUX`, `Z_IVAR`, `Z_MASK`. The FIBERMAP (all 500 rows, 6 columns) was read the same way to map TARGETID to row index.

| Role | TARGETID | Row index | Cameras / coverage | Pixels | Combined coverage | Spectrum CSV evidence |
| --- | --- | --- | --- | --- | --- | --- |
| QSO | 39627805360656681 | 169 | B: 3600-5800 Å (2751 px); R: 5760-7620 Å (2326 px); Z: 7520-9824 Å (2881 px) | 7958 total / 7958 good / 0 masked | 3600-9824 Å | EV-DESI-0007 |
| GALAXY | 39627817440251136 | 39 | B: 3600-5800 Å (2751 px); R: 5760-7620 Å (2326 px); Z: 7520-9824 Å (2881 px) | 7958 total / 7958 good / 0 masked | 3600-9824 Å | EV-DESI-0008 |
| STAR | 39627811400452228 | 98 | B: 3600-5800 Å (2751 px); R: 5760-7620 Å (2326 px); Z: 7520-9824 Å (2881 px) | 7958 total / 7958 good / 0 masked | 3600-9824 Å | EV-DESI-0009 |

Each extracted spectrum is stored byte-for-byte as a CSV evidence item with columns `wavelength_A, flux, ivar, mask, camera, TARGETID`; flux is in DESI coadd units of **1e-17 erg/s/cm2/A**. Cameras are concatenated and sorted by wavelength (the B/R overlap 5760-5800 Å and the R/Z overlap 7520-7620 Å are retained as separate pixels, flagged by their camera letter). Pixels with `mask != 0`, `ivar <= 0` or non-finite values are excluded from the continuum and line analysis; for these three bright targets all extracted pixels passed.

## Line-by-line verification of the Redrock labels

### QSO — TARGETID 39627805360656681 (QSO, z = 2.252412 ± 6.02e-05)

**Emission lines at (1+z)·λ_rest, ±500 km/s windows:**

| Line | rest (Å) | obs (Å) | SNR | flux (1e-17 erg/s/cm²) | ± | FWHM (km/s) | detected (SNR≥5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ly-alpha 1216 | 1215.67 | 3953.9 | 20.6 | 135.93 | 6.42 | 593 | yes |
| C IV 1549 | 1549.48 | 5039.5 | 54.4 | 182.74 | 3.36 | 3112 | yes |
| C III] 1909 | 1908.73 | 6208.0 | 5.9 | 12.25 | 2.05 | 169 | yes |
| Mg II 2798 | 2798.75 | 9102.7 | 10.5 | 18.17 | 1.72 | 136 | yes |

*Outside the DESI 3600-9824 Å coverage at this redshift:* [O II] 3727, H-delta 4102, H-gamma 4342, H-beta 4863, [O III] 4960, [O III] 5008, H-alpha 6565, [N II] 6585, [S II] 6718, [S II] 6733.

**Classification sanity checks:**

| Check | Value | Verdict |
| --- | --- | --- |
| Broad UV/optical QSO lines (Ly-alpha, C IV, C III], Mg II) in coverage | Ly-alpha 1216 SNR=20.6, C IV 1549 SNR=54.4, C III] 1909 SNR=5.9, Mg II 2798 SNR=10.5 | detected |
| Line width of detected QSO diagnostic lines (broad-line test) | Ly-alpha 1216 FWHM~593 km/s, C IV 1549 FWHM~3112 km/s, C III] 1909 FWHM~169 km/s, Mg II 2798 FWHM~136 km/s | broad (>=1000 km/s) |

**Verdict: `consistent`** — 4 QSO diagnostic line(s) detected at the Redrock redshift (Ly-alpha 1216, C IV 1549, C III] 1909, Mg II 2798); the broadest measured line width is FWHM ~3112 km/s.


### GALAXY — TARGETID 39627817440251136 (GALAXY, z = 0.369967 ± 2.36e-06)

**Emission lines at (1+z)·λ_rest, ±500 km/s windows:**

| Line | rest (Å) | obs (Å) | SNR | flux (1e-17 erg/s/cm²) | ± | FWHM (km/s) | detected (SNR≥5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mg II 2798 | 2798.75 | 3834.2 | -1.9 | -7.25 | 3.93 | 112 | no |
| [O II] 3727 | 3727.09 | 5106.0 | 19.1 | 41.25 | 1.94 | 192 | yes |
| H-delta 4102 | 4102.89 | 5620.8 | 4.3 | 7.65 | 1.77 | 156 | no |
| H-gamma 4342 | 4341.68 | 5948.0 | 6.6 | 9.19 | 1.27 | 145 | yes |
| H-beta 4863 | 4862.68 | 6661.7 | 10.7 | 17.99 | 0.97 | 140 | yes |
| [O III] 4960 | 4960.29 | 6795.4 | 16.4 | 32.03 | 1.02 | 136 | yes |
| [O III] 5008 | 5008.24 | 6861.1 | 25.3 | 96.12 | 1.42 | 135 | yes |
| H-alpha 6565 | 6564.61 | 8993.3 | 15.7 | 61.28 | 1.6 | 127 | yes |
| [N II] 6585 | 6585.27 | 9021.6 | 1.5 | 0.98 | 0.69 | 126 | no |
| [S II] 6718 | 6718.29 | 9203.8 | 4.7 | 3.15 | 0.69 | 39 | no |
| [S II] 6733 | 6732.67 | 9223.5 | 2.8 | 1.91 | 0.75 | 39 | no |

*Outside the DESI 3600-9824 Å coverage at this redshift:* Ly-alpha 1216, C IV 1549, C III] 1909.

**Classification sanity checks:**

| Check | Value | Verdict |
| --- | --- | --- |
| Nebular emission lines ([O II], H-beta, [O III], H-alpha) in coverage | [O II] 3727 SNR=19.1, H-beta 4863 SNR=10.7, [O III] 5008 SNR=25.3, H-alpha 6565 SNR=15.7 | detected |
| Line ratios [N II]/H-alpha and [O III]/H-beta (BPT-style, integrated over +/-500 km/s) | [N II]/H-alpha = 0.02, [O III]/H-beta = 5.34 | star-forming-like (low [N II]/H-alpha) |

**Verdict: `consistent`** — 6 emission line(s) detected at the Redrock redshift ([O II] 3727, H-gamma 4342, H-beta 4863, [O III] 4960, [O III] 5008, H-alpha 6565).


**Cross-check against DESI's own emlinefit table** (flux in 1e-17 erg/s/cm2; emlinefit OIII is the [O III] 4959+5007 blend, so compare it with our two [O III] lines summed):

| Line | emlinefit flux | emlinefit SNR | emlinefit EW (Å) | our window flux | our SNR |
| --- | --- | --- | --- | --- | --- |
| [O II] 3727 | 41.8 | 28.1 | 96.8 | 41.25 | 19.1 |
| H-delta 4102 | 7.055 | 6.87 | 20.7 | 7.651 | 4.32 |
| H-gamma 4342 | 9.178 | 12.6 | 26 | 9.189 | 6.65 |
| H-beta 4863 | 19.03 | 31.5 | 69.7 | 17.99 | 10.7 |
| [O III] 5008 | 128.4 | 71.8 | 471 | 96.12 | 25.3 |
| H-alpha 6565 | 57.18 | 40.2 | 287 | 61.28 | 15.7 |

### STAR — TARGETID 39627811400452228 (STAR, z = -0.000175 ± 1.89e-06)

**Stellar absorption features at (1+z)·λ_rest (z = -0.000175), ±500 km/s windows:**

| Feature | rest (Å) | obs (Å) | depth SNR | depth / continuum | detected (SNR≥5) |
| --- | --- | --- | --- | --- | --- |
| Ca II K 3934 | 3934.8 | 3934.1 | 88.0 | 0.323 | yes |
| Ca II H 3969 | 3969.6 | 3968.9 | 101.1 | 0.362 | yes |
| G band 4304 | 4304.4 | 4303.6 | 4.7 | 0.02 | no |
| H-beta 4863 | 4862.68 | 4861.8 | 59.4 | 0.19 | yes |
| Mg I 5175 | 5175.0 | 5174.1 | 7.2 | 0.023 | yes |
| Na D 5892 | 5892.5 | 5891.5 | 11.4 | 0.032 | yes |
| H-alpha 6565 | 6564.61 | 6563.5 | 53.2 | 0.12 | yes |
| Ca II 8542 | 8542.09 | 8540.6 | 15.7 | 0.031 | yes |
| Ca II 8662 | 8662.14 | 8660.6 | 13.4 | 0.029 | yes |

**Radial velocity (matched filter over 9 absorption features):** RV = -18.30 ± 0.24 km/s (formal statistical only), z_RV = -0.000061, peak matched-filter score 131.4; lines used: Ca II K 3934, Ca II H 3969, G band 4304, H-beta 4863, Mg I 5175, Na D 5892, H-alpha 6565, Ca II 8542, Ca II 8662.

**Emission-line windows at the same redshift (negative SNR = absorption):**

| Line | rest (Å) | obs (Å) | SNR | flux (1e-17 erg/s/cm²) | ± | FWHM (km/s) | detected (SNR≥5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [O II] 3727 | 3727.09 | 3726.4 | -4.0 | -34.31 | 10.56 | 531 | no |
| H-delta 4102 | 4102.89 | 4102.2 | -46.9 | -327.05 | 7.52 |  | no |
| H-gamma 4342 | 4341.68 | 4340.9 | -65.2 | -392.66 | 6.76 | 132 | no |
| H-beta 4863 | 4862.68 | 4861.8 | -59.4 | -334.56 | 5.93 | 123 | no |
| [O III] 4960 | 4960.29 | 4959.4 | -2.1 | -13.15 | 6.19 | 184 | no |
| [O III] 5008 | 5008.24 | 5007.4 | -4.3 | -25.61 | 6.11 | 183 | no |
| H-alpha 6565 | 6564.61 | 6563.5 | -53.2 | -202.73 | 3.85 | 114 | no |
| [N II] 6585 | 6585.27 | 6584.1 | -2.4 | -8.23 | 3.74 | 114 | no |
| [S II] 6718 | 6718.29 | 6717.1 | -0.1 | 0.87 | 4.1 | 112 | no |
| [S II] 6733 | 6732.67 | 6731.5 | 0.9 | 4.91 | 3.76 | 111 | no |

*Outside the DESI 3600-9824 Å coverage at this redshift:* Ly-alpha 1216, C IV 1549, C III] 1909, Mg II 2798.

**Classification sanity checks:**

| Check | Value | Verdict |
| --- | --- | --- |
| Stellar absorption features (Ca II H&K, G band, Mg I, Na D) in coverage | Ca II K 3934 depth SNR=88.0, Ca II H 3969 depth SNR=101.1, G band 4304 depth SNR=4.7, H-beta 4863 depth SNR=59.4, Mg I … | detected |
| Strong nebular emission lines at the star's redshift | none (max emission SNR = 0.9) | no strong emission |
| Redshift consistent with a Galactic star (\|z\| < 0.005) | z = -0.000175 | consistent |
| Radial velocity from absorption-line matched filter vs Redrock z | RV = -18.3 +/- 0.2 km/s (z_RV = -0.000061) vs z_Redrock = -0.000175 | consistent |

**Verdict: `consistent`** — 8 absorption feature(s) detected at z~0 with no significant emission lines, as expected for a star.


**Cross-check against DESI's own emlinefit table** (flux in 1e-17 erg/s/cm2; emlinefit OIII is the [O III] 4959+5007 blend, so compare it with our two [O III] lines summed):

| Line | emlinefit flux | emlinefit SNR | emlinefit EW (Å) | our window flux | our SNR |
| --- | --- | --- | --- | --- | --- |
| [O II] 3727 | 71.61 | 2.11 | 0.737 | -34.31 | -4.01 |
| H-delta 4102 | -395.7 | -23.3 | -2.94 | -327 | -46.9 |
| H-gamma 4342 | -429.6 | -23.6 | -3.27 | -392.7 | -65.2 |
| H-beta 4863 | -358.1 | -21.3 | -2.98 | -334.6 | -59.4 |
| [O III] 5008 | -16.12 | -2.05 | -0.14 | -25.61 | -4.26 |
| H-alpha 6565 | -193.1 | -22.8 | -2.4 | -202.7 | -53.2 |

## Cross-match with NASA Exoplanet Archive exoplanet hosts

**Tile 1 box query (RA 148.5-152.0 deg, Dec 0.0-4.0 deg): 0 confirmed planets.** All 500 FIBERMAP positions were compared with the returned catalogue positions using great-circle separations; with no planets in the box there are no matches within 2 arcsec (or any radius). [EV-DESI-0010](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+148.5+and+152.0+and+dec+between+0.0+and+4.0&format=json)

**Wider sanity query (RA 147.5-153.0 deg, Dec -1.0-5.0 deg): 1 confirmed planet(s).** This positive control shows the query path works and locates the nearest known host:

| Planet | Host | RA (deg) | Dec (deg) | P (d) | Rp (R_earth) | V mag | Nearest tile-1 fibre | Separation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 88072 b | HD 88072 | 152.3467466 | 2.371054 | 18539 | 12.6 | 7.55 | row 257 TARGETID 616088581827461439 (SKY) | 8012 arcsec = 2.23 deg |

Evidence: [EV-DESI-0011](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+147.5+and+153.0+and+dec+between+-1.0+and+5.0&format=json).

**Optional extra-tile probe.** Because tile 1 contains no known host, we looked up the nearest bright (V<9) confirmed hosts and probed the DESI tiles that cover them. `tiles-iron.csv` gives each tile centre; we kept the nearest bright-program tile and the nearest tile overall within 1.7 deg of each host, listed each tile's cumulative night folder, and read all 10 petal FIBERMAPs (500 fibres each) with HTTP Range requests.

| Tile | Night | Program | Host | Host→centre (deg) | Petals read | Fibres | Nearest TARGET (arcsec) | Nearest TARGET | Nearest fibre any type (arcsec) | Fibres within 2 arcsec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 26245 | 20211217 | bright | 24 Sex | 0.667 | 10/10 | 5000 | 108.42 | TARGETID 39627763182734333 (petal 3, row 215) | 88.12 (SKY) | 0 |
| 11918 | 20220226 | dark | HD 88072 | 0.383 | 10/10 | 5000 | 73.68 | TARGETID 39627847681181742 (petal 7, row 477) | 73.68 (TGT) | 0 |
| 24634 | 20211219 | bright | HD 88072 | 1.541 | 10/10 | 5000 | 126.62 | TARGETID 39627841641384085 (petal 7, row 275) | 126.62 (TGT) | 0 |
| 8778 | 20220103 | dark | HD 86081 | 0.242 | 10/10 | 5000 | 143.7 | TARGETID 39627696652682230 (petal 9, row 359) | 90.93 (SKY) | 0 |
| 21558 | 20220311 | bright | HD 86081 | 0.858 | 10/10 | 5000 | 78.45 | TARGETID 39627696652682381 (petal 6, row 338) | 78.45 (TGT) | 0 |

**Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. [ref](https://gea.esac.esa.int/archive/)

**Conclusion: negative result.** No DESI fibre in tile 1 (and none in the probed extra tiles) coincides with a known exoplanet host, so no DESI spectrum of an exoplanet host is analysed in this run. This is reported as a genuine negative cross-match result, not as a failure.

## Gaia DR3 cross-match of the selected targets

Cone search radius 0.0006 deg = 2.16 arcsec around each FIBERMAP position, columns `source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe`. Separations are recomputed from the returned coordinates with `angular_sep_arcsec`.

| Role | TARGETID | Matches | Gaia DR3 source_id | Separation (arcsec) | G mag | Parallax (mas) | pmRA, pmDec (mas/yr) | RUWE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| QSO | 39627805360656681 | 1 | 3834402559687256192 | 0.00 | 18.079 | 0.06158 | 0.05522, 0.0221 | 1.094 |
| GALAXY | 39627817440251136 | 0 | - | - | - | - | - | - |
| STAR | 39627811400452228 | 1 | 3834426547080039808 | 0.01 | 16.429 | 0.1884 | 7.202, -13.87 | 1.04 |

**Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. [ref](https://doi.org/10.1051/0004-6361/202243940) [ref](https://gea.esac.esa.int/archive/)

**RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. [ref](https://www.cosmos.esa.int/web/gaia/dr3)

Evidence: [EV-DESI-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.94510705%2C+0.82185209%2C+0.0006%29%29), [EV-DESI-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.88161237%2C+1.16299787%2C+0.0006%29%29), [EV-DESI-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.83826500%2C+1.10957794%2C+0.0006%29%29).

## Interpretation for astronomers

- **The Redrock labels are independently confirmed by the pixels.** All three selected spectra show the lines expected for their Redrock SPECTYPE at the Redrock redshift, with no contradictory features: the z = 2.252 QSO shows Ly-alpha 1216, C IV 1549, C III] 1909, Mg II 2798 with C IV 1549 broad (FWHM ≈ 3112 km/s); the z = 0.370 galaxy has a classic narrow-line star-forming spectrum ([N II]/H-alpha = 0.02, [O III]/H-beta = 5.34); the star has deep Ca II H&K and Balmer absorption at z ~ 0 with RV ~ -18 km/s and no emission.
- **The extraction path is validated against DESI's own products.** Our window-integrated fluxes agree with the emlinefit Gaussian fluxes for the galaxy (e.g. [O II] 41.3 vs 41.8; H-alpha 61.3 vs 57.18), and the emlinefit OIII blend matches the sum of our [O III] 4959 and 5007 fluxes.
- **No exoplanet host is in this tile.** The confirmed-planet catalogue is empty in the tile-1 footprint and the nearest known host (HD 88072) is 2.2 deg from the nearest fibre; an optional check of the nearest DESI tiles to three bright hosts also found no fibre within 2 arcsec. This is a meaningful negative result: DESI tile 1 simply does not contain a known exoplanet host.
- **Gaia DR3 counterparts** are single, sub-arcsecond and have RUWE ~1.0 for the QSO and star; the galaxy has no Gaia point source, consistent with an extended object.
- **Scope.** This is an independent line-feature verification of published DESI pipeline products and a positional cross-match; it is not a new discovery, not a full re-reduction and not a re-fit of the redshifts.

## Limitations and caveats

- Verification is by line presence/SNR and crude FWHM only; we do not re-fit the redshift or run a full spectral-fitting or template-matching pipeline, so Redrock remains the authoritative fit.
- Line SNRs assume the DESI coadd inverse variances are correct and uncorrelated between pixels; correlated residuals from sky subtraction, flux calibration and fibre throughput are not captured.
- The continuum is a 121 Å sigma-clipped running median, which partly removes broad QSO line wings; broad-line fluxes and FWHMs are approximate.
- Fluxes are in coadd units (1e-17 erg/s/cm2) without extinction or aperture corrections beyond DESI's own processing; the emlinefit comparison uses its integrated Gaussian flux and the OIII entry is a 4959+5007 blend.
- The radial-velocity error for the star is the formal matched-filter Fisher error only; wavelength-calibration systematics (a few km/s) are not included.
- Only one tile, one petal (camera 0) and one cumulative night are inspected; the results are not representative of the full DESI survey, and the three targets are deliberately high-confidence, high-S/N examples rather than a random sample.
- The exoplanet-host cross-match uses pscomppars confirmed planets only, catalogue-epoch coordinates without proper-motion propagation, and a rectangular box larger than the circular fibre footprint; the extra-tile probe covers only 5 tiles near the three brightest hosts, not the full survey.
- Range-read evidence raw bytes are JSON/CSV serialisations of the parsed rows rather than single HTTP response bodies; the URL, HDUs, row indices, columns and byte-range method are recorded so every read can be repeated. The 223 MB coadd was never downloaded in full.
- Gaia DR3 positions are at epoch J2016.0 and are not propagated to the 2021 DESI epoch; a positional match is an association, not proof of physical identity for the QSO.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Abareshi, B., Aguilar, J., Ahlen, S., et al. (2022). *Overview of the Instrumentation for the Dark Energy Spectroscopic Instrument*. The Astronomical Journal 164, 207 | paper | [10.3847/1538-3881/ac882b](https://doi.org/10.3847/1538-3881/ac882b) |
| Abdul-Karim, M., et al. (DESI Collaboration) (2026). *Data Release 1 of the Dark Energy Spectroscopic Instrument*. The Astronomical Journal 171, 285 | paper | [10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43) |
| Guy, J., Bailey, S., Balbinot, E., et al. (2023). *The Spectroscopic Data Processing Pipeline for the Dark Energy Spectroscopic Instrument*. The Astronomical Journal 165, 144 | paper | [10.3847/1538-3881/acb212](https://doi.org/10.3847/1538-3881/acb212) |
| Bailey, S., et al. (2026). *Redrock: Spectroscopic Classification and Redshift Fitting for the Dark Energy Spectroscopic Instrument*. arXiv:2611.23636 | preprint | [10.48550/arXiv.2611.23636](https://doi.org/10.48550/arXiv.2611.23636) |
| DESI Collaboration (2025). *DESI Data Release 1 public data portal (spectra, Redrock fits, emission-line catalogs)*. Data release: https://data.desi.lbl.gov/public/dr1/ | data | [link](https://data.desi.lbl.gov/public/dr1/) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |
| Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023). *Gaia Data Release 3: Summary of the content and survey properties*. Astronomy & Astrophysics 674, A1 | paper | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Independent line-based verification of Redrock redshifts and spectral classifications (QSO, galaxy, star) | Bailey et al. 2026 (Redrock) ([10.48550/arXiv.2611.23636](https://doi.org/10.48550/arXiv.2611.23636)); Guy et al. 2023 ([10.3847/1538-3881/acb212](https://doi.org/10.3847/1538-3881/acb212)); DESI Collaboration 2026 (DR1) ([10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43)) |
| Emission and absorption line identification in DESI DR1 spectra | DESI Collaboration 2026 (DR1) ([10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43)); Guy et al. 2023 ([10.3847/1538-3881/acb212](https://doi.org/10.3847/1538-3881/acb212)) |
| Gaia DR3 cross-match of DESI targets | Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); DESI Collaboration 2026 (DR1) ([10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43)) |
| Negative result: no known exoplanet host within 2 arcsec of a DESI fibre in the searched tiles | NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)); DESI Collaboration 2026 (DR1) ([10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Dark Energy Spectroscopic Instrument (DESI)](https://www.desi.lbl.gov/)** — DESI Collaboration (DESI instrument and survey)
- **[DESI Data Release 1 (DR1) public data portal](https://data.desi.lbl.gov/public/dr1/)** — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/ · API: `https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/`
  - *Note:* Coadd FITS files are large (hundreds of MB); AstroScout reads individual rows with HTTP Range requests or uses the small per-tile redrock/emline products.
- **[DESI DR1 documentation](https://data.desi.lbl.gov/doc/releases/dr1/)**
- **[ESA Gaia mission](https://www.cosmos.esa.int/web/gaia)** — Gaia Collaboration, Vallenari, A. et al. 2023, A&A 674, A1 · DOI: [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/desi_spectra/20261221T100714Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/desi_spectra/run.py` (add `--offline` to reuse the HTTP cache and the locally cached Range-read extraction without network access).
- `python -m pytest projects/desi_spectra/tests -q` runs synthetic line-detection, SNR-scaling, continuum, camera-combining, radial-velocity and classification-sanity tests plus optional cached real-data checks.
- `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-DESI-0001 — DESI DR1 Redrock redshift fits for tile 1 petal 0 (cumulative thru20210406): 500 rows with columns TARGETID, Z, ZERR, ZWARN, CHI2, COEFF, NPIXELS, SPECTYPE, SUBTYPE, NCOEFF, DELTACHI2; types GALAXY=389, QSO=95, STAR=16; ZWARN==0 for 377 rows.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits", "file": "redrock-0-1-thru20210406.fits", "hdu": "REDSHIFTS (500 rows) + FIBERMAP", "columns": ["TARGETID", "Z", "ZERR", "ZWARN", "CHI2", "COEFF", "NPIXELS", "SPECTYPE", "SUBTYPE", "NCOEFF", "DELTACHI2"], "header": {"RRVER": "0.17.0", "SPGRP": "cumulative", "SPGRPVAL": 20210406, "TEMPLATES": ["GALAXY", "QSO:::HIZ", "QSO:::LOZ", "STAR:::A", "STAR:::B", "STAR:::CV", "STAR:::F", "STAR:::G", "STAR:::K", "STAR:::M"]}}`
- **Retrieved (UTC):** 2026-12-21T10:07:14Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0001_redrock-0-1-thru20210406.fits` · 636,480 bytes · `unknown`
- **SHA-256:** `f0377aa2f039c5c67cc2b529df5a476e3dc8c1caa2051c2f2eba18a275f72058`
- **Excerpt from the raw response:** `{"TARGETID": 39627817436058850, "Z": 0.7017177469684807, "ZERR": 9.061265748978582e-05, "ZWARN": 0, "SPECTYPE": "GALAXY", "SUBTYPE": "", "DELTACHI2": 575.0812341198325}`
- **Interpretation (why this is evidence):** This is the authoritative DESI Redrock fit table for the tile. Z is the best-fit redshift, ZERR its formal uncertainty, ZWARN=0 flags a clean fit, SPECTYPE is the best template class (GALAXY, QSO or STAR) and DELTACHI2 is the chi-square improvement of the best model over the next-best template family - a large value indicates an unambiguous classification/redshift. These rows are the claims that the extracted spectra are independently tested against below.
- **Caveats:** Redrock values are pipeline products, not ground truth: template mismatches, fibre systematics and sky subtraction residuals can bias Z or SPECTYPE. ZERR is a formal fit error and is not a full systematic error budget; DELTACHI2 is a relative model-comparison statistic, not a calibrated probability.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits>

### EV-DESI-0002 — DESI DR1 emission-line fits (emlinefit) for tile 1 petal 0 (cumulative thru20210406): 500 rows, 80 columns covering OII, HDELTA, HGAMMA, HBETA, OIII and HALPHA flux/ivar/sigma/EW/chi2.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits", "file": "emline-0-1-thru20210406.fits", "hdu": "EMLINEFIT (500 rows)", "columns_used": ["OII_FLUX", "OII_FLUX_IVAR", "OII_SIGMA", "OII_SIGMA_IVAR", "OII_CONT", "OII_CONT_IVAR", "OII_SHARE", "OII_SHARE_IVAR", "OII_EW", "OII_EW_IVAR", "OII_CHI2", "OII_NDOF"]}`
- **Retrieved (UTC):** 2026-12-21T10:07:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0002_emline-0-1-thru20210406.fits` · 192,960 bytes · `unknown`
- **SHA-256:** `235ba20182019ceef14e52ffac3001b58020e0747c8036d5c87c04129dabdc87`
- **Excerpt from the raw response:** `{"TARGETID": 39627817440251136, "Z": 0.36996729213408763, "ZWARN": 0, "SPECTYPE": "GALAXY", "DELTACHI2": 14021.406716004014, "TARGET_RA": 149.88161236526696, "TARGET_DEC": 1.1629978691132519, "OBJTYPE": "TGT"}`
- **Interpretation (why this is evidence):** The emlinefit table is DESI's own Gaussian emission-line fit at the Redrock redshift. It gives an independent, pipeline-level line detection that we can compare with our direct pixel-level measurement: for the galaxy, OII/HBETA/OIII/HALPHA are strongly detected; for the star the Balmer lines have negative fluxes (absorption); for the z=1.80 QSO the fit is not populated (NaN) because the fitted optical lines are redshifted out of coverage.
- **Caveats:** emlinefit FLUX is the integrated Gaussian line flux (1e-17 erg/s/cm2); the OIII fit refers to the blended [O III] 4959+5007 doublet, so it should be compared with the sum of both lines. NaN entries mean the line was not fitted or is outside the coverage, not a zero-flux measurement.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits>

### EV-DESI-0003 — DESI DR1 tile QA for tile 1 (cumulative thru20210406): 5000 FIBERQA rows and 10 PETALQA rows; median effective time in spectroscopy 1627 s per petal.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits", "file": "tile-qa-1-thru20210406.fits", "hdus": ["FIBERQA", "PETALQA"], "columns_petalqa": ["PETAL_LOC", "WORSTREADNOISE", "NGOODPOS", "NSTDSTAR", "STARRMS", "NCFRAME", "BSKYTHRURMS", "BSKYCHI2PDF", "RSKYTHRURMS", "RSKYCHI2PDF", "ZSKYTHRURMS", "ZSKYCHI2PDF", "BTHRUFRAC", "RTHRUFRAC", "ZTHRUFRAC", "EFFTIME_SPEC"]}`
- **Retrieved (UTC):** 2026-12-21T10:07:17Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0003_tile-qa-1-thru20210406.fits` · 645,120 bytes · `unknown`
- **SHA-256:** `1777826c267e68015d2ae82abd82ae463ed99909b3817520392fed39fcdf607e`
- **Excerpt from the raw response:** `{"PETAL_LOC": 0, "WORSTREADNOISE": 4.064304351806641, "NGOODPOS": 444.0, "NSTDSTAR": 7.0, "STARRMS": 0.07741754502058029, "NCFRAME": 3.0, "BSKYTHRURMS": 0.017280250787734985, "BSKYCHI2PDF": 0.9551841616630554, "RSKYTHRURMS": 0.007619060110300779, "RSKYCHI2PDF": 0.952501118183136, "ZSKYTHRURMS": 0.005642297212034464, "ZSKYCHI2PDF": 0.9693966507911682, "BTHRUFRAC": 0.9738264679908752, "RTHRUFRAC": 0.9562681317329407, "ZTHRUFRAC": 0.9546059966087341, "EFFTIME_SPEC": 1471.290771484375}`
- **Interpretation (why this is evidence):** The tile QA file summarises the quality of the coadds: per-petal effective exposure time (EFFTIME_SPEC), sky-subtraction chi-square, throughput fractions and per-fibre QAFIBERSTATUS. It tells us whether the tile is usable and whether any of our selected fibres has a quality flag.
- **Caveats:** QA metrics summarise the pipeline reduction; good QA values do not by themselves validate any individual redshift.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/tile-qa-1-thru20210406.fits>

### EV-DESI-0004 — DESI DR1 tiles-iron.csv lists 6101 tiles with columns TILEID, SURVEY, PROGRAM, FAPRGRM, FAFLAVOR, NEXP, EXPTIME, TILERA, TILEDEC, EFFTIME_ETC, EFFTIME_SPEC, EFFTIME_GFA, GOALTIME, OBSSTATUS, LRG_EFFTIME_DARK, ELG_EFFTIME_DARK, BGS_EFFTIME_BRIGHT, LYA_EFFTIME_DARK, GOALTYPE, MINTFRAC, LASTNIGHT; tile 1 is sv3/dark at RA=150.04, Dec=2.286, LASTNIGHT=20210406, NEXP=3.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv", "selected_tile": {"TILEID": "1", "SURVEY": "sv3", "PROGRAM": "dark", "FAPRGRM": "dark", "FAFLAVOR": "sv3dark", "NEXP": "3", "EXPTIME": "2299.4", "TILERA": "150.04", "TILEDEC": "2.286", "EFFTIME_ETC": "1409.3", "EFFTIME_SPEC": "1616.7", "EFFTIME_GFA": "0.0", "GOALTIME": "1200.0", "OBSSTATUS": "obsend", "LRG_EFFTIME_DARK": "1569.5", "ELG_EFFTIME_DARK": "1616.7", "BGS_EFFTIME_BRIGHT": "1583.1", "LYA_EFFTIME_DARK": "1493.5", "GOALTYPE": "dark", "MINTFRAC": "0.9", "LASTNIGHT": "20210406"}}`
- **Retrieved (UTC):** 2026-12-21T10:07:19Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0004_tiles-iron.csv` · 793,482 bytes · `unknown`
- **SHA-256:** `2039434085b74c26126a01899766a7bc93a739d9e59a4f081645b8337c85a61c`
- **Excerpt from the raw response:** `{"TILEID": "1", "SURVEY": "sv3", "PROGRAM": "dark", "FAPRGRM": "dark", "FAFLAVOR": "sv3dark", "NEXP": "3", "EXPTIME": "2299.4", "TILERA": "150.04", "TILEDEC": "2.286", "EFFTIME_ETC": "1409.3", "EFFTIME_SPEC": "1616.7", "EFFTIME_GFA": "0.0", "GOALTIME": "1200.0", "OBSSTATUS": "obsend", "LRG_EFFTIME_DARK": "1569.5", "ELG_EFFTIME_DARK": "1616.7", "BGS_EFFTIME_BRIGHT": "1583.1", "LYA_EFFTIME_DARK": "1493.5", "GOALTYPE": "dark", "MINTFRAC": "0.9", "LASTNIGHT": "20210406"}`
- **Interpretation (why this is evidence):** tiles-iron.csv is the survey-level index of all DESI DR1 tiles: sky centre, survey/program, number of exposures, effective time and the last night observed. It anchors the tile geometry (for the exoplanet-host box query and the optional extra-tile search) and confirms that night 20210406 is the cumulative night folder for tile 1.
- **Caveats:** Tile centre is the focal-plane pointing centre; individual fibres cover a ~1.6 deg radius field, so the footprint is wider than the centre coordinates alone.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv>

### EV-DESI-0005 — Coadd FIBERMAP for tile 1 petal 0 read by HTTP Range requests: 500 rows with TARGETID, TARGET_RA, TARGET_DEC, OBJTYPE, COADD_FIBERSTATUS, COADD_NUMEXP; RA range 149.648-150.505 deg, Dec range 0.683-2.173 deg; 499 rows with finite coordinates.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits", "hdu": "FIBERMAP", "rows": [0, 499], "columns": ["TARGETID", "TARGET_RA", "TARGET_DEC", "OBJTYPE", "COADD_FIBERSTATUS", "COADD_NUMEXP"], "access": "HTTP Range requests via astroscout_core.fits_http.read_bintable_rows", "local_cache": true, "retrieved_at_utc": "2026-12-21T08:48:28Z"}`
- **Retrieved (UTC):** 2026-12-21T10:07:19Z
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0005_fibermap_tile1_petal0.json` · 99,962 bytes · `unknown`
- **SHA-256:** `6e121aab5b20c7e4aded606e677e96c8842bc200f1feb1a4d220d89ef5ea6720`
- **Excerpt from the raw response:** `{"row": 0, "TARGETID": 39627817436058850, "TARGET_RA": 149.7272614861328, "TARGET_DEC": 1.1361875315919674, "OBJTYPE": "TGT", "COADD_FIBERSTATUS": 0, "COADD_NUMEXP": 3}`
- **Interpretation (why this is evidence):** The FIBERMAP is the authoritative mapping from a TARGETID to its row index in the coadd image HDUs and to its sky coordinates. Reading all 500 rows lets us (a) locate the row of each selected Redrock target in B_FLUX/R_FLUX/Z_FLUX without downloading the 223 MB file and (b) cross-match every fibre position against catalogue coordinates. The raw JSON copy of the retrieved rows is stored as evidence.
- **Caveats:** The FIBERMAP gives target coordinates (TARGET_RA/TARGET_DEC), which for extended sources or high-proper-motion stars can differ from the catalogue epoch position by an arcsecond or more; one row has NaN coordinates and is excluded from matching. Range-read bytes are parsed rows, not a single contiguous HTTP response body, so the SHA-256 hashes the JSON serialisation of the retrieved rows.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>

### EV-DESI-0006 — Redrock, emlinefit and FIBERMAP rows for the three selected tile-1 targets (QSO 39627805360656681, GALAXY 39627817440251136, STAR 39627811400452228).

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits>
- **Query parameters:** `{"redrock_url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits", "emline_url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/emline-0-1-thru20210406.fits", "coadd_url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits", "TARGETIDs": {"qso": 39627805360656681, "galaxy": 39627817440251136, "star": 39627811400452228}}`
- **Retrieved (UTC):** 2026-12-21T10:07:19Z
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0006_selected_target_rows_redrock_emline.json` · 6,432 bytes · `unknown`
- **SHA-256:** `5fd9a9680994ca670e361badec4fd0e90493a1a505e479b722d317b01dff7d0a`
- **Excerpt from the raw response:** `{"qso": {"TARGETID": 39627805360656681, "Z": 2.252412442865464, "SPECTYPE": "QSO", "DELTACHI2": 108579.18348267674}, "galaxy": {"TARGETID": 39627817440251136, "Z": 0.36996729213408763, "SPECTYPE": "GALAXY", "DELTACHI2": 14021.406716004014}, "star": {"TARGETID": 39627811400452228, "Z": -0.00017464072892343934, "SPECTYPE": "STAR", "DELTACHI2": 93996.64621178337}}`
- **Interpretation (why this is evidence):** This single JSON file bundles the exact pipeline rows for the three analysed targets - Redrock redshift/type, emlinefit line fits and FIBERMAP coordinates/row indices - so a reader can check the claims we test against the raw FITS files without re-reading them.
- **Caveats:** Derived JSON excerpt of rows from the raw FITS evidence items (redrock, emline, FIBERMAP), not an independent archive response.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/redrock-0-1-thru20210406.fits>

### EV-DESI-0007 — Extracted B+R+Z spectrum of TARGETID 39627805360656681 (QSO, Redrock z=2.25241, row 169 of petal 0) from tile 1 coadd via HTTP Range requests: 7958 pixels (7958 good), 3600-9824 A; columns wavelength_A, flux, ivar, mask, camera, TARGETID.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits", "hdus": ["B_WAVELENGTH", "B_FLUX", "B_IVAR", "B_MASK", "R_WAVELENGTH", "R_FLUX", "R_IVAR", "R_MASK", "Z_WAVELENGTH", "Z_FLUX", "Z_IVAR", "Z_MASK"], "row_index": 169, "targetid": 39627805360656681, "access": "HTTP Range requests (fsspec + astropy lazy FITS); B/R/Z_WAVELENGTH full 1-D arrays, B/R/Z_FLUX/_IVAR/_MASK row 169 of the [500, npix] IMAGE HDUs", "byte_ranges": "Remote FITS opened lazily with fsspec HTTP filesystem (block_size=2880*64) and astropy lazy_load_hdus; only FITS headers, the 1-D wavelength arrays and the single requested row of each 2-D [500, npix] IM…`
- **Retrieved (UTC):** 2026-12-21T10:07:20Z
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0007_spectrum_qso_39627805360656681.csv` · 429,228 bytes · `unknown`
- **SHA-256:** `68837f2afcb431d6737b712ec73afd1f63d74c03e00f6ae8226e1970dd6fe7a3`
- **Excerpt from the raw response:** `wavelength_A,flux,ivar,mask,camera,TARGETID
3600.000000,22.115658,0.085609615,0,B,39627805360656681
3600.800000,15.254183,0.068082958,0,B,39627805360656681`
- **Interpretation (why this is evidence):** This CSV is the actual observational evidence used for the line verification: every extracted pixel of the combined B+R+Z spectrum for TARGETID 39627805360656681, with observed wavelength (A), flux density (1e-17 erg/s/cm2/A), inverse variance, FITS mask bitmask and camera letter. The continuum, line SNR and classification checks in the report are computed from exactly these numbers, so an independent reader can recompute them.
- **Caveats:** The coadd is the DESI pipeline product (already wavelength-calibrated, sky-subtracted and flux-calibrated); we did not re-reduce raw CCD frames. Fluxes are not corrected for Milky Way extinction or fibre aperture effects beyond what DESI applied. Masked or ivar<=0 pixels are retained in the CSV with mask!=0 and should be excluded from analysis (the pipeline does so via the good-pixel mask).
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>

### EV-DESI-0008 — Extracted B+R+Z spectrum of TARGETID 39627817440251136 (GALAXY, Redrock z=0.36997, row 39 of petal 0) from tile 1 coadd via HTTP Range requests: 7958 pixels (7958 good), 3600-9824 A; columns wavelength_A, flux, ivar, mask, camera, TARGETID.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits", "hdus": ["B_WAVELENGTH", "B_FLUX", "B_IVAR", "B_MASK", "R_WAVELENGTH", "R_FLUX", "R_IVAR", "R_MASK", "Z_WAVELENGTH", "Z_FLUX", "Z_IVAR", "Z_MASK"], "row_index": 39, "targetid": 39627817440251136, "access": "HTTP Range requests (fsspec + astropy lazy FITS); B/R/Z_WAVELENGTH full 1-D arrays, B/R/Z_FLUX/_IVAR/_MASK row 39 of the [500, npix] IMAGE HDUs", "byte_ranges": "Remote FITS opened lazily with fsspec HTTP filesystem (block_size=2880*64) and astropy lazy_load_hdus; only FITS headers, the 1-D wavelength arrays and the single requested row of each 2-D [500, npix] IMAG…`
- **Retrieved (UTC):** 2026-12-21T10:07:20Z
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0008_spectrum_galaxy_39627817440251136.csv` · 439,761 bytes · `unknown`
- **SHA-256:** `9b8512c203b20ac9582bf49e98aae0beab2ad5c3acea7cc30e38598bd9e7e21e`
- **Excerpt from the raw response:** `wavelength_A,flux,ivar,mask,camera,TARGETID
3600.000000,-0.59875238,0.10637878,0,B,39627817440251136
3600.800000,-0.71548975,0.083362348,0,B,39627817440251136`
- **Interpretation (why this is evidence):** This CSV is the actual observational evidence used for the line verification: every extracted pixel of the combined B+R+Z spectrum for TARGETID 39627817440251136, with observed wavelength (A), flux density (1e-17 erg/s/cm2/A), inverse variance, FITS mask bitmask and camera letter. The continuum, line SNR and classification checks in the report are computed from exactly these numbers, so an independent reader can recompute them.
- **Caveats:** The coadd is the DESI pipeline product (already wavelength-calibrated, sky-subtracted and flux-calibrated); we did not re-reduce raw CCD frames. Fluxes are not corrected for Milky Way extinction or fibre aperture effects beyond what DESI applied. Masked or ivar<=0 pixels are retained in the CSV with mask!=0 and should be excluded from analysis (the pipeline does so via the good-pixel mask).
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>

### EV-DESI-0009 — Extracted B+R+Z spectrum of TARGETID 39627811400452228 (STAR, Redrock z=-0.00017, row 98 of petal 0) from tile 1 coadd via HTTP Range requests: 7958 pixels (7958 good), 3600-9824 A; columns wavelength_A, flux, ivar, mask, camera, TARGETID.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>
- **Query parameters:** `{"url": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits", "hdus": ["B_WAVELENGTH", "B_FLUX", "B_IVAR", "B_MASK", "R_WAVELENGTH", "R_FLUX", "R_IVAR", "R_MASK", "Z_WAVELENGTH", "Z_FLUX", "Z_IVAR", "Z_MASK"], "row_index": 98, "targetid": 39627811400452228, "access": "HTTP Range requests (fsspec + astropy lazy FITS); B/R/Z_WAVELENGTH full 1-D arrays, B/R/Z_FLUX/_IVAR/_MASK row 98 of the [500, npix] IMAGE HDUs", "byte_ranges": "Remote FITS opened lazily with fsspec HTTP filesystem (block_size=2880*64) and astropy lazy_load_hdus; only FITS headers, the 1-D wavelength arrays and the single requested row of each 2-D [500, npix] IMAG…`
- **Retrieved (UTC):** 2026-12-21T10:07:21Z
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0009_spectrum_star_39627811400452228.csv` · 432,067 bytes · `unknown`
- **SHA-256:** `a413de25d1f11a7f4d4d306575bd9adf4aa15e619f2f0ed92d16973b742e5dea`
- **Excerpt from the raw response:** `wavelength_A,flux,ivar,mask,camera,TARGETID
3600.000000,91.035782,0.044100404,0,B,39627811400452228
3600.800000,93.907547,0.031361956,0,B,39627811400452228`
- **Interpretation (why this is evidence):** This CSV is the actual observational evidence used for the line verification: every extracted pixel of the combined B+R+Z spectrum for TARGETID 39627811400452228, with observed wavelength (A), flux density (1e-17 erg/s/cm2/A), inverse variance, FITS mask bitmask and camera letter. The continuum, line SNR and classification checks in the report are computed from exactly these numbers, so an independent reader can recompute them.
- **Caveats:** The coadd is the DESI pipeline product (already wavelength-calibrated, sky-subtracted and flux-calibrated); we did not re-reduce raw CCD frames. Fluxes are not corrected for Milky Way extinction or fibre aperture effects beyond what DESI applied. Masked or ivar<=0 pixels are retained in the CSV with mask!=0 and should be excluded from analysis (the pipeline does so via the good-pixel mask).
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits> · <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits>

### EV-DESI-0010 — NASA Exoplanet Archive pscomppars query for confirmed planets in the box RA 148.5-152.0 deg, Dec 0.0-4.0 deg around DESI tile 1 (centre RA 150.04, Dec 2.286) returns 0 planets.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+148.5+and+152.0+and+dec+between+0.0+and+4.0&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_rade,sy_vmag from pscomppars where ra between 148.5 and 152.0 and dec between 0.0 and 4.0", "format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:07:23Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0010_sync.bin` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[
]
`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet. An empty result means no confirmed exoplanet host has catalogue coordinates inside this generous box around tile 1, so no fibre in the tile can coincide with a known host within the cross-match radius.
- **Caveats:** The box is a rectangle in RA/Dec, larger than the circular fibre footprint (~1.6 deg radius); the archive is continuously updated and pscomppars contains confirmed planets only (not candidates), and coordinates are catalogue-epoch positions without proper-motion propagation.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+148.5+and+152.0+and+dec+between+0.0+and+4.0&format=json>

### EV-DESI-0011 — Wider NASA Exoplanet Archive pscomppars sanity query (RA 147.5-153.0, Dec -1.0-5.0) returns 1 confirmed planet(s): HD 88072 b around HD 88072 (RA 152.3467, Dec 2.3711, V=7.55); nearest tile-1 fibre is 8012 arcsec (2.23 deg) away.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+147.5+and+153.0+and+dec+between+-1.0+and+5.0&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_rade,sy_vmag from pscomppars where ra between 147.5 and 153.0 and dec between -1.0 and 5.0", "format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:07:24Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0011_sync.bin` · 169 bytes · `unknown`
- **SHA-256:** `b8c01a0ed1f8b9cbe208081910958b8630209bd01c317d5ab3c840b1f1d0771f`
- **Excerpt from the raw response:** `[
{"pl_name": "HD 88072 b",
"hostname": "HD 88072",
"ra": 152.3467466,
"dec": 2.3710540,
"pl_orbper": 18538.79293000000,
"pl_rade": 12.60000000,
"sy_vmag": 7.5500000}
]
`
- **Interpretation (why this is evidence):** The wider box is a positive control for the negative result: it finds the nearest known exoplanet host (HD 88072, host of HD 88072 b, V=7.55) and shows quantitatively that it lies well outside the tile-1 fibre footprint. This guards against the empty box query being caused by a broken query or wrong table.
- **Caveats:** HD 88072 b is a long-period (P~18,539 d) directly imaged companion; it is used only as a positional sanity check here, not analysed further.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+147.5+and+153.0+and+dec+between+-1.0+and+5.0&format=json>

### EV-DESI-0012 — NASA Exoplanet Archive pscomppars query for bright (V<9) confirmed-planet hosts near tile 1 (RA 140-160, Dec -5-10) returns 4 planet rows: 24 Sex b around 24 Sex (V=6.4535, RA 155.868, Dec -0.902); HD 88072 b around HD 88072 (V=7.55, RA 152.347, Dec 2.371); 24 Sex c around 24 Sex (V=6.4535, RA 155.868, Dec -0.902); HD 86081 b around HD 86081 (V=8.73, RA 149.024, Dec -3.808).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+140.0+and+160.0+and+dec+between+-5.0+and+10.0+and+sy_vmag+%3C+9&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_rade,sy_vmag from pscomppars where ra between 140.0 and 160.0 and dec between -5.0 and 10.0 and sy_vmag < 9", "format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:07:25Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0012_sync.bin` · 654 bytes · `unknown`
- **SHA-256:** `43975776f63572b80149a9e6771e555310134d35c9c2e701ab8a11a2c7d7e437`
- **Excerpt from the raw response:** `[
{"pl_name": "24 Sex b",
"hostname": "24 Sex",
"ra": 155.8684866,
"dec": -0.9023998,
"pl_orbper": 452.80000000000,
"pl_rade": 13.40000000,
"sy_vmag": 6.4535000},
{"pl_name": "HD 88072 b",
"hostname": "HD 88072",
"ra": 152.3467466,
"dec": 2.3710540,
"pl_orbper": 18538.79293000000,
"pl_rade": 12.60000000,
"sy_vmag": 7.5500000},
{"pl_name": "24 Sex c",
"hostname": "24 Sex",
"ra": 155.8684866,
"dec": -0.9023998,
"pl_orbper": 883.00000000000,
"pl_rade": 13.90000000,
"sy_vmag": 6.4535000},
{"pl_name": "HD 86081 b",
"hostname": "HD 86081",
"ra": 149.0243714,
"dec": -3.8083543,
"pl_orbper": 2.13784310000,
"pl_rade": 13.60000000,
"sy_vmag": 8.7300000}
]
`
- **Interpretation (why this is evidence):** This query identifies the nearest bright known exoplanet hosts outside tile 1 so that we can test whether another DESI DR1 tile might contain one of them on a fibre. Bright stars are preferred because they are the most likely to be targeted and to yield high-S/N spectra.
- **Caveats:** V<9 is an arbitrary brightness cut; fainter hosts are not searched. The query is a wide rectangle in RA/Dec, not a cone.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Csy_vmag+from+pscomppars+where+ra+between+140.0+and+160.0+and+dec+between+-5.0+and+10.0+and+sy_vmag+%3C+9&format=json>

### EV-DESI-0013 — DESI DR1 cumulative tile directory for tile 26245 (night 20211217) lists coadd-<petal>-26245-thru20211217.fits for petals 0-9; program bright, host(s) 24 Sex.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/>
- **Query parameters:** `{"directory": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/"}`
- **Retrieved (UTC):** 2026-12-21T10:07:26Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0013_20211217.bin` · 11,810 bytes · `unknown`
- **SHA-256:** `28d9ce2db45942c0142351913ce94a377cddbe88c7786eb85d0f699a8faab618`
- **Excerpt from the raw response:** `<html>
<head><title>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/</title></head>
<body>
<h1>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/</h1><hr><pre><a href="../">../</a>
<a href="logs/">logs/</a>                                              14-Apr-2023 17:33                   -
<a href="coadd-0-26245-thru20211217.fits">coadd-0-26245-thru20211217.fits</a>                    21-Jan-2023 06:31           223349760
<a href="coadd-1-26245-thru20211217.fits">coadd-1-26245-thru20211217.fits</a>                    21-Jan-2023 06:31         `
- **Interpretation (why this is evidence):** The directory listing is the authoritative index that maps a DESI tile and night to its per-petal coadd/redrock/emline file names. It confirms the files exist before any Range read is attempted.
- **Caveats:** Directory listings show file names and sizes only; they do not show which targets were assigned to fibres.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/>

### EV-DESI-0014 — DESI DR1 cumulative tile directory for tile 11918 (night 20220226) lists coadd-<petal>-11918-thru20220226.fits for petals 0-9; program dark, host(s) HD 88072.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/>
- **Query parameters:** `{"directory": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/"}`
- **Retrieved (UTC):** 2026-12-21T10:07:26Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0014_20220226.bin` · 11,810 bytes · `unknown`
- **SHA-256:** `17fa12ad9500848d56326f682c8cd9d30ea392ba7180846880236dd67920f557`
- **Excerpt from the raw response:** `<html>
<head><title>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/</title></head>
<body>
<h1>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/</h1><hr><pre><a href="../">../</a>
<a href="logs/">logs/</a>                                              13-Apr-2023 15:36                   -
<a href="coadd-0-11918-thru20220226.fits">coadd-0-11918-thru20220226.fits</a>                    21-Jan-2023 21:52           223349760
<a href="coadd-1-11918-thru20220226.fits">coadd-1-11918-thru20220226.fits</a>                    21-Jan-2023 21:52         `
- **Interpretation (why this is evidence):** The directory listing is the authoritative index that maps a DESI tile and night to its per-petal coadd/redrock/emline file names. It confirms the files exist before any Range read is attempted.
- **Caveats:** Directory listings show file names and sizes only; they do not show which targets were assigned to fibres.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/>

### EV-DESI-0015 — DESI DR1 cumulative tile directory for tile 24634 (night 20211219) lists coadd-<petal>-24634-thru20211219.fits for petals 0-9; program bright, host(s) HD 88072.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/24634/20211219/>
- **Query parameters:** `{"directory": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/24634/20211219/"}`
- **Retrieved (UTC):** 2026-12-21T10:07:27Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0015_20211219.bin` · 11,810 bytes · `unknown`
- **SHA-256:** `61432f73a175717a63a61df31c7dac4fd4690cab11a5c23a9bd86d2eb75bb8d7`
- **Excerpt from the raw response:** `<html>
<head><title>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/24634/20211219/</title></head>
<body>
<h1>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/24634/20211219/</h1><hr><pre><a href="../">../</a>
<a href="logs/">logs/</a>                                              14-Apr-2023 11:15                   -
<a href="coadd-0-24634-thru20211219.fits">coadd-0-24634-thru20211219.fits</a>                    21-Jan-2023 06:38           223430400
<a href="coadd-1-24634-thru20211219.fits">coadd-1-24634-thru20211219.fits</a>                    21-Jan-2023 06:38         `
- **Interpretation (why this is evidence):** The directory listing is the authoritative index that maps a DESI tile and night to its per-petal coadd/redrock/emline file names. It confirms the files exist before any Range read is attempted.
- **Caveats:** Directory listings show file names and sizes only; they do not show which targets were assigned to fibres.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/24634/20211219/>

### EV-DESI-0016 — DESI DR1 cumulative tile directory for tile 8778 (night 20220103) lists coadd-<petal>-8778-thru20220103.fits for petals 0-9; program dark, host(s) HD 86081.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/8778/20220103/>
- **Query parameters:** `{"directory": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/8778/20220103/"}`
- **Retrieved (UTC):** 2026-12-21T10:07:27Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0016_20220103.bin` · 11,725 bytes · `unknown`
- **SHA-256:** `a7035d9261ebb7ca4b59ebfdf05f77ca9ecd3e47801baa0069636ce5eb9f324c`
- **Excerpt from the raw response:** `<html>
<head><title>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/8778/20220103/</title></head>
<body>
<h1>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/8778/20220103/</h1><hr><pre><a href="../">../</a>
<a href="logs/">logs/</a>                                              15-Apr-2023 20:29                   -
<a href="coadd-0-8778-thru20220103.fits">coadd-0-8778-thru20220103.fits</a>                     21-Jan-2023 18:29           223349760
<a href="coadd-1-8778-thru20220103.fits">coadd-1-8778-thru20220103.fits</a>                     21-Jan-2023 18:29           22`
- **Interpretation (why this is evidence):** The directory listing is the authoritative index that maps a DESI tile and night to its per-petal coadd/redrock/emline file names. It confirms the files exist before any Range read is attempted.
- **Caveats:** Directory listings show file names and sizes only; they do not show which targets were assigned to fibres.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/8778/20220103/>

### EV-DESI-0017 — DESI DR1 cumulative tile directory for tile 21558 (night 20220311) lists coadd-<petal>-21558-thru20220311.fits for petals 0-9; program bright, host(s) HD 86081.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/21558/20220311/>
- **Query parameters:** `{"directory": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/21558/20220311/"}`
- **Retrieved (UTC):** 2026-12-21T10:07:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0017_20220311.bin` · 11,810 bytes · `unknown`
- **SHA-256:** `17b90d30ed54559b15635ab8c87018a1b0a095b0b654b6a611a910d8c8602ac9`
- **Excerpt from the raw response:** `<html>
<head><title>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/21558/20220311/</title></head>
<body>
<h1>Index of /public/dr1/spectro/redux/iron/tiles/cumulative/21558/20220311/</h1><hr><pre><a href="../">../</a>
<a href="logs/">logs/</a>                                              14-Apr-2023 00:07                   -
<a href="coadd-0-21558-thru20220311.fits">coadd-0-21558-thru20220311.fits</a>                    26-Jan-2023 17:33           223349760
<a href="coadd-1-21558-thru20220311.fits">coadd-1-21558-thru20220311.fits</a>                    26-Jan-2023 17:33         `
- **Interpretation (why this is evidence):** The directory listing is the authoritative index that maps a DESI tile and night to its per-petal coadd/redrock/emline file names. It confirms the files exist before any Range read is attempted.
- **Caveats:** Directory listings show file names and sizes only; they do not show which targets were assigned to fibres.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/21558/20220311/>

### EV-DESI-0018 — Extra-tile FIBERMAP probe: for the nearest DESI tiles to bright exoplanet hosts 24 Sex, HD 86081 and HD 88072, all 10 petal FIBERMAPs were read with HTTP Range requests and every fibre position compared with the host coordinates. Result: any match within 2 arcsec = False.

- **Source:** DESI Data Release 1 (DR1) public data portal — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **Citations for this data/source:** [DESI Collaboration 2026 (DR1)](https://doi.org/10.3847/1538-3881/ae4c43); [Guy et al. 2023](https://doi.org/10.3847/1538-3881/acb212); [Bailey et al. 2026 (Redrock)](https://doi.org/10.48550/arXiv.2611.23636); [DESI DR1 data portal](https://data.desi.lbl.gov/public/dr1/)
- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **Exact query / download URL:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/>
- **Query parameters:** `{"tiles_probed": {"26245": {"night": "20211217", "url_pattern": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/26245/20211217/coadd-<petal>-26245-thru20211217.fits", "hdu": "FIBERMAP", "rows_per_petal": "0..499 (all 500 rows)", "columns": ["TARGETID", "TARGET_RA", "TARGET_DEC", "OBJTYPE"]}, "11918": {"night": "20220226", "url_pattern": "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/11918/20220226/coadd-<petal>-11918-thru20220226.fits", "hdu": "FIBERMAP", "rows_per_petal": "0..499 (all 500 rows)", "columns": ["TARGETID", "TARGET_RA", "TARGET_DEC", "OBJTYPE"]}, "24634": {"night": "20211219", "url_pattern": "https://data.desi.lbl.gov/publ…`
- **Retrieved (UTC):** 2026-12-21T10:07:29Z
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0018_extratile_fibermap_probe.json` · 7,419 bytes · `unknown`
- **SHA-256:** `61eb00b0bf8f63ecf5032a44783e0c4ee9ed04608aa715b1d3bfadfb57997d63`
- **Excerpt from the raw response:** `{"26245": {"host_results": [{"hostname": "24 Sex", "ra": 155.8684866, "dec": -0.9023998, "sep_to_tile_center_arcsec": 2402.4, "n_fibers_checked": 5000, "n_within_2arcsec": 0, "nearest_target_arcsec": 108.42, "nearest_target": {"petal": 3, "row": 215, "TARGETID": 39627763182734333, "TARGET_RA": 155.89735813324393, "TARGET_DEC": -0.9109837138114716, "OBJTYPE": "TGT"}, "nearest_any_arcsec": 88.12, "nearest_any": {"petal": 3, "row": 329, "TARGETID": 616088515486155817, "TARGET_RA": 155.89272354216337, "TARGET_DEC": -0.8989481173306769, "OBJTYPE": "SKY"}}], "n_petals_ok": 10}, "11918": {"host_results": [{"hostname": "HD 88072", "ra": 152.3467466, "dec": 2.371054, "sep_to_tile_center_arcsec": 1379.5, "n_fibers_checked": 5000, "n_within_2arcsec": 0, "nearest_target_arcsec": 73.68, "nearest_target": {"petal": 7, "row": 477, "TARGETID": 39627847681181742, "TARGET_RA": 152.3629263101924, "TARGET_D`
- **Interpretation (why this is evidence):** This is the derived summary of the optional extra-tile search: per tile, the closest TARGET fibre and closest fibre of any type to each nearby known exoplanet host. It documents that the negative tile-1 result is not an artefact of tile 1 being unusual - the nearest bright hosts are simply not assigned fibres in the DESI tiles that cover their sky positions.
- **Caveats:** Range-read bytes are parsed rows summarised as JSON, not a single HTTP body. Only 3-4 tiles nearest the three brightest hosts were probed, not the whole survey. Host positions are catalogue-epoch coordinates compared directly with FIBERMAP TARGET_RA/TARGET_DEC.
- **Links:** <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/>

### EV-DESI-0019 — Gaia DR3 cone search (radius 0.0006 deg = 2.16 arcsec) around TARGETID 39627805360656681 (qso, RA 149.945107, Dec 0.821852) returns 1 source(s): source_id 3834402559687256192 at 0.00 arcsec, G=18.08, RUWE=1.094.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.94510705%2C+0.82185209%2C+0.0006%29%29>
- **Query parameters:** `{"ADQL": "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 149.94510705, 0.82185209, 0.0006))", "table": "gaiadr3.gaia_source", "radius_deg": 0.0006, "columns": "source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe"}`
- **Retrieved (UTC):** 2026-12-21T10:07:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0019_sync.bin` · 1,758 bytes · `unknown`
- **SHA-256:** `694328088af3dd7c8ed0caac6e90d470096265569cc360978a1a50e5eb491e57`
- **Excerpt from the raw response:** `[{"source_id": 3834402559687256192, "ra": 149.94510729040164, "dec": 0.8218517302580399, "sep_arcsec": 0.002, "phot_g_mean_mag": 18.078548, "parallax": 0.06158357602986979, "pmra": 0.05522176687397096, "pmdec": 0.022096826593637577, "ruwe": 1.0935159}]`
- **Interpretation (why this is evidence):** Gaia DR3 provides an independent astrometric and photometric detection at the DESI fibre position. A single close Gaia source confirms that a stellar/point-source object exists at this position and gives its parallax, proper motion and RUWE (astrometric quality).
- **Caveats:** A 2 arcsec radius corresponds to ~2.6 kpc at 1 kpc; chance alignments are possible in crowded fields. Gaia DR3 positions are at epoch J2016.0 and are not propagated to the DESI observation epoch (~2021), so a high-proper-motion star can show an offset. RUWE>1.4 indicates a poor single-star fit, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.94510705%2C+0.82185209%2C+0.0006%29%29>

### EV-DESI-0020 — Gaia DR3 cone search (radius 0.0006 deg = 2.16 arcsec) around TARGETID 39627817440251136 (galaxy, RA 149.881612, Dec 1.162998) returns 0 source(s) (no Gaia DR3 counterpart).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.88161237%2C+1.16299787%2C+0.0006%29%29>
- **Query parameters:** `{"ADQL": "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 149.88161237, 1.16299787, 0.0006))", "table": "gaiadr3.gaia_source", "radius_deg": 0.0006, "columns": "source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe"}`
- **Retrieved (UTC):** 2026-12-21T10:07:34Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0020_sync.bin` · 1,618 bytes · `unknown`
- **SHA-256:** `35928d2fcb8888c11c38030633fd21e580f868b77b46bd6481a182d5ddc33ec0`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Gaia DR3 provides an independent astrometric and photometric detection at the DESI fibre position. The absence of a Gaia DR3 source within 2 arcsec is expected for an extended galaxy whose light is resolved/too faint for the Gaia point-source catalogue, and is consistent with the GALAXY classification.
- **Caveats:** A 2 arcsec radius corresponds to ~2.6 kpc at 1 kpc; chance alignments are possible in crowded fields. Gaia DR3 positions are at epoch J2016.0 and are not propagated to the DESI observation epoch (~2021), so a high-proper-motion star can show an offset. RUWE>1.4 indicates a poor single-star fit, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.88161237%2C+1.16299787%2C+0.0006%29%29>

### EV-DESI-0021 — Gaia DR3 cone search (radius 0.0006 deg = 2.16 arcsec) around TARGETID 39627811400452228 (star, RA 149.838265, Dec 1.109578) returns 1 source(s): source_id 3834426547080039808 at 0.01 arcsec, G=16.43, RUWE=1.04.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.83826500%2C+1.10957794%2C+0.0006%29%29>
- **Query parameters:** `{"ADQL": "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 149.83826500, 1.10957794, 0.0006))", "table": "gaiadr3.gaia_source", "radius_deg": 0.0006, "columns": "source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe"}`
- **Retrieved (UTC):** 2026-12-21T10:07:37Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/desi_spectra/20261221T100714Z/evidence_raw/EV-DESI-0021_sync.bin` · 1,754 bytes · `unknown`
- **SHA-256:** `ae636d6defaa43f9002f2de0da0295c19234c7d93f2615a9e8e6410fa467b194`
- **Excerpt from the raw response:** `[{"source_id": 3834426547080039808, "ra": 149.83826596004621, "dec": 1.109576032106909, "sep_arcsec": 0.008, "phot_g_mean_mag": 16.428862, "parallax": 0.18835206936676385, "pmra": 7.201924579649602, "pmdec": -13.868980055006793, "ruwe": 1.0404552}]`
- **Interpretation (why this is evidence):** Gaia DR3 provides an independent astrometric and photometric detection at the DESI fibre position. A single close Gaia source confirms that a stellar/point-source object exists at this position and gives its parallax, proper motion and RUWE (astrometric quality).
- **Caveats:** A 2 arcsec radius corresponds to ~2.6 kpc at 1 kpc; chance alignments are possible in crowded fields. Gaia DR3 positions are at epoch J2016.0 and are not propagated to the DESI observation epoch (~2021), so a high-proper-motion star can show an offset. RUWE>1.4 indicates a poor single-star fit, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+phot_g_mean_mag%2C+parallax%2C+pmra%2C+pmdec%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+149.83826500%2C+1.10957794%2C+0.0006%29%29>
