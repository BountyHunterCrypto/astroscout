# Evidence register — kepler_exoplanets

Run directory: `runs/kepler_exoplanets/20261221T095732Z` · 6 evidence items · generated 2026-12-21T18:36:07Z

Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.

## Summary table

| ID | Claim | Source / query link | Retrieved (UTC) | SHA-256 (short) |
| --- | --- | --- | --- | --- |
| EV-KEPLER-0001 | NASA Exoplanet Archive (pscomppars) lists HAT-P-7 b around HAT-P-7 as a confirmed transiting planet: P = 2.20474 d, tra… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T09:57:33Z | 2e41a237510a |
| EV-KEPLER-0002 | Kepler cumulative KOI table returns 0 row(s) for kepler_name='HAT-P-7 b': the HATNet discovery name is not the Kepler n… | [Kepler cumulative KOI table (Thompson et al. 2018, DR25)](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=sel… | 2026-12-21T09:57:35Z | 3fbbd4c6d761 |
| EV-KEPLER-0003 | Kepler cumulative KOI table cone search around HAT-P-7 b (RA 292.24719, Dec 47.96954, +/-0.02 deg) returns 1 row(s): K0… | [Kepler cumulative KOI table (Thompson et al. 2018, DR25)](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=sel… | 2026-12-21T09:57:36Z | 3e0d990ef4f4 |
| EV-KEPLER-0004 | KOI lookup of K00255.01 returns Kepler-505 b at 6.24 deg from HAT-P-7 b: a different star, rejected as a cross-match. | [Kepler cumulative KOI table (Thompson et al. 2018, DR25)](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=sel… | 2026-12-21T09:57:37Z | 47d6fb9fd74b |
| EV-KEPLER-0005 | MAST CAOM returns 2 Kepler time-series products for KIC 10666592 (kplr010666592): 1 long-cadence light-curve tar archiv… | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0/invoke) | 2026-12-21T09:57:37Z | fbc03cafc6eb |
| EV-KEPLER-0006 | Downloaded Kepler long-cadence PDCSAP light curve for KIC 10666592 from MAST: `kplr010666592-2009259160929_llc.fits` (h… | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2F… | 2026-12-21T09:57:38Z | 2a10ce0fa87e |

## Full evidence records

### EV-KEPLER-0001 — NASA Exoplanet Archive (pscomppars) lists HAT-P-7 b around HAT-P-7 as a confirmed transiting planet: P = 2.20474 d, transit depth = 0.6 % (= 6000 ppm), duration = 3.88216 h, Rp = 16.92559 R_earth, R* = 2.0 R_sun, discovered by HATNet.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='HAT-P-7 b'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:33Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0001_sync.bin` · 384 bytes · `unknown`
- **SHA-256:** `2e41a237510af5cf0e18d3850799ea31cf7cc9f6dbfcb9326d17e15a1eee7bf5`
- **Excerpt from the raw response:** `{"pl_name": "HAT-P-7 b", "hostname": "HAT-P-7", "ra": 292.24719, "dec": 47.9695429, "pl_orbper": 2.20474, "pl_trandep": 0.6, "pl_trandur": 3.88216, "pl_rade": 16.92559, "pl_ratror": 0.075408, "pl_tranmid": 2454954.358572, "sy_pnum": 1, "st_rad": 2.0, "st_teff": 6389.0, "disc_facility": "HATNet", "discoverymethod": "Transit", "sy_vmag": 10.481}`
- **Interpretation (why this is evidence):** This is the reference ('ground truth') row for a known planet. It supplies the sky coordinates used to cross-match the Kepler KOI table and find the star in MAST (KIC 10666592), the expected period, depth and duration used to validate the recovery, and the stellar radius needed to convert the measured depth into a planet radius. pscomppars holds one composite row per planet, avoiding the multiple publication rows in ps.
- **Caveats:** Archive parameters are composite values from the literature and can disagree with individual papers at the few-percent level. pl_trandep is in percent (0.6 % = 6000 ppm), unlike the KOI table where koi_depth is in ppm.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/HAT-P-7%20b>

### EV-KEPLER-0002 — Kepler cumulative KOI table returns 0 row(s) for kepler_name='HAT-P-7 b': the HATNet discovery name is not the Kepler name of record (the KOI table lists this planet as Kepler-2 b).

- **Source:** Kepler cumulative KOI table (Thompson et al. 2018, DR25) — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **Citations for this data/source:** [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9); [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json>
- **Query parameters:** `{"table": "CUMULATIVE", "ADQL": "select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from \"CUMULATIVE\" where kepler_name='HAT-P-7 b'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:35Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0002_sync.bin` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[] (0 rows returned)`
- **Interpretation (why this is evidence):** An empty result for a name-only query is a naming mismatch, not evidence against the planet: HAT-P-7 b was discovered by HATNet and entered the Kepler catalogues under the Kepler name Kepler-2 b / KOI-2.01. It is recorded as an honest negative cross-match before falling back to a positional (cone) query.
- **Caveats:** The KOI table's kepler_name column only contains Kepler-style names (e.g. 'Kepler-2 b'), never HATNet designations.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json>

### EV-KEPLER-0003 — Kepler cumulative KOI table cone search around HAT-P-7 b (RA 292.24719, Dec 47.96954, +/-0.02 deg) returns 1 row(s): K00002.01 / Kepler-2 b, disposition CONFIRMED, koi_period = 2.204735417 d, koi_depth = 6674.7 ppm, koi_duration = 3.88864 h, koi_model_snr = 5945.9, separation 0.23 arcsec.

- **Source:** Kepler cumulative KOI table (Thompson et al. 2018, DR25) — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **Citations for this data/source:** [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9); [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json>
- **Query parameters:** `{"table": "CUMULATIVE", "ADQL": "select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from \"CUMULATIVE\" where ra between 292.22719 and 292.26719 and dec between 47.94954 and 47.98954"}`
- **Retrieved (UTC):** 2026-12-21T09:57:36Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0003_sync.bin` · 256 bytes · `unknown`
- **SHA-256:** `3e0d990ef4f4503276cc99a4f9a9aac37b2a5022b02934bad8a737a4d3ac8c8a`
- **Excerpt from the raw response:** `{"kepoi_name": "K00002.01", "kepler_name": "Kepler-2 b", "koi_disposition": "CONFIRMED", "koi_period": 2.204735417, "koi_depth": 6674.7, "koi_duration": 3.88864, "koi_time0bk": 121.3585417, "koi_model_snr": 5945.9, "ra": 292.24728, "dec": 47.969521}`
- **Interpretation (why this is evidence):** This is the positive Kepler cross-match: the KOI table lists HAT-P-7 b under its Kepler name Kepler-2 b (K00002.01), disposition CONFIRMED. It is an independent Kepler-specific measurement of the same transit signal (DR25 pipeline): the KOI period, depth, duration and epoch are compared with our recovery below. koi_depth is in ppm, koi_duration in hours and koi_time0bk in BKJD.
- **Caveats:** The KOI depth (6674.7 ppm) is ~11% deeper than the pscomppars depth (6000 ppm): they come from different fits (limb-darkened transit model vs literature composite) and are both retained as reference values. koi_time0bk is one transit epoch in BKJD, not the epoch of our quarter.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/Kepler-2%20b>

### EV-KEPLER-0004 — KOI lookup of K00255.01 returns Kepler-505 b at 6.24 deg from HAT-P-7 b: a different star, rejected as a cross-match.

- **Source:** Kepler cumulative KOI table (Thompson et al. 2018, DR25) — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **Citations for this data/source:** [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9); [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json>
- **Query parameters:** `{"table": "CUMULATIVE", "ADQL": "select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from \"CUMULATIVE\" where kepoi_name='K00255.01'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:37Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0004_sync.bin` · 254 bytes · `unknown`
- **SHA-256:** `47d6fb9fd74bc9aee6231a69165be298eb09a990de55b46e16b8a7c08c48c2aa`
- **Excerpt from the raw response:** `[{"kepoi_name": "K00255.01", "kepler_name": "Kepler-505 b", "koi_disposition": "CONFIRMED", "koi_period": 27.52194772, "koi_depth": 2312.8, "koi_duration": 4.047, "koi_time0bk": 189.824523, "koi_model_snr": 106.5, "ra": 287.85812, "dec": 42.542629}]`
- **Interpretation (why this is evidence):** A candidate KOI identifier was checked against the target coordinates before use. The row returned is Kepler-505 b, whose position is several degrees away from HAT-P-7; accepting it on the identifier alone would attach the wrong planet's parameters to this star. Positional agreement is the deciding test, so this row is recorded and rejected.
- **Caveats:** This evidence item documents a rejected cross-match; it is not used in any comparison with the recovery.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json>

### EV-KEPLER-0005 — MAST CAOM returns 2 Kepler time-series products for KIC 10666592 (kplr010666592): 1 long-cadence light-curve tar archive (t_exptime = 1800 s), dataURL http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type", "filters": [{"paramName": "obs_collection", "values": ["Kepler"]}, {"paramName": "target_name", "values": ["kplr010666592"]}, {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}`
- **Retrieved (UTC):** 2026-12-21T09:57:37Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0005_invoke.bin` · 1,022 bytes · `unknown`
- **SHA-256:** `fbc03cafc6ebb2f3e890cca5d14a410a1c5ec26a5c90644d2037e42b8058ebba`
- **Excerpt from the raw response:** `[{"t_exptime": 1800, "obs_collection": "Kepler", "provenance_name": "Kepler", "dataURL": "http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar", "dataproduct_type": "timeseries", "target_name": "kplr010666592", "obs_id": "kplr010666592_lc_Q111111111111111111"}, {"t_exptime": 60, "obs_collection": "Kepler", "provenance_name": "Kepler", "dataURL": "http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_sc_Q113333333333333332.tar", "dataproduct_type": "timeseries", "target_name": "kplr010666592", "obs_id": "kplr010666592_sc_Q113333333333333332"}]`
- **Interpretation (why this is evidence):** The MAST CAOM query is the authoritative index of Kepler products for this target. The long-cadence tar (provenance Kepler, t_exptime = 1800 s) bundles the individual quarter light-curve FITS files; its dataURL fixes the archive directory (.../lightcurves/0106/010666592/) from which a single ~0.5 MB quarter FITS file can be fetched directly through the MAST Download API instead of downloading the multi-quarter tar.
- **Caveats:** The CAOM index lists the bundle tar, not the individual quarter FITS names; those follow the standard kplr010666592-<timestamp>_llc.fits pattern and are verified by downloading and parsing the FITS header. The short-cadence (60 s) tar is excluded because this analysis uses long-cadence photometry.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=KIC%2010666592>

### EV-KEPLER-0006 — Downloaded Kepler long-cadence PDCSAP light curve for KIC 10666592 from MAST: `kplr010666592-2009259160929_llc.fits` (header QUARTER = 2, 4354 cadences, KEPMAG = 9.71, RADIUS = 1.991 R_sun, CROWDSAP = 0.9979, TIMEDEL = 0.02043359821692 d).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Request URL (before redirects):** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits>
- **Query parameters:** `{"uri": "mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits", "filename": "kplr010666592-2009259160929_llc.fits"}`
- **Retrieved (UTC):** 2026-12-21T09:57:38Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0006_file.bin` · 466,560 bytes · `unknown`
- **SHA-256:** `2a10ce0fa87e8a757e6d66a740669bcf94a704eecf0646bbf898ad91b402fc08`
- **Excerpt from the raw response:** `{"KEPLERID": 10666592, "QUARTER": 2, "CHANNEL": 66, "MODULE": 19, "OUTPUT": 2, "TEFF": 6350, "LOGG": 4.021, "RADIUS": 1.991, "KEPMAG": 9.71, "RA_OBJ": 292.24728, "DEC_OBJ": 47.969519, "CROWDSAP": 0.9979, "FLFRCSAP": 0.993, "TIMEDEL": 0.02043359821692, "TSTART": 169.5095282, "TSTOP": 258.47764794, "EXPOSURE": 81.90715785, "OBJECT": "KIC 10666592", "OBSMODE": "long cadence", "DATA_REL": 25, "ORIGIN": "NASA/Ames", "PROCVER": "svn+ssh://murzim/repo/soc/tags/release/9.3.22 r60269"}`
- **Interpretation (why this is evidence):** This FITS file is the primary observational evidence for the transit search: TIME (BKJD = BJD - 2454833), PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s), SAP_FLUX and SAP_QUALITY flags, plus header keywords describing the target star (KEPLERID, QUARTER, CHANNEL, MODULE, OUTPUT, TEFF, LOGG, RADIUS, KEPMAG, RA_OBJ, DEC_OBJ, CROWDSAP, FLFRCSAP, TIMEDEL). CROWDSAP near 1 means the aperture is dominated by the target, so the transit depth is not strongly diluted by contaminating stars.
- **Caveats:** PDCSAP_FLUX is already corrected for crowding using CROWDSAP; the true astrophysical depth is the PDCSAP depth. The raw flux is in electrons per second (~1.04e6 e-/s for this Kp = 9.7 star) and must be normalised. Kepler long-cadence samples integrate 29.4 minutes, which smears ingress/egress and slightly dilutes short transits. Quarter 2 contains gaps and thruster/rolling-band quality flags, so the clean cadence count is roughly half the raw rows.
- **Links:** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits> · <https://archive.stsci.edu/missions-and-releases/missions/kepler> · <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits>
