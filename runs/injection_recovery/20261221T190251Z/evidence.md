# Evidence register — injection_recovery

Run directory: `runs/injection_recovery/20261221T190251Z` · 8 evidence items · generated 2026-12-21T19:03:12Z

Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.

## Summary table

| ID | Claim | Source / query link | Retrieved (UTC) | SHA-256 (short) |
| --- | --- | --- | --- | --- |
| EV-INJ-0001 | NASA Exoplanet Archive (pscomppars) lists pi Men c around HD 39091 as a confirmed transiting planet: P = 6.267823 d, tr… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T19:02:52Z | b92df1c67b9d |
| EV-INJ-0002 | MAST CAOM returns 50 TESS time-series products for TIC 261136679, of which 24 are SPOC 2-minute light curves; selected … | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0/invoke) | 2026-12-21T19:02:53Z | 45f100037f8f |
| EV-INJ-0003 | Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC 261136679, sector 89: 20745 cadences, TESSMAG=5.10540009, CROW… | [TESS Science Processing Operations Center (SPOC) light curves](https://stpubdata.s3.us-east-1.amazonaws.com/tess/publi… | 2026-12-21T19:02:54Z | a0689ac12981 |
| EV-INJ-0004 | [Planet present] Injection-recovery table for the TESS sector 89 light curve of TIC 261136679 as delivered: 90 syntheti… | [TESS Science Processing Operations Center (SPOC) light curves](https://archive.stsci.edu/missions-and-data/tess) | 2026-12-21T19:03:00Z | a366015e1b93 |
| EV-INJ-0005 | [Planet present] Completeness summary for the injection-recovery experiment on TIC 261136679 (sector 89): 50% completen… | [TESS Science Processing Operations Center (SPOC) light curves](https://archive.stsci.edu/missions-and-data/tess) | 2026-12-21T19:03:00Z | eb45fbf9bb69 |
| EV-INJ-0006 | [Planet removed] Injection-recovery table for the transit-masked TESS sector 89 light curve of TIC 261136679 (459 caden… | [TESS Science Processing Operations Center (SPOC) light curves](https://archive.stsci.edu/missions-and-data/tess) | 2026-12-21T19:03:08Z | ed29d6230067 |
| EV-INJ-0007 | [Planet removed] Completeness summary for the transit-masked TIC 261136679 (sector 89) light curve: 50% completeness at… | [TESS Science Processing Operations Center (SPOC) light curves](https://archive.stsci.edu/missions-and-data/tess) | 2026-12-21T19:03:08Z | 256b33637675 |
| EV-INJ-0008 | Period-dependence probe (planet present) for TIC 261136679 (sector 89): 27 injections at periods 3.000, 6.268, 10.000 d… | [TESS Science Processing Operations Center (SPOC) light curves](https://archive.stsci.edu/missions-and-data/tess) | 2026-12-21T19:03:10Z | a0b3f4161dcf |

## Full evidence records

### EV-INJ-0001 — NASA Exoplanet Archive (pscomppars) lists pi Men c around HD 39091 as a confirmed transiting planet: P = 6.267823 d, transit depth = 0.026759 % (= 267.59 ppm), duration = 2.969 h, Rp = 2.10728837 R_earth, stellar radius = 1.19 R_sun.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='pi Men c'"}`
- **Retrieved (UTC):** 2026-12-21T19:02:52Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0001_sync.bin` · 420 bytes · `unknown`
- **SHA-256:** `b92df1c67b9d2476b52b94ec38f80caa5027920453da3f3ff42b85994976e416`
- **Excerpt from the raw response:** `{"pl_name": "pi Men c", "hostname": "HD 39091", "ra": 84.2992798, "dec": -80.4646041, "pl_orbper": 6.267823, "pl_trandep": 0.026759, "pl_trandur": 2.969, "pl_rade": 2.10728837, "pl_ratror": 0.0171, "pl_tranmid": 2458325.5041, "sy_pnum": 3, "st_rad": 1.19, "st_teff": 5998.0, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)", "discoverymethod": "Transit", "sy_vmag": 5.65}`
- **Interpretation (why this is evidence):** This is the ground-truth row that defines the injection-recovery experiment: the archive period P0 sets the period of the injected transits and the local BLS search window, the archive transit duration sets the width of the injected box (and the transit-masking window), and the stellar radius converts injected depths into planet radii. The archive depth is the reference against which the recovered depth and the completeness curves are placed.
- **Caveats:** Archive parameters are literature composite values and can change as new analyses are published; the depth is reported in percent in pscomppars (0.026759 % = 267.59 ppm), not ppm.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>

### EV-INJ-0002 — MAST CAOM returns 50 TESS time-series products for TIC 261136679, of which 24 are SPOC 2-minute light curves; selected mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits (sector 89).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max", "filters": [{"paramName": "obs_collection", "values": ["TESS"]}, {"paramName": "target_name", "values": ["261136679"]}, {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:02:53Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0002_invoke.bin` · 16,820 bytes · `unknown`
- **SHA-256:** `45f100037f8fe75004d8db93818a9ae23bedf60f9e864db4c366d55f9ec5f9c2`
- **Excerpt from the raw response:** `[{"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60717.63625011574, "t_max": 60746.443794467596, "target_name": "261136679", "obs_id": "tess2025042113628-s0089-0000000261136679-0286-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2023153011303-s0066-0000000261136679-0260-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60097.173916099535, "t_max": 60125.92817840278, "target_name": "261136679", "obs_id": "tess2023153011303-s0066-0000000261136679-0260-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2019169103026-s0013-0000000261136679-0146-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 58653.42048966435, "t_max": 58681.85789472222, "target_name": "261136679", "obs_id": "tess2019169103026-s0013-0000000261136679-0146-s"}]`
- **Interpretation (why this is evidence):** The MAST CAOM query is the authoritative index of TESS products. Filtering to provenance_name='SPOC' and 2-minute cadence (*_lc.fits, t_exptime=120 s) selects the official pipeline light curve. Choosing the sector with the longest baseline maximises the number of transits covered, which improves period recovery and gives the injection-recovery experiment the deepest and most representative noise realisation available.
- **Caveats:** A single TESS sector spans ~27-29 days and covers only ~4-5 transits of pi Men c, so the completeness curves are calibrated for this one sector's baseline and noise; other sectors may have different systematics and scattered-light behaviour.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20261136679>

### EV-INJ-0003 — Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC 261136679, sector 89: 20745 cadences, TESSMAG=5.10540009, CROWDSAP=0.99960339, TIMEDEL=0.0013888888888889 d.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Request URL (before redirects):** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Exact query / download URL:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Query parameters:** `{"dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits"}`
- **Retrieved (UTC):** 2026-12-21T19:02:54Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0003_tess2025042113628-s0089-0000000261136679-0286-s_lc.fits` · 2,105,280 bytes · `unknown`
- **SHA-256:** `a0689ac12981247a4a33f98fc791fbdd0e599f6acda9277a841bb3a4d06ab08e`
- **Excerpt from the raw response:** `{"TICID": 261136679, "SECTOR": 89, "CAMERA": 4, "CCD": 4, "TESSMAG": 5.10540009, "TEFF": 5992.10009766, "RADIUS": 1.14889002, "RA_OBJ": 84.3043197360584, "DEC_OBJ": -80.4691197969941, "CROWDSAP": 0.99960339, "FLFRCSAP": 0.9798857, "TIMEDEL": 0.0013888888888889, "TSTART": 3718.137050854029, "TSTOP": 3746.944595207644, "EXPOSURE": 22.815575311396, "OBJECT": "TIC 261136679", "ORIGIN": "NASA/Ames", "CREATOR": "101255 LightCurveExporterPipelineModule", "PROCVER": "spoc-5.0.116-20250307", "DATA_REL": 123}`
- **Interpretation (why this is evidence):** This FITS file is the observational substrate of the whole experiment: TIME (BTJD), PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s) and QUALITY flags. Synthetic transits are added to a copy of the cleaned PDCSAP flux (with the real planet present, and with its transits masked for the planet-removed calibration), so the measured completeness reflects this exact photometric noise and sampling. CROWDSAP near 1 means the aperture is dominated by the target, so the PDCSAP depth is not strongly diluted by blends.
- **Caveats:** PDCSAP_FLUX is already corrected for crowding and instrumental systematics by the SPOC pipeline; injection-recovery on PDCSAP therefore calibrates the search on the delivered product, not on raw aperture photometry. Correlated noise already present in the light curve is retained in every injection, but no extra correlated noise is added by the injection itself.
- **Links:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits> · <https://www.stsci.edu/tess> · <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>

### EV-INJ-0004 — [Planet present] Injection-recovery table for the TESS sector 89 light curve of TIC 261136679 as delivered: 90 synthetic box transits (9 depths x 10 random epochs, seed 42) at P = 6.267823 d, duration = 0.123708 d, injected alongside the real pi Men c transits; recovered by the identical local BLS search; 50% completeness at 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm); 90% completeness at 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm).

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_present", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d", "durations_days": [0.08, 0.1, 0.12, 0.15, 0.18], "frequency_factor": 1.0, "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25"}`
- **Retrieved (UTC):** 2026-12-21T19:03:00Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0004_injection_recovery_table.csv` · 7,642 bytes · `unknown`
- **SHA-256:** `a366015e1b93f52f9d19616fb5f599e1b7cf4d70f00a79d21d5929cc016ceb3e`
- **Excerpt from the raw response:** `depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered
50.0,4.851019522128183,6.267721575421127,268.4955559699518,61.88356514136322,False
50.0,2.750812378882028,6.267721575421127,268.3673416162058,61.854013958352255,False
50.0,5.381539790172721,6.267721575421127,268.49548865731543,61.88354962696894,False`
- **Interpretation (why this is evidence):** This table is the per-injection evidence for the PLANET-PRESENT calibration: one row per injection with the injected depth, the random mid-transit epoch t0 (days relative to the first clean cadence), the BLS-recovered period P_rec, the BLS box depth, the BLS depth SNR and the recovery flag. The real pi Men c signal remains in the light curve, so the table measures detectability of an additional transit train at P0 alongside the known planet. Completeness at each depth is the fraction of rows with recovered=True, so any reader can recompute the completeness curve, the binomial errors and the interpolated 50%/90% thresholds from the raw CSV bytes, which are stored verbatim and hashed.
- **Caveats:** The real pi Men c transits (267.6 ppm) are present in every injection. At injected depths well below 270 ppm the BLS search therefore usually locks onto the real planet (recovered depth near 268 ppm) rather than the injection, which the depth criterion counts as not recovered; this is visible in the mean recovered depth column. The table is deterministic for the fixed seed 42 and n_injections, but a different seed would give different random epochs and slightly different binomial counts.
- **Links:** 

### EV-INJ-0005 — [Planet present] Completeness summary for the injection-recovery experiment on TIC 261136679 (sector 89): 50% completeness at 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm); 90% completeness at 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm); the real 270 ppm bin is recovered in 10/10 injections.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_present", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "stellar_radius_rsun": 1.19, "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d"}`
- **Retrieved (UTC):** 2026-12-21T19:03:00Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0005_injection_completeness_summary.json` · 5,157 bytes · `unknown`
- **SHA-256:** `eb45fbf9bb69bf9812c986df7d9833ed85cf0cff3367505bc436a7d83451d49a`
- **Excerpt from the raw response:** `{
  "curve": "planet_present",
  "period_days": 6.267823,
  "duration_days": 0.12370833333333332,
  "stellar_radius_rsun": 1.19,
  "seed": 42,
  "n_injections": 10,
  "depths_ppm": [
    50.0,
    75.0,
    100.0,
    150.0,
    200.0,
    270.0,
    350.0,
    450.0,
    600.0
  ],
  "period_grid_days": [
    5.5,
    7.0
  ],
  "n_periods_searched": 405,
  "durations_days": [
    0.08,
    0.1,
    0.12,
    0.15,
    0.18
  ],
  "frequency_factor": 1.0,
  "recovery_criterion": {
    "period_tol_relative": 0.01,
    "depth_tol_relative": 0.25,
    "definition": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25"
  },
  "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
  "completeness_table": [
    {
      "depth_inj_ppm": 50.0,
      "n": 10,
      "n_recovered": 0,
      "completeness": 0.0,
      "completeness_err": 0.0,
      "mean_depth_rec_ppm": 268.436966428648,
      "median_depth_rec_ppm": 268.4930790080892,
      "mean_snr": 61.870061269082065,
      "rp_over_rs": 0.007071067811865475,
      "rp_rearth": 0.9178277132499758
    },
    {
      "depth_inj_ppm": 75.0,
      "n": 10,
      "n_recovered": 0,
      "comp`
- **Interpretation (why this is evidence):** The summary JSON condenses the planet-present per-injection table into the completeness curve (n, recovered, completeness, binomial error, mean recovered depth and SNR, planet radius per depth), the interpolated 50% and 90% completeness thresholds with their radius conversions, and the position of the real planet on the curve. It is the machine-readable companion to the CSV table and is embedded verbatim in the run directory.
- **Caveats:** Binomial errors sqrt(p(1-p)/n) are 0 at p=0 or p=1 by construction; with n=10 the 95% confidence interval is not zero there (rule of three: 0/10 is consistent with up to ~30% true completeness and 10/10 with a true completeness as low as ~70%). Linear interpolation between depth grid points does not add uncertainty from the coarse grid spacing.
- **Links:** 

### EV-INJ-0006 — [Planet removed] Injection-recovery table for the transit-masked TESS sector 89 light curve of TIC 261136679 (459 cadences, 2.27%, masked within +/-0.063938 d of the baseline BLS mid-transit times): 90 synthetic box transits (9 depths x 10 random epochs, seed 42) at P = 6.267823 d, duration = 0.123708 d; recovered by the identical local BLS search; 50% completeness at 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm); 90% completeness at 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm).

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_removed", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "mask_rule": "remove cadences with |phase x period| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times", "mask_period_days": 6.267721575421127, "mask_t0_days": 1.6760000000000002, "mask_margin_factor": 1.5, "mask_half_window_days": 0.06393754301179311, "n_masked": 459, "n_after": 19791, "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d", "durations_days": [0.08, 0.1, 0.12, 0.15, 0.18], "frequency_factor": 1.0, "recovery_criterion": "|P_rec - P_i…`
- **Retrieved (UTC):** 2026-12-21T19:03:08Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0006_injection_recovery_table_planet_removed.csv` · 7,659 bytes · `unknown`
- **SHA-256:** `ed29d6230067f896cd1154488ff95f01def60f851797a19af4ca89155a85ffd3`
- **Excerpt from the raw response:** `depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered
50.0,4.851019522128183,6.718345660026946,104.2896666795853,26.664822652800307,False
50.0,2.750812378882028,6.718345660026946,104.1577159215282,26.63108543151543,False
50.0,5.381539790172721,6.735797077648158,109.18907937969823,27.89193837840135,False`
- **Interpretation (why this is evidence):** This table is the per-injection evidence for the PLANET-REMOVED (planet-free sensitivity) calibration: one row per injection into the transit-masked light curve with the injected depth, the random mid-transit epoch t0 (days relative to the first clean cadence; identical to the planet-present epochs for the same seed), the BLS-recovered period P_rec, the BLS box depth, the BLS depth SNR and the recovery flag. Because the real pi Men c transits have been cut out and no injection lands in a masked gap, the recovered depth reflects the injected transit alone, so this table gives the intrinsic sensitivity of the search in this light curve.
- **Caveats:** The mask removes 2.27% of the cadences, slightly reducing the effective baseline coverage and SNR. The planet-removed light curve still contains the sector's correlated noise and systematics: at injected depths of 50-100 ppm the BLS search locks onto a residual ~100 ppm feature at P ~ 6.72 d (the strongest peak of the masked light curve) rather than the injection, so those depths are counted as not recovered. The table is deterministic for the fixed seed 42 and n_injections.
- **Links:** 

### EV-INJ-0007 — [Planet removed] Completeness summary for the transit-masked TIC 261136679 (sector 89) light curve: 50% completeness at 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm); 90% completeness at 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm); real planet depth bin recovered in 10/10 injections.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_removed", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "stellar_radius_rsun": 1.19, "mask_rule": "remove cadences with |phase x period| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times", "n_masked": 459, "n_after": 19791, "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d"}`
- **Retrieved (UTC):** 2026-12-21T19:03:08Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0007_injection_completeness_summary_planet_removed.json` · 5,993 bytes · `unknown`
- **SHA-256:** `256b3363767563c67b4020069f5820915840d6dc3b906433ef09b36a8600099a`
- **Excerpt from the raw response:** `{
  "curve": "planet_removed",
  "period_days": 6.267823,
  "duration_days": 0.12370833333333332,
  "stellar_radius_rsun": 1.19,
  "seed": 42,
  "n_injections": 10,
  "depths_ppm": [
    50.0,
    75.0,
    100.0,
    150.0,
    200.0,
    270.0,
    350.0,
    450.0,
    600.0
  ],
  "period_grid_days": [
    5.5,
    7.0
  ],
  "n_periods_searched": 405,
  "durations_days": [
    0.08,
    0.1,
    0.12,
    0.15,
    0.18
  ],
  "frequency_factor": 1.0,
  "recovery_criterion": {
    "period_tol_relative": 0.01,
    "depth_tol_relative": 0.25,
    "definition": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25"
  },
  "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
  "mask": {
    "rule": "remove cadences with |phase x period| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times",
    "period_days": 6.267721575421127,
    "t0_days": 1.6760000000000002,
    "duration_days": 0.12370833333333332,
    "cadence_days": 0.0013889175634176354,
    "margin_factor": 1.5,
    "margin_days": 0.002083376345126453,
    "half_window_days": 0.06393754301179311,
    "window_days": 0.12787508602358622,
   `
- **Interpretation (why this is evidence):** The planet-removed summary JSON condenses the masked-light-curve per-injection table into the planet-free completeness curve (n, recovered, completeness, binomial error, mean recovered depth and SNR, planet radius per depth), the interpolated 50% and 90% completeness thresholds with their radius conversions, the exact transit-masking rule and mask statistics, and the position of the real pi Men c depth on this curve for reference. It is the machine-readable companion to the planet-removed CSV table.
- **Caveats:** Binomial errors sqrt(p(1-p)/n) are 0 at p=0 or p=1 by construction; with n=10 the 95% confidence interval is not zero there (rule of three). Linear interpolation between depth grid points does not add uncertainty from the coarse grid spacing. The planet-removed curve calibrates this sector's masked light curve, not an idealised planet-free star.
- **Links:** 

### EV-INJ-0008 — Period-dependence probe (planet present) for TIC 261136679 (sector 89): 27 injections at periods 3.000, 6.268, 10.000 d x depths 150, 300, 450 ppm x 3 injections (seed 42): P=3.000 d, 150 ppm: 1/3; P=3.000 d, 300 ppm: 3/3; P=3.000 d, 450 ppm: 3/3; P=6.268 d, 150 ppm: 0/3; P=6.268 d, 300 ppm: 3/3; P=6.268 d, 450 ppm: 3/3; P=10.000 d, 150 ppm: 0/3; P=10.000 d, 300 ppm: 2/3; P=10.000 d, 450 ppm: 3/3.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_present", "seed": 42, "n_injections": 3, "probe_periods_days": [3.0, 6.267823, 10.0], "depths_ppm": [150, 300, 450], "duration_days": 0.12370833333333332, "half_width_frac": 0.1, "durations_days": [0.08, 0.1, 0.12, 0.15, 0.18], "bls": "astropy BoxLeastSquares likelihood objective, local period grid P*(1 +/- 0.10)", "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25"}`
- **Retrieved (UTC):** 2026-12-21T19:03:10Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0008_injection_period_probe_table.csv` · 2,512 bytes · `unknown`
- **SHA-256:** `a0b3f4161dcf5868fac3bee499ac957b7325fc127c4a1c6ec5f4a4a031b70289`
- **Excerpt from the raw response:** `period_inj_days,depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered
3.0,150.0,2.32186814566789,3.134004685682737,165.73077050157323,50.89905324511229,False
3.0,150.0,1.3166353192561568,2.9989902087713016,150.80536679293544,48.69689947765796,True
3.0,150.0,2.5757937597341476,3.134004685682737,165.73460327227616,50.90023036146488,False`
- **Interpretation (why this is evidence):** This small side experiment checks whether completeness at fixed depth depends on orbital period within the same sector, using the planet-present light curve. Each trial period uses its own local BLS grid P*(1 +/- 10%) and the same injected duration, depths and recovery criterion as the main experiment. Fewer transits fit in the sector at longer periods and the real planet's P/2 harmonic at 3.134 d lies inside the P = 3.0 d search window, so differences across periods probe both geometric (number of transits) and alias effects.
- **Caveats:** Only 3 injections per (period, depth) cell: completeness is quantised in steps of 1/3 (33 percentage points) and is a qualitative probe, not a calibrated completeness function. The probe was run on the planet-present light curve only; the main curves are calibrated at P0 = 6.268 d only.
- **Links:**
