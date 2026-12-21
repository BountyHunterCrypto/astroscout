# Alert dossier - Rubin/LSST alert diaSource 171369954921152518 (diaObject 171369954607628332) from Fink tag 'extragalactic_new_candidate'

**Project:** `alert_dossier` · **Run:** `runs/alert_dossier/20261221T190830Z` · **Generated (UTC):** 2026-12-21T19:08:47Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

Built an evidence-backed dossier for the Rubin/LSST alert **diaSource 171369954921152518** (diaObject 171369954607628332) at 09h09m15.49s +01d17m58.2s (137.314525, +1.299509 deg), band **i**, PSF flux 30216.5 nJy (~20.2 AB mag), SNR 7.184. The alert epoch midpointMjdTai = 61395.359215 (MJD TAI) normalises to **2026-12-21 08:36:39.205 UTC** = 2026-12-21 08:37:48.389 TDB (TAI - UTC = 37.000 s; TDB - UTC = 69.184 s). **Archive answers:** Gaia DR3: 2 source(s) within 15 arcsec, nearest source_id 3843602001678679936 at 0.157 arcsec (G = 18.2 mag, RUWE = 0.9807); Legacy Survey DR10: 3 Tractor source(s) within 15 arcsec, nearest ls_id 10995470819133901 at 0.16 arcsec (type PSF, r = 18.24 mag); NASA Exoplanet Archive: no confirmed planet host within 15 arcsec (negative evidence); MAST: 72 observation(s) overlap the 15 arcsec cone (SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5). **1 non-detection(s)** were recorded in the negative-evidence registry and 0 service(s) failed. Every archive response is stored byte-for-byte with its exact query and SHA-256. Verdict: `alert_dossier_built` — a positional cross-match and triage product, not a classification.

## Findings at a glance

| Service | Status | Matches / rows | Nearest | Sep (arcsec) | Key properties / note |
| --- | --- | --- | --- | --- | --- |
| Gaia DR3 (gaiadr3.gaia_source) | ok | 2 / 2 | 3843602001678679936 | 0.157 | parallax=1.088; parallax_error=0.1566; pmra=-2.637; pmdec=7.99; ruwe=0.9807 |
| Legacy Survey DR10 (Data Lab Tractor) | ok | 3 / 6 | 10995470819133901 | 0.157 | brickname=1373p012; objid=2509; type=PSF; mag_g=19.67; mag_r=18.24 |
| NASA Exoplanet Archive (pscomppars) | empty | 0 / 0 | — | — | non-detection recorded as negative evidence (NEG-ALERT-0001) |
| MAST observations (CAOM cone) | ok | 72 / 72 | nearest field centre: sdss_image_000308-6-0207 (SDSS) | 76.4 (field centre) | collections: SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3 |

## Alert metadata (Fink/LSST alert packet)

| Field | Value |
| --- | --- |
| diaObjectId | 171369954607628332 |
| diaSourceId | 171369954921152518 |
| RA, Dec (ICRS, deg) | 137.3145255, +1.2995094  (09h09m15.49s, +01d17m58.2s) |
| Position uncertainty (deg) | 1.56e-05 (RA), 1.74e-05 (Dec) |
| midpointMjdTai (MJD TAI) | 61395.359215336 |
| Band | i |
| PSF flux (nJy) | 30216.5 +/- 4044 |
| PSF AB magnitude (from nJy) | 20.2 +/- 0.145 |
| SNR | 7.184 (r:snr (provided in alert)) |
| Aperture flux (nJy) | 11926.2 +/- 9328 |
| Visit / detector / exposure | 2026122000541 / 8 / 30 s |
| Observation reason | singles_i |
| Reliability (version) | 0.999958 (v0.3) |
| Extendedness / dipole / negative | 0.4475 / False / False |
| SSObject association | ssObjectId = 0 (no known Solar System object) |
| Fink selection tag | extragalactic_new_candidate |
| Schema prefixes / keys | f, r (144 keys) |
| Fink versions | broker 5.0rc0, science 9.7.0, LSST schema lsst.v11_2 |
| Fink portal | <https://lsst.fink-portal.org/> |

**Broker classifier scores** (probabilistic outputs recorded as metadata, not classifications)

| Classifier (f:clf_*) | Class index | Score | Note |
| --- | --- | --- | --- |
| cats | 11 | 0.7856 |  |
| earlySNIa | — | -1 | sentinel -1.0: classifier did not run / not applicable |
| snnSnVsOthers | — | 0.7659 |  |

**Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. [ref](https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers) [ref](https://doi.org/10.3847/1538-4357/ab042c)

**Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. [ref](https://prompt-products.lsst.io/)

**Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. [ref](https://www.minorplanetcenter.net/) [ref](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)

## Broker cross-match annotations carried by the alert

| Fink annotation (f:xm_*) | Value |
| --- | --- |
| f:xm_gaiadr3_DR3Name | Fail |
| f:xm_gaiadr3_VarFlag | 0 |
| f:xm_simbad_otype | Fail |

These are Fink's own cross-match annotations attached at alert-emission time (e.g. `Fail` means the broker's cross-match did not return a match). They are recorded verbatim and are **not** used as inputs to the independent archive queries below; compare them with the dossier table, and treat broker annotations as advisory. Here the broker's Gaia DR3 annotation is 'Fail' (no broker match), whereas the independent Gaia DR3 cone search finds source_id 3843602001678679936 at 0.157 arcsec; the broker annotation and the cone search answer different questions (broker cross-match criteria vs a positional cone), so both are reported.

## Time normalisation (MJD TAI -> UTC / TDB)

| Quantity | Value | Note |
| --- | --- | --- |
| MJD (TAI) | 61395.359215336 | Input: alert midpointMjdTai (Rubin/Fink alert times are MJD TAI) |
| JD (TAI) | 2461395.859215336 | MJD(TAI) + 2400000.5 |
| JD (UTC) | 2461395.858787095 | TAI -> UTC (TAI - UTC = 37.000 s) |
| MJD (UTC) | 61395.358787095 | JD(UTC) - 2400000.5 |
| UTC (ISO) | 2026-12-21 08:36:39.205 | Calendar date in UTC |
| JD (TDB) | 2461395.859587831 | UTC -> TDB (TDB - UTC = 69.184 s; TDB - TT = -0.402 ms) |
| MJD (TDB) | 61395.359587831 | JD(TDB) - 2400000.5 |
| TDB (ISO) | 2026-12-21 08:37:48.389 | Calendar date in TDB (for comparison with BJD/TDB ephemerides) |
| TT - UTC | 69.184014 s | TT = TAI + 32.184 s |
| TDB - UTC | 69.183612 s | TDB = TT + periodic terms (~1.7 ms amplitude) |

Evidence: [EV-ALERT-0003](https://www.astropy.org/). The 37 s TAI-UTC offset matters whenever alert epochs are compared with UTC-based archives (MAST, MPC, Legacy Survey mjd_min/mjd_max) or TDB-based ephemerides (JPL Horizons, BJD): using MJD(TAI) as if it were UTC would shift the epoch by 37 s.

## Dossier: per-service results

| Service | Status | Matches / rows | Nearest match (RA, Dec deg) | Sep (arcsec) | Key properties | Link |
| --- | --- | --- | --- | --- | --- | --- |
| Gaia DR3 (gaiadr3.gaia_source) | ok | 2 / 2 | 3843602001678679936 (137.314507, +1.299470) | 0.16 | parallax=1.088; parallax_error=0.1566; pmra=-2.637; pmdec=7.99; ruwe=0.9807 | [open](https://gea.esac.esa.int/archive/) |
| Legacy Survey DR10 (Data Lab Tractor) | ok | 3 / 6 | 10995470819133901 (137.314507, +1.299470) | 0.16 | brickname=1373p012; objid=2509; type=PSF; mag_g=19.67; mag_r=18.24 | [open](https://www.legacysurvey.org/viewer?ra=137.3145071&dec=1.2994699&layer=ls-dr10) |
| NASA Exoplanet Archive (pscomppars) | empty | 0 / 0 | — | — | non-detection recorded as negative evidence (NEG-ALERT-0001) | [open](https://exoplanetarchive.ipac.caltech.edu/) |
| MAST observations (CAOM cone) | ok | 72 / 72 | sdss_image_000308-6-0207 (137.310074, +1.320255) | 76.38 | collections: SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3 | [open](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) |

*Matches / rows* = rows inside the search radius / raw rows returned by the archive. Separations are great-circle angles from the search centre. For MAST, rows are observations whose footprint overlaps the cone and the separation is that of the observation's field centre. Links: [fink_portal](https://lsst.fink-portal.org/) · [gaia_archive](https://gea.esac.esa.int/archive/) · [legacysurvey_viewer](https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10) · [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/) · [nea_overview](https://exoplanetarchive.ipac.caltech.edu/) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html)

**Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. [ref](https://www.ivoa.net/documents/)

**Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. [ref](https://gea.esac.esa.int/archive/)

### Gaia DR3 counterparts

| source_id | Sep (arcsec) | RA (deg) | Dec (deg) | G (mag) | BP-RP | Parallax (mas) | pmRA (mas/yr) | pmDec (mas/yr) | RUWE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3843602001678679936 | 0.157 | 137.314507 | +1.299470 | 18.2 | 2 | 1.09 +/- 0.157 | -2.64 | 7.99 | 0.981 |
| 3843601967318940288 | 11.489 | 137.311985 | +1.297577 | 20.54 | 1.25 | -0.799 +/- 1.1 | 3.14 | -3.34 | 1.08 |

**Proper-motion propagation to the alert epoch.** Linear propagation of the nearest source from the Gaia DR3 reference epoch J2016.0 (JD 2457389.0) to the alert epoch (dt = +10.970 yr, total proper motion 92.3 mas) gives RA 137.3144990, Dec +1.2994943, i.e. a separation of **0.110 arcsec** from the alert position at the alert epoch (versus 0.157 arcsec at J2016.0). This is a diagnostic only: no perspective acceleration or parallax is applied, and the alert centroid has its own uncertainty.

Link: <https://gea.esac.esa.int/archive/>. **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. [ref](https://doi.org/10.1051/0004-6361/202243940) [ref](https://gea.esac.esa.int/archive/) **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. [ref](https://www.cosmos.esa.int/web/gaia/dr3)

### Legacy Survey DR10 Tractor sources

| ls_id | Sep (arcsec) | RA (deg) | Dec (deg) | Type | g | r | i | z | Brick | Coadd MJD range (UTC) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10995470819133901 | 0.16 | 137.314507 | +1.299470 | PSF | 19.67 | 18.24 | 17.44 | 17.1 | 1373p012 | 58146.2 - 58923.2 |
| 10995470819133845 | 11.49 | 137.311985 | +1.297577 | PSF | 22.01 | 20.62 | 19.75 | 19.37 | 1373p012 | 58146.2 - 58923.2 |
| 10995470819134015 | 13.42 | 137.318010 | +1.300833 | SER | 21.64 | 20.38 | 19.95 | 19.67 | 1373p012 | 58146.2 - 59246.4 |

6 Tractor row(s) were returned in the RA/Dec search box and 3 lie within 15 arcsec. The viewer link opens the DR10 griz layer at the alert position; each row's link opens the viewer at that source.

Viewer: <https://www.legacysurvey.org/viewer?ra=137.3145071&dec=1.2994699&layer=ls-dr10>. **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. [ref](https://www.legacysurvey.org/dr10/description/) [ref](https://doi.org/10.3847/1538-3881/ab089d) **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. [ref](https://www.legacysurvey.org/dr10/description/)

### Known exoplanet host check (NASA Exoplanet Archive)

**No confirmed exoplanet host within 15 arcsec.** pscomppars returned zero rows for the cone; the non-detection is recorded in the negative-evidence registry as `NEG-ALERT-0001`.

Archive: <https://exoplanetarchive.ipac.caltech.edu/>. Query: `select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))`

### MAST observation coverage

**Observations by collection**

| obs_collection | Observations |
| --- | --- |
| SWIFT | 47 |
| GALEX | 6 |
| HLSP | 6 |
| PS1 | 5 |
| TESS | 5 |
| SDSS | 3 |

**Nearest distinct observations** (72 CAOM rows overlap the cone; field-centre separation from the alert position)

| obs_id | Collection | Instrument | Target | Exptime (s) | Product | t_min (MJD) | t_max (MJD) | Field-centre sep (arcsec) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sdss_image_000308-6-0207 | SDSS | SDSS Camera | 000308-6-0207 | 53.907 | image | 51140.501 | 51140.505 | 76.383 |
| 00036200007 | SWIFT | UVOT | MOJB0906+015 | 203.26 | cube | 55265.513 | 55265.515 | 188.57 |
| 00091939006 | SWIFT | UVOT | SDSS090910.09+012135 | 163.93 | cube | 56931.057 | 56931.801 | 195.91 |
| 00036200006 | SWIFT | UVOT | MOJB0906+015 | 1574.2 | cube | 55264.165 | 55264.635 | 204.74 |
| 00036200004 | SWIFT | UVOT | MOJB0906+015 | 8.5786 | cube | 55260.485 | 55260.486 | 215.05 |
| hlsp_eleanor_tess_ffi_postcard-s0008-1-4-cal-1098-1510_tess_v2_pc | HLSP | Photometer | postcard-s0008-1-4-cal-1098-1510 | 1800 | image | 58516.86 | 58541.506 | 226.97 |

Service used: `Mast.Caom.Cone`. Counts are observation-level CAOM rows whose footprint overlaps the 15 arcsec cone; wide-field images (TESS FFIs, PS1 skycells, ...) overlap the cone without being targeted at this position.

Portal: <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

## Negative-evidence registry (this run)

### NEG-ALERT-0001 — NASA Exoplanet Archive (pscomppars, confirmed planets): Is the search centre within 15 arcsec of a known confirmed exoplanet host star?

- **Catalogue / source:** NASA Exoplanet Archive (https://exoplanetarchive.ipac.caltech.edu/)
- **Citations:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Search centre:** RA 137.3145254741, Dec 1.2995094105 (ICRS) · radius 15 arcsec
- **Epoch / date of search:** 2026-12-21 08:36:39.205 UTC (alert midpointMjdTai; TAI - UTC = 37.000 s)
- **Results returned:** 0
- **Exact query URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))"}`
- **Retrieved (UTC):** 2026-12-21T19:08:41Z
- **Raw empty response:** `runs/alert_dossier/20261221T190830Z/negatives_raw/NEG-ALERT-0001_nea_pscomppars.json` · 4 bytes · SHA-256 `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt:** `[]`
- **Completeness note (what this non-detection implies):** pscomppars contains only confirmed planets with published composite parameters; unconfirmed candidates (TESS TOI, Kepler KOI) and hosts not yet in the archive are not included, and the stored coordinates are host-star positions. A non-detection means this position is not a known confirmed-planet system in the archive.
- **Interpretation:** No confirmed exoplanet host within the search radius: the alert position is not coincident with a known confirmed planet host in the NASA Exoplanet Archive (pscomppars).
- **Caveats:** The archive is updated as planets are confirmed; the cone is only a few arcseconds wide, so wide-separation companions and chance alignments are not probed.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/>

Each record above is a search that returned **zero** matches inside the cone. It stores the exact query URL, the search centre (ICRS), radius, epoch/date, a byte-exact copy of the raw empty response with its SHA-256, and a completeness note stating what the non-detection does and does not imply. Failed queries are never recorded as non-detections.

## Interpretation for astronomers

- **Alert and epoch.** The alert diaSource 171369954921152518 (diaObject 171369954607628332) was detected in band i at MJD(TAI) 61395.359215 = 2026-12-21 08:36:39.205 UTC = 2026-12-21 08:37:48.389 TDB, 09h09m15.49s +01d17m58.2s (137.314525, +1.299509 deg), with PSF flux 30216.5 nJy (~20.2 AB mag) at SNR 7.184.
- **Optical counterpart (Gaia DR3).** The nearest Gaia DR3 source (source_id 3843602001678679936, G = 18.2 mag, BP-RP = 2, parallax = 1.088 +/- 0.1566 mas, RUWE = 0.9807) lies 0.157 arcsec from the alert position. Linear proper-motion propagation from the Gaia epoch J2016.0 to the alert epoch (+10.97 yr, 92.3 mas total motion) changes the separation to 0.110 arcsec. RUWE <= 1.4 is consistent with a single-star astrometric solution. A sub-arcsecond coincidence with a star makes that star the natural candidate host/association for the alert, but positional coincidence alone does not prove it: check the difference-image centroid, proper motion and the alert's light curve.
- **Archival imaging (Legacy Survey DR10).** 3 Tractor source(s) lie within 15 arcsec; the nearest (ls_id 10995470819133901, type PSF, g = 19.67, r = 18.24, i = 17.44, z = 17.1 mag) is 0.16 arcsec away. The DR10 coadds are static imaging from MJD 58146.2-58923.2 (UTC), years before the alert, so this is the quiescent field / possible host rather than a detection of the alert source. The Gaia DR3 and Legacy Survey DR10 nearest counterparts coincide (mutual separation 0.000 arcsec), so two independent catalogues identify the same source: Gaia G = 18.2 with BP-RP = 2 (a red star), Tractor r = 18.24 mag, type PSF.
- **Known exoplanet host (NASA Exoplanet Archive).** No confirmed planet host in pscomppars lies within 15 arcsec (negative evidence); the position is not a known confirmed-planet system in the archive.
- **Archival coverage (MAST).** 72 CAOM observation(s) have footprints overlapping the 15 arcsec cone (SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3). These are archival observations of the field (wide-field survey images or nearby pointings), not detections of the alert source; no data products were downloaded in this run.
- **Broker annotations.** Fink classifier scores carried by the alert: cats = 0.786, earlySNIa = -1.000 (not available), snnSnVsOthers = 0.766; selection tag 'extragalactic_new_candidate'. These are probabilistic broker outputs recorded as metadata, not classifications; the dossier does not use them to label the source.
- **Broker cross-match annotations.** The alert carries Fink's own annotations (gaiadr3_DR3Name = 'Fail', gaiadr3_VarFlag = '0', simbad_otype = 'Fail'). They are recorded verbatim and are not used as inputs to the independent archive queries above; where they disagree with the cone searches, treat the broker annotation as advisory and inspect the archive rows. Here the broker's Gaia DR3 annotation is 'Fail' (no broker match), whereas the independent Gaia DR3 cone search finds source_id 3843602001678679936 at 0.157 arcsec; the broker annotation and the cone search answer different questions (broker cross-match criteria vs a positional cone), so both are reported.
- **Solar System object.** alert metadata does not associate this alert with a known Solar System object (no ssObjectId); no SBDB/MPC cross-match is performed for a generic sky position. This is recorded as 'not queried', not as a negative result.
- **What this dossier is and is not.** It is an evidence-backed positional cross-match: every archive answer, including empty ones, is preserved with its exact query, raw response and SHA-256. It is a triage starting point for follow-up (image inspection, light-curve extraction, spectroscopy), not a classification or a discovery.

## Limitations and caveats

- This dossier is a positional cross-match and triage product: it makes no classification or discovery claim, and a match (or non-match) is not proof of physical association or absence.
- Broker classifier scores and tags are probabilistic Fink outputs recorded as metadata; a score of -1.0 means the classifier did not run / is not applicable.
- Gaia DR3 positions refer to epoch J2016.0 (separation at J2016.0 is quoted first; linear proper-motion propagation to the alert epoch is a secondary diagnostic without perspective acceleration or parallax). The Gaia TAP query is capped at TOP 10 rows without ORDER BY distance.
- Legacy Survey DR10 is static coadd imaging from an earlier epoch with no Galactic-plane coverage; a missing source can mean outside-footprint rather than faint. Data Lab TAP is slow and occasionally fails; failures are recorded, not hidden.
- NASA Exoplanet Archive pscomppars lists confirmed planets only and stores host-star coordinates; no match does not exclude unconfirmed candidates or planets outside the cone.
- MAST CAOM rows are archival observations whose footprints overlap the cone (including wide-field survey images not targeted at this position); no data products were downloaded or analysed, and counts are observation-level rows.
- Alert metadata, fluxes and times are taken verbatim from the Fink alert payload at retrieval time; alerts can be revised by the broker, and the PSF flux is a difference-image flux, not a calibrated total flux.
- No Solar System object cross-match (SBDB/MPC) is performed for a generic sky position; absence of ssObjectId in the alert is recorded as 'not queried', not as a negative result.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Moller, A., Peloton, J., Ishida, E. E. O., et al. (2021). *fink, a new generation of broker for the LSST community*. Monthly Notices of the Royal Astronomical Society 501, 3272 | paper | [10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602) |
| Fink broker collaboration (2026). *Fink/LSST public REST API (objects, sources, conesearch, SSO, SSoFT)*. API documentation: https://api.lsst.fink-portal.org/ | archive | [link](https://api.lsst.fink-portal.org/) |
| NSF-DOE Vera C. Rubin Observatory (2026). *Legacy Survey of Space and Time Prompt Products: alert packets*. Rubin Observatory data release, DOI 10.71929/rubin/3020139 | data | [10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139) |
| Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023). *Gaia Data Release 3: Summary of the content and survey properties*. Astronomy & Astrophysics 674, A1 | paper | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |
| Dey, A., Schlegel, D. J., Lang, D., et al. (2019). *Overview of the DESI Legacy Imaging Surveys*. The Astronomical Journal 157, 168 | paper | [10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d) |
| Legacy Surveys project (2023). *DESI Legacy Imaging Surveys Data Release 10 (griz imaging, Tractor catalogs, viewer and cutout service)*. Data release: https://www.legacysurvey.org/dr10/description/ | data | [link](https://www.legacysurvey.org/dr10/description/) |
| NOIRLab Astro Data Lab (2026). *NOIRLab Astro Data Lab TAP service (Legacy Survey DR10 tables and cross-matches)*. Service: https://datalab.noirlab.edu/ | archive | [link](https://datalab.noirlab.edu/) |
| Mikulski Archive for Space Telescopes (STScI) (2026). *Mikulski Archive for Space Telescopes: TESS, Kepler and JWST data products*. Archive: https://mast.stsci.edu/ | archive | [link](https://mast.stsci.edu/) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Small-Body Database (SBDB) and API: orbits, physical parameters and close approaches*. Service: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html | archive | [link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html) |
| Minor Planet Center (IAU) (2026). *Minor Planet Center: astrometric observations, orbits and designations of Solar System objects (get-obs API)*. Service: https://www.minorplanetcenter.net/ | archive | [link](https://www.minorplanetcenter.net/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Alert-to-dossier cross-matching: Rubin/Fink alert position vs Gaia DR3, Legacy Survey DR10, known exoplanet hosts, MAST coverage and Solar System catalogues | Moller et al. 2021 ([10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602)); Rubin Observatory 2026 (alert packets) ([10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); MAST ([link](https://mast.stsci.edu/)) |
| Alert time normalisation (Rubin MJD TAI to UTC/TDB) for comparison with other archives | Moller et al. 2021 ([10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602)); Astropy Collaboration 2022 ([10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)); JPL Horizons ([link](https://ssd.jpl.nasa.gov/horizons/)) |
| Service outputs are positional cross-matches with separations and caveats, not classifications or discoveries | Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/)** — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute · API: `https://mast.stsci.edu/api/v0/invoke`
  - *Note:* API requests are JSON POSTs to /api/v0/invoke with {'request': <json string>}. Product files are fetched from https://mast.stsci.edu/api/v0.1/Download/file?uri=<dataURL>.
- **[Fink/LSST public API](https://api.lsst.fink-portal.org/)** — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API · DOI: [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385) · API: `https://api.lsst.fink-portal.org/swagger.json`
  - *Note:* Read endpoints are public. Some endpoints are slow or return the doc string when called without required parameters; always check the response content type.
- **[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)** — NOIRLab Astro Data Lab (Legacy Survey DR10 tables) · API: `https://datalab.noirlab.edu/tap/sync`
  - *Note:* TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.
- **[Astropy (time scales, units, FITS, tables)](https://www.astropy.org/)** — Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ 935, 167 · DOI: [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74) · API: `https://docs.astropy.org/en/stable/time/`

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/alert_dossier/20261221T190830Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/alert_dossier/run.py` builds the demo dossier from the most recent Fink/LSST alert for the default tag (add `--offline` to reuse cached HTTP responses; `--tag TAG` selects another Fink tag).
- `python projects/alert_dossier/run.py --ra RA --dec DEC --radius 15` builds a position-only dossier; `--alert-json FILE` builds one from a saved alert JSON.
- `python projects/alert_dossier/run.py --serve 8765` exposes the same queries as `GET /health` and `GET /dossier?ra=<deg>&dec=<deg>&radius=<arcsec>`.
- `python -m pytest projects/alert_dossier/tests -q` runs the synthetic unit tests and the HTTP API tests.
- `python scripts/replay_run.py --project alert_dossier` re-executes the pipeline from `evidence_raw/` and compares `results.json` field by field; `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-ALERT-0001 — Fink/LSST lists 17 alert tags, 10 of them API-supported; tag 'extragalactic_new_candidate' is API-supported: Select LSST alerts new (< 5days first apparition), bright (mag < 24), potentially extragalactic with a fading or rising rate passing the cuts

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/tags>
- **Query parameters:** `{"endpoint": "/api/v1/tags"}`
- **Retrieved (UTC):** 2026-12-21T19:08:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0001_fink_tags.json` · 2,755 bytes · `unknown`
- **SHA-256:** `ebdea57800c10f1d99f63dc9f54a1b1b48c9a56f61bb5670696a56f6162eaeb3`
- **Excerpt from the raw response:** `{"n_tags": 17, "n_api_supported": 10, "selected_tag": {"API support": true, "description": "Select LSST alerts new (< 5days first apparition), bright (mag < 24), potentially extragalactic with a fading or rising rate passing the cuts"}}`
- **Interpretation (why this is evidence):** The tags endpoint is the broker's own registry of curated alert selections. Confirming that the demo tag is marked 'API support': true shows that /api/v1/tags?tag=<tag> is a documented public query rather than a guessed endpoint, and records the broker's definition of what the tag selects.
- **Caveats:** Tag definitions are maintained by Fink and can change; a tag selects alerts by broker-side cuts and is a selection function, not a physical classification.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/tags> · <https://lsst.fink-portal.org/>

### EV-ALERT-0002 — Fink tag 'extragalactic_new_candidate' returns 1 alert(s); selected diaObjectId 171369954607628332, diaSourceId 171369954921152518, RA 137.314525, Dec +1.299509, band i, midpointMjdTai 61395.359215 (MJD TAI), psfFlux 30216.5 nJy (SNR 7.184), classifier scores: cats=0.7856, earlySNIa=-1, snnSnVsOthers=0.7659.

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json>
- **Query parameters:** `{"tag": "extragalactic_new_candidate", "n": 1, "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T19:08:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0002_fink_alert_extragalactic_new_candidate.json` · 3,815 bytes · `unknown`
- **SHA-256:** `55e89f8512928c0e141a9b09b97017a0e386c1df2a6d28c6ae08c5fcad505543`
- **Excerpt from the raw response:** `{"f:clf_cats_class": 11, "f:clf_cats_score": 0.7855969, "f:clf_earlySNIa_score": -1.0, "f:clf_elephant_kstest_science": null, "f:clf_elephant_kstest_template": null, "f:clf_snnSnVsOthers_score": 0.76589745, "f:fink_broker_version": "5.0rc0", "f:fink_science_version": "9.7.0", "f:lsst_schema_version": "lsst.v11_2", "f:xm_gaiadr3_DR3Name": "Fail", "f:xm_gaiadr3_Plx": null, "f:xm_gaiadr3_VarFlag": "0", "f:xm_gaiadr3_e_Plx": null, "f:xm_gcvs_type": null, "f:xm_legacydr8_e_zphot": null, "f:xm_legacydr8_fqual": null, "f:xm_legacydr8_pstar": null, "f:xm_legacydr8_zphot": null, "f:xm_mangrove_2MASS_name": null, "f:xm_mangrove_HyperLEDA_name": null, "f:xm_mangrove_ang_dist": null, "f:xm_mangrove_lum_dist": null, "f:xm_milliquas_redshift": null, "f:xm_milliquas_type": null, "f:xm_simbad_otype": "Fail", "f:xm_spicy_class": null, "f:xm_tns_fullname": null, "f:xm_tns_redshift": null, "f:xm_tns_type": null, "f:xm_vsx_Type": null, "f:xm_x3hsp_type": null, "f:xm_x4lac_type": null, "r:apFlux": 11926.153, "r:apFluxErr": 9327.586, "r:apFlux_flag": false, "r:apFlux_flag_apertureTruncated": false, "r:band": "i", "r:bboxSize": 15, "r:centroid_flag": false, "r:dec": 1.2995094105, "r:decErr": 1.73598e-05, "r:detector": 8, "r:diaObjectId": 171369954607628332, "r:diaSourceId": 171369954921152518, "r:dipoleAngle": null, "r:dipoleChi2": null, "r:dipoleFitAttempted": false, "r:dipoleFluxDiff": null, "r:dipoleFluxDiffErr": null, "r:dipoleLength": null, "r:dipoleMeanFlux": null, "r:dipoleMeanFluxErr": nul…`
- **Interpretation (why this is evidence):** This is the alert packet itself: a Rubin/LSST difference-imaging detection of one diaSource. Its position (ra, dec), epoch (midpointMjdTai, MJD TAI), band, PSF flux and SNR define the cone centre and the metadata of the dossier; the f:-prefixed keys are values added by the Fink broker (classifier scores and its own cross-match annotations), recorded as metadata rather than as facts about the source's nature.
- **Caveats:** Broker classifier scores are probabilistic and may be -1.0 when a classifier did not run; the alert is a single-epoch difference-image detection whose reality and nature need independent vetting. Alert content is a snapshot at emission time and can be revised by the broker later.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json> · <https://lsst.fink-portal.org/>

### EV-ALERT-0003 — Alert time normalisation: midpointMjdTai 61395.359215336 (MJD TAI) = JD 2461395.859215336 (TAI) = JD 2461395.858787095 (UTC) = 2026-12-21 08:36:39.205 UTC = JD 2461395.859587831 (TDB) = 2026-12-21 08:37:48.389 TDB; TAI - UTC = 37.000 s, TT - UTC = 69.184014 s, TDB - UTC = 69.183612 s.

- **Source:** Astropy (time scales, units, FITS, tables) — Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ 935, 167
- **DOI:** [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- **Citations for this data/source:** [Astropy Collaboration 2022](https://doi.org/10.3847/1538-4357/ac7c74)
- **Landing page:** <https://www.astropy.org/>
- **Query parameters:** `{"mjd_tai": 61395.3592153359, "conversion": "JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = tai_to_utc_jd(JD TAI); JD(TDB) = utc_to_tdb_jd(JD UTC)  [astroscout_core.time_audit / astropy.time]"}`
- **Retrieved (UTC):** 2026-12-21T19:08:31Z
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0003_time_normalisation.json` · 663 bytes · `unknown`
- **SHA-256:** `1441095f5ee0b45f3ab6b60452641ec44a86116d69ed97d906ba38929ed26c40`
- **Excerpt from the raw response:** `{"input_scale": "MJD(TAI)", "mjd_tai": 61395.3592153359, "tai_jd": 2461395.859215336, "utc_jd": 2461395.858787095, "tdb_jd": 2461395.8595878314, "utc_mjd": 61395.358787095174, "tdb_mjd": 61395.35958783142, "utc_iso": "2026-12-21 08:36:39.205", "tdb_iso": "2026-12-21 08:37:48.389", "tai_minus_utc_s": 37.0, "tt_minus_utc_s": 69.184014, "tdb_minus_utc_s": 69.183612, "tdb_minus_tt_ms": -0.402331, "utc_minus_tai_s": -37.0, "mjd_tai_minus_mjd_utc": 0.00042824074625968933, "conversion": "JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = tai_to_utc_jd(JD TAI); JD(TDB) = utc_to_tdb_jd(JD UTC)  [astroscout_core.time_audit / astropy.time]"}`
- **Interpretation (why this is evidence):** Rubin/Fink alert times are MJD on the TAI scale, which has no leap seconds; most other archives use UTC or TDB. Converting explicitly gives the alert epoch in each scale and records the offsets at this epoch, so the alert can be compared with UTC-tagged observations (MAST, MPC, Legacy Survey mjd_min/mjd_max) and TDB ephemerides (JPL Horizons, BJD) without a silent 37 s error.
- **Caveats:** Conversions use astropy.time via astroscout_core.time_audit with built-in leap-second and TDB models; the TDB-TT term is periodic (about 1.7 ms amplitude) and is evaluated at this epoch. Future leap seconds would change TAI-UTC for later epochs.
- **Links:** <https://docs.astropy.org/en/stable/time/>

### EV-ALERT-0004 — Gaia DR3 returns 2 source(s) within 15 arcsec of RA 137.314525, Dec +1.299509 (ICRS); nearest source_id 3843602001678679936 at 0.157 arcsec (G = 18.2 mag, RUWE = 0.9807, parallax = 1.088 +/- 0.1566 mas, pmRA = -2.637, pmDec = 7.99 mas/yr, BP-RP = 2).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29>
- **Query parameters:** `{"ADQL": "SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))"}`
- **Retrieved (UTC):** 2026-12-21T19:08:33Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0004_gaia_dr3_cone.json` · 2,306 bytes · `unknown`
- **SHA-256:** `051e504b5616d126cad714e0302da4b8d032e7e3f1f4809e0913a8452c9f0c12`
- **Excerpt from the raw response:** `[{"source_id": 3843602001678679936, "ra": 137.3145070573506, "dec": 1.2994699279378186, "parallax": 1.0884995189668178, "parallax_error": 0.15655078, "pmra": -2.6366282866285866, "pmdec": 7.990183682220886, "ruwe": 0.9806689, "phot_g_mean_mag": 18.200684, "bp_rp": 1.9997978}, {"source_id": 3843601967318940288, "ra": 137.31198485219508, "dec": 1.2975770926301897, "parallax": -0.7994510702452339, "parallax_error": 1.1026701, "pmra": 3.1371994164712538, "pmdec": -3.3443326415976937, "ruwe": 1.0765146, "phot_g_mean_mag": 20.53665, "bp_rp": 1.2536812}]`
- **Interpretation (why this is evidence):** Gaia DR3 supplies milliarcsecond-level optical astrometry and quality indicators (RUWE, parallax, proper motion) for the nearest star(s). For an alert, the nearest Gaia source is the first candidate optical counterpart/host; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. An empty result is an honest non-detection (the counterpart may be fainter than the Gaia limit or the alert offset from its host).
- **Caveats:** Gaia positions are at epoch J2016.0 and are not propagated inside the query (propagation to the alert epoch is a separate diagnostic). The query is capped at TOP 10 rows without ORDER BY distance, so in crowded fields the count is a lower limit and 'nearest' is the nearest among the returned rows.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29> · <https://gea.esac.esa.int/archive/>

### EV-ALERT-0005 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 6 source(s) in the box around RA 137.314525, Dec +1.299509 (ICRS); nearest within 15 arcsec is ls_id 10995470819133901 at 0.16 arcsec (type PSF, r = 18.24 mag, g = 19.67, i = 17.44, z = 17.1, brick 1373p012, coadd MJD 58146.2-58923.2 UTC).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+137.310358+and+137.318693%29%29+and+dec+between+1.295343+and+1.303676>
- **Query parameters:** `{"ADQL": "select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 137.310358 and 137.318693)) and dec between 1.295343 and 1.303676"}`
- **Retrieved (UTC):** 2026-12-21T19:08:39Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0005_ls_dr10_tractor.xml` · 4,549 bytes · `unknown`
- **SHA-256:** `2490be8ed44578196ce0c0189c6f3756220cda61e597243a0b441167dbda7fe3`
- **Excerpt from the raw response:** `[{"brickid": 338117, "brickname": "1373p012", "objid": 2406, "ls_id": 10995470819133798, "ra": 137.3105182655057, "dec": 1.295478599249579, "type": "EXP", "mag_g": 22.488290786743164, "mag_r": 21.539531707763672, "mag_i": 21.043724060058594, "mag_z": 20.78668785095215, "flux_r": 2.422074794769287, "mjd_min": 58146.23270997074, "mjd_max": 59310.05847307074}, {"brickid": 338117, "brickname": "1373p012", "objid": 2408, "ls_id": 10995470819133800, "ra": 137.3105867552559, "dec": 1.296454395175536, "type": "PSF", "mag_g": 21.788604736328125, "mag_r": 20.272523880004883, "mag_i": 19.490127563476562, "mag_z": 19.14702033996582, "flux_r": 7.7801971435546875, "mjd_min": 58146.23270997074, "mjd_max": 59310.05847307074}, {"brickid": 338117, "brickname": "1373p012", "objid": 2453, "ls_id": 10995470819133845, "ra": 137.3119848521951, "dec": 1.29757709263019, "type": "PSF", "mag_g": 22.00598907470703, "mag_r": 20.623647689819336, "mag_i": 19.752668380737305, "mag_z": 19.37486457824707, "flux_r": 5.630421161651611, "mjd_min": 58146.23270997074, "mjd_max": 58923.18781646074}]`
- **Interpretation (why this is evidence):** The Legacy Survey DR10 Tractor catalogue gives deep griz optical sources near the alert position. The nearest Tractor source is a candidate quiescent counterpart/host in archival imaging (its type and magnitudes describe the static light); the coadds predate a 2026 Rubin alert and are not detections of the alert source.
- **Caveats:** Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at TOP 200 rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain; DR10 has no Galactic-plane coverage.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+137.310358+and+137.318693%29%29+and+dec+between+1.295343+and+1.303676> · <https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10>

### EV-ALERT-0006 — NASA Exoplanet Archive pscomppars returns no confirmed-planet row within 15 arcsec of RA 137.314525, Dec +1.299509 (ICRS) (HTTP 200, empty table).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))"}`
- **Retrieved (UTC):** 2026-12-21T19:08:41Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0006_nea_pscomppars.json` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite parameters. A positional match identifies a known planetary system and supplies planet parameters; it is a cross-reference, not a new detection. An empty result is an honest non-detection (confirmed planets only).
- **Caveats:** pscomppars stores host-star coordinates, not planet positions; parameters are literature composites that change over time. An empty result means no confirmed planet in this cone, not that the star has no planets.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json> · <https://exoplanetarchive.ipac.caltech.edu/>

### EV-ALERT-0007 — MAST CAOM (Mast.Caom.Cone, radius 15 arcsec) returns 72 observation(s) whose footprint overlaps RA 137.314525, Dec +1.299509 (ICRS); collections: SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3. Nearest field centre: sdss_image_000308-6-0207 (SDSS, SDSS Camera) with s_ra/s_dec 76.3825 arcsec from the cone centre.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 137.3145254741, "dec": 1.2995094105, "radius": 0.004166666666666667}}`
- **Retrieved (UTC):** 2026-12-21T19:08:47Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0007_mast_caom_cone.json` · 88,318 bytes · `unknown`
- **SHA-256:** `5b3a88f3861f2f47d22142467f64dcd2fe44759b55767c6045dcadf91f6c1c11`
- **Excerpt from the raw response:** `{"n_observations": 72, "by_collection": [["SWIFT", 47], ["GALEX", 6], ["HLSP", 6], ["PS1", 5], ["TESS", 5], ["SDSS", 3]], "examples": [{"obs_id": "sdss_image_000308-6-0207", "obs_collection": "SDSS", "target_name": "000308-6-0207", "instrument_name": "SDSS Camera", "proposal_id": "N/A", "t_exptime": 53.907456, "dataproduct_type": "image", "t_min": 51140.50120601852, "t_max": 51140.505147077034, "s_ra": 137.310074218, "s_dec": 1.32025484925, "separation_arcsec": 76.383}, {"obs_id": "00036200007", "obs_collection": "SWIFT", "target_name": "MOJB0906+015", "instrument_name": "UVOT", "proposal_id": null, "t_exptime": 203.257035706923, "dataproduct_type": "cube", "t_min": 55265.5128819, "t_max": 55265.5152662, "s_ra": 137.285478364214, "s_dec": 1.34310491147967, "separation_arcsec": 188.575}, {"obs_id": "00091939006", "obs_collection": "SWIFT", "target_name": "SDSS090910.09+012135", "instrument_name": "UVOT", "proposal_id": null, "t_exptime": 163.9260451921458, "dataproduct_type": "cube", "t_min": 56931.056794, "t_max": 56931.8010069, "s_ra": 137.29890057485102, "s_dec": 1.35163832688313, "separation_arcsec": 195.909}]}`
- **Interpretation (why this is evidence):** The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission (TESS, Kepler, JWST, HST, SWIFT, GALEX, ...). It tells an astronomer which facilities have data on this field or target; it is a data-availability summary, not a detection of the alert source.
- **Caveats:** Wide-field observations (e.g. TESS full-frame images, PS1 skycells) overlap the cone without being targeted at the position; counts are observation-level rows, not unique targets, and no products are downloaded here.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
