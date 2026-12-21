# Evidence register — tess_exoplanets

Run directory: `runs/tess_exoplanets/20261221T095710Z` · 4 evidence items · generated 2026-12-21T18:36:07Z

Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.

## Summary table

| ID | Claim | Source / query link | Retrieved (UTC) | SHA-256 (short) |
| --- | --- | --- | --- | --- |
| EV-TESS-0001 | NASA Exoplanet Archive (pscomppars) lists pi Men c around HD 39091 as a confirmed transiting planet: P = 6.267823 d, tr… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T09:57:11Z | b92df1c67b9d |
| EV-TESS-0002 | NASA Exoplanet Archive TESS TOI table lists TOI 144.01 (TIC 261136679) as disposition 'CP' with P = 6.2678139 d and dep… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2… | 2026-12-21T09:57:12Z | da7f8df3be5e |
| EV-TESS-0003 | MAST CAOM returns 50 TESS time-series products for TIC 261136679, of which 24 are SPOC 2-minute light curves; selected … | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0/invoke) | 2026-12-21T09:57:15Z | 45f100037f8f |
| EV-TESS-0004 | Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC 261136679, sector 89: 20745 cadences, TESSMAG=5.10540009, CROW… | [TESS Science Processing Operations Center (SPOC) light curves](https://stpubdata.s3.us-east-1.amazonaws.com/tess/publi… | 2026-12-21T09:57:16Z | a0689ac12981 |

## Full evidence records

### EV-TESS-0001 — NASA Exoplanet Archive (pscomppars) lists pi Men c around HD 39091 as a confirmed transiting planet: P = 6.267823 d, transit depth = 0.026759 %, duration = 2.969 h, Rp = 2.10728837 R_earth, discovered by Transiting Exoplanet Survey Satellite (TESS).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='pi Men c'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:11Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0001_sync.bin` · 420 bytes · `unknown`
- **SHA-256:** `b92df1c67b9d2476b52b94ec38f80caa5027920453da3f3ff42b85994976e416`
- **Excerpt from the raw response:** `{"pl_name": "pi Men c", "hostname": "HD 39091", "ra": 84.2992798, "dec": -80.4646041, "pl_orbper": 6.267823, "pl_trandep": 0.026759, "pl_trandur": 2.969, "pl_rade": 2.10728837, "pl_ratror": 0.0171, "pl_tranmid": 2458325.5041, "sy_pnum": 3, "st_rad": 1.19, "st_teff": 5998.0, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)", "discoverymethod": "Transit", "sy_vmag": 5.65}`
- **Interpretation (why this is evidence):** This is the reference ('ground truth') row for a known planet. It supplies the host coordinates, the expected period/depth/duration and the stellar radius needed to convert the measured depth into a planet radius. pscomppars holds one composite row per planet, avoiding the multiple publication rows in ps.
- **Caveats:** Archive parameters are composite values from the literature; different papers can disagree at the few-percent level.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>

### EV-TESS-0002 — NASA Exoplanet Archive TESS TOI table lists TOI 144.01 (TIC 261136679) as disposition 'CP' with P = 6.2678139 d and depth = 321.0 ppm.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json>
- **Query parameters:** `{"table": "toi", "ADQL": "select toi,tid,tfopwg_disp,ra,dec,pl_orbper,pl_tranmid,pl_trandurh,pl_trandep,pl_rade,st_tmag from toi where toi='144.01'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:12Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0002_sync.bin` · 251 bytes · `unknown`
- **SHA-256:** `da7f8df3be5e3bcd5116dbe4b2e76ccdeaf4f0529e4336bde8091e1e472b2b7a`
- **Excerpt from the raw response:** `{"toi": "144.01", "tid": 261136679, "tfopwg_disp": "CP", "ra": 84.29928, "dec": -80.464604, "pl_orbper": 6.2678139, "pl_tranmid": 2460901.578202, "pl_trandurh": 2.789, "pl_trandep": 321.0, "pl_rade": 1.99779, "st_tmag": 5.1054}`
- **Interpretation (why this is evidence):** The TOI table is the TESS follow-up community's working list of candidates and confirmed planets; disposition 'CP' means confirmed planet. It is an independent TESS-specific cross-match of the same object.
- **Caveats:** TOI dispositions and parameters are updated over time; the depth is given in ppm here, unlike pscomppars which uses percent.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json>

### EV-TESS-0003 — MAST CAOM returns 50 TESS time-series products for TIC 261136679, of which 24 are SPOC 2-minute light curves; selected mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits (sector 89).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max", "filters": [{"paramName": "obs_collection", "values": ["TESS"]}, {"paramName": "target_name", "values": ["261136679"]}, {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}`
- **Retrieved (UTC):** 2026-12-21T09:57:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0003_invoke.bin` · 16,820 bytes · `unknown`
- **SHA-256:** `45f100037f8fe75004d8db93818a9ae23bedf60f9e864db4c366d55f9ec5f9c2`
- **Excerpt from the raw response:** `[{"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60717.63625011574, "t_max": 60746.443794467596, "target_name": "261136679", "obs_id": "tess2025042113628-s0089-0000000261136679-0286-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2023153011303-s0066-0000000261136679-0260-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60097.173916099535, "t_max": 60125.92817840278, "target_name": "261136679", "obs_id": "tess2023153011303-s0066-0000000261136679-0260-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2019169103026-s0013-0000000261136679-0146-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 58653.42048966435, "t_max": 58681.85789472222, "target_name": "261136679", "obs_id": "tess2019169103026-s0013-0000000261136679-0146-s"}]`
- **Interpretation (why this is evidence):** The MAST CAOM query is the authoritative index of TESS products. Filtering to provenance_name='SPOC' and 2-minute cadence (*_lc.fits, t_exptime=120 s) selects the official pipeline light curve rather than quick-look or full-frame-image products. Choosing the sector with the longest baseline maximises the number of transits covered, which improves the period recovery.
- **Caveats:** A single 27-day sector covers only ~4 transits of pi Men c; period aliases are therefore a real risk and are explicitly checked below. Products from the TESS Extended Mission and 20-second cadence are excluded here for homogeneity.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20261136679>

### EV-TESS-0004 — Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC 261136679, sector 89: 20745 cadences, TESSMAG=5.10540009, CROWDSAP=0.99960339, TIMEDEL=0.0013888888888889 d.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Request URL (before redirects):** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Exact query / download URL:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Query parameters:** `{"dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits"}`
- **Retrieved (UTC):** 2026-12-21T09:57:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0004_tess2025042113628-s0089-0000000261136679-0286-s_lc.fits` · 2,105,280 bytes · `unknown`
- **SHA-256:** `a0689ac12981247a4a33f98fc791fbdd0e599f6acda9277a841bb3a4d06ab08e`
- **Excerpt from the raw response:** `{"TICID": 261136679, "SECTOR": 89, "CAMERA": 4, "CCD": 4, "TESSMAG": 5.10540009, "TEFF": 5992.10009766, "RADIUS": 1.14889002, "RA_OBJ": 84.3043197360584, "DEC_OBJ": -80.4691197969941, "CROWDSAP": 0.99960339, "FLFRCSAP": 0.9798857, "TIMEDEL": 0.0013888888888889, "TSTART": 3718.137050854029, "TSTOP": 3746.944595207644, "EXPOSURE": 22.815575311396, "OBJECT": "TIC 261136679", "ORIGIN": "NASA/Ames", "CREATOR": "101255 LightCurveExporterPipelineModule", "PROCVER": "spoc-5.0.116-20250307", "DATA_REL": 123}`
- **Interpretation (why this is evidence):** This FITS file is the primary observational evidence for the transit search: TIME (BTJD), PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s), SAP_FLUX and QUALITY flags. CROWDSAP near 1 means the aperture is dominated by the target, so the transit depth is not strongly diluted by contaminating stars.
- **Caveats:** PDCSAP_FLUX is already corrected for crowding using CROWDSAP; the true astrophysical depth is the PDCSAP depth. The data are in electrons per second and must be normalised before searching.
- **Links:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits> · <https://www.stsci.edu/tess> · <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
