# Run log — TESS exoplanet transit search — recovery of pi Men c (TOI-144.01, TIC 261136679)

- **Project:** `tess_exoplanets` · **Run directory:** `runs/tess_exoplanets/20261221T095710Z` · **Started (UTC):** 2026-12-21T09:57:10Z
## 0. Scientific question and context

**Question.** Can a blind Box Least Squares search of a public TESS light curve recover the known transiting planet pi Men c around HD 39091 (TIC 261136679), and does the recovered signal agree with the NASA Exoplanet Archive?

This pipeline demonstrates the exoplanet half of AstroScout end-to-end: resolve a known planet, find and download the official TESS SPOC light curve from MAST, clean it, run a blind period search, vet the candidate with standard false-positive tests, and compare the recovered parameters with the archive values. It is a *recovery* test on a known planet, which validates the method before it is pointed at unlabelled data.

**Targets / inputs.**

- **planet:** pi Men c
- **host:** HD 39091
- **TIC:** 261136679
- **TOI:** 144.01

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars, toi)
- MAST CAOM API (TESS SPOC 2-minute light curves)
- MAST Download API (FITS light curve)

**Why this matters (for astronomers).** TESS monitors bright stars at 2-minute cadence and the SPOC pipeline delivers PDCSAP light curves with instrumental systematics and crowding removed. A blind BLS search should recover a real hot/warm Neptune such as pi Men c (P = 6.27 d, depth ~270 ppm) if the light curve is cleaned and the search covers the right period range. Agreement with the archive period, depth and transit ephemeris validates the pipeline.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

> **Odd-even depth test.** If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period. <https://exoplanetarchive.ipac.caltech.edu/>

> **Secondary eclipse check.** A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline. <https://exoplanetarchive.ipac.caltech.edu/>
## 1. Resolve the target and cross-match it with the NASA Exoplanet Archive

*Step key:* `resolve_target` · *UTC:* 2026-12-21T09:57:12Z

**Why (for astronomers).** Before searching data we establish what is already known about the target from the authoritative exoplanet catalogue. This gives (a) sky coordinates to query MAST, (b) expected period/depth/duration to validate a recovery, and (c) stellar radius for the radius conversion. Cross-matching against the archive is also how AstroScout distinguishes a known object from a new candidate.

**How.** Two TAP/ADQL queries to the Exoplanet Archive: one to `pscomppars` for the confirmed planet row and one to `toi` for the TESS candidate record (TOI 144.01).

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **ADQL (pscomppars):** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='pi Men c'
- **ADQL (toi):** select toi,tid,tfopwg_disp,ra,dec,pl_orbper,pl_tranmid,pl_trandurh,pl_trandep,pl_rade,st_tmag from toi where toi='144.01'

**Result.**

- **planet:**
  - **pl_name:** pi Men c
  - **hostname:** HD 39091
  - **ra:** 84.2993
  - **dec:** -80.4646
  - **pl_orbper:** 6.26782
  - **pl_trandep:** 0.026759
  - **pl_trandur:** 2.969
  - **pl_rade:** 2.10729
  - **pl_ratror:** 0.0171
  - **pl_tranmid:** 2.45833e+06
  - **sy_pnum:** 3
  - **st_rad:** 1.19
  - **st_teff:** 5998
  - **disc_facility:** Transiting Exoplanet Survey Satellite (TESS)
  - **discoverymethod:** Transit
  - **sy_vmag:** 5.65
- **toi:**
  - **toi:** 144.01
  - **tid:** 261136679
  - **tfopwg_disp:** CP
  - **ra:** 84.2993
  - **dec:** -80.4646
  - **pl_orbper:** 6.26781
  - **pl_tranmid:** 2.4609e+06
  - **pl_trandurh:** 2.789
  - **pl_trandep:** 321
  - **pl_rade:** 1.99779
  - **st_tmag:** 5.1054

**Interpretation.** pi Men c is a confirmed transiting planet discovered by TESS around the bright star HD 39091 (V = 5.65 mag). Expected period 6.267823 d, depth 0.026759 % (= 267.6 ppm), duration 2.969 h.

**Caveats & limitations.**

- The archive row is literature-composite; the transit depth is in percent (0.026759 % = 267.59 ppm).
- TOI depth is reported in ppm (321 ppm in the current table, which differs slightly from pscomppars because it comes from a different fit).

**Evidence & links.**

- [EV-TESS-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-TESS-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c>
## 2. Find the official TESS SPOC light curve in MAST

*Step key:* `find_tess_products` · *UTC:* 2026-12-21T09:57:15Z

**Why (for astronomers).** TESS data are hosted by MAST. We query the CAOM observation index for all time-series products of this TIC and select the SPOC 2-minute light curve with the longest baseline. Using the official PDCSAP product avoids re-reducing raw pixels and gives systematics-corrected photometry with error bars.

**How.** POST Mast.Caom.Filtered with obs_collection=TESS, target_name=<TIC>, dataproduct_type=timeseries; then filter in code to provenance_name='SPOC', t_exptime=120 s and dataURL ending in '_lc.fits'.

> **The Transiting Exoplanet Survey Satellite (TESS).** TESS is a NASA all-sky transit survey (launched 2018) that monitors bright stars in 24 x 96 degree sectors for about 27 days each. Most targets are observed at 2-minute cadence (30-minute full-frame images in the prime mission, 200-second and 20-second cadences in the extended mission). Because it targets nearby bright stars, TESS finds planets well suited to mass measurement and atmospheric follow-up, and it has discovered thousands of candidates (the TOI list). <https://doi.org/10.1117/1.JATIS.1.1.014003>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

**Inputs.**

- **service:** Mast.Caom.Filtered
- **format:** json
- **params:**
  - **columns:** obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max
  - **filters:**
| paramName | values |
| --- | --- |
| obs_collection | ["TESS"] |
| target_name | ["261136679"] |
| dataproduct_type | ["timeseries"] |

**Result.**

- **n_products_total:** 50
- **n_spoc_2min_lc:** 24
- **selected:**
  - **obs_id:** tess2025042113628-s0089-0000000261136679-0286-s
  - **sector:** 89
  - **dataURL:** mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits
  - **t_exptime_s:** 120
- **all_spoc_2min_products:**
  - ["tess2025042113628-s0089-0000000261136679-0286-s", "SPOC", 120, "tess2025042113628-s0089-0000000261136679-0286-s_lc.fits"]
  - ["tess2023153011303-s0066-0000000261136679-0260-s", "SPOC", 120, "tess2023153011303-s0066-0000000261136679-0260-s_lc.fits"]
  - ["tess2019169103026-s0013-0000000261136679-0146-s", "SPOC", 120, "tess2019169103026-s0013-0000000261136679-0146-s_lc.fits"]
  - ["tess2021146024351-s0039-0000000261136679-0210-s", "SPOC", 120, "tess2021146024351-s0039-0000000261136679-0210-s_lc.fits"]
  - ["tess2019140104343-s0012-0000000261136679-0144-s", "SPOC", 120, "tess2019140104343-s0012-0000000261136679-0144-s_lc.fits"]
  - ["tess2023124020739-s0065-0000000261136679-0259-s", "SPOC", 120, "tess2023124020739-s0065-0000000261136679-0259-s_lc.fits"]
  - ["tess2018206045859-s0001-0000000261136679-0120-s", "SPOC", 120, "tess2018206045859-s0001-0000000261136679-0120-s_lc.fits"]
  - ["tess2025014115807-s0088-0000000261136679-0285-s", "SPOC", 120, "tess2025014115807-s0088-0000000261136679-0285-s_lc.fits"]
  - ["tess2023181235917-s0067-0000000261136679-0261-s", "SPOC", 120, "tess2023181235917-s0067-0000000261136679-0261-s_lc.fits"]
  - ["tess2023209231226-s0068-0000000261136679-0262-s", "SPOC", 120, "tess2023209231226-s0068-0000000261136679-0262-s_lc.fits"]
  - ["tess2019112060037-s0011-0000000261136679-0143-s", "SPOC", 120, "tess2019112060037-s0011-0000000261136679-0143-s_lc.fits"]
  - ["tess2023096110322-s0064-0000000261136679-0257-s", "SPOC", 120, "tess2023096110322-s0064-0000000261136679-0257-s_lc.fits"]
  - ["tess2021118034608-s0038-0000000261136679-0209-s", "SPOC", 120, "tess2021118034608-s0038-0000000261136679-0209-s_lc.fits"]
  - ["tess2025154050500-s0093-0000000261136679-0290-s", "SPOC", 120, "tess2025154050500-s0093-0000000261136679-0290-s_lc.fits"]
  - ["tess2018292075959-s0004-0000000261136679-0124-s", "SPOC", 120, "tess2018292075959-s0004-0000000261136679-0124-s_lc.fits"]
  - ["tess2023043185947-s0062-0000000261136679-0254-s", "SPOC", 120, "tess2023043185947-s0062-0000000261136679-0254-s_lc.fits"]
  - ["tess2025180145000-s0094-0000000261136679-0291-s", "SPOC", 120, "tess2025180145000-s0094-0000000261136679-0291-s_lc.fits"]
  - ["tess2020294194027-s0031-0000000261136679-0198-s", "SPOC", 120, "tess2020294194027-s0031-0000000261136679-0198-s_lc.fits"]
  - ["tess2023018032328-s0061-0000000261136679-0250-s", "SPOC", 120, "tess2023018032328-s0061-0000000261136679-0250-s_lc.fits"]
  - ["tess2021014023720-s0034-0000000261136679-0204-s", "SPOC", 120, "tess2021014023720-s0034-0000000261136679-0204-s_lc.fits"]
  - ["tess2020212050318-s0028-0000000261136679-0190-s", "SPOC", 120, "tess2020212050318-s0028-0000000261136679-0190-s_lc.fits"]
  - ["tess2025206162959-s0095-0000000261136679-0292-s", "SPOC", 120, "tess2025206162959-s0095-0000000261136679-0292-s_lc.fits"]
  - ["tess2019032160000-s0008-0000000261136679-0136-s", "SPOC", 120, "tess2019032160000-s0008-0000000261136679-0136-s_lc.fits"]
  - ["tess2020186164531-s0027-0000000261136679-0189-s", "SPOC", 120, "tess2020186164531-s0027-0000000261136679-0189-s_lc.fits"]

**Interpretation.** Selected sector 89 (tess2025042113628-s0089-0000000261136679-0286-s). The SPOC light curve is a 2-minute cadence PDCSAP time series; its header carries CROWDSAP (fraction of aperture flux from the target), TESSMAG and the stellar radius.

**Caveats & limitations.**

- The t_min/t_max columns are used only to rank sectors by baseline; if MAST omits them the first returned product is used.
- Different sectors can have different crowding and noise levels; a multi-sector joint analysis would be the next step for a robust ephemeris.

**Evidence & links.**

- [EV-TESS-0003](https://mast.stsci.edu/api/v0/invoke)
- <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
## 3. Download and parse the TESS SPOC 2-minute light curve

*Step key:* `download_lightcurve` · *UTC:* 2026-12-21T09:57:16Z

**Why (for astronomers).** The FITS light curve is the observational evidence the search operates on. Reading the header tells us the sector, cadence, brightness (TESSMAG) and crowding (CROWDSAP), which set the expected photometric precision and whether dilution matters.

**How.** GET https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits; parse HDU 1 columns TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR, SAP_FLUX, QUALITY with astropy.io.fits.

> **TESS SPOC light-curve products.** The TESS Science Processing Operations Center (SPOC) at NASA Ames reduces the raw pixel data into target pixel files and light curves. Each 2-minute cadence target gets a *_lc.fits file with TIME (BTJD = BJD - 2457000), SAP_FLUX, PDCSAP_FLUX, their errors and a QUALITY bitmask. The header records the TIC ID, sector, camera/CCD, TESS magnitude, stellar radius and crowding metrics; using the official SPOC product means the systematics correction is the one the TESS team validated. <https://archive.stsci.edu/missions-and-data/tess>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

**Inputs.**

- **dataURL:** mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits
- **download_url:** https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits

**Result.**

- **TICID:** 261136679
- **SECTOR:** 89
- **CAMERA:** 4
- **CCD:** 4
- **TESSMAG:** 5.1054
- **TEFF:** 5992.1
- **RADIUS:** 1.14889
- **RA_OBJ:** 84.3043
- **DEC_OBJ:** -80.4691
- **CROWDSAP:** 0.999603
- **FLFRCSAP:** 0.979886
- **TIMEDEL:** 0.00138889
- **TSTART:** 3718.14
- **TSTOP:** 3746.94
- **EXPOSURE:** 22.8156
- **OBJECT:** TIC 261136679
- **ORIGIN:** NASA/Ames
- **CREATOR:** 101255 LightCurveExporterPipelineModule
- **PROCVER:** spoc-5.0.116-20250307
- **DATA_REL:** 123

**Interpretation.** Sector 89, 2-minute cadence (TIMEDEL = 0.0013888888888889 d), 20745 cadences, TESSMAG = 5.105, CROWDSAP = 0.9996, RADIUS = 1.149 R_sun.

**Caveats & limitations.**

- TESSMAG is a TESS-band magnitude, not V; a bright Tmag ~5 star gives very high precision but also risks saturation/bleed columns in the SPOC pipeline.
- CROWDSAP < 1 would mean flux from nearby stars dilutes the transit; the PDCSAP correction uses the CROWDSAP value.

**Evidence & links.**

- [EV-TESS-0004](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 4. Quality-filter, normalise and characterise the light curve

*Step key:* `prepare_lightcurve` · *UTC:* 2026-12-21T09:57:16Z

**Why (for astronomers).** Before searching for transits we remove cadences flagged by the SPOC pipeline (momentum dumps, scattered light, cosmic rays), require finite positive flux and errors, normalise by the median so the baseline is 1, and reject >5-sigma outliers using a robust MAD estimate. The per-cadence and 1-hour-binned scatter set the noise floor and therefore the smallest transit depth we can detect.

**How.** Keep QUALITY==0, finite PDCSAP_FLUX and positive PDCSAP_FLUX_ERR; divide flux and error by the median flux; MAD-clip residuals beyond 5 sigma; sort in time.

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

**Inputs.**

- **n_raw:** 20745

**Result.**

- **median_raw_flux:** 1.4667e+06
- **n_raw:** 20745
- **n_after_quality:** 20251
- **n_clean:** 20250
- **n_clipped:** 1
- **baseline_days:** 28.8062
- **cadence_minutes:** 2.00004
- **scatter_ppm_per_cadence:** 170.547
- **scatter_ppm_1h_binned:** 77.9473
- **sigma_clip:** 5

**Interpretation.** 20250 of 20745 cadences survive quality cuts and outlier clipping (baseline 28.81 d, cadence 2.00 min). The point-to-point scatter is 171 ppm per 2-minute cadence and 78 ppm when binned to 1 hour. A 270 ppm transit lasting ~3 hours contains ~90 in-transit cadences, so its naive binned SNR is roughly depth/scatter_1h * sqrt(3) ~ 6.

**Caveats & limitations.**

- A simple global 5-sigma clip can remove genuine deep transits of very hot Jupiters; for pi Men c (270 ppm) it is safe.
- PDCSAP systematics correction can slightly distort very long-period signals; not relevant for P = 6.27 d.

**Evidence & links.**

- [EV-TESS-0004](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 5. Run a blind Box Least Squares transit search

*Step key:* `run_bls` · *UTC:* 2026-12-21T09:57:29Z

**Why (for astronomers).** BLS is the standard blind transit search: it slides a periodic box across trial periods and durations and finds the ephemeris that best explains the data as a train of dips. We search periods from 0.5 d to 13.09 d (about half the baseline) over box durations from 0.7 h to 6.0 h, using the normalised PDCSAP errors as weights and the likelihood objective.

**How.** astropy.timeseries.BoxLeastSquares.autoperiod builds a frequency grid; bls.power evaluates every (period, duration) pair; the highest peak gives the candidate ephemeris. Top distinct peaks (suppressing periods within 2% of a stronger peak) are recorded to expose alias structure.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

**Inputs.**

- **n_points:** 20250
- **min_period_days:** 0.5
- **max_period_days:** 13.0925
- **durations_days:**
  - 0.03
  - 0.05
  - 0.08
  - 0.12
  - 0.18
  - 0.25
- **objective:** likelihood

**Result.**

- **period:** 6.26832
- **transit_time:** 1.674
- **duration_days:** 0.12
- **depth:** 0.000270264
- **depth_err:** 4.34367e-06
- **depth_ppm:** 270.264
- **depth_err_ppm:** 4.34367
- **power:** 1977.58
- **snr_depth:** 62.2203
- **n_periods_searched:** 53208
- **period_range_days:**
  - 0.5
  - 13.0925
- **durations_days:**
  - 0.03
  - 0.05
  - 0.08
  - 0.12
  - 0.18
  - 0.25
- **top_peaks:**
| period | power | duration | transit_time | depth |
| --- | --- | --- | --- | --- |
| 6.26832 | 1977.58 | 0.12 | 1.674 | 0.000270264 |
| 12.5348 | 1234.71 | 0.12 | 1.674 | 0.000274372 |
| 3.13403 | 1210.28 | 0.12 | 1.674 | 0.000157092 |
| 2.08932 | 812.259 | 0.12 | 1.677 | 0.000106156 |
| 1.56707 | 674.72 | 0.12 | 0.108 | 8.07637e-05 |
- **baseline_days:** 28.8062

**Interpretation.** Best solution: P = 6.268315 d, depth = 270.3 +/- 4.3 ppm, duration = 2.88 h, mid-transit BTJD = 3719.8117, BLS power = 1977.6 (depth SNR = 62.2). The next strongest distinct peaks are at 12.5348 d (power 1234.7), 3.1340 d (power 1210.3), 2.0893 d (power 812.3).

**Caveats & limitations.**

- BLS assumes a rectangular dip; limb darkening and exposure smearing make the true (Rp/R*)^2 slightly different from the box depth.
- The analytic depth error treats cadences as independent; correlated noise (red noise) can make the true uncertainty larger, so the odd-even/secondary checks below are essential.

**Evidence & links.**

- [EV-TESS-0004](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
- [EV-TESS-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
## 6. Vet the candidate: period aliases, odd-even test, secondary eclipse, radius conversion and archive comparison

*Step key:* `vet_candidate` · *UTC:* 2026-12-21T09:57:30Z

**Why (for astronomers).** A BLS peak is a candidate, not a planet. Eclipsing binaries diluted by a third star, blends, and stellar variability can all produce periodic dips. We therefore (1) check the P/2 and 2P harmonics, (2) compare odd- and even-numbered transit depths (a real planet has a constant depth; a binary at twice the period has alternating depths), (3) look for a secondary eclipse at phase 0.5, (4) convert the depth to a radius and (5) compare every recovered quantity with the NASA Exoplanet Archive values for the known planet.

**How.** Phase-fold on the BLS ephemeris. In-transit points are those within +/- duration/2 of mid-transit; odd/even depths are mean in-transit fluxes split by transit number. The secondary window is the same duration centred at phase 0.5. Uncertainties are quadrature sums of the PDCSAP errors divided by the number of points.

> **Period aliases and harmonics.** A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth. <https://doi.org/10.1086/345520>

> **Odd-even depth test.** If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period. <https://exoplanetarchive.ipac.caltech.edu/>

> **Secondary eclipse check.** A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline. <https://exoplanetarchive.ipac.caltech.edu/>

> **Limb darkening.** Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such. <https://doi.org/10.1086/340977>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

**Inputs.**

- **period_days:** 6.26832
- **duration_days:** 0.12
- **t0_rel_days:** 1.674
- **t0_btjd:** 3719.81

**Result.**

- **alias_check:**
  - **P_over_2:**
    - **period_days:** 3.13416
    - **depth_ppm:** 155.726
    - **depth_err_ppm:** 3.25607
    - **depth_snr:** 47.8265
    - **harmonic_delta_log_likelihood:** -1130.39
    - **n_transits:** 9
  - **P:**
    - **period_days:** 6.26832
    - **depth_ppm:** 270.264
    - **depth_err_ppm:** 4.34367
    - **depth_snr:** 62.2203
    - **harmonic_delta_log_likelihood:** -476.999
    - **n_transits:** 5
  - **P_times_2:**
    - **period_days:** 12.5366
    - **depth_ppm:** 275.678
    - **depth_err_ppm:** 5.57832
    - **depth_snr:** 49.4196
    - **harmonic_delta_log_likelihood:** -853.489
    - **n_transits:** 3
- **vetting:**
  - **n_in_transit:** 429
  - **n_out_of_transit:** 18955
  - **depth_direct_ppm:** 270.924
  - **depth_direct_err_ppm:** 4.29741
  - **depth_snr_direct:** 63.0435
  - **odd:**
    - **n:** 171
    - **depth_ppm:** 259.423
    - **err_ppm:** 6.80447
  - **even:**
    - **n:** 258
    - **depth_ppm:** 278.547
    - **err_ppm:** 5.5427
  - **odd_minus_even_ppm:** -19.1237
  - **odd_even_sigma:** 2.17904
  - **secondary:**
    - **n:** 348
    - **depth_ppm:** 14.6808
    - **err_ppm:** 4.7707
    - **sigma:** 3.07729
  - **per_transit:**
| epoch | n_points | depth_ppm |
| --- | --- | --- |
| 0 | 86 | 274.013 |
| 1 | 86 | 280.235 |
| 2 | 86 | 321.254 |
| 3 | 85 | 238.366 |
| 4 | 86 | 240.374 |
- **radius:**
  - **direct_depth:**
    - **rp_over_rs:** 0.0164598
    - **rp_rearth:** 2.13649
  - **bls_box_depth:**
    - **rp_over_rs:** 0.0164397
    - **rp_rearth:** 2.13388
  - **archive_rp_rearth:** 2.10729
  - **st_rad_rsun:** 1.19
- **comparison_with_archive:**
  - **period_measured_d:** 6.26832
  - **period_archive_d:** 6.26782
  - **period_diff_ppm:** 78.526
  - **depth_measured_ppm:** 270.924
  - **depth_archive_ppm:** 267.59
  - **depth_ratio_measured_over_archive:** 1.01246
  - **duration_measured_h:** 2.88
  - **duration_archive_h:** 2.969
  - **t0_measured_btjd:** 3719.81
  - **t0_predicted_btjd:** 3732.35
  - **t0_diff_hours:** 0.00584567
- **checks:**
| check | value | verdict |
| --- | --- | --- |
| Period alias (P/2 vs P vs 2P) | depth SNR: P/2=47.8, P=62.2, 2P=49.4 | P preferred |
| Odd vs even transit depth | odd=259.4 +/- 6.8 ppm, even=278.5 +/- 5.5 ppm; diff=-19.1 ppm (2.18 sigma) | consistent with a planet-like constant depth |
| Secondary eclipse at phase 0.5 | depth=14.7 +/- 4.8 ppm (3.08 sigma; 5.4% of primary depth) | marginal shallow dip (5.4% of the primary depth, 3.08 sigma): not a stellar eclipsing binary (which would show a deep s… |
| Transit depth vs archive | measured 270.9 +/- 4.3 ppm vs archive 267.6 ppm (ratio 1.012) | consistent |
| Period vs archive | measured 6.268315 d vs archive 6.267823 d (difference 79 ppm) | consistent |
| Mid-transit time vs archive ephemeris | measured BTJD 3719.8117 vs predicted 3732.3481 (cycle 384); difference +0.01 h | consistent with archive ephemeris |
| Planet radius from depth | Rp = 2.14 R_earth (direct depth) / 2.13 R_earth (BLS box depth) vs archive 2.11 R_earth | consistent within limb-darkening/box-depth approximations |

**Interpretation.** The recovered period (6.268315 d) agrees with the archive value (6.267823 d) to 79 ppm. The directly measured depth (270.9 ppm) is 101% of the archive depth (267.6 ppm). The odd-even difference is 2.18 sigma (no evidence for alternating depths), and the phase-0.5 secondary check gives 14.7 +/- 4.8 ppm (3.08 sigma, 5.4% of the primary depth): marginal shallow dip (5.4% of the primary depth, 3.08 sigma): not a stellar eclipsing binary (which would show a deep secondary); could be a planetary occultation or residual systematics. The mid-transit time is +0.01 h from the archive ephemeris extrapolated to this sector. Together these checks point to a clean recovery of the known planet pi Men c.

**Caveats & limitations.**

- The depth is measured with a box/mean-flux approach, so it is slightly shallower than a limb-darkened model fit; the archive depth comes from a full transit model.
- The odd-even test uses only the transits in this sector; with ~4 transits its sensitivity to small depth differences is limited.
- Agreement with the archive confirms a recovery of a known planet; it does not constitute a new discovery.

**Evidence & links.**

- [EV-TESS-0004](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
- [EV-TESS-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-TESS-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json)
## 7. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T09:57:31Z

**Why (for astronomers).** A candidate is only useful if an astronomer can audit how it was derived. The report embeds the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes) alongside the findings and caveats.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/tess_exoplanets.md; results.json holds all numeric outputs.

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/lightcurve_folded.png

**Result.**

- **verdict:** recovered_known_planet
- **period_days:** 6.26832
- **depth_ppm:** 270.924

**Interpretation.** The report is self-contained: the findings table, vetting checks, comparison with the archive and the full evidence register (URLs, retrieval times, raw files, SHA-256 hashes) are in one document, so an astronomer can audit every number without trusting the pipeline.

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.
- Interpretation text is generated from the computed values; if the underlying archive values change, re-run rather than editing the report.

**Evidence & links.**

- [EV-TESS-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-TESS-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json)
- [EV-TESS-0003](https://mast.stsci.edu/api/v0/invoke)
- [EV-TESS-0004](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T09:57:31Z · Steps: 7

### Summary

Recovered pi Men c at P = 6.268315 d (archive 6.267823 d; difference +79 ppm), depth 270.9 ppm vs archive 267.6 ppm, odd-even 2.18 sigma, secondary 3.08 sigma.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/lightcurve_folded.png`

### Suggested next steps

- Point the pipeline at unlabelled TESS 2-minute targets and rank candidates by BLS SNR after vetting.
- Add a limb-darkened transit model fit and centroid-offset check for stronger false-positive rejection.
- Combine multiple sectors for a precise ephemeris before comparing with the TOI table.
