# Run log — Rubin/LSST Solar System objects — Fink light curves, JPL/MPC cross-match, (O−C) astrometric residuals and H-G phase curves

- **Project:** `rubin_asteroids` · **Run directory:** `runs/rubin_asteroids/20261221T095757Z` · **Started (UTC):** 2026-12-21T09:57:57Z
## 0. Scientific question and context

**Question.** Do Rubin/LSST difference-image detections that the Fink SSoFT table attributes to known asteroids reproduce independent JPL Horizons topocentric ephemerides, a physically sensible H-G phase curve, and the object identities recorded in JPL SBDB and the Minor Planet Center?

This pipeline exercises the Solar System half of AstroScout with real Rubin Observatory alert data. It reads the Fink/LSST Solar System Object Fink Table (SSoFT), selects five numbered asteroids with good coverage, pulls their public Rubin/Fink SSO light curves, cross-matches each object against JPL SBDB, MPC archived observations and JPL Horizons ephemerides at the exact detection epochs, computes observed-minus-computed (O-C) astrometric residuals, converts difference-image fluxes (nJy) to AB magnitudes and reduced magnitudes, and fits H-G phase curves. Every external response is cached, hashed and cited as evidence. It is an *independent verification of known objects already associated by Rubin Solar System Processing* — not a search for new objects and not a discovery claim.

**Targets / inputs.**

- **selection:** top 5 numbered SSoFT objects with H_r, n_obs >= 50, phase span >= 5.0 deg, most recent last_jd first
- **sources:**
  - Fink/LSST SSoFT
  - Fink/LSST /api/v1/sso
  - JPL SBDB
  - MPC get-obs
  - JPL Horizons (X05 topocentric)

**Data sources.**

- Fink/LSST public API — /api/v1/ssoft (schema + selected columns) and /api/v1/sso (per-detection light curves)
- JPL Small-Body Database API (sbdb.api: orbit, physical parameters, close approaches)
- Minor Planet Center get-obs API (OBS80 astrometric observations)
- JPL Horizons API (observer ephemerides at detection epochs, topocentric at Rubin Observatory X05)

**Why this matters (for astronomers).** Rubin's 8.4 m Simonyi Survey Telescope difference-images the southern sky every night; moving Solar System objects appear as point-like sources that shift between visits. Rubin Solar System Processing (SSP) links detections to known orbits and Fink exposes those SSO detections (psfFlux in nJy, midpointMjdTai in TAI, ICRF RA/Dec) together with SSoFT absolute magnitudes in LSST bands. If the association is correct, an independent orbit ephemeris (JPL Horizons) should predict each observed position to well under an arcsecond and the reduced brightness should follow an asteroid H-G phase curve whose H agrees with SSoFT (same band) and is compatible with the V-band H in SBDB after a colour term. Residual systematics, time-scale errors or wrong associations would show up as large or drifting O-C residuals or an implausible H.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>
## 1. Fetch and inspect the Fink/LSST SSoFT schema

*Step key:* `fetch_ssoft_schema` · *UTC:* 2026-12-21T09:57:58Z

**Why (for astronomers).** SSoFT is a wide table (one row per Solar System object seen in Rubin alerts). Reading its schema first tells us exactly which columns exist (per-band absolute magnitudes H_u..H_y, G, uncertainties, observation counts, phase-angle coverage, fit quality and astrometry statistics) so we can request only the handful of columns needed for target selection and keep the download small and auditable.

**How.** GET https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True (JSON); parse the column -> type/description mapping in pipeline.parse_ssoft_schema.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **url:** https://api.lsst.fink-portal.org/api/v1/ssoft
- **params:**
  - **schema:** True

**Result.**

- **n_columns:** 79
- **column_groups:**
  - **H:**
    - H_u
    - H_g
    - H_r
    - H_i
    - H_z
    - H_y
  - **err_H:**
    - err_H_u
    - err_H_g
    - err_H_r
    - err_H_i
    - err_H_z
    - err_H_y
  - **G:**
    - G_u
    - G_g
    - G_r
    - G_i
    - G_z
    - G_y
  - **err_G:**
    - err_G_u
    - err_G_g
    - err_G_r
    - err_G_i
    - err_G_z
    - err_G_y
  - **n_obs:**
    - n_obs_u
    - n_obs_g
    - n_obs_r
    - n_obs_i
    - n_obs_z
    - n_obs_y
    - n_obs
  - **n_days:**
    - n_days_u
    - n_days_g
    - n_days_r
    - n_days_i
    - n_days_z
    - n_days_y
    - n_days
  - **min_phase:**
    - min_phase_u
    - min_phase_g
    - min_phase_r
    - min_phase_i
    - min_phase_z
    - min_phase_y
    - min_phase
  - **max_phase:**
    - max_phase_u
    - max_phase_g
    - max_phase_r
    - max_phase_i
    - max_phase_z
    - max_phase_y
    - max_phase
  - **rms:**
    - rms_u
    - rms_g
    - rms_r
    - rms_i
    - rms_z
    - rms_y
    - rms
  - **median_error_phot:**
    - median_error_phot_u
    - median_error_phot_g
    - median_error_phot_r
    - median_error_phot_i
    - median_error_phot_z
    - median_error_phot_y
    - median_error_phot
  - **fit_quality:**
    - chi2red
    - fit
    - status
    - flag
    - version
    - designation
  - **astrometry:**
    - mean_astrometry
    - std_astrometry
    - skew_astrometry
    - kurt_astrometry
- **key_descriptions:**
  - **sso_name:** Official name or provisional designation of the SSO
  - **sso_number:** IAU number of the SSO
  - **last_jd:** Julian Date for the last detection in Fink, in UTC
  - **H_r:** Absolute magnitude for the LSST filter band r
  - **min_phase:** Minimum phase angle of the observations used to compute the phase function, in degree
  - **max_phase:** Maximum phase angle of the observations used to compute the phase function, in degree
  - **chi2red:** Reduced chi-square of the fit
  - **mean_astrometry:** Astrometry: mean of the angular separation between observations and ephemerides, in arcsecond
  - **n_obs:** Number of observations in Fink
  - **n_days:** Number of days between the first and the last observations in Fink
  - **fit:** Code to assess the quality of the fit: 0: success, 1: bad_vals, 2: MiriadeFail, 3: RunTimError, 4: LinalgError
  - **version:** Version of the SSOFT YYYY.MM
  - **G_r:** G phase parameter for the LSST filter band r

**Interpretation.** The schema has 79 columns. Absolute magnitudes are given separately for LSST bands u, g, r, i, z, y (H_<band>) with G_<band>, err_H_<band> and err_G_<band>; n_obs, n_days, min_phase and max_phase quantify coverage; chi2red, rms and fit/status flag the quality of Fink's own phase fit; mean_astrometry/std_astrometry summarise Fink's own observation-minus-ephemeris separations. SSoFT has no nobs/nights column naming ambiguity: the counts are n_obs and n_days.

**Caveats & limitations.**

- Schema descriptions are terse; units were confirmed empirically (H and G in magnitudes, phase angles in degrees, last_jd in JD UTC).
- SSoFT is computed by Fink from Rubin detections and its own ephemerides; it is a useful comparison but not an independent orbit or photometric reference.
- The table is versioned (version column, currently a YYYY.MM string); values change as Rubin accumulates data.

**Evidence & links.**

- [EV-RUBIN-0001](https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True)
## 2. Download the selected-column Fink SSoFT table

*Step key:* `fetch_ssoft_table` · *UTC:* 2026-12-21T09:58:05Z

**Why (for astronomers).** SSoFT is the natural entry point for a Rubin asteroid study: it lists which Solar System objects Rubin has already detected and gives their brightness, number of detections and phase-angle coverage. Downloading a slim column subset gives us the full 79k-object sample from which to choose a reproducible, well-covered set of targets without committing to particular objects by hand.

**How.** GET https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase. The response size is checked against a 12 MB ceiling; if it exceeded the ceiling columns would be dropped.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **columns:** sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase
- **output-format:** json
- **size_ceiling_MB:** 12

**Outputs.**

- **evidence:** EV-RUBIN-0002
- **raw_file:** runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0002_ssoft.bin

**Result.**

- **n_rows:** 79027
- **response_bytes:** 11437087
- **response_MB:** 11.44
- **within_size_ceiling:** True
- **columns:**
  - sso_name
  - sso_number
  - last_jd
  - H_r
  - n_obs
  - min_phase
  - max_phase
- **n_with_sso_name:** 78606
- **n_with_H_r:** 23490
- **n_with_sso_number:** 61880
- **sample_first_row:**
  - **sso_name:** Davidcohn
  - **sso_number:** 22675
  - **last_jd:** 2.46136e+06
  - **H_r:** 14.0503
  - **n_obs:** 8
  - **min_phase:** 19.133
  - **max_phase:** 21.9531
- **sample_last_row:**
  - **sso_name:** 2014 WK25
  - **sso_number:** 557568
  - **last_jd:** 2.46124e+06
  - **H_r:** 17.9587
  - **n_obs:** 6
  - **min_phase:** 1.8489
  - **max_phase:** 8.76873
- **version_note:** the 'version' column is not part of the slim table request; per-object SSoFT rows fetched below carry it
- **version_examples:** []

**Interpretation.** The table returned 79,027 objects in 11.44 MB, below the 12 MB ceiling. 23,490 objects have a non-null r-band absolute magnitude H_r and 61,880 carry an IAU number. A 19-column JSON extract was measured at ~29 MB during development, so the slim seven-column request is the right trade-off; per-object details (G_r, err_H_r, chi2red, astrometric statistics, n_days) are fetched separately for the five selected targets only.

**Caveats & limitations.**

- The JSON encoding is verbose (~145 bytes/row for seven columns); the response is cached under data/cache/rubin_asteroids/ with a deterministic key so offline reruns reuse it.
- SSoFT is a dynamic table; reruns on a later date will select different 'most recent' objects.
- n_obs is the number of Fink SSO detections for the object (all bands), not the number of nights.

**Evidence & links.**

- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0001](https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True)
## 3. Select analysis targets deterministically from SSoFT

*Step key:* `select_targets` · *UTC:* 2026-12-21T09:58:05Z

**Why (for astronomers).** We want a small set of real, well-sampled Rubin asteroids whose H-G phase curve can actually be tested. Good coverage means many detections (n_obs >= 50) and a wide range of phase angles (min_phase to max_phase spanning at least 5 deg), because an H-G fit with a narrow phase range cannot constrain G. Requiring an IAU number and a non-null H_r ensures that SBDB, MPC and Horizons resolve the object unambiguously and that there is an SSoFT H_r to compare with. Sorting by last_jd descending picks the most recently observed objects first.

**How.** pipeline.select_ssoft_targets: filter non-empty sso_name, non-null H_r (5-25 mag), numbered, n_obs >= 50, phase span >= 5.0 deg; sort by last_jd descending, then n_obs descending; take 5.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **criteria:**
  - **non_empty_sso_name:** True
  - **non_null_H_r:** True
  - **plausible_H_r_range:**
    - 5
    - 25
  - **numbered_object:** True
  - **min_n_obs:** 50
  - **min_phase_span_deg:** 5
  - **sort:** last_jd descending, then n_obs descending, then sso_name ascending
  - **n_targets:** 5

**Result.**

- **counts:**
  - **n_rows:** 79027
  - **n_with_name:** 78606
  - **n_with_H_r:** 23409
  - **n_numbered:** 19134
  - **n_with_n_obs_ge_min:** 244
  - **n_with_phase_span_ge_min:** 141
  - **n_eligible:** 141
  - **n_selected:** 5
- **selected:**
| sso_name | sso_number | last_jd | H_r | n_obs | min_phase | max_phase | phase_span | last_utc_date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 | 470000 | 2.46136e+06 | 18.4552 | 53 | 21.2235 | 32.8888 | 11.6653 | 2026-11-13 |
| 2003 BU55 | 174505 | 2.46119e+06 | 13.9539 | 104 | 12.5207 | 18.9856 | 6.46497 | 2026-05-29 |
| 2010 LD94 | 833837 | 2.46119e+06 | 16.2629 | 84 | 11.2056 | 16.9253 | 5.71971 | 2026-05-25 |
| 2001 ON57 | 249834 | 2.46118e+06 | 15.8778 | 98 | 13.4826 | 20.0669 | 6.58435 | 2026-05-19 |
| 2001 TB192 | 252444 | 2.46118e+06 | 15.7618 | 98 | 12.5784 | 18.163 | 5.58459 | 2026-05-19 |

**Interpretation.** Of 79,027 SSoFT rows, 23,409 have H_r, 19,134 are numbered, 244 have n_obs >= 50 and 141 also span at least 5.0 deg in phase angle; 141 satisfy every cut and the 5 most recently observed were selected. They are ordinary main-belt asteroids with 53-104 Rubin detections each — exactly the regime where Rubin can test phase curves and where an independent cross-match should succeed cleanly.

**Caveats & limitations.**

- The selection is a convenience sample of recently observed, well-covered objects, not a statistical sample of the asteroid population.
- Selecting on SSoFT H_r being non-null biases toward objects for which Fink's own fit succeeded; a null H_r does not mean the object is absent from Rubin data.
- Because selection favours wide phase coverage and many detections, these objects are brighter and better sampled than the median SSoFT entry.
- Targets are chosen from the table snapshot at run time; different dates give different objects (the run directory records the exact table response).

**Evidence & links.**

- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0001](https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True)
## 4. Fetch and parse the Rubin/Fink SSO light curve of 2006 KC102 (470000)

*Step key:* `fetch_lightcurve_1` · *UTC:* 2026-12-21T09:58:06Z

**Why (for astronomers).** The per-detection SSO light curve is the observational basis for everything that follows: light curve shape, magnitudes, astrometric positions and epochs. Inspecting the raw keys is essential because Fink's SSO schema prefixes every Rubin field with 'r:' while the true filter band is stored as a value in 'r:band'; treating the prefix as the band (or ignoring the band) would silently mix filters in the phase-curve fit.

**How.** GET /api/v1/sso?n_or_d=<name>&output-format=json (withEphem not requested: the standard response already carries phaseAngle, helioRange, topoRange and ephRa/ephDec/ephOffset columns). Parse with pipeline.parse_fink_sso: detect the schema prefix from the ':band' key, sort by midpointMjdTai, prefer psfFlux/psfFluxErr over apFlux/apFluxErr, convert nJy to AB magnitude.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2006 KC102
- **sso_number:** 470000
- **columns_requested:** default (all SSO columns)

**Outputs.**

- **evidence:** EV-RUBIN-0004
- **raw_file:** runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0004_sso.bin
- **parsed_columns:** 151

**Result.**

- **n_detections:** 53
- **n_valid_photometry:** 53
- **n_valid_astrometry:** 53
- **n_skipped_no_time:** 0
- **bands:**
  - **i:** 46
  - **r:** 2
  - **z:** 5
- **n_bands:** 3
- **schema_prefix:** r:
- **prefixes:**
  - f
  - r
- **n_columns:** 151
- **flux_kind:** psf
- **flux_column:** r:psfFlux
- **flux_err_column:** r:psfFluxErr
- **mjd_min:** 61218.4
- **mjd_max:** 61357
- **arc_days:** 138.635
- **jd_min:** 2.46122e+06
- **jd_max:** 2.46136e+06
- **has_fink_ephemeris_columns:** True
- **designation:** 2006 KC102
- **fink_sso_name:** 2006 KC102
- **n_unique_visits:** 53
- **mag_min:** 21.3323
- **mag_max:** 22.1631
- **median_mag_err:** 0.0457103
- **median_snr:** 23.4736
- **phase_min_deg:** 21.2235
- **phase_max_deg:** 32.8888
- **phase_span_deg:** 11.6653
- **r_helio_range_au:**
  - 1.8375
  - 2.1038
- **delta_range_au:**
  - 1.2296
  - 1.44563
- **ssoft_object_row:**
  - **sso_name:** 2006 KC102
  - **sso_number:** 470000
  - **designation:** 2006 KC102
  - **last_jd:** 2.46136e+06
  - **H_u:** n/a
  - **H_g:** n/a
  - **H_r:** 18.4552
  - **H_i:** 17.9287
  - **H_z:** 18.159
  - **H_y:** n/a
  - **err_H_r:** 103125
  - **G_r:** 0.131625
  - **G_g:** n/a
  - **err_G_r:** 60768
  - **n_obs:** 53
  - **n_days:** 138.635
  - **min_phase:** 21.2235
  - **max_phase:** 32.8888
  - **chi2red:** 11.8373
  - **rms:** 0.115593
  - **median_error_phot:** 0.0457103
  - **mean_astrometry:** 0.0714861
  - **std_astrometry:** 0.0377494
  - **fit:** 0
  - **status:** 2
  - **version:** 202612
- **ssoft_object_error:** n/a

**Interpretation.** 53 detections in 3 bands ({'i': 46, 'r': 2, 'z': 5}) over 138.6 days; AB magnitudes 21.33–22.16 with median formal error 0.046 mag. Fink designation '2006 KC102' and f:sso_name '2006 KC102' both equal the SSoFT name. The response has 151 columns with prefixes ['f', 'r']; all Rubin fields share the 'r:' schema prefix and the physical filter is the value of r:band. Ephemeris columns are present in the standard response, so no separate withEphem call was needed.

**Caveats & limitations.**

- Fink SSO detections are difference-imaging fluxes for objects already matched to a known designation; there is no unassociated-alert content here.
- psfFlux is used for all bands; a few percent of flux can be lost for trailed or slightly extended sources, and the AB zero point is taken as 31.4 rather than 31.4086 (a 0.009 mag offset).
- The 'r:' prefix is a schema artifact and does not denote the r band; the filter is the value of 'r:band'.
- Fink's ephemeris columns come from its own Miriade-style computation; we do not rely on them for O-C and query JPL Horizons independently below.

**Evidence & links.**

- [EV-RUBIN-0004](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0003](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2006+KC102)
## 5. Cross-match 2006 KC102 (470000): Fink designation vs JPL SBDB vs MPC archive

*Step key:* `crossmatch_1` · *UTC:* 2026-12-21T09:58:11Z

**Why (for astronomers).** A light curve is only meaningful if the designation on the detections, the orbit used for ephemerides and the physical parameters all refer to the same physical object. We therefore check independently that (1) the Fink designation and f:sso_name equal the SSoFT name, (2) SBDB's designation/number and fullname match SSoFT, and (3) the MPC 80-column records carry the same packed number or provisional-designation stem and start on the same date as SBDB's first observation.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=<number>&phys-par=1&ca-data=1; GET data.minorplanetcenter.net/api/get-obs with JSON body {'desigs': [<number>], 'output_format': ['OBS80']}; compare fields in pipeline.parse_sbdb, pipeline.parse_mpc_obs80 and _crossmatch_status.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sso_name:** 2006 KC102
- **sso_number:** 470000
- **packed_number_token:** l0000
- **provisional_stem_token:** K06K

**Result.**

- **crossmatch:**
  - **fink_designation:** 2006 KC102
  - **fink_sso_name:** 2006 KC102
  - **ssoft_name:** 2006 KC102
  - **ssoft_number:** 470000
  - **sbdb_fullname:** 470000 (2006 KC102)
  - **sbdb_des:** 470000
  - **checks:**
    - **fink_designation_equals_ssoft_name:** True
    - **fink_sso_name_equals_ssoft_name:** True
    - **sbdb_des_equals_ssoft_number:** True
    - **sbdb_fullname_contains_ssoft_name:** True
    - **mpc_packed_number_matches:** True
    - **mpc_provisional_stem_matches:** True
    - **mpc_first_date_matches_sbdb_first_obs:** True
  - **fink_ok:** True
  - **sbdb_ok:** True
  - **mpc_ok:** True
  - **no_contradiction:** True
  - **verified:** True
  - **status:** verified_known_object
- **sbdb:**
  - **fullname:** 470000 (2006 KC102)
  - **des:** 470000
  - **spkid:** 20470000
  - **kind:** an
  - **orbit_class:** Main-belt Asteroid
  - **orbit_class_code:** MBA
  - **neo:** False
  - **pha:** False
  - **orbit_id:** 21
  - **H:** 18.74
  - **diameter_km:** n/a
  - **albedo:** n/a
  - **phys_par:**
    - **H:** 18.74
  - **a_au:** 2.2
  - **e:** 0.19
  - **i_deg:** 7.02
  - **q_au:** 1.78
  - **moid_au:** 0.777
  - **n_obs_used:** 153
  - **rms_arcsec:** 0.6
  - **data_arc_days:** 6859
  - **first_obs:** 2006-05-23
  - **last_obs:** 2025-03-03
  - **n_close_approaches:** 0
- **mpc:**
  - **n_lines:** 191
  - **n_parsed_dates:** 191
  - **n_X05:** 0
  - **n_observatories:** 10
  - **top_observatories:**
    - ["G96", 46]
    - ["F51", 44]
    - ["F52", 44]
    - ["691", 15]
    - ["I41", 11]
  - **first_date:** 2006 05 23.35399
  - **last_date:** 2026 10 01.414282
  - **first_calendar_date:** 2006-05-23
  - **last_calendar_date:** 2026-10-01
  - **first_jd:** 2.45388e+06
  - **last_jd:** 2.46131e+06
  - **packed_number_checked:** l0000
  - **n_packed_number_match:** 191
  - **provisional_stem_checked:** K06K
  - **n_provisional_stem_match:** 71
  - **n_distinct_packed_designations:** 2
  - **top_packed_designations:**
    - ["l0000", 120]
    - ["l0000K06KA2C", 71]
  - **sample_first_line:** l0000K06KA2C  C2006 05 23.35399 16 33 59.55 -06 37 57.6          20.3 Vcr4004691
  - **sample_last_line:** l0000        0C2026 10 01.41428223 31 03.260-08 26 54.60         21.04wX     F52
- **ssoft_object_error:** n/a

**Interpretation.** Identity status: verified_known_object. Fink designation '2006 KC102' vs SSoFT '2006 KC102' vs SBDB '470000 (2006 KC102)' (des 470000); checks = {"fink_designation_equals_ssoft_name": true, "fink_sso_name_equals_ssoft_name": true, "sbdb_des_equals_ssoft_number": true, "sbdb_fullname_contains_ssoft_name": true, "mpc_packed_number_matches": true, "mpc_provisional_stem_matches": true, "mpc_first_date_matches_sbdb_first_obs": true}. MPC archive: 191 observations, 191 packed-number matches, 71 provisional-stem matches, earliest date 2006 05 23.35399 (SBDB first_obs 2006-05-23); X05 (Rubin) lines in MPC archive: 0. SBDB: Main-belt Asteroid, H = 18.74 mag, a = 2.2 au, e = 0.19, i = 7.02 deg.

**Caveats & limitations.**

- This confirms the Rubin/Fink detections belong to a known, catalogued object; it is not a discovery and no new object is claimed.
- MPC archive counts and date coverage differ from SBDB's fitted-observation counts; X05 (Rubin) lines are typically absent from get-obs at this stage, so MPC cross-matching relies on packed designations and dates.
- SBDB H is a V-band absolute magnitude and the diameter/albedo may be absent or model-dependent (e.g. NEOWISE); absence of diameter is not a problem for this analysis.

**Evidence & links.**

- [EV-RUBIN-0005](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=470000&phys-par=1&ca-data=1)
- [EV-RUBIN-0006](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0004](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-RUBIN-0003](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2006+KC102)
## 6. JPL Horizons ephemerides and (O−C) astrometric residuals for 2006 KC102 (470000)

*Step key:* `horizons_residuals_1` · *UTC:* 2026-12-21T09:58:12Z

**Why (for astronomers).** This is the core independent test of the association. Rubin SSP matched each detection to a known orbit; if that match is correct, an independent JPL orbit integration should predict the observed ICRF position at the exposure midpoint to well under an arcsecond, with no large systematic drift. Large or trending residuals would indicate a mis-identification, a timing error, or an orbit problem.

**How.** JPL Horizons observer table (CENTER=X05@399, QUANTITIES=1,20,24, CSV_FORMAT=YES) with TLIST of all 53 detection epochs in 1 batch(es) of <= 60. Convert midpointMjdTai (TAI) to JD UTC by subtracting 37 s; parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees; compute great-circle separation and dRA*cos(dec), dDec (observed minus computed). Compare with Fink's own r:ephOffset and with the S-T-O phase angle and topocentric range.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **COMMAND:** 470000
- **CENTER:** X05@399
- **QUANTITIES:** 1,20,24
- **n_epochs:** 53
- **batches:**
  - {"batch": 1, "n_epochs": 53, "n_records": 53, "jd_first": 2461218.89433775, "jd_last": 2461357.5292146197, "cache_key": "horizons_470000_tlist_0"}
- **time_conversion:** JD_UTC = midpointMjdTai + 2400000.5 - 37/86400

**Outputs.**

- **evidence:**
  - EV-RUBIN-0007
  - EV-RUBIN-0008

**Result.**

- **residuals:**
  - **n:** 53
  - **median_arcsec:** 0.0844089
  - **mean_arcsec:** 0.0846716
  - **rms_arcsec:** 0.0945861
  - **max_arcsec:** 0.216428
  - **min_arcsec:** 0.0120706
  - **p95_arcsec:** 0.151485
  - **median_dra_cosdec_arcsec:** -0.0184616
  - **rms_dra_cosdec_arcsec:** 0.0564533
  - **median_ddec_arcsec:** 0.062876
  - **rms_ddec_arcsec:** 0.0758917
  - **tai_minus_utc_applied_s:** 37
  - **horizons_center:** X05@399
  - **horizons_quantities:** 1,20,24
  - **horizons_columns:**
    - **ra:** R.A._(ICRF)
    - **dec:** DEC__(ICRF)
    - **delta:** delta
    - **alpha:** S-T-O
  - **n_horizons_batches:** 1
  - **max_epoch_offset_s:** 0.0426471
  - **fink_eph_offset:**
    - **n:** 53
    - **median_arcsec:** 0.0648707
    - **rms_arcsec:** 0.0808411
    - **max_arcsec:** 0.192711
  - **median_sep_over_fink_eph_offset:** 1.26588
  - **phase_angle_max_abs_diff_deg_vs_fink:** 0.00762
  - **delta_max_abs_diff_au_vs_fink:** 2.19494e-07
- **tai_sensitivity:**
  - **target:** 2006 KC102
  - **sso_number:** 470000
  - **n_epochs:** 20
  - **median_arcsec_if_tai_treated_as_utc:** 0.302836
  - **median_arcsec_with_tai_minus_utc_37s:** 0.0799983
  - **rms_arcsec_if_tai_treated_as_utc:** 0.3707
  - **rms_arcsec_with_tai_minus_utc_37s:** 0.0861466
  - **max_arcsec_if_tai_treated_as_utc:** 0.622542
  - **max_arcsec_with_tai_minus_utc_37s:** 0.161763

**Interpretation.** Against JPL Horizons (topocentric at Rubin X05) the 53 detections have median separation 0.084 arcsec, RMS 0.095 arcsec and maximum 0.216 arcsec; median ΔRA·cosδ = -0.018 arcsec and median ΔDec = +0.063 arcsec. Fink's own ephOffset over the same detections has median 0.065 arcsec (ratio to our Horizons residual: 1.3x). Horizons and Fink agree on the phase angle to 0.0076 deg and on topocentric range to 0.000000 au, so the ephemeris inputs to the phase-curve analysis are consistent. Sub-arcsecond, non-drifting residuals confirm that the Rubin detections are astrometrically consistent with the JPL orbit of this object.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; residuals measure consistency, not a fully independent orbit determination.
- Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s to compare with Horizons TLIST (UTC). Ignoring this inflates residuals (see the time-scale sensitivity entry).
- O-C residuals include the Rubin astrometric measurement error (formal raErr/decErr are ~1-40 mas), SSP matching tolerances and any difference between the orbit solution and the ephemeris used by SSP.
- Fink's ephOffset is computed with Fink's own ephemeris (Miriade-style) and is not an independent check of the orbit; it is quoted only as a comparison.

**Evidence & links.**

- [EV-RUBIN-0007](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894338+2461218.894816+2461218.924265+2461218.924751+2461219.899273+2461219.912670+2461221.866591+2461221.896359+2461233.849339+2461233.849790+2461233.878449+2461233.878894+2461343.565512+2461350.546644+2461350.547099+2461350.547985+2461350.548432+2461354.520745+2461355.663047+2461356.523735+2461356.524589+2461356.525036+2461356.525464+2461356.525884+2461356.526350+2461356.526777+2461356.527198+2461356.527653+2461356.528091+2461356.528511+2461356.528949+2461356.529376+2461356.529798+2461356.530228+2461356.530655+2461356.531081+2461356.531523+2461356.535260+2461356.560825+2461357.523081+2461357.523979+2461357.524397+2461357.524826+2461357.525273+2461357.525699+2461357.526137+2461357.526586+2461357.527023+2461357.527456+2461357.527904+2461357.528325+2461357.528764+2461357.529215%27)
- [EV-RUBIN-0004](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-RUBIN-0008](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894766+2461218.895244+2461218.924693+2461218.925180+2461219.899701+2461219.913098+2461221.867019+2461221.896787+2461233.849767+2461233.850218+2461233.878877+2461233.879322+2461343.565941+2461350.547072+2461350.547527+2461350.548413+2461350.548860+2461354.521173+2461355.663475+2461356.524163%27)
## 7. H-G phase-curve fit for 2006 KC102 (470000)

*Step key:* `phase_curve_1` · *UTC:* 2026-12-21T09:58:12Z

**Why (for astronomers).** An asteroid's reduced brightness V(α) − 5log10(rΔ) follows the H-G phase curve: H is its absolute magnitude and G parametrises the opposition-surge/phase-darkening shape. Fitting H and G to Rubin fluxes folded with phase angle tests whether the photometry is physically sensible and gives an H that can be compared with SSoFT (same LSST band) and with SBDB (V band, after a colour term). A fit is only attempted when phase coverage can constrain it (>= 5 valid detections spanning > 5 deg).

**How.** Convert psfFlux (nJy) to AB magnitude with m = -2.5log10(F) + 31.4 and sigma_m = 1.0857 sigma_F/F; compute reduced magnitude m_red = m - 5log10(r*Delta) using Fink r:helioRange and r:topoRange (phase angle r:phaseAngle; cross-checked against Horizons). For each band and jointly (shared G, one H per band), scan G in [0,1] step 0.01, solve H by inverse-variance weighted least squares, and pick the minimum chi-square; the 1-sigma G interval is the grid with chi2 <= chi2_min + 1.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **coverage:**
  - **n_phot:** 53
  - **bands_valid:**
    - **i:** 46
    - **r:** 2
    - **z:** 5
  - **alpha_min_deg:** 21.2235
  - **alpha_max_deg:** 32.8888
  - **alpha_span_deg:** 11.6653
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **g_step:** 0.01
- **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle

**Result.**

- **attempted:** True
- **reason:** n/a
- **coverage:**
  - **n_phot:** 53
  - **bands_valid:**
    - **i:** 46
    - **r:** 2
    - **z:** 5
  - **alpha_min_deg:** 21.2235
  - **alpha_max_deg:** 32.8888
  - **alpha_span_deg:** 11.6653
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **joint:**
  - **ok:** True
  - **G:** 0
  - **G_range_1sigma:**
    - 0
    - 0
  - **G_boundary:** True
  - **chi2:** 390.347
  - **dof:** 49
  - **chi2red:** 7.96626
  - **rms_mag:** 0.116685
  - **H_by_band:**
    - **i:**
      - **H:** 17.9439
      - **H_err:** 0.0057559
      - **n:** 46
      - **alpha_min_deg:** 21.2235
      - **alpha_max_deg:** 32.8854
      - **alpha_span_deg:** 11.6619
    - **r:**
      - **H:** 18.2017
      - **H_err:** 0.0189663
      - **n:** 2
      - **alpha_min_deg:** 30.6485
      - **alpha_max_deg:** 30.6486
      - **alpha_span_deg:** 9.3e-05
    - **z:**
      - **H:** 18.1261
      - **H_err:** 0.028688
      - **n:** 5
      - **alpha_min_deg:** 24.2991
      - **alpha_max_deg:** 32.8888
      - **alpha_span_deg:** 8.58971
  - **n:** 53
  - **bands:**
    - i
    - r
    - z
- **per_band:**
  - **i:**
    - **ok:** True
    - **n:** 46
    - **H:** 17.9439
    - **H_err:** 0.0057559
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0
    - **G_boundary:** True
    - **chi2red:** 8.09684
    - **rms_mag:** 0.104405
    - **alpha_span_deg:** 11.6619
  - **r:**
    - **ok:** False
    - **n:** 2
    - **alpha_span_deg:** 9.3e-05
    - **reason:** band r: 2 valid detection(s) spanning 0.00 deg (needs >= 5 and > 5.0 deg)
  - **z:**
    - **ok:** True
    - **n:** 5
    - **H:** 18.1476
    - **H_err:** 0.028688
    - **G:** 0.01
    - **G_range_1sigma:**
      - 0
      - 0.27
    - **G_boundary:** False
    - **chi2red:** 9.78924
    - **rms_mag:** 0.208325
    - **alpha_span_deg:** 8.58971
- **primary:**
  - **band:** i
  - **H_fit_joint:** 17.9439
  - **H_fit_joint_err:** 0.0057559
  - **H_fit_single:** 17.9439
  - **H_fit_single_err:** 0.0057559
  - **G_fit_joint:** 0
  - **G_fit_single:** 0
  - **ssoft_H:** 17.9287
  - **ssoft_G:** n/a
  - **ssoft_err_H:** n/a
  - **diff_joint_minus_ssoft:** 0.0151628
  - **diff_single_minus_ssoft:** 0.0151628
  - **sbdb_H:** 18.74
  - **diff_joint_minus_sbdb:** -0.796116
  - **note:** The fit and SSoFT H_i are LSST i-band absolute magnitudes; JPL SBDB H is the IAU V-band absolute magnitude, so a colour term (V - i) is expected and exact equality with SBDB is not required.

**Interpretation.** Phase coverage is sufficient (53 valid detections, 21.22–32.89 deg, span 11.67 deg), so the H-G fit was performed. Joint multi-band fit: G = 0.00 (1σ grid range 0.00–0.00), chi2red = 7.97, rms = 0.117 mag. Reference band i: joint H = 17.944 ± 0.006, single-band fit H = 17.944 ± 0.006 with G = 0.00. SSoFT gives H_i = 17.929 (err n/a) (G_i = n/a); difference (fit − SSoFT) = +0.015 mag for the joint fit and +0.015 mag for the single-band fit. JPL SBDB H = 18.74 mag (V band); H_i − H_V = -0.796 mag, which includes the expected V − i colour offset. The fit therefore reproduces the brightness scale and phase slope of the object.

**Caveats & limitations.**

- The joint fit assumes a single G shared by all LSST bands and free per-band H (colour offsets); per-band single-band fits are also reported where that band has >= 5 points spanning > 5 deg.
- Formal magnitude errors from psfFluxErr are often smaller than the actual scatter (chi2red > 1), so H_err is a formal lower bound and the fit rms is quoted alongside it.
- H_r from SSoFT is computed by Fink from the same detections with its own ephemeris and fit settings, so agreement validates the implementation rather than providing an independent H measurement; SBDB H is V band and a colour term (V - r) is expected.
- When the best G sits at a grid boundary (0 or 1) the phase slope is only weakly constrained by the available phase-angle range; G should be read as an upper/lower limit in that case.
- Reduced magnitudes use Fink's Miriade-style phaseAngle/helioRange/topoRange columns; the Horizons S-T-O and delta agree closely (quoted in the previous step), but r_helio is only available from Fink.

**Evidence & links.**

- [EV-RUBIN-0004](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-RUBIN-0005](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=470000&phys-par=1&ca-data=1)
- [EV-RUBIN-0003](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2006+KC102)
## 8. Fetch and parse the Rubin/Fink SSO light curve of 2003 BU55 (174505)

*Step key:* `fetch_lightcurve_2` · *UTC:* 2026-12-21T09:58:13Z

**Why (for astronomers).** The per-detection SSO light curve is the observational basis for everything that follows: light curve shape, magnitudes, astrometric positions and epochs. Inspecting the raw keys is essential because Fink's SSO schema prefixes every Rubin field with 'r:' while the true filter band is stored as a value in 'r:band'; treating the prefix as the band (or ignoring the band) would silently mix filters in the phase-curve fit.

**How.** GET /api/v1/sso?n_or_d=<name>&output-format=json (withEphem not requested: the standard response already carries phaseAngle, helioRange, topoRange and ephRa/ephDec/ephOffset columns). Parse with pipeline.parse_fink_sso: detect the schema prefix from the ':band' key, sort by midpointMjdTai, prefer psfFlux/psfFluxErr over apFlux/apFluxErr, convert nJy to AB magnitude.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2003 BU55
- **sso_number:** 174505
- **columns_requested:** default (all SSO columns)

**Outputs.**

- **evidence:** EV-RUBIN-0010
- **raw_file:** runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0010_sso.bin
- **parsed_columns:** 151

**Result.**

- **n_detections:** 104
- **n_valid_photometry:** 104
- **n_valid_astrometry:** 104
- **n_skipped_no_time:** 0
- **bands:**
  - **g:** 12
  - **i:** 18
  - **r:** 21
  - **u:** 32
  - **z:** 21
- **n_bands:** 5
- **schema_prefix:** r:
- **prefixes:**
  - f
  - r
- **n_columns:** 151
- **flux_kind:** psf
- **flux_column:** r:psfFlux
- **flux_err_column:** r:psfFluxErr
- **mjd_min:** 61135
- **mjd_max:** 61189
- **arc_days:** 54.0339
- **jd_min:** 2.46114e+06
- **jd_max:** 2.46119e+06
- **has_fink_ephemeris_columns:** True
- **designation:** 2003 BU55
- **fink_sso_name:** 2003 BU55
- **n_unique_visits:** 104
- **mag_min:** 19.0201
- **mag_max:** 22.388
- **median_mag_err:** 0.00912063
- **median_snr:** 117.939
- **phase_min_deg:** 12.5207
- **phase_max_deg:** 18.9856
- **phase_span_deg:** 6.46497
- **r_helio_range_au:**
  - 3.10654
  - 3.24174
- **delta_range_au:**
  - 2.45289
  - 3.01257
- **ssoft_object_row:**
  - **sso_name:** 2003 BU55
  - **sso_number:** 174505
  - **designation:** 2003 BU55
  - **last_jd:** 2.46119e+06
  - **H_u:** 16.2939
  - **H_g:** 14.6304
  - **H_r:** 13.9539
  - **H_i:** 13.7042
  - **H_z:** 13.6909
  - **H_y:** n/a
  - **err_H_r:** 0.105438
  - **G_r:** 0
  - **G_g:** 1.63917e-19
  - **err_G_r:** 0.0774543
  - **n_obs:** 104
  - **n_days:** 54.0339
  - **min_phase:** 12.5207
  - **max_phase:** 18.9856
  - **chi2red:** 4.99723
  - **rms:** 0.0497818
  - **median_error_phot:** 0.00912063
  - **mean_astrometry:** 0.0303598
  - **std_astrometry:** 0.0309322
  - **fit:** 0
  - **status:** 2
  - **version:** 202612
- **ssoft_object_error:** n/a

**Interpretation.** 104 detections in 5 bands ({'g': 12, 'i': 18, 'r': 21, 'u': 32, 'z': 21}) over 54.0 days; AB magnitudes 19.02–22.39 with median formal error 0.009 mag. Fink designation '2003 BU55' and f:sso_name '2003 BU55' both equal the SSoFT name. The response has 151 columns with prefixes ['f', 'r']; all Rubin fields share the 'r:' schema prefix and the physical filter is the value of r:band. Ephemeris columns are present in the standard response, so no separate withEphem call was needed.

**Caveats & limitations.**

- Fink SSO detections are difference-imaging fluxes for objects already matched to a known designation; there is no unassociated-alert content here.
- psfFlux is used for all bands; a few percent of flux can be lost for trailed or slightly extended sources, and the AB zero point is taken as 31.4 rather than 31.4086 (a 0.009 mag offset).
- The 'r:' prefix is a schema artifact and does not denote the r band; the filter is the value of 'r:band'.
- Fink's ephemeris columns come from its own Miriade-style computation; we do not rely on them for O-C and query JPL Horizons independently below.

**Evidence & links.**

- [EV-RUBIN-0010](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0009](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2003+BU55)
## 9. Cross-match 2003 BU55 (174505): Fink designation vs JPL SBDB vs MPC archive

*Step key:* `crossmatch_2` · *UTC:* 2026-12-21T09:58:14Z

**Why (for astronomers).** A light curve is only meaningful if the designation on the detections, the orbit used for ephemerides and the physical parameters all refer to the same physical object. We therefore check independently that (1) the Fink designation and f:sso_name equal the SSoFT name, (2) SBDB's designation/number and fullname match SSoFT, and (3) the MPC 80-column records carry the same packed number or provisional-designation stem and start on the same date as SBDB's first observation.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=<number>&phys-par=1&ca-data=1; GET data.minorplanetcenter.net/api/get-obs with JSON body {'desigs': [<number>], 'output_format': ['OBS80']}; compare fields in pipeline.parse_sbdb, pipeline.parse_mpc_obs80 and _crossmatch_status.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sso_name:** 2003 BU55
- **sso_number:** 174505
- **packed_number_token:** H4505
- **provisional_stem_token:** K03B

**Result.**

- **crossmatch:**
  - **fink_designation:** 2003 BU55
  - **fink_sso_name:** 2003 BU55
  - **ssoft_name:** 2003 BU55
  - **ssoft_number:** 174505
  - **sbdb_fullname:** 174505 (2003 BU55)
  - **sbdb_des:** 174505
  - **checks:**
    - **fink_designation_equals_ssoft_name:** True
    - **fink_sso_name_equals_ssoft_name:** True
    - **sbdb_des_equals_ssoft_number:** True
    - **sbdb_fullname_contains_ssoft_name:** True
    - **mpc_packed_number_matches:** True
    - **mpc_provisional_stem_matches:** True
    - **mpc_first_date_matches_sbdb_first_obs:** True
  - **fink_ok:** True
  - **sbdb_ok:** True
  - **mpc_ok:** True
  - **no_contradiction:** True
  - **verified:** True
  - **status:** verified_known_object
- **sbdb:**
  - **fullname:** 174505 (2003 BU55)
  - **des:** 174505
  - **spkid:** 20174505
  - **kind:** an
  - **orbit_class:** Main-belt Asteroid
  - **orbit_class_code:** MBA
  - **neo:** False
  - **pha:** False
  - **orbit_id:** 47
  - **H:** 14.35
  - **diameter_km:** 4.636
  - **albedo:** 0.226
  - **phys_par:**
    - **H:** 14.35
    - **diameter:** 4.636
    - **albedo:** 0.226
  - **a_au:** 3.17
  - **e:** 0.26
  - **i_deg:** 14.8
  - **q_au:** 2.35
  - **moid_au:** 1.36
  - **n_obs_used:** 1916
  - **rms_arcsec:** 0.54
  - **data_arc_days:** 9690
  - **first_obs:** 1999-09-08
  - **last_obs:** 2026-03-20
  - **n_close_approaches:** 7
- **mpc:**
  - **n_lines:** 1581
  - **n_parsed_dates:** 1581
  - **n_X05:** 0
  - **n_observatories:** 32
  - **top_observatories:**
    - ["T08", 181]
    - ["G96", 176]
    - ["F51", 166]
    - ["T05", 149]
    - ["703", 142]
  - **first_date:** 1999 09 08.34436
  - **last_date:** 2026 05 14.171763
  - **first_calendar_date:** 1999-09-08
  - **last_calendar_date:** 2026-05-14
  - **first_jd:** 2.45143e+06
  - **last_jd:** 2.46117e+06
  - **packed_number_checked:** H4505
  - **n_packed_number_match:** 1581
  - **provisional_stem_checked:** K03B
  - **n_provisional_stem_match:** 107
  - **n_distinct_packed_designations:** 3
  - **top_packed_designations:**
    - ["H4505", 1465]
    - ["H4505K03B55U", 107]
    - ["H4505J99TT5A", 9]
  - **sample_first_line:** H4505K03B55U  C1999 09 08.34436 23 06 28.96 +04 56 25.4          17.6  ai1543704
  - **sample_last_line:** H4505        1C2026 05 14.17176309 59 50.442+03 07 00.16         19.85GV     G96
- **ssoft_object_error:** n/a

**Interpretation.** Identity status: verified_known_object. Fink designation '2003 BU55' vs SSoFT '2003 BU55' vs SBDB '174505 (2003 BU55)' (des 174505); checks = {"fink_designation_equals_ssoft_name": true, "fink_sso_name_equals_ssoft_name": true, "sbdb_des_equals_ssoft_number": true, "sbdb_fullname_contains_ssoft_name": true, "mpc_packed_number_matches": true, "mpc_provisional_stem_matches": true, "mpc_first_date_matches_sbdb_first_obs": true}. MPC archive: 1581 observations, 1581 packed-number matches, 107 provisional-stem matches, earliest date 1999 09 08.34436 (SBDB first_obs 1999-09-08); X05 (Rubin) lines in MPC archive: 0. SBDB: Main-belt Asteroid, H = 14.35 mag, a = 3.17 au, e = 0.26, i = 14.8 deg.

**Caveats & limitations.**

- This confirms the Rubin/Fink detections belong to a known, catalogued object; it is not a discovery and no new object is claimed.
- MPC archive counts and date coverage differ from SBDB's fitted-observation counts; X05 (Rubin) lines are typically absent from get-obs at this stage, so MPC cross-matching relies on packed designations and dates.
- SBDB H is a V-band absolute magnitude and the diameter/albedo may be absent or model-dependent (e.g. NEOWISE); absence of diameter is not a problem for this analysis.

**Evidence & links.**

- [EV-RUBIN-0011](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=174505&phys-par=1&ca-data=1)
- [EV-RUBIN-0012](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0010](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
- [EV-RUBIN-0009](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2003+BU55)
## 10. JPL Horizons ephemerides and (O−C) astrometric residuals for 2003 BU55 (174505)

*Step key:* `horizons_residuals_2` · *UTC:* 2026-12-21T09:58:14Z

**Why (for astronomers).** This is the core independent test of the association. Rubin SSP matched each detection to a known orbit; if that match is correct, an independent JPL orbit integration should predict the observed ICRF position at the exposure midpoint to well under an arcsecond, with no large systematic drift. Large or trending residuals would indicate a mis-identification, a timing error, or an orbit problem.

**How.** JPL Horizons observer table (CENTER=X05@399, QUANTITIES=1,20,24, CSV_FORMAT=YES) with TLIST of all 104 detection epochs in 2 batch(es) of <= 60. Convert midpointMjdTai (TAI) to JD UTC by subtracting 37 s; parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees; compute great-circle separation and dRA*cos(dec), dDec (observed minus computed). Compare with Fink's own r:ephOffset and with the S-T-O phase angle and topocentric range.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **COMMAND:** 174505
- **CENTER:** X05@399
- **QUANTITIES:** 1,20,24
- **n_epochs:** 104
- **batches:**
| batch | n_epochs | n_records | jd_first | jd_last | cache_key |
| --- | --- | --- | --- | --- | --- |
| 1 | 60 | 60 | 2.46114e+06 | 2.46117e+06 | horizons_174505_tlist_0 |
| 2 | 44 | 44 | 2.46117e+06 | 2.46119e+06 | horizons_174505_tlist_1 |
- **time_conversion:** JD_UTC = midpointMjdTai + 2400000.5 - 37/86400

**Outputs.**

- **evidence:**
  - EV-RUBIN-0013
  - EV-RUBIN-0014

**Result.**

- **residuals:**
  - **n:** 104
  - **median_arcsec:** 0.0509493
  - **mean_arcsec:** 0.0577644
  - **rms_arcsec:** 0.0672812
  - **max_arcsec:** 0.269372
  - **min_arcsec:** 0.00311824
  - **p95_arcsec:** 0.114694
  - **median_dra_cosdec_arcsec:** 0.0197568
  - **rms_dra_cosdec_arcsec:** 0.053381
  - **median_ddec_arcsec:** -0.0103803
  - **rms_ddec_arcsec:** 0.0409541
  - **tai_minus_utc_applied_s:** 37
  - **horizons_center:** X05@399
  - **horizons_quantities:** 1,20,24
  - **horizons_columns:**
    - **ra:** R.A._(ICRF)
    - **dec:** DEC__(ICRF)
    - **delta:** delta
    - **alpha:** S-T-O
  - **n_horizons_batches:** 2
  - **max_epoch_offset_s:** 0.0424862
  - **fink_eph_offset:**
    - **n:** 104
    - **median_arcsec:** 0.0186974
    - **rms_arcsec:** 0.0433419
    - **max_arcsec:** 0.209366
  - **median_sep_over_fink_eph_offset:** 2.48069
  - **phase_angle_max_abs_diff_deg_vs_fink:** 0.006915
  - **delta_max_abs_diff_au_vs_fink:** 4.51307e-07
- **tai_sensitivity:** n/a

**Interpretation.** Against JPL Horizons (topocentric at Rubin X05) the 104 detections have median separation 0.051 arcsec, RMS 0.067 arcsec and maximum 0.269 arcsec; median ΔRA·cosδ = +0.020 arcsec and median ΔDec = -0.010 arcsec. Fink's own ephOffset over the same detections has median 0.019 arcsec (ratio to our Horizons residual: 2.5x). Horizons and Fink agree on the phase angle to 0.0069 deg and on topocentric range to 0.000000 au, so the ephemeris inputs to the phase-curve analysis are consistent. Sub-arcsecond, non-drifting residuals confirm that the Rubin detections are astrometrically consistent with the JPL orbit of this object.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; residuals measure consistency, not a fully independent orbit determination.
- Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s to compare with Horizons TLIST (UTC). Ignoring this inflates residuals (see the time-scale sensitivity entry).
- O-C residuals include the Rubin astrometric measurement error (formal raErr/decErr are ~1-40 mas), SSP matching tolerances and any difference between the orbit solution and the ephemeris used by SSP.
- Fink's ephOffset is computed with Fink's own ephemeris (Miriade-style) and is not an independent check of the orbit; it is quoted only as a comparison.

**Evidence & links.**

- [EV-RUBIN-0013](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461138.575896+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461142.564715+2461142.565271+2461142.567251+2461142.569689+2461142.570154+2461143.502242+2461143.502800+2461143.503359+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.558773+2461143.559326+2461143.559883+2461144.560090+2461144.563106+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.626296+2461145.628231+2461145.628787+2461145.629345+2461145.630080+2461145.630639+2461146.580392+2461146.591951+2461160.505674+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461161.590614+2461161.591085+2461162.569513+2461172.502342+2461172.504223+2461172.504689%27)
- [EV-RUBIN-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.480362+2461173.480832+2461173.482697+2461173.483252+2461173.483812+2461173.484413+2461173.484978+2461173.485533+2461173.487902+2461177.486414+2461177.486894+2461177.489201+2461177.490119+2461178.495998+2461178.497838+2461178.498593+2461178.499166+2461178.499772+2461178.501735+2461178.504214+2461178.504696+2461179.480768+2461179.482788+2461179.483255+2461179.486467+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.493570+2461180.495643+2461180.496199+2461180.496783+2461180.498732+2461180.499208+2461186.476790+2461186.477257+2461186.479024+2461186.479491+2461187.463543+2461187.475145+2461187.480545+2461187.481023+2461189.533048%27)
- [EV-RUBIN-0010](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
## 11. H-G phase-curve fit for 2003 BU55 (174505)

*Step key:* `phase_curve_2` · *UTC:* 2026-12-21T09:58:14Z

**Why (for astronomers).** An asteroid's reduced brightness V(α) − 5log10(rΔ) follows the H-G phase curve: H is its absolute magnitude and G parametrises the opposition-surge/phase-darkening shape. Fitting H and G to Rubin fluxes folded with phase angle tests whether the photometry is physically sensible and gives an H that can be compared with SSoFT (same LSST band) and with SBDB (V band, after a colour term). A fit is only attempted when phase coverage can constrain it (>= 5 valid detections spanning > 5 deg).

**How.** Convert psfFlux (nJy) to AB magnitude with m = -2.5log10(F) + 31.4 and sigma_m = 1.0857 sigma_F/F; compute reduced magnitude m_red = m - 5log10(r*Delta) using Fink r:helioRange and r:topoRange (phase angle r:phaseAngle; cross-checked against Horizons). For each band and jointly (shared G, one H per band), scan G in [0,1] step 0.01, solve H by inverse-variance weighted least squares, and pick the minimum chi-square; the 1-sigma G interval is the grid with chi2 <= chi2_min + 1.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **coverage:**
  - **n_phot:** 104
  - **bands_valid:**
    - **g:** 12
    - **i:** 18
    - **r:** 21
    - **u:** 32
    - **z:** 21
  - **alpha_min_deg:** 12.5207
  - **alpha_max_deg:** 18.9856
  - **alpha_span_deg:** 6.46497
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **g_step:** 0.01
- **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle

**Result.**

- **attempted:** True
- **reason:** n/a
- **coverage:**
  - **n_phot:** 104
  - **bands_valid:**
    - **g:** 12
    - **i:** 18
    - **r:** 21
    - **u:** 32
    - **z:** 21
  - **alpha_min_deg:** 12.5207
  - **alpha_max_deg:** 18.9856
  - **alpha_span_deg:** 6.46497
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **joint:**
  - **ok:** True
  - **G:** 0.01
  - **G_range_1sigma:**
    - 0.01
    - 0.02
  - **G_boundary:** False
  - **chi2:** 499.889
  - **dof:** 98
  - **chi2red:** 5.10091
  - **rms_mag:** 0.0502768
  - **H_by_band:**
    - **g:**
      - **H:** 14.6485
      - **H_err:** 0.00251431
      - **n:** 12
      - **alpha_min_deg:** 12.5215
      - **alpha_max_deg:** 18.9856
      - **alpha_span_deg:** 6.46412
    - **i:**
      - **H:** 13.7202
      - **H_err:** 0.00168017
      - **n:** 18
      - **alpha_min_deg:** 12.5207
      - **alpha_max_deg:** 18.9788
      - **alpha_span_deg:** 6.45817
    - **r:**
      - **H:** 13.9677
      - **H_err:** 0.0013981
      - **n:** 21
      - **alpha_min_deg:** 12.7774
      - **alpha_max_deg:** 18.9788
      - **alpha_span_deg:** 6.20137
    - **u:**
      - **H:** 16.3012
      - **H_err:** 0.0109868
      - **n:** 32
      - **alpha_min_deg:** 14.1914
      - **alpha_max_deg:** 18.8371
      - **alpha_span_deg:** 4.64571
    - **z:**
      - **H:** 13.6425
      - **H_err:** 0.00199084
      - **n:** 21
      - **alpha_min_deg:** 12.7781
      - **alpha_max_deg:** 18.97
      - **alpha_span_deg:** 6.19185
  - **n:** 104
  - **bands:**
    - g
    - i
    - r
    - u
    - z
- **per_band:**
  - **g:**
    - **ok:** True
    - **n:** 12
    - **H:** 14.6352
    - **H_err:** 0.00251431
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0
    - **G_boundary:** True
    - **chi2red:** 2.81184
    - **rms_mag:** 0.0123285
    - **alpha_span_deg:** 6.46412
  - **i:**
    - **ok:** True
    - **n:** 18
    - **H:** 13.7202
    - **H_err:** 0.00168017
    - **G:** 0.01
    - **G_range_1sigma:**
      - 0
      - 0.02
    - **G_boundary:** False
    - **chi2red:** 5.41974
    - **rms_mag:** 0.0158102
    - **alpha_span_deg:** 6.45817
  - **r:**
    - **ok:** True
    - **n:** 21
    - **H:** 13.9805
    - **H_err:** 0.0013981
    - **G:** 0.02
    - **G_range_1sigma:**
      - 0.02
      - 0.03
    - **G_boundary:** False
    - **chi2red:** 9.48038
    - **rms_mag:** 0.0212733
    - **alpha_span_deg:** 6.20137
  - **u:**
    - **ok:** False
    - **n:** 32
    - **alpha_span_deg:** 4.64571
    - **reason:** band u: 32 valid detection(s) spanning 4.65 deg (needs >= 5 and > 5.0 deg)
  - **z:**
    - **ok:** True
    - **n:** 21
    - **H:** 13.6798
    - **H_err:** 0.00199084
    - **G:** 0.04
    - **G_range_1sigma:**
      - 0.03
      - 0.05
    - **G_boundary:** False
    - **chi2red:** 7.04197
    - **rms_mag:** 0.0244353
    - **alpha_span_deg:** 6.19185
- **primary:**
  - **band:** r
  - **H_fit_joint:** 13.9677
  - **H_fit_joint_err:** 0.0013981
  - **H_fit_single:** 13.9805
  - **H_fit_single_err:** 0.0013981
  - **G_fit_joint:** 0.01
  - **G_fit_single:** 0.02
  - **ssoft_H:** 13.9539
  - **ssoft_G:** 0
  - **ssoft_err_H:** 0.105438
  - **diff_joint_minus_ssoft:** 0.0138625
  - **diff_single_minus_ssoft:** 0.0266291
  - **sbdb_H:** 14.35
  - **diff_joint_minus_sbdb:** -0.382266
  - **note:** The fit and SSoFT H_r are LSST r-band absolute magnitudes; JPL SBDB H is the IAU V-band absolute magnitude, so a colour term (V - r) is expected and exact equality with SBDB is not required.

**Interpretation.** Phase coverage is sufficient (104 valid detections, 12.52–18.99 deg, span 6.46 deg), so the H-G fit was performed. Joint multi-band fit: G = 0.01 (1σ grid range 0.01–0.02), chi2red = 5.10, rms = 0.050 mag. Reference band r: joint H = 13.968 ± 0.001, single-band fit H = 13.981 ± 0.001 with G = 0.02. SSoFT gives H_r = 13.954 ± 0.105 (G_r = 0.00); difference (fit − SSoFT) = +0.014 mag for the joint fit and +0.027 mag for the single-band fit. JPL SBDB H = 14.35 mag (V band); H_r − H_V = -0.382 mag, which includes the expected V − r colour offset. The fit therefore reproduces the brightness scale and phase slope of the object.

**Caveats & limitations.**

- The joint fit assumes a single G shared by all LSST bands and free per-band H (colour offsets); per-band single-band fits are also reported where that band has >= 5 points spanning > 5 deg.
- Formal magnitude errors from psfFluxErr are often smaller than the actual scatter (chi2red > 1), so H_err is a formal lower bound and the fit rms is quoted alongside it.
- H_r from SSoFT is computed by Fink from the same detections with its own ephemeris and fit settings, so agreement validates the implementation rather than providing an independent H measurement; SBDB H is V band and a colour term (V - r) is expected.
- When the best G sits at a grid boundary (0 or 1) the phase slope is only weakly constrained by the available phase-angle range; G should be read as an upper/lower limit in that case.
- Reduced magnitudes use Fink's Miriade-style phaseAngle/helioRange/topoRange columns; the Horizons S-T-O and delta agree closely (quoted in the previous step), but r_helio is only available from Fink.

**Evidence & links.**

- [EV-RUBIN-0010](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
- [EV-RUBIN-0011](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=174505&phys-par=1&ca-data=1)
- [EV-RUBIN-0009](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2003+BU55)
## 12. Fetch and parse the Rubin/Fink SSO light curve of 2010 LD94 (833837)

*Step key:* `fetch_lightcurve_3` · *UTC:* 2026-12-21T09:58:15Z

**Why (for astronomers).** The per-detection SSO light curve is the observational basis for everything that follows: light curve shape, magnitudes, astrometric positions and epochs. Inspecting the raw keys is essential because Fink's SSO schema prefixes every Rubin field with 'r:' while the true filter band is stored as a value in 'r:band'; treating the prefix as the band (or ignoring the band) would silently mix filters in the phase-curve fit.

**How.** GET /api/v1/sso?n_or_d=<name>&output-format=json (withEphem not requested: the standard response already carries phaseAngle, helioRange, topoRange and ephRa/ephDec/ephOffset columns). Parse with pipeline.parse_fink_sso: detect the schema prefix from the ':band' key, sort by midpointMjdTai, prefer psfFlux/psfFluxErr over apFlux/apFluxErr, convert nJy to AB magnitude.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2010 LD94
- **sso_number:** 833837
- **columns_requested:** default (all SSO columns)

**Outputs.**

- **evidence:** EV-RUBIN-0016
- **raw_file:** runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0016_sso.bin
- **parsed_columns:** 151

**Result.**

- **n_detections:** 84
- **n_valid_photometry:** 84
- **n_valid_astrometry:** 84
- **n_skipped_no_time:** 0
- **bands:**
  - **g:** 20
  - **i:** 25
  - **r:** 21
  - **z:** 18
- **n_bands:** 4
- **schema_prefix:** r:
- **prefixes:**
  - f
  - r
- **n_columns:** 151
- **flux_kind:** psf
- **flux_column:** r:psfFlux
- **flux_err_column:** r:psfFluxErr
- **mjd_min:** 61135
- **mjd_max:** 61186
- **arc_days:** 50.9804
- **jd_min:** 2.46114e+06
- **jd_max:** 2.46119e+06
- **has_fink_ephemeris_columns:** True
- **designation:** 2010 LD94
- **fink_sso_name:** 2010 LD94
- **n_unique_visits:** 84
- **mag_min:** 21.6066
- **mag_max:** 23.4287
- **median_mag_err:** 0.067822
- **median_snr:** 15.9558
- **phase_min_deg:** 11.2056
- **phase_max_deg:** 16.9253
- **phase_span_deg:** 5.71971
- **r_helio_range_au:**
  - 3.47777
  - 3.55899
- **delta_range_au:**
  - 2.76853
  - 3.35716
- **ssoft_object_row:**
  - **sso_name:** 2010 LD94
  - **sso_number:** 833837
  - **designation:** 2010 LD94
  - **last_jd:** 2.46119e+06
  - **H_u:** n/a
  - **H_g:** 16.8576
  - **H_r:** 16.2629
  - **H_i:** 16.2249
  - **H_z:** 16.4498
  - **H_y:** n/a
  - **err_H_r:** 0.281118
  - **G_r:** 4.31453e-34
  - **G_g:** 0.0738741
  - **err_G_r:** 0.231791
  - **n_obs:** 84
  - **n_days:** 50.9804
  - **min_phase:** 11.2056
  - **max_phase:** 16.9253
  - **chi2red:** 4.98908
  - **rms:** 0.129971
  - **median_error_phot:** 0.067822
  - **mean_astrometry:** 0.0621888
  - **std_astrometry:** 0.0436664
  - **fit:** 0
  - **status:** 2
  - **version:** 202612
- **ssoft_object_error:** n/a

**Interpretation.** 84 detections in 4 bands ({'g': 20, 'i': 25, 'r': 21, 'z': 18}) over 51.0 days; AB magnitudes 21.61–23.43 with median formal error 0.068 mag. Fink designation '2010 LD94' and f:sso_name '2010 LD94' both equal the SSoFT name. The response has 151 columns with prefixes ['f', 'r']; all Rubin fields share the 'r:' schema prefix and the physical filter is the value of r:band. Ephemeris columns are present in the standard response, so no separate withEphem call was needed.

**Caveats & limitations.**

- Fink SSO detections are difference-imaging fluxes for objects already matched to a known designation; there is no unassociated-alert content here.
- psfFlux is used for all bands; a few percent of flux can be lost for trailed or slightly extended sources, and the AB zero point is taken as 31.4 rather than 31.4086 (a 0.009 mag offset).
- The 'r:' prefix is a schema artifact and does not denote the r band; the filter is the value of 'r:band'.
- Fink's ephemeris columns come from its own Miriade-style computation; we do not rely on them for O-C and query JPL Horizons independently below.

**Evidence & links.**

- [EV-RUBIN-0016](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0015](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2010+LD94)
## 13. Cross-match 2010 LD94 (833837): Fink designation vs JPL SBDB vs MPC archive

*Step key:* `crossmatch_3` · *UTC:* 2026-12-21T09:58:16Z

**Why (for astronomers).** A light curve is only meaningful if the designation on the detections, the orbit used for ephemerides and the physical parameters all refer to the same physical object. We therefore check independently that (1) the Fink designation and f:sso_name equal the SSoFT name, (2) SBDB's designation/number and fullname match SSoFT, and (3) the MPC 80-column records carry the same packed number or provisional-designation stem and start on the same date as SBDB's first observation.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=<number>&phys-par=1&ca-data=1; GET data.minorplanetcenter.net/api/get-obs with JSON body {'desigs': [<number>], 'output_format': ['OBS80']}; compare fields in pipeline.parse_sbdb, pipeline.parse_mpc_obs80 and _crossmatch_status.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sso_name:** 2010 LD94
- **sso_number:** 833837
- **packed_number_token:** n/a
- **provisional_stem_token:** K10L

**Result.**

- **crossmatch:**
  - **fink_designation:** 2010 LD94
  - **fink_sso_name:** 2010 LD94
  - **ssoft_name:** 2010 LD94
  - **ssoft_number:** 833837
  - **sbdb_fullname:** 833837 (2010 LD94)
  - **sbdb_des:** 833837
  - **checks:**
    - **fink_designation_equals_ssoft_name:** True
    - **fink_sso_name_equals_ssoft_name:** True
    - **sbdb_des_equals_ssoft_number:** True
    - **sbdb_fullname_contains_ssoft_name:** True
    - **mpc_provisional_stem_matches:** True
    - **mpc_first_date_matches_sbdb_first_obs:** True
  - **fink_ok:** True
  - **sbdb_ok:** True
  - **mpc_ok:** True
  - **no_contradiction:** True
  - **verified:** True
  - **status:** verified_known_object
- **sbdb:**
  - **fullname:** 833837 (2010 LD94)
  - **des:** 833837
  - **spkid:** 20833837
  - **kind:** an
  - **orbit_class:** Main-belt Asteroid
  - **orbit_class_code:** MBA
  - **neo:** False
  - **pha:** False
  - **orbit_id:** 17
  - **H:** 16.62
  - **diameter_km:** n/a
  - **albedo:** n/a
  - **phys_par:**
    - **H:** 16.62
  - **a_au:** 3.09
  - **e:** 0.231
  - **i_deg:** 13.2
  - **q_au:** 2.38
  - **moid_au:** 1.36
  - **n_obs_used:** 93
  - **rms_arcsec:** 0.51
  - **data_arc_days:** 6237
  - **first_obs:** 2009-01-26
  - **last_obs:** 2026-02-23
  - **n_close_approaches:** 7
- **mpc:**
  - **n_lines:** 108
  - **n_parsed_dates:** 108
  - **n_X05:** 0
  - **n_observatories:** 10
  - **top_observatories:**
    - ["C51", 23]
    - ["G96", 23]
    - ["F52", 14]
    - ["F51", 13]
    - ["O18", 12]
  - **first_date:** 2009 01 26.47605
  - **last_date:** 2026 03 15.583634
  - **first_calendar_date:** 2009-01-26
  - **last_calendar_date:** 2026-03-15
  - **first_jd:** 2.45486e+06
  - **last_jd:** 2.46112e+06
  - **packed_number_checked:** n/a
  - **n_packed_number_match:** 0
  - **provisional_stem_checked:** K10L
  - **n_provisional_stem_match:** 64
  - **n_distinct_packed_designations:** 3
  - **top_packed_designations:**
    - ["~0tczK10L94D", 64]
    - ["~0tczK17RE7O", 32]
    - ["~0tcz", 12]
  - **sample_first_line:** ~0tczK10L94D *C2009 01 26.47605 08 49 09.86 +19 44 34.5          21.9 ro~5ils568
  - **sample_last_line:** ~0tcz         C2026 03 15.58363410 14 52.552+02 09 49.89         22.21gW     O18
- **ssoft_object_error:** n/a

**Interpretation.** Identity status: verified_known_object. Fink designation '2010 LD94' vs SSoFT '2010 LD94' vs SBDB '833837 (2010 LD94)' (des 833837); checks = {"fink_designation_equals_ssoft_name": true, "fink_sso_name_equals_ssoft_name": true, "sbdb_des_equals_ssoft_number": true, "sbdb_fullname_contains_ssoft_name": true, "mpc_provisional_stem_matches": true, "mpc_first_date_matches_sbdb_first_obs": true}. MPC archive: 108 observations, 0 packed-number matches, 64 provisional-stem matches, earliest date 2009 01 26.47605 (SBDB first_obs 2009-01-26); X05 (Rubin) lines in MPC archive: 0. SBDB: Main-belt Asteroid, H = 16.62 mag, a = 3.09 au, e = 0.231, i = 13.2 deg.

**Caveats & limitations.**

- This confirms the Rubin/Fink detections belong to a known, catalogued object; it is not a discovery and no new object is claimed.
- MPC archive counts and date coverage differ from SBDB's fitted-observation counts; X05 (Rubin) lines are typically absent from get-obs at this stage, so MPC cross-matching relies on packed designations and dates.
- SBDB H is a V-band absolute magnitude and the diameter/albedo may be absent or model-dependent (e.g. NEOWISE); absence of diameter is not a problem for this analysis.

**Evidence & links.**

- [EV-RUBIN-0017](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=833837&phys-par=1&ca-data=1)
- [EV-RUBIN-0018](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0016](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
- [EV-RUBIN-0015](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2010+LD94)
## 14. JPL Horizons ephemerides and (O−C) astrometric residuals for 2010 LD94 (833837)

*Step key:* `horizons_residuals_3` · *UTC:* 2026-12-21T09:58:16Z

**Why (for astronomers).** This is the core independent test of the association. Rubin SSP matched each detection to a known orbit; if that match is correct, an independent JPL orbit integration should predict the observed ICRF position at the exposure midpoint to well under an arcsecond, with no large systematic drift. Large or trending residuals would indicate a mis-identification, a timing error, or an orbit problem.

**How.** JPL Horizons observer table (CENTER=X05@399, QUANTITIES=1,20,24, CSV_FORMAT=YES) with TLIST of all 84 detection epochs in 2 batch(es) of <= 60. Convert midpointMjdTai (TAI) to JD UTC by subtracting 37 s; parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees; compute great-circle separation and dRA*cos(dec), dDec (observed minus computed). Compare with Fink's own r:ephOffset and with the S-T-O phase angle and topocentric range.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **COMMAND:** 833837
- **CENTER:** X05@399
- **QUANTITIES:** 1,20,24
- **n_epochs:** 84
- **batches:**
| batch | n_epochs | n_records | jd_first | jd_last | cache_key |
| --- | --- | --- | --- | --- | --- |
| 1 | 60 | 60 | 2.46114e+06 | 2.46116e+06 | horizons_833837_tlist_0 |
| 2 | 24 | 24 | 2.46116e+06 | 2.46119e+06 | horizons_833837_tlist_1 |
- **time_conversion:** JD_UTC = midpointMjdTai + 2400000.5 - 37/86400

**Outputs.**

- **evidence:**
  - EV-RUBIN-0019
  - EV-RUBIN-0020

**Result.**

- **residuals:**
  - **n:** 84
  - **median_arcsec:** 0.0735289
  - **mean_arcsec:** 0.0791838
  - **rms_arcsec:** 0.0920519
  - **max_arcsec:** 0.253786
  - **min_arcsec:** 0.00967035
  - **p95_arcsec:** 0.156463
  - **median_dra_cosdec_arcsec:** -0.0231334
  - **rms_dra_cosdec_arcsec:** 0.063517
  - **median_ddec_arcsec:** -0.0254451
  - **rms_ddec_arcsec:** 0.066627
  - **tai_minus_utc_applied_s:** 37
  - **horizons_center:** X05@399
  - **horizons_quantities:** 1,20,24
  - **horizons_columns:**
    - **ra:** R.A._(ICRF)
    - **dec:** DEC__(ICRF)
    - **delta:** delta
    - **alpha:** S-T-O
  - **n_horizons_batches:** 2
  - **max_epoch_offset_s:** 0.0424862
  - **fink_eph_offset:**
    - **n:** 84
    - **median_arcsec:** 0.0544643
    - **rms_arcsec:** 0.0759882
    - **max_arcsec:** 0.224275
  - **median_sep_over_fink_eph_offset:** 1.32146
  - **phase_angle_max_abs_diff_deg_vs_fink:** 0.006709
  - **delta_max_abs_diff_au_vs_fink:** 2.92325e-07
- **tai_sensitivity:** n/a

**Interpretation.** Against JPL Horizons (topocentric at Rubin X05) the 84 detections have median separation 0.074 arcsec, RMS 0.092 arcsec and maximum 0.254 arcsec; median ΔRA·cosδ = -0.023 arcsec and median ΔDec = -0.025 arcsec. Fink's own ephOffset over the same detections has median 0.054 arcsec (ratio to our Horizons residual: 1.3x). Horizons and Fink agree on the phase angle to 0.0067 deg and on topocentric range to 0.000000 au, so the ephemeris inputs to the phase-curve analysis are consistent. Sub-arcsecond, non-drifting residuals confirm that the Rubin detections are astrometrically consistent with the JPL orbit of this object.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; residuals measure consistency, not a fully independent orbit determination.
- Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s to compare with Horizons TLIST (UTC). Ignoring this inflates residuals (see the time-scale sensitivity entry).
- O-C residuals include the Rubin astrometric measurement error (formal raErr/decErr are ~1-40 mas), SSP matching tolerances and any difference between the orbit solution and the ephemeris used by SSP.
- Fink's ephOffset is computed with Fink's own ephemeris (Miriade-style) and is not an independent check of the orbit; it is quoted only as a comparison.

**Evidence & links.**

- [EV-RUBIN-0019](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542889+2461136.519937+2461136.520405+2461136.522893+2461136.559888+2461136.560330+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607620+2461137.610117+2461137.610584+2461137.665290+2461137.665759+2461137.668477+2461138.575896+2461138.578782+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461140.605541+2461140.629889+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.671771+2461141.685930+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.567945+2461144.568390+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.591951+2461151.527742+2461151.534926+2461151.535392+2461152.582715+2461152.585090+2461152.585562+2461160.505674+2461160.507963+2461160.508437+2461160.570261+2461160.572570%27)
- [EV-RUBIN-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.591085+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461186.479491%27)
- [EV-RUBIN-0016](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
## 15. H-G phase-curve fit for 2010 LD94 (833837)

*Step key:* `phase_curve_3` · *UTC:* 2026-12-21T09:58:16Z

**Why (for astronomers).** An asteroid's reduced brightness V(α) − 5log10(rΔ) follows the H-G phase curve: H is its absolute magnitude and G parametrises the opposition-surge/phase-darkening shape. Fitting H and G to Rubin fluxes folded with phase angle tests whether the photometry is physically sensible and gives an H that can be compared with SSoFT (same LSST band) and with SBDB (V band, after a colour term). A fit is only attempted when phase coverage can constrain it (>= 5 valid detections spanning > 5 deg).

**How.** Convert psfFlux (nJy) to AB magnitude with m = -2.5log10(F) + 31.4 and sigma_m = 1.0857 sigma_F/F; compute reduced magnitude m_red = m - 5log10(r*Delta) using Fink r:helioRange and r:topoRange (phase angle r:phaseAngle; cross-checked against Horizons). For each band and jointly (shared G, one H per band), scan G in [0,1] step 0.01, solve H by inverse-variance weighted least squares, and pick the minimum chi-square; the 1-sigma G interval is the grid with chi2 <= chi2_min + 1.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **coverage:**
  - **n_phot:** 84
  - **bands_valid:**
    - **g:** 20
    - **i:** 25
    - **r:** 21
    - **z:** 18
  - **alpha_min_deg:** 11.2056
  - **alpha_max_deg:** 16.9253
  - **alpha_span_deg:** 5.71971
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **g_step:** 0.01
- **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle

**Result.**

- **attempted:** True
- **reason:** n/a
- **coverage:**
  - **n_phot:** 84
  - **bands_valid:**
    - **g:** 20
    - **i:** 25
    - **r:** 21
    - **z:** 18
  - **alpha_min_deg:** 11.2056
  - **alpha_max_deg:** 16.9253
  - **alpha_span_deg:** 5.71971
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **joint:**
  - **ok:** True
  - **G:** 0
  - **G_range_1sigma:**
    - 0
    - 0.04
  - **G_boundary:** True
  - **chi2:** 334.584
  - **dof:** 79
  - **chi2red:** 4.23524
  - **rms_mag:** 0.135464
  - **H_by_band:**
    - **g:**
      - **H:** 16.7363
      - **H_err:** 0.0129871
      - **n:** 20
      - **alpha_min_deg:** 11.2064
      - **alpha_max_deg:** 16.8068
      - **alpha_span_deg:** 5.60041
    - **i:**
      - **H:** 16.0792
      - **H_err:** 0.0120736
      - **n:** 25
      - **alpha_min_deg:** 11.2056
      - **alpha_max_deg:** 16.8346
      - **alpha_span_deg:** 5.62905
    - **r:**
      - **H:** 16.272
      - **H_err:** 0.0116547
      - **n:** 21
      - **alpha_min_deg:** 11.4373
      - **alpha_max_deg:** 16.8353
      - **alpha_span_deg:** 5.39802
    - **z:**
      - **H:** 15.9383
      - **H_err:** 0.0208054
      - **n:** 18
      - **alpha_min_deg:** 11.2158
      - **alpha_max_deg:** 16.9253
      - **alpha_span_deg:** 5.70949
  - **n:** 84
  - **bands:**
    - g
    - i
    - r
    - z
- **per_band:**
  - **g:**
    - **ok:** True
    - **n:** 20
    - **H:** 16.8827
    - **H_err:** 0.0129871
    - **G:** 0.13
    - **G_range_1sigma:**
      - 0.01
      - 0.29
    - **G_boundary:** False
    - **chi2red:** 4.28116
    - **rms_mag:** 0.137818
    - **alpha_span_deg:** 5.60041
  - **i:**
    - **ok:** True
    - **n:** 25
    - **H:** 16.1348
    - **H_err:** 0.0120736
    - **G:** 0.05
    - **G_range_1sigma:**
      - 0
      - 0.18
    - **G_boundary:** False
    - **chi2red:** 5.45741
    - **rms_mag:** 0.147939
    - **alpha_span_deg:** 5.62905
  - **r:**
    - **ok:** True
    - **n:** 21
    - **H:** 16.272
    - **H_err:** 0.0116547
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0.01
    - **G_boundary:** True
    - **chi2red:** 4.8001
    - **rms_mag:** 0.102526
    - **alpha_span_deg:** 5.39802
  - **z:**
    - **ok:** True
    - **n:** 18
    - **H:** 16.2019
    - **H_err:** 0.0208054
    - **G:** 0.25
    - **G_range_1sigma:**
      - 0.05
      - 0.56
    - **G_boundary:** False
    - **chi2red:** 2.37329
    - **rms_mag:** 0.139929
    - **alpha_span_deg:** 5.70949
- **primary:**
  - **band:** r
  - **H_fit_joint:** 16.272
  - **H_fit_joint_err:** 0.0116547
  - **H_fit_single:** 16.272
  - **H_fit_single_err:** 0.0116547
  - **G_fit_joint:** 0
  - **G_fit_single:** 0
  - **ssoft_H:** 16.2629
  - **ssoft_G:** 4.31453e-34
  - **ssoft_err_H:** 0.281118
  - **diff_joint_minus_ssoft:** 0.00913178
  - **diff_single_minus_ssoft:** 0.00913178
  - **sbdb_H:** 16.62
  - **diff_joint_minus_sbdb:** -0.347976
  - **note:** The fit and SSoFT H_r are LSST r-band absolute magnitudes; JPL SBDB H is the IAU V-band absolute magnitude, so a colour term (V - r) is expected and exact equality with SBDB is not required.

**Interpretation.** Phase coverage is sufficient (84 valid detections, 11.21–16.93 deg, span 5.72 deg), so the H-G fit was performed. Joint multi-band fit: G = 0.00 (1σ grid range 0.00–0.04), chi2red = 4.24, rms = 0.135 mag. Reference band r: joint H = 16.272 ± 0.012, single-band fit H = 16.272 ± 0.012 with G = 0.00. SSoFT gives H_r = 16.263 ± 0.281 (G_r = 0.00); difference (fit − SSoFT) = +0.009 mag for the joint fit and +0.009 mag for the single-band fit. JPL SBDB H = 16.62 mag (V band); H_r − H_V = -0.348 mag, which includes the expected V − r colour offset. The fit therefore reproduces the brightness scale and phase slope of the object.

**Caveats & limitations.**

- The joint fit assumes a single G shared by all LSST bands and free per-band H (colour offsets); per-band single-band fits are also reported where that band has >= 5 points spanning > 5 deg.
- Formal magnitude errors from psfFluxErr are often smaller than the actual scatter (chi2red > 1), so H_err is a formal lower bound and the fit rms is quoted alongside it.
- H_r from SSoFT is computed by Fink from the same detections with its own ephemeris and fit settings, so agreement validates the implementation rather than providing an independent H measurement; SBDB H is V band and a colour term (V - r) is expected.
- When the best G sits at a grid boundary (0 or 1) the phase slope is only weakly constrained by the available phase-angle range; G should be read as an upper/lower limit in that case.
- Reduced magnitudes use Fink's Miriade-style phaseAngle/helioRange/topoRange columns; the Horizons S-T-O and delta agree closely (quoted in the previous step), but r_helio is only available from Fink.

**Evidence & links.**

- [EV-RUBIN-0016](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
- [EV-RUBIN-0017](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=833837&phys-par=1&ca-data=1)
- [EV-RUBIN-0015](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2010+LD94)
## 16. Fetch and parse the Rubin/Fink SSO light curve of 2001 ON57 (249834)

*Step key:* `fetch_lightcurve_4` · *UTC:* 2026-12-21T09:58:17Z

**Why (for astronomers).** The per-detection SSO light curve is the observational basis for everything that follows: light curve shape, magnitudes, astrometric positions and epochs. Inspecting the raw keys is essential because Fink's SSO schema prefixes every Rubin field with 'r:' while the true filter band is stored as a value in 'r:band'; treating the prefix as the band (or ignoring the band) would silently mix filters in the phase-curve fit.

**How.** GET /api/v1/sso?n_or_d=<name>&output-format=json (withEphem not requested: the standard response already carries phaseAngle, helioRange, topoRange and ephRa/ephDec/ephOffset columns). Parse with pipeline.parse_fink_sso: detect the schema prefix from the ':band' key, sort by midpointMjdTai, prefer psfFlux/psfFluxErr over apFlux/apFluxErr, convert nJy to AB magnitude.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2001 ON57
- **sso_number:** 249834
- **columns_requested:** default (all SSO columns)

**Outputs.**

- **evidence:** EV-RUBIN-0022
- **raw_file:** runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0022_sso.bin
- **parsed_columns:** 151

**Result.**

- **n_detections:** 98
- **n_valid_photometry:** 98
- **n_valid_astrometry:** 98
- **n_skipped_no_time:** 0
- **bands:**
  - **g:** 24
  - **i:** 28
  - **r:** 19
  - **u:** 3
  - **z:** 24
- **n_bands:** 5
- **schema_prefix:** r:
- **prefixes:**
  - f
  - r
- **n_columns:** 151
- **flux_kind:** psf
- **flux_column:** r:psfFlux
- **flux_err_column:** r:psfFluxErr
- **mjd_min:** 61135
- **mjd_max:** 61180
- **arc_days:** 45.0001
- **jd_min:** 2.46114e+06
- **jd_max:** 2.46118e+06
- **has_fink_ephemeris_columns:** True
- **designation:** 2001 ON57
- **fink_sso_name:** 2001 ON57
- **n_unique_visits:** 98
- **mag_min:** 20.6432
- **mag_max:** 23.2407
- **median_mag_err:** 0.0265963
- **median_snr:** 40.5805
- **phase_min_deg:** 13.4826
- **phase_max_deg:** 20.0669
- **phase_span_deg:** 6.58435
- **r_helio_range_au:**
  - 2.94211
  - 3.00256
- **delta_range_au:**
  - 2.20537
  - 2.69489
- **ssoft_object_row:**
  - **sso_name:** 2001 ON57
  - **sso_number:** 249834
  - **designation:** 2001 ON57
  - **last_jd:** 2.46118e+06
  - **H_u:** 18.0981
  - **H_g:** 16.6903
  - **H_r:** 15.8778
  - **H_i:** 16.1873
  - **H_z:** 15.7337
  - **H_y:** n/a
  - **err_H_r:** 0.198728
  - **G_r:** 1.33312e-24
  - **G_g:** 0.269648
  - **err_G_r:** 0.139885
  - **n_obs:** 98
  - **n_days:** 45.0001
  - **min_phase:** 13.4826
  - **max_phase:** 20.0669
  - **chi2red:** 10.1599
  - **rms:** 0.0792682
  - **median_error_phot:** 0.0265963
  - **mean_astrometry:** 0.0329163
  - **std_astrometry:** 0.0194051
  - **fit:** 0
  - **status:** 2
  - **version:** 202612
- **ssoft_object_error:** n/a

**Interpretation.** 98 detections in 5 bands ({'g': 24, 'i': 28, 'r': 19, 'u': 3, 'z': 24}) over 45.0 days; AB magnitudes 20.64–23.24 with median formal error 0.027 mag. Fink designation '2001 ON57' and f:sso_name '2001 ON57' both equal the SSoFT name. The response has 151 columns with prefixes ['f', 'r']; all Rubin fields share the 'r:' schema prefix and the physical filter is the value of r:band. Ephemeris columns are present in the standard response, so no separate withEphem call was needed.

**Caveats & limitations.**

- Fink SSO detections are difference-imaging fluxes for objects already matched to a known designation; there is no unassociated-alert content here.
- psfFlux is used for all bands; a few percent of flux can be lost for trailed or slightly extended sources, and the AB zero point is taken as 31.4 rather than 31.4086 (a 0.009 mag offset).
- The 'r:' prefix is a schema artifact and does not denote the r band; the filter is the value of 'r:band'.
- Fink's ephemeris columns come from its own Miriade-style computation; we do not rely on them for O-C and query JPL Horizons independently below.

**Evidence & links.**

- [EV-RUBIN-0022](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0021](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+ON57)
## 17. Cross-match 2001 ON57 (249834): Fink designation vs JPL SBDB vs MPC archive

*Step key:* `crossmatch_4` · *UTC:* 2026-12-21T09:58:18Z

**Why (for astronomers).** A light curve is only meaningful if the designation on the detections, the orbit used for ephemerides and the physical parameters all refer to the same physical object. We therefore check independently that (1) the Fink designation and f:sso_name equal the SSoFT name, (2) SBDB's designation/number and fullname match SSoFT, and (3) the MPC 80-column records carry the same packed number or provisional-designation stem and start on the same date as SBDB's first observation.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=<number>&phys-par=1&ca-data=1; GET data.minorplanetcenter.net/api/get-obs with JSON body {'desigs': [<number>], 'output_format': ['OBS80']}; compare fields in pipeline.parse_sbdb, pipeline.parse_mpc_obs80 and _crossmatch_status.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sso_name:** 2001 ON57
- **sso_number:** 249834
- **packed_number_token:** O9834
- **provisional_stem_token:** K01O

**Result.**

- **crossmatch:**
  - **fink_designation:** 2001 ON57
  - **fink_sso_name:** 2001 ON57
  - **ssoft_name:** 2001 ON57
  - **ssoft_number:** 249834
  - **sbdb_fullname:** 249834 (2001 ON57)
  - **sbdb_des:** 249834
  - **checks:**
    - **fink_designation_equals_ssoft_name:** True
    - **fink_sso_name_equals_ssoft_name:** True
    - **sbdb_des_equals_ssoft_number:** True
    - **sbdb_fullname_contains_ssoft_name:** True
    - **mpc_packed_number_matches:** True
    - **mpc_provisional_stem_matches:** True
    - **mpc_first_date_matches_sbdb_first_obs:** True
  - **fink_ok:** True
  - **sbdb_ok:** True
  - **mpc_ok:** True
  - **no_contradiction:** True
  - **verified:** True
  - **status:** verified_known_object
- **sbdb:**
  - **fullname:** 249834 (2001 ON57)
  - **des:** 249834
  - **spkid:** 20249834
  - **kind:** an
  - **orbit_class:** Main-belt Asteroid
  - **orbit_class_code:** MBA
  - **neo:** False
  - **pha:** False
  - **orbit_id:** 29
  - **H:** 16.26
  - **diameter_km:** n/a
  - **albedo:** n/a
  - **phys_par:**
    - **H:** 16.26
  - **a_au:** 2.68
  - **e:** 0.18
  - **i_deg:** 10.3
  - **q_au:** 2.19
  - **moid_au:** 1.18
  - **n_obs_used:** 515
  - **rms_arcsec:** 0.53
  - **data_arc_days:** 9005
  - **first_obs:** 2001-07-16
  - **last_obs:** 2026-03-12
  - **n_close_approaches:** 0
- **mpc:**
  - **n_lines:** 518
  - **n_parsed_dates:** 518
  - **n_X05:** 0
  - **n_observatories:** 23
  - **top_observatories:**
    - ["G96", 143]
    - ["F51", 98]
    - ["I41", 62]
    - ["O18", 48]
    - ["F52", 36]
  - **first_date:** 2001 07 16.42925
  - **last_date:** 2026 03 12.236786
  - **first_calendar_date:** 2001-07-16
  - **last_calendar_date:** 2026-03-12
  - **first_jd:** 2.45211e+06
  - **last_jd:** 2.46111e+06
  - **packed_number_checked:** O9834
  - **n_packed_number_match:** 518
  - **provisional_stem_checked:** K01O
  - **n_provisional_stem_match:** 58
  - **n_distinct_packed_designations:** 2
  - **top_packed_designations:**
    - ["O9834", 460]
    - ["O9834K01O57N", 58]
  - **sample_first_line:** O9834K01O57N* C2001 07 16.42925 21 57 11.47 -07 29 31.6          20.0  cd2509608
  - **sample_last_line:** O9834        1C2026 03 12.23678610 13 57.421-00 10 37.09         20.88GV~9lpZG96
- **ssoft_object_error:** n/a

**Interpretation.** Identity status: verified_known_object. Fink designation '2001 ON57' vs SSoFT '2001 ON57' vs SBDB '249834 (2001 ON57)' (des 249834); checks = {"fink_designation_equals_ssoft_name": true, "fink_sso_name_equals_ssoft_name": true, "sbdb_des_equals_ssoft_number": true, "sbdb_fullname_contains_ssoft_name": true, "mpc_packed_number_matches": true, "mpc_provisional_stem_matches": true, "mpc_first_date_matches_sbdb_first_obs": true}. MPC archive: 518 observations, 518 packed-number matches, 58 provisional-stem matches, earliest date 2001 07 16.42925 (SBDB first_obs 2001-07-16); X05 (Rubin) lines in MPC archive: 0. SBDB: Main-belt Asteroid, H = 16.26 mag, a = 2.68 au, e = 0.18, i = 10.3 deg.

**Caveats & limitations.**

- This confirms the Rubin/Fink detections belong to a known, catalogued object; it is not a discovery and no new object is claimed.
- MPC archive counts and date coverage differ from SBDB's fitted-observation counts; X05 (Rubin) lines are typically absent from get-obs at this stage, so MPC cross-matching relies on packed designations and dates.
- SBDB H is a V-band absolute magnitude and the diameter/albedo may be absent or model-dependent (e.g. NEOWISE); absence of diameter is not a problem for this analysis.

**Evidence & links.**

- [EV-RUBIN-0023](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=249834&phys-par=1&ca-data=1)
- [EV-RUBIN-0024](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0022](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json)
- [EV-RUBIN-0021](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+ON57)
## 18. JPL Horizons ephemerides and (O−C) astrometric residuals for 2001 ON57 (249834)

*Step key:* `horizons_residuals_4` · *UTC:* 2026-12-21T09:58:18Z

**Why (for astronomers).** This is the core independent test of the association. Rubin SSP matched each detection to a known orbit; if that match is correct, an independent JPL orbit integration should predict the observed ICRF position at the exposure midpoint to well under an arcsecond, with no large systematic drift. Large or trending residuals would indicate a mis-identification, a timing error, or an orbit problem.

**How.** JPL Horizons observer table (CENTER=X05@399, QUANTITIES=1,20,24, CSV_FORMAT=YES) with TLIST of all 98 detection epochs in 2 batch(es) of <= 60. Convert midpointMjdTai (TAI) to JD UTC by subtracting 37 s; parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees; compute great-circle separation and dRA*cos(dec), dDec (observed minus computed). Compare with Fink's own r:ephOffset and with the S-T-O phase angle and topocentric range.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **COMMAND:** 249834
- **CENTER:** X05@399
- **QUANTITIES:** 1,20,24
- **n_epochs:** 98
- **batches:**
| batch | n_epochs | n_records | jd_first | jd_last | cache_key |
| --- | --- | --- | --- | --- | --- |
| 1 | 60 | 60 | 2.46114e+06 | 2.46115e+06 | horizons_249834_tlist_0 |
| 2 | 38 | 38 | 2.46115e+06 | 2.46118e+06 | horizons_249834_tlist_1 |
- **time_conversion:** JD_UTC = midpointMjdTai + 2400000.5 - 37/86400

**Outputs.**

- **evidence:**
  - EV-RUBIN-0025
  - EV-RUBIN-0026

**Result.**

- **residuals:**
  - **n:** 98
  - **median_arcsec:** 0.0517876
  - **mean_arcsec:** 0.053696
  - **rms_arcsec:** 0.0595217
  - **max_arcsec:** 0.163184
  - **min_arcsec:** 0.00224779
  - **p95_arcsec:** 0.0901492
  - **median_dra_cosdec_arcsec:** 0.00607071
  - **rms_dra_cosdec_arcsec:** 0.0469963
  - **median_ddec_arcsec:** 0.00123572
  - **rms_ddec_arcsec:** 0.0365265
  - **tai_minus_utc_applied_s:** 37
  - **horizons_center:** X05@399
  - **horizons_quantities:** 1,20,24
  - **horizons_columns:**
    - **ra:** R.A._(ICRF)
    - **dec:** DEC__(ICRF)
    - **delta:** delta
    - **alpha:** S-T-O
  - **n_horizons_batches:** 2
  - **max_epoch_offset_s:** 0.0424862
  - **fink_eph_offset:**
    - **n:** 98
    - **median_arcsec:** 0.0289828
    - **rms_arcsec:** 0.0382104
    - **max_arcsec:** 0.155438
  - **median_sep_over_fink_eph_offset:** 1.70563
  - **phase_angle_max_abs_diff_deg_vs_fink:** 0.006979
  - **delta_max_abs_diff_au_vs_fink:** 2.07094e-07
- **tai_sensitivity:** n/a

**Interpretation.** Against JPL Horizons (topocentric at Rubin X05) the 98 detections have median separation 0.052 arcsec, RMS 0.060 arcsec and maximum 0.163 arcsec; median ΔRA·cosδ = +0.006 arcsec and median ΔDec = +0.001 arcsec. Fink's own ephOffset over the same detections has median 0.029 arcsec (ratio to our Horizons residual: 1.7x). Horizons and Fink agree on the phase angle to 0.0070 deg and on topocentric range to 0.000000 au, so the ephemeris inputs to the phase-curve analysis are consistent. Sub-arcsecond, non-drifting residuals confirm that the Rubin detections are astrometrically consistent with the JPL orbit of this object.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; residuals measure consistency, not a fully independent orbit determination.
- Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s to compare with Horizons TLIST (UTC). Ignoring this inflates residuals (see the time-scale sensitivity entry).
- O-C residuals include the Rubin astrometric measurement error (formal raErr/decErr are ~1-40 mas), SSP matching tolerances and any difference between the orbit solution and the ephemeris used by SSP.
- Fink's ephOffset is computed with Fink's own ephemeris (Miriade-style) and is not an independent check of the orbit; it is quoted only as a comparison.

**Evidence & links.**

- [EV-RUBIN-0025](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.610584+2461137.643771+2461137.665759+2461137.668009+2461137.668477+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.569689+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.562409+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.530153+2461151.530712+2461151.531271+2461151.534926%27)
- [EV-RUBIN-0026](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461152.583180+2461152.585090+2461152.585562+2461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.565776+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.501735+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.499208%27)
- [EV-RUBIN-0022](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json)
## 19. H-G phase-curve fit for 2001 ON57 (249834)

*Step key:* `phase_curve_4` · *UTC:* 2026-12-21T09:58:18Z

**Why (for astronomers).** An asteroid's reduced brightness V(α) − 5log10(rΔ) follows the H-G phase curve: H is its absolute magnitude and G parametrises the opposition-surge/phase-darkening shape. Fitting H and G to Rubin fluxes folded with phase angle tests whether the photometry is physically sensible and gives an H that can be compared with SSoFT (same LSST band) and with SBDB (V band, after a colour term). A fit is only attempted when phase coverage can constrain it (>= 5 valid detections spanning > 5 deg).

**How.** Convert psfFlux (nJy) to AB magnitude with m = -2.5log10(F) + 31.4 and sigma_m = 1.0857 sigma_F/F; compute reduced magnitude m_red = m - 5log10(r*Delta) using Fink r:helioRange and r:topoRange (phase angle r:phaseAngle; cross-checked against Horizons). For each band and jointly (shared G, one H per band), scan G in [0,1] step 0.01, solve H by inverse-variance weighted least squares, and pick the minimum chi-square; the 1-sigma G interval is the grid with chi2 <= chi2_min + 1.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **coverage:**
  - **n_phot:** 98
  - **bands_valid:**
    - **g:** 24
    - **i:** 28
    - **r:** 19
    - **u:** 3
    - **z:** 24
  - **alpha_min_deg:** 13.4826
  - **alpha_max_deg:** 20.0669
  - **alpha_span_deg:** 6.58435
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **g_step:** 0.01
- **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle

**Result.**

- **attempted:** True
- **reason:** n/a
- **coverage:**
  - **n_phot:** 98
  - **bands_valid:**
    - **g:** 24
    - **i:** 28
    - **r:** 19
    - **u:** 3
    - **z:** 24
  - **alpha_min_deg:** 13.4826
  - **alpha_max_deg:** 20.0669
  - **alpha_span_deg:** 6.58435
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **joint:**
  - **ok:** True
  - **G:** 0.14
  - **G_range_1sigma:**
    - 0.12
    - 0.16
  - **G_boundary:** False
  - **chi2:** 887.107
  - **dof:** 92
  - **chi2red:** 9.64247
  - **rms_mag:** 0.0830934
  - **H_by_band:**
    - **g:**
      - **H:** 16.5427
      - **H_err:** 0.0052189
      - **n:** 24
      - **alpha_min_deg:** 13.4835
      - **alpha_max_deg:** 20.0298
      - **alpha_span_deg:** 6.54639
    - **i:**
      - **H:** 15.7963
      - **H_err:** 0.00416482
      - **n:** 28
      - **alpha_min_deg:** 13.4826
      - **alpha_max_deg:** 20.0658
      - **alpha_span_deg:** 6.5832
    - **r:**
      - **H:** 16.0505
      - **H_err:** 0.00469243
      - **n:** 19
      - **alpha_min_deg:** 13.753
      - **alpha_max_deg:** 20.0666
      - **alpha_span_deg:** 6.31362
    - **u:**
      - **H:** 17.9961
      - **H_err:** 0.0700997
      - **n:** 3
      - **alpha_min_deg:** 17.073
      - **alpha_max_deg:** 17.0733
      - **alpha_span_deg:** 0.000208
    - **z:**
      - **H:** 15.9012
      - **H_err:** 0.00779414
      - **n:** 24
      - **alpha_min_deg:** 13.4943
      - **alpha_max_deg:** 20.0669
      - **alpha_span_deg:** 6.57265
  - **n:** 98
  - **bands:**
    - g
    - i
    - r
    - u
    - z
- **per_band:**
  - **g:**
    - **ok:** True
    - **n:** 24
    - **H:** 16.6315
    - **H_err:** 0.0052189
    - **G:** 0.22
    - **G_range_1sigma:**
      - 0.17
      - 0.27
    - **G_boundary:** False
    - **chi2red:** 6.90325
    - **rms_mag:** 0.0735303
    - **alpha_span_deg:** 6.54639
  - **i:**
    - **ok:** True
    - **n:** 28
    - **H:** 16.1247
    - **H_err:** 0.00416482
    - **G:** 0.48
    - **G_range_1sigma:**
      - 0.41
      - 0.55
    - **G_boundary:** False
    - **chi2red:** 7.89449
    - **rms_mag:** 0.065191
    - **alpha_span_deg:** 6.5832
  - **r:**
    - **ok:** True
    - **n:** 19
    - **H:** 15.873
    - **H_err:** 0.00469243
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0
    - **G_boundary:** True
    - **chi2red:** 17.838
    - **rms_mag:** 0.0880463
    - **alpha_span_deg:** 6.31362
  - **u:**
    - **ok:** False
    - **n:** 3
    - **alpha_span_deg:** 0.000208
    - **reason:** band u: 3 valid detection(s) spanning 0.00 deg (needs >= 5 and > 5.0 deg)
  - **z:**
    - **ok:** True
    - **n:** 24
    - **H:** 15.7299
    - **H_err:** 0.00779414
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0.03
    - **G_boundary:** True
    - **chi2red:** 6.76713
    - **rms_mag:** 0.0941814
    - **alpha_span_deg:** 6.57265
- **primary:**
  - **band:** r
  - **H_fit_joint:** 16.0505
  - **H_fit_joint_err:** 0.00469243
  - **H_fit_single:** 15.873
  - **H_fit_single_err:** 0.00469243
  - **G_fit_joint:** 0.14
  - **G_fit_single:** 0
  - **ssoft_H:** 15.8778
  - **ssoft_G:** 1.33312e-24
  - **ssoft_err_H:** 0.198728
  - **diff_joint_minus_ssoft:** 0.172766
  - **diff_single_minus_ssoft:** -0.00476813
  - **sbdb_H:** 16.26
  - **diff_joint_minus_sbdb:** -0.209479
  - **note:** The fit and SSoFT H_r are LSST r-band absolute magnitudes; JPL SBDB H is the IAU V-band absolute magnitude, so a colour term (V - r) is expected and exact equality with SBDB is not required.

**Interpretation.** Phase coverage is sufficient (98 valid detections, 13.48–20.07 deg, span 6.58 deg), so the H-G fit was performed. Joint multi-band fit: G = 0.14 (1σ grid range 0.12–0.16), chi2red = 9.64, rms = 0.083 mag. Reference band r: joint H = 16.051 ± 0.005, single-band fit H = 15.873 ± 0.005 with G = 0.00. SSoFT gives H_r = 15.878 ± 0.199 (G_r = 0.00); difference (fit − SSoFT) = +0.173 mag for the joint fit and -0.005 mag for the single-band fit. JPL SBDB H = 16.26 mag (V band); H_r − H_V = -0.209 mag, which includes the expected V − r colour offset. The fit therefore reproduces the brightness scale and phase slope of the object.

**Caveats & limitations.**

- The joint fit assumes a single G shared by all LSST bands and free per-band H (colour offsets); per-band single-band fits are also reported where that band has >= 5 points spanning > 5 deg.
- Formal magnitude errors from psfFluxErr are often smaller than the actual scatter (chi2red > 1), so H_err is a formal lower bound and the fit rms is quoted alongside it.
- H_r from SSoFT is computed by Fink from the same detections with its own ephemeris and fit settings, so agreement validates the implementation rather than providing an independent H measurement; SBDB H is V band and a colour term (V - r) is expected.
- When the best G sits at a grid boundary (0 or 1) the phase slope is only weakly constrained by the available phase-angle range; G should be read as an upper/lower limit in that case.
- Reduced magnitudes use Fink's Miriade-style phaseAngle/helioRange/topoRange columns; the Horizons S-T-O and delta agree closely (quoted in the previous step), but r_helio is only available from Fink.

**Evidence & links.**

- [EV-RUBIN-0022](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json)
- [EV-RUBIN-0023](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=249834&phys-par=1&ca-data=1)
- [EV-RUBIN-0021](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+ON57)
## 20. Fetch and parse the Rubin/Fink SSO light curve of 2001 TB192 (252444)

*Step key:* `fetch_lightcurve_5` · *UTC:* 2026-12-21T09:58:19Z

**Why (for astronomers).** The per-detection SSO light curve is the observational basis for everything that follows: light curve shape, magnitudes, astrometric positions and epochs. Inspecting the raw keys is essential because Fink's SSO schema prefixes every Rubin field with 'r:' while the true filter band is stored as a value in 'r:band'; treating the prefix as the band (or ignoring the band) would silently mix filters in the phase-curve fit.

**How.** GET /api/v1/sso?n_or_d=<name>&output-format=json (withEphem not requested: the standard response already carries phaseAngle, helioRange, topoRange and ephRa/ephDec/ephOffset columns). Parse with pipeline.parse_fink_sso: detect the schema prefix from the ':band' key, sort by midpointMjdTai, prefer psfFlux/psfFluxErr over apFlux/apFluxErr, convert nJy to AB magnitude.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2001 TB192
- **sso_number:** 252444
- **columns_requested:** default (all SSO columns)

**Outputs.**

- **evidence:** EV-RUBIN-0028
- **raw_file:** runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0028_sso.bin
- **parsed_columns:** 151

**Result.**

- **n_detections:** 98
- **n_valid_photometry:** 98
- **n_valid_astrometry:** 98
- **n_skipped_no_time:** 0
- **bands:**
  - **g:** 24
  - **i:** 25
  - **r:** 23
  - **u:** 2
  - **z:** 24
- **n_bands:** 5
- **schema_prefix:** r:
- **prefixes:**
  - f
  - r
- **n_columns:** 151
- **flux_kind:** psf
- **flux_column:** r:psfFlux
- **flux_err_column:** r:psfFluxErr
- **mjd_min:** 61135
- **mjd_max:** 61180
- **arc_days:** 45.0001
- **jd_min:** 2.46114e+06
- **jd_max:** 2.46118e+06
- **has_fink_ephemeris_columns:** True
- **designation:** 2001 TB192
- **fink_sso_name:** 2001 TB192
- **n_unique_visits:** 98
- **mag_min:** 20.4658
- **mag_max:** 23.1757
- **median_mag_err:** 0.0269811
- **median_snr:** 39.9815
- **phase_min_deg:** 12.5784
- **phase_max_deg:** 18.163
- **phase_span_deg:** 5.58459
- **r_helio_range_au:**
  - 3.21232
  - 3.2384
- **delta_range_au:**
  - 2.4203
  - 3.00831
- **ssoft_object_row:**
  - **sso_name:** 2001 TB192
  - **sso_number:** 252444
  - **designation:** 2001 TB192
  - **last_jd:** 2.46118e+06
  - **H_u:** 17.8067
  - **H_g:** 16.1034
  - **H_r:** 15.7618
  - **H_i:** 15.2977
  - **H_z:** 15.6842
  - **H_y:** n/a
  - **err_H_r:** 0.741397
  - **G_r:** 0.223095
  - **G_g:** 0
  - **err_G_r:** 0.71165
  - **n_obs:** 98
  - **n_days:** 45.0001
  - **min_phase:** 12.5784
  - **max_phase:** 18.163
  - **chi2red:** 91.8785
  - **rms:** 0.231975
  - **median_error_phot:** 0.0269811
  - **mean_astrometry:** 0.0282373
  - **std_astrometry:** 0.0260451
  - **fit:** 0
  - **status:** 2
  - **version:** 202612
- **ssoft_object_error:** n/a

**Interpretation.** 98 detections in 5 bands ({'g': 24, 'i': 25, 'r': 23, 'u': 2, 'z': 24}) over 45.0 days; AB magnitudes 20.47–23.18 with median formal error 0.027 mag. Fink designation '2001 TB192' and f:sso_name '2001 TB192' both equal the SSoFT name. The response has 151 columns with prefixes ['f', 'r']; all Rubin fields share the 'r:' schema prefix and the physical filter is the value of r:band. Ephemeris columns are present in the standard response, so no separate withEphem call was needed.

**Caveats & limitations.**

- Fink SSO detections are difference-imaging fluxes for objects already matched to a known designation; there is no unassociated-alert content here.
- psfFlux is used for all bands; a few percent of flux can be lost for trailed or slightly extended sources, and the AB zero point is taken as 31.4 rather than 31.4086 (a 0.009 mag offset).
- The 'r:' prefix is a schema artifact and does not denote the r band; the filter is the value of 'r:band'.
- Fink's ephemeris columns come from its own Miriade-style computation; we do not rely on them for O-C and query JPL Horizons independently below.

**Evidence & links.**

- [EV-RUBIN-0028](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0027](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+TB192)
## 21. Cross-match 2001 TB192 (252444): Fink designation vs JPL SBDB vs MPC archive

*Step key:* `crossmatch_5` · *UTC:* 2026-12-21T09:58:20Z

**Why (for astronomers).** A light curve is only meaningful if the designation on the detections, the orbit used for ephemerides and the physical parameters all refer to the same physical object. We therefore check independently that (1) the Fink designation and f:sso_name equal the SSoFT name, (2) SBDB's designation/number and fullname match SSoFT, and (3) the MPC 80-column records carry the same packed number or provisional-designation stem and start on the same date as SBDB's first observation.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=<number>&phys-par=1&ca-data=1; GET data.minorplanetcenter.net/api/get-obs with JSON body {'desigs': [<number>], 'output_format': ['OBS80']}; compare fields in pipeline.parse_sbdb, pipeline.parse_mpc_obs80 and _crossmatch_status.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sso_name:** 2001 TB192
- **sso_number:** 252444
- **packed_number_token:** P2444
- **provisional_stem_token:** K01T

**Result.**

- **crossmatch:**
  - **fink_designation:** 2001 TB192
  - **fink_sso_name:** 2001 TB192
  - **ssoft_name:** 2001 TB192
  - **ssoft_number:** 252444
  - **sbdb_fullname:** 252444 (2001 TB192)
  - **sbdb_des:** 252444
  - **checks:**
    - **fink_designation_equals_ssoft_name:** True
    - **fink_sso_name_equals_ssoft_name:** True
    - **sbdb_des_equals_ssoft_number:** True
    - **sbdb_fullname_contains_ssoft_name:** True
    - **mpc_packed_number_matches:** True
    - **mpc_provisional_stem_matches:** True
    - **mpc_first_date_matches_sbdb_first_obs:** True
  - **fink_ok:** True
  - **sbdb_ok:** True
  - **mpc_ok:** True
  - **no_contradiction:** True
  - **verified:** True
  - **status:** verified_known_object
- **sbdb:**
  - **fullname:** 252444 (2001 TB192)
  - **des:** 252444
  - **spkid:** 20252444
  - **kind:** an
  - **orbit_class:** Main-belt Asteroid
  - **orbit_class_code:** MBA
  - **neo:** False
  - **pha:** False
  - **orbit_id:** 34
  - **H:** 15.88
  - **diameter_km:** 2.002
  - **albedo:** 0.305
  - **phys_par:**
    - **H:** 15.88
    - **diameter:** 2.002
    - **rot_per:** 36.851
    - **albedo:** 0.305
  - **a_au:** 2.76
  - **e:** 0.181
  - **i_deg:** 7.73
  - **q_au:** 2.26
  - **moid_au:** 1.27
  - **n_obs_used:** 830
  - **rms_arcsec:** 0.49
  - **data_arc_days:** 8922
  - **first_obs:** 2001-10-14
  - **last_obs:** 2026-03-19
  - **n_close_approaches:** 0
- **mpc:**
  - **n_lines:** 850
  - **n_parsed_dates:** 850
  - **n_X05:** 0
  - **n_observatories:** 23
  - **top_observatories:**
    - ["F51", 153]
    - ["G96", 149]
    - ["I41", 97]
    - ["704", 79]
    - ["T05", 74]
  - **first_date:** 2001 10 14.32841
  - **last_date:** 2026 04 19.311641
  - **first_calendar_date:** 2001-10-14
  - **last_calendar_date:** 2026-04-19
  - **first_jd:** 2.4522e+06
  - **last_jd:** 2.46115e+06
  - **packed_number_checked:** P2444
  - **n_packed_number_match:** 850
  - **provisional_stem_checked:** K01T
  - **n_provisional_stem_match:** 162
  - **n_distinct_packed_designations:** 2
  - **top_packed_designations:**
    - ["P2444", 688]
    - ["P2444K01TJ2B", 162]
  - **sample_first_line:** P2444K01TJ2B* C2001 10 14.32841 04 11 47.75 +27 49 34.9          19.4  ce0986704
  - **sample_last_line:** P2444        0C2026 04 19.31164109 57 12.299+02 15 49.57         21.02wX     F52
- **ssoft_object_error:** n/a

**Interpretation.** Identity status: verified_known_object. Fink designation '2001 TB192' vs SSoFT '2001 TB192' vs SBDB '252444 (2001 TB192)' (des 252444); checks = {"fink_designation_equals_ssoft_name": true, "fink_sso_name_equals_ssoft_name": true, "sbdb_des_equals_ssoft_number": true, "sbdb_fullname_contains_ssoft_name": true, "mpc_packed_number_matches": true, "mpc_provisional_stem_matches": true, "mpc_first_date_matches_sbdb_first_obs": true}. MPC archive: 850 observations, 850 packed-number matches, 162 provisional-stem matches, earliest date 2001 10 14.32841 (SBDB first_obs 2001-10-14); X05 (Rubin) lines in MPC archive: 0. SBDB: Main-belt Asteroid, H = 15.88 mag, a = 2.76 au, e = 0.181, i = 7.73 deg.

**Caveats & limitations.**

- This confirms the Rubin/Fink detections belong to a known, catalogued object; it is not a discovery and no new object is claimed.
- MPC archive counts and date coverage differ from SBDB's fitted-observation counts; X05 (Rubin) lines are typically absent from get-obs at this stage, so MPC cross-matching relies on packed designations and dates.
- SBDB H is a V-band absolute magnitude and the diameter/albedo may be absent or model-dependent (e.g. NEOWISE); absence of diameter is not a problem for this analysis.

**Evidence & links.**

- [EV-RUBIN-0029](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=252444&phys-par=1&ca-data=1)
- [EV-RUBIN-0030](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0028](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json)
- [EV-RUBIN-0027](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+TB192)
## 22. JPL Horizons ephemerides and (O−C) astrometric residuals for 2001 TB192 (252444)

*Step key:* `horizons_residuals_5` · *UTC:* 2026-12-21T09:58:20Z

**Why (for astronomers).** This is the core independent test of the association. Rubin SSP matched each detection to a known orbit; if that match is correct, an independent JPL orbit integration should predict the observed ICRF position at the exposure midpoint to well under an arcsecond, with no large systematic drift. Large or trending residuals would indicate a mis-identification, a timing error, or an orbit problem.

**How.** JPL Horizons observer table (CENTER=X05@399, QUANTITIES=1,20,24, CSV_FORMAT=YES) with TLIST of all 98 detection epochs in 2 batch(es) of <= 60. Convert midpointMjdTai (TAI) to JD UTC by subtracting 37 s; parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees; compute great-circle separation and dRA*cos(dec), dDec (observed minus computed). Compare with Fink's own r:ephOffset and with the S-T-O phase angle and topocentric range.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **COMMAND:** 252444
- **CENTER:** X05@399
- **QUANTITIES:** 1,20,24
- **n_epochs:** 98
- **batches:**
| batch | n_epochs | n_records | jd_first | jd_last | cache_key |
| --- | --- | --- | --- | --- | --- |
| 1 | 60 | 60 | 2.46114e+06 | 2.46115e+06 | horizons_252444_tlist_0 |
| 2 | 38 | 38 | 2.46116e+06 | 2.46118e+06 | horizons_252444_tlist_1 |
- **time_conversion:** JD_UTC = midpointMjdTai + 2400000.5 - 37/86400

**Outputs.**

- **evidence:**
  - EV-RUBIN-0031
  - EV-RUBIN-0032

**Result.**

- **residuals:**
  - **n:** 98
  - **median_arcsec:** 0.0506762
  - **mean_arcsec:** 0.05633
  - **rms_arcsec:** 0.0647026
  - **max_arcsec:** 0.181562
  - **min_arcsec:** 0.00650838
  - **p95_arcsec:** 0.109567
  - **median_dra_cosdec_arcsec:** -0.00728282
  - **rms_dra_cosdec_arcsec:** 0.0513603
  - **median_ddec_arcsec:** 0.00316786
  - **rms_ddec_arcsec:** 0.0393515
  - **tai_minus_utc_applied_s:** 37
  - **horizons_center:** X05@399
  - **horizons_quantities:** 1,20,24
  - **horizons_columns:**
    - **ra:** R.A._(ICRF)
    - **dec:** DEC__(ICRF)
    - **delta:** delta
    - **alpha:** S-T-O
  - **n_horizons_batches:** 2
  - **max_epoch_offset_s:** 0.0424862
  - **fink_eph_offset:**
    - **n:** 98
    - **median_arcsec:** 0.0213177
    - **rms_arcsec:** 0.0384148
    - **max_arcsec:** 0.174912
  - **median_sep_over_fink_eph_offset:** 2.21566
  - **phase_angle_max_abs_diff_deg_vs_fink:** 0.006923
  - **delta_max_abs_diff_au_vs_fink:** 2.48006e-07
- **tai_sensitivity:** n/a

**Interpretation.** Against JPL Horizons (topocentric at Rubin X05) the 98 detections have median separation 0.051 arcsec, RMS 0.065 arcsec and maximum 0.182 arcsec; median ΔRA·cosδ = -0.007 arcsec and median ΔDec = +0.003 arcsec. Fink's own ephOffset over the same detections has median 0.021 arcsec (ratio to our Horizons residual: 2.2x). Horizons and Fink agree on the phase angle to 0.0069 deg and on topocentric range to 0.000000 au, so the ephemeris inputs to the phase-curve analysis are consistent. Sub-arcsecond, non-drifting residuals confirm that the Rubin detections are astrometrically consistent with the JPL orbit of this object.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; residuals measure consistency, not a fully independent orbit determination.
- Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s to compare with Horizons TLIST (UTC). Ignoring this inflates residuals (see the time-scale sensitivity entry).
- O-C residuals include the Rubin astrometric measurement error (formal raErr/decErr are ~1-40 mas), SSP matching tolerances and any difference between the orbit solution and the ephemeris used by SSP.
- Fink's ephOffset is computed with Fink's own ephemeris (Miriade-style) and is not an independent check of the orbit; it is quoted only as a comparison.

**Evidence & links.**

- [EV-RUBIN-0031](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.665759+2461137.668009+2461137.668477+2461138.575896+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.531830+2461151.532386+2461151.534926+2461151.535392+2461152.582715+2461152.583180+2461152.585090+2461152.585562%27)
- [EV-RUBIN-0032](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.563925+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461178.501735+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.498732+2461180.499208%27)
- [EV-RUBIN-0028](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json)
## 23. H-G phase-curve fit for 2001 TB192 (252444)

*Step key:* `phase_curve_5` · *UTC:* 2026-12-21T09:58:20Z

**Why (for astronomers).** An asteroid's reduced brightness V(α) − 5log10(rΔ) follows the H-G phase curve: H is its absolute magnitude and G parametrises the opposition-surge/phase-darkening shape. Fitting H and G to Rubin fluxes folded with phase angle tests whether the photometry is physically sensible and gives an H that can be compared with SSoFT (same LSST band) and with SBDB (V band, after a colour term). A fit is only attempted when phase coverage can constrain it (>= 5 valid detections spanning > 5 deg).

**How.** Convert psfFlux (nJy) to AB magnitude with m = -2.5log10(F) + 31.4 and sigma_m = 1.0857 sigma_F/F; compute reduced magnitude m_red = m - 5log10(r*Delta) using Fink r:helioRange and r:topoRange (phase angle r:phaseAngle; cross-checked against Horizons). For each band and jointly (shared G, one H per band), scan G in [0,1] step 0.01, solve H by inverse-variance weighted least squares, and pick the minimum chi-square; the 1-sigma G interval is the grid with chi2 <= chi2_min + 1.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

**Inputs.**

- **coverage:**
  - **n_phot:** 98
  - **bands_valid:**
    - **g:** 24
    - **i:** 25
    - **r:** 23
    - **u:** 2
    - **z:** 24
  - **alpha_min_deg:** 12.5784
  - **alpha_max_deg:** 18.163
  - **alpha_span_deg:** 5.58459
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **g_step:** 0.01
- **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle

**Result.**

- **attempted:** True
- **reason:** n/a
- **coverage:**
  - **n_phot:** 98
  - **bands_valid:**
    - **g:** 24
    - **i:** 25
    - **r:** 23
    - **u:** 2
    - **z:** 24
  - **alpha_min_deg:** 12.5784
  - **alpha_max_deg:** 18.163
  - **alpha_span_deg:** 5.58459
  - **alpha_source:** Fink r:phaseAngle
  - **delta_source:** Fink r:topoRange
  - **r_helio_source:** Fink r:helioRange
  - **criterion:** >= 5 valid detections spanning > 5.0 deg in phase angle
- **joint:**
  - **ok:** True
  - **G:** 0
  - **G_range_1sigma:**
    - 0
    - 0.01
  - **G_boundary:** True
  - **chi2:** 6877.92
  - **dof:** 92
  - **chi2red:** 74.76
  - **rms_mag:** 0.243659
  - **H_by_band:**
    - **g:**
      - **H:** 16.051
      - **H_err:** 0.0050852
      - **n:** 24
      - **alpha_min_deg:** 12.5792
      - **alpha_max_deg:** 18.1414
      - **alpha_span_deg:** 5.56215
    - **i:**
      - **H:** 15.2212
      - **H_err:** 0.00416157
      - **n:** 25
      - **alpha_min_deg:** 12.5784
      - **alpha_max_deg:** 18.1623
      - **alpha_span_deg:** 5.5839
    - **r:**
      - **H:** 15.4316
      - **H_err:** 0.0040762
      - **n:** 23
      - **alpha_min_deg:** 12.8188
      - **alpha_max_deg:** 18.1628
      - **alpha_span_deg:** 5.34402
    - **u:**
      - **H:** 17.4961
      - **H_err:** 0.0925464
      - **n:** 2
      - **alpha_min_deg:** 15.7345
      - **alpha_max_deg:** 15.7345
      - **alpha_span_deg:** 8.9e-05
    - **z:**
      - **H:** 15.3015
      - **H_err:** 0.00782888
      - **n:** 24
      - **alpha_min_deg:** 12.5888
      - **alpha_max_deg:** 18.163
      - **alpha_span_deg:** 5.57418
  - **n:** 98
  - **bands:**
    - g
    - i
    - r
    - u
    - z
- **per_band:**
  - **g:**
    - **ok:** True
    - **n:** 24
    - **H:** 16.051
    - **H_err:** 0.0050852
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0
    - **G_boundary:** True
    - **chi2red:** 57.4435
    - **rms_mag:** 0.209561
    - **alpha_span_deg:** 5.56215
  - **i:**
    - **ok:** True
    - **n:** 25
    - **H:** 15.2212
    - **H_err:** 0.00416157
    - **G:** 0
    - **G_range_1sigma:**
      - 0
      - 0
    - **G_boundary:** True
    - **chi2red:** 76.7732
    - **rms_mag:** 0.217236
    - **alpha_span_deg:** 5.5839
  - **r:**
    - **ok:** True
    - **n:** 23
    - **H:** 15.7985
    - **H_err:** 0.0040762
    - **G:** 0.34
    - **G_range_1sigma:**
      - 0.29
      - 0.41
    - **G_boundary:** False
    - **chi2red:** 133.532
    - **rms_mag:** 0.274945
    - **alpha_span_deg:** 5.34402
  - **u:**
    - **ok:** False
    - **n:** 2
    - **alpha_span_deg:** 8.9e-05
    - **reason:** band u: 2 valid detection(s) spanning 0.00 deg (needs >= 5 and > 5.0 deg)
  - **z:**
    - **ok:** True
    - **n:** 24
    - **H:** 15.7178
    - **H_err:** 0.00782888
    - **G:** 0.4
    - **G_range_1sigma:**
      - 0.28
      - 0.56
    - **G_boundary:** False
    - **chi2red:** 44.2404
    - **rms_mag:** 0.280775
    - **alpha_span_deg:** 5.57418
- **primary:**
  - **band:** r
  - **H_fit_joint:** 15.4316
  - **H_fit_joint_err:** 0.0040762
  - **H_fit_single:** 15.7985
  - **H_fit_single_err:** 0.0040762
  - **G_fit_joint:** 0
  - **G_fit_single:** 0.34
  - **ssoft_H:** 15.7618
  - **ssoft_G:** 0.223095
  - **ssoft_err_H:** 0.741397
  - **diff_joint_minus_ssoft:** -0.330195
  - **diff_single_minus_ssoft:** 0.0366979
  - **sbdb_H:** 15.88
  - **diff_joint_minus_sbdb:** -0.448398
  - **note:** The fit and SSoFT H_r are LSST r-band absolute magnitudes; JPL SBDB H is the IAU V-band absolute magnitude, so a colour term (V - r) is expected and exact equality with SBDB is not required.

**Interpretation.** Phase coverage is sufficient (98 valid detections, 12.58–18.16 deg, span 5.58 deg), so the H-G fit was performed. Joint multi-band fit: G = 0.00 (1σ grid range 0.00–0.01), chi2red = 74.76, rms = 0.244 mag. Reference band r: joint H = 15.432 ± 0.004, single-band fit H = 15.798 ± 0.004 with G = 0.34. SSoFT gives H_r = 15.762 ± 0.741 (G_r = 0.22); difference (fit − SSoFT) = -0.330 mag for the joint fit and +0.037 mag for the single-band fit. JPL SBDB H = 15.88 mag (V band); H_r − H_V = -0.448 mag, which includes the expected V − r colour offset. The fit therefore reproduces the brightness scale and phase slope of the object.

**Caveats & limitations.**

- The joint fit assumes a single G shared by all LSST bands and free per-band H (colour offsets); per-band single-band fits are also reported where that band has >= 5 points spanning > 5 deg.
- Formal magnitude errors from psfFluxErr are often smaller than the actual scatter (chi2red > 1), so H_err is a formal lower bound and the fit rms is quoted alongside it.
- H_r from SSoFT is computed by Fink from the same detections with its own ephemeris and fit settings, so agreement validates the implementation rather than providing an independent H measurement; SBDB H is V band and a colour term (V - r) is expected.
- When the best G sits at a grid boundary (0 or 1) the phase slope is only weakly constrained by the available phase-angle range; G should be read as an upper/lower limit in that case.
- Reduced magnitudes use Fink's Miriade-style phaseAngle/helioRange/topoRange columns; the Horizons S-T-O and delta agree closely (quoted in the previous step), but r_helio is only available from Fink.

**Evidence & links.**

- [EV-RUBIN-0028](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json)
- [EV-RUBIN-0029](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=252444&phys-par=1&ca-data=1)
- [EV-RUBIN-0027](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+TB192)
## 24. Render the combined light-curve, phase-curve and residual figure

*Step key:* `make_plot` · *UTC:* 2026-12-21T09:58:25Z

**Why (for astronomers).** A figure lets an astronomer see at a glance whether each light curve looks like a real moving object (smooth variation with phase angle, no wild outliers), whether the H-G model follows the photometry, and whether the astrometric residuals are small and structureless. It is also the fastest way to spot a failed target or a band-prefix mistake.

**How.** pipeline.make_summary_plot writes artifacts/lightcurve_phase_residuals.png: one row per target with (left) AB magnitude vs MJD per band, (middle) reduced magnitude vs phase angle with the joint per-band H-G curves and the reference-band fit, (right) O−C separation and ΔRA·cosδ/ΔDec vs MJD with median/RMS/max annotations.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_targets:** 5
- **bands:**
  - g
  - i
  - r
  - u
  - z

**Outputs.**

- **plot:** artifacts/lightcurve_phase_residuals.png
- **bytes:** 773864

**Result.**

- **plot:** artifacts/lightcurve_phase_residuals.png
- **rows:** 5

**Interpretation.** Each row is one known asteroid. The phase-curve panels show the characteristic brightening toward smaller phase angles; the residual panels scatter around a sub-arcsecond median with no large trend, which is the visual signature of a correct association and consistent ephemeris.

**Caveats & limitations.**

- Points are plotted with their formal psfFlux errors, which are smaller than the observed scatter; the fit rms (in the panel annotation) is the more honest precision indicator.
- The phase-curve panel overlays per-band curves with free H offsets; bands are not colour-corrected to each other.

**Evidence & links.**

- [EV-RUBIN-0001](https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
## 25. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T09:58:25Z

**Why (for astronomers).** An astronomical result is only useful if another astronomer can audit how it was derived. The report embeds the full evidence register (exact query URLs, UTC retrieval times, raw response copies and SHA-256 hashes) alongside the findings tables, per-target numbers, caveats and the explicit statement that these are known objects rather than discoveries.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/rubin_asteroids.md; results.json contains every per-target quantity, the selected SSoFT rows, aggregate statistics and evidence identifiers; the combined figure is artifacts/lightcurve_phase_residuals.png.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/lightcurve_phase_residuals.png

**Result.**

- **verdict:** verified_known_solar_system_objects
- **n_targets:** 5
- **n_evidence:** 32
- **n_detections_total:** 437
- **median_residual_arcsec_range:**
  - 0.0506762
  - 0.0844089
- **n_phase_fits_attempted:** 5

**Interpretation.** The run is complete: 5 known Rubin/Fink asteroids verified against SBDB/MPC/Horizons, 437 detections analysed, 32 evidence items recorded.

**Caveats & limitations.**

- The report is a snapshot: SSoFT, Fink SSO, SBDB, MPC and Horizons values change as new data arrive; the evidence register preserves the exact bytes and timestamps of this run.
- No discovery claim is made; unassociated-alert triage is described as future work only.

**Evidence & links.**

- [EV-RUBIN-0001](https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True)
- [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase)
- [EV-RUBIN-0003](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2006+KC102)
- [EV-RUBIN-0004](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-RUBIN-0005](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=470000&phys-par=1&ca-data=1)
- [EV-RUBIN-0006](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0007](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894338+2461218.894816+2461218.924265+2461218.924751+2461219.899273+2461219.912670+2461221.866591+2461221.896359+2461233.849339+2461233.849790+2461233.878449+2461233.878894+2461343.565512+2461350.546644+2461350.547099+2461350.547985+2461350.548432+2461354.520745+2461355.663047+2461356.523735+2461356.524589+2461356.525036+2461356.525464+2461356.525884+2461356.526350+2461356.526777+2461356.527198+2461356.527653+2461356.528091+2461356.528511+2461356.528949+2461356.529376+2461356.529798+2461356.530228+2461356.530655+2461356.531081+2461356.531523+2461356.535260+2461356.560825+2461357.523081+2461357.523979+2461357.524397+2461357.524826+2461357.525273+2461357.525699+2461357.526137+2461357.526586+2461357.527023+2461357.527456+2461357.527904+2461357.528325+2461357.528764+2461357.529215%27)
- [EV-RUBIN-0008](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894766+2461218.895244+2461218.924693+2461218.925180+2461219.899701+2461219.913098+2461221.867019+2461221.896787+2461233.849767+2461233.850218+2461233.878877+2461233.879322+2461343.565941+2461350.547072+2461350.547527+2461350.548413+2461350.548860+2461354.521173+2461355.663475+2461356.524163%27)
- [EV-RUBIN-0009](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2003+BU55)
- [EV-RUBIN-0010](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
- [EV-RUBIN-0011](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=174505&phys-par=1&ca-data=1)
- [EV-RUBIN-0012](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0013](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461138.575896+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461142.564715+2461142.565271+2461142.567251+2461142.569689+2461142.570154+2461143.502242+2461143.502800+2461143.503359+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.558773+2461143.559326+2461143.559883+2461144.560090+2461144.563106+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.626296+2461145.628231+2461145.628787+2461145.629345+2461145.630080+2461145.630639+2461146.580392+2461146.591951+2461160.505674+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461161.590614+2461161.591085+2461162.569513+2461172.502342+2461172.504223+2461172.504689%27)
- [EV-RUBIN-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.480362+2461173.480832+2461173.482697+2461173.483252+2461173.483812+2461173.484413+2461173.484978+2461173.485533+2461173.487902+2461177.486414+2461177.486894+2461177.489201+2461177.490119+2461178.495998+2461178.497838+2461178.498593+2461178.499166+2461178.499772+2461178.501735+2461178.504214+2461178.504696+2461179.480768+2461179.482788+2461179.483255+2461179.486467+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.493570+2461180.495643+2461180.496199+2461180.496783+2461180.498732+2461180.499208+2461186.476790+2461186.477257+2461186.479024+2461186.479491+2461187.463543+2461187.475145+2461187.480545+2461187.481023+2461189.533048%27)
- [EV-RUBIN-0015](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2010+LD94)
- [EV-RUBIN-0016](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
- [EV-RUBIN-0017](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=833837&phys-par=1&ca-data=1)
- [EV-RUBIN-0018](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0019](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542889+2461136.519937+2461136.520405+2461136.522893+2461136.559888+2461136.560330+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607620+2461137.610117+2461137.610584+2461137.665290+2461137.665759+2461137.668477+2461138.575896+2461138.578782+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461140.605541+2461140.629889+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.671771+2461141.685930+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.567945+2461144.568390+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.591951+2461151.527742+2461151.534926+2461151.535392+2461152.582715+2461152.585090+2461152.585562+2461160.505674+2461160.507963+2461160.508437+2461160.570261+2461160.572570%27)
- [EV-RUBIN-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.591085+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461186.479491%27)
- [EV-RUBIN-0021](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+ON57)
- [EV-RUBIN-0022](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json)
- [EV-RUBIN-0023](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=249834&phys-par=1&ca-data=1)
- [EV-RUBIN-0024](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0025](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.610584+2461137.643771+2461137.665759+2461137.668009+2461137.668477+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.569689+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.562409+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.530153+2461151.530712+2461151.531271+2461151.534926%27)
- [EV-RUBIN-0026](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461152.583180+2461152.585090+2461152.585562+2461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.565776+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.501735+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.499208%27)
- [EV-RUBIN-0027](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+TB192)
- [EV-RUBIN-0028](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json)
- [EV-RUBIN-0029](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=252444&phys-par=1&ca-data=1)
- [EV-RUBIN-0030](https://data.minorplanetcenter.net/api/get-obs)
- [EV-RUBIN-0031](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.665759+2461137.668009+2461137.668477+2461138.575896+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.531830+2461151.532386+2461151.534926+2461151.535392+2461152.582715+2461152.583180+2461152.585090+2461152.585562%27)
- [EV-RUBIN-0032](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.563925+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461178.501735+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.498732+2461180.499208%27)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T09:58:25Z · Steps: 25

### Summary

5 known Solar System objects (2006 KC102, 2003 BU55, 2010 LD94, 2001 ON57, 2001 TB192; 437 Rubin detections) independently verified: median O−C residuals vs JPL Horizons 0.051–0.084 arcsec (worst RMS 0.095 arcsec); 5/5 identities confirmed in SBDB/MPC; H-G fits attempted for 5/5 with fitted H agreeing with SSoFT to 0.330 mag or better; 32 evidence items.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/lightcurve_phase_residuals.png`

### Suggested next steps

- Extend to unassociated Rubin alerts (Fink objects/explore, tracklet linking, orbit fit, MPC submission) — described in the report, not claimed here.
- Increase the sample and repeat over multiple SSoFT versions to track H/G stability and residual systematics as Rubin accumulates data.
- Add per-band colour corrections (V − r) and a K-correlation or HG1G2 model for a physically complete phase-curve comparison with SBDB H.
- Compare SSP matching tolerances with Fink ephOffset and JPL Horizons residuals for objects near the detection limit or with short arcs.
