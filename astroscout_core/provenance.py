"""Registry of authoritative astronomy data sources, archives and references.

Every evidence record and report cites one of these entries.  The registry is
deliberately explicit about:

* ``url``      -- human landing page / documentation (what a reader should open)
* ``api``      -- machine endpoint actually queried (when different from ``url``)
* ``citation`` -- how the source should be cited
* ``doi``      -- DOI when one exists (never invented; omitted when unknown)
* ``notes``    -- access / terms caveats relevant to the evidence

DOIs and citations were chosen from the primary mission/catalogue papers.  If a
DOI is absent here it is because no stable DOI was verified for that specific
service; the canonical archive URL is cited instead.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class Source:
    key: str
    name: str
    url: str
    description: str
    api: str | None = None
    citation: str | None = None
    doi: str | None = None
    notes: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def links(self) -> list[str]:
        out = [self.url]
        if self.api and self.api != self.url:
            out.append(self.api)
        if self.doi:
            out.append(f"https://doi.org/{self.doi}")
        return out


def _s(**kw: Any) -> Source:
    return Source(**kw)


SOURCES: dict[str, Source] = {
    # ------------------------------------------------------------------ NASA Exoplanet Archive
    "exoplanet_archive": _s(
        key="exoplanet_archive",
        name="NASA Exoplanet Archive",
        url="https://exoplanetarchive.ipac.caltech.edu/",
        api="https://exoplanetarchive.ipac.caltech.edu/TAP/sync",
        description="NASA's authoritative archive of confirmed exoplanets, candidates (TESS TOI, Kepler KOI) and host-star properties. The `ps` table is the confirmed-planet table; `toi` is the TESS Project Candidates table; `CUMULATIVE` is the cumulative Kepler KOI table.",
        citation="NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)",
        notes="TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.",
    ),
    "exoplanet_archive_tap_docs": _s(
        key="exoplanet_archive_tap_docs",
        name="NASA Exoplanet Archive TAP documentation",
        url="https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html",
        description="Official documentation for the Exoplanet Archive Table Access Protocol service, table names and column definitions.",
    ),
    # ------------------------------------------------------------------ MAST / TESS / Kepler / JWST
    "mast": _s(
        key="mast",
        name="Mikulski Archive for Space Telescopes (MAST)",
        url="https://mast.stsci.edu/",
        api="https://mast.stsci.edu/api/v0/invoke",
        description="STScI archive hosting TESS, Kepler, JWST and Hubble data products. The CAOM API (Mast.Caom.Filtered) lists observations and the Download API returns FITS products.",
        citation="Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute",
        notes="API requests are JSON POSTs to /api/v0/invoke with {'request': <json string>}. Product files are fetched from https://mast.stsci.edu/api/v0.1/Download/file?uri=<dataURL>.",
    ),
    "mast_api_docs": _s(
        key="mast_api_docs",
        name="MAST API documentation",
        url="https://mast.stsci.edu/api/v0/",
        description="Documentation for MAST CAOM queries and product downloads.",
    ),
    "tess_mission": _s(
        key="tess_mission",
        name="TESS mission paper (Ricker et al. 2015)",
        url="https://doi.org/10.1117/1.JATIS.1.1.014003",
        description="Transiting Exoplanet Survey Satellite mission overview: wide-field, bright-star transit survey in a 13.7-day lunar-resonant orbit; 2-minute cadence targets plus 30-minute full-frame images.",
        citation="Ricker, G. R. et al. 2015, JATIS 1, 014003, 'Transiting Exoplanet Survey Satellite (TESS)'",
        doi="10.1117/1.JATIS.1.1.014003",
    ),
    "tess_spoc": _s(
        key="tess_spoc",
        name="TESS Science Processing Operations Center (SPOC) light curves",
        url="https://archive.stsci.edu/missions-and-data/tess",
        api="https://mast.stsci.edu/api/v0/invoke",
        description="SPOC pipeline light curves: PDCSAP_FLUX is corrected for crowding and systematics using cotrending basis vectors; QUALITY flags mark bad cadences.",
        citation="Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)",
        notes="Delivered through MAST as *_lc.fits (2-min or 20-s cadence target pixel files reduced to light curves).",
    ),
    "kepler_mission": _s(
        key="kepler_mission",
        name="Kepler mission paper (Borucki et al. 2010)",
        url="https://doi.org/10.1126/science.1185402",
        description="Kepler mission overview: 0.95 m space telescope monitoring ~150,000 stars in a fixed 115 deg^2 field for 4 years to detect Earth-size transiting planets.",
        citation="Borucki, W. J. et al. 2010, Science 327, 977, 'Kepler Planet-Detection Mission: Introduction and First Results'",
        doi="10.1126/science.1185402",
    ),
    "kepler_koi": _s(
        key="kepler_koi",
        name="Kepler cumulative KOI table (Thompson et al. 2018, DR25)",
        url="https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf",
        api="https://exoplanetarchive.ipac.caltech.edu/TAP/sync",
        description="Kepler Objects of Interest (KOIs) from the final DR25 transit search; available in the Exoplanet Archive TAP as the CUMULATIVE table (kepoi_name, kepler_name, koi_disposition, koi_period, koi_depth, koi_duration, koi_model_snr, ...).",
        citation="Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'",
        doi="10.3847/1538-4365/aab4f9",
    ),
    "jwst_ers_1366": _s(
        key="jwst_ers_1366",
        name="JWST Transiting Exoplanet Community ERS programme 1366",
        url="https://www.stsci.edu/jwst/science-execution/program-information?id=1366",
        api="https://mast.stsci.edu/api/v0/invoke",
        description="JWST Early Release Science programme 1366: panchromatic transmission spectroscopy of WASP-39 b with NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H, plus other transiting planets.",
        citation="JWST Transiting Exoplanet Community Early Release Science Team; STScI program 1366",
        notes="MAST products for program 1366 are public immediately (ERS data have no proprietary period).",
    ),
    "jwst_mission": _s(
        key="jwst_mission",
        name="James Webb Space Telescope mission overview (Gardner et al. 2006)",
        url="https://doi.org/10.1007/s11214-006-8315-7",
        description="6.5 m infrared space observatory; for exoplanets it is primarily a follow-up and atmospheric-characterisation facility rather than a wide-field transit discovery survey.",
        citation="Gardner, J. P. et al. 2006, Space Science Reviews 123, 485",
        doi="10.1007/s11214-006-8315-7",
    ),
    "zenodo_6959427": _s(
        key="zenodo_6959427",
        name="Data & model products for 'Identification of carbon dioxide in an exoplanet atmosphere' (WASP-39 b, JWST NIRSpec PRISM)",
        url="https://zenodo.org/records/6959427",
        api="https://zenodo.org/api/records/6959427",
        description="Zenodo archive (375,091 bytes, MD5 578368eb0c86014462f109d1e8699693) containing four independent reductions of the JWST NIRSpec PRISM transmission spectrum of WASP-39 b (EUREKA, FIREFLY, TIBERIUS, ...), the underlying light-curve data and atmospheric model spectra including a 'no-CO2' model.",
        citation="JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649 -- data via Zenodo",
        doi="10.5281/zenodo.6959427",
    ),
    "nature_co2_2022": _s(
        key="nature_co2_2022",
        name="'Identification of carbon dioxide in an exoplanet atmosphere' (Nature, 2023)",
        url="https://www.nature.com/articles/s41586-022-05269-w",
        description="JWST NIRSpec PRISM detection of CO2 (4.3 micron absorption) in the transmission spectrum of WASP-39 b.",
        citation="JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649",
        doi="10.1038/s41586-022-05269-w",
    ),
    "zenodo_10161743": _s(
        key="zenodo_10161743",
        name="Products and models for 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'",
        url="https://zenodo.org/records/10161743",
        description="Uniform four-instrument (0.5-5.2 micron) re-analysis of the WASP-39 b JWST transmission spectrum (Carter et al. 2024). The archive is 1.7 GB; AstroScout cites it but does not download it.",
        citation="Carter, A. L. et al. 2024, Nature Astronomy 8, 1008 -- data via Zenodo",
        doi="10.5281/zenodo.10161743",
    ),
    "nature_benchmark_2024": _s(
        key="nature_benchmark_2024",
        name="'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b' (Nature Astronomy, 2024)",
        url="https://www.nature.com/articles/s41550-024-02292-x",
        description="Combined four-instrument JWST transmission spectrum of WASP-39 b spanning 0.5-5.2 micron.",
        citation="Carter, A. L. et al. 2024, Nature Astronomy 8, 1008",
        doi="10.1038/s41550-024-02292-x",
    ),
    "zenodo_7709712": _s(
        key="zenodo_7709712",
        name="Data products for 'Early Release Science of the exoplanet WASP-39b with JWST NIRISS'",
        url="https://zenodo.org/records/7709712",
        description="Reduced NIRISS/SOSS transmission spectrum and light curves of WASP-39 b (137.7 MB; not downloaded by the default AstroScout run).",
        citation="Feinstein, A. D. et al. 2023, Nature 614, 670 -- data via Zenodo",
        doi="10.5281/zenodo.7709712",
    ),
    "zenodo_7185300": _s(
        key="zenodo_7185300",
        name="Reduced JWST NIRSpec G395H light curves of WASP-39 b (Alderson et al. 2023)",
        url="https://zenodo.org/records/7185300",
        description="Publicly available reduced spectroscopic light curves for the JWST NIRSpec G395H observation of WASP-39 b.",
        citation="Alderson, L. et al. 2023, ApJL 948, L11 -- data via Zenodo",
        doi="10.5281/zenodo.7185300",
    ),
    # ------------------------------------------------------------------ Rubin / LSST / Fink
    "rubin": _s(
        key="rubin",
        name="Vera C. Rubin Observatory",
        url="https://rubinobservatory.org/",
        description="8.4 m ground-based survey telescope in Chile performing the 10-year Legacy Survey of Space and Time (LSST): ~1000 visits per field in ugrizy, difference-imaging alerts within 60 s, and Solar System object processing.",
        citation="NSF-DOE Vera C. Rubin Observatory",
    ),
    "rubin_alerts": _s(
        key="rubin_alerts",
        name="Rubin alerts and brokers (Prompt Products documentation)",
        url="https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers",
        api="https://prompt-products.lsst.io/",
        description="Alert packets are world-public difference-image detections (variable stars, transients, moving objects) streamed to community brokers (ALeRCE, AMPEL, ANTARES, Babamul, Fink, Lasair, Pitt-Google). Rubin First Alerts began 2026-02-24.",
        citation="NSF-DOE Vera C. Rubin Observatory (2026), Legacy Survey of Space and Time Prompt Products: alerts",
        doi="10.71929/rubin/3020139",
        notes="Alerts are public; the Rubin Science Platform (PPDB, DP1/DP2 images) requires an RSP account with data rights.",
    ),
    "rubin_data_access": _s(
        key="rubin_data_access",
        name="Rubin data access and analysis",
        url="https://rubinobservatory.org/for-scientists/data-products/data-access",
        description="Official overview of the four access routes: Rubin Science Platform, alert brokers, Minor Planet Center submissions, and Independent Data Access Centers.",
    ),
    "fink_lsst": _s(
        key="fink_lsst",
        name="Fink/LSST public API",
        url="https://api.lsst.fink-portal.org/",
        api="https://api.lsst.fink-portal.org/swagger.json",
        description="Community alert broker Fink's public REST API for Rubin/LSST alerts: /api/v1/objects, /sources, /conesearch, /explore, /tags, /sso, /ssoft, /resolver. No authentication is required for the read endpoints used here.",
        citation="Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API",
        doi="10.1093/mnras/staa3385",
        notes="Read endpoints are public. Some endpoints are slow or return the doc string when called without required parameters; always check the response content type.",
    ),
    "fink_ssoft": _s(
        key="fink_ssoft",
        name="Fink/LSST Solar System Object Fink Table (SSoFT)",
        url="https://api.lsst.fink-portal.org/api/v1/ssoft",
        api="https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True",
        description="Auxiliary table produced by Fink from Rubin SSO detections: per-object absolute magnitudes H in LSST bands (HG or HG1G2 fits), chi2red, last detection epoch and detection counts. Query with ?schema=True for the full column list.",
        citation="Fink/LSST SSoFT (Fink broker)",
        notes="Default output format is parquet; use output-format=json or csv for small requests.",
    ),
    "fink_sso": _s(
        key="fink_sso",
        name="Fink/LSST Solar System Object light curves",
        url="https://api.lsst.fink-portal.org/api/v1/sso",
        api="https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=<designation>&output-format=json",
        description="Rubin difference-imaging detections (diaSources) matched by the Solar System Processing to a known SSO designation, returned as a per-detection light curve with band-prefixed photometry columns (psfFlux in nJy, midpointMjdTai, ra/dec, etc.).",
        citation="Fink/LSST SSO endpoint; Rubin Solar System Processing",
    ),
    "lsst_ivezic_2019": _s(
        key="lsst_ivezic_2019",
        name="LSST science book paper (Ivezic et al. 2019)",
        url="https://doi.org/10.3847/1538-4357/ab042c",
        description="Overview of the Legacy Survey of Space and Time and its science goals, including Solar System populations and exoplanet microlensing/transit science.",
        citation="Ivezic, Z. et al. 2019, ApJ 873, 111, 'LSST: From Science Drivers to Reference Design and Anticipated Data Products'",
        doi="10.3847/1538-4357/ab042c",
    ),
    # ------------------------------------------------------------------ Legacy Survey / Data Lab
    "legacysurvey": _s(
        key="legacysurvey",
        name="Legacy Survey (DESI Legacy Imaging Surveys)",
        url="https://www.legacysurvey.org/",
        description="Public imaging surveys (BASS, MzLS, DECaLS) combined into Data Releases DR9/DR10: grz (DR9) and griz (DR10) optical coadds over ~20,000 deg^2, with Tractor source catalogs.",
        citation="Dey, A. et al. 2019, AJ 157, 168, 'Overview of the DESI Legacy Imaging Surveys'",
        doi="10.3847/1538-3881/ab089d",
    ),
    "legacysurvey_viewer": _s(
        key="legacysurvey_viewer",
        name="Legacy Survey viewer and cutout service",
        url="https://www.legacysurvey.org/viewer",
        api="https://www.legacysurvey.org/viewer/cutout.fits?ra=<ra>&dec=<dec>&layer=ls-dr10&size=<pixels>",
        description="FITS cutout service returning a (size x size x N_bands) float32 image cube with a TAN WCS header; layer ls-dr10 is griz. Useful for inspecting any sky position in the Legacy Survey footprint.",
        citation="Legacy Survey viewer (legacysurvey.org)",
    ),
    "datalab": _s(
        key="datalab",
        name="NOIRLab Astro Data Lab",
        url="https://datalab.noirlab.edu/",
        api="https://datalab.noirlab.edu/tap/sync",
        description="NOIRLab's science platform hosting the Legacy Survey DR10 Tractor catalogs (ls_dr10.tractor, ls_dr10.bricks, ...) and pre-computed cross-match tables (e.g. ls_dr10.x1p5__tractor__gaia_dr3__gaia_source) via TAP.",
        citation="NOIRLab Astro Data Lab (Legacy Survey DR10 tables)",
        notes="TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.",
    ),
    "legacysurvey_dr10_docs": _s(
        key="legacysurvey_dr10_docs",
        name="Legacy Survey DR10 documentation",
        url="https://www.legacysurvey.org/dr10/description/",
        description="Release notes and data-model description for Legacy Survey DR10 (griz imaging, Tractor catalogs, photometric zeropoints).",
    ),
    # ------------------------------------------------------------------ DESI
    "desi": _s(
        key="desi",
        name="Dark Energy Spectroscopic Instrument (DESI)",
        url="https://www.desi.lbl.gov/",
        description="5000-fiber wide-field multi-object spectrograph on the Mayall 4 m telescope at Kitt Peak; measures redshifts of ~40 million galaxies, quasars and stars over 14,000 deg^2 (0.36-1.8 micron).",
        citation="DESI Collaboration (DESI instrument and survey)",
    ),
    "desi_dr1": _s(
        key="desi_dr1",
        name="DESI Data Release 1 (DR1) public data portal",
        url="https://data.desi.lbl.gov/public/dr1/",
        api="https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/",
        description="DESI DR1 spectroscopic data: per-tile and HEALPix coadd spectra (spectra-*.fits), Redrock redshift fits (redrock-*.fits), emission-line catalogs (emline-*.fits), and the redshift catalog (zcatalog).",
        citation="DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/",
        notes="Coadd FITS files are large (hundreds of MB); AstroScout reads individual rows with HTTP Range requests or uses the small per-tile redrock/emline products.",
    ),
    "desi_dr1_docs": _s(
        key="desi_dr1_docs",
        name="DESI DR1 documentation",
        url="https://data.desi.lbl.gov/doc/releases/dr1/",
        description="Official DR1 release documentation: file layout, data model, caveats and citation guidance.",
    ),
    # ------------------------------------------------------------------ Gaia
    "gaia": _s(
        key="gaia",
        name="ESA Gaia mission",
        url="https://www.cosmos.esa.int/web/gaia",
        description="Astrometric space mission mapping 1.8 billion stars; Gaia DR3 (June 2022) provides positions, parallaxes, proper motions, photometry, radial velocities, non-single-star orbital solutions and Solar System object astrometry.",
        citation="Gaia Collaboration, Vallenari, A. et al. 2023, A&A 674, A1",
        doi="10.1051/0004-6361/202243940",
    ),
    "gaia_archive": _s(
        key="gaia_archive",
        name="Gaia Archive (ESA/DPAC)",
        url="https://gea.esac.esa.int/archive/",
        api="https://gea.esac.esa.int/tap-server/tap/sync",
        description="Official Gaia TAP archive. Tables used: gaiadr3.gaia_source (5-parameter astrometric solutions, RUWE, excess noise), gaiadr3.nss_two_body_orbit (astrometric/orbital non-single-star solutions), gaiadr3.sso_observation (Solar System object astrometry), gaiadr3.hipparcos2_best_neighbour (Hipparcos-2 cross-match).",
        citation="Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/",
        notes="TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.",
    ),
    "gaia_dr3_nss_paper": _s(
        key="gaia_dr3_nss_paper",
        name="Gaia DR3 non-single-star catalogue paper (Halbwachs et al. 2023)",
        url="https://doi.org/10.1051/0004-6361/202243934",
        description="Description of the Gaia DR3 non-single-star (NSS) tables, including astrometric two-body orbital solutions that can reveal brown-dwarf or stellar companions and some long-period giant planets.",
        citation="Halbwachs, J.-L. et al. 2023, A&A 674, A9, 'Gaia Data Release 3: Astrometric binary star processing'",
        doi="10.1051/0004-6361/202243934",
    ),
    "gaia_dr3_sso": _s(
        key="gaia_dr3_sso",
        name="Gaia DR3 Solar System object astrometry",
        url="https://gea.esac.esa.int/archive/",
        description="gaiadr3.sso_observation contains ~23 million astrometric observations of ~150,000 Solar System objects (asteroids, TNOs, comets) observed by Gaia; used for orbit improvement and residual checks.",
        citation="Gaia Collaboration, David, P. et al. 2023, A&A 674, A11 (Gaia DR3 Solar System objects)",
    ),
    "gaia_ruwe_docs": _s(
        key="gaia_ruwe_docs",
        name="Gaia DR3 astrometric quality documentation (RUWE, excess noise)",
        url="https://www.cosmos.esa.int/web/gaia/dr3",
        description="Gaia DR3 release documentation explaining RUWE (re-normalised unit-weight error) and astrometric excess noise; RUWE > 1.4 indicates a poor single-star fit, often caused by an unresolved companion.",
    ),
    # ------------------------------------------------------------------ Hipparcos / VizieR
    "hipparcos": _s(
        key="hipparcos",
        name="Hipparcos mission (ESA, 1989-1993)",
        url="https://www.cosmos.esa.int/web/hipparcos",
        description="ESA's Hipparcos satellite produced the first space-based astrometric catalogue: positions, parallaxes and proper motions for 118,218 stars, with epoch J1991.25. The Hipparcos-2 re-reduction (van Leeuwen 2007) is VizieR catalogue I/311.",
        citation="ESA 1997, The Hipparcos and Tycho Catalogues, ESA SP-1200",
    ),
    "hip2_catalog": _s(
        key="hip2_catalog",
        name="Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2",
        url="https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2",
        api="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2",
        description="Re-reduced Hipparcos catalogue (van Leeuwen 2007): astrometry, parallaxes, proper motions, photometry for 117,955 stars. AstroScout queries the Harvard VizieR mirror because the main CDS host was unavailable from the build environment.",
        citation="van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'",
        doi="10.1051/0004-6361:20078357",
        notes="VizieR ASU query parameters: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=<arcsec>, -out=<columns>, -out.max=<n>; response is TSV with '#' comment headers.",
    ),
    "vizier": _s(
        key="vizier",
        name="VizieR catalogue service (CDS, Strasbourg)",
        url="https://vizier.cds.unistra.fr/",
        api="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
        description="CDS's catalogue database and ASU query service; mirrors exist worldwide (Harvard mirror used here for Hipparcos-2).",
        citation="VizieR Online Data Catalog, CDS, Strasbourg",
    ),
    "hgca_paper": _s(
        key="hgca_paper",
        name="Hipparcos-Gaia Catalog of Accelerations (Brandt 2021)",
        url="https://doi.org/10.3847/1538-4365/abf93c",
        description="Combines Hipparcos and Gaia astrometry to measure long-baseline proper-motion anomalies caused by companions; the methodological reference for Hipparcos-Gaia acceleration analysis.",
        citation="Brandt, T. D. 2021, ApJS 254, 42, 'The Hipparcos-Gaia Catalog of Accelerations: Gaia EDR3 Edition'",
        doi="10.3847/1538-4365/abf93c",
    ),
    # ------------------------------------------------------------------ Solar System services
    "mpc": _s(
        key="mpc",
        name="Minor Planet Center (IAU)",
        url="https://www.minorplanetcenter.net/",
        api="https://data.minorplanetcenter.net/api/get-obs",
        description="IAU's clearing house for astrometric observations, orbits and designations of Solar System objects. The get-obs API returns the archived astrometric observations (80-column format) for a designation.",
        citation="Minor Planet Center (IAU), https://www.minorplanetcenter.net/",
        notes="The get-obs endpoint takes a GET request with a JSON body and Content-Type: application/json: {'desigs': ['<name or number>'], 'output_format': ['OBS80']}. A plain POST returns 405.",
    ),
    "jpl_sbdb": _s(
        key="jpl_sbdb",
        name="JPL Small-Body Database (SBDB) and API",
        url="https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html",
        api="https://ssd-api.jpl.nasa.gov/sbdb.api",
        description="JPL's authoritative physical and orbital database for asteroids and comets; the API returns orbit elements, physical parameters (H magnitude, diameter, albedo) and close-approach data.",
        citation="JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API",
    ),
    "jpl_horizons": _s(
        key="jpl_horizons",
        name="JPL Horizons ephemeris system and API",
        url="https://ssd.jpl.nasa.gov/horizons/",
        api="https://ssd.jpl.nasa.gov/api/horizons.api",
        description="High-precision ephemerides for Solar System bodies; used to predict an asteroid's apparent RA/Dec and phase angle at an observation epoch and to compute (O-C) residuals.",
        citation="JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API",
        notes="Use format=json; the ephemeris table sits between $$SOE and $$EOE in result. COMMAND='433' for asteroid 433; CENTER='500@399' for geocentric.",
    ),
    # ------------------------------------------------------------------ Name resolvers
    "simbad": _s(
        key="simbad",
        name="SIMBAD astronomical database (CDS)",
        url="https://simbad.cds.unistra.fr/",
        description="Reference database for astronomical object names, identifiers, coordinates and bibliographic links.",
        citation="SIMBAD Astronomical Database, CDS, Strasbourg",
        notes="The CDS host was not reachable from the build environment; name resolution in AstroScout uses the NASA Exoplanet Archive (planets/hosts) and JPL SBDB (asteroids) instead, with SIMBAD links provided for readers.",
    ),
    "sesame": _s(
        key="sesame",
        name="Sesame name resolver (CDS)",
        url="https://cds.unistra.fr/cgi-bin/nph-sesame",
        description="CDS name resolver that maps object names to coordinates and cross-identifications.",
        notes="Not reachable from the build environment at time of writing.",
    ),
    "astropy": _s(
        key="astropy",
        name="Astropy (time scales, units, FITS, tables)",
        url="https://www.astropy.org/",
        api="https://docs.astropy.org/en/stable/time/",
        description="Astropy core package used for time-scale conversions (UTC/TAI/TT/TDB/TCB), FITS and table I/O and WCS handling.",
        citation="Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ 935, 167",
        doi="10.3847/1538-4357/ac7c74",
    ),
    # ------------------------------------------------------------------ literature APIs
    "arxiv": _s(
        key="arxiv",
        name="arXiv API",
        url="https://arxiv.org/",
        api="https://export.arxiv.org/api/query",
        description="arXiv Atom API for searching preprints by title/abstract/author; used by the literature-prior check to find prior work on a named object.",
        citation="arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html",
        notes="Queries are rate-limited; the pipeline waits between requests and stores the raw Atom XML as evidence.",
    ),
    "openalex": _s(
        key="openalex",
        name="OpenAlex",
        url="https://openalex.org/",
        api="https://api.openalex.org/works",
        description="Open scholarly catalogue of works, authors, venues and DOIs; used for literature search and for DOI metadata verification.",
        citation="OpenAlex (OurResearch), https://openalex.org/",
        notes="A free API key is recommended for higher daily budgets; without one the shared budget may rate-limit (HTTP 429).",
    ),
    "crossref": _s(
        key="crossref",
        name="Crossref REST API",
        url="https://www.crossref.org/",
        api="https://api.crossref.org/works",
        description="DOI registration agency metadata API; used as an additional literature/DOI lookup.",
        citation="Crossref, https://www.crossref.org/",
        notes="Can rate-limit (HTTP 429) from shared IPs; the pipeline treats 429 as a recorded caveat.",
    ),
}


def source(key: str) -> Source:
    """Return the registry entry for *key* or raise a helpful error."""
    if key not in SOURCES:
        raise KeyError(f"Unknown source key {key!r}. Known keys: {', '.join(sorted(SOURCES))}")
    return SOURCES[key]


def source_links(key: str) -> list[str]:
    return source(key).links()


def used_sources(keys: list[str] | set[str]) -> list[Source]:
    """Return registry entries for *keys* in registry order."""
    keys = set(keys)
    return [s for k, s in SOURCES.items() if k in keys]


def sources_markdown(keys: list[str] | set[str]) -> str:
    """Render a markdown list of the sources actually cited in a run."""
    lines: list[str] = []
    for s in used_sources(keys):
        bits = [f"**[{s.name}]({s.url})**"]
        if s.citation:
            bits.append(f"— {s.citation}")
        if s.doi:
            bits.append(f"· DOI: [{s.doi}](https://doi.org/{s.doi})")
        if s.api and s.api != s.url:
            bits.append(f"· API: `{s.api}`")
        lines.append("- " + " ".join(bits))
        if s.notes:
            lines.append(f"  - *Note:* {s.notes}")
    return "\n".join(lines)
