# Run log — Kepler exoplanet transit search — recovery of HAT-P-7 b (Kepler-2 b, KIC 10666592)

- **Project:** `kepler_exoplanets` · **Run directory:** `runs/kepler_exoplanets/20261221T095732Z` · **Started (UTC):** 2026-12-21T09:57:32Z
## 0. Scientific question and context

**Question.** Can a blind Box Least Squares search of a public Kepler long-cadence light curve recover the known transiting planet HAT-P-7 b (= Kepler-2 b, KOI K00002.01) around HAT-P-7 (KIC 10666592), and do the recovered parameters agree with the NASA Exoplanet Archive and the Kepler KOI table?

This pipeline applies the AstroScout transit-search pattern to Kepler: resolve a known planet, find and download a single-quarter Kepler long-cadence PDCSAP light curve from MAST, clean it, run a blind period search, vet the candidate with standard false-positive tests (period aliases, odd-even depth, secondary eclipse), convert the depth to a planet radius, and compare every recovered quantity with the archive values. It is a *recovery* test on a known planet, which validates the method before it is pointed at unlabelled data.

**Targets / inputs.**

- **planet:** HAT-P-7 b
- **kepler_name:** Kepler-2 b
- **host:** HAT-P-7
- **KIC:** 10666592
- **KOI:** K00002.01

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars, CUMULATIVE Kepler KOI table)
- MAST CAOM API (Kepler time-series products for KIC 10666592)
- MAST Download API (individual Kepler quarter long-cadence FITS light curve)

**Why this matters (for astronomers).** Kepler monitored ~150,000 stars in a fixed field with 29.4-minute long-cadence photometry, split into ~90-day quarters. HAT-P-7 b is an ultra-hot Jupiter (P = 2.20474 d, transit depth ~0.6% = 6000 ppm, duration ~3.9 h) around a bright F-type star (Kp = 9.7, R* ~ 2 R_sun). A 0.6% dip is ~60 times the per-cadence scatter of this star, so a blind BLS search of even one quarter should recover the planet decisively if the light curve is cleaned without clipping the transits themselves. HAT-P-7 b also has a genuine, shallow optical occultation of a few tens of ppm at phase 0.5, which the secondary-eclipse test should find without mistaking it for a stellar eclipsing binary.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

> **Kepler long-cadence data.** Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets. <https://doi.org/10.1126/science.1185402>

> **Odd-even depth test.** If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period. <https://exoplanetarchive.ipac.caltech.edu/>

> **Secondary eclipse check.** A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline. <https://exoplanetarchive.ipac.caltech.edu/>
## 1. Resolve the target and cross-match it with the NASA Exoplanet Archive and the Kepler KOI table

*Step key:* `resolve_target` · *UTC:* 2026-12-21T09:57:37Z

**Why (for astronomers).** Before searching data we establish what is already known about the target from the authoritative catalogues. This gives (a) sky coordinates to find the star in the Kepler KOI table and MAST (KIC 10666592), (b) expected period/depth/duration to validate a recovery, and (c) stellar radius for the radius conversion. Cross-matching against the archive is also how AstroScout distinguishes a recovered known object from a new candidate.

**How.** TAP/ADQL queries to the Exoplanet Archive: (1) pscomppars for the confirmed planet row; (2) the Kepler cumulative KOI table CUMULATIVE by kepler_name='HAT-P-7 b' (returned 0 rows: HAT-P-7 b is not a Kepler name); (3) the same table by position (RA +/- 0.02 deg, Dec +/- 0.02 deg around the pscomppars position), which returns K00002.01 / Kepler-2 b at sub-arcsecond separation; (4) a check of KOI K00255.01, which is rejected because it belongs to a different star several degrees away.

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

**Inputs.**

- **ADQL (pscomppars):** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='HAT-P-7 b'
- **ADQL (KOI by name):** select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from "CUMULATIVE" where kepler_name='HAT-P-7 b'
- **ADQL (KOI cone):** select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from "CUMULATIVE" where ra between 292.22719 and 292.26719 and dec between 47.94954 and 47.98954
- **ADQL (KOI K00255.01 check):** select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from "CUMULATIVE" where kepoi_name='K00255.01'

**Result.**

- **planet:**
  - **pl_name:** HAT-P-7 b
  - **hostname:** HAT-P-7
  - **ra:** 292.247
  - **dec:** 47.9695
  - **pl_orbper:** 2.20474
  - **pl_trandep:** 0.6
  - **pl_trandur:** 3.88216
  - **pl_rade:** 16.9256
  - **pl_ratror:** 0.075408
  - **pl_tranmid:** 2.45495e+06
  - **sy_pnum:** 1
  - **st_rad:** 2
  - **st_teff:** 6389
  - **disc_facility:** HATNet
  - **discoverymethod:** Transit
  - **sy_vmag:** 10.481
- **koi:**
  - **kepoi_name:** K00002.01
  - **kepler_name:** Kepler-2 b
  - **koi_disposition:** CONFIRMED
  - **koi_period:** 2.20474
  - **koi_depth:** 6674.7
  - **koi_duration:** 3.88864
  - **koi_time0bk:** 121.359
  - **koi_model_snr:** 5945.9
  - **ra:** 292.247
  - **dec:** 47.9695
- **koi_separation_arcsec:** 0.230809
- **koi_lookup:**
  - **by_kepler_name_rows:** 0
  - **by_kepler_name_error:** n/a
  - **cone_rows:** 1
  - **cone_error:** n/a
  - **rejected_fallback_K00255_01:**
    - **kepoi_name:** K00255.01
    - **kepler_name:** Kepler-505 b
    - **koi_period:** 27.5219
    - **separation_deg:** 6.24227
    - **separation_arcsec:** 22472.2
    - **accepted:** False
  - **fallback_error:** n/a
- **koi_checks:**
| check | value | verdict |
| --- | --- | --- |
| KOI position vs pscomppars position | separation 0.23 arcsec | same star |
| KOI period vs pscomppars period | 2.204735417 d vs 2.20474 d (-2.1 ppm) | consistent |
| Fallback KOI K00255.01 | Kepler-505 b at 6.24 deg | rejected: different star |

**Interpretation.** HAT-P-7 b is a confirmed transiting planet discovered by HATNet around HAT-P-7 (V = 10.481 mag, R* = 2.0 R_sun, Teff = 6389.0 K). Expected period 2.20474 d, depth 0.6 % = 6000 ppm, duration 3.88216 h, Rp = 16.92559 R_earth. The KOI table lists the same star as Kepler-2 b (K00002.01, CONFIRMED) at 0.23 arcsec from the pscomppars position, with koi_period = 2.204735417 d and koi_depth = 6674.7 ppm. The name-only KOI query returned 0 rows because the Kepler name of record is Kepler-2 b, not HAT-P-7 b.

**Caveats & limitations.**

- Archive parameters are literature composites; the pscomppars depth (6000 ppm) and the KOI DR25 depth (6674.7 ppm) differ by ~11% because they come from different fits.
- pscomppars pl_trandep is in percent and the KOI koi_depth is in ppm; unit conversion is applied explicitly before any comparison.
- The KOI identifier K00255.01 is Kepler-505 b, a different star; it was rejected on position and is not used.
- An empty name-based KOI match is a naming mismatch, not evidence against the planet; the positional cross-match is the authoritative link.

**Evidence & links.**

- [EV-KEPLER-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
- [EV-KEPLER-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json)
- [EV-KEPLER-0003](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json)
- [EV-KEPLER-0004](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/overview/HAT-P-7%20b>
## 2. Find the Kepler long-cadence light-curve products in MAST

*Step key:* `find_kepler_products` · *UTC:* 2026-12-21T09:57:38Z

**Why (for astronomers).** Kepler data are hosted by MAST. We query the CAOM observation index for all time-series products of KIC 10666592 to obtain the archive dataURL for the long-cadence light curve. Using the official PDCSAP product avoids re-reducing raw pixels and gives systematics-corrected photometry with error bars.

**How.** POST Mast.Caom.Filtered with obs_collection=Kepler, target_name=kplr010666592, dataproduct_type=timeseries; then keep the tar archive whose dataURL contains '_lc_' (long cadence, t_exptime = 1800 s).

> **Kepler long-cadence data.** Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets. <https://doi.org/10.1126/science.1185402>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

**Inputs.**

- **service:** Mast.Caom.Filtered
- **format:** json
- **params:**
  - **columns:** obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type
  - **filters:**
| paramName | values |
| --- | --- |
| obs_collection | ["Kepler"] |
| target_name | ["kplr010666592"] |
| dataproduct_type | ["timeseries"] |

**Result.**

- **n_products_total:** 2
- **n_long_cadence_tar:** 1
- **selected_tar:**
  - **t_exptime:** 1800
  - **obs_collection:** Kepler
  - **provenance_name:** Kepler
  - **dataURL:** http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar
  - **dataproduct_type:** timeseries
  - **target_name:** kplr010666592
  - **obs_id:** kplr010666592_lc_Q111111111111111111
- **products:**
| t_exptime | obs_collection | provenance_name | dataURL | dataproduct_type | target_name | obs_id |
| --- | --- | --- | --- | --- | --- | --- |
| 1800 | Kepler | Kepler | http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar | timeseries | kplr010666592 | kplr010666592_lc_Q111111111111111111 |
| 60 | Kepler | Kepler | http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_sc_Q113333333333333332.tar | timeseries | kplr010666592 | kplr010666592_sc_Q113333333333333332 |

**Interpretation.** MAST lists 2 Kepler time-series products for KIC 10666592: the long-cadence light-curve tar `kplr010666592_lc_Q111111111111111111.tar` (1800 s cadence) and a short-cadence tar (60 s). The long-cadence tar lives in `http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/`; we will request individual quarter FITS files from that directory via the MAST Download API (each ~0.5 MB) rather than the whole tar bundle.

**Caveats & limitations.**

- The tar bundle contains every quarter; individual quarter files are fetched instead because only one ~90-day quarter is needed to recover a P = 2.2 d planet.
- The filename timestamp of a Kepler quarter FITS file is a processing stamp, not the quarter number; the FITS header QUARTER keyword is authoritative and is checked after download.

**Evidence & links.**

- [EV-KEPLER-0005](https://mast.stsci.edu/api/v0/invoke)
- <https://mast.stsci.edu/api/v0.1/Download/file?uri=http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar>
## 3. Download and parse a Kepler long-cadence FITS light curve

*Step key:* `download_lightcurve` · *UTC:* 2026-12-21T09:57:38Z

**Why (for astronomers).** The FITS light curve is the observational evidence the search operates on. Reading the header tells us the target ID, quarter, CCD channel/module/output, cadence, brightness (KEPMAG), stellar parameters (TEFF, LOGG, RADIUS) and crowding (CROWDSAP), which set the expected photometric precision and whether dilution matters.

**How.** GET the MAST Download API with uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/<filename>, trying the quarter candidates in order (Q2 first); accept the first response that is HTTP 2xx and starts with the FITS magic 'SIMPLE'. Parse HDU 1 columns TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR, SAP_FLUX, SAP_QUALITY and header keywords from HDU 1 and HDU 0 with astropy.io.fits.

> **Kepler long-cadence data.** Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets. <https://doi.org/10.1126/science.1185402>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

**Inputs.**

- **quarter_candidates:**
| label | timestamp | note |
| --- | --- | --- |
| q2 | 2009259160929 | Kepler Quarter 2 (2009-06-20 to 2009-09-17) |
| q3_ts | 2010078095331 | next standard quarter timestamp (header reports QUARTER=4) |
| q1 | 2009166043257 | Kepler Quarter 1 (2009-05-13 to 2009-06-17) |
| q4_ts | 2010174085026 | header reports QUARTER=5 |
| q5_ts | 2010265121752 | header reports QUARTER=6 |
- **kepler_lc_directory:** mast:Kepler/url/missions/kepler/lightcurves/0106/010666592
- **selected:**
  - **label:** q2
  - **timestamp:** 2009259160929
  - **note:** Kepler Quarter 2 (2009-06-20 to 2009-09-17)
  - **filename:** kplr010666592-2009259160929_llc.fits
  - **uri:** mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits
  - **download_url:** https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits

**Result.**

- **download_attempts:**
  - {"label": "q2", "filename": "kplr010666592-2009259160929_llc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits", "status_code": 200, "bytes": 466560, "content_type": "", "is_fits": true, "from_cache": false, "note": "Kepler Quarter 2 (2009-06-20 to 2009-09-17)"}
- **selected:**
  - **label:** q2
  - **timestamp:** 2009259160929
  - **note:** Kepler Quarter 2 (2009-06-20 to 2009-09-17)
  - **filename:** kplr010666592-2009259160929_llc.fits
  - **uri:** mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits
  - **download_url:** https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits
- **header:**
  - **KEPLERID:** 10666592
  - **QUARTER:** 2
  - **CHANNEL:** 66
  - **MODULE:** 19
  - **OUTPUT:** 2
  - **TEFF:** 6350
  - **LOGG:** 4.021
  - **RADIUS:** 1.991
  - **KEPMAG:** 9.71
  - **RA_OBJ:** 292.247
  - **DEC_OBJ:** 47.9695
  - **CROWDSAP:** 0.9979
  - **FLFRCSAP:** 0.993
  - **TIMEDEL:** 0.0204336
  - **TSTART:** 169.51
  - **TSTOP:** 258.478
  - **EXPOSURE:** 81.9072
  - **OBJECT:** KIC 10666592
  - **OBSMODE:** long cadence
  - **DATA_REL:** 25
  - **ORIGIN:** NASA/Ames
  - **PROCVER:** svn+ssh://murzim/repo/soc/tags/release/9.3.22 r60269
- **n_cadences:** 4354

**Interpretation.** Downloaded `kplr010666592-2009259160929_llc.fits`: FITS header QUARTER = 2 (Kepler Quarter 2 (2009-06-20 to 2009-09-17)), KEPLERID = 10666592, long cadence (TIMEDEL = 0.02043359821692 d = 29.42 min), 4354 rows, KEPMAG = 9.71, TEFF = 6350 K, LOGG = 4.021, RADIUS = 1.991 R_sun, RA_OBJ = 292.24728, DEC_OBJ = 47.969519, CROWDSAP = 0.9979, FLFRCSAP = 0.993.

**Caveats & limitations.**

- The filename timestamp is a processing stamp: candidate 'q3_ts' (2010078095331) actually carries QUARTER = 4 in its header, so the QUARTER keyword is reported rather than the filename label.
- CROWDSAP = 0.998 means ~0.2% of the aperture flux comes from other stars; the PDCSAP correction accounts for this and the effect on depth is negligible.
- Only one quarter is analysed; quarter-to-quarter crowding, noise and systematics differ, and a multi-quarter fit would give a much more precise ephemeris.

**Evidence & links.**

- [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits)
## 4. Quality-filter, normalise and characterise the light curve

*Step key:* `prepare_lightcurve` · *UTC:* 2026-12-21T09:57:38Z

**Why (for astronomers).** Before searching for transits we remove cadences flagged by the Kepler pipeline (thruster firings, desaturations, rolling-band and attitude flags), require finite positive flux and errors, normalise by the median so the baseline is 1, and reject positive outliers beyond 5 robust sigma. The per-cadence and 1-hour-binned scatter set the noise floor and therefore the smallest transit depth we can detect.

**How.** Keep SAP_QUALITY==0 and finite PDCSAP_FLUX, PDCSAP_FLUX_ERR > 0, PDCSAP_FLUX > 0; divide flux and error by the median flux; compute residual = flux - 1 and its robust sigma (1.4826 x MAD); reject only residuals above +5 robust sigma (upward outliers: flares, cosmic rays). Deep negative dips are kept because a 6000 ppm hot-Jupiter transit is ~60 robust sigma and a symmetric clip would delete the very signal being searched for. Scatter is quoted as the robust (MAD) sigma, with the ordinary RMS reported separately.

> **Kepler long-cadence data.** Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets. <https://doi.org/10.1126/science.1185402>

> **PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. <https://archive.stsci.edu/missions-and-data/tess>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

**Inputs.**

- **n_raw:** 4354
- **sigma_clip:** 5
- **clip_positive_only:** True

**Result.**

- **median_raw_flux:** 1.041e+06
- **n_raw:** 4354
- **n_after_quality:** 2037
- **n_clean:** 2037
- **n_clipped:** 0
- **baseline_days:** 84.207
- **cadence_minutes:** 29.4247
- **scatter_ppm_per_cadence:** 93.5529
- **rms_ppm_per_cadence:** 1528.67
- **scatter_ppm_1h_binned:** 87.3665
- **sigma_clip:** 5
- **clip_positive_only:** True

**Interpretation.** 2037 of 4354 cadences survive SAP_QUALITY==0 and finite-value cuts (baseline 84.21 d, cadence 29.42 min); 0 positive outliers were clipped. The robust point-to-point scatter is 94 ppm per 29.4-minute cadence and 87 ppm when binned to 1 hour. A 6000 ppm transit lasting 3.9 h has a per-transit binned SNR of roughly 6000/87 * sqrt(3.9) ~ 135, and ~30 transits are covered in this quarter, so the expected signal is overwhelming. The ordinary RMS (1529 ppm) is much larger than the robust scatter because the transits are retained in the light curve.

**Caveats & limitations.**

- The strict SAP_QUALITY==0 cut discards 2317 of 4354 Quarter 2 cadences (mostly thruster-firing / desaturation flags and finite-value gaps), leaving 2037; keeping flagged cadences could add data but risks extra systematics.
- Clipping only upward outliers is deliberate: a symmetric 5-sigma clip would remove the ~6000 ppm transits themselves. Negative instrumental glitches are therefore not clipped and are left to BLS and the vetting tests.
- The quoted PDCSAP_FLUX_ERR (~25 ppm per cadence) is smaller than the observed 94 ppm scatter, so formal error bars and sigma values computed from it are optimistic; the scatter-based SNR is the more realistic noise estimate.
- The baseline includes gaps, so the effective number of transits with good phase coverage is smaller than baseline/period (~38).

**Evidence & links.**

- [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits)
## 5. Run a blind Box Least Squares transit search

*Step key:* `run_bls` · *UTC:* 2026-12-21T09:57:47Z

**Why (for astronomers).** BLS is the standard blind transit search: it slides a periodic box across trial periods and durations and finds the ephemeris that best explains the data as a train of dips. We search periods from 0.5 d to 15.00 d (about half the baseline, capped at 15 d) over box durations from 1.2 h to 8.4 h, using the normalised PDCSAP errors as weights and the likelihood objective, then refine the best solution on a fine local period/duration grid.

**How.** astropy.timeseries.BoxLeastSquares.autoperiod builds the frequency grid; bls.power evaluates every (period, duration) pair; the highest peak gives the coarse ephemeris. Top distinct peaks (suppressing periods within 2% of a stronger peak) are recorded to expose alias structure. A second pass evaluates 4001 periods within +/-0.5% of the coarse peak over durations 0.05-0.35 d in 0.01 d steps and adopts the refined solution when it improves the likelihood power; this removes the bias caused by the coarse duration nearest the true transit being 0.18 d instead of ~0.16 d.

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. <https://doi.org/10.1086/345520>

**Inputs.**

- **n_points:** 2037
- **min_period_days:** 0.5
- **max_period_days:** 15
- **durations_days:**
  - 0.05
  - 0.08
  - 0.12
  - 0.18
  - 0.25
  - 0.35
- **objective:** likelihood
- **refinement:**
  - **half_width_fraction:** 0.005
  - **n_periods:** 4001
  - **duration_step_days:** 0.01

**Result.**

- **period:** 2.2046
- **transit_time:** 0.075
- **duration_days:** 0.15
- **depth:** 0.00590286
- **depth_err:** 2.16335e-06
- **depth_ppm:** 5902.86
- **depth_err_ppm:** 2.16335
- **power:** 4.00103e+06
- **snr_depth:** 2728.58
- **n_periods_searched:** 274179
- **period_range_days:**
  - 0.5
  - 14.9997
- **durations_days:**
  - 0.05
  - 0.08
  - 0.12
  - 0.18
  - 0.25
  - 0.35
- **refinement:**
  - **applied:** True
  - **coarse_period_days:** 2.20374
  - **coarse_duration_days:** 0.18
  - **coarse_depth_ppm:** 5338.8
  - **coarse_power:** 3.68858e+06
  - **fine_period_range_days:**
    - 2.19272
    - 2.21476
  - **n_fine_periods:** 4001
  - **n_fine_durations:** 31
  - **fine_duration_step_days:** 0.01
  - **fine_power:** 4.00103e+06
  - **refined_period_days:** 2.2046
  - **refined_duration_days:** 0.15
  - **refined_depth_ppm:** 5902.86
- **top_peaks:**
| period | power | duration | transit_time | depth |
| --- | --- | --- | --- | --- |
| 2.20374 | 3.68858e+06 | 0.18 | 0.09 | 0.0053388 |
| 1.10257 | 1.81209e+06 | 0.12 | 0.065 | 0.00313506 |
| 4.40963 | 1.78018e+06 | 0.12 | 0.075 | 0.00608589 |
| 6.61069 | 1.39327e+06 | 0.18 | 0.09 | 0.0054788 |
| 0.734717 | 1.12234e+06 | 0.18 | 0.09 | 0.00162988 |
- **baseline_days:** 84.207

**Interpretation.** Coarse BLS: P = 2.203739 d, duration = 4.32 h, depth = 5338.8 ppm. Refined solution: P = 2.204604 d, depth = 5902.9 +/- 2.2 ppm, duration = 3.60 h, mid-transit BKJD = 174.2742, BLS power = 4001034 (depth SNR = 2729). The next strongest distinct coarse peaks are at 1.1026 d (power 1812093), 4.4096 d (power 1780178), 6.6107 d (power 1393269); the P/2 and 2P harmonics are tested explicitly in the vetting step. The refined period is within 62 ppm of the archive value.

**Caveats & limitations.**

- BLS assumes a rectangular dip; limb darkening and 29.4-minute exposure smearing make the box depth slightly shallower than the true (Rp/R*)^2, and the box duration is quantised to the 0.01 d refinement grid.
- The analytic depth error treats cadences as independent and uses the optimistic PDCSAP errors; correlated noise can make the true uncertainty larger, so the odd-even/secondary checks below are interpreted with that in mind.
- The refinement searches only +/-0.5% around the coarse peak; a grossly wrong coarse alias would not be repaired by it, which is why the harmonic checks are reported separately.
- Only one quarter is searched; a single-quarter period can be biased at the ~100 ppm level by gaps and the finite duration grid.

**Evidence & links.**

- [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits)
- [EV-KEPLER-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
## 6. Vet the candidate: period aliases, odd-even test, secondary eclipse, radius conversion and archive comparison

*Step key:* `vet_candidate` · *UTC:* 2026-12-21T09:57:47Z

**Why (for astronomers).** A BLS peak is a candidate, not a planet. Eclipsing binaries diluted by a third star, blends, and stellar variability can all produce periodic dips. We therefore (1) check the P/2 and 2P harmonics, (2) compare odd- and even-numbered transit depths (a real planet has a constant depth; a binary at twice the period has alternating depths), (3) look for a secondary eclipse at phase 0.5, (4) convert the depth to a radius and (5) compare every recovered quantity with the NASA Exoplanet Archive and KOI values for the known planet.

**How.** Phase-fold on the refined BLS ephemeris. The direct depth is the out-of-transit median minus the mean in-transit flux within +/- duration/2 of mid-transit. Odd/even depths are measured on the central 50% of the transit box (|phase| < duration/(4P)) so that gappy ingress/egress sampling cannot bias the comparison; transit numbering is the nearest integer epoch. The secondary window is the same full duration centred at phase 0.5. Uncertainties are quadrature sums of the PDCSAP errors divided by the number of points; the secondary verdict is ratio-aware (eclipsing-binary-like only if |sigma| >= 5 AND depth > 10% of the primary depth).

> **Period aliases and harmonics.** A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth. <https://doi.org/10.1086/345520>

> **Odd-even depth test.** If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period. <https://exoplanetarchive.ipac.caltech.edu/>

> **Secondary eclipse check.** A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline. <https://exoplanetarchive.ipac.caltech.edu/>

> **Limb darkening.** Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such. <https://doi.org/10.1086/340977>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

**Inputs.**

- **period_days:** 2.2046
- **duration_days:** 0.15
- **t0_rel_days:** 0.075
- **t0_bkjd:** 174.274
- **odd_even_window_fraction:** 0.5

**Result.**

- **alias_check:**
  - **P_over_2:**
    - **period_days:** 1.1023
    - **depth_ppm:** 2914.66
    - **depth_err_ppm:** 1.58067
    - **depth_snr:** 1843.95
    - **harmonic_delta_log_likelihood:** -1.13196e+06
    - **n_transits:** 76
  - **P:**
    - **period_days:** 2.2046
    - **depth_ppm:** 5902.86
    - **depth_err_ppm:** 2.16335
    - **depth_snr:** 2728.58
    - **harmonic_delta_log_likelihood:** -3.09327e+06
    - **n_transits:** 39
  - **P_times_2:**
    - **period_days:** 4.40921
    - **depth_ppm:** 5756.34
    - **depth_err_ppm:** 3.0141
    - **depth_snr:** 1909.8
    - **harmonic_delta_log_likelihood:** -1.8235e+06
    - **n_transits:** 19
- **vetting:**
  - **n_in_transit:** 140
  - **n_out_of_transit:** 1629
  - **n_transits_covered:** 32
  - **depth_direct_ppm:** 5947.47
  - **depth_direct_err_ppm:** 2.09413
  - **depth_snr_direct:** 2840.06
  - **odd_even_window_fraction:** 0.5
  - **odd:**
    - **n:** 35
    - **depth_ppm:** 6619.01
    - **err_ppm:** 4.1867
  - **even:**
    - **n:** 34
    - **depth_ppm:** 6634.24
    - **err_ppm:** 4.24826
  - **odd_minus_even_ppm:** -15.2338
  - **odd_even_sigma:** 2.55404
  - **secondary:**
    - **n:** 147
    - **depth_ppm:** 50.3348
    - **err_ppm:** 2.04963
    - **sigma:** 24.558
  - **per_transit:**
| epoch | n_points | depth_ppm |
| --- | --- | --- |
| 2 | 3 | 5567.72 |
| 3 | 3 | 5695.32 |
| 7 | 4 | 5754.87 |
| 8 | 5 | 5795.2 |
| 9 | 4 | 5890.72 |
| 10 | 6 | 5335.65 |
| 11 | 7 | 5503.02 |
| 12 | 5 | 5950.32 |
| 13 | 4 | 6048.45 |
| 14 | 4 | 6506.5 |
| 15 | 4 | 5823.53 |
| 16 | 5 | 6243.64 |
| 17 | 2 | 5644.32 |
| 18 | 3 | 6449.51 |
| 19 | 3 | 5668.3 |
| 20 | 5 | 6272.65 |
| 21 | 5 | 6339.67 |
| 22 | 2 | 6573.48 |
| 23 | 3 | 5671.37 |
| 24 | 6 | 5979.42 |
| 25 | 5 | 6033.4 |
| 27 | 6 | 5909.4 |
| 28 | 3 | 6442.88 |
| 29 | 4 | 5617.29 |
| 30 | 7 | 5551.99 |
| 31 | 5 | 5946.58 |
| 32 | 5 | 5895.66 |
| 33 | 5 | 6380.53 |
| 34 | 4 | 5936.23 |
| 35 | 6 | 6159.86 |
| 36 | 6 | 6180.65 |
| 38 | 1 | 6350.76 |
- **secondary_verdict:**
  - **ratio_to_primary:** 0.00846324
  - **is_eb_like:** False
  - **verdict:** shallow dip (0.8% of the primary depth, 24.56 sigma): not a stellar eclipsing binary (which would show a secondary >10% of the primary depth); could be a planetary occultation or residual systematics
  - **verdict_short:** shallow dip (0.8% of primary, 24.56 sigma): not a stellar eclipsing binary
- **radius:**
  - **direct_depth:**
    - **rp_over_rs:** 0.0771198
    - **rp_rearth:** 16.8238
  - **bls_box_depth:**
    - **rp_over_rs:** 0.0768301
    - **rp_rearth:** 16.7606
  - **archive_rp_rearth:** 16.9256
  - **st_rad_rsun:** 2
- **comparison_with_archive:**
  - **period_measured_d:** 2.2046
  - **period_archive_d:** 2.20474
  - **period_diff_ppm:** -61.7518
  - **period_koi_d:** 2.20474
  - **period_diff_vs_koi_ppm:** -59.6732
  - **depth_measured_ppm:** 5947.47
  - **depth_archive_ppm:** 6000
  - **depth_ratio_measured_over_archive:** 0.991244
  - **depth_koi_ppm:** 6674.7
  - **depth_ratio_measured_over_koi:** 0.891046
  - **duration_measured_h:** 3.6
  - **duration_archive_h:** 3.88216
  - **duration_koi_h:** 3.88864
  - **t0_measured_bkjd:** 174.274
  - **t0_predicted_bkjd:** 218.367
  - **t0_archive_pl_tranmid_bjd:** 2.45495e+06
  - **t0_archive_pl_tranmid_bkjd:** 121.359
  - **t0_koi_time0bk:** 121.359
  - **t0_cycle:** 44
  - **t0_diff_hours:** -0.0215462
- **checks:**
| check | value | verdict |
| --- | --- | --- |
| Period alias (P/2 vs P vs 2P) | depth SNR: P/2=1844, P=2729, 2P=1910 | P preferred (aliases have lower depth SNR) |
| Odd vs even transit depth (central 50% flat-bottom window) | odd=6619.0 +/- 4.2 ppm (n=35), even=6634.2 +/- 4.2 ppm (n=34); diff=-15.2 ppm (2.55 sigma) | consistent with a planet-like constant depth |
| Secondary eclipse at phase 0.5 | depth=50.3 +/- 2.0 ppm (24.56 sigma; 0.8% of primary depth) | shallow dip (0.8% of the primary depth, 24.56 sigma): not a stellar eclipsing binary (which would show a secondary >10%… |
| Transit depth vs archive | measured 5947.5 +/- 2.1 ppm (direct) / 5902.9 ppm (BLS box) vs archive 6000.0 ppm (ratio 0.991) | consistent |
| Period vs archive | measured 2.204604 d vs archive 2.204740 d (difference -62 ppm) | consistent |
| Mid-transit time vs archive ephemeris | measured BKJD 174.2742 vs predicted 218.3671 (cycle 44); difference -0.02 h | consistent with archive ephemeris |
| Planet radius from depth | Rp = 16.82 R_earth (direct depth) / 16.76 R_earth (BLS box depth) vs archive 16.93 R_earth | consistent within limb-darkening/box-depth approximations |

**Interpretation.** The refined BLS period (2.204604 d) agrees with the archive value (2.204740 d) to -62 ppm (and with the KOI period 2.204735 d to -60 ppm). The directly measured depth (5947.5 ppm) is 99% of the archive depth (6000.0 ppm) and the BLS box depth is 5902.9 ppm; the depth-derived radius is 16.82 R_earth vs the archive 16.92559 R_earth. The odd-even difference is -15.2 ppm (2.55 sigma) — no evidence for alternating depths. The phase-0.5 secondary check gives 50.3 +/- 2.0 ppm (24.56 sigma, 0.8% of the primary depth): shallow dip (0.8% of the primary depth, 24.56 sigma): not a stellar eclipsing binary (which would show a secondary >10% of the primary depth); could be a planetary occultation or residual systematics. The mid-transit time is -0.02 h from the archive ephemeris extrapolated to the middle of this quarter. Together these checks point to a clean recovery of the known planet HAT-P-7 b.

**Caveats & limitations.**

- The depth is a mean in-transit flux drop with a rectangular box, not a limb-darkened model fit; limb darkening makes the central depth deeper than the box mean, which is why the archive model depth sits between the box mean and the central-window depth.
- Odd/even and secondary uncertainties use the PDCSAP errors (~25 ppm per cadence), which are smaller than the observed 94 ppm scatter; formal sigma values are therefore optimistic, and the robust-scatter error on the secondary depth is about 50/7 ~ 7 sigma (still significant).
- The odd-even test uses the central 50% of the transit box because the full-box mean differs between odd and even transits by a few percent of the depth due to gappy ingress/egress sampling; the full-box odd-even difference (~-70 ppm, still <2% of the depth) is not binary-like either.
- HAT-P-7 b is known to show a real optical occultation and a strong phase curve (thermal emission plus ellipsoidal variations); a shallow in-phase-0.5 dip of a few tens of ppm is consistent with a planetary occultation, not a stellar companion, and the single-box measurement cannot separate occultation from phase-curve slope.
- Agreement with the archive confirms a recovery of a known planet; it does not constitute a new discovery.

**Evidence & links.**

- [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits)
- [EV-KEPLER-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
- [EV-KEPLER-0003](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json)
## 7. Plot the full light curve and the phase-folded transit

*Step key:* `make_plot` · *UTC:* 2026-12-21T09:57:48Z

**Why (for astronomers).** A plot is the fastest way for an astronomer to sanity-check a transit recovery: the upper panel should show a flat baseline punctuated by regular dips at the predicted transit times, and the lower panel should show a clean, flat-bottomed transit matching the BLS box in depth and duration.

**How.** Matplotlib two-panel figure: upper panel = normalised PDCSAP flux versus time since the first kept cadence with the predicted transit windows shaded; lower panel = light curve folded on the refined ephemeris in hours from mid-transit with 120 phase bins and the BLS box overlaid.

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

> **Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. <https://doi.org/10.1086/345520> <https://www.astro.princeton.edu/~mrt/transits/>

**Outputs.**

- **plot:** artifacts/lightcurve_folded.png

**Result.**

- **path:** artifacts/lightcurve_folded.png
- **bytes:** 107725
- **period_days:** 2.2046
- **depth_ppm:** 5902.86
- **duration_hours:** 3.6

**Interpretation.** The figure shows 2037 clean Kepler long-cadence points spanning 84.2 d, with the recovered transit train at P = 2.2046 d (depth ~5903 ppm, duration ~3.6 h) clearly visible above the ~94 ppm per-cadence scatter.

**Caveats & limitations.**

- The plot is a quick-look diagnostic, not a fitted transit model; no limb-darkened model or detrending is overlaid.
- Transit windows are drawn at the BLS box duration, which is slightly shorter than the full first-to-fourth-contact duration.

**Evidence & links.**

- [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits)
## 8. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T09:57:49Z

**Why (for astronomers).** A candidate is only useful if an astronomer can audit how it was derived. The report embeds the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes) alongside the findings and caveats.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/kepler_exoplanets.md; results.json holds all numeric outputs.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/lightcurve_folded.png

**Result.**

- **verdict:** recovered_known_planet
- **period_days:** 2.2046
- **depth_ppm:** 5947.47
- **n_evidence:** 6

**Interpretation.** The run is complete: HAT-P-7 b is validated recovery of a known planet with P = 2.204604 d (-62 ppm vs archive), depth 5947.5 ppm (99.1% of archive) and 6 evidence items recorded.

**Caveats & limitations.**

- The report is only as reliable as the archive rows and FITS file it cites; every raw response is stored byte-for-byte with a SHA-256 hash so it can be re-verified.
- The verdict is a recovery of a known planet, not a discovery claim.

**Evidence & links.**

- [EV-KEPLER-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
- [EV-KEPLER-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json)
- [EV-KEPLER-0003](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json)
- [EV-KEPLER-0004](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json)
- [EV-KEPLER-0005](https://mast.stsci.edu/api/v0/invoke)
- [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T09:57:49Z · Steps: 8

### Summary

Recovered HAT-P-7 b (Kepler-2 b, KIC 10666592, Kepler Q2) at P = 2.204604 d (archive 2.204740 d; difference -62 ppm), depth 5947.5 ppm vs archive 6000.0 ppm, Rp = 16.82 R_earth vs 16.92559 R_earth, epoch -0.02 h, odd-even 2.55 sigma, secondary 50.3 ppm (24.6 sigma, 0.8% of primary). Verdict: recovered_known_planet.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/lightcurve_folded.png`

### Suggested next steps

- Point the pipeline at unlabelled Kepler long-cadence KIC targets and rank candidates by BLS SNR after vetting.
- Combine multiple Kepler quarters (Q2-Q17) for a precise ephemeris and a cleaner odd-even test, and relax the strict SAP_QUALITY==0 cut with a documented flag policy.
- Add a limb-darkened transit model fit and centroid-offset check for stronger false-positive rejection and a direct occultation measurement.
