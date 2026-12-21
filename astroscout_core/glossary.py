"""Astronomer-facing explanations of every method, quantity and caveat used by AstroScout.

Pipelines call :func:`explain` to attach a consistent, citable explanation to
their logs and reports.  ``docs/GLOSSARY.md`` is generated from this module by
``scripts/build_glossary.py``.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Explanation:
    key: str
    title: str
    text: str
    refs: tuple[str, ...] = ()
    category: str = "general"

    def as_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "title": self.title,
            "text": self.text,
            "refs": list(self.refs),
            "category": self.category,
        }

    def markdown(self) -> str:
        refs = " ".join(f"[ref]({r})" for r in self.refs)
        return f"**{self.title}.** {self.text}" + (f" {refs}" if refs else "")


_E = Explanation

GLOSSARY: dict[str, Explanation] = {
    # ---------------------------------------------------------------- evidence / method
    "evidence_standard": _E(
        "evidence_standard",
        "What counts as evidence in AstroScout",
        "Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on.",
        ("https://www.ivoa.net/documents/DataLink/",),
        "method",
    ),
    "crossmatch_radius": _E(
        "crossmatch_radius",
        "Cone searches and matching radii",
        "A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius.",
        ("https://gea.esac.esa.int/archive/",),
        "method",
    ),
    # ---------------------------------------------------------------- transit search
    "bls": _E(
        "bls",
        "Box Least Squares (BLS) period search",
        "BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*.",
        ("https://doi.org/10.1086/345520", "https://www.astro.princeton.edu/~mrt/transits/"),
        "transits",
    ),
    "transit_depth": _E(
        "transit_depth",
        "Transit depth and planet radius",
        "For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately.",
        ("https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html",),
        "transits",
    ),
    "transit_snr": _E(
        "transit_snr",
        "Signal-to-noise of a transit detection",
        "The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives.",
        ("https://doi.org/10.1086/345520",),
        "transits",
    ),
    "odd_even": _E(
        "odd_even",
        "Odd-even depth test",
        "If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period.",
        ("https://exoplanetarchive.ipac.caltech.edu/",),
        "transits",
    ),
    "secondary_eclipse": _E(
        "secondary_eclipse",
        "Secondary eclipse check",
        "A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline.",
        ("https://exoplanetarchive.ipac.caltech.edu/",),
        "transits",
    ),
    "period_alias": _E(
        "period_alias",
        "Period aliases and harmonics",
        "A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth.",
        ("https://doi.org/10.1086/345520",),
        "transits",
    ),
    "limb_darkening": _E(
        "limb_darkening",
        "Limb darkening",
        "Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such.",
        ("https://doi.org/10.1086/340977",),
        "transits",
    ),
    "tess_mission": _E(
        "tess_mission",
        "The Transiting Exoplanet Survey Satellite (TESS)",
        "TESS is a NASA all-sky transit survey (launched 2018) that monitors bright stars in 24 x 96 degree sectors for about 27 days each. Most targets are observed at 2-minute cadence (30-minute full-frame images in the prime mission, 200-second and 20-second cadences in the extended mission). Because it targets nearby bright stars, TESS finds planets well suited to mass measurement and atmospheric follow-up, and it has discovered thousands of candidates (the TOI list).",
        ("https://doi.org/10.1117/1.JATIS.1.1.014003",),
        "transits",
    ),
    "tess_spoc": _E(
        "tess_spoc",
        "TESS SPOC light-curve products",
        "The TESS Science Processing Operations Center (SPOC) at NASA Ames reduces the raw pixel data into target pixel files and light curves. Each 2-minute cadence target gets a *_lc.fits file with TIME (BTJD = BJD - 2457000), SAP_FLUX, PDCSAP_FLUX, their errors and a QUALITY bitmask. The header records the TIC ID, sector, camera/CCD, TESS magnitude, stellar radius and crowding metrics; using the official SPOC product means the systematics correction is the one the TESS team validated.",
        ("https://archive.stsci.edu/missions-and-data/tess",),
        "transits",
    ),
    "pdcsap": _E(
        "pdcsap",
        "PDCSAP_FLUX versus SAP_FLUX",
        "TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies.",
        ("https://archive.stsci.edu/missions-and-data/tess",),
        "transits",
    ),
    "kepler_cadence": _E(
        "kepler_cadence",
        "Kepler long-cadence data",
        "Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets.",
        ("https://doi.org/10.1126/science.1185402",),
        "transits",
    ),
    "transit_model": _E(
        "transit_model",
        "Quick-look transit model",
        "For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance.",
        ("https://doi.org/10.1086/340977",),
        "transits",
    ),
    # ---------------------------------------------------------------- JWST / transmission spectroscopy
    "transmission_spectroscopy": _E(
        "transmission_spectroscopy",
        "Transmission spectroscopy",
        "During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds.",
        ("https://doi.org/10.1038/s41586-022-05269-w", "https://www.nature.com/articles/s41550-024-02292-x"),
        "atmospheres",
    ),
    "rp_rs": _E(
        "rp_rs",
        "Transit depth units: (Rp/R*)^2 versus ppm",
        "Transmission spectra are commonly tabulated as (Rp/R*)^2, the wavelength-dependent ratio of planet to stellar area, or equivalently as transit depth in parts per million (1% = 10,000 ppm). For WASP-39 b, (Rp/R*)^2 is ~0.014 (1.4%, 14,000 ppm) in the optical and varies by hundreds of ppm across infrared absorption bands. The absolute level is set by the planet's radius at the reference pressure; the wavelength-dependent shape carries the atmospheric information.",
        ("https://zenodo.org/records/6959427",),
        "atmospheres",
    ),
    "co2_feature": _E(
        "co2_feature",
        "The 4.3 micron CO2 absorption band",
        "CO2 has a strong fundamental asymmetric-stretch absorption band centred near 4.3 micron. In WASP-39 b's JWST NIRSpec PRISM spectrum the 4.3 micron region shows a clear bump in transit depth of several hundred ppm above the surrounding continuum, which is the basis of the 2023 Nature paper reporting the first unambiguous detection of CO2 in an exoplanet atmosphere. A 'remove-one-gas' model spectrum computed without CO2 (included in the Zenodo archive) provides a direct visual and statistical comparison.",
        ("https://doi.org/10.1038/s41586-022-05269-w", "https://zenodo.org/records/6959427"),
        "atmospheres",
    ),
    "chi2_bic": _E(
        "chi2_bic",
        "Chi-square and BIC model comparison",
        "Given data points y_i with uncertainties sigma_i and a model m_i, chi-square = sum((y_i - m_i)^2 / sigma_i^2). The Bayesian Information Criterion BIC = chi-square + k ln(N) penalises model complexity (k parameters, N points). When comparing a full model with a model in which one gas has been removed (same number of parameters), a lower chi-square for the full model is evidence that the gas is required; AstroScout reports Delta chi-square = chi2(no-gas) - chi2(full) and the corresponding significance. This is a model-comparison diagnostic, not a full Bayesian retrieval.",
        ("https://zenodo.org/records/6959427",),
        "atmospheres",
    ),
    "jwst_role": _E(
        "jwst_role",
        "JWST's role: follow-up, not discovery",
        "JWST has a small field of view and is heavily oversubscribed; it is not used to blindly search for transiting planets. Its exoplanet role is to characterise planets already found by surveys such as TESS, Kepler, WASP and K2 -- measuring transmission/emission spectra, phase curves and eclipse mapping. The AstroScout JWST pipeline therefore cross-matches a known planet and analyses its public JWST spectra rather than claiming new planet discoveries.",
        ("https://doi.org/10.1007/s11214-006-8315-7", "https://www.stsci.edu/jwst/science-execution/program-information?id=1366"),
        "atmospheres",
    ),
    # ---------------------------------------------------------------- Rubin / asteroids
    "rubin_lsst": _E(
        "rubin_lsst",
        "Rubin Observatory and the LSST alert stream",
        "The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs.",
        ("https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers", "https://doi.org/10.3847/1538-4357/ab042c"),
        "asteroids",
    ),
    "alert_packet": _E(
        "alert_packet",
        "Alert packets and diaSources",
        "An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation.",
        ("https://prompt-products.lsst.io/",),
        "asteroids",
    ),
    "sso": _E(
        "sso",
        "Solar System objects (SSOs) and designations",
        "SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes.",
        ("https://www.minorplanetcenter.net/", "https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html"),
        "asteroids",
    ),
    "absolute_magnitude_h": _E(
        "absolute_magnitude_h",
        "Absolute magnitude H and the HG phase curve",
        "An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values.",
        ("https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html",),
        "asteroids",
    ),
    "phase_angle": _E(
        "phase_angle",
        "Phase angle",
        "The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection.",
        ("https://ssd.jpl.nasa.gov/horizons/",),
        "asteroids",
    ),
    "ephemeris_residual": _E(
        "ephemeris_residual",
        "Observed-minus-computed (O-C) residuals",
        "An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to.",
        ("https://ssd.jpl.nasa.gov/horizons/", "https://www.minorplanetcenter.net/"),
        "asteroids",
    ),
    "tracklet": _E(
        "tracklet",
        "Tracklets and linking",
        "A tracklet is a short sequence of detections of the same moving object over minutes to hours; fitting a linear motion to a tracklet gives a rate and direction that can be compared with known-object ephemerides or used to link tracklets across nights into an orbit. Single isolated detections cannot establish motion on their own. AstroScout's unknown-object triage therefore treats single alerts as candidates only and never labels them as discoveries without a linked tracklet and an orbit.",
        ("https://www.minorplanetcenter.net/",),
        "asteroids",
    ),
    "precovery": _E(
        "precovery",
        "Precovery",
        "Precovery is finding an object in archival images taken before its discovery, using an orbit derived from later observations to predict where it was in the past. Legacy Survey and Gaia archival positions can extend asteroid arcs by years, improving orbits and occasionally revealing that a 'new' object was imaged earlier. AstroScout's Legacy Survey project demonstrates the inverse direction: predicting where a known asteroid should be in archival imaging and checking for a source there.",
        ("https://www.legacysurvey.org/",),
        "asteroids",
    ),
    # ---------------------------------------------------------------- Legacy Survey
    "legacy_survey_dr10": _E(
        "legacy_survey_dr10",
        "Legacy Survey DR10",
        "The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab.",
        ("https://www.legacysurvey.org/dr10/description/", "https://doi.org/10.3847/1538-3881/ab089d"),
        "surveys",
    ),
    "tractor": _E(
        "tractor",
        "The Tractor source catalog",
        "The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags.",
        ("https://www.legacysurvey.org/dr10/description/",),
        "surveys",
    ),
    "cutout_wcs": _E(
        "cutout_wcs",
        "FITS cutout WCS and photometric calibration",
        "The Legacy Survey cutout FITS header carries a TAN projection (CTYPE1/2, CRVAL1/2, CRPIX1/2, CD matrix) and the band order (BANDS='griz'). World coordinates are converted to pixel coordinates with the WCS, so a predicted asteroid position can be mapped directly onto the image and compared with detected sources. Legacy Survey images are calibrated in nanomaggies (1 nanomaggy = 3631 Jy); flux-to-AB-magnitude uses m = -2.5 log10(flux / 1e9) for fluxes in nanomaggies, or the header's zeropoint if provided.",
        ("https://www.legacysurvey.org/dr10/description/",),
        "surveys",
    ),
    # ---------------------------------------------------------------- DESI
    "desi_spectroscopy": _E(
        "desi_spectroscopy",
        "DESI spectra",
        "DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint.",
        ("https://data.desi.lbl.gov/doc/releases/dr1/",),
        "spectroscopy",
    ),
    "redshift": _E(
        "redshift",
        "Redshift and classification",
        "Redshift z shifts rest-frame wavelength lambda_rest to observed lambda_obs = lambda_rest * (1+z). For galaxies and quasars, identifying lines such as [O II] 3727, H-beta 4861, [O III] 5007, H-alpha 6563, Mg II 2798, C IV 1549 or Ly-alpha 1216 at the shifted wavelengths yields z and a classification. Stars instead show narrow absorption features (e.g. Ca II H&K, G band, Mg I, Na D) at z ~ 0 with small radial-velocity shifts. DESI's Redrock pipeline performs this fit automatically; AstroScout independently inspects the spectrum and compares.",
        ("https://data.desi.lbl.gov/doc/releases/dr1/",),
        "spectroscopy",
    ),
    "emission_lines": _E(
        "emission_lines",
        "Emission-line diagnostics",
        "Emission lines trace ionised gas around young stars (H II regions), active galactic nuclei and quasars. Measuring the significance of H-alpha, H-beta, [O III] 5007, [O II] 3727 and other lines at the Redrock redshift tests whether the spectrum shows the expected pattern for its classification, and line ratios such as [O III]/H-beta versus [N II]/H-alpha separate star-forming galaxies from AGN. For stars, the absence of strong emission lines and the presence of stellar absorption features is the expected signature.",
        ("https://data.desi.lbl.gov/doc/releases/dr1/",),
        "spectroscopy",
    ),
    "range_read": _E(
        "range_read",
        "Reading individual spectra from large FITS files with HTTP Range requests",
        "DESI coadd FITS files hold hundreds of spectra (hundreds of MB) in binary-table rows. Instead of downloading the whole file, AstroScout requests only the bytes covering the FITS headers and the rows of interest using the HTTP Range header, then parses them with astropy. This is standard HTTP/1.1 behaviour supported by the DESI data portal; the evidence record stores the URL, byte ranges and SHA-256 of the retrieved bytes, so the partial read is reproducible.",
        ("https://data.desi.lbl.gov/doc/releases/dr1/",),
        "spectroscopy",
    ),
    # ---------------------------------------------------------------- Gaia
    "gaia_astrometry": _E(
        "gaia_astrometry",
        "Gaia astrometry",
        "Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity.",
        ("https://doi.org/10.1051/0004-6361/202243940", "https://gea.esac.esa.int/archive/"),
        "astrometry",
    ),
    "ruwe": _E(
        "ruwe",
        "RUWE (renormalised unit-weight error)",
        "RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one.",
        ("https://www.cosmos.esa.int/web/gaia/dr3",),
        "astrometry",
    ),
    "astrometric_excess_noise": _E(
        "astrometric_excess_noise",
        "Astrometric excess noise",
        "The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up.",
        ("https://www.cosmos.esa.int/web/gaia/dr3",),
        "astrometry",
    ),
    "nss_two_body_orbit": _E(
        "nss_two_body_orbit",
        "Gaia non-single-star two-body orbital solutions",
        "The Gaia DR3 nss_two_body_orbit table contains astrometric and spectroscopic orbital solutions for stars whose motion is not a straight line, including astrometric orbits where the photocentre wobbles. Columns include period, eccentricity, semi-major axis, inclination, mass ratio, and Thiele-Innes constants. Such solutions are sensitive to companions with masses down to a few tens of Jupiter masses at separations of a few au, so they complement transits and radial velocities. Not every solution is a planet: most are stellar binaries, and the table should be filtered by solution type and quality.",
        ("https://doi.org/10.1051/0004-6361/202243934",),
        "astrometry",
    ),
    "proper_motion_anomaly": _E(
        "proper_motion_anomaly",
        "Hipparcos-Gaia proper-motion anomaly",
        "The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3.",
        ("https://doi.org/10.3847/1538-4365/abf93c", "https://doi.org/10.1051/0004-6361:20078357"),
        "astrometry",
    ),
    "gaia_hipparcos_link": _E(
        "gaia_hipparcos_link",
        "Linking Hipparcos and Gaia sources",
        "gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target.",
        ("https://gea.esac.esa.int/archive/", "https://doi.org/10.1051/0004-6361:20078357"),
        "astrometry",
    ),
    "gaia_sso": _E(
        "gaia_sso",
        "Gaia astrometry of Solar System objects",
        "Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands.",
        ("https://www.cosmos.esa.int/web/gaia/dr3",),
        "astrometry",
    ),
    "cone_search": _E(
        "cone_search",
        "Cross-matching across archives",
        "Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away.",
        ("https://www.ivoa.net/documents/",),
        "method",
    ),
    "caveats_general": _E(
        "caveats_general",
        "General limitations of automated candidate searches",
        "Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning.",
        ("https://exoplanetarchive.ipac.caltech.edu/",),
        "method",
    ),
}


def explain(key: str) -> Explanation:
    """Return the :class:`Explanation` for *key*."""
    if key not in GLOSSARY:
        raise KeyError(f"Unknown glossary key {key!r}. Known: {', '.join(sorted(GLOSSARY))}")
    return GLOSSARY[key]


def explain_text(key: str) -> str:
    """Return a plain-text explanation (title + text) for *key*."""
    e = explain(key)
    return f"{e.title}: {e.text}"


def glossary_markdown() -> str:
    """Render the entire glossary grouped by category as Markdown."""
    order: list[str] = []
    groups: dict[str, list[Explanation]] = {}
    for e in GLOSSARY.values():
        if e.category not in groups:
            groups[e.category] = []
            order.append(e.category)
        groups[e.category].append(e)
    titles = {
        "method": "Method & evidence",
        "transits": "Transit searches (TESS, Kepler)",
        "atmospheres": "JWST & transmission spectroscopy",
        "asteroids": "Rubin, asteroids & Solar System",
        "surveys": "Legacy Survey & imaging",
        "spectroscopy": "DESI spectroscopy",
        "astrometry": "Gaia & Hipparcos astrometry",
        "general": "General",
    }
    out: list[str] = ["# AstroScout glossary — explanations for astronomers", "",
                      "Generated from `astroscout_core/glossary.py`. Every pipeline cites these entries in its log and report.", ""]
    for cat in order:
        out.append(f"## {titles.get(cat, cat)}")
        out.append("")
        for e in groups[cat]:
            out.append(f"### {e.title}")
            out.append("")
            out.append(e.text)
            if e.refs:
                out.append("")
                out.append("References: " + " · ".join(f"<{r}>" for r in e.refs))
            out.append("")
    return "\n".join(out).rstrip() + "\n"
