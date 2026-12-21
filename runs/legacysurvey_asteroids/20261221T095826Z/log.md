# Run log — Legacy Survey DR10 known-object cross-match and imaging triage — WASP-39 host and (433) Eros archival search

- **Project:** `legacysurvey_asteroids` · **Run directory:** `runs/legacysurvey_asteroids/20261221T095826Z` · **Started (UTC):** 2026-12-21T09:58:26Z
## 0. Scientific question and context

**Question.** (A) Does the confirmed exoplanet host WASP-39 appear in the DESI Legacy Imaging Surveys DR10 Tractor catalog, at what position and brightness, is it the same star as the Gaia DR3 source, and do nearby sources dilute its transit depth? (B) Where was the known near-Earth asteroid (433) Eros predicted to be in DR10 bricks during 2014-2019, was any DR10 exposure actually taken while it was inside those bricks, and is there a source at the predicted positions in DR10 cutouts?

This pipeline demonstrates two archival, known-object use cases on Legacy Survey DR10 imaging and catalogs. Part A cross-matches an exoplanet host (WASP-39) against the Tractor catalog, the Tractor-Gaia DR3 cross-match table, Gaia DR3 and a Legacy Survey cutout, and quantifies blend dilution. Part B predicts the sky track of the Amor asteroid (433) Eros with JPL Horizons, intersects it with DR10 brick boundaries and Tractor exposure epochs, and searches DR10 cutouts at the predicted positions. Both parts are known-object cross-matches and triage experiments: no discovery is claimed, and non-detections are reported as such.

**Targets / inputs.**

- **part_A_host:** WASP-39
- **planet:** WASP-39 b
- **part_B_asteroid:** (433) Eros
- **survey:** Legacy Survey DR10

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars)
- NOIRLab Astro Data Lab TAP (ls_dr10.tractor, ls_dr10.bricks, ls_dr10.x1p5__tractor__gaia_dr3__gaia_source)
- ESA Gaia Archive TAP (gaiadr3.gaia_source)
- Legacy Survey viewer cutout service (layer ls-dr10, FITS cubes with TAN WCS)
- JPL Small-Body Database API (SBDB) and JPL Horizons API

**Why this matters (for astronomers).** Legacy Survey DR10 provides griz coadds and a forward-modelled Tractor catalog over ~20,000 deg^2. For a bright exoplanet host, the questions are whether the catalog position agrees with Gaia and the exoplanet archive, whether the star is saturated or masked in the coadds, and whether nearby stars blend into transit apertures. For an asteroid, the coadds are median stacks of exposures taken over years, so a moving object is only present if an exposure happened while it crossed the brick; the honest triage therefore compares the crossing epoch with the brick's actual exposure epochs before interpreting any non-detection.

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **FITS cutout WCS and photometric calibration.** The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided. <https://www.legacysurvey.org/dr10/description/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Precovery.** Precovery is finding an object in archival images taken before its discovery, using an orbit derived from later observations to predict where it was in the past. Legacy Survey and Gaia archival positions can extend asteroid arcs by years, improving orbits and occasionally revealing that a 'new' object was imaged earlier. AstroScout's Legacy Survey project demonstrates the inverse direction: predicting where a known asteroid should be in archival imaging and checking for a source there. <https://www.legacysurvey.org/>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
## 1. Resolve the exoplanet host WASP-39 in the NASA Exoplanet Archive

*Step key:* `resolve_host_nea` · *UTC:* 2026-12-21T09:58:28Z

**Why (for astronomers).** Before querying Legacy Survey we need the authoritative position of the host and the planet's transit parameters. The NASA Exoplanet Archive pscomppars row gives the host RA/Dec, V magnitude, stellar radius and transit depth; the depth is needed to translate any photometric blend into a dilution of the measured transit signal, and the position anchors every spatial cross-match that follows.

**How.** One TAP/ADQL query to the Exoplanet Archive pscomppars table: select pl_name,hostname,ra,dec,pl_orbper,pl_ratror,pl_trandep,pl_trandur,pl_rade,st_rad,st_teff,sy_vmag,sy_plx,sy_dist,sy_pmra,sy_pmdec,disc_facility,discoverymethod,pl_tranmid from pscomppars where pl_name='WASP-39 b'

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

**Inputs.**

- **ADQL:** select pl_name,hostname,ra,dec,pl_orbper,pl_ratror,pl_trandep,pl_trandur,pl_rade,st_rad,st_teff,sy_vmag,sy_plx,sy_dist,sy_pmra,sy_pmdec,disc_facility,discoverymethod,pl_tranmid from pscomppars where pl_name='WASP-39 b'

**Result.**

- **planet:** WASP-39 b
- **host:** WASP-39
- **ra_deg:** 217.327
- **dec_deg:** -3.4445
- **pl_orbper_d:** 4.05529
- **pl_trandep_percent:** 2.34348
- **pl_trandep_ppm:** 23434.8
- **pl_trandur_h:** 2.8032
- **pl_ratror:** 0.1457
- **pl_rade_rearth:** 14.3363
- **st_rad_rsun:** 0.939
- **st_teff_k:** 5485
- **sy_vmag:** 12.095
- **sy_plx_mas:** 4.64482
- **sy_dist_pc:** 213.982
- **sy_pmra_mas_yr:** -19.0528
- **sy_pmdec_mas_yr:** 0.345245
- **disc_facility:** SuperWASP

**Interpretation.** WASP-39 is the bright (V = 12.095) host of the confirmed hot Jupiter WASP-39 b (P = 4.0552941 d, transit depth 2.34348052 % = 23434.8 ppm). Its position, RA = 217.3266477 deg, Dec = -3.4444994 deg, is the centre of the 18-arcsec Tractor search box, the Gaia cone search and the Legacy Survey cutout.

**Caveats & limitations.**

- The archive row is a literature composite; different papers can differ at the few-percent level in depth and radius.
- The archive coordinates are not tied to a specific observing epoch; proper motion over the ~2014-2021 Legacy Survey baseline (~0.1 arcsec) is smaller than the Tractor-Gaia agreement checked below.

**Evidence & links.**

- [EV-LEGACY-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json)
## 2. Cross-match WASP-39 with the Legacy Survey DR10 Tractor catalog

*Step key:* `tractor_cone_search` · *UTC:* 2026-12-21T10:01:15Z

**Why (for astronomers).** The Tractor catalog is the Legacy Survey's forward-modelled source list. Finding the host in it establishes whether the bright exoplanet host is modelled, where the survey places it relative to the archive position, what its griz brightness is, and - critically for a V ~ 12 star - whether its pixels are saturated or masked. The quality flags decide whether the catalogue magnitudes can be trusted for the blend analysis.

**How.** Data Lab ADQL query of ls_dr10.tractor in an 18-arcsec RA/Dec box around the NEA position (the service's ADQL parser rejected CONTAINS(POINT(...), CIRCLE(...)), so the circular 15-arcsec selection is done in Python with the haversine formula), followed by a query for the full rows of the same box and the brick record.

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **ADQL box:** select top 100 ra, dec, ls_id, brickid, brickname, objid, type, flux_g, flux_r, flux_i, flux_z, mag_g, mag_r, mag_i, mag_z, mjd_min, mjd_max from ls_dr10.tractor where ra between 217.3216477 and 217.3316477 and dec between -3.4494994 and -3.4394994000000003
- **box half-width arcsec:** 18
- **selection radius arcsec:** 15

**Result.**

- **n_sources_in_box:** 15
- **n_sources_within_15arcsec:** 5
- **host:**
  - **ls_id:** 10995442468783549
  - **brickid:** 311080
  - **brickname:** 2174m035
  - **objid:** 1469
  - **type:** PSF
  - **ra:** 217.327
  - **dec:** -3.4445
  - **sep_arcsec:** 0.00937904
  - **mag_g:** 12.4892
  - **mag_r:** 12.0099
  - **mag_i:** 11.8894
  - **mag_z:** 11.8874
  - **flux_g:** 10099.7
  - **flux_r:** 15704.6
  - **flux_i:** 17548.6
  - **flux_z:** 17580.2
  - **ref_cat:** GE
  - **ref_id:** 3643098875168270592
  - **fracmasked_g:** 0.904602
  - **fracmasked_r:** 0.958277
  - **fracmasked_i:** 0.969144
  - **fracmasked_z:** 0.960936
  - **rchisq_g:** 121.02
  - **rchisq_r:** 28.7402
  - **rchisq_i:** 27.6241
  - **rchisq_z:** 23.5855
  - **psfdepth_r:** 0
  - **nobs_g:** 25
  - **nobs_r:** 21
  - **nobs_i:** 3
  - **nobs_z:** 20
  - **mjd_min:** 57123.2
  - **mjd_max:** 59352.3
- **sources_within_15arcsec:**
| ls_id | sep_arcsec | type | mag_g | mag_r | mag_i | mag_z | flux_r |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10995442468783549 | 0.009 | PSF | 12.489 | 12.01 | 11.889 | 11.887 | 15704.6 |
| 10995442468783634 | 7.181 | PSF | 22.611 | 21.781 | 20.335 | 19.658 | 1.94 |
| 10995442468783754 | 13.603 | PSF | 24.854 | 24.232 | 24.268 | 23.955 | 0.203 |
| 10995442468783740 | 14.301 | PSF | 26.024 | 25.159 | 24.259 | 23.801 | 0.086 |
| 10995442468783599 | 14.427 | PSF | 25.101 | 24.881 | 24.991 | 24.891 | 0.112 |
- **brick:**
  - **brickname:** 2174m035
  - **brickid:** 311080
  - **ra:** 217.427
  - **dec:** -3.5
  - **ra1:** 217.302
  - **ra2:** 217.552
  - **dec1:** -3.625
  - **dec2:** -3.375

**Interpretation.** The Tractor catalog contains the host: ls_id 10995442468783549 in brick 2174m035 lies 0.009 arcsec from the Exoplanet Archive position (essentially exact), with mag_g = 12.489, mag_r = 12.010, mag_i = 11.889, mag_z = 11.887 (Tractor AB). The r-band magnitude agrees with the archive V = 12.095 to -0.09 mag, as expected for a G/K dwarf. However, the Tractor fit is flagged: fracmasked_r = 0.958, rchisq_r = 28.7, psfdepth_r = 0.0 - the star is saturated and its core is masked, so these magnitudes are model estimates from the masked data rather than clean aperture photometry. Only 4 other Tractor sources lie within 15 arcsec, the nearest at 7.18 arcsec.

**Caveats & limitations.**

- Data Lab's ADQL implementation rejected CONTAINS(POINT('ICRS', ra, dec), CIRCLE(...)); the search used an 18-arcsec box plus an exact haversine cut at 15 arcsec, which is equivalent for this field.
- The host is saturated: fracmasked > 0.9 and rchisq 24-121 in all bands, so Tractor magnitudes of the host should be treated as approximate; Gaia and the Exoplanet Archive give more reliable host photometry.
- The Tractor reference epoch/astrometry is inherited from Gaia (ref_cat='GE'), so the Tractor-Gaia positional agreement below is not fully independent.

**Evidence & links.**

- [EV-LEGACY-0002](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+100+ra%2C+dec%2C+ls_id%2C+brickid%2C+brickname%2C+objid%2C+type%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
- [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
- [EV-LEGACY-0004](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+brickname%3D%272174m035%27)
## 3. Cross-match the Tractor counterpart with Gaia DR3 and compare positions, photometry and quality flags

*Step key:* `gaia_crossmatch` · *UTC:* 2026-12-21T10:02:06Z

**Why (for astronomers).** An exoplanet host must be identified unambiguously across catalogs before its imaging can be used for transit work. Comparing the Exoplanet Archive position, the Tractor position and the Gaia DR3 source tests the identification, reveals whether Tractor adopted Gaia astrometry, and provides Gaia's parallax, proper motion and RUWE to judge whether the host is a single star and how far away it is.

**How.** Two independent lookups: the pre-computed Data Lab table ls_dr10.x1p5__tractor__gaia_dr3__gaia_source keyed on Tractor ls_id, and a direct Gaia DR3 TAP cone search (radius 7.2 arcsec) around the NEA position. Separations are computed with the haversine formula; magnitudes and flags are compared in compare_host_records().

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **tractor_ls_id:** 10995442468783549
- **gaia_adql:** select top 20 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_variable_flag, ref_epoch from gaiadr3.gaia_source where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.002))

**Result.**

- **comparison:**
  - **ref_ra:** 217.327
  - **ref_dec:** -3.4445
  - **sep_nea_tractor_arcsec:** 0.00937904
  - **sep_nea_gaia_arcsec:** 0.00937904
  - **sep_tractor_gaia_arcsec:** 1.82875e-10
  - **gaia_source_id:** 3643098875168270592
  - **gaia_phot_g_mean_mag:** 11.8808
  - **gaia_bp_rp:** 0.964246
  - **gaia_parallax:** 4.64347
  - **gaia_parallax_error:** 0.0143529
  - **gaia_pmra:** -19.0409
  - **gaia_pmdec:** 0.437254
  - **gaia_ruwe:** 1.05946
  - **gaia_astrometric_excess_noise:** 0.0847641
  - **gaia_astrometric_excess_noise_sig:** 11.2104
  - **gaia_phot_variable_flag:** VARIABLE
  - **x1p5_distance_arcsec:** 2.04273e-10
  - **x1p5_gaia_id:** 3643098875168270592
  - **x1p5_tractor_ls_id:** 10995442468783549
  - **x1p5_vs_direct_sep_diff_arcsec:** 2.13983e-11
  - **tractor_mag_g_minus_gaia_G:** 0.60845
  - **tractor_type:** PSF
  - **tractor_ref_cat:** GE
  - **tractor_ref_id:** 3643098875168270592
  - **tractor_maskbits:** 51422
  - **tractor_fitbits:** 4323
  - **tractor_mjd_min:** 57123.2
  - **tractor_mjd_max:** 59352.3
  - **tractor_mag_g:** 12.4892
  - **tractor_mag_r:** 12.0099
  - **tractor_mag_i:** 11.8894
  - **tractor_mag_z:** 11.8874
  - **tractor_flux_g:** 10099.7
  - **tractor_flux_r:** 15704.6
  - **tractor_flux_i:** 17548.6
  - **tractor_flux_z:** 17580.2
  - **tractor_snr_g:** 6535.31
  - **tractor_snr_r:** 5432.93
  - **tractor_snr_i:** 2058.25
  - **tractor_snr_z:** 4653.4
  - **tractor_rchisq_g:** 121.02
  - **tractor_rchisq_r:** 28.7402
  - **tractor_rchisq_i:** 27.6241
  - **tractor_rchisq_z:** 23.5855
  - **tractor_fracmasked_g:** 0.904602
  - **tractor_fracmasked_r:** 0.958277
  - **tractor_fracmasked_i:** 0.969144
  - **tractor_fracmasked_z:** 0.960936
  - **tractor_anymask_g:** 66
  - **tractor_anymask_r:** 2
  - **tractor_anymask_i:** 2
  - **tractor_anymask_z:** 2
  - **tractor_allmask_g:** 0
  - **tractor_allmask_r:** 2
  - **tractor_allmask_i:** 2
  - **tractor_allmask_z:** 2
  - **tractor_nobs_g:** 25
  - **tractor_nobs_r:** 21
  - **tractor_nobs_i:** 3
  - **tractor_nobs_z:** 20
  - **tractor_psfdepth_g:** 0
  - **tractor_psfdepth_r:** 0
  - **tractor_psfdepth_i:** 0
  - **tractor_psfdepth_z:** 0
  - **tractor_psfsize_g:** 1.44153
  - **tractor_psfsize_r:** 1.30865
  - **tractor_psfsize_i:** 1.24059
  - **tractor_psfsize_z:** 1.2013
  - **tractor_gaia_phot_g_mean_mag:** 11.8808
  - **tractor_gaia_phot_bp_mean_mag:** 12.28
  - **tractor_gaia_phot_rp_mean_mag:** 11.3158
  - **tractor_photometry_masked_fraction_max:** 0.969144
  - **tractor_photometry_rchisq_max:** 121.02
  - **tractor_photometry_suspect:** True
- **gaia_row:**
  - **source_id:** 3643098875168270592
  - **ra:** 217.327
  - **dec:** -3.4445
  - **parallax:** 4.64347
  - **parallax_error:** 0.0143529
  - **pmra:** -19.0409
  - **pmdec:** 0.437254
  - **phot_g_mean_mag:** 11.8808
  - **bp_rp:** 0.964246
  - **ruwe:** 1.05946
  - **astrometric_excess_noise:** 0.0847641
  - **astrometric_excess_noise_sig:** 11.2104
  - **phot_variable_flag:** VARIABLE
  - **ref_epoch:** 2016
- **x1p5_row:**
  - **id1:** 10995442468783549
  - **ra1:** 217.327
  - **dec1:** -3.4445
  - **id2:** 3643098875168270592
  - **ra2:** 217.327
  - **dec2:** -3.4445
  - **distance:** 2.04273e-10
- **parallax_distance_pc:** 215.356

**Interpretation.** The Tractor source is exactly the Gaia DR3 source 3643098875168270592: the x1p5 table separation is 2.04e-10 arcsec and the direct Tractor-Gaia separation is 1.83e-10 arcsec, while both lie 0.009 arcsec from the Exoplanet Archive position.  Gaia gives parallax 4.643 +/- 0.014 mas (distance ~215.4 pc), G = 11.881, BP-RP = 0.964, RUWE = 1.059, astrometric excess noise 0.085 mas (significance 11.2), phot_variable_flag = 'VARIABLE'. Tractor mag_g - Gaia G = +0.608 mag, consistent with the Tractor g band and Gaia G being similar broadband filters and confirming the Tractor photometry scale despite the masked core.

**Caveats & limitations.**

- The x1p5 separation (~1e-10 arcsec) is zero because Tractor adopted Gaia astrometry (ref_cat='GE'); it confirms the identifier but is not an independent position measurement. The direct Gaia cone search is independent of Tractor.
- RUWE = 1.06 is consistent with a single star, but RUWE is a screening statistic; a close companion cannot be excluded by RUWE alone.
- Gaia phot_variable_flag = 'VARIABLE' is common for bright stars and does not by itself indicate a companion; the Exoplanet Archive transit depth is unaffected by it.

**Evidence & links.**

- [EV-LEGACY-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=select+top+20+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+phot_g_mean_mag%2C+bp_rp%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_variable_flag%2C+ref_epoch+from+gaiadr3.gaia_source+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.002%29%29)
- [EV-LEGACY-0005](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+id1%2C+ra1%2C+dec1%2C+id2%2C+ra2%2C+dec2%2C+distance+from+ls_dr10.x1p5__tractor__gaia_dr3__gaia_source+where+id1+%3D+10995442468783549)
- [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
- [EV-LEGACY-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json)
## 4. Download and parse the Legacy Survey DR10 griz cutout around WASP-39

*Step key:* `download_wasp39_cutout` · *UTC:* 2026-12-21T10:02:07Z

**Why (for astronomers).** The cutout is the imaging evidence: it shows what the survey actually recorded at the host position, with the WCS needed to locate catalog sources on the pixels and the pixel noise needed to set a detection limit. Inspecting the image also exposes artefacts (saturation, masked cores, bleeding) that catalog flags only hint at.

**How.** GET https://www.legacysurvey.org/viewer/cutout.fits?ra=...&dec=...&layer=ls-dr10&size=128; parse the FITS cube with pipeline.parse_cutout_fits (explicit 2-D TAN WCS from CTYPE/CRVAL/CRPIX/CD), map the Tractor and Gaia positions to 0-based pixels, and compute sigma-clipped sky statistics per band.

> **FITS cutout WCS and photometric calibration.** The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided. <https://www.legacysurvey.org/dr10/description/>

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

**Inputs.**

- **url:** https://www.legacysurvey.org/viewer/cutout.fits
- **ra:** 217.327
- **dec:** -3.4445
- **layer:** ls-dr10
- **size:** 128

**Result.**

- **header:**
  - **SURVEY:** LegacySurvey
  - **VERSION:** DR10
  - **BANDS:** griz
  - **NAXIS1:** 128
  - **NAXIS2:** 128
  - **NAXIS3:** 4
  - **CRVAL1:** 217.327
  - **CRVAL2:** -3.4445
  - **CRPIX1:** 64.5
  - **CRPIX2:** 64.5
  - **CD1_1:** -7.27778e-05
  - **CD1_2:** 0
  - **CD2_1:** 0
  - **CD2_2:** 7.27778e-05
  - **pixel_scale_arcsec:** 0.262
  - **fov_arcsec:**
    - 33.536
    - 33.536
- **host_pixel_xy:**
  - 63.5358
  - 63.5014
- **gaia_pixel_xy:**
  - 63.5358
  - 63.5014
- **band_statistics:**
  - **g:**
    - **sky_median_nanomaggies:** 0.000718864
    - **sky_sigma_nanomaggies:** 0.0018748
    - **depth_point_ab:** 25.4436
    - **depth_point_nanomaggies:** 0.0664598
    - **depth_pixel_ab:** 27.5702
    - **n_pixels_at_10nMgy_fill:** 42
    - **fill_bbox_xy:**
      - 51
      - 74
      - 63
      - 64
    - **image_min_nanomaggies:** -4.82352
    - **image_max_nanomaggies:** 39.8082
  - **r:**
    - **sky_median_nanomaggies:** 0.00133558
    - **sky_sigma_nanomaggies:** 0.002392
    - **depth_point_ab:** 25.1791
    - **depth_point_nanomaggies:** 0.0847942
    - **depth_pixel_ab:** 27.3057
    - **n_pixels_at_10nMgy_fill:** 79
    - **fill_bbox_xy:**
      - 53
      - 74
      - 62
      - 67
    - **image_min_nanomaggies:** -9.02477
    - **image_max_nanomaggies:** 74.4081
  - **i:**
    - **sky_median_nanomaggies:** 0.000622118
    - **sky_sigma_nanomaggies:** 0.00760367
    - **depth_point_ab:** 23.9234
    - **depth_point_nanomaggies:** 0.269543
    - **depth_pixel_ab:** 26.05
    - **n_pixels_at_10nMgy_fill:** 146
    - **fill_bbox_xy:**
      - 43
      - 90
      - 60
      - 66
    - **image_min_nanomaggies:** -1.99566
    - **image_max_nanomaggies:** 11.6756
  - **z:**
    - **sky_median_nanomaggies:** 0.0024261
    - **sky_sigma_nanomaggies:** 0.00477167
    - **depth_point_ab:** 24.4293
    - **depth_point_nanomaggies:** 0.169151
    - **depth_pixel_ab:** 26.5559
    - **n_pixels_at_10nMgy_fill:** 159
    - **fill_bbox_xy:**
      - 43
      - 83
      - 61
      - 68
    - **image_min_nanomaggies:** -9.84087
    - **image_max_nanomaggies:** 43.4182
- **bytes:** 267840

**Interpretation.** The cutout is a 128x128x4 griz cube (FOV 33.5 arcsec, 0.262 arcsec/pix) with the host at pixel (63.54, 63.50), essentially the image centre. The r-band sky noise is 0.0024 nanomaggies, giving a 5-sigma point-source depth of r = 25.18 AB mag (per-pixel 5-sigma limit r = 27.31). Each band contains a plateau of exactly 10.0 nanomaggies (79 r-band pixels, x = 53-74, y = 62-67) where the saturated core of the host is masked and filled with a constant: the star's true peak is not in the image. The host's wings are bright (tens of nanomaggies per pixel out to several arcsec), which will contaminate any simple detection or aperture measurement near it.

**Caveats & limitations.**

- The masked-core fill value of 10 nanomaggies is an artefact, not astrophysical flux; photometry of the host from this cutout is meaningless, and the cutout is used only for WCS mapping, noise/depth and neighbour inspection.
- The cutout is a coadd (median stack) over the brick's exposures; it is not a single-epoch image.
- The 5-sigma depths assume a Gaussian PSF with sigma = 2.0 pixels (FWHM ~1.3 arcsec); the true PSF varies with band and epoch.

**Evidence & links.**

- [EV-LEGACY-0007](https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128)
- [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
## 5. Search the WASP-39 cutout for sources and compare detected peaks with the Tractor catalog

*Step key:* `cutout_source_detection` · *UTC:* 2026-12-21T10:02:07Z

**Why (for astronomers).** Running an independent matched-filter source detection on the cutout checks that the imaging really contains the catalogued stars and measures how well simple peak finding performs around a saturated host. Agreement between Tractor neighbours and cutout peaks validates the WCS mapping and the photometric scale; disagreement reveals where the Tractor's joint forward model is doing better than peak detection (or vice versa).

**How.** For each band: sigma-clipped sky median and MAD noise, then a Gaussian matched filter (sigma = 2.0 pix) with a 5-sigma threshold and 3x3 local-maximum peak finding plus quadratic sub-pixel refinement (pipeline.detect_sources). Each Tractor neighbour within 15 arcsec is matched to its nearest r-band detection; a match requires <= 2 arcsec.

> **FITS cutout WCS and photometric calibration.** The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided. <https://www.legacysurvey.org/dr10/description/>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **threshold_sigma:** 5
- **sigma_psf_pix:** 2
- **match_radius_arcsec:** 2
- **n_tractor_neighbors:** 4

**Result.**

- **n_detections_per_band:**
  - **g:** 10
  - **r:** 18
  - **i:** 12
  - **z:** 21
- **r_detections_within_25arcsec:**
| x | y | sep_from_host_arcsec | snr | flux_nanomaggies | mag_ab |
| --- | --- | --- | --- | --- | --- |
| 62.57 | 59.69 | 1.03 | 40128.1 | 680.501 | 15.42 |
| 84.28 | 63.35 | 5.44 | 37521.6 | 636.3 | 15.49 |
| 101.61 | 63.81 | 9.98 | 813 | 13.788 | 19.65 |
| 112.96 | 104.04 | 16.75 | 19.9 | 0.337 | 23.68 |
| 38.81 | 115.6 | 15.11 | 14.2 | 0.242 | 24.04 |
| 52.06 | 9.88 | 14.37 | 12 | 0.203 | 24.23 |
| 59.12 | 6.72 | 14.92 | 9.3 | 0.158 | 24.5 |
| 105.18 | 103.85 | 15.19 | 8.7 | 0.147 | 24.58 |
| 120.69 | 5.61 | 21.31 | 8.6 | 0.146 | 24.59 |
| 46.47 | 8.72 | 15.03 | 7.5 | 0.128 | 24.73 |
| 65.43 | 103.06 | 10.38 | 6.8 | 0.116 | 24.84 |
| 11.93 | 89.88 | 15.18 | 6.6 | 0.112 | 24.88 |
| 75.75 | 123.5 | 16.04 | 6.4 | 0.109 | 24.91 |
| 89.21 | 123 | 16.98 | 6.3 | 0.107 | 24.93 |
| 16.27 | 110.24 | 17.42 | 6.1 | 0.103 | 24.97 |
| 48.76 | 109.73 | 12.72 | 5.7 | 0.096 | 25.04 |
| 9.39 | 117.45 | 20.03 | 5.4 | 0.092 | 25.09 |
| 102.76 | 23.13 | 14.75 | 5.1 | 0.086 | 25.16 |
- **tractor_neighbor_matches_r:**
| ls_id | tractor_sep_arcsec | tractor_mag_r | tractor_flux_r | nearest_cutout_det_sep_arcsec | nearest_cutout_det_mag_r | nearest_cutout_det_flux_r | nearest_cutout_det_snr | matched_within_2arcsec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10995442468783634 | 7.181 | 21.781 | 1.9397 | 6.369 | 15.418 | 680.501 | 40128.1 | False |
| 10995442468783754 | 13.603 | 24.232 | 0.2028 | 11.724 | 24.879 | 0.112 | 6.6 | False |
| 10995442468783740 | 14.301 | 25.159 | 0.0864 | 9.548 | 24.732 | 0.128 | 7.5 | False |
| 10995442468783599 | 14.427 | 24.881 | 0.1116 | 0.096 | 24.23 | 0.203 | 12 | True |
- **n_neighbors_matched_within_2arcsec:** 1

**Interpretation.** The matched filter finds 18 r-band peaks in the 33.5-arcsec cutout. Within 25 arcsec of the host, the brightest detection is at (62.6, 59.7), 1.0 arcsec from the host (matched-filter flux 680.5 nanomaggies, formal SNR 40128) and (84.3, 63.3), 5.4 arcsec from the host (matched-filter flux 636.3 nanomaggies, formal SNR 37522) - these peaks trace the masked core and the bright wings of the saturated host, not physical point sources. These 'detections' have enormous formal SNR because the matched filter integrates the host's bright wings; their fluxes are not physical. Of the 4 Tractor neighbours within 15 arcsec, 1 of 4 is matched by an r-band peak within 2 arcsec: 10995442468783599 (cutout r = 24.23 vs Tractor r = 24.88, peak 0.10 arcsec away). Not recovered as isolated peaks within 2 arcsec: 10995442468783634 at 7.18 arcsec (Tractor r = 21.78; nearest cutout peak 6.37 arcsec away, r = 15.42), 10995442468783754 at 13.60 arcsec (Tractor r = 24.23; nearest cutout peak 11.72 arcsec away, r = 24.88), 10995442468783740 at 14.30 arcsec (Tractor r = 25.16; nearest cutout peak 9.55 arcsec away, r = 24.73). The nearest neighbour sits on the host's bright wings, and the fainter neighbours are at or near the detection limit in the presence of the host's background gradient. This is a genuine mismatch between simple peak detection and the Tractor catalog: around a saturated star the forward-model catalog is the more reliable source list, while the cutout is best used for WCS and depth checks.

**Caveats & limitations.**

- The matched-filter detection is not designed for a saturated star: peaks on the masked-core edge and on the host's wings are artefacts, not sources.
- Tractor fluxes for the neighbours come from the joint fit; the cutout matched-filter fluxes near the host are contaminated by its wings and are not comparable.
- The WCS mapping is verified by construction (Tractor/Gaia positions land on the host's pixel centre), but no astrometric residual is measured here.

**Evidence & links.**

- [EV-LEGACY-0007](https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128)
- [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
## 6. Quantify flux contamination from nearby sources and its implication for the transit depth

*Step key:* `blend_dilution_analysis` · *UTC:* 2026-12-21T10:02:07Z

**Why (for astronomers).** Transit surveys measure a fractional flux drop in an aperture. If other stars contribute light to that aperture, the observed depth is diluted by the factor F_host / (F_host + F_blend), so the true planet-to-star area ratio is underestimated. The Tractor catalog provides jointly fitted fluxes for the host and every neighbour, letting us compute the contamination directly and decide whether dilution matters for WASP-39 b.

**How.** For each band, sum the Tractor fluxes of all sources within 15 arcsec (excluding the host), form F_host / (F_host + F_blend) and the depth correction factor (F_host + F_blend) / F_host, and repeat the sum for a 10-arcsec aperture as a proxy for a typical transit photometry aperture. Apply the r-band correction to the Exoplanet Archive transit depth.

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **max_sep_arcsec:** 15
- **aperture_radius_arcsec:** 10
- **host_ls_id:** 10995442468783549
- **neighbors:**
| ls_id | sep_arcsec | mag_r | flux_r |
| --- | --- | --- | --- |
| 10995442468783634 | 7.181 | 21.781 | 1.9397 |
| 10995442468783754 | 13.603 | 24.232 | 0.2028 |
| 10995442468783740 | 14.301 | 25.159 | 0.0864 |
| 10995442468783599 | 14.427 | 24.881 | 0.1116 |

**Result.**

- **within_15arcsec:**
  - **g:**
    - **band:** g
    - **host_flux_nanomaggies:** 10099.7
    - **host_mag_ab:** 12.4892
    - **n_neighbors:** 4
    - **blend_flux_nanomaggies:** 1.14692
    - **blend_flux_fraction:** 0.000113546
    - **total_flux_nanomaggies:** 10100.9
    - **host_fraction:** 0.999886
    - **depth_correction_factor:** 1.00011
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** n/a
  - **r:**
    - **band:** r
    - **host_flux_nanomaggies:** 15704.6
    - **host_mag_ab:** 12.0099
    - **n_neighbors:** 4
    - **blend_flux_nanomaggies:** 2.34052
    - **blend_flux_fraction:** 0.000149012
    - **total_flux_nanomaggies:** 15706.9
    - **host_fraction:** 0.999851
    - **depth_correction_factor:** 1.00015
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** n/a
  - **i:**
    - **band:** i
    - **host_flux_nanomaggies:** 17548.6
    - **host_mag_ab:** 11.8894
    - **n_neighbors:** 4
    - **blend_flux_nanomaggies:** 7.83997
    - **blend_flux_fraction:** 0.000446559
    - **total_flux_nanomaggies:** 17556.4
    - **host_fraction:** 0.999553
    - **depth_correction_factor:** 1.00045
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** n/a
  - **z:**
    - **band:** z
    - **host_flux_nanomaggies:** 17580.2
    - **host_mag_ab:** 11.8874
    - **n_neighbors:** 4
    - **blend_flux_nanomaggies:** 14.3807
    - **blend_flux_fraction:** 0.000817336
    - **total_flux_nanomaggies:** 17594.5
    - **host_fraction:** 0.999183
    - **depth_correction_factor:** 1.00082
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** n/a
- **within_10arcsec:**
  - **g:**
    - **band:** g
    - **host_flux_nanomaggies:** 10099.7
    - **host_mag_ab:** 12.4892
    - **n_neighbors:** 1
    - **blend_flux_nanomaggies:** 0.902505
    - **blend_flux_fraction:** 8.93515e-05
    - **total_flux_nanomaggies:** 10100.6
    - **host_fraction:** 0.999911
    - **depth_correction_factor:** 1.00009
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** 10
  - **r:**
    - **band:** r
    - **host_flux_nanomaggies:** 15704.6
    - **host_mag_ab:** 12.0099
    - **n_neighbors:** 1
    - **blend_flux_nanomaggies:** 1.93969
    - **blend_flux_fraction:** 0.000123496
    - **total_flux_nanomaggies:** 15706.5
    - **host_fraction:** 0.999877
    - **depth_correction_factor:** 1.00012
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** 10
  - **i:**
    - **band:** i
    - **host_flux_nanomaggies:** 17548.6
    - **host_mag_ab:** 11.8894
    - **n_neighbors:** 1
    - **blend_flux_nanomaggies:** 7.34485
    - **blend_flux_fraction:** 0.000418369
    - **total_flux_nanomaggies:** 17555.9
    - **host_fraction:** 0.999582
    - **depth_correction_factor:** 1.00042
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** 10
  - **z:**
    - **band:** z
    - **host_flux_nanomaggies:** 17580.2
    - **host_mag_ab:** 11.8874
    - **n_neighbors:** 1
    - **blend_flux_nanomaggies:** 13.7065
    - **blend_flux_fraction:** 0.000779047
    - **total_flux_nanomaggies:** 17593.9
    - **host_fraction:** 0.999221
    - **depth_correction_factor:** 1.00078
    - **max_sep_arcsec:** 15
    - **aperture_radius_arcsec:** 10
- **observed_transit_depth_percent:** 2.34348
- **dilution_corrected_depth_percent_r:** 2.34383
- **depth_change_percent:** 0.000349259
- **depth_change_ppm:** 3.49259

**Interpretation.** Within 15 arcsec there are 4 Tractor neighbours of WASP-39, the closest at 7.18 arcsec with r = 21.78 (a red object with i-z ~ 0.7). In r band their combined flux is 2.341 nanomaggies against the host's 15704.6 nanomaggies: a blend fraction of 1.490e-04 (host fraction 0.999851). The dilution correction is 1.000149, changing the 2.3435 % transit depth by only 0.00035 % (3.493 ppm) - completely negligible. The same holds in g, i and z (blend fractions 1.14e-04, 4.47e-04, 8.17e-04). WASP-39 is an isolated bright star in the Legacy Survey field; its transit depth needs no dilution correction from sources within 15 arcsec.

**Caveats & limitations.**

- The blend fractions rely on Tractor fluxes. The host's own flux is from a mostly masked, saturated PSF fit (fracmasked ~ 0.96, rchisq ~ 29-121), so the absolute host flux could be off by tens of percent; because the blend fraction is only ~1e-4, even a factor-of-two error in the host flux cannot change the conclusion.
- Only sources in the Tractor catalog within 15 arcsec are counted; sources outside 15 arcsec would enter very large apertures, but the field is sparse and the nearest beyond 15 arcsec is fainter still.
- Dilution of a transit light curve depends on the actual photometric aperture of the transit survey (TESS, WASP), not on the 15-arcsec Tractor neighbourhood; the 10-arcsec proxy shows the same negligible result.

**Evidence & links.**

- [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
- [EV-LEGACY-0007](https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128)
- [EV-LEGACY-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json)
## 7. Render the WASP-39 cutout figure

*Step key:* `make_wasp39_plot` · *UTC:* 2026-12-21T10:02:09Z

**Why (for astronomers).** A visual check of the cutout, the WCS mapping of the catalog positions and the surroundings of the host lets an astronomer see saturation artefacts and neighbours at a glance.

**How.** Two panels: griz RGB composite (i->R, r->G, g->B) and r-band cutout with arcsinh stretch; markers show the Tractor host (+), Tractor neighbours within 15 arcsec (squares, labelled by separation), the Gaia DR3 position (x) and a 15-arcsec circle.

> **FITS cutout WCS and photometric calibration.** The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided. <https://www.legacysurvey.org/dr10/description/>

**Outputs.**

- **plot:** artifacts/wasp39_cutout.png

**Result.**

- **path:** artifacts/wasp39_cutout.png
- **n_neighbor_markers:** 4

**Interpretation.** The host is centred in the cutout with its core masked (flat 10-nanomaggie fill); the neighbours are faint compared with the host's wings, consistent with the negligible blend fraction.

**Caveats & limitations.**

- The RGB stretch is chosen for display and is not photometric; the 10-nanomaggie masked-core fill appears as a bright plateau.

**Evidence & links.**

- [EV-LEGACY-0007](https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128)
## 8. Look up (433) Eros in the JPL Small-Body Database

*Step key:* `sbdb_eros` · *UTC:* 2026-12-21T10:02:09Z

**Why (for astronomers).** To decide whether a predicted asteroid should be detectable in Legacy Survey imaging we need its absolute magnitude H and phase-curve slope G, plus its size and class for context. The SBDB is JPL's authoritative record of these parameters and ties them to the orbit solution used by Horizons.

**How.** GET https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1; parse the phys_par list and orbit block.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **designation:** 433

**Result.**

- **fullname:** 433 Eros (A898 PA)
- **orbit_class:**
  - **code:** AMO
  - **name:** Amor
- **orbit_id:** 659
- **neo:** True
- **pha:** False
- **H:** 10.4
- **G:** 0.46
- **diameter_km:** 16.84
- **albedo:** 0.25
- **rot_per_h:** 5.27
- **spectral_type:** S
- **rms_arcsec:** 0.3
- **data_arc_days:** 46582
- **n_obs_used:** 9130
- **first_obs:** 1893-10-29
- **last_obs:** 2021-05-13

**Interpretation.** (433) Eros is an Amor-class near-Earth asteroid (orbit solution 659) with H = 10.4, G = 0.46, diameter 16.84 km and geometric albedo 0.25. Its well-determined orbit (RMS 0.3 arcsec over 46582 days) means Horizons positions at 2014-2019 are accurate to a small fraction of an arcsecond, so any predicted position can be trusted to far better than a Legacy Survey pixel.

**Caveats & limitations.**

- The HG magnitude is a mean phase-curve value; Eros's rotation (5.27 h, elongated shape) produces rotational light-curve variations of order 0.5-1 mag that are not modelled here.
- The predicted magnitude is a V-band magnitude; Legacy Survey r-band is close to V but not identical, and the r-band depth is used for the comparison.

**Evidence & links.**

- [EV-LEGACY-0008](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1)
## 9. Fetch the 2014-2019 sky track of (433) Eros from JPL Horizons

*Step key:* `horizons_track` · *UTC:* 2026-12-21T10:02:10Z

**Why (for astronomers).** Legacy Survey DR10 bricks were observed between 2014 and 2019 (and slightly beyond). A known asteroid can only appear in a brick's coadd if it was inside that brick when one of the brick's exposures was taken. The Horizons track tells us where Eros was at every epoch so we can intersect its path with the DR10 brick tiling.

**How.** GET https://ssd.jpl.nasa.gov/api/horizons.api with COMMAND='433', CENTER='500@399', START_TIME='2014-01-01', STOP_TIME='2019-12-31', STEP_SIZE='10d', QUANTITIES='1,20,24' (astrometric RA/Dec, Delta/deldot, S-T-O phase angle), CSV output parsed between $$SOE and $$EOE; sexagesimal RA/Dec converted to decimal degrees and dates to MJD.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **COMMAND:** 433
- **START_TIME:** 2014-01-01
- **STOP_TIME:** 2019-12-31
- **STEP_SIZE:** 10d
- **QUANTITIES:** 1,20,24

**Result.**

- **n_rows:** 220
- **mjd_first:** 56658
- **mjd_last:** 58848
- **date_first:** 2014-Jan-01 00:00
- **date_last:** 2019-Dec-31 00:00
- **ra_min_deg:** 0.049
- **ra_max_deg:** 23.7356
- **dec_min_deg:** -37.0133
- **dec_max_deg:** 62.1052
- **max_step_motion_deg_per_10d:** 23.8133
- **median_step_motion_deg_per_10d:** 1.76182
- **first_rows:**
| date | mjd | jd | ra_deg | dec_deg | r_au | delta_au | deldot_kms | rdot_kms | phase_angle_deg |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014-Jan-01 00:00 | 56658 | 2.45666e+06 | 14.625 | -23.5414 | n/a | 1.48775 | -2.82483 | n/a | 40.9712 |
| 2014-Jan-11 00:00 | 56668 | 2.45667e+06 | 15.1439 | -26.5689 | n/a | 1.46956 | -3.48967 | n/a | 41.2207 |
| 2014-Jan-21 00:00 | 56678 | 2.45668e+06 | 15.6617 | -29.149 | n/a | 1.44721 | -4.27309 | n/a | 41.4715 |

**Interpretation.** Horizons returns 220 rows spanning MJD 56658-58848. Eros moves 1.8 deg per 10 days on average (up to 23.8 deg near its closest approaches) and its track wraps through RA = 0 h and climbs to Dec +62 deg, so the 2014-2019 bounding box covers essentially the whole sky and cannot be used as a single brick query.

**Caveats & limitations.**

- The 10-day step is too coarse to resolve individual brick crossings exactly; crossings are found by linear subdivision and then recomputed with exact Horizons queries at the crossing MJD.
- Horizons positions are geocentric and astrometric (light-time and aberration included as appropriate for ICRF astrometric output); observer topocentric parallax from a ground telescope is at most a few arcsec for a close NEO, negligible for brick-level triage but relevant for sub-arcsecond work.

**Evidence & links.**

- [EV-LEGACY-0009](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-01-01%27&STOP_TIME=%272019-12-31%27&STEP_SIZE=%2710d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27)
## 10. Select a compact apparition window and intersect the track with DR10 brick boundaries

*Step key:* `brick_window_crossings` · *UTC:* 2026-12-21T10:03:26Z

**Why (for astronomers).** Because the full 2014-2019 track spans the whole sky, a single bounding-box brick query would return the entire bricks table. We therefore pick one compact segment of the track that (a) has a small RA/Dec bounding box without RA wrap, (b) lies in the DECaLS footprint where DR10 has Tractor data, and (c) is long enough to cross many bricks. Subdividing the 10-day Horizons segments linearly gives the sequence of bricks crossed and approximate crossing epochs and positions.

**How.** Window: track rows 73-80 (2016-Jan-01 00:00 to 2016-Mar-11 00:00, MJD 57388.0-57458.0). Brick query bounding box: RA [16.465, 20.300], Dec [-29.981, -25.608] deg. Each 10-day segment is subdivided into 80 linear sub-steps (RA unwrapped across 0 h); a crossing is recorded whenever the midpoint enters a brick different from the previously recorded one.

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **Precovery.** Precovery is finding an object in archival images taken before its discovery, using an orbit derived from later observations to predict where it was in the past. Legacy Survey and Gaia archival positions can extend asteroid arcs by years, improving orbits and occasionally revealing that a 'new' object was imaged earlier. AstroScout's Legacy Survey project demonstrates the inverse direction: predicting where a known asteroid should be in archival imaging and checking for a source there. <https://www.legacysurvey.org/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **window_indices:**
  - 73
  - 80
- **t_start_mjd:** 57388
- **t_stop_mjd:** 57458
- **ADQL:** select brickname, brickid, ra, dec, ra1, ra2, dec1, dec2 from ls_dr10.bricks where ra2>=16.465 and ra1<=20.300 and dec2>=-29.981 and dec1<=-25.608

**Result.**

- **window_start:** 2016-Jan-01 00:00
- **window_stop:** 2016-Mar-11 00:00
- **bbox_ra_deg:**
  - 16.4651
  - 20.2997
- **bbox_dec_deg:**
  - -29.9813
  - -25.6083
- **n_bricks_in_bbox:** 276
- **n_crossings:** 30
- **first_crossing:**
  - **brickname:** 0166m290
  - **brickid:** 170318
  - **segment_index:** 73
  - **mjd:** 57388.1
  - **ra_deg:** 16.7682
  - **ra_unwrapped_deg:** 16.7682
  - **dec_deg:** -28.9086
  - **ra1:** 16.5452
  - **ra2:** 16.8304
  - **dec1:** -29.125
  - **dec2:** -28.875
- **last_crossing:**
  - **brickname:** 0198m260
  - **brickid:** 185667
  - **segment_index:** 79
  - **mjd:** 57456.3
  - **ra_deg:** 19.9313
  - **ra_unwrapped_deg:** 19.9313
  - **dec_deg:** -26.1226
  - **ra1:** 19.7222
  - **ra2:** 20
  - **dec1:** -26.125
  - **dec2:** -25.875

**Interpretation.** Within the 2016-Jan-01 00:00 to 2016-Mar-11 00:00 window Eros moves from RA ~16.8 deg, Dec ~-28.9 deg to RA ~20.0 deg, Dec ~-25.9 deg and crosses 30 DR10 bricks (the brick tiling contains 276 bricks in the bounding box). Each crossing lasts only a few hours because Eros moves ~0.5 deg/day.

**Caveats & limitations.**

- The crossing list comes from linear interpolation of 10-day Horizons samples; the crossing epoch is accurate to roughly +/-0.2 day and the interpolated position to roughly 0.1-0.3 deg, so the exact predicted position at the crossing epoch is recomputed with Horizons below.
- A crossing means the interpolated track passed through the brick's RA/Dec rectangle; it does not yet say whether the brick was observed at that time (checked via Tractor MJD coverage and visit epochs next).
- The window was chosen for compactness and DR10 coverage; other apparitions of Eros are outside the scope of this triage and are not claimed to be absent from DR10.

**Evidence & links.**

- [EV-LEGACY-0010](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608)
- [EV-LEGACY-0009](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-01-01%27&STOP_TIME=%272019-12-31%27&STEP_SIZE=%2710d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27)
## 11. Measure the Tractor exposure MJD coverage of candidate bricks and select four bricks to test

*Step key:* `brick_coverage_selection` · *UTC:* 2026-12-21T10:04:58Z

**Why (for astronomers).** A brick crossing is only meaningful if the brick's coadd was built from exposures taken around the crossing time. The Tractor rows store, for every source, the minimum and maximum MJD of the exposures used to model it; aggregating them per brick gives the epoch range over which the coadd was assembled. Selecting a small, deterministic, time-spread subset of crossed bricks keeps the Horizons and cutout work manageable.

**How.** Sixteen candidate crossings were sampled evenly across the 30 crossings (quantiles 0.05 to 0.95). One batched TAP query returned min(mjd_min), max(mjd_max) and row count for each candidate brick. From the bricks with Tractor rows we keep the four closest to target quantiles 0.03, 0.34, 0.66 and 0.97 (spread across the window).

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Precovery.** Precovery is finding an object in archival images taken before its discovery, using an orbit derived from later observations to predict where it was in the past. Legacy Survey and Gaia archival positions can extend asteroid arcs by years, improving orbits and occasionally revealing that a 'new' object was imaged earlier. AstroScout's Legacy Survey project demonstrates the inverse direction: predicting where a known asteroid should be in archival imaging and checking for a source there. <https://www.legacysurvey.org/>

**Inputs.**

- **candidate_quantiles:**
  - 0.05
  - 0.11
  - 0.17
  - 0.23
  - 0.29
  - 0.35
  - 0.41
  - 0.47
  - 0.53
  - 0.59
  - 0.65
  - 0.71
  - 0.77
  - 0.83
  - 0.89
  - 0.95
- **target_quantiles:**
  - 0.03
  - 0.34
  - 0.66
  - 0.97
- **ADQL:** select brickid, min(mjd_min) as mjd_min, max(mjd_max) as mjd_max, count(*) as n from ls_dr10.tractor where brickid in (170319, 169062, 167806, 166555, 166556, 167809, 169066, 170325, 171588, 172853, 175391, 176666, 177943, 180506, 183080, 184373) group by brickid

**Result.**

- **candidates:**
| brickname | brickid | candidate_quantile | crossing_mjd | crossing_ra_deg | crossing_dec_deg | has_tractor_rows | coverage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | 170319 | 0.05 | 57389.3 | 16.8317 | -28.9812 | True | {"n_rows": 9962, "mjd_min": 56930.22107030259, "mjd_max": 58452.19454523074, "span_days": 1521.9734749281488} |
| 0173m292 | 169062 | 0.11 | 57396.1 | 17.1744 | -29.3734 | True | {"n_rows": 9680, "mjd_min": 56930.22107030259, "mjd_max": 58452.19454523074, "span_days": 1521.9734749281488} |
| 0173m295 | 167806 | 0.17 | 57396.6 | 17.1998 | -29.4024 | True | {"n_rows": 8301, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0176m297 | 166555 | 0.23 | 57405.2 | 17.63 | -29.6263 | True | {"n_rows": 9794, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0179m297 | 166556 | 0.29 | 57409.3 | 17.8333 | -29.6595 | True | {"n_rows": 11085, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0182m295 | 167809 | 0.35 | 57414.1 | 18.0628 | -29.5806 | True | {"n_rows": 10005, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0184m292 | 169066 | 0.41 | 57420.9 | 18.3903 | -29.3694 | True | {"n_rows": 9517, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0186m290 | 170325 | 0.47 | 57425.9 | 18.6237 | -29.1213 | True | {"n_rows": 9339, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0189m287 | 171588 | 0.53 | 57429.9 | 18.8067 | -28.8657 | True | {"n_rows": 9369, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} |
| 0191m285 | 172853 | 0.59 | 57434.8 | 19.0249 | -28.4801 | True | {"n_rows": 10260, "mjd_min": 56894.32609879259, "mjd_max": 58452.19729228074, "span_days": 1557.8711934881503} |
| 0190m280 | 175391 | 0.65 | 57439.1 | 19.213 | -28.1165 | True | {"n_rows": 10517, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "span_days": 1557.8657210081583} |
| 0193m277 | 176666 | 0.71 | 57441.4 | 19.3144 | -27.8672 | True | {"n_rows": 10289, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "span_days": 1557.8657210081583} |
| 0195m275 | 177943 | 0.77 | 57443.8 | 19.4158 | -27.6179 | True | {"n_rows": 10822, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "span_days": 1557.8657210081583} |
| 0197m270 | 180506 | 0.83 | 57448.4 | 19.6123 | -27.1228 | True | {"n_rows": 11039, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "span_days": 1557.8657210081583} |
| 0196m265 | 183080 | 0.89 | 57452.4 | 19.7743 | -26.6148 | True | {"n_rows": 10711, "mjd_min": 56894.32609879259, "mjd_max": 58451.14439398074, "span_days": 1556.8182951881536} |
| 0198m262 | 184373 | 0.95 | 57454.4 | 19.8554 | -26.3608 | True | {"n_rows": 10622, "mjd_min": 56907.2716358526, "mjd_max": 58451.14439398074, "span_days": 1543.8727581281419} |
- **selected:**
| brickname | brickid | target_quantile | candidate_quantile | crossing_mjd | crossing_date_utc | crossing_ra_deg | crossing_dec_deg | coverage | crossing_in_coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | 170319 | 0.03 | 0.05 | 57389.3 | 2016-01-02 07:30 | 16.8317 | -28.9812 | {"n_rows": 9962, "mjd_min": 56930.22107030259, "mjd_max": 58452.19454523074, "span_days": 1521.9734749281488} | True |
| 0182m295 | 167809 | 0.34 | 0.35 | 57414.1 | 2016-01-27 01:30 | 18.0628 | -29.5806 | {"n_rows": 10005, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "span_days": 1521.9762219781478} | True |
| 0190m280 | 175391 | 0.66 | 0.65 | 57439.1 | 2016-02-21 01:30 | 19.213 | -28.1165 | {"n_rows": 10517, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "span_days": 1557.8657210081583} | True |
| 0198m262 | 184373 | 0.97 | 0.95 | 57454.4 | 2016-03-07 10:30 | 19.8554 | -26.3608 | {"n_rows": 10622, "mjd_min": 56907.2716358526, "mjd_max": 58451.14439398074, "span_days": 1543.8727581281419} | True |

**Interpretation.** 16 of the 16 candidate bricks have Tractor rows; all 4 selected bricks have coverage that brackets the crossing epoch: 0169m290 crossing MJD 57389.31 (2016-01-02 07:30) vs coverage 56930.2-58452.2 (2014-09-30 05:18 to 2018-11-30 04:40); 0182m295 crossing MJD 57414.06 (2016-01-27 01:30) vs coverage 56930.2-58452.2 (2014-09-30 05:18 to 2018-11-30 04:44); 0190m280 crossing MJD 57439.06 (2016-02-21 01:30) vs coverage 56894.3-58452.2 (2014-08-25 07:49 to 2018-11-30 04:36); 0198m262 crossing MJD 57454.44 (2016-03-07 10:30) vs coverage 56907.3-58451.1 (2014-09-07 06:31 to 2018-11-29 03:27). The coadd epoch ranges are 2-4 years wide, so Eros was somewhere in the brick's sky region during the brick's observing era; whether any individual exposure coincided with the crossing is tested with the visit epochs next.

**Caveats & limitations.**

- min(mjd_min)/max(mjd_max) is the envelope of contributing exposures, not a list of exposures; it can be much wider than the actual visit dates.
- Bricks without Tractor rows (listed in ls_dr10.bricks but unobserved or unprocessed in DR10) were excluded; they cannot be tested with cutouts/catalogs.
- The selection is deterministic but arbitrary in its quantiles; it is a triage sample, not a complete survey of all 30 crossings.

**Evidence & links.**

- [EV-LEGACY-0011](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+min%28mjd_min%29+as+mjd_min%2C+max%28mjd_max%29+as+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+169062%2C+167806%2C+166555%2C+166556%2C+167809%2C+169066%2C+170325%2C+171588%2C+172853%2C+175391%2C+176666%2C+177943%2C+180506%2C+183080%2C+184373%29+group+by+brickid)
- [EV-LEGACY-0010](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608)
## 12. Reconstruct the actual contributing-exposure epochs of each selected brick and compare them with the crossing epochs

*Step key:* `brick_visit_epochs` · *UTC:* 2026-12-21T10:06:14Z

**Why (for astronomers).** The [mjd_min, mjd_max] envelope of a brick spans years, which is far too coarse to decide whether the asteroid could have been recorded. The Tractor rows encode the individual exposure epochs through their per-source mjd_min/mjd_max values, so we can reconstruct when the brick was really observed and measure the time gap to the moment Eros crossed it. This distinguishes a physically meaningful non-detection (moving object rejected from the coadd) from a trivial one (the survey was not looking at the brick that night).

**How.** One batched TAP query grouped ls_dr10.tractor by (brickid, mjd_min, mjd_max) for the four selected bricks. For each brick the unique mjd_min and mjd_max values were collected (pipeline.visit_epochs_from_pairs), merged within 0.05 day (pipeline.cluster_epochs) and compared with the crossing MJD (pipeline.nearest_epoch).

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Precovery.** Precovery is finding an object in archival images taken before its discovery, using an orbit derived from later observations to predict where it was in the past. Legacy Survey and Gaia archival positions can extend asteroid arcs by years, improving orbits and occasionally revealing that a 'new' object was imaged earlier. AstroScout's Legacy Survey project demonstrates the inverse direction: predicting where a known asteroid should be in archival imaging and checking for a source there. <https://www.legacysurvey.org/>

**Inputs.**

- **ADQL:** select brickid, mjd_min, mjd_max, count(*) as n from ls_dr10.tractor where brickid in (170319, 167809, 175391, 184373) group by brickid, mjd_min, mjd_max order by brickid, n desc
- **cluster_tolerance_days:** 0.05
- **contemporaneous_threshold_days:** 0.5

**Result.**

| brickname | brickid | crossing_mjd | crossing_date_utc | n_visit_epochs | visit_epochs_mjd | visit_epochs_utc | nearest_visit_mjd | nearest_visit_utc | nearest_visit_abs_dt_days | contemporaneous_exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | 170319 | 57389.3 | 2016-01-02 07:30 | 10 | [56930.222, 57017.12, 58080.084, 58085.041, 58096.037, 58098.154, 58110.113, 58412.164, 58438.06, 58452.194] | ["2014-09-30 05:19", "2014-12-26 02:52", "2017-11-23 02:01", "2017-11-28 00:58", "2017-12-09 00:52", "2017-12-11 03:42"… | 57017.1 | 2014-12-26 02:52 | 372.193 | False |
| 0182m295 | 167809 | 57414.1 | 2016-01-27 01:30 | 13 | [56930.222, 57035.078, 57046.05, 57050.038, 57269.397, 57701.239, 58029.147, 58046.301, 58058.094, 58084.104, 58098.158… | ["2014-09-30 05:19", "2015-01-13 01:52", "2015-01-24 01:12", "2015-01-28 00:54", "2015-09-04 09:31", "2016-11-09 05:44"… | 57269.4 | 2015-09-04 09:31 | 144.665 | False |
| 0190m280 | 175391 | 57439.1 | 2016-02-21 01:30 | 9 | [56894.326, 56907.265, 58080.086, 58085.045, 58096.035, 58098.152, 58382.223, 58438.057, 58452.191] | ["2014-08-25 07:49", "2014-09-07 06:21", "2017-11-23 02:03", "2017-11-28 01:05", "2017-12-09 00:50", "2017-12-11 03:39"… | 56907.3 | 2014-09-07 06:21 | 531.797 | False |
| 0198m262 | 184373 | 57454.4 | 2016-03-07 10:30 | 6 | [56907.275, 58094.047, 58098.12, 58418.193, 58438.053, 58451.144] | ["2014-09-07 06:35", "2017-12-07 01:07", "2017-12-11 02:52", "2018-10-27 04:38", "2018-11-16 01:16", "2018-11-29 03:26"] | 56907.3 | 2014-09-07 06:35 | 547.163 | False |

**Interpretation.** None of the four bricks has a contributing exposure contemporaneous with Eros's crossing: 0169m290 crossed 2016-01-02 07:30, nearest visit 2014-12-26 02:52 (372.2 days away); 0182m295 crossed 2016-01-27 01:30, nearest visit 2015-09-04 09:31 (144.7 days away); 0190m280 crossed 2016-02-21 01:30, nearest visit 2014-09-07 06:21 (531.8 days away); 0198m262 crossed 2016-03-07 10:30, nearest visit 2014-09-07 06:35 (547.2 days away). The bricks were visited in a handful of nights in 2014-2015 and 2017-2018, while Eros crossed in January-March 2016. A non-detection in these coadds is therefore guaranteed by the observing cadence, independently of whether the coadd pipeline would have rejected a moving source.

**Caveats & limitations.**

- Visit epochs are reconstructed from Tractor mjd_min/mjd_max values; they are accurate to ~1 minute and should match the survey exposure logs, which were not queried here.
- A null result here does not mean Eros was never imaged by DECaLS/MzLS/BASS: it means no contributing exposure for these particular bricks coincides with the crossing. A single-epoch search (e.g. in the DECaLS DR10/DR9 single-epoch images) would be needed to find it.

**Evidence & links.**

- [EV-LEGACY-0012](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+mjd_min%2C+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+167809%2C+175391%2C+184373%29+group+by+brickid%2C+mjd_min%2C+mjd_max+order+by+brickid%2C+n+desc)
- [EV-LEGACY-0011](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+min%28mjd_min%29+as+mjd_min%2C+max%28mjd_max%29+as+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+169062%2C+167806%2C+166555%2C+166556%2C+167809%2C+169066%2C+170325%2C+171588%2C+172853%2C+175391%2C+176666%2C+177943%2C+180506%2C+183080%2C+184373%29+group+by+brickid)
## 13. Compute exact Horizons positions and expected V magnitudes of Eros at the brick coverage endpoints and crossing epochs

*Step key:* `horizons_brick_epochs` · *UTC:* 2026-12-21T10:06:17Z

**Why (for astronomers).** For each selected brick we need to know exactly where Eros was, and how bright it should have been, at three epochs: the first and last contributing exposures of the brick's coadd (mjd_min, mjd_max) and the time it crossed the brick. The expected V magnitude from the HG phase curve is what converts a non-detection into a meaningful limit: an object predicted at 13th magnitude should be glaringly obvious in a 25th-magnitude stack.

**How.** For each brick and epoch, a single-epoch Horizons query with START_TIME='JD<jd>' (QUANTITIES='1,19,20,24') gives RA, Dec, r, Delta and the S-T-O phase angle. The HG magnitude is computed with pipeline.expected_apparent_magnitude using H = 10.4 and G = 0.46 from SBDB, and also with the default G = 0.15 for comparison. Each predicted position is tested against the brick bounds.

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **H:** 10.4
- **G_sbdb:** 0.46
- **G_default:** 0.15
- **n_queries:** 12

**Result.**

- **epochs:**
| brickname | tag | date_utc | mjd | ra_deg | dec_deg | inside_brick | r_au | delta_au | phase_angle_deg | expected_mag_v_G_sbdb | expected_mag_v_G015 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | mjd_min | 2014-09-30 05:18:20 | 56930.2 | 18.4852 | -21.7139 | False | 1.7775 | 1.4688 | 34.29 | 13.47 | 13.91 |
| 0169m290 | cross | 2016-01-02 07:30:00 | 57389.3 | 16.8322 | -29.0039 | True | 1.5246 | 2.3314 | 17.14 | 13.75 | 14.06 |
| 0169m290 | mjd_max | 2018-11-30 04:40:08 | 58452.2 | 4.51899 | 62.262 | False | 1.2261 | 0.2962 | 31.64 | 9.12 | 9.55 |
| 0182m295 | mjd_min | 2014-09-30 05:18:20 | 56930.2 | 18.4852 | -21.7139 | False | 1.7775 | 1.4688 | 34.29 | 13.47 | 13.91 |
| 0182m295 | cross | 2016-01-27 01:30:00 | 57414.1 | 18.0647 | -29.6218 | True | 1.5941 | 2.283 | 21.25 | 13.89 | 14.24 |
| 0182m295 | mjd_max | 2018-11-30 04:44:06 | 58452.2 | 4.51894 | 62.262 | False | 1.2261 | 0.2961 | 31.64 | 9.12 | 9.55 |
| 0190m280 | mjd_min | 2014-08-25 07:49:34 | 56894.3 | 17.8038 | -25.3272 | False | 1.7806 | 1.0942 | 30.83 | 12.75 | 13.17 |
| 0190m280 | cross | 2016-02-21 01:30:00 | 57439.1 | 19.214 | -28.1281 | False | 1.6549 | 2.1843 | 25.37 | 13.97 | 14.36 |
| 0190m280 | mjd_max | 2018-11-30 04:36:13 | 58452.2 | 4.51904 | 62.262 | False | 1.2261 | 0.2962 | 31.64 | 9.12 | 9.55 |
| 0198m262 | mjd_min | 2014-09-07 06:31:09 | 56907.3 | 17.9851 | -23.8604 | False | 1.7826 | 1.2266 | 33.02 | 13.05 | 13.48 |
| 0198m262 | cross | 2016-03-07 10:30:00 | 57454.4 | 19.8579 | -26.3836 | False | 1.6869 | 2.0983 | 27.78 | 13.98 | 14.38 |
| 0198m262 | mjd_max | 2018-11-29 03:27:55 | 58451.1 | 4.53827 | 62.2523 | False | 1.2289 | 0.2999 | 31.71 | 9.16 | 9.58 |

**Interpretation.** At the crossing epochs Eros was predicted at V = 13.75, 13.89, 13.97, 13.98 mag (G = 0.46; 14.06, 14.24, 14.36, 14.38 with G = 0.15), roughly 11 magnitudes brighter than the Legacy Survey r-band 5-sigma depth (~25 mag). If any contributing exposure had coincided with a crossing, Eros would have been a saturated bright source (or a bright trail), not a marginal detection. At mjd_min and mjd_max Eros was at completely different sky positions (mostly outside the brick), because the coadd epochs are years away from the 2016 crossings.

**Caveats & limitations.**

- The 'cross' epoch is the midpoint of a linear sub-step of the 10-day track; the exact Horizons position at that MJD can lie just outside the brick bounds when the true crossing happened a fraction of a day earlier or later (interpolation error), which is why the inside_brick flag is reported for every epoch.
- Eros's rotational brightness variation (~0.5-1 mag) is not included; the G = 0.15 alternative shows the sensitivity to the phase slope (about 0.3-0.4 mag at these phase angles).
- The predicted magnitude is V band; the Legacy Survey depth used below is r band. The colour term for an S-type asteroid (V-R ~ 0.4-0.5) is small compared with the ~11 mag gap.

**Evidence & links.**

- [EV-LEGACY-0013](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457389.81250%27&STOP_TIME=%27JD2457390.01250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0015](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69455%27&STOP_TIME=%27JD2458452.89455%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0016](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0017](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457414.56250%27&STOP_TIME=%27JD2457414.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0018](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69729%27&STOP_TIME=%27JD2458452.89729%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0019](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456894.82610%27&STOP_TIME=%27JD2456895.02610%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457439.56250%27&STOP_TIME=%27JD2457439.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0021](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69182%27&STOP_TIME=%27JD2458452.89182%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0022](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456907.77164%27&STOP_TIME=%27JD2456907.97164%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0023](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457454.93750%27&STOP_TIME=%27JD2457455.13750%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0024](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458451.64439%27&STOP_TIME=%27JD2458451.84439%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
## 14. Fetch DR10 cutouts at the predicted positions, search for a source, and compare expected brightness with survey depth

*Step key:* `cutout_triage` · *UTC:* 2026-12-21T10:07:11Z

**Why (for astronomers).** This is the observational test of the triage. At each brick epoch (first exposure, crossing, last exposure) the cutout is centred on the exact predicted position; a matched-filter source search within 2 arcsec and an aperture measurement at the predicted pixel test whether anything is there. Comparing the expected V magnitude with the cutout's 5-sigma point-source depth and with the brightness of any nearby source prevents over-interpreting a chance alignment: an asteroid predicted at 13th magnitude cannot be a 25th-magnitude blip 0.9 arcsec away.

**How.** For each of the 4 bricks x 3 epochs: GET the 64x64 ls-dr10 cutout at the Horizons position (cache key includes the rounded coordinates). Parse the griz cube, estimate the sky noise and 5-sigma point-source depth per band, run the 5-sigma Gaussian matched-filter detection in r, take the nearest detected source to the predicted position, and measure aperture photometry at the predicted pixel (r_ap = 2.5 pix, sky annulus 6-9 pix). pipeline.detection_verdict combines expected magnitude, depth and nearest source into a verdict; a source counts as a candidate only if it is within 2 arcsec, SNR >= 5 and no more than 1.5 mag fainter than predicted.

> **FITS cutout WCS and photometric calibration.** The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided. <https://www.legacysurvey.org/dr10/description/>

> **Precovery.** Precovery is finding an object in archival images taken before its discovery, using an orbit derived from later observations to predict where it was in the past. Legacy Survey and Gaia archival positions can extend asteroid arcs by years, improving orbits and occasionally revealing that a 'new' object was imaged earlier. AstroScout's Legacy Survey project demonstrates the inverse direction: predicting where a known asteroid should be in archival imaging and checking for a source there. <https://www.legacysurvey.org/>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **bricks:**
  - 0169m290
  - 0182m295
  - 0190m280
  - 0198m262
- **epochs_per_brick:**
  - mjd_min
  - cross
  - mjd_max
- **cutout_size:** 64
- **search_radius_arcsec:** 2
- **r_ap_pix:** 2.5
- **threshold_sigma:** 5

**Result.**

- **n_cutout_requests:** 12
- **n_valid_cutouts:** 8
- **rows:**
| brickname | tag | date_utc | ra_deg | dec_deg | inside_brick | expected_mag_v | cutout_available | cutout_error | r_depth_point_ab | r_depth_pixel_ab | n_r_detections | nearest_source_sep_arcsec | nearest_source_snr | nearest_source_mag_r | aperture_snr | verdict | candidate_detection |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | mjd_min | 2014-09-30 05:18:20 | 18.485 | -21.714 | False | 13.465 | True | n/a | 25.484 | 27.61 | 3 | 7.49 | 6.745 | 25.159 | -1.09 | non_detection_below_expected_brightness | False |
| 0169m290 | cross | 2016-01-02 07:30:00 | 16.832 | -29.004 | True | 13.748 | True | n/a | 25.154 | 27.28 | 0 | n/a | n/a | n/a | -1.291 | non_detection_below_expected_brightness | False |
| 0169m290 | mjd_max | 2018-11-30 04:40:08 | 4.519 | 62.262 | False | 9.122 | False | HTTP 500 (145 bytes, unknown content type) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 | False |
| 0182m295 | mjd_min | 2014-09-30 05:18:20 | 18.485 | -21.714 | False | 13.465 | True | n/a | 25.484 | 27.61 | 3 | 7.49 | 6.745 | 25.159 | -1.09 | non_detection_below_expected_brightness | False |
| 0182m295 | cross | 2016-01-27 01:30:00 | 18.065 | -29.622 | True | 13.894 | True | n/a | 25.341 | 27.467 | 4 | 0.928 | 6.301 | 25.09 | 1.567 | faint_source_near_prediction_not_expected_object | False |
| 0182m295 | mjd_max | 2018-11-30 04:44:06 | 4.519 | 62.262 | False | 9.122 | False | HTTP 500 (145 bytes, unknown content type) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 | False |
| 0190m280 | mjd_min | 2014-08-25 07:49:34 | 17.804 | -25.327 | False | 12.752 | True | n/a | 25.328 | 27.455 | 2 | 7.339 | 18.763 | 23.893 | -0.073 | non_detection_below_expected_brightness | False |
| 0190m280 | cross | 2016-02-21 01:30:00 | 19.214 | -28.128 | False | 13.972 | True | n/a | 25.527 | 27.653 | 3 | 6.049 | 7.207 | 25.13 | -2.095 | non_detection_below_expected_brightness | False |
| 0190m280 | mjd_max | 2018-11-30 04:36:13 | 4.519 | 62.262 | False | 9.122 | False | HTTP 500 (145 bytes, unknown content type) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 | False |
| 0198m262 | mjd_min | 2014-09-07 06:31:09 | 17.985 | -23.86 | False | 13.051 | True | n/a | 25.343 | 27.469 | 3 | 3.834 | 5.125 | 25.316 | -1.386 | non_detection_below_expected_brightness | False |
| 0198m262 | cross | 2016-03-07 10:30:00 | 19.858 | -26.384 | False | 13.981 | True | n/a | 25.267 | 27.394 | 3 | 2.528 | 7.921 | 24.768 | 0.474 | non_detection_below_expected_brightness | False |
| 0198m262 | mjd_max | 2018-11-29 03:27:55 | 4.538 | 62.252 | False | 9.156 | False | HTTP 500 (145 bytes, unknown content type) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 | False |
- **brick_verdicts:**
  - **0169m290:** non_detection_expected_no_contemporaneous_exposure
  - **0182m295:** non_detection_expected_no_contemporaneous_exposure
  - **0190m280:** non_detection_expected_no_contemporaneous_exposure
  - **0198m262:** non_detection_expected_no_contemporaneous_exposure

**Interpretation.** 8 of 12 requested cutouts are valid DR10 images. At the four crossing epochs - the only epochs at which Eros was inside the respective brick - the verdicts are: 0169m290 (2016-01-02 07:30:00): expected V = 13.75, r-band 5-sigma depth = 25.15, nearest r-band source none detected, verdict non_detection_below_expected_brightness; 0182m295 (2016-01-27 01:30:00): expected V = 13.89, r-band 5-sigma depth = 25.34, nearest r-band source 0.93 arcsec away with r = 25.09 (SNR 6.3), verdict faint_source_near_prediction_not_expected_object; 0190m280 (2016-02-21 01:30:00): expected V = 13.97, r-band 5-sigma depth = 25.53, nearest r-band source 6.05 arcsec away with r = 25.13 (SNR 7.2), verdict non_detection_below_expected_brightness; 0198m262 (2016-03-07 10:30:00): expected V = 13.98, r-band 5-sigma depth = 25.27, nearest r-band source 2.53 arcsec away with r = 24.77 (SNR 7.9), verdict non_detection_below_expected_brightness. No bright source consistent with a 13-14 mag asteroid is present at any crossing position; any nearby detections are ~10 mag too faint and are background objects. At the mjd_min/mjd_max epochs the predicted positions are elsewhere on the sky (only some have DR10 coverage); they are not expected to contain Eros. Together with the visit-epoch analysis (nearest contributing exposure 145-547 days from the crossing) the result is a clean non-detection explained by the survey cadence, not evidence for or against coadd rejection of moving objects.

**Caveats & limitations.**

- All cutouts are coadds (median stacks); even with a contemporaneous exposure a moving asteroid would appear at different pixels in different exposures and would usually be rejected or heavily attenuated. This run does not test that rejection because no selected brick was exposed during a crossing.
- A 2-arcsec search radius is generous for a Horizons position accurate to < 0.1 arcsec, but it guards against small WCS/coadd offsets; conversely a chance background source within 2 arcsec is possible in crowded fields (none was bright enough to matter here).
- 4 of the 12 cutout requests - the mjd_max positions of all four bricks, near RA 4.5 deg, Dec +62.3 deg - have no DR10 coverage and return HTTP 500; the error page is stored as evidence and marked 'cutout unavailable'.
- The expected magnitude is V band and rotation-averaged; the r-band depth is derived from a Gaussian matched filter with sigma = 2 pix. Neither affects the conclusion, which rests on a ~11 mag difference.
- No source consistent with Eros is a non-detection, not a null detection: if an exposure had coincided with the crossing, Eros would have been far above the detection threshold.

**Evidence & links.**

- [EV-LEGACY-0025](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0026](https://www.legacysurvey.org/viewer/cutout.fits?ra=16.832155555555556&dec=-29.00386111111111&layer=ls-dr10&size=64)
- [EV-LEGACY-0027](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518988888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0028](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0029](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.06465&dec=-29.621805555555557&layer=ls-dr10&size=64)
- [EV-LEGACY-0030](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518938888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0031](https://www.legacysurvey.org/viewer/cutout.fits?ra=17.803755555555558&dec=-25.327194444444444&layer=ls-dr10&size=64)
- [EV-LEGACY-0032](https://www.legacysurvey.org/viewer/cutout.fits?ra=19.213980555555555&dec=-28.128055555555555&layer=ls-dr10&size=64)
- [EV-LEGACY-0033](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.519038888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0034](https://www.legacysurvey.org/viewer/cutout.fits?ra=17.98511388888889&dec=-23.860361111111114&layer=ls-dr10&size=64)
- [EV-LEGACY-0035](https://www.legacysurvey.org/viewer/cutout.fits?ra=19.857950000000002&dec=-26.38363888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0036](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.538266666666667&dec=62.25230555555556&layer=ls-dr10&size=64)
## 15. Render the Eros track, brick crossings and cutout stamps

*Step key:* `make_asteroid_plot` · *UTC:* 2026-12-21T10:07:12Z

**Why (for astronomers).** The figure shows the whole 2014-2019 track, the 2016 window where bricks were matched, the four selected bricks, and the r-band cutouts at the crossing positions with the predicted pixel and 2-arcsec search circle marked.

**How.** Left: RA/Dec track coloured by MJD with brick crossings (orange) and the four selected bricks (stars). Right: 2x2 grid of 64x64 r-band cutout stamps (arcsinh stretch) centred on the crossing-epoch prediction, with the predicted pixel (+) and 2-arcsec search circle (dashed), annotated with expected magnitude, depth and verdict.

> **FITS cutout WCS and photometric calibration.** The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided. <https://www.legacysurvey.org/dr10/description/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Outputs.**

- **plot:** artifacts/eros_track_and_cutouts.png

**Result.**

- **path:** artifacts/eros_track_and_cutouts.png
- **n_crossings_plotted:** 30
- **n_stamps:** 4

**Interpretation.** The stamps show no source at the predicted pixel in any of the four crossing-epoch cutouts; the nearest detected sources are faint background objects.

**Caveats & limitations.**

- Display stretch is not photometric; the left panel unwraps RA around the track for plotting, so the RA axis is only locally continuous.

**Evidence & links.**

- [EV-LEGACY-0010](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608)
- [EV-LEGACY-0025](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0026](https://www.legacysurvey.org/viewer/cutout.fits?ra=16.832155555555556&dec=-29.00386111111111&layer=ls-dr10&size=64)
- [EV-LEGACY-0027](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518988888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0028](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64)
## 16. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T10:07:12Z

**Why (for astronomers).** Every number in the summary must be traceable to a raw response, a query URL and a SHA-256 hash. The report embeds the full evidence register alongside the findings, caveats and reproduction steps.

**How.** ReportBuilder writes report.md, report.json and a copy to reports/legacysurvey_asteroids.md; results.json holds all numeric outputs and verdicts.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plots:**
  - artifacts/wasp39_cutout.png
  - artifacts/eros_track_and_cutouts.png

**Result.**

- **wasp39_verdict:** host_identified_in_dr10_saturated_photometry_approximate_dilution_negligible
- **eros_verdict:** non_detection_expected_no_contemporaneous_exposure
- **n_evidence:** 36
- **brick_verdicts:**
  - **0169m290:** non_detection_expected_no_contemporaneous_exposure
  - **0182m295:** non_detection_expected_no_contemporaneous_exposure
  - **0190m280:** non_detection_expected_no_contemporaneous_exposure
  - **0198m262:** non_detection_expected_no_contemporaneous_exposure

**Interpretation.** The report is self-contained: the WASP-39 DR10 cross-match (Tractor, Gaia, cutout, blend/dilution) and the Eros archival triage (ephemeris, brick crossings, visit epochs, cutout checks) are presented together with the full evidence register, so every number can be traced to a URL, a raw response and a SHA-256 hash.

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.
- A non-detection of Eros in the tested bricks is explained by the absence of contemporaneous exposures in those coadds; it is not evidence that Eros is absent from the Legacy Survey footprint.
- WASP-39 is saturated in Legacy Survey imaging, so Tractor magnitudes are approximate; the blend/dilution estimate relies on the Tractor model fluxes of the nearby sources.

**Evidence & links.**

- [EV-LEGACY-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json)
- [EV-LEGACY-0002](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+100+ra%2C+dec%2C+ls_id%2C+brickid%2C+brickname%2C+objid%2C+type%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
- [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003)
- [EV-LEGACY-0004](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+brickname%3D%272174m035%27)
- [EV-LEGACY-0005](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+id1%2C+ra1%2C+dec1%2C+id2%2C+ra2%2C+dec2%2C+distance+from+ls_dr10.x1p5__tractor__gaia_dr3__gaia_source+where+id1+%3D+10995442468783549)
- [EV-LEGACY-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=select+top+20+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+phot_g_mean_mag%2C+bp_rp%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_variable_flag%2C+ref_epoch+from+gaiadr3.gaia_source+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.002%29%29)
- [EV-LEGACY-0007](https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128)
- [EV-LEGACY-0008](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1)
- [EV-LEGACY-0009](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-01-01%27&STOP_TIME=%272019-12-31%27&STEP_SIZE=%2710d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0010](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608)
- [EV-LEGACY-0011](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+min%28mjd_min%29+as+mjd_min%2C+max%28mjd_max%29+as+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+169062%2C+167806%2C+166555%2C+166556%2C+167809%2C+169066%2C+170325%2C+171588%2C+172853%2C+175391%2C+176666%2C+177943%2C+180506%2C+183080%2C+184373%29+group+by+brickid)
- [EV-LEGACY-0012](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+mjd_min%2C+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+167809%2C+175391%2C+184373%29+group+by+brickid%2C+mjd_min%2C+mjd_max+order+by+brickid%2C+n+desc)
- [EV-LEGACY-0013](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457389.81250%27&STOP_TIME=%27JD2457390.01250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0015](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69455%27&STOP_TIME=%27JD2458452.89455%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0016](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0017](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457414.56250%27&STOP_TIME=%27JD2457414.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0018](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69729%27&STOP_TIME=%27JD2458452.89729%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0019](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456894.82610%27&STOP_TIME=%27JD2456895.02610%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457439.56250%27&STOP_TIME=%27JD2457439.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0021](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69182%27&STOP_TIME=%27JD2458452.89182%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0022](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456907.77164%27&STOP_TIME=%27JD2456907.97164%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0023](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457454.93750%27&STOP_TIME=%27JD2457455.13750%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0024](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458451.64439%27&STOP_TIME=%27JD2458451.84439%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-LEGACY-0025](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0026](https://www.legacysurvey.org/viewer/cutout.fits?ra=16.832155555555556&dec=-29.00386111111111&layer=ls-dr10&size=64)
- [EV-LEGACY-0027](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518988888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0028](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0029](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.06465&dec=-29.621805555555557&layer=ls-dr10&size=64)
- [EV-LEGACY-0030](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518938888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0031](https://www.legacysurvey.org/viewer/cutout.fits?ra=17.803755555555558&dec=-25.327194444444444&layer=ls-dr10&size=64)
- [EV-LEGACY-0032](https://www.legacysurvey.org/viewer/cutout.fits?ra=19.213980555555555&dec=-28.128055555555555&layer=ls-dr10&size=64)
- [EV-LEGACY-0033](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.519038888888889&dec=62.26197222222222&layer=ls-dr10&size=64)
- [EV-LEGACY-0034](https://www.legacysurvey.org/viewer/cutout.fits?ra=17.98511388888889&dec=-23.860361111111114&layer=ls-dr10&size=64)
- [EV-LEGACY-0035](https://www.legacysurvey.org/viewer/cutout.fits?ra=19.857950000000002&dec=-26.38363888888889&layer=ls-dr10&size=64)
- [EV-LEGACY-0036](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.538266666666667&dec=62.25230555555556&layer=ls-dr10&size=64)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T10:07:12Z · Steps: 16

### Summary

WASP-39: Tractor counterpart ls_id 10995442468783549 in brick 2174m035 at 0.009 arcsec from NEA, r = 12.010 (saturated, fracmasked_r 0.96); Gaia DR3 source 3643098875168270592; blend fraction in r 1.49e-04 (negligible dilution). Eros: 30 brick crossings in the 2016 window; 4 bricks tested, all with no contemporaneous exposure (nearest visit 145-547 d from crossing); expected V = 13.75-13.98 vs r depth 25.15-25.53; 0 candidate detections; non-detection explained by cadence.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **WASP-39 cutout figure:** `artifacts/wasp39_cutout.png`
- **Eros track and cutouts figure:** `artifacts/eros_track_and_cutouts.png`

### Suggested next steps

- Search single-epoch DECaLS images (or the survey exposure logs) at the predicted Eros positions for the 2016 crossings; the coadds have no contemporaneous visits for the bricks tested here.
- Extend the brick/visit-epoch matching to more apparitions and crossings to find bricks where a contributing exposure coincides with a crossing, then test coadd rejection of moving objects directly.
- For WASP-39, use Gaia or Exoplanet Archive photometry rather than the saturated Tractor magnitudes for any colour or radius work; the Legacy Survey cutout is best used for WCS, depth and blend checks.
