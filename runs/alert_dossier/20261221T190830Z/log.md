# Run log — Alert-to-dossier service (Rubin/LSST alerts)

- **Project:** `alert_dossier` · **Run directory:** `runs/alert_dossier/20261221T190830Z` · **Started (UTC):** 2026-12-21T19:08:30Z
## 0. Scientific question and context

**Question.** What is already known about the sky position of the most recent Rubin/LSST alert selected by the Fink tag 'extragalactic_new_candidate': what is its epoch in UTC/TDB, is there a Gaia DR3 or Legacy Survey DR10 counterpart, is it a known exoplanet host, and which MAST observations cover it?

This project is an alert-to-dossier service for the Rubin era: starting from a Rubin/LSST alert packet (or an arbitrary sky position) it assembles, in one pass, the alert metadata, an explicit time normalisation from MJD(TAI) to UTC/TDB, the nearest Gaia DR3 and Legacy Survey DR10 sources, a check against known confirmed exoplanet hosts, and archival MAST coverage. Every archive answer is cached, hashed, cited as evidence and, when empty, recorded in the negative-evidence registry. The same code is exposed as a local HTTP API (--serve).

**Targets / inputs.**

- **mode:** alert
- **tag:** extragalactic_new_candidate
- **radius_arcsec:** 15

**Data sources.**

- Fink/LSST public API (/api/v1/tags -> Rubin alert packet)
- Gaia DR3 TAP (gaiadr3.gaia_source)
- NOIRLab Astro Data Lab TAP (ls_dr10.tractor)
- NASA Exoplanet Archive TAP (pscomppars)
- MAST CAOM API (Mast.Caom.Cone)

**Why this matters (for astronomers).** Rubin/LSST alert packets are world-public difference-image detections streamed within about a minute of the exposure. For a follow-up astronomer the first questions are always the same: when exactly was this (in a scale comparable with other archives), is there a star or galaxy at this position, is it a known planet host, and does archival time-series or imaging data already exist? This pipeline answers those questions from authoritative catalogues and records what it did not find just as carefully as what it found.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>
## 1. List the Fink/LSST alert tags and confirm the demo tag is served by the API

*Step key:* `fetch_alert_tags` · *UTC:* 2026-12-21T19:08:30Z

**Why (for astronomers).** Fink exposes curated selections ('tags') of the Rubin/LSST alert stream. Before fetching a demo alert we confirm from the broker's own tag registry that the tag we intend to use is marked as API-supported, so the demo uses a documented public endpoint rather than a guessed one, and we record what the tag is defined to select.

**How.** GET https://api.lsst.fink-portal.org/api/v1/tags; read the entry for tag 'extragalactic_new_candidate' (description and 'API support' flag).

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **endpoint:** https://api.lsst.fink-portal.org/api/v1/tags
- **requested_tag:** extragalactic_new_candidate

**Result.**

- **n_tags:** 17
- **n_api_supported:** 10
- **tag:** extragalactic_new_candidate
- **api_support:** True
- **description:** Select LSST alerts new (< 5days first apparition), bright (mag < 24), potentially extragalactic with a fading or rising rate passing the cuts
- **all_tags:**
  - early_snia_candidate
  - extragalactic_lt20mag_candidate
  - extragalactic_new_candidate
  - extragalactic_svom
  - faint_trails
  - fast_transient_gvom
  - fink_fat_sso_candidate
  - hostless_candidate
  - in_simbad
  - in_tns
  - is_solar_system
  - mdwarf_flare
  - most_likely_sn
  - remove_unlikely_transients
  - sn_near_galaxy_candidate
  - snia_in_tns
  - uniform_sample

**Interpretation.** Fink lists 17 tags, 10 of them API-supported. 'extragalactic_new_candidate' is API-supported: Select LSST alerts new (< 5days first apparition), bright (mag < 24), potentially extragalactic with a fading or rising rate passing the cuts The tag selects alerts by broker-side criteria, so membership is a selection function, not a physical classification.

**Caveats & limitations.**

- Tag definitions are maintained by Fink and may change over time.
- A tag selects alerts by broker-side cuts; membership in a tag is not a classification of the source.

**Evidence & links.**

- [EV-ALERT-0001](https://api.lsst.fink-portal.org/api/v1/tags)
- <https://lsst.fink-portal.org/>
## 2. Fetch the most recent alert for Fink tag 'extragalactic_new_candidate' and normalise its fields

*Step key:* `fetch_alert` · *UTC:* 2026-12-21T19:08:31Z

**Why (for astronomers).** The alert packet is the primary input to the dossier. Rubin alert packets are flat dictionaries whose keys carry a schema prefix: 'r:' for diaSource (difference-image) measurements, 'i:' for diaObject / previous-detection history and 'f:' for values added by the Fink broker (classifier scores, cross-match annotations). Extracting diaObjectId, diaSourceId, position, epoch, band and flux/SNR with a prefix-aware parser makes the dossier robust to the exact key naming and to alerts exported by different broker endpoints.

**How.** GET https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json; parse the first record of the returned list with a prefix-aware picker (r: -> i: -> f: -> bare); compute the AB magnitude from psfFlux (nJy) and the SNR from psfFlux/psfFluxErr if the packet carries no snr key.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **tag:** extragalactic_new_candidate
- **n:** 1
- **attempts:**
  - {"tag": "extragalactic_new_candidate", "status_code": 200, "bytes": 3815, "selected": true}

**Result.**

- **dia_object_id:** 171369954607628332
- **dia_source_id:** 171369954921152518
- **ra:** 137.315
- **dec:** 1.29951
- **ra_err_deg:** 1.56135e-05
- **dec_err_deg:** 1.73598e-05
- **midpoint_mjd_tai:** 61395.4
- **band:** i
- **psf_flux_njy:** 30216.5
- **psf_flux_err_njy:** 4043.58
- **psf_ab_mag:** 20.1994
- **psf_ab_mag_err:** 0.145294
- **ap_flux_njy:** 11926.2
- **ap_flux_err_njy:** 9327.59
- **snr:** 7.18416
- **snr_definition:** r:snr (provided in alert)
- **visit:** 2026122000541
- **detector:** 8
- **exposure_time_s:** 30
- **observation_reason:** singles_i
- **reliability:** 0.999958
- **reliability_version:** 0.3
- **extendedness:** 0.447545
- **is_dipole:** False
- **is_negative:** False
- **glint_trail:** False
- **ss_object_id:** 0
- **has_sso_association:** False
- **classifiers:**
  - **cats:**
    - **class:** 11
    - **score:** 0.785597
  - **earlySNIa:**
    - **score:** -1
  - **snnSnVsOthers:**
    - **score:** 0.765897
- **classification_scores:**
  - **cats:** 0.785597
  - **earlySNIa:** -1
  - **snnSnVsOthers:** 0.765897
- **classification_labels:**
  - **cats:** 11
- **scores_not_available:**
  - earlySNIa
- **broker_crossmatches:**
  - **gaiadr3_DR3Name:** Fail
  - **gaiadr3_VarFlag:** 0
  - **simbad_otype:** Fail
- **tags:** []
- **source_tag:** extragalactic_new_candidate
- **schema_prefixes:**
  - f
  - r
- **n_keys:** 144
- **fink_versions:**
  - **broker:** 5.0rc0
  - **science:** 9.7.0
  - **lsst_schema:** lsst.v11_2
- **field_keys:**
  - **ra:** r:ra
  - **dec:** r:dec
  - **midpointMjdTai:** r:midpointMjdTai
  - **diaObjectId:** r:diaObjectId
  - **diaSourceId:** r:diaSourceId
  - **band:** r:band
  - **psfFlux:** r:psfFlux
  - **psfFluxErr:** r:psfFluxErr
  - **apFlux:** r:apFlux
  - **snr:** r:snr
  - **ssObjectId:** r:ssObjectId

**Interpretation.** Selected alert diaSource 171369954921152518 (diaObject 171369954607628332) at RA 137.314525, Dec +1.299509 (ICRS), band i, midpointMjdTai 61395.359215 (MJD TAI), PSF flux 30216.5 nJy (~20.2 AB mag) at SNR 7.184. The alert carries no ssObjectId, so it is not associated with a known Solar System object. Fink classifier scores: cats = 0.7856, earlySNIa = -1, snnSnVsOthers = 0.7659 (not available: earlySNIa). These are probabilistic broker outputs recorded as metadata, not classifications.

**Caveats & limitations.**

- Classifier scores are probabilistic; a score of -1.0 is Fink's sentinel for 'not available'.
- psfFlux is a difference-image flux in nJy, not a calibrated total flux of a static source; the AB magnitude derived from it is approximate and ignores colour corrections.
- The alert is a single-epoch detection; reality and nature require image inspection and light-curve vetting.

**Evidence & links.**

- [EV-ALERT-0002](https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json)
- <https://lsst.fink-portal.org/>
## 3. Normalise the alert epoch from MJD(TAI) to UTC and TDB

*Step key:* `normalise_time` · *UTC:* 2026-12-21T19:08:31Z

**Why (for astronomers).** Rubin/Fink alert times (midpointMjdTai) are in MJD on the TAI scale, which has no leap seconds. Archives compare epochs in UTC (MAST, MPC, Legacy Survey mjd_min/mjd_max) or TDB (JPL Horizons, BJD ephemerides). Ignoring the 37 s TAI-UTC offset shifts the epoch and therefore any moving-object ephemeris or time-tagged match; making the conversion explicit and recording the offsets at this epoch keeps the dossier comparable with every other archive.

**How.** JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = astroscout_core.time_audit.tai_to_utc_jd(JD TAI); JD(TDB) = utc_to_tdb_jd(JD UTC); offsets from scale_offsets_seconds(JD UTC). Implemented with astropy.time.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **midpoint_mjd_tai:** 61395.4

**Result.**

- **input_scale:** MJD(TAI)
- **mjd_tai:** 61395.4
- **tai_jd:** 2.4614e+06
- **utc_jd:** 2.4614e+06
- **tdb_jd:** 2.4614e+06
- **utc_mjd:** 61395.4
- **tdb_mjd:** 61395.4
- **utc_iso:** 2026-12-21 08:36:39.205
- **tdb_iso:** 2026-12-21 08:37:48.389
- **tai_minus_utc_s:** 37
- **tt_minus_utc_s:** 69.184
- **tdb_minus_utc_s:** 69.1836
- **tdb_minus_tt_ms:** -0.402331
- **utc_minus_tai_s:** -37
- **mjd_tai_minus_mjd_utc:** 0.000428241
- **conversion:** JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = tai_to_utc_jd(JD TAI); JD(TDB) = utc_to_tdb_jd(JD UTC)  [astroscout_core.time_audit / astropy.time]

**Interpretation.** MJD(TAI) 61395.359215336 = JD(UTC) 2461395.858787095 = 2026-12-21 08:36:39.205 UTC = JD(TDB) 2461395.859587831 = 2026-12-21 08:37:48.389 TDB. At this epoch TAI - UTC = 37.000 s, TT - UTC = 69.184014 s and TDB - UTC = 69.183612 s (TDB - TT = -0.402 ms). Using the raw MJD(TAI) as if it were UTC would place the alert 37.0 s too late.

**Caveats & limitations.**

- The TDB-TT term is periodic (about 1.7 ms amplitude) and is evaluated at this epoch.
- TAI-UTC is 37 s for epochs since 2017-01-01; a future leap second would change it for later alerts.
- Calendar ISO strings are printed to millisecond precision by astropy; the JD values carry the full precision.

**Evidence & links.**

- [EV-ALERT-0003](https://www.astropy.org/)
- <https://docs.astropy.org/en/stable/time/>
## 4. Gaia DR3 (gaiadr3.gaia_source): cone search for Gaia DR3 sources (nearest optical counterpart, astrometry and RUWE)

*Step key:* `gaia_cone` · *UTC:* 2026-12-21T19:08:47Z

**Why (for astronomers).** Gaia DR3 is the most precise wide-field optical astrometric catalogue. Matching the alert position to the nearest Gaia source identifies a possible stellar counterpart and gives its parallax, proper motion, colour and RUWE - a RUWE above 1.4 would flag a poor single-star solution (possible unresolved companion or blend). Because an alert position is a difference-imaging centroid, a close Gaia star is the first thing to check when asking whether the alert is associated with a known star.

**How.** SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667)) — TOP 10 rows from gaiadr3.gaia_source within 15 arcsec (radius capped at 72 arcsec), filtered by angular separation in Python and sorted nearest-first.

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** RA 137.314525, Dec +1.299509 (ICRS)
- **radius_arcsec:** 15
- **query:** SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))

**Outputs.**

- **evidence:**
  - EV-ALERT-0004
- **link:** https://gea.esac.esa.int/archive/

**Result.**

- **status:** ok
- **n_results:** 2
- **n_matches:** 2
- **radius_arcsec:** 15
- **error:** n/a
- **negative_id:** n/a
- **nearest:**
  - **id:** 3843602001678679936
  - **ra:** 137.315
  - **dec:** 1.29947
  - **separation_arcsec:** 0.1568
  - **properties:**
    - **parallax:** 1.0885
    - **parallax_error:** 0.156551
    - **pmra:** -2.63663
    - **pmdec:** 7.99018
    - **ruwe:** 0.980669
    - **phot_g_mean_mag:** 18.2007
    - **bp_rp:** 1.9998
- **epoch_propagation:**
  - **gaia_epoch_year:** 2016
  - **gaia_epoch_jd:** 2.45739e+06
  - **dt_yr:** 10.9702
  - **ra_at_alert_epoch:** 137.314
  - **dec_at_alert_epoch:** 1.29949
  - **displacement_mas:** 92.303
  - **separation_at_alert_epoch_arcsec:** 0.1097

**Interpretation.** 2 Gaia DR3 source(s) within 15 arcsec; nearest source_id 3843602001678679936 at 0.157 arcsec (G = 18.2 mag, parallax = 1.088 +/- 0.1566 mas, pmRA = -2.637, pmDec = 7.99 mas/yr, BP-RP = 2, RUWE = 0.9807). RUWE <= 1.4 is consistent with a good single-star astrometric solution. Propagating the Gaia position from J2016.0 to the alert epoch (dt = +10.97 yr, total proper motion 92.3 mas) moves it to within 0.110 arcsec of the alert position.

**Caveats & limitations.**

- Gaia DR3 positions refer to epoch J2016.0; the J2016.0 separation is reported first, and linear proper-motion propagation to the alert epoch is given only as a secondary diagnostic (no perspective acceleration or parallax).
- The TAP query is capped at TOP 10 rows and does not order them by distance; in crowded fields the returned rows are an arbitrary subset, so the count is a lower limit and the 'nearest' is the nearest among the rows returned.
- RUWE > 1.4 is a screening flag for a poor single-star fit, not proof of a companion; some faint sources have no RUWE at all.

**Evidence & links.**

- EV-ALERT-0004
- <https://gea.esac.esa.int/archive/>
## 5. Legacy Survey DR10 (Data Lab Tractor): RA/Dec box + angular-separation search for Legacy Survey DR10 Tractor sources

*Step key:* `legacy_dr10` · *UTC:* 2026-12-21T19:08:47Z

**Why (for astronomers).** Legacy Survey DR10 provides deep griz optical coadds and Tractor source models over about 20,000 deg^2. A small positional search shows which static sources (stars, galaxies) occupy the alert position in independent imaging from an earlier epoch: the nearest Tractor source may be the quiescent host of a transient, or simply a line-of-sight field object.

**How.** select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 137.310358 and 137.318693)) and dec between 1.295343 and 1.303676 — RA/Dec box with 1/cos(dec) margin, capped at TOP 200 rows, filtered by angular separation in Python (n_results = rows returned in the box, n_matches = rows within 15 arcsec).

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** RA 137.314525, Dec +1.299509 (ICRS)
- **radius_arcsec:** 15
- **query:** select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 137.310358 and 137.318693)) and dec between 1.295343 and 1.303676

**Outputs.**

- **evidence:**
  - EV-ALERT-0005
- **link:** https://www.legacysurvey.org/viewer?ra=137.3145071&dec=1.2994699&layer=ls-dr10

**Result.**

- **status:** ok
- **n_results:** 6
- **n_matches:** 3
- **radius_arcsec:** 15
- **error:** n/a
- **negative_id:** n/a
- **nearest:**
  - **id:** 10995470819133901
  - **ra:** 137.315
  - **dec:** 1.29947
  - **separation_arcsec:** 0.1568
  - **properties:**
    - **brickname:** 1373p012
    - **objid:** 2509
    - **type:** PSF
    - **mag_g:** 19.6706
    - **mag_r:** 18.2406
    - **mag_i:** 17.4412
    - **mag_z:** 17.101
    - **flux_r:** 50.5562
    - **mjd_min:** 58146.2
    - **mjd_max:** 58923.2

**Interpretation.** 6 Tractor source(s) in the RA/Dec box and 3 within 15 arcsec; nearest ls_id 10995470819133901 at 0.16 arcsec (type PSF, g = 19.67, r = 18.24, i = 17.44, z = 17.1 mag; brick 1373p012, coadd MJD 58146.2-58923.2 UTC). A Tractor source within ~2 arcsec is a candidate quiescent counterpart/host in archival imaging, but the coadd predates the alert and cannot confirm the alert source itself.

**Caveats & limitations.**

- Data Lab TAP is slow and occasionally returns JDBC pool errors; the helper retries, and a failure is recorded rather than hidden.
- The query is an RA/Dec box with a 1/cos(dec) margin capped at TOP 200 rows, then filtered by angular separation in Python; in very crowded fields the cap could omit sources.
- Tractor photometry is forward-modelled and handles blending, but bright-star artefacts and low-S/N faint sources remain; the coadds are static imaging from an earlier epoch, not contemporaneous with the alert.
- Legacy Survey is static imaging over about 20,000 deg^2; no match may simply mean the field is outside the footprint.

**Evidence & links.**

- EV-ALERT-0005
- <https://www.legacysurvey.org/viewer?ra=137.3145071&dec=1.2994699&layer=ls-dr10>
## 6. NASA Exoplanet Archive (pscomppars): cone search for known confirmed exoplanet hosts (pscomppars)

*Step key:* `exoplanet_host` · *UTC:* 2026-12-21T19:08:47Z

**Why (for astronomers).** The NASA Exoplanet Archive's pscomppars table is the authoritative list of confirmed exoplanets and their host-star positions. A cone query checks whether the alert position coincides with a known planetary system, which would be immediately relevant for transit/TTV or stellar-flare interpretations; an empty result is an honest non-detection recorded in the negative-evidence registry.

**How.** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667)) — ADQL CONTAINS/CIRCLE cone on pscomppars (confirmed planets; stored coordinates are host-star positions).

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **cone_centre:** RA 137.314525, Dec +1.299509 (ICRS)
- **radius_arcsec:** 15
- **query:** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))

**Outputs.**

- **evidence:**
  - EV-ALERT-0006
- **link:** https://exoplanetarchive.ipac.caltech.edu/

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 15
- **error:** n/a
- **negative_id:** NEG-ALERT-0001

**Interpretation.** No confirmed planet in pscomppars within 15 arcsec of RA 137.314525, Dec +1.299509 (ICRS): the alert position is not a known confirmed-planet system in the archive (unconfirmed candidates and planets outside the cone are not probed). Recorded in the negative-evidence registry.

**Caveats & limitations.**

- pscomppars stores host-star coordinates, not planet positions.
- Parameters are literature composites that change over time; the retrieval timestamp is in the evidence record.
- No match means no confirmed planet in this cone, not that the star has no planets (unconfirmed candidates are not in pscomppars).
- The empty result is recorded in the negative-evidence registry with the search centre, radius, epoch/date and a completeness note. Negative-evidence id: NEG-ALERT-0001.

**Evidence & links.**

- EV-ALERT-0006
- <https://exoplanetarchive.ipac.caltech.edu/>
## 7. MAST observations (CAOM cone): CAOM cone search for archival observation coverage

*Step key:* `mast_coverage` · *UTC:* 2026-12-21T19:08:47Z

**Why (for astronomers).** MAST hosts TESS, Kepler, JWST, Hubble and other mission data. A CAOM cone query lists every archival observation whose footprint overlaps the alert position and summarises which missions have looked there, telling a follow-up astronomer whether time-series or imaging data already exist for this field.

**How.** {"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 137.3145254741, "dec": 1.2995094105, "radius": 0.004166666666666667}} — Service used: Mast.Caom.Cone. Rows are CAOM observations whose footprint overlaps the cone; 'n_results'/'n_matches' count every row returned. 'nearest' is the observation whose field centre (s_ra/s_dec) lies closest to the alert position; wide-field images can have centres far away. 'examples' lists the nearest distinct observations.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **cone_centre:** RA 137.314525, Dec +1.299509 (ICRS)
- **radius_arcsec:** 15
- **query:**
  - **service:** Mast.Caom.Cone
  - **format:** json
  - **params:**
    - **ra:** 137.315
    - **dec:** 1.29951
    - **radius:** 0.00416667

**Outputs.**

- **evidence:**
  - EV-ALERT-0007
- **link:** https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html

**Result.**

- **status:** ok
- **n_results:** 72
- **n_matches:** 72
- **radius_arcsec:** 15
- **error:** n/a
- **negative_id:** n/a
- **nearest:**
  - **id:** sdss_image_000308-6-0207
  - **ra:** 137.31
  - **dec:** 1.32025
  - **separation_arcsec:** 76.3825
  - **properties:**
    - **obs_collection:** SDSS
    - **instrument_name:** SDSS Camera
    - **target_name:** 000308-6-0207
    - **t_exptime:** 53.9075
    - **proposal_id:** N/A
    - **dataproduct_type:** image
- **by_collection:**
  - ["SWIFT", 47]
  - ["GALEX", 6]
  - ["HLSP", 6]
  - ["PS1", 5]
  - ["TESS", 5]
  - ["SDSS", 3]
- **examples:**
| obs_id | obs_collection | target_name | instrument_name | proposal_id | t_exptime | dataproduct_type | t_min | t_max | s_ra | s_dec | separation_arcsec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sdss_image_000308-6-0207 | SDSS | 000308-6-0207 | SDSS Camera | N/A | 53.9075 | image | 51140.5 | 51140.5 | 137.31 | 1.32025 | 76.383 |
| 00036200007 | SWIFT | MOJB0906+015 | UVOT | n/a | 203.257 | cube | 55265.5 | 55265.5 | 137.285 | 1.3431 | 188.575 |
| 00091939006 | SWIFT | SDSS090910.09+012135 | UVOT | n/a | 163.926 | cube | 56931.1 | 56931.8 | 137.299 | 1.35164 | 195.909 |

**Interpretation.** 72 MAST CAOM observation(s) have footprints overlapping the 15 arcsec cone; counts by collection: SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3. The nearest field centre is sdss_image_000308-6-0207 (SDSS, SDSS Camera) with s_ra/s_dec 76.38 arcsec from the alert position. These are archival observations of the field or target (wide-field images such as TESS FFIs or PS1 skycells often have centres far from the cone), not detections of the alert source.

**Caveats & limitations.**

- Mast.Caom.Cone returns every observation whose footprint overlaps the cone, including wide-field TESS FFIs and archival HST/JWST pointings that are not targeted at this exact position.
- Counts are observation-level rows, not unique targets, and no data products are downloaded or analysed here.
- Proprietary or pending observations may be listed but not yet available for download.

**Evidence & links.**

- EV-ALERT-0007
- <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
## 8. Assemble the alert dossier for RA 137.314525, Dec +1.299509 (ICRS)

*Step key:* `assemble_dossier` · *UTC:* 2026-12-21T19:08:47Z

**Why (for astronomers).** A dossier gathers every archive's answer for one alert into a single, auditable record: per service the status (ok / empty / failed), how many rows came back, the nearest counterpart with its angular separation, key properties and a clickable link. Presenting all archives together shows which counterparts agree, which catalogues simply do not cover this kind of source, and which queries failed.

**How.** Sort the per-service records into the standard order, summarise status counts, collect negative-evidence ids, caveats and public links.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **target:**
  - **ra:** 137.315
  - **dec:** 1.29951
  - **frame:** ICRS
  - **radius_arcsec:** 15
  - **ra_hms:** 09h09m15.49s
  - **dec_dms:** +01d17m58.2s
  - **label:** RA 137.314525, Dec +1.299509 (ICRS)
- **alert_diaSourceId:** 171369954921152518

**Result.**

- **counts:**
  - **ok:** 3
  - **empty:** 1
  - **failed:** 0
  - **total:** 4
- **nearest_matches:**
| service | id | separation_arcsec |
| --- | --- | --- |
| gaia_archive | 3843602001678679936 | 0.1568 |
| datalab | 10995470819133901 | 0.1568 |
| mast | sdss_image_000308-6-0207 | 76.3825 |
- **negatives:**
  - {"negative_id": "NEG-ALERT-0001", "service": "exoplanet_archive", "catalogue": "NASA Exoplanet Archive (pscomppars, confirmed planets)", "question": "Is the search centre within 15 arcsec of a known confirmed exoplanet host star?", "radius_arcsec": 15.0, "completeness_note": "pscomppars contains only confirmed planets with published composite parameters; unconfirmed candidates (TESS TOI, Kepler KOI) and hosts not yet in the archive are not included, and the stored coordinates are host-star posit
- **links:**
  - **fink_portal:** https://lsst.fink-portal.org/
  - **gaia_archive:** https://gea.esac.esa.int/archive/
  - **legacysurvey_viewer:** https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10
  - **exoplanet_archive:** https://exoplanetarchive.ipac.caltech.edu/
  - **nea_overview:** https://exoplanetarchive.ipac.caltech.edu/
  - **mast_portal:** https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html
- **dossier_table:** \| Service \| Status \| Matches / rows \| Nearest match (RA, Dec deg) \| Sep (arcsec) \| Key properties \| Link \|
\| --- \| --- \| --- \| --- \| --- \| --- \| --- \|
\| Gaia DR3 (gaiadr3.gaia_source) \| ok \| 2 / 2 \| 3843602001678679936 (137.314507, +1.299470) \| 0.16 \| parallax=1.088; parallax_error=0.1566; pmra=-2.637; pmdec=7.99; ruwe=0.9807 \| [open](https://gea.esac.esa.int/archive/) \|
\| Legacy Survey DR10 (Data Lab Tractor) \| ok \| 3 / 6 \| 10995470819133901 (137.314507, +1.299470) \| 0.16 \| brickname=1373p012; objid=2509; type=PSF; mag_g=19.67; mag_r=18.24 \| [open](https://www.legacysurvey.org/viewer?ra=137.3145071&dec=1.2994699&layer=ls-dr10) \|
\| NASA Exoplanet Archive (pscomppars) \| empty \| 0 / 0 \| — \| — \| non-detection recorded as negative evidence (NEG-ALERT-0001) \| [open](https://exoplanetarchive.ipac.caltech.edu/) \|
\| MAST observations (CAOM cone) \| ok \| 72 / 72 \| sdss_image_000308-6-0207 (137.310074, +1.320255) \| 76.38 \| collections: SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3 \| [open](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) \|

**Interpretation.** For RA 137.314525, Dec +1.299509 (ICRS) the dossier attempted 4 archive services: 3 returned at least one match, 1 responded with zero matches, 0 failed and 1 non-detection(s) were recorded in the negative-evidence registry (NEG-ALERT-0001). Alert dossier for RA 137.314525, Dec +1.299509 (ICRS), 15 arcsec cone. Gaia DR3: 2 source(s) within 15 arcsec, nearest source_id 3843602001678679936 at 0.157 arcsec (G = 18.2 mag, RUWE = 0.9807); Legacy Survey DR10: 3 Tractor source(s) within 15 arcsec, nearest ls_id 10995470819133901 at 0.16 arcsec (type PSF, r = 18.24 mag); NASA Exoplanet Archive: no confirmed planet host within 15 arcsec (negative evidence); MAST: 72 observation(s) overlap the 15 arcsec cone (SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5). 1 non-detection(s) recorded as negative evidence.

**Caveats & limitations.**

- Broker classifier scores and tags are probabilistic outputs of Fink's science modules; they are recorded as metadata and are not treated as classifications or confirmed nature.
- A classifier score of -1.0 is Fink's sentinel for a classifier that did not run or is not applicable at this epoch.
- Positional coincidence (a small separation in arcseconds) is not proof of physical association; judge each match against the astrometric uncertainties and the local source density.
- Gaia DR3 positions refer to epoch J2016.0; Legacy Survey DR10 is static coadd imaging from an earlier epoch; MAST rows are archival observations whose footprints overlap the cone, not detections of the alert source.
- Non-detections are recorded in the negative-evidence registry with their search footprints and completeness notes; an empty result reflects catalogue limits (Gaia depth, Legacy Survey footprint, confirmed-planet-only archive) rather than a failed query.
- This dossier is a cross-match and triage product: it makes no classification or discovery claim.
- Alert metadata (position, flux, time) is taken verbatim from the Fink alert payload; the PSF flux is a difference-image flux in nJy, not a calibrated total flux of a static source, and the alert is a single-epoch detection whose reality and nature require independent vetting.

**Evidence & links.**

- EV-ALERT-0004
- EV-ALERT-0005
- EV-ALERT-0006
- EV-ALERT-0007
- <https://lsst.fink-portal.org/>
- <https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10>
## 9. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T19:08:47Z

**Why (for astronomers).** A dossier is only useful if an astronomer can audit how it was derived. The report embeds the alert metadata, the time normalisation, the per-service tables, the negative-evidence registry (URLs, retrieval times, raw file paths and SHA-256 hashes) and the interpretation alongside the full evidence register.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/alert_dossier.md; results.json holds the deterministic alert, time-normalisation and per-service records; negatives.json/.md hold the negative-evidence registry.

**Outputs.**

- **report:** report.md
- **report_json:** report.json
- **evidence:** evidence.md
- **negatives:** negatives.md
- **log:** log.md
- **results:** results.json

**Result.**

- **verdict:** alert_dossier_built
- **mode:** alert
- **service_counts:**
  - **ok:** 3
  - **empty:** 1
  - **failed:** 0
  - **total:** 4
- **negative_ids:**
  - NEG-ALERT-0001
- **n_negatives:** 1

**Interpretation.** The report is self-contained: findings table, alert metadata, time normalisation, per-service tables, the negative-evidence registry and the full evidence register (exact queries, retrieval times, raw files, SHA-256 hashes) are in one document, so every statement can be traced to bytes and URLs.

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.
- Interpretation text is generated from the computed values; if the underlying archive responses change, re-run rather than editing the report.

**Evidence & links.**

- [EV-ALERT-0001](https://api.lsst.fink-portal.org/api/v1/tags)
- [EV-ALERT-0002](https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json)
- [EV-ALERT-0003](https://www.astropy.org/)
- [EV-ALERT-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29)
- [EV-ALERT-0005](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+137.310358+and+137.318693%29%29+and+dec+between+1.295343+and+1.303676)
- [EV-ALERT-0006](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json)
- [EV-ALERT-0007](https://mast.stsci.edu/api/v0/invoke)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T19:08:47Z · Steps: 9

### Summary

Alert diaSource 171369954921152518 at RA 137.314525, Dec +1.299509; UTC 2026-12-21 08:36:39.205; Alert dossier for RA 137.314525, Dec +1.299509 (ICRS), 15 arcsec cone. Gaia DR3: 2 source(s) within 15 arcsec, nearest source_id 3843602001678679936 at 0.157 arcsec (G = 18.2 mag, RUWE = 0.9807); Legacy Survey DR10: 3 Tractor source(s) within 15 arcsec, nearest ls_id 10995470819133901 at 0.16 arcsec (type PSF, r = 18.24 mag); NASA Exoplanet Archive: no confirmed planet host within 15 arcsec (negative evidence); MAST: 72 observation(s) overlap the 15 arcsec cone (SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5). 1 non-detection(s) recorded as negative evidence.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **negative-evidence registry:** `negatives.md`
- **run log:** `log.md`
- **results:** `results.json`

### Suggested next steps

- Inspect the Legacy Survey viewer cutout and the Rubin difference image at the alert position before drawing any conclusion about the source's nature.
- For a candidate stellar counterpart, check the Gaia proper-motion-propagated position and the alert centroid; for a transient, request spectroscopy or multi-epoch photometry.
- Call the local API (python run.py --serve PORT) from a broker or follow-up tool to build dossiers for new alerts on demand.
