# AstroScout source registry

Every evidence record cites one of these sources. The registry is defined in `astroscout_core/provenance.py`; DOIs are included only where a stable DOI was verified (mission/catalogue papers and data archives). Where no DOI is listed, the canonical archive URL is the citation.

## `exoplanet_archive` — NASA Exoplanet Archive

- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **API endpoint used:** `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
- **Citation:** NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **What it is:** NASA's authoritative archive of confirmed exoplanets, candidates (TESS TOI, Kepler KOI) and host-star properties. The `ps` table is the confirmed-planet table; `toi` is the TESS Project Candidates table; `CUMULATIVE` is the cumulative Kepler KOI table.
- **Access notes:** TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.

## `exoplanet_archive_tap_docs` — NASA Exoplanet Archive TAP documentation

- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>
- **What it is:** Official documentation for the Exoplanet Archive Table Access Protocol service, table names and column definitions.

## `mast` — Mikulski Archive for Space Telescopes (MAST)

- **Landing page:** <https://mast.stsci.edu/>
- **API endpoint used:** `https://mast.stsci.edu/api/v0/invoke`
- **Citation:** Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **What it is:** STScI archive hosting TESS, Kepler, JWST and Hubble data products. The CAOM API (Mast.Caom.Filtered) lists observations and the Download API returns FITS products.
- **Access notes:** API requests are JSON POSTs to /api/v0/invoke with {'request': <json string>}. Product files are fetched from https://mast.stsci.edu/api/v0.1/Download/file?uri=<dataURL>.

## `mast_api_docs` — MAST API documentation

- **Landing page:** <https://mast.stsci.edu/api/v0/>
- **What it is:** Documentation for MAST CAOM queries and product downloads.

## `tess_mission` — TESS mission paper (Ricker et al. 2015)

- **Landing page:** <https://doi.org/10.1117/1.JATIS.1.1.014003>
- **Citation:** Ricker, G. R. et al. 2015, JATIS 1, 014003, 'Transiting Exoplanet Survey Satellite (TESS)'
- **DOI:** [10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)
- **What it is:** Transiting Exoplanet Survey Satellite mission overview: wide-field, bright-star transit survey in a 13.7-day lunar-resonant orbit; 2-minute cadence targets plus 30-minute full-frame images.

## `tess_spoc` — TESS Science Processing Operations Center (SPOC) light curves

- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **API endpoint used:** `https://mast.stsci.edu/api/v0/invoke`
- **Citation:** Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **What it is:** SPOC pipeline light curves: PDCSAP_FLUX is corrected for crowding and systematics using cotrending basis vectors; QUALITY flags mark bad cadences.
- **Access notes:** Delivered through MAST as *_lc.fits (2-min or 20-s cadence target pixel files reduced to light curves).

## `kepler_mission` — Kepler mission paper (Borucki et al. 2010)

- **Landing page:** <https://doi.org/10.1126/science.1185402>
- **Citation:** Borucki, W. J. et al. 2010, Science 327, 977, 'Kepler Planet-Detection Mission: Introduction and First Results'
- **DOI:** [10.1126/science.1185402](https://doi.org/10.1126/science.1185402)
- **What it is:** Kepler mission overview: 0.95 m space telescope monitoring ~150,000 stars in a fixed 115 deg^2 field for 4 years to detect Earth-size transiting planets.

## `kepler_koi` — Kepler cumulative KOI table (Thompson et al. 2018, DR25)

- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **API endpoint used:** `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
- **Citation:** Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **What it is:** Kepler Objects of Interest (KOIs) from the final DR25 transit search; available in the Exoplanet Archive TAP as the CUMULATIVE table (kepoi_name, kepler_name, koi_disposition, koi_period, koi_depth, koi_duration, koi_model_snr, ...).

## `jwst_ers_1366` — JWST Transiting Exoplanet Community ERS programme 1366

- **Landing page:** <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>
- **API endpoint used:** `https://mast.stsci.edu/api/v0/invoke`
- **Citation:** JWST Transiting Exoplanet Community Early Release Science Team; STScI program 1366
- **What it is:** JWST Early Release Science programme 1366: panchromatic transmission spectroscopy of WASP-39 b with NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H, plus other transiting planets.
- **Access notes:** MAST products for program 1366 are public immediately (ERS data have no proprietary period).

## `jwst_mission` — James Webb Space Telescope mission overview (Gardner et al. 2006)

- **Landing page:** <https://doi.org/10.1007/s11214-006-8315-7>
- **Citation:** Gardner, J. P. et al. 2006, Space Science Reviews 123, 485
- **DOI:** [10.1007/s11214-006-8315-7](https://doi.org/10.1007/s11214-006-8315-7)
- **What it is:** 6.5 m infrared space observatory; for exoplanets it is primarily a follow-up and atmospheric-characterisation facility rather than a wide-field transit discovery survey.

## `zenodo_6959427` — Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM)

- **Landing page:** <https://zenodo.org/records/6959427>
- **API endpoint used:** `https://zenodo.org/api/records/6959427`
- **Citation:** JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo
- **DOI:** [10.5281/zenodo.6959427](https://doi.org/10.5281/zenodo.6959427)
- **What it is:** Zenodo archive (375,091 bytes, MD5 578368eb0c86014462f109d1e8699693) containing four independent reductions of the JWST NIRSpec PRISM transmission spectrum of WASP-39 b (EUREKA, FIREFLY, TIBERIUS, ...), the underlying light-curve data and atmospheric model spectra including a 'no-CO2' model.

## `nature_co2_2022` — 'Identification of carbon dioxide in an exoplanet atmosphere' (Nature, 2023)

- **Landing page:** <https://www.nature.com/articles/s41586-022-05269-w>
- **Citation:** JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649
- **DOI:** [10.1038/s41586-022-05269-w](https://doi.org/10.1038/s41586-022-05269-w)
- **What it is:** JWST NIRSpec PRISM detection of CO2 (4.3 micron absorption) in the transmission spectrum of WASP-39 b.

## `zenodo_10161743` — Products and models for 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'

- **Landing page:** <https://zenodo.org/records/10161743>
- **Citation:** Carter, A. L. et al. 2024, Nature Astronomy 8, 1008 -- data via Zenodo
- **DOI:** [10.5281/zenodo.10161743](https://doi.org/10.5281/zenodo.10161743)
- **What it is:** Uniform four-instrument (0.5-5.2 micron) re-analysis of the WASP-39 b JWST transmission spectrum (Carter et al. 2024). The archive is 1.7 GB; AstroScout cites it but does not download it.

## `nature_benchmark_2024` — 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' (Nature Astronomy, 2024)

- **Landing page:** <https://www.nature.com/articles/s41550-024-02292-x>
- **Citation:** Carter, A. L. et al. 2024, Nature Astronomy 8, 1008
- **DOI:** [10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x)
- **What it is:** Combined four-instrument JWST transmission spectrum of WASP-39 b spanning 0.5-5.2 micron.

## `zenodo_7709712` — Data products for 'Early Release Science of the exoplanet WASP-39b with JWST NIRISS'

- **Landing page:** <https://zenodo.org/records/7709712>
- **Citation:** Feinstein, A. D. et al. 2023, Nature 614, 670 -- data via Zenodo
- **DOI:** [10.5281/zenodo.7709712](https://doi.org/10.5281/zenodo.7709712)
- **What it is:** Reduced NIRISS/SOSS transmission spectrum and light curves of WASP-39 b (137.7 MB; not downloaded by the default AstroScout run).

## `zenodo_7185300` — Reduced JWST NIRSpec G395H light curves of WASP-39 b (Alderson et al. 2023)

- **Landing page:** <https://zenodo.org/records/7185300>
- **Citation:** Alderson, L. et al. 2023, ApJL 948, L11 -- data via Zenodo
- **DOI:** [10.5281/zenodo.7185300](https://doi.org/10.5281/zenodo.7185300)
- **What it is:** Publicly available reduced spectroscopic light curves for the JWST NIRSpec G395H observation of WASP-39 b.

## `rubin` — Vera C. Rubin Observatory

- **Landing page:** <https://rubinobservatory.org/>
- **Citation:** NSF-DOE Vera C. Rubin Observatory
- **What it is:** 8.4 m ground-based survey telescope in Chile performing the 10-year Legacy Survey of Space and Time (LSST): ~1000 visits per field in ugrizy, difference-imaging alerts within 60 s, and Solar System object processing.

## `rubin_alerts` — Rubin alerts and brokers (Prompt Products documentation)

- **Landing page:** <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers>
- **API endpoint used:** `https://prompt-products.lsst.io/`
- **Citation:** NSF-DOE Vera C. Rubin Observatory (2026), Legacy Survey of Space and Time Prompt Products: alerts
- **DOI:** [10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139)
- **What it is:** Alert packets are world-public difference-image detections (variable stars, transients, moving objects) streamed to community brokers (ALeRCE, AMPEL, ANTARES, Babamul, Fink, Lasair, Pitt-Google). Rubin First Alerts began 2026-02-24.
- **Access notes:** Alerts are public; the Rubin Science Platform (PPDB, DP1/DP2 images) requires an RSP account with data rights.

## `rubin_data_access` — Rubin data access and analysis

- **Landing page:** <https://rubinobservatory.org/for-scientists/data-products/data-access>
- **What it is:** Official overview of the four access routes: Rubin Science Platform, alert brokers, Minor Planet Center submissions, and Independent Data Access Centers.

## `fink_lsst` — Fink/LSST public API

- **Landing page:** <https://api.lsst.fink-portal.org/>
- **API endpoint used:** `https://api.lsst.fink-portal.org/swagger.json`
- **Citation:** Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **What it is:** Community alert broker Fink's public REST API for Rubin/LSST alerts: /api/v1/objects, /sources, /conesearch, /explore, /tags, /sso, /ssoft, /resolver. No authentication is required for the read endpoints used here.
- **Access notes:** Read endpoints are public. Some endpoints are slow or return the doc string when called without required parameters; always check the response content type.

## `fink_ssoft` — Fink/LSST Solar System Object Fink Table (SSoFT)

- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **API endpoint used:** `https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True`
- **Citation:** Fink/LSST SSoFT (Fink broker)
- **What it is:** Auxiliary table produced by Fink from Rubin SSO detections: per-object absolute magnitudes H in LSST bands (HG or HG1G2 fits), chi2red, last detection epoch and detection counts. Query with ?schema=True for the full column list.
- **Access notes:** Default output format is parquet; use output-format=json or csv for small requests.

## `fink_sso` — Fink/LSST Solar System Object light curves

- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **API endpoint used:** `https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=<designation>&output-format=json`
- **Citation:** Fink/LSST SSO endpoint; Rubin Solar System Processing
- **What it is:** Rubin difference-imaging detections (diaSources) matched by the Solar System Processing to a known SSO designation, returned as a per-detection light curve with band-prefixed photometry columns (psfFlux in nJy, midpointMjdTai, ra/dec, etc.).

## `lsst_ivezic_2019` — LSST science book paper (Ivezic et al. 2019)

- **Landing page:** <https://doi.org/10.3847/1538-4357/ab042c>
- **Citation:** Ivezic, Z. et al. 2019, ApJ 873, 111, 'LSST: From Science Drivers to Reference Design and Anticipated Data Products'
- **DOI:** [10.3847/1538-4357/ab042c](https://doi.org/10.3847/1538-4357/ab042c)
- **What it is:** Overview of the Legacy Survey of Space and Time and its science goals, including Solar System populations and exoplanet microlensing/transit science.

## `legacysurvey` — Legacy Survey (DESI Legacy Imaging Surveys)

- **Landing page:** <https://www.legacysurvey.org/>
- **Citation:** Dey, A. et al. 2019, AJ 157, 168, 'Overview of the DESI Legacy Imaging Surveys'
- **DOI:** [10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)
- **What it is:** Public imaging surveys (BASS, MzLS, DECaLS) combined into Data Releases DR9/DR10: grz (DR9) and griz (DR10) optical coadds over ~20,000 deg^2, with Tractor source catalogs.

## `legacysurvey_viewer` — Legacy Survey viewer and cutout service

- **Landing page:** <https://www.legacysurvey.org/viewer>
- **API endpoint used:** `https://www.legacysurvey.org/viewer/cutout.fits?ra=<ra>&dec=<dec>&layer=ls-dr10&size=<pixels>`
- **Citation:** Legacy Survey viewer (legacysurvey.org)
- **What it is:** FITS cutout service returning a (size x size x N_bands) float32 image cube with a TAN WCS header; layer ls-dr10 is griz. Useful for inspecting any sky position in the Legacy Survey footprint.

## `datalab` — NOIRLab Astro Data Lab

- **Landing page:** <https://datalab.noirlab.edu/>
- **API endpoint used:** `https://datalab.noirlab.edu/tap/sync`
- **Citation:** NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **What it is:** NOIRLab's science platform hosting the Legacy Survey DR10 Tractor catalogs (ls_dr10.tractor, ls_dr10.bricks, ...) and pre-computed cross-match tables (e.g. ls_dr10.x1p5__tractor__gaia_dr3__gaia_source) via TAP.
- **Access notes:** TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.

## `legacysurvey_dr10_docs` — Legacy Survey DR10 documentation

- **Landing page:** <https://www.legacysurvey.org/dr10/description/>
- **What it is:** Release notes and data-model description for Legacy Survey DR10 (griz imaging, Tractor catalogs, photometric zeropoints).

## `desi` — Dark Energy Spectroscopic Instrument (DESI)

- **Landing page:** <https://www.desi.lbl.gov/>
- **Citation:** DESI Collaboration (DESI instrument and survey)
- **What it is:** 5000-fiber wide-field multi-object spectrograph on the Mayall 4 m telescope at Kitt Peak; measures redshifts of ~40 million galaxies, quasars and stars over 14,000 deg^2 (0.36-1.8 micron).

## `desi_dr1` — DESI Data Release 1 (DR1) public data portal

- **Landing page:** <https://data.desi.lbl.gov/public/dr1/>
- **API endpoint used:** `https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/`
- **Citation:** DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/
- **What it is:** DESI DR1 spectroscopic data: per-tile and HEALPix coadd spectra (spectra-*.fits), Redrock redshift fits (redrock-*.fits), emission-line catalogs (emline-*.fits), and the redshift catalog (zcatalog).
- **Access notes:** Coadd FITS files are large (hundreds of MB); AstroScout reads individual rows with HTTP Range requests or uses the small per-tile redrock/emline products.

## `desi_dr1_docs` — DESI DR1 documentation

- **Landing page:** <https://data.desi.lbl.gov/doc/releases/dr1/>
- **What it is:** Official DR1 release documentation: file layout, data model, caveats and citation guidance.

## `gaia` — ESA Gaia mission

- **Landing page:** <https://www.cosmos.esa.int/web/gaia>
- **Citation:** Gaia Collaboration, Vallenari, A. et al. 2023, A&A 674, A1
- **DOI:** [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)
- **What it is:** Astrometric space mission mapping 1.8 billion stars; Gaia DR3 (June 2022) provides positions, parallaxes, proper motions, photometry, radial velocities, non-single-star orbital solutions and Solar System object astrometry.

## `gaia_archive` — Gaia Archive (ESA/DPAC)

- **Landing page:** <https://gea.esac.esa.int/archive/>
- **API endpoint used:** `https://gea.esac.esa.int/tap-server/tap/sync`
- **Citation:** Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **What it is:** Official Gaia TAP archive. Tables used: gaiadr3.gaia_source (5-parameter astrometric solutions, RUWE, excess noise), gaiadr3.nss_two_body_orbit (astrometric/orbital non-single-star solutions), gaiadr3.sso_observation (Solar System object astrometry), gaiadr3.hipparcos2_best_neighbour (Hipparcos-2 cross-match).
- **Access notes:** TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.

## `gaia_dr3_nss_paper` — Gaia DR3 non-single-star catalogue paper (Halbwachs et al. 2023)

- **Landing page:** <https://doi.org/10.1051/0004-6361/202243934>
- **Citation:** Halbwachs, J.-L. et al. 2023, A&A 674, A9, 'Gaia Data Release 3: Astrometric binary star processing'
- **DOI:** [10.1051/0004-6361/202243934](https://doi.org/10.1051/0004-6361/202243934)
- **What it is:** Description of the Gaia DR3 non-single-star (NSS) tables, including astrometric two-body orbital solutions that can reveal brown-dwarf or stellar companions and some long-period giant planets.

## `gaia_dr3_sso` — Gaia DR3 Solar System object astrometry

- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Citation:** Gaia Collaboration, David, P. et al. 2023, A&A 674, A11 (Gaia DR3 Solar System objects)
- **What it is:** gaiadr3.sso_observation contains ~23 million astrometric observations of ~150,000 Solar System objects (asteroids, TNOs, comets) observed by Gaia; used for orbit improvement and residual checks.

## `gaia_ruwe_docs` — Gaia DR3 astrometric quality documentation (RUWE, excess noise)

- **Landing page:** <https://www.cosmos.esa.int/web/gaia/dr3>
- **What it is:** Gaia DR3 release documentation explaining RUWE (re-normalised unit-weight error) and astrometric excess noise; RUWE > 1.4 indicates a poor single-star fit, often caused by an unresolved companion.

## `hipparcos` — Hipparcos mission (ESA, 1989-1993)

- **Landing page:** <https://www.cosmos.esa.int/web/hipparcos>
- **Citation:** ESA 1997, The Hipparcos and Tycho Catalogues, ESA SP-1200
- **What it is:** ESA's Hipparcos satellite produced the first space-based astrometric catalogue: positions, parallaxes and proper motions for 118,218 stars, with epoch J1991.25. The Hipparcos-2 re-reduction (van Leeuwen 2007) is VizieR catalogue I/311.

## `hip2_catalog` — Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2

- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **API endpoint used:** `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2`
- **Citation:** van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **What it is:** Re-reduced Hipparcos catalogue (van Leeuwen 2007): astrometry, parallaxes, proper motions, photometry for 117,955 stars. AstroScout queries the Harvard VizieR mirror because the main CDS host was unavailable from the build environment.
- **Access notes:** VizieR ASU query parameters: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=<arcsec>, -out=<columns>, -out.max=<n>; response is TSV with '#' comment headers.

## `vizier` — VizieR catalogue service (CDS, Strasbourg)

- **Landing page:** <https://vizier.cds.unistra.fr/>
- **API endpoint used:** `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv`
- **Citation:** VizieR Online Data Catalog, CDS, Strasbourg
- **What it is:** CDS's catalogue database and ASU query service; mirrors exist worldwide (Harvard mirror used here for Hipparcos-2).

## `hgca_paper` — Hipparcos-Gaia Catalog of Accelerations (Brandt 2021)

- **Landing page:** <https://doi.org/10.3847/1538-4365/abf93c>
- **Citation:** Brandt, T. D. 2021, ApJS 254, 42, 'The Hipparcos-Gaia Catalog of Accelerations: Gaia EDR3 Edition'
- **DOI:** [10.3847/1538-4365/abf93c](https://doi.org/10.3847/1538-4365/abf93c)
- **What it is:** Combines Hipparcos and Gaia astrometry to measure long-baseline proper-motion anomalies caused by companions; the methodological reference for Hipparcos-Gaia acceleration analysis.

## `mpc` — Minor Planet Center (IAU)

- **Landing page:** <https://www.minorplanetcenter.net/>
- **API endpoint used:** `https://data.minorplanetcenter.net/api/get-obs`
- **Citation:** Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **What it is:** IAU's clearing house for astrometric observations, orbits and designations of Solar System objects. The get-obs API returns the archived astrometric observations (80-column format) for a designation.
- **Access notes:** The get-obs endpoint takes a GET request with a JSON body and Content-Type: application/json: {'desigs': ['<name or number>'], 'output_format': ['OBS80']}. A plain POST returns 405.

## `jpl_sbdb` — JPL Small-Body Database (SBDB) and API

- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **API endpoint used:** `https://ssd-api.jpl.nasa.gov/sbdb.api`
- **Citation:** JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **What it is:** JPL's authoritative physical and orbital database for asteroids and comets; the API returns orbit elements, physical parameters (H magnitude, diameter, albedo) and close-approach data.

## `jpl_horizons` — JPL Horizons ephemeris system and API

- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **API endpoint used:** `https://ssd.jpl.nasa.gov/api/horizons.api`
- **Citation:** JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **What it is:** High-precision ephemerides for Solar System bodies; used to predict an asteroid's apparent RA/Dec and phase angle at an observation epoch and to compute (O-C) residuals.
- **Access notes:** Use format=json; the ephemeris table sits between $$SOE and $$EOE in result. COMMAND='433' for asteroid 433; CENTER='500@399' for geocentric.

## `simbad` — SIMBAD astronomical database (CDS)

- **Landing page:** <https://simbad.cds.unistra.fr/>
- **Citation:** SIMBAD Astronomical Database, CDS, Strasbourg
- **What it is:** Reference database for astronomical object names, identifiers, coordinates and bibliographic links.
- **Access notes:** The CDS host was not reachable from the build environment; name resolution in AstroScout uses the NASA Exoplanet Archive (planets/hosts) and JPL SBDB (asteroids) instead, with SIMBAD links provided for readers.

## `sesame` — Sesame name resolver (CDS)

- **Landing page:** <https://cds.unistra.fr/cgi-bin/nph-sesame>
- **What it is:** CDS name resolver that maps object names to coordinates and cross-identifications.
- **Access notes:** Not reachable from the build environment at time of writing.

## `astropy` — Astropy (time scales, units, FITS, tables)

- **Landing page:** <https://www.astropy.org/>
- **API endpoint used:** `https://docs.astropy.org/en/stable/time/`
- **Citation:** Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ 935, 167
- **DOI:** [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- **What it is:** Astropy core package used for time-scale conversions (UTC/TAI/TT/TDB/TCB), FITS and table I/O and WCS handling.

## `arxiv` — arXiv API

- **Landing page:** <https://arxiv.org/>
- **API endpoint used:** `https://export.arxiv.org/api/query`
- **Citation:** arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html
- **What it is:** arXiv Atom API for searching preprints by title/abstract/author; used by the literature-prior check to find prior work on a named object.
- **Access notes:** Queries are rate-limited; the pipeline waits between requests and stores the raw Atom XML as evidence.

## `openalex` — OpenAlex

- **Landing page:** <https://openalex.org/>
- **API endpoint used:** `https://api.openalex.org/works`
- **Citation:** OpenAlex (OurResearch), https://openalex.org/
- **What it is:** Open scholarly catalogue of works, authors, venues and DOIs; used for literature search and for DOI metadata verification.
- **Access notes:** A free API key is recommended for higher daily budgets; without one the shared budget may rate-limit (HTTP 429).

## `crossref` — Crossref REST API

- **Landing page:** <https://www.crossref.org/>
- **API endpoint used:** `https://api.crossref.org/works`
- **Citation:** Crossref, https://www.crossref.org/
- **What it is:** DOI registration agency metadata API; used as an additional literature/DOI lookup.
- **Access notes:** Can rate-limit (HTTP 429) from shared IPs; the pipeline treats 429 as a recorded caveat.
