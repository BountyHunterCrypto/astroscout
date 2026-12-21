# AstroScout master candidate ledger

*Generated (UTC): 2026-12-21T20:13:30Z* · 13 project(s) with results · 0 project(s) without results yet

This ledger is assembled automatically by `projects/crossmatch_hub` from the **latest** `runs/<project>/<run_id>/results.json` of every other AstroScout project. Values are copied from each project's own results file; verdict labels are project-specific and are **not** endorsements or discovery claims. `crossmatch_hub`'s own runs are excluded. Run directories are ordered by name (UTC timestamps), so the latest run per project wins.

## Summary table

| Project | Latest run (UTC) | Verdict | Object(s) / candidate(s) | Key metrics | Evidence items | Run links |
| --- | --- | --- | --- | --- | --- | --- |
| `alert_dossier` | 20261221T190830Z | alert_dossier_built | — | snr=7.184; ruwe=0.9807; parallax_mas=1.088; radius=15 | 7 | [report](../../../runs/alert_dossier/20261221T190830Z/report.md) · [evidence](../../../runs/alert_dossier/20261221T190830Z/evidence.md) · [log](../../../runs/alert_dossier/20261221T190830Z/log.md) |
| `desi_spectra` | 20261221T100714Z | no_known_exoplanet_host_in_tile (exoplanet_hosts.verdict); consistent (targets.qso.verdict) | qso, galaxy, star | chi2=3.118e+04; redshift=2.252 | 21 | [report](../../../runs/desi_spectra/20261221T100714Z/report.md) · [evidence](../../../runs/desi_spectra/20261221T100714Z/evidence.md) · [log](../../../runs/desi_spectra/20261221T100714Z/log.md) |
| `gaia_astrometry` | 20261221T100743Z | n/a | 51 Peg, 55 Cnc, HD 142, HD 162020, HD 189733, HD 206893, HD 209458, HD 39091 | residuals=0.3487; n_flagged=7; n_hosts=16 | 22 | [report](../../../runs/gaia_astrometry/20261221T100743Z/report.md) · [evidence](../../../runs/gaia_astrometry/20261221T100743Z/evidence.md) · [log](../../../runs/gaia_astrometry/20261221T100743Z/log.md) |
| `hipparcos_astrometry` | 20261221T100903Z | screening_of_known_hosts_acceleration_candidates_no_new_discoveries | gam Cep, tau Boo, HD 206893, HD 39091, eps Eri, HR 8799, bet Pic, ups And | n_flagged=8; n_hosts=15 | 22 | [report](../../../runs/hipparcos_astrometry/20261221T100903Z/report.md) · [evidence](../../../runs/hipparcos_astrometry/20261221T100903Z/evidence.md) · [log](../../../runs/hipparcos_astrometry/20261221T100903Z/log.md) |
| `host_catalog` | 20261221T195353Z | host_catalog_built_with_negative_evidence | pi Men c, HD 39091, HR 858 b, HR 858, HD 50554 d, HD 50554, HD 73344 b, HD 73344 | n_flagged=0; n_hosts=10 | 44 | [report](../../../runs/host_catalog/20261221T195353Z/report.md) · [evidence](../../../runs/host_catalog/20261221T195353Z/evidence.md) · [log](../../../runs/host_catalog/20261221T195353Z/log.md) |
| `injection_recovery` | 20261221T190251Z | n/a | pi Men c, HD 39091 | period=6.268; depth=269.4; snr=62.09; duration=0.12; radius=2.107 | 8 | [report](../../../runs/injection_recovery/20261221T190251Z/report.md) · [evidence](../../../runs/injection_recovery/20261221T190251Z/evidence.md) · [log](../../../runs/injection_recovery/20261221T190251Z/log.md) |
| `jwst_followup` | 20261221T095750Z | co2_band_detected_characterisation_of_known_planet | WASP-39 b, WASP-39 | period=4.055; depth=2.343; duration=2.803; radius=14.34 | 24 | [report](../../../runs/jwst_followup/20261221T095750Z/report.md) · [evidence](../../../runs/jwst_followup/20261221T095750Z/evidence.md) · [log](../../../runs/jwst_followup/20261221T095750Z/log.md) |
| `kepler_exoplanets` | 20261221T095732Z | recovered_known_planet | Kepler-2 b, HAT-P-7 b, HAT-P-7 | period=2.205; depth=5903; snr=2729; residuals=1529; duration=0.15; radius=16.93 | 6 | [report](../../../runs/kepler_exoplanets/20261221T095732Z/report.md) · [evidence](../../../runs/kepler_exoplanets/20261221T095732Z/evidence.md) · [log](../../../runs/kepler_exoplanets/20261221T095732Z/log.md) |
| `legacysurvey_asteroids` | 20261221T095826Z | host_identified_in_dr10_saturated_photometry_approximate_dilution_neg… (wasp39.verdict); non_detection_expected_no_cont… | — | period=4.055; depth=2.343; ruwe=1.059; redshift=21; parallax_mas=4.643; duration=2.803; radius=14.34 | 36 | [report](../../../runs/legacysurvey_asteroids/20261221T095826Z/report.md) · [evidence](../../../runs/legacysurvey_asteroids/20261221T095826Z/evidence.md) · [log](../../../runs/legacysurvey_asteroids/20261221T095826Z/log.md) |
| `literature_prior` | 20261221T190315Z | literature_prior_check_completed | WASP-39 b, pi Men c, (433) Eros | — | 17 | [report](../../../runs/literature_prior/20261221T190315Z/report.md) · [evidence](../../../runs/literature_prior/20261221T190315Z/evidence.md) · [log](../../../runs/literature_prior/20261221T190315Z/log.md) |
| `rubin_asteroids` | 20261221T095757Z | verified_known_solar_system_objects | 2006 KC102, 2003 BU55, 2010 LD94, 2001 ON57, 2001 TB192 | residuals=0.2694; n_targets=5; n_detections=437 | 32 | [report](../../../runs/rubin_asteroids/20261221T095757Z/report.md) · [evidence](../../../runs/rubin_asteroids/20261221T095757Z/evidence.md) · [log](../../../runs/rubin_asteroids/20261221T095757Z/log.md) |
| `tess_exoplanets` | 20261221T095710Z | recovered_known_planet | pi Men c, HD 39091 | period=6.268; depth=270.3; snr=62.22; duration=0.12; radius=2.107 | 4 | [report](../../../runs/tess_exoplanets/20261221T095710Z/report.md) · [evidence](../../../runs/tess_exoplanets/20261221T095710Z/evidence.md) · [log](../../../runs/tess_exoplanets/20261221T095710Z/log.md) |
| `time_audit` | 20261221T190935Z | time_standard_audit_completed | — | n_targets=4; n_detections=253 | 26 | [report](../../../runs/time_audit/20261221T190935Z/report.md) · [evidence](../../../runs/time_audit/20261221T190935Z/evidence.md) · [log](../../../runs/time_audit/20261221T190935Z/log.md) |

## Per-project details

### `alert_dossier` — latest run `20261221T190830Z`

- **Verdict:** `alert_dossier_built`
- **Object(s) / candidate(s):** —
- **Target record:** `{"ra": 137.3145254741, "dec": 1.2995094105, "frame": "ICRS", "radius_arcsec": 15.0, "ra_hms": "09h09m15.49s", "dec_dms": "+01d17m58.2s", "label": "RA 137.314525, Dec +1.299509 (ICRS)"}`
- **Evidence items:** 7
- **Run links:** [report](../../../runs/alert_dossier/20261221T190830Z/report.md) · [evidence](../../../runs/alert_dossier/20261221T190830Z/evidence.md) · [log](../../../runs/alert_dossier/20261221T190830Z/log.md) · [results](../../../runs/alert_dossier/20261221T190830Z/results.json)
- **Key metrics:** snr = 7.1842 (`alert.snr`); ruwe = 0.98067 (`services.gaia_archive.nearest.properties.ruwe`); parallax_mas = 1.0885 (`services.gaia_archive.nearest.properties.parallax`); radius = 15 (`target.radius_arcsec`)

### `desi_spectra` — latest run `20261221T100714Z`

- **Verdict:** `no_known_exoplanet_host_in_tile (exoplanet_hosts.verdict); consistent (targets.qso.verdict)`
- **Object(s) / candidate(s):** qso, galaxy, star
- **Target record:** `{"qso": {"role": "qso", "TARGETID": 39627805360656681, "row": 169, "fibermap": {"row": 169, "TARGETID": 39627805360656681, "TARGET_RA": 149.9451070506115, "TARGET_DEC": 0.8218520942100302, "OBJTYPE": "TGT", "COADD_FIBERSTATUS": 0, "COADD_N…`
- **Evidence items:** 21
- **Run links:** [report](../../../runs/desi_spectra/20261221T100714Z/report.md) · [evidence](../../../runs/desi_spectra/20261221T100714Z/evidence.md) · [log](../../../runs/desi_spectra/20261221T100714Z/log.md) · [results](../../../runs/desi_spectra/20261221T100714Z/results.json)
- **Key metrics:** chi2 = 31175 (`targets.qso.redrock.CHI2`); redshift = 2.2524 (`targets.qso.redrock.Z`)

### `gaia_astrometry` — latest run `20261221T100743Z`

- **Verdict:** `n/a`
- **Object(s) / candidate(s):** 51 Peg, 55 Cnc, HD 142, HD 162020, HD 189733, HD 206893, HD 209458, HD 39091
- **Evidence items:** 22
- **Run links:** [report](../../../runs/gaia_astrometry/20261221T100743Z/report.md) · [evidence](../../../runs/gaia_astrometry/20261221T100743Z/evidence.md) · [log](../../../runs/gaia_astrometry/20261221T100743Z/log.md) · [results](../../../runs/gaia_astrometry/20261221T100743Z/results.json)
- **Key metrics:** residuals = 0.34872 (`sso.residual_stats.rms_sep_arcsec`); n_flagged = 7 (`hosts.summary.n_ruwe_flagged`); n_hosts = 16 (`hosts.summary.n_hosts_requested`)

### `hipparcos_astrometry` — latest run `20261221T100903Z`

- **Verdict:** `screening_of_known_hosts_acceleration_candidates_no_new_discoveries`
- **Object(s) / candidate(s):** gam Cep, tau Boo, HD 206893, HD 39091, eps Eri, HR 8799, bet Pic, ups And
- **Evidence items:** 22
- **Run links:** [report](../../../runs/hipparcos_astrometry/20261221T100903Z/report.md) · [evidence](../../../runs/hipparcos_astrometry/20261221T100903Z/evidence.md) · [log](../../../runs/hipparcos_astrometry/20261221T100903Z/log.md) · [results](../../../runs/hipparcos_astrometry/20261221T100903Z/results.json)
- **Key metrics:** n_flagged = 8 (`counts.n_flagged`); n_hosts = 15 (`counts.n_hosts_sample`)

### `host_catalog` — latest run `20261221T195353Z`

- **Verdict:** `host_catalog_built_with_negative_evidence`
- **Title:** Cross-facility exoplanet-host dossier catalog and negative-evidence registry
- **Object(s) / candidate(s):** pi Men c, HD 39091, HR 858 b, HR 858, HD 50554 d, HD 50554, HD 73344 b, HD 73344
- **Evidence items:** 44
- **Run links:** [report](../../../runs/host_catalog/20261221T195353Z/report.md) · [evidence](../../../runs/host_catalog/20261221T195353Z/evidence.md) · [log](../../../runs/host_catalog/20261221T195353Z/log.md) · [results](../../../runs/host_catalog/20261221T195353Z/results.json)
- **Key metrics:** n_flagged = 0 (`summary_stats.n_ruwe_flagged`); n_hosts = 10 (`sample.n_hosts`)

### `injection_recovery` — latest run `20261221T190251Z`

- **Verdict:** `n/a`
- **Object(s) / candidate(s):** pi Men c, HD 39091
- **Target record:** `{"planet": "pi Men c", "host": "HD 39091", "tic": 261136679, "sector": 89}`
- **Evidence items:** 8
- **Run links:** [report](../../../runs/injection_recovery/20261221T190251Z/report.md) · [evidence](../../../runs/injection_recovery/20261221T190251Z/evidence.md) · [log](../../../runs/injection_recovery/20261221T190251Z/log.md) · [results](../../../runs/injection_recovery/20261221T190251Z/results.json)
- **Key metrics:** period = 6.2677 (`bls_baseline.period`); depth = 269.39 (`bls_baseline.depth_ppm`); snr = 62.091 (`bls_baseline.snr_depth`); duration = 0.12 (`bls_baseline.duration_days`); radius = 2.1073 (`archive.planet.pl_rade`)

### `jwst_followup` — latest run `20261221T095750Z`

- **Verdict:** `co2_band_detected_characterisation_of_known_planet`
- **Object(s) / candidate(s):** WASP-39 b, WASP-39
- **Target record:** `{"planet": "WASP-39 b", "host": "WASP-39", "programme": "JWST ERS 1366", "instrument": "NIRSpec PRISM", "zenodo_record": "6959427"}`
- **Evidence items:** 24
- **Run links:** [report](../../../runs/jwst_followup/20261221T095750Z/report.md) · [evidence](../../../runs/jwst_followup/20261221T095750Z/evidence.md) · [log](../../../runs/jwst_followup/20261221T095750Z/log.md) · [results](../../../runs/jwst_followup/20261221T095750Z/results.json)
- **Key metrics:** period = 4.0553 (`archive.planet.pl_orbper`); depth = 2.3435 (`archive.planet.pl_trandep`); duration = 2.8032 (`archive.planet.pl_trandur`); radius = 14.336 (`archive.planet.pl_rade`)

### `kepler_exoplanets` — latest run `20261221T095732Z`

- **Verdict:** `recovered_known_planet`
- **Object(s) / candidate(s):** Kepler-2 b, HAT-P-7 b, HAT-P-7
- **Target record:** `{"planet": "HAT-P-7 b", "host": "HAT-P-7", "kepler_name": "Kepler-2 b", "koi": "K00002.01", "kic": 10666592, "quarter": 2, "quarter_filename": "kplr010666592-2009259160929_llc.fits", "quarter_timestamp": "2009259160929"}`
- **Evidence items:** 6
- **Run links:** [report](../../../runs/kepler_exoplanets/20261221T095732Z/report.md) · [evidence](../../../runs/kepler_exoplanets/20261221T095732Z/evidence.md) · [log](../../../runs/kepler_exoplanets/20261221T095732Z/log.md) · [results](../../../runs/kepler_exoplanets/20261221T095732Z/results.json)
- **Key metrics:** period = 2.2046 (`bls.period`); depth = 5902.9 (`bls.depth_ppm`); snr = 2728.6 (`bls.snr_depth`); residuals = 1528.7 (`lightcurve.rms_ppm_per_cadence`); duration = 0.15 (`bls.duration_days`); radius = 16.926 (`archive.planet.pl_rade`)

| Check | Value | Verdict |
| --- | --- | --- |
| Period alias (P/2 vs P vs 2P) | depth SNR: P/2=1844, P=2729, 2P=1910 | P preferred (aliases have lower depth SNR) |
| Odd vs even transit depth (central 50% flat-bottom window) | odd=6619.0 +/- 4.2 ppm (n=35), even=6634.2 +/- 4.2 ppm (n=34); diff=-15.2 ppm (2.55 sigma) | consistent with a planet-like constant depth |
| Secondary eclipse at phase 0.5 | depth=50.3 +/- 2.0 ppm (24.56 sigma; 0.8% of primary depth) | shallow dip (0.8% of the primary depth, 24.56 sigma): not a stellar eclipsing binary (whi… |
| Transit depth vs archive | measured 5947.5 +/- 2.1 ppm (direct) / 5902.9 ppm (BLS box) vs archive 6000.0 ppm (ratio 0.991) | consistent |
| Period vs archive | measured 2.204604 d vs archive 2.204740 d (difference -62 ppm) | consistent |
| Mid-transit time vs archive ephemeris | measured BKJD 174.2742 vs predicted 218.3671 (cycle 44); difference -0.02 h | consistent with archive ephemeris |
| Planet radius from depth | Rp = 16.82 R_earth (direct depth) / 16.76 R_earth (BLS box depth) vs archive 16.93 R_earth | consistent within limb-darkening/box-depth approximations |

### `legacysurvey_asteroids` — latest run `20261221T095826Z`

- **Verdict:** `host_identified_in_dr10_saturated_photometry_approximate_dilution_neg… (wasp39.verdict); non_detection_expected_no_cont…`
- **Object(s) / candidate(s):** —
- **Evidence items:** 36
- **Run links:** [report](../../../runs/legacysurvey_asteroids/20261221T095826Z/report.md) · [evidence](../../../runs/legacysurvey_asteroids/20261221T095826Z/evidence.md) · [log](../../../runs/legacysurvey_asteroids/20261221T095826Z/log.md) · [results](../../../runs/legacysurvey_asteroids/20261221T095826Z/results.json)
- **Key metrics:** period = 4.0553 (`wasp39.nea.pl_orbper`); depth = 2.3435 (`wasp39.nea.pl_trandep`); ruwe = 1.0595 (`wasp39.gaia.ruwe`); redshift = 21 (`wasp39.cutout.n_detections_per_band.z`); parallax_mas = 4.6435 (`wasp39.gaia.parallax`); duration = 2.8032 (`wasp39.nea.pl_trandur`); radius = 14.336 (`wasp39.nea.pl_rade`)

### `literature_prior` — latest run `20261221T190315Z`

- **Verdict:** `literature_prior_check_completed`
- **Object(s) / candidate(s):** WASP-39 b, pi Men c, (433) Eros
- **Target record:** `[{"name": "WASP-39 b", "kind": "planet", "aliases": ["WASP-39 b", "WASP-39b"], "sources_status": {"arxiv": "ok", "openalex": "ok", "crossref": "ok"}, "counts": {"arxiv": 10, "openalex": 10, "crossref": 10, "unique_works": 25, "matched_titl…`
- **Evidence items:** 17
- **Run links:** [report](../../../runs/literature_prior/20261221T190315Z/report.md) · [evidence](../../../runs/literature_prior/20261221T190315Z/evidence.md) · [log](../../../runs/literature_prior/20261221T190315Z/log.md) · [results](../../../runs/literature_prior/20261221T190315Z/results.json)
- **Key metrics:** none of the selected numeric fields were found in `results.json`

### `rubin_asteroids` — latest run `20261221T095757Z`

- **Verdict:** `verified_known_solar_system_objects`
- **Object(s) / candidate(s):** 2006 KC102, 2003 BU55, 2010 LD94, 2001 ON57, 2001 TB192
- **Target record:** `[{"rank": 1, "sso_name": "2006 KC102", "sso_number": 470000, "status": "ok", "ssoft_table_row": {"sso_name": "2006 KC102", "sso_number": 470000, "last_jd": 2461357.5292146197, "H_r": 18.4552156588, "n_obs": 53, "min_phase": 21.2235202789, …`
- **Evidence items:** 32
- **Run links:** [report](../../../runs/rubin_asteroids/20261221T095757Z/report.md) · [evidence](../../../runs/rubin_asteroids/20261221T095757Z/evidence.md) · [log](../../../runs/rubin_asteroids/20261221T095757Z/log.md) · [results](../../../runs/rubin_asteroids/20261221T095757Z/results.json)
- **Key metrics:** residuals = 0.26937 (`aggregate.max_residual_arcsec_worst`); n_targets = 5 (`selection.criteria.n_targets`); n_detections = 437 (`aggregate.n_detections_total`)

### `tess_exoplanets` — latest run `20261221T095710Z`

- **Verdict:** `recovered_known_planet`
- **Object(s) / candidate(s):** pi Men c, HD 39091
- **Target record:** `{"planet": "pi Men c", "host": "HD 39091", "tic": 261136679, "toi": "144.01", "sector": 89}`
- **Evidence items:** 4
- **Run links:** [report](../../../runs/tess_exoplanets/20261221T095710Z/report.md) · [evidence](../../../runs/tess_exoplanets/20261221T095710Z/evidence.md) · [log](../../../runs/tess_exoplanets/20261221T095710Z/log.md) · [results](../../../runs/tess_exoplanets/20261221T095710Z/results.json)
- **Key metrics:** period = 6.2683 (`bls.period`); depth = 270.26 (`bls.depth_ppm`); snr = 62.22 (`bls.snr_depth`); duration = 0.12 (`bls.duration_days`); radius = 2.1073 (`archive.planet.pl_rade`)

| Check | Value | Verdict |
| --- | --- | --- |
| Period alias (P/2 vs P vs 2P) | depth SNR: P/2=47.8, P=62.2, 2P=49.4 | P preferred |
| Odd vs even transit depth | odd=259.4 +/- 6.8 ppm, even=278.5 +/- 5.5 ppm; diff=-19.1 ppm (2.18 sigma) | consistent with a planet-like constant depth |
| Secondary eclipse at phase 0.5 | depth=14.7 +/- 4.8 ppm (3.08 sigma; 5.4% of primary depth) | marginal shallow dip (5.4% of the primary depth, 3.08 sigma): not a stellar eclipsing bin… |
| Transit depth vs archive | measured 270.9 +/- 4.3 ppm vs archive 267.6 ppm (ratio 1.012) | consistent |
| Period vs archive | measured 6.268315 d vs archive 6.267823 d (difference 79 ppm) | consistent |
| Mid-transit time vs archive ephemeris | measured BTJD 3719.8117 vs predicted 3732.3481 (cycle 384); difference +0.01 h | consistent with archive ephemeris |
| Planet radius from depth | Rp = 2.14 R_earth (direct depth) / 2.13 R_earth (BLS box depth) vs archive 2.11 R_earth | consistent within limb-darkening/box-depth approximations |

### `time_audit` — latest run `20261221T190935Z`

- **Verdict:** `time_standard_audit_completed`
- **Object(s) / candidate(s):** —
- **Evidence items:** 26
- **Run links:** [report](../../../runs/time_audit/20261221T190935Z/report.md) · [evidence](../../../runs/time_audit/20261221T190935Z/evidence.md) · [log](../../../runs/time_audit/20261221T190935Z/log.md) · [results](../../../runs/time_audit/20261221T190935Z/results.json)
- **Key metrics:** n_targets = 4 (`rubin_fink.n_objects`); n_detections = 253 (`rubin_fink.n_detections_total`)

## How this ledger is built

- Scans `runs/*/*/results.json`, excludes `crossmatch_hub` and non-project directories (e.g. `smoke`), and keeps the lexicographically latest run directory per project.
- Extracts the verdict, object/candidate names, up to 10 selected numeric metrics (searched breadth-first through nested dicts), normalised `checks`, and the evidence count (`evidence_ids` length, else `evidence_count`, else `evidence.json`).
- Missing or differently named fields are simply omitted — the extractor is defensive so new projects can join the ledger without changing the hub.
- Each entry links to that project's `report.md`, `evidence.md`, `log.md` and `results.json` so the underlying evidence can be audited directly.
