# Run log — Injection-recovery sensitivity calibration of the TESS transit search — pi Men c (TIC 261136679), planet present and planet removed

- **Project:** `injection_recovery` · **Run directory:** `runs/injection_recovery/20261221T190251Z` · **Started (UTC):** 2026-12-21T19:02:51Z
## 0. Scientific question and context

**Question.** How sensitive is the Box Least Squares search that recovers pi Men c in the TESS light curve of TIC 261136679? Injecting synthetic transits of known depth into the real light curve, how deep must a transit at the candidate period be to be recovered 50% and 90% of the time, and what planet radius does that correspond to — both with the real planet left in the light curve and with it masked out?

A BLS signal-to-noise ratio (here ~62 for pi Men c) is not by itself a calibrated sensitivity: it says how confident the detection is, not how shallow a signal the same search could have found. This pipeline measures that sensitivity directly by injection-recovery on the actual TESS SPOC 2-minute light curve. Synthetic box transits of known depth, fixed archive duration and random epoch are added one at a time to copies of the cleaned flux; the identical local BLS search is re-run; and the fraction recovered as a function of depth defines the completeness curve. Two calibrations are produced: (1) PLANET PRESENT, injecting into the light curve as delivered (the real pi Men c transits remain), which measures the detectability of an additional transit train at the candidate period alongside the known planet; and (2) PLANET REMOVED, masking the real planet's transits at the baseline BLS ephemeris first, which measures the intrinsic, planet-free search sensitivity and minimum detectable planet radius of this light curve. Depths at 50% and 90% completeness are converted to planet radii and compared with the real planet's depth.

**Targets / inputs.**

- **planet:** pi Men c
- **host:** HD 39091
- **TIC:** 261136679

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars: period, depth, duration, stellar radius)
- MAST CAOM API (TESS SPOC 2-minute light curves for TIC 261136679)
- MAST Download API (FITS light curve, sector with longest baseline)

**Why this matters (for astronomers).** Injection-recovery is the standard empirical way to calibrate a transit-search pipeline: because the real light curve's noise (including correlated systematics) is retained, the measured completeness reflects the actual data quality rather than an idealised white-noise estimate. Reporting both a planet-present and a planet-removed curve separates two questions an astronomer asks: 'could this search have detected another transit train at this period alongside the known planet?' and 'what is the smallest planet this light curve and search could have detected at this period if the known planet were not there?' The difference between the two curves shows how much the known planet itself masks shallow signals.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>
## 1. Resolve pi Men c in the NASA Exoplanet Archive to anchor the injection-recovery experiment

*Step key:* `resolve_target` · *UTC:* 2026-12-21T19:02:52Z

**Why (for astronomers).** Injection-recovery needs a well-defined signal to inject and a meaningful place to evaluate the search. The confirmed planet pi Men c supplies both: its orbital period (P0 = 6.267823 d) defines the period of the synthetic transits and the local BLS search window, its transit duration (2.969 h) sets the injected box width and the transit-masking window, and the host star's radius (1.19 R_sun) converts a transit depth into a planet radius. The archive depth (267.59 ppm) is the real signal whose position on the completeness curves we want to report.

**How.** One TAP/ADQL query to the Exoplanet Archive `pscomppars` table selecting the composite confirmed-planet row for pl_name = 'pi Men c'. No other tables are needed: the experiment is calibrated on the TESS light curve and this row alone.

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **ADQL:** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='pi Men c'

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
- **derived:**
  - **P0_days:** 6.26782
  - **depth_archive_ppm:** 267.59
  - **duration_archive_h:** 2.969
  - **injection_duration_days:** 0.123708
  - **st_rad_rsun:** 1.19
  - **rp_archive_rearth:** 2.10729

**Interpretation.** pi Men c is a confirmed warm Neptune discovered by TESS around the bright star HD 39091 (V = 5.65 mag, T_eff = 5998.0 K, R* = 1.19 R_sun). The archive gives P0 = 6.267823 d, a transit depth of 0.026759 % = 267.59 ppm (Rp/R* = 0.0171), a duration of 2.969 h (0.123708 d) and Rp = 2.107 R_earth. Converting the archive depth with R* = 1.19 R_sun gives Rp = 2.12 R_earth, consistent with the archive radius and confirming the depth-radius conversion used throughout this pipeline.

**Caveats & limitations.**

- The archive row is a literature composite; the exact period, depth and duration differ at the few-percent level between publications.
- pl_trandep is a model depth from a full transit fit, whereas BLS and the injections use a rectangular box; the two depths are close but not identical.
- The pscomppars depth is in percent (0.026759 % = 267.59 ppm); the TESS TOI table lists a slightly different 321 ppm from a different fit.

**Evidence & links.**

- [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c>
## 2. Find the official TESS SPOC 2-minute light curve in MAST

*Step key:* `find_tess_products` · *UTC:* 2026-12-21T19:02:53Z

**Why (for astronomers).** The injection-recovery experiment must run on the same real data product the transit search operates on, so that the injected transits sample the actual noise, gaps and systematics. We query the MAST CAOM observation index for all TESS time-series products of this TIC and select the SPOC 2-minute PDCSAP light curve with the longest baseline.

**How.** POST Mast.Caom.Filtered with obs_collection=TESS, target_name=<TIC>, dataproduct_type=timeseries; then filter in code to provenance_name='SPOC', t_exptime=120 s and dataURL ending in '_lc.fits', and rank by t_max - t_min.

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
  - **t_min:** 60717.6
  - **t_max:** 60746.4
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

**Interpretation.** Selected sector 89 (tess2025042113628-s0089-0000000261136679-0286-s), the SPOC 2-minute PDCSAP light curve with the longest baseline among the 24 available SPOC 2-minute light curves. Its header carries CROWDSAP, TESSMAG and the stellar radius, and its time stamps are BTJD (BJD - 2457000).

**Caveats & limitations.**

- The t_min/t_max columns are used only to rank sectors by baseline; if MAST omits them the first returned product is used.
- Sectors differ in crowding, scattered light and momentum-dump cadence; a multi-sector injection-recovery would be the next step for a survey-level completeness function.

**Evidence & links.**

- [EV-INJ-0002](https://mast.stsci.edu/api/v0/invoke)
- <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
## 3. Download and parse the TESS SPOC 2-minute light curve

*Step key:* `download_lightcurve` · *UTC:* 2026-12-21T19:02:54Z

**Why (for astronomers).** The FITS light curve is the real noise realisation into which the synthetic transits will be injected. Reading the header tells us the sector, cadence, brightness (TESSMAG), crowding (CROWDSAP) and exposure time, which set the photometric precision and whether dilution matters for the depth-to-radius conversion.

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

**Interpretation.** Sector 89, 2-minute cadence (TIMEDEL = 0.0013888888888889 d), 20745 cadences, TESSMAG = 5.105, CROWDSAP = 0.9996, RADIUS = 1.149 R_sun, PROCVER = spoc-5.0.116-20250307.

**Caveats & limitations.**

- TESSMAG is a TESS-band magnitude, not V; this bright star (Tmag ~5.1) gives very high photometric precision but is also near the saturation regime handled by the SPOC pipeline.
- CROWDSAP < 1 would mean nearby stars dilute the transit; PDCSAP corrects for this, and the header value 0.9996 indicates essentially pure target light.

**Evidence & links.**

- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 4. Quality-filter, normalise and characterise the light curve

*Step key:* `prepare_lightcurve` · *UTC:* 2026-12-21T19:02:54Z

**Why (for astronomers).** Before searching or injecting we remove cadences flagged by the SPOC pipeline (momentum dumps, scattered light, cosmic rays), require finite positive flux and errors, normalise by the median so the out-of-transit baseline is 1, and reject >5-sigma outliers using a robust MAD estimate. The per-cadence and 1-hour-binned scatter set the white-noise floor against which the injected depths should be judged.

**How.** Keep QUALITY==0, finite PDCSAP_FLUX and positive PDCSAP_FLUX_ERR; divide flux and error by the median flux; MAD-clip residuals beyond 5 sigma; sort in time. Compute the per-cadence RMS and the scatter of 1-hour bins.

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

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

**Interpretation.** 20250 of 20745 cadences survive the quality cuts and outlier clipping (20251 pass QUALITY==0 and finite-value cuts, 1 clipped). The baseline is 28.81 d at 2.00-minute cadence. The point-to-point scatter is 171 ppm per 2-minute cadence and 78 ppm when binned to 1 hour. A 270 ppm transit lasting 2.97 h contains ~89 in-transit cadences and ~4.6 transits per sector, so its naive white-noise SNR is roughly depth/scatter_1h * sqrt(4.6 * 2.97) ~ 13; the actual BLS SNR is measured below.

**Caveats & limitations.**

- A global 5-sigma MAD clip can remove genuine deep transits of very hot Jupiters; for pi Men c (270 ppm) it is safe and removes only one cadence here.
- The 1-hour binned scatter averages over ~30 cadences assuming white noise; correlated (red) noise is not captured by this number, which is one reason injection-recovery on the real light curve is more trustworthy than a white-noise SNR estimate.

**Evidence & links.**

- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 5. Run the baseline local Box Least Squares search on the unmodified light curve

*Step key:* `run_bls` · *UTC:* 2026-12-21T19:02:54Z

**Why (for astronomers).** The baseline BLS establishes the reference detection that the injection-recovery experiment calibrates: it shows that the identical search applied to the real, unmodified light curve recovers pi Men c with high significance, and its ephemeris (period, mid-transit time) defines where the real planet's transits are masked to build the planet-removed light curve. The same local period grid, trial durations, weights and likelihood objective are used unchanged for every injected light curve, so both completeness curves refer to exactly this search.

**How.** astropy.timeseries.BoxLeastSquares with normalised PDCSAP errors as weights, likelihood objective, and a local period grid around the archive period P0 = 6.267823 d: 5.5 to 7.0 d built by autoperiod(frequency_factor=1.0) over box durations 1.9, 2.4, 2.9, 3.6, 4.3 h. The highest BLS power gives the ephemeris, box depth and depth error; top distinct peaks and the P/2 and 2P harmonics are recorded to expose alias structure.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

> **Period aliases and harmonics.** A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth. <https://doi.org/10.1086/345520>

**Inputs.**

- **n_points:** 20250
- **min_period_days:** 5.5
- **max_period_days:** 7
- **durations_days:**
  - 0.08
  - 0.1
  - 0.12
  - 0.15
  - 0.18
- **objective:** likelihood
- **frequency_factor:** 1

**Result.**

- **period:** 6.26772
- **transit_time:** 1.676
- **duration_days:** 0.12
- **depth:** 0.000269394
- **depth_err:** 4.33872e-06
- **depth_ppm:** 269.394
- **depth_err_ppm:** 4.33872
- **power:** 1969.44
- **snr:** 62.0906
- **snr_depth:** 62.0906
- **n_periods_searched:** 405
- **period_range_days:**
  - 5.5
  - 6.99943
- **durations_days:**
  - 0.08
  - 0.1
  - 0.12
  - 0.15
  - 0.18
- **top_peaks:**
| period | power | duration | transit_time | depth |
| --- | --- | --- | --- | --- |
| 6.26772 | 1969.44 | 0.12 | 1.676 | 0.000269394 |
| 5.80147 | 414.713 | 0.12 | 1.676 | 0.000138226 |
| 6.71835 | 330.11 | 0.184 | 5.468 | 9.91351e-05 |
| 6.93856 | 297.892 | 0.184 | 4.756 | 9.43527e-05 |
| 5.92407 | 295.997 | 0.152 | 1.66 | 0.000100442 |
- **baseline_days:** 28.8062

**Interpretation.** Best solution: P = 6.267722 d (archive 6.267823 d; difference -16 ppm), box depth = 269.4 +/- 4.3 ppm (archive 267.6 ppm; ratio 1.007), duration = 2.88 h (archive 2.97 h), mid-transit BTJD = 3719.8137, BLS power = 1969.4, depth SNR = 62.1. The depth-derived radius is 2.13 R_earth from the BLS box depth and 2.12 R_earth from the archive depth, versus 2.11 R_earth in the archive. The next strongest distinct peaks are at 5.8015 d (power 414.7), 6.7183 d (power 330.1), 6.9386 d (power 297.9). The P/2 harmonic carries much less power because every other predicted transit is absent.

**Caveats & limitations.**

- BLS assumes a rectangular dip; limb darkening, ingress/egress and exposure smearing make the true (Rp/R*)^2 differ slightly from the box depth, which is why the depth-derived radius is an approximation.
- The analytic depth error treats cadences as independent; correlated noise can make the true uncertainty larger. The injection-recovery experiments below account for the real noise empirically.
- The search window is deliberately local (5.5-7.0 d) around the known planet period: this is a recovery/sensitivity calibration, not a blind all-period search, so it does not test false alarms at unrelated periods.
- The weaker peaks at 6.72-6.94 d (broad 4.4 h boxes, ~95-100 ppm) are correlated-noise/systematic features in the PDCSAP light curve, not planets; they become relevant once the real planet is masked (see the planet-removed calibration).

**Evidence & links.**

- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
- [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
## 6. PLANET PRESENT: inject synthetic transits depth-by-depth into the light curve as delivered and measure BLS completeness

*Step key:* `injection_recovery` · *UTC:* 2026-12-21T19:03:00Z

**Why (for astronomers).** A BLS SNR of ~62 tells us pi Men c is detected, but not how shallow a transit the same search could have found. The planet-present calibration answers: with the real planet left in the light curve, how detectable is an ADDITIONAL transit train at the candidate period P0? By adding synthetic transits of known depth to copies of the real light curve and re-running the identical search, we measure the recovery fraction (completeness) as a function of depth using the real noise, gaps and systematics. Interpolating the curve gives the depth at 50% and 90% completeness and the corresponding planet radius in the presence of the known planet.

**How.** For each of 9 depths (50, 75, 100, 150, 200, 270, 350, 450, 600 ppm) and 10 injections per depth, draw a random mid-transit epoch t0 uniform in [0, P0) with numpy.random.default_rng(42), subtract a box transit of that depth, duration 0.123708 d (2.969 h, the archive duration) and period P0 = 6.267823 d from a COPY of the cleaned flux, and run the same BoxLeastSquares power evaluation (likelihood objective) on the precomputed grid of 405 periods x 5 durations. An injection is 'recovered' when |P_rec - P0|/P0 < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25. Completeness is recovered/n per depth with binomial error sqrt(p(1-p)/n); depths at 50% and 90% completeness are linearly interpolated on the depth grid; radii use Rp = R* sqrt(depth) with R* = 1.19 R_sun and 1 R_sun = 109.076 R_earth.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

> **Limb darkening.** Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such. <https://doi.org/10.1086/340977>

**Inputs.**

- **curve:** planet_present (real pi Men c transits left in the light curve)
- **period_days:** 6.26782
- **duration_days:** 0.123708
- **depths_ppm:**
  - 50
  - 75
  - 100
  - 150
  - 200
  - 270
  - 350
  - 450
  - 600
- **n_injections_per_depth:** 10
- **seed:** 42
- **n_periods_searched:** 405
- **period_grid_days:**
  - 5.5
  - 7
- **durations_days:**
  - 0.08
  - 0.1
  - 0.12
  - 0.15
  - 0.18
- **recovery_criterion:**
  - **period_tol_relative:** 0.01
  - **depth_tol_relative:** 0.25

**Result.**

- **completeness_table:**
| depth_inj_ppm | n | n_recovered | completeness | completeness_err | mean_depth_rec_ppm | median_depth_rec_ppm | mean_snr | rp_over_rs | rp_rearth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 10 | 0 | 0 | 0 | 268.437 | 268.493 | 61.8701 | 0.00707107 | 0.917828 |
| 75 | 10 | 0 | 0 | 0 | 267.932 | 268.035 | 61.7538 | 0.00866025 | 1.1241 |
| 100 | 10 | 0 | 0 | 0 | 267.464 | 267.595 | 61.6459 | 0.01 | 1.298 |
| 150 | 10 | 0 | 0 | 0 | 266.44 | 266.598 | 61.4099 | 0.0122474 | 1.58972 |
| 200 | 10 | 1 | 0.1 | 0.0948683 | 261.635 | 265.776 | 61.5026 | 0.0141421 | 1.83566 |
| 270 | 10 | 10 | 1 | 0 | 274.194 | 264.551 | 63.2664 | 0.0164317 | 2.13284 |
| 350 | 10 | 10 | 1 | 0 | 327.635 | 320.111 | 72.508 | 0.0187083 | 2.42834 |
| 450 | 10 | 10 | 1 | 0 | 436.753 | 427.423 | 99.4011 | 0.0212132 | 2.75348 |
| 600 | 10 | 10 | 1 | 0 | 587.999 | 582.526 | 130.363 | 0.0244949 | 3.17945 |
- **threshold_50:**
  - **target:** 0.5
  - **reached:** True
  - **depth_ppm:** 231.111
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 200
    - 270
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.10 at 200 ppm and 1.00 at 270 ppm
  - **rp_over_rs:** 0.0152023
  - **rp_rearth:** 1.97327
- **threshold_90:**
  - **target:** 0.9
  - **reached:** True
  - **depth_ppm:** 262.222
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 200
    - 270
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.10 at 200 ppm and 1.00 at 270 ppm
  - **rp_over_rs:** 0.0161933
  - **rp_rearth:** 2.10189
- **real_planet:**
  - **archive_depth_ppm:** 267.59
  - **bls_depth_ppm:** 269.394
  - **completeness_at_270ppm_bin:** 1
  - **n_recovered_at_270ppm_bin:** 10
  - **n_at_270ppm_bin:** 10
  - **completeness_at_archive_depth:** 0.969014
  - **completeness_at_bls_depth:** 0.992207
  - **rp_rearth_from_archive_depth:** 2.1233
  - **rp_rearth_from_bls_depth:** 2.13044
  - **rp_archive_rearth:** 2.10729
- **n_injections_total:** 90

**Interpretation.** With the real planet present, completeness rises from 0% at 50 ppm to 100% at 600 ppm. The 50% completeness depth is 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm), and the 90% completeness depth is 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm). At the planet's own depth (270 ppm bin) 10 of 10 injections are recovered (100%); interpolated at the archive depth (267.6 ppm) completeness is 97% and at the BLS depth (269.4 ppm) it is 99%. At injected depths of 50-150 ppm the mean recovered depth stays near 268 ppm: the search is finding the real pi Men c signal already present in the light curve rather than the shallower injection, so the low-depth part of this curve reflects competition with the real planet. The calibrated statement for the real detection is therefore: a 270 ppm signal at P = 6.2678 d and 2.969 h duration is recovered in 10 of 10 injections in this sector, and the search falls to 50% completeness for an additional transit train at roughly 231 ppm (Rp ~ 1.97 R_earth).

**Caveats & limitations.**

- PLANET PRESENT: the real pi Men c signal (267.6 ppm) remains in the light curve for every injection; at injected depths below ~200 ppm BLS usually recovers the real planet instead of the injection, so the low-depth completeness is not the sensitivity to an independent co-periodic second planet. The planet-removed calibration (next) addresses this.
- Box transits are injected with the archive duration and no limb darkening or ingress/egress; a real limb-darkened transit of the same (Rp/R*)^2 has slightly different shape and BLS depth.
- Only one sector and one period (P0 = 6.268 d) are calibrated in the main grid; the small period probe below is coarse.
- With 10 injections per depth the binomial error is up to 16 percentage points (at p = 0.5), and 0/10 or 10/10 bins have zero binomial error but a 95% confidence interval spanning roughly 0-30% or 70-100% (rule of three).
- The recovery criterion tests period and depth agreement with the injected signal; it does not by itself calibrate false alarms from systematics at unrelated periods.

**Evidence & links.**

- [EV-INJ-0004](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0005](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 7. Mask the real pi Men c transits to build the planet-removed light curve

*Step key:* `mask_planet` · *UTC:* 2026-12-21T19:03:00Z

**Why (for astronomers).** The planet-present curve is limited at low depths by the real pi Men c transits themselves. To measure the intrinsic, planet-free sensitivity of the same search on the same data, we build a planet-removed copy of the light curve by cutting out every cadence within a padded window around the predicted pi Men c transit mid-times. Masked cadences are removed from the arrays entirely (never injected into), so the only periodic transit train at P0 in the planet-removed light curve is the synthetic one.

**How.** Using the baseline BLS ephemeris (P = 6.267722 d, t0 = 1.676000 d relative to the first clean cadence) and the archive transit duration 0.123708 d (2.969 h), remove every cadence whose phase-folded time from mid-transit satisfies |phase x P| <= duration/2 + 1.5 x cadence = 0.063938 d (cadence = 0.0013889 d, margin = 0.002083 d). The kept TIME, PDCSAP flux and error arrays are passed to the identical BLS grid and injection-recovery driver; the BLS helpers also drop any non-finite cadences defensively. A baseline BLS is then run on the planet-removed light curve to record what remains.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **period_days:** 6.26772
- **t0_rel_days:** 1.676
- **duration_days:** 0.123708
- **margin_factor:** 1.5
- **cadence_days:** 0.00138892
- **n_before:** 20250

**Result.**

- **mask:**
  - **rule:** remove cadences with \|phase x period\| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times
  - **period_days:** 6.26772
  - **t0_days:** 1.676
  - **duration_days:** 0.123708
  - **cadence_days:** 0.00138892
  - **margin_factor:** 1.5
  - **margin_days:** 0.00208338
  - **half_window_days:** 0.0639375
  - **window_days:** 0.127875
  - **n_transits_in_span:** 5
  - **n_before:** 20250
  - **n_masked:** 459
  - **n_after:** 19791
  - **mask_fraction:** 0.0226667
  - **mask_percent:** 2.26667
  - **baseline_before_days:** 28.8062
  - **baseline_after_days:** 28.8062
  - **scatter_ppm_before:** 170.547
  - **scatter_ppm_after:** 165.863
- **bls_on_planet_removed:**
  - **period:** 6.71835
  - **depth_ppm:** 105.214
  - **depth_err_ppm:** 3.91113
  - **snr:** 26.9012
  - **duration_days:** 0.184
  - **transit_time:** 5.468
  - **power:** 371.837
  - **top_peaks:**
| period | power | duration | transit_time | depth |
| --- | --- | --- | --- | --- |
| 6.71835 | 371.837 | 0.184 | 5.468 | 0.000105214 |
| 6.93856 | 337.489 | 0.184 | 4.756 | 0.000100428 |
| 6.50759 | 326.72 | 0.184 | 6.068 | 9.88093e-05 |
| 6.30583 | 243.922 | 0.184 | 6.044 | 8.53782e-05 |
| 5.81448 | 185.492 | 0.152 | 1.66 | 9.10956e-05 |

**Interpretation.** Masking removes 459 of 20250 clean cadences (2.27% of the light curve) across 5 predicted transits, leaving 19791 cadences. The baseline is unchanged at 28.81 d (no transit falls at the array edges), and the overall RMS drops from 170.5 ppm to 165.9 ppm because the transit dips themselves are removed. Re-running the local BLS on the planet-removed light curve no longer finds pi Men c at P0: the strongest remaining peak is P = 6.7183 d, box duration 4.42 h, depth 105.2 ppm with formal depth SNR 26.9. This feature was already the third-strongest peak in the baseline search; it is a correlated-noise/systematic structure in the PDCSAP light curve rather than a planet, and it sets the background against which shallow injections at P0 must compete.

**Caveats & limitations.**

- Masking removes 2.27% of the cadences (all cadences in the transit windows), which slightly reduces the effective in-transit coverage and SNR of the light curve relative to an ideal planet-free observation.
- The mask is defined from the baseline BLS ephemeris (P, t0) and the archive duration; it removes the transit cores plus a small margin, so any low-level out-of-transit baseline variation or systematic correlated with transit times is also removed.
- Removing the transits lowers the measured scatter but leaves the correlated noise and systematics of the sector intact; as the baseline search on the removed light curve shows, a ~100 ppm, ~4.4 h residual feature at P ~ 6.72 d remains.
- The planet-removed light curve is a synthetic construct for calibration only; it is not a physical model of a planet-free star and would not be used for a discovery claim.

**Evidence & links.**

- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
- [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
## 8. PLANET REMOVED: run the identical injection-recovery grid on the transit-masked light curve (planet-free sensitivity)

*Step key:* `injection_recovery_planet_removed` · *UTC:* 2026-12-21T19:03:08Z

**Why (for astronomers).** The planet-present curve mixes the detectability of an injected transit with competition from the real pi Men c transits. Repeating the identical experiment on the planet-removed light curve isolates the intrinsic sensitivity of the search: with the real planet's transits cut out, completeness as a function of depth measures the minimum detectable transit depth and planet radius this light curve and BLS search can achieve at P0. Comparing the two curves quantifies how much of the planet-present limit was caused by the real planet itself versus the sector's noise and systematics.

**How.** Same grid and settings as the planet-present run, applied to the 19791-cadence planet-removed light curve: depths 50, 75, 100, 150, 200, 270, 350, 450, 600 ppm x 10 injections, seed 42 (the same random epochs t0 as the planet-present run, paired), box duration 0.123708 d, period P0 = 6.267823 d, identical local BLS grid (405 periods from 5.5 to 7.0 d x 5 durations, likelihood objective) rebuilt on the masked timestamps, and the same recovery criterion (|P_rec - P0|/P0 < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25). Injections only touch kept cadences; masked gaps are absent from the arrays and are never injected into. Completeness = recovered/n with binomial error sqrt(p(1-p)/n); 50% and 90% depths are linearly interpolated on the depth grid and converted to Rp with R* = 1.19 R_sun.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

> **Limb darkening.** Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such. <https://doi.org/10.1086/340977>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **curve:** planet_removed (transit-masked light curve; planet-free sensitivity)
- **n_points:** 19791
- **mask:**
  - **rule:** remove cadences with \|phase x period\| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times
  - **period_days:** 6.26772
  - **t0_days:** 1.676
  - **duration_days:** 0.123708
  - **cadence_days:** 0.00138892
  - **margin_factor:** 1.5
  - **margin_days:** 0.00208338
  - **half_window_days:** 0.0639375
  - **window_days:** 0.127875
  - **n_transits_in_span:** 5
  - **n_before:** 20250
  - **n_masked:** 459
  - **n_after:** 19791
  - **mask_fraction:** 0.0226667
  - **mask_percent:** 2.26667
  - **baseline_before_days:** 28.8062
  - **baseline_after_days:** 28.8062
  - **scatter_ppm_before:** 170.547
  - **scatter_ppm_after:** 165.863
- **period_days:** 6.26782
- **duration_days:** 0.123708
- **depths_ppm:**
  - 50
  - 75
  - 100
  - 150
  - 200
  - 270
  - 350
  - 450
  - 600
- **n_injections_per_depth:** 10
- **seed:** 42
- **n_periods_searched:** 405
- **period_grid_days:**
  - 5.5
  - 7
- **durations_days:**
  - 0.08
  - 0.1
  - 0.12
  - 0.15
  - 0.18
- **recovery_criterion:**
  - **period_tol_relative:** 0.01
  - **depth_tol_relative:** 0.25

**Result.**

- **completeness_table:**
| depth_inj_ppm | n | n_recovered | completeness | completeness_err | mean_depth_rec_ppm | median_depth_rec_ppm | mean_snr | rp_over_rs | rp_rearth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 10 | 0 | 0 | 0 | 106.975 | 104.29 | 27.3383 | 0.00707107 | 0.917828 |
| 75 | 10 | 0 | 0 | 0 | 105.274 | 103.827 | 27.2353 | 0.00866025 | 1.1241 |
| 100 | 10 | 0 | 0 | 0 | 119.753 | 113.108 | 29.9964 | 0.01 | 1.298 |
| 150 | 10 | 4 | 0.4 | 0.154919 | 135.248 | 116.712 | 30.9517 | 0.0122474 | 1.58972 |
| 200 | 10 | 9 | 0.9 | 0.0948683 | 189.207 | 184.59 | 40.7541 | 0.0141421 | 1.83566 |
| 270 | 10 | 10 | 1 | 0 | 269.89 | 268.774 | 58.6733 | 0.0164317 | 2.13284 |
| 350 | 10 | 10 | 1 | 0 | 333.595 | 326.075 | 73.8089 | 0.0187083 | 2.42834 |
| 450 | 10 | 10 | 1 | 0 | 441.604 | 427.83 | 96.5641 | 0.0212132 | 2.75348 |
| 600 | 10 | 10 | 1 | 0 | 593.961 | 588.482 | 131.652 | 0.0244949 | 3.17945 |
- **threshold_50:**
  - **target:** 0.5
  - **reached:** True
  - **depth_ppm:** 160
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 150
    - 200
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.40 at 150 ppm and 0.90 at 200 ppm
  - **rp_over_rs:** 0.0126491
  - **rp_rearth:** 1.64186
- **threshold_90:**
  - **target:** 0.9
  - **reached:** True
  - **depth_ppm:** 200
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 150
    - 200
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.40 at 150 ppm and 0.90 at 200 ppm
  - **rp_over_rs:** 0.0141421
  - **rp_rearth:** 1.83566
- **real_planet_reference:**
  - **archive_depth_ppm:** 267.59
  - **bls_depth_ppm:** 269.394
  - **completeness_at_270ppm_bin:** 1
  - **n_recovered_at_270ppm_bin:** 10
  - **n_at_270ppm_bin:** 10
  - **completeness_at_archive_depth:** 0.996557
  - **completeness_at_bls_depth:** 0.999134
  - **rp_rearth_from_archive_depth:** 2.1233
  - **rp_rearth_from_bls_depth:** 2.13044
  - **rp_archive_rearth:** 2.10729
- **n_injections_total:** 90

**Interpretation.** With the real planet removed, completeness rises from 0% at 50 ppm to 100% at 600 ppm. The 50% completeness depth is 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm), and the 90% completeness depth is 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm). At injected depths of 50-100 ppm the mean recovered depth is 107-120 ppm with recovered period near 6.718 d: the search is locking onto the residual ~105 ppm, 4.4 h correlated-noise feature at P ~ 6.72 d rather than the injection, so those shallow bins are not recovered. From 150 ppm upward the injection at P0 competes successfully (4/10 at 150 ppm, 9/10 at 200 ppm, 10/10 at 270 ppm and above). Compared with the planet-present curve (50% at 231.1 ppm (Rp = 1.97 R_earth); 90% at 262.2 ppm (Rp = 2.10 R_earth)), removing the planet lowers the 50% threshold to 160.0 ppm (Rp = 1.64 R_earth) and the 90% threshold to 200.0 ppm (Rp = 1.84 R_earth). The real pi Men c depth (270 ppm bin) sits at 100% completeness on the planet-removed curve as well (10/10 injections).

**Caveats & limitations.**

- PLANET REMOVED: the mask removes 2.27% of the cadences (all cadences in the transit windows), slightly reducing the effective baseline coverage and SNR relative to an ideal planet-free observation.
- The planet-removed light curve still contains the sector's real correlated noise and systematics; the residual ~100 ppm, ~4.4 h feature at P ~ 6.72 d limits recovery of injections shallower than ~150 ppm and is the main reason the planet-free thresholds are not lower.
- Box transits are injected with the archive duration and no limb darkening or ingress/egress; the depth-to-radius conversion Rp = R* sqrt(depth) is therefore approximate.
- Only one sector and one period (P0 = 6.268 d) are calibrated in the main grid; the small period probe below is coarse and was run on the planet-present light curve.
- With 10 injections per depth the binomial error is up to 16 percentage points; 0/10 and 10/10 bins have zero binomial error by construction but 95% confidence intervals of roughly 0-30% and 70-100% (rule of three).
- The recovery criterion tests period and depth agreement with the injected signal; it does not by itself calibrate false alarms from systematics at unrelated periods.

**Evidence & links.**

- [EV-INJ-0006](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0007](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 9. Probe how completeness depends on orbital period (3.0, 6.27 and 10.0 d) with the planet present

*Step key:* `period_probe` · *UTC:* 2026-12-21T19:03:10Z

**Why (for astronomers).** The main completeness curves are calibrated only at the period of pi Men c. Whether the same depth is equally recoverable at a shorter or longer period depends on how many transits fit in the 28.8-day sector, on the trial-duration grid and on period aliases. A small probe at three periods quantifies the size of that period dependence without turning the run into a full two-dimensional survey simulation.

**How.** 3 injections per cell at periods 3.000, 6.268, 10.000 d and depths 150, 300, 450 ppm (27 injections total), seed 42, on the planet-present light curve. For each period a local BLS grid P*(1 +/- 10%) is built once and reused; the injected duration (0.123708 d) and the recovery criterion are identical to the main experiments.

> **Period aliases and harmonics.** A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth. <https://doi.org/10.1086/345520>

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **curve:** planet_present
- **probe_periods_days:**
  - 3
  - 6.26782
  - 10
- **depths_ppm:**
  - 150
  - 300
  - 450
- **n_injections_per_cell:** 3
- **seed:** 42
- **period_grids_days:**
  - **3.000000:**
    - 2.7
    - 3.2995
  - **6.267823:**
    - 5.64104
    - 6.89315
  - **10.000000:**
    - 9
    - 11.0053

**Result.**

- **summary:**
| period_inj_days | depth_inj_ppm | n | n_recovered | completeness | completeness_err |
| --- | --- | --- | --- | --- | --- |
| 3 | 150 | 3 | 1 | 0.333333 | 0.272166 |
| 3 | 300 | 3 | 3 | 1 | 0 |
| 3 | 450 | 3 | 3 | 1 | 0 |
| 6.26782 | 150 | 3 | 0 | 0 | 0 |
| 6.26782 | 300 | 3 | 3 | 1 | 0 |
| 6.26782 | 450 | 3 | 3 | 1 | 0 |
| 10 | 150 | 3 | 0 | 0 | 0 |
| 10 | 300 | 3 | 2 | 0.666667 | 0.272166 |
| 10 | 450 | 3 | 3 | 1 | 0 |
- **n_injections_total:** 27

**Interpretation.** Recovery counts (out of 3 injections per cell): P=3.000 d, 150 ppm: 1/3; P=3.000 d, 300 ppm: 3/3; P=3.000 d, 450 ppm: 3/3; P=6.268 d, 150 ppm: 0/3; P=6.268 d, 300 ppm: 3/3; P=6.268 d, 450 ppm: 3/3; P=10.000 d, 150 ppm: 0/3; P=10.000 d, 300 ppm: 2/3; P=10.000 d, 450 ppm: 3/3. At P0 = 6.268 d the probe agrees with the main planet-present experiment's high completeness at 300 and 450 ppm. Shorter and longer periods differ because the number of transits per sector changes and, at 3.0 d, the real planet's P/2 harmonic at ~3.134 d competes with shallow injections inside the search window. These numbers are indicative only (3 injections per cell).

**Caveats & limitations.**

- Three injections per cell give 33-percentage-point granularity; no threshold interpolation is attempted for the probe.
- The local search window at P = 3.0 d (2.7-3.3 d) contains the P/2 harmonic of pi Men c at 3.134 d, so low recovery there reflects alias competition as well as fewer transits.
- The real planet remains in the light curve for all probe injections, exactly as in the planet-present grid; the probe was not repeated on the planet-removed light curve.

**Evidence & links.**

- [EV-INJ-0008](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
## 10. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T19:03:12Z

**Why (for astronomers).** A completeness claim is only useful if an astronomer can audit how it was derived. The report embeds the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes), the per-depth tables for both the planet-present and planet-removed calibrations, the transit-masking rule and mask statistics, the thresholds, the period probe and the caveats alongside the findings, while results.json holds every numeric output and both complete per-injection tables for machine reuse.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/injection_recovery.md; results.json holds the baseline BLS solution, the mask statistics, the planet-removed baseline search, the per-injection rows and completeness tables for both curves, the 50%/90% thresholds and the period probe; the two-panel completeness plot is saved under artifacts/.

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/completeness_curve.png
- **evidence_files:**
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0001_sync.bin
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0002_invoke.bin
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0003_tess2025042113628-s0089-0000000261136679-0286-s_lc.fits
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0004_injection_recovery_table.csv
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0005_injection_completeness_summary.json
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0006_injection_recovery_table_planet_removed.csv
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0007_injection_completeness_summary_planet_removed.json
  - runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0008_injection_period_probe_table.csv

**Result.**

- **threshold_50_planet_present:**
  - **target:** 0.5
  - **reached:** True
  - **depth_ppm:** 231.111
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 200
    - 270
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.10 at 200 ppm and 1.00 at 270 ppm
  - **rp_over_rs:** 0.0152023
  - **rp_rearth:** 1.97327
- **threshold_90_planet_present:**
  - **target:** 0.9
  - **reached:** True
  - **depth_ppm:** 262.222
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 200
    - 270
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.10 at 200 ppm and 1.00 at 270 ppm
  - **rp_over_rs:** 0.0161933
  - **rp_rearth:** 2.10189
- **threshold_50_planet_removed:**
  - **target:** 0.5
  - **reached:** True
  - **depth_ppm:** 160
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 150
    - 200
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.40 at 150 ppm and 0.90 at 200 ppm
  - **rp_over_rs:** 0.0126491
  - **rp_rearth:** 1.64186
- **threshold_90_planet_removed:**
  - **target:** 0.9
  - **reached:** True
  - **depth_ppm:** 200
  - **lower_limit_ppm:** n/a
  - **bracket_ppm:**
    - 150
    - 200
  - **censored:** n/a
  - **note:** linear interpolation between completeness 0.40 at 150 ppm and 0.90 at 200 ppm
  - **rp_over_rs:** 0.0141421
  - **rp_rearth:** 1.83566
- **real_planet_completeness_at_270ppm_bin_planet_present:** 1
- **real_planet_completeness_at_270ppm_bin_planet_removed:** 1
- **mask_fraction:** 0.0226667
- **n_evidence_items:** 8
- **elapsed_s:** 20.85

**Interpretation.** The report is self-contained: the baseline recovery, the injection-recovery method, the planet-present and planet-removed results tables, the transit-masking rule and mask statistics, the calibrated 50%/90% completeness depths and radii for both curves, the period-dependence probe and the full evidence register are in one document, so every number can be traced to stored bytes and hashes. The run took 20.9 s.

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.
- Interpretation text is generated from the computed values; if the archive values, light curve, mask or random seed change, re-run rather than editing the report.

**Evidence & links.**

- [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-INJ-0002](https://mast.stsci.edu/api/v0/invoke)
- [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits)
- [EV-INJ-0004](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0005](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0006](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0007](https://archive.stsci.edu/missions-and-data/tess)
- [EV-INJ-0008](https://archive.stsci.edu/missions-and-data/tess)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T19:03:12Z · Steps: 10

### Summary

Baseline BLS recovers pi Men c at P = 6.267722 d (archive 6.267823 d), depth 269.4 ppm (archive 267.6 ppm), SNR 62.1. Planet-present injection-recovery (90 injections, seed 42): 50% at 231.1 ppm (Rp = 1.97 R_earth); 90% at 262.2 ppm (Rp = 2.10 R_earth); real 270 ppm bin 10/10. Planet-removed (459 cadences, 2.27%, masked; 90 injections, same seed): 50% at 160.0 ppm (Rp = 1.64 R_earth); 90% at 200.0 ppm (Rp = 1.84 R_earth); real 270 ppm bin 10/10.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/completeness_curve.png`
- **injection tables:** `evidence_raw/ (planet-present and planet-removed CSV tables)`

### Suggested next steps

- Repeat both calibrations over many sectors and a grid of periods and durations to build a survey-level completeness function for TESS 2-minute targets.
- Extend the depth grid below 50 ppm and increase injections per depth (n >= 100, multiple seeds) to resolve the planet-free 50%/90% thresholds and the transition near the residual ~100 ppm background with smaller binomial errors.
- Inject limb-darkened Mandel-Agol transits (and fit them with a full transit model) to remove the box-depth vs (Rp/R*)^2 approximation.
- Characterise or model the residual ~100 ppm, ~4.4 h feature at P ~ 6.72 d in the sector 89 PDCSAP light curve to see whether detrending could lower the planet-free detection floor.
- Extend the recovery criterion with false-alarm and vetting calibration (odd-even, secondary eclipse, period aliases) to connect completeness with reliability.
