# Crossmatch hub — object dossiers for WASP-39 b and (433) Eros, and the master candidate ledger

**Project:** `crossmatch_hub` · **Run:** `runs/crossmatch_hub/20261221T200334Z` · **Generated (UTC):** 2026-12-21T20:13:30Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

The hub built **2 object dossiers** and the **master candidate ledger** in one run, recording **17 evidence items** across 10 sources.

**1. WASP-39 b / WASP-39** (RA 217.3266477, Dec -3.4444994; 20 arcsec cone). NASA Exoplanet Archive: WASP-39 b (0.000"). Gaia DR3: 3643098875168270592 (0.009"). Hipparcos-2: empty. Legacy Survey DR10: 10995442468783549 (0.009"). Fink alerts: empty. MAST: 777 observations (HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5). DESI: not queried.

**2. (433) Eros** (Amor-class NEO; SBDB: 433 Eros). Horizons at 2026-12-01T00:00 UTC: 2026-Dec-01 00:00 (0.000"). MPC: 21,303 OBS80 observation lines. Fink SSO: empty. Field context at the Horizons position (20 arcsec cone): NASA Exoplanet Archive empty; Gaia DR3 4077169233930859008 (3.833"); Hipparcos-2 empty; Legacy Survey DR10 empty; Fink alerts empty; MAST 9 observations (PS1 5, HLSP 2, TESS 2).

**Master candidate ledger:** 13 project(s) with results (alert_dossier, desi_spectra, gaia_astrometry, hipparcos_astrometry, host_catalog, injection_recovery, jwst_followup, kepler_exoplanets, legacysurvey_asteroids, literature_prior, rubin_asteroids, tess_exoplanets, time_audit); 0 known project(s) without results yet (none). Written to `reports/candidate_ledger.md` and copied into this run directory.

All matches are positional cross-references with quoted separations; the hub makes no discovery claims.

## Findings at a glance

| Dossier | Object (kind) | Cone centre (ICRS) | Radius | Services ok / empty / failed / n.q. | Nearest counterparts (separation) |
| --- | --- | --- | --- | --- | --- |
| WASP-39 b | exoplanet_host | 14:29:18.40 -03:26:40.2 (217.326648, -3.444499 deg) | 20" | 4 / 2 / 0 / 1 | NASA Exoplanet Archive WASP-39 b (0.00"); Gaia DR3 3643098875168270592 (0.01"); Legacy Survey DR10 10995442468783549 (0… |
| 433 Eros | asteroid · epoch 2026-12-01T00:00 UTC | 18:25:30.51 -25:04:42.1 (276.377125, -25.078361 deg) | 20" | 5 / 5 / 0 / 1 | Gaia DR3 4077169233930859008 (3.83"); MAST 9 obs (PS1 5/HLSP 2/TESS 2); JPL Small-Body Database 433 Eros; JPL Horizons … |

## Dossier 1: WASP-39 b / WASP-39

- **Object:** WASP-39 b (host WASP-39)
- **Kind:** exoplanet_host · **Resolved by:** demo target coordinates (NASA Exoplanet Archive pscomppars values)
- **Cone centre (ICRS):** 14:29:18.40 -03:26:40.2 (217.326648, -3.444499 deg) · **radius:** 20 arcsec
- **Services:** 4 ok · 2 empty · 0 failed · 1 not queried (of 7)
- **Position note:** Cone centre is the host-star position reported by the NASA Exoplanet Archive (pscomppars).

| Service | Status | Matches / rows | Nearest match (RA, Dec deg) | Sep (arcsec) | Key properties | Link |
| --- | --- | --- | --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | 1 / 1 | WASP-39 b (217.326648, -3.444499) | 0.00 | hostname=WASP-39; pl_orbper=4.055; pl_trandep=2.343; pl_trandur=2.803; pl_rade=14.34 | [open](https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b) |
| Gaia DR3 (gaiadr3.gaia_source) | ok | 1 / 1 | 3643098875168270592 (217.326645, -3.444499) | 0.01 | parallax=4.643; parallax_error=0.01435; pmra=-19.04; pmdec=0.4373; ruwe=1.059 | [open](https://gea.esac.esa.int/archive/) |
| Hipparcos-2 (VizieR I/311/hip2) | empty | 0 / 0 | — | — |  | [open](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2) |
| Legacy Survey DR10 (Data Lab Tractor) | ok | 15 / 18 | 10995442468783549 (217.326645, -3.444499) | 0.01 | brickname=2174m035; objid=1469; type=PSF; mag_g=12.49; mag_r=12.01 | [open](https://www.legacysurvey.org/viewer?ra=217.3266451&dec=-3.4444993&layer=ls-dr10&zoom=15) |
| Fink/LSST alert conesearch | empty | 0 / 0 | — | — |  | [open](https://lsst.fink-portal.org/) |
| MAST observations (CAOM cone) | ok | 777 / 777 | hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc (217.326648, -3.444499) | 0.00 | collections: HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2 | [open](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) |
| DESI DR1 | not_queried | 0 / 0 | — | — | not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here | [open](https://data.desi.lbl.gov/public/dr1/) |

Evidence for this dossier: EV-HUB-0001, EV-HUB-0002, EV-HUB-0003, EV-HUB-0004, EV-HUB-0005, EV-HUB-0006 (full URLs, raw responses and SHA-256 hashes in the evidence register).

## Dossier 2: 433 Eros

- **Object:** 433 Eros · designation `433`
- **Kind:** asteroid · **Resolved by:** JPL SBDB + JPL Horizons position
- **Cone centre (ICRS):** 18:25:30.51 -25:04:42.1 (276.377125, -25.078361 deg) · **radius:** 20 arcsec
- **Position epoch:** 2026-12-01T00:00 UTC
- **Services:** 5 ok · 5 empty · 0 failed · 1 not queried (of 11)
- **Position note:** Cone centre is the JPL Horizons geocentric astrometric position at 2026-12-01T00:00 UTC (RA 18 25 30.51, Dec -25 04 42.1); the asteroid moves, so generic-archive matches are field context at that epoch, not identifications of the asteroid.

| Service | Status | Matches / rows | Nearest match (RA, Dec deg) | Sep (arcsec) | Key properties | Link |
| --- | --- | --- | --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | empty | 0 / 0 | — | — |  | [open](https://exoplanetarchive.ipac.caltech.edu/) |
| Gaia DR3 (gaiadr3.gaia_source) | ok | 10 / 10 | 4077169233930859008 (276.377504, -25.077353) | 3.83 | parallax=0.2728; parallax_error=0.6371; pmra=4.03; pmdec=-4.008; ruwe=0.9391 | [open](https://gea.esac.esa.int/archive/) |
| Hipparcos-2 (VizieR I/311/hip2) | empty | 0 / 0 | — | — |  | [open](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2) |
| Legacy Survey DR10 (Data Lab Tractor) | empty | 0 / 0 | — | — |  | [open](https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15) |
| Fink/LSST alert conesearch | empty | 0 / 0 | — | — |  | [open](https://lsst.fink-portal.org/) |
| MAST observations (CAOM cone) | ok | 9 / 9 | rings.v3.skycell.0777.075.stk.g (276.364192, -24.995580) | 300.98 | collections: PS1 5, HLSP 2, TESS 2 | [open](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) |
| JPL Small-Body Database | ok | 1 / 1 | 433 Eros | n/a | 433 Eros (Amor); H=10.40, D=16.84 km, a=1.46 au, e=0.223, i=10.8 deg, P=643 d | [open](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433) |
| JPL Horizons ephemeris | ok | 2 / 2 | 2026-Dec-01 00:00 (276.377125, -25.078361) | 0.00 | date_ut=2026-Dec-01 00:00; delta_au=2.587; deldot_km_s=9.897; sto_angle_deg=14.86; ra_hms=18 25 30.51 | [open](https://ssd.jpl.nasa.gov/horizons/) |
| Minor Planet Center observations | ok | 0 / 21303 | — | — | 21,303 OBS80 lines; 1893 10 29.4132 -> 2026 09 19.038792 | [open](https://www.minorplanetcenter.net/db_search/show_object?object_id=433) |
| Fink/LSST Solar System detections | empty | 0 / 0 | — | — |  | [open](https://lsst.fink-portal.org/) |
| DESI DR1 | not_queried | 0 / 0 | — | — | not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here | [open](https://data.desi.lbl.gov/public/dr1/) |

Evidence for this dossier: EV-HUB-0012, EV-HUB-0013, EV-HUB-0014, EV-HUB-0015, EV-HUB-0016, EV-HUB-0017, EV-HUB-0007, EV-HUB-0008, EV-HUB-0009, EV-HUB-0010, EV-HUB-0011 (full URLs, raw responses and SHA-256 hashes in the evidence register).

## Cross-archive agreement notes

**WASP-39 b**

- Positional counterparts (nearest per archive): NASA Exoplanet Archive → WASP-39 b at 0.00"; Gaia DR3 → 3643098875168270592 at 0.01"; Legacy Survey DR10 → 10995442468783549 at 0.01".
- MAST CAOM lists 777 observation(s) whose footprint overlaps the cone (HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5). These are archival observations of the field or target, not positional counterparts; wide-field images (TESS FFIs, PS1 skycells, ...) can have field centres far from the cone centre.
- The Exoplanet Archive places WASP-39 b around WASP-39 at the host position (0.000" from the cone centre). The nearest Gaia DR3 source (source_id 3643098875168270592, G = 11.88 mag, RUWE = 1.059) lies 0.009" from that archive position — consistent with being the same host star.
- Gaia DR3 and Legacy Survey DR10 agree on the nearest optical source to 0.00" (Gaia G = 11.88 mag, Tractor r = 12.01 mag, type PSF); the Tractor source is 0.01" from the cone centre.
- Empty responses (HTTP 200, zero rows) are recorded honestly: Hipparcos-2 (VizieR I/311/hip2), Fink/LSST alert conesearch. An empty result reflects catalogue limits (Hipparcos magnitude limit, Legacy Survey footprint, Fink alert coverage) rather than a failed query.
- Not queried: DESI DR1 — not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here.
- Agreement in position is not proof of physical association: judge each separation against the astrometric uncertainties and the local source density, and remember that archive values change over time.
**433 Eros**

- Positional counterparts (nearest per archive): Gaia DR3 → 4077169233930859008 at 3.83".
- MAST CAOM lists 9 observation(s) whose footprint overlaps the cone (PS1 5, HLSP 2, TESS 2). These are archival observations of the field or target, not positional counterparts; wide-field images (TESS FFIs, PS1 skycells, ...) can have field centres far from the cone centre.
- The cone centre is the Horizons-predicted position at 2026-12-01T00:00 UTC. Gaia/Legacy Survey stars and MAST observations in the cone are field context at that epoch; they are not counterparts of the moving asteroid.
- SBDB identifies the object as 433 Eros (Amor-class, NEO = True, PHA = False, H = 10.40, diameter = 16.84 km). SBDB, Horizons, MPC and Fink SSO describe the asteroid itself; the generic cone services are field context.
- Fink SSO returned no Rubin/LSST detections for this object, so no observed-minus-computed (O-C) position residual can be formed from Rubin data in this run. Fink's resolver also rejected the bare number designation (see the Fink SSO step and evidence); a name fallback was tried.
- Empty responses (HTTP 200, zero rows) are recorded honestly: NASA Exoplanet Archive (pscomppars), Hipparcos-2 (VizieR I/311/hip2), Legacy Survey DR10 (Data Lab Tractor), Fink/LSST alert conesearch, Fink/LSST Solar System detections. An empty result reflects catalogue limits (Hipparcos magnitude limit, Legacy Survey footprint, Fink alert coverage) rather than a failed query.
- Not queried: DESI DR1 — not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here.
- Agreement in position is not proof of physical association: judge each separation against the astrometric uncertainties and the local source density, and remember that archive values change over time.

## Master candidate ledger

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

The full per-project details (metrics with their JSON paths and normalised vetting checks) are in [`reports/candidate_ledger.md`](../../../reports/candidate_ledger.md) and in the run-directory copy `candidate_ledger.md`.

### Master candidate ledger (full detail as written to reports/candidate_ledger.md)

*Generated (UTC): 2026-12-21T20:13:30Z* · 13 project(s) with results · 0 project(s) without results yet

This ledger is assembled automatically by `projects/crossmatch_hub` from the **latest** `runs/<project>/<run_id>/results.json` of every other AstroScout project. Values are copied from each project's own results file; verdict labels are project-specific and are **not** endorsements or discovery claims. `crossmatch_hub`'s own runs are excluded. Run directories are ordered by name (UTC timestamps), so the latest run per project wins.

#### Summary table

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

#### Per-project details

##### `alert_dossier` — latest run `20261221T190830Z`

- **Verdict:** `alert_dossier_built`
- **Object(s) / candidate(s):** —
- **Target record:** `{"ra": 137.3145254741, "dec": 1.2995094105, "frame": "ICRS", "radius_arcsec": 15.0, "ra_hms": "09h09m15.49s", "dec_dms": "+01d17m58.2s", "label": "RA 137.314525, Dec +1.299509 (ICRS)"}`
- **Evidence items:** 7
- **Run links:** [report](../../../runs/alert_dossier/20261221T190830Z/report.md) · [evidence](../../../runs/alert_dossier/20261221T190830Z/evidence.md) · [log](../../../runs/alert_dossier/20261221T190830Z/log.md) · [results](../../../runs/alert_dossier/20261221T190830Z/results.json)
- **Key metrics:** snr = 7.1842 (`alert.snr`); ruwe = 0.98067 (`services.gaia_archive.nearest.properties.ruwe`); parallax_mas = 1.0885 (`services.gaia_archive.nearest.properties.parallax`); radius = 15 (`target.radius_arcsec`)

##### `desi_spectra` — latest run `20261221T100714Z`

- **Verdict:** `no_known_exoplanet_host_in_tile (exoplanet_hosts.verdict); consistent (targets.qso.verdict)`
- **Object(s) / candidate(s):** qso, galaxy, star
- **Target record:** `{"qso": {"role": "qso", "TARGETID": 39627805360656681, "row": 169, "fibermap": {"row": 169, "TARGETID": 39627805360656681, "TARGET_RA": 149.9451070506115, "TARGET_DEC": 0.8218520942100302, "OBJTYPE": "TGT", "COADD_FIBERSTATUS": 0, "COADD_N…`
- **Evidence items:** 21
- **Run links:** [report](../../../runs/desi_spectra/20261221T100714Z/report.md) · [evidence](../../../runs/desi_spectra/20261221T100714Z/evidence.md) · [log](../../../runs/desi_spectra/20261221T100714Z/log.md) · [results](../../../runs/desi_spectra/20261221T100714Z/results.json)
- **Key metrics:** chi2 = 31175 (`targets.qso.redrock.CHI2`); redshift = 2.2524 (`targets.qso.redrock.Z`)

##### `gaia_astrometry` — latest run `20261221T100743Z`

- **Verdict:** `n/a`
- **Object(s) / candidate(s):** 51 Peg, 55 Cnc, HD 142, HD 162020, HD 189733, HD 206893, HD 209458, HD 39091
- **Evidence items:** 22
- **Run links:** [report](../../../runs/gaia_astrometry/20261221T100743Z/report.md) · [evidence](../../../runs/gaia_astrometry/20261221T100743Z/evidence.md) · [log](../../../runs/gaia_astrometry/20261221T100743Z/log.md) · [results](../../../runs/gaia_astrometry/20261221T100743Z/results.json)
- **Key metrics:** residuals = 0.34872 (`sso.residual_stats.rms_sep_arcsec`); n_flagged = 7 (`hosts.summary.n_ruwe_flagged`); n_hosts = 16 (`hosts.summary.n_hosts_requested`)

##### `hipparcos_astrometry` — latest run `20261221T100903Z`

- **Verdict:** `screening_of_known_hosts_acceleration_candidates_no_new_discoveries`
- **Object(s) / candidate(s):** gam Cep, tau Boo, HD 206893, HD 39091, eps Eri, HR 8799, bet Pic, ups And
- **Evidence items:** 22
- **Run links:** [report](../../../runs/hipparcos_astrometry/20261221T100903Z/report.md) · [evidence](../../../runs/hipparcos_astrometry/20261221T100903Z/evidence.md) · [log](../../../runs/hipparcos_astrometry/20261221T100903Z/log.md) · [results](../../../runs/hipparcos_astrometry/20261221T100903Z/results.json)
- **Key metrics:** n_flagged = 8 (`counts.n_flagged`); n_hosts = 15 (`counts.n_hosts_sample`)

##### `host_catalog` — latest run `20261221T195353Z`

- **Verdict:** `host_catalog_built_with_negative_evidence`
- **Title:** Cross-facility exoplanet-host dossier catalog and negative-evidence registry
- **Object(s) / candidate(s):** pi Men c, HD 39091, HR 858 b, HR 858, HD 50554 d, HD 50554, HD 73344 b, HD 73344
- **Evidence items:** 44
- **Run links:** [report](../../../runs/host_catalog/20261221T195353Z/report.md) · [evidence](../../../runs/host_catalog/20261221T195353Z/evidence.md) · [log](../../../runs/host_catalog/20261221T195353Z/log.md) · [results](../../../runs/host_catalog/20261221T195353Z/results.json)
- **Key metrics:** n_flagged = 0 (`summary_stats.n_ruwe_flagged`); n_hosts = 10 (`sample.n_hosts`)

##### `injection_recovery` — latest run `20261221T190251Z`

- **Verdict:** `n/a`
- **Object(s) / candidate(s):** pi Men c, HD 39091
- **Target record:** `{"planet": "pi Men c", "host": "HD 39091", "tic": 261136679, "sector": 89}`
- **Evidence items:** 8
- **Run links:** [report](../../../runs/injection_recovery/20261221T190251Z/report.md) · [evidence](../../../runs/injection_recovery/20261221T190251Z/evidence.md) · [log](../../../runs/injection_recovery/20261221T190251Z/log.md) · [results](../../../runs/injection_recovery/20261221T190251Z/results.json)
- **Key metrics:** period = 6.2677 (`bls_baseline.period`); depth = 269.39 (`bls_baseline.depth_ppm`); snr = 62.091 (`bls_baseline.snr_depth`); duration = 0.12 (`bls_baseline.duration_days`); radius = 2.1073 (`archive.planet.pl_rade`)

##### `jwst_followup` — latest run `20261221T095750Z`

- **Verdict:** `co2_band_detected_characterisation_of_known_planet`
- **Object(s) / candidate(s):** WASP-39 b, WASP-39
- **Target record:** `{"planet": "WASP-39 b", "host": "WASP-39", "programme": "JWST ERS 1366", "instrument": "NIRSpec PRISM", "zenodo_record": "6959427"}`
- **Evidence items:** 24
- **Run links:** [report](../../../runs/jwst_followup/20261221T095750Z/report.md) · [evidence](../../../runs/jwst_followup/20261221T095750Z/evidence.md) · [log](../../../runs/jwst_followup/20261221T095750Z/log.md) · [results](../../../runs/jwst_followup/20261221T095750Z/results.json)
- **Key metrics:** period = 4.0553 (`archive.planet.pl_orbper`); depth = 2.3435 (`archive.planet.pl_trandep`); duration = 2.8032 (`archive.planet.pl_trandur`); radius = 14.336 (`archive.planet.pl_rade`)

##### `kepler_exoplanets` — latest run `20261221T095732Z`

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

##### `legacysurvey_asteroids` — latest run `20261221T095826Z`

- **Verdict:** `host_identified_in_dr10_saturated_photometry_approximate_dilution_neg… (wasp39.verdict); non_detection_expected_no_cont…`
- **Object(s) / candidate(s):** —
- **Evidence items:** 36
- **Run links:** [report](../../../runs/legacysurvey_asteroids/20261221T095826Z/report.md) · [evidence](../../../runs/legacysurvey_asteroids/20261221T095826Z/evidence.md) · [log](../../../runs/legacysurvey_asteroids/20261221T095826Z/log.md) · [results](../../../runs/legacysurvey_asteroids/20261221T095826Z/results.json)
- **Key metrics:** period = 4.0553 (`wasp39.nea.pl_orbper`); depth = 2.3435 (`wasp39.nea.pl_trandep`); ruwe = 1.0595 (`wasp39.gaia.ruwe`); redshift = 21 (`wasp39.cutout.n_detections_per_band.z`); parallax_mas = 4.6435 (`wasp39.gaia.parallax`); duration = 2.8032 (`wasp39.nea.pl_trandur`); radius = 14.336 (`wasp39.nea.pl_rade`)

##### `literature_prior` — latest run `20261221T190315Z`

- **Verdict:** `literature_prior_check_completed`
- **Object(s) / candidate(s):** WASP-39 b, pi Men c, (433) Eros
- **Target record:** `[{"name": "WASP-39 b", "kind": "planet", "aliases": ["WASP-39 b", "WASP-39b"], "sources_status": {"arxiv": "ok", "openalex": "ok", "crossref": "ok"}, "counts": {"arxiv": 10, "openalex": 10, "crossref": 10, "unique_works": 25, "matched_titl…`
- **Evidence items:** 17
- **Run links:** [report](../../../runs/literature_prior/20261221T190315Z/report.md) · [evidence](../../../runs/literature_prior/20261221T190315Z/evidence.md) · [log](../../../runs/literature_prior/20261221T190315Z/log.md) · [results](../../../runs/literature_prior/20261221T190315Z/results.json)
- **Key metrics:** none of the selected numeric fields were found in `results.json`

##### `rubin_asteroids` — latest run `20261221T095757Z`

- **Verdict:** `verified_known_solar_system_objects`
- **Object(s) / candidate(s):** 2006 KC102, 2003 BU55, 2010 LD94, 2001 ON57, 2001 TB192
- **Target record:** `[{"rank": 1, "sso_name": "2006 KC102", "sso_number": 470000, "status": "ok", "ssoft_table_row": {"sso_name": "2006 KC102", "sso_number": 470000, "last_jd": 2461357.5292146197, "H_r": 18.4552156588, "n_obs": 53, "min_phase": 21.2235202789, …`
- **Evidence items:** 32
- **Run links:** [report](../../../runs/rubin_asteroids/20261221T095757Z/report.md) · [evidence](../../../runs/rubin_asteroids/20261221T095757Z/evidence.md) · [log](../../../runs/rubin_asteroids/20261221T095757Z/log.md) · [results](../../../runs/rubin_asteroids/20261221T095757Z/results.json)
- **Key metrics:** residuals = 0.26937 (`aggregate.max_residual_arcsec_worst`); n_targets = 5 (`selection.criteria.n_targets`); n_detections = 437 (`aggregate.n_detections_total`)

##### `tess_exoplanets` — latest run `20261221T095710Z`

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

##### `time_audit` — latest run `20261221T190935Z`

- **Verdict:** `time_standard_audit_completed`
- **Object(s) / candidate(s):** —
- **Evidence items:** 26
- **Run links:** [report](../../../runs/time_audit/20261221T190935Z/report.md) · [evidence](../../../runs/time_audit/20261221T190935Z/evidence.md) · [log](../../../runs/time_audit/20261221T190935Z/log.md) · [results](../../../runs/time_audit/20261221T190935Z/results.json)
- **Key metrics:** n_targets = 4 (`rubin_fink.n_objects`); n_detections = 253 (`rubin_fink.n_detections_total`)

#### How this ledger is built

- Scans `runs/*/*/results.json`, excludes `crossmatch_hub` and non-project directories (e.g. `smoke`), and keeps the lexicographically latest run directory per project.
- Extracts the verdict, object/candidate names, up to 10 selected numeric metrics (searched breadth-first through nested dicts), normalised `checks`, and the evidence count (`evidence_ids` length, else `evidence_count`, else `evidence.json`).
- Missing or differently named fields are simply omitted — the extractor is defensive so new projects can join the ledger without changing the hub.
- Each entry links to that project's `report.md`, `evidence.md`, `log.md` and `results.json` so the underlying evidence can be audited directly.

## Limitations and caveats

- The hub is a cross-reference and triage tool: every match is a positional candidate with a quoted angular separation, not a discovery or a confirmed physical association.
- Catalogues differ in epoch, angular resolution, passband and depth. Gaia DR3 is at J2016.0, Hipparcos-2 at J1991.25, while Legacy Survey and MAST rows come from many epochs; no proper-motion propagation or epoch correction is applied.
- The match radius (default 20 arcsec) defines what is listed, not what is physically associated. At 20 arcsec a random field star has a small but non-zero chance of falling in the cone; crowded fields (e.g. the Galactic plane) have many chance alignments. Always judge a match by its separation relative to the astrometric uncertainties and the local source density.
- Archive values change over time (new planet parameters, updated astrometry, new observations and alerts); every evidence record keeps its retrieval timestamp, exact query URL, raw response bytes and SHA-256 hash so results can be reproduced from the cache.
- Some services can be slow or unavailable (Data Lab TAP, Fink); failures are caught per service, recorded as evidence with caveats, and marked `failed` in the dossier rather than hidden or retried indefinitely.
- For asteroid dossiers the generic-archive cone is centred on the Horizons-predicted position for a fixed epoch (2026-12-01T00:00 UTC); the asteroid moves, so generic-archive rows are field context at that epoch, not identifications of the asteroid. Only SBDB, Horizons, MPC and Fink SSO describe the asteroid itself.
- DESI DR1 is not queried: it is a spectroscopic survey with no public positional TAP cone service used here, and no DESI match or non-detection is claimed.
- SIMBAD/Sesame are not reachable from this environment; name resolution uses the NASA Exoplanet Archive (planets/hosts) and JPL SBDB (asteroids) only.
- The master candidate ledger copies each project's own verdict and numbers from its latest results.json without re-validation; verdict labels are project-specific.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |
| Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023). *Gaia Data Release 3: Summary of the content and survey properties*. Astronomy & Astrophysics 674, A1 | paper | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |
| van Leeuwen, F. (2007). *Validation of the new Hipparcos reduction*. Astronomy & Astrophysics 474, 653 | paper | [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) |
| Dey, A., Schlegel, D. J., Lang, D., et al. (2019). *Overview of the DESI Legacy Imaging Surveys*. The Astronomical Journal 157, 168 | paper | [10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d) |
| NOIRLab Astro Data Lab (2026). *NOIRLab Astro Data Lab TAP service (Legacy Survey DR10 tables and cross-matches)*. Service: https://datalab.noirlab.edu/ | archive | [link](https://datalab.noirlab.edu/) |
| Moller, A., Peloton, J., Ishida, E. E. O., et al. (2021). *fink, a new generation of broker for the LSST community*. Monthly Notices of the Royal Astronomical Society 501, 3272 | paper | [10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602) |
| Mikulski Archive for Space Telescopes (STScI) (2026). *Mikulski Archive for Space Telescopes: TESS, Kepler and JWST data products*. Archive: https://mast.stsci.edu/ | archive | [link](https://mast.stsci.edu/) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Small-Body Database (SBDB) and API: orbits, physical parameters and close approaches*. Service: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html | archive | [link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html) |
| Minor Planet Center (IAU) (2026). *Minor Planet Center: astrometric observations, orbits and designations of Solar System objects (get-obs API)*. Service: https://www.minorplanetcenter.net/ | archive | [link](https://www.minorplanetcenter.net/) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Horizons ephemeris system and API*. Service: https://ssd.jpl.nasa.gov/horizons/ | archive | [link](https://ssd.jpl.nasa.gov/horizons/) |
| Abdul-Karim, M., et al. (DESI Collaboration) (2026). *Data Release 1 of the Dark Energy Spectroscopic Instrument*. The Astronomical Journal 171, 285 | paper | [10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Positional cross-matching and object dossier assembly across archives | NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); van Leeuwen 2007 ([10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)) |
| Solar System dossier: SBDB physical/orbital data, Horizons ephemeris, MPC observation archive | JPL Small-Body Database ([link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)); JPL Horizons ([link](https://ssd.jpl.nasa.gov/horizons/)); Minor Planet Center ([link](https://www.minorplanetcenter.net/)) |
| Rubin/LSST alert and MAST observation context at a sky position | Moller et al. 2021 ([10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602)); Rubin Observatory 2026 (alert packets) ([10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139)); MAST ([link](https://mast.stsci.edu/)) |
| Master candidate ledger aggregates the verdicts and evidence of the other AstroScout projects | NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); DESI Collaboration 2026 (DR1) ([10.3847/1538-3881/ae4c43](https://doi.org/10.3847/1538-3881/ae4c43)) |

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
- **[Fink/LSST Solar System Object light curves](https://api.lsst.fink-portal.org/api/v1/sso)** — Fink/LSST SSO endpoint; Rubin Solar System Processing · API: `https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=<designation>&output-format=json`
- **[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)** — NOIRLab Astro Data Lab (Legacy Survey DR10 tables) · API: `https://datalab.noirlab.edu/tap/sync`
  - *Note:* TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.
- **[DESI Data Release 1 (DR1) public data portal](https://data.desi.lbl.gov/public/dr1/)** — DESI Collaboration, DESI Data Release 1, https://data.desi.lbl.gov/public/dr1/ · API: `https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/`
  - *Note:* Coadd FITS files are large (hundreds of MB); AstroScout reads individual rows with HTTP Range requests or uses the small per-tile redrock/emline products.
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.
- **[Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2)** — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction' · DOI: [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) · API: `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2`
  - *Note:* VizieR ASU query parameters: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=<arcsec>, -out=<columns>, -out.max=<n>; response is TSV with '#' comment headers.
- **[Minor Planet Center (IAU)](https://www.minorplanetcenter.net/)** — Minor Planet Center (IAU), https://www.minorplanetcenter.net/ · API: `https://data.minorplanetcenter.net/api/get-obs`
  - *Note:* The get-obs endpoint takes a GET request with a JSON body and Content-Type: application/json: {'desigs': ['<name or number>'], 'output_format': ['OBS80']}. A plain POST returns 405.
- **[JPL Small-Body Database (SBDB) and API](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)** — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API · API: `https://ssd-api.jpl.nasa.gov/sbdb.api`
- **[JPL Horizons ephemeris system and API](https://ssd.jpl.nasa.gov/horizons/)** — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API · API: `https://ssd.jpl.nasa.gov/api/horizons.api`
  - *Note:* Use format=json; the ephemeris table sits between $$SOE and $$EOE in result. COMMAND='433' for asteroid 433; CENTER='500@399' for geocentric.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/crossmatch_hub/20261221T200334Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/crossmatch_hub/run.py` (demo; add `--offline` to reuse the HTTP cache without network access).
- `python projects/crossmatch_hub/run.py cone --ra 217.3266477 --dec -3.4444994 --radius 20` for an arbitrary position.
- `python projects/crossmatch_hub/run.py dossier --name "WASP-39 b"` or `--name "Ceres"` to resolve a name first.
- `python projects/crossmatch_hub/run.py ledger` to rebuild only the master candidate ledger.
- `python -m pytest projects/crossmatch_hub/tests -q` runs the synthetic unit tests.
- `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-HUB-0001 — NASA Exoplanet Archive pscomppars returns 1 confirmed-planet row(s) within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499); nearest WASP-39 b (host WASP-39) at 0.000 arcsec.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T20:03:35Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0001_sync.bin` · 246 bytes · `unknown`
- **SHA-256:** `1eaf2a5d0ec862c7c01cf0960e555bee7e246c73030100038fb071b94e888cc2`
- **Excerpt from the raw response:** `[{"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.0552941, "pl_trandep": 2.34348052, "pl_trandur": 2.8032, "pl_rade": 14.336311, "discoverymethod": "Transit", "sy_vmag": 12.095}]`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite parameters. A positional match identifies the system and supplies planet parameters for the dossier; it is a cross-reference, not a new detection.
- **Caveats:** Coordinates in pscomppars are the host star's position, not the planet's; parameters are literature composites and change as new analyses appear.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b>

### EV-HUB-0002 — Gaia DR3 returns 1 source(s) within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499); nearest source_id 3643098875168270592 at 0.009 arcsec (G = 11.88, RUWE = 1.059, parallax = 4.643 mas).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29>
- **Query parameters:** `{"ADQL": "SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T20:03:39Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0002_sync.bin` · 2,150 bytes · `unknown`
- **SHA-256:** `44f5ab7a2f5597578d222f5394717fa9d2382a5a37a420cd55c990225da407fa`
- **Excerpt from the raw response:** `[{"source_id": 3643098875168270592, "ra": 217.32664509187305, "dec": -3.4444993012145813, "parallax": 4.643469078192418, "parallax_error": 0.014352859, "pmra": -19.040859819447252, "pmdec": 0.4372539555508002, "ruwe": 1.0594568, "phot_g_mean_mag": 11.880778, "bp_rp": 0.9642458}]`
- **Interpretation (why this is evidence):** Gaia DR3 supplies sub-milliarcsecond optical astrometry and quality indicators (RUWE, parallax, proper motion) for the nearest star(s). For an exoplanet host the nearest Gaia source should be the host star itself; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. For an asteroid cone the Gaia stars are line-of-sight field stars.
- **Caveats:** Gaia positions are at epoch J2016.0 and are not propagated to other epochs here. The query is capped at TOP 10 rows and is not ordered by distance, so in crowded fields the returned rows are an arbitrary subset: the count is a lower limit and the 'nearest' is the nearest among the returned rows.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HUB-0003 — Hipparcos-2 (VizieR I/311/hip2) returns no star within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499) (HTTP 200, empty table).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.326648+-3.444499&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "217.326648 -3.444499", "-c.rs": "20", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}`
- **Retrieved (UTC):** 2026-12-21T20:03:39Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0003_asu-tsv.bin` · 2,131 bytes · `unknown`
- **SHA-256:** `8a54eab38b3f5f2264e2c68611ab7232e0eb42d7f5dc4e464bd01254bb11e4e9`
- **Excerpt from the raw response:** `VizieR ASU response with header comments only: zero data rows.`
- **Interpretation (why this is evidence):** Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25, 117,955 stars, complete to about V ~ 7-9). An empty result for a V ~ 12 exoplanet host is expected and is recorded as an honest non-match; it means the star is too faint for Hipparcos, not that the query failed.
- **Caveats:** Hipparcos is magnitude-limited and its positions refer to J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.326648+-3.444499&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2>

### EV-HUB-0004 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 18 source(s) in the box around WASP-39 b (RA 217.326648, Dec -3.444499); nearest within 20 arcsec is ls_id 10995442468783549 at 0.01 arcsec (type PSF, r = 12.01 mag, g = 12.49, ref_cat = GE).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+217.321082+and+217.332213%29%29+and+dec+between+-3.450055+and+-3.438944>
- **Query parameters:** `{"ADQL": "select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 217.321082 and 217.332213)) and dec between -3.450055 and -3.438944"}`
- **Retrieved (UTC):** 2026-12-21T20:03:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0004_sync.bin` · 8,804 bytes · `unknown`
- **SHA-256:** `47f48b326712b6b8edf7ca21c0bdce883673ebe624542de35e1f90b322fb648e`
- **Excerpt from the raw response:** `[{"brickid": 311080, "brickname": "2174m035", "objid": 1199, "ls_id": 10995442468783279, "ra": 217.3214146502476, "dec": -3.448452923291746, "type": "REX", "mag_g": 24.500364303588867, "mag_r": 23.99522590637207, "mag_i": 23.094892501831055, "mag_z": 23.198871612548828, "flux_r": 0.2522956430912018, "ref_cat": "", "ref_id": 0, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074}, {"brickid": 311080, "brickname": "2174m035", "objid": 1250, "ls_id": 10995442468783330, "ra": 217.3224662021577, "dec": -3.449483095988331, "type": "REX", "mag_g": 24.47218894958496, "mag_r": 23.971847534179688, "mag_i": 24.135910034179688, "mag_z": 24.38189125061035, "flux_r": 0.25778713822364807, "ref_cat": "", "ref_id": 0, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074}, {"brickid": 311080, "brickname": "2174m035", "objid": 1253, "ls_id": 10995442468783333, "ra": 217.3224728402546, "dec": -3.448707414010528, "type": "REX", "mag_g": 24.481201171875, "mag_r": 24.074119567871094, "mag_i": 23.98469352722168, "mag_z": 23.464799880981445, "flux_r": 0.2346128523349762, "ref_cat": "", "ref_id": 0, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074}]`
- **Interpretation (why this is evidence):** The Legacy Survey DR10 Tractor catalogue gives deep griz optical imaging sources near the position. For a stellar target the nearest Tractor source is the optical counterpart of the star and its magnitudes and type (PSF/REX/DEV/EXP) describe the light; for an asteroid cone the Tractor sources are static field stars/galaxies at that epoch, not the moving object.
- **Caveats:** Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at TOP 200 rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+217.321082+and+217.332213%29%29+and+dec+between+-3.450055+and+-3.438944> · <https://www.legacysurvey.org/viewer?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&zoom=15>

### EV-HUB-0005 — Fink/LSST conesearch returns no alert rows within 60 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499) (HTTP 200, empty list).

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=217.3266477&dec=-3.4444994&radius=60.0&n=20&output-format=json>
- **Query parameters:** `{"ra": 217.3266477, "dec": -3.4444994, "radius": 60.0, "n": 20, "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T20:03:44Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0005_conesearch.bin` · 2 bytes · `unknown`
- **SHA-256:** `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Fink serves Rubin/LSST difference-imaging alerts (transients, variables and moving objects). A cone match would be a time-domain lead worth following up with light-curve and image inspection; an empty list means Fink currently has no alert at this position and is a common, honest outcome.
- **Caveats:** Alerts are detected at their own epochs and are not counterparts at the catalogue epoch; the 60 arcsec Fink radius is wider than the dossier cone.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=217.3266477&dec=-3.4444994&radius=60.0&n=20&output-format=json> · <https://lsst.fink-portal.org/>

### EV-HUB-0006 — MAST CAOM (Mast.Caom.Cone, radius 20 arcsec) returns 777 observation(s) whose footprint overlaps WASP-39 b (RA 217.326648, Dec -3.444499); collections: HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2, SDSS 2. Nearest field centre: hlsp_tars_tess_ffi_s0051-0000000181949561_tess (HLSP, Photometer) with s_ra/s_dec 0.009 arcsec from the cone centre.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 217.3266477, "dec": -3.4444994, "radius": 0.005555555555555556}}`
- **Retrieved (UTC):** 2026-12-21T20:08:49Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0006_invoke.bin` · 830,173 bytes · `unknown`
- **SHA-256:** `bef73ebe2b151ff03ec0b12a9317751aca630431ee50fa7a293dda77cb6a5dbf`
- **Excerpt from the raw response:** `{"n_observations": 777, "by_collection": [["HST", 501], ["HLA", 228], ["JWST", 24], ["HLSP", 8], ["TESS", 6], ["PS1", 5], ["GALEX", 2], ["SDSS", 2], ["OPO", 1]], "examples": [{"obs_id": "hlsp_tars_tess_ffi_s0051-0000000181949561_tess", "obs_collection": "HLSP", "target_name": "181949561", "instrument_name": "Photometer", "proposal_id": "N/A", "t_exptime": 600, "dataproduct_type": "timeseries", "t_min": 59692.46053295139, "t_max": 59717.036694027775, "dataURL": "mast:HLSP/tars/sec_51_cam_1_ccd_3/hlsp_tars_tess_ffi_s0051-0000000181949561_tess_v01_lc.fits", "s_ra": 217.32664509187305, "s_dec": -3.4444993012145813, "separation_arcsec": 0.009}, {"obs_id": "hlsp_tars_tess_ffi_s0091-0000000181949561_tess", "obs_collection": "HLSP", "target_name": "181949561", "instrument_name": "Photometer", "proposal_id": "N/A", "t_exptime": 200, "dataproduct_type": "timeseries", "t_min": 60774.79893443287, "t_max": 60802.261818680556, "dataURL": "mast:HLSP/tars/sec_91_cam_2_ccd_3/hlsp_tars_tess_ffi_s0091-0000000181949561_tess_v01_lc.fits", "s_ra": 217.32664509187305, "s_dec": -3.4444993012145813, "separation_arcsec": 0.009}, {"obs_id": "hst_14169_01_wfc3_ir_f139m_icyd01", "obs_collection": "HST", "target_name": "GSC-04980-00761", "instrument_name": "WFC3/IR", "proposal_id": "14169", "t_exptime": 0.833445, "dataproduct_type": "image", "t_min": 57576.73573046, "t_max": 57576.73574009, "dataURL": "mast:HST/product/hst_14169_01_wfc3_ir_f139m_icyd01_drz.fits", "s_ra": 217.3266411676, "s_dec": -3.444481`
- **Interpretation (why this is evidence):** The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission (TESS, Kepler, JWST, HST, GALEX, SDSS, Pan-STARRS, ...). It tells an astronomer which facilities have data on this field or target; it is a data-availability summary, not a detection.
- **Caveats:** Wide-field observations (e.g. TESS full-frame images) overlap the cone without being targeted at the position; counts are observation-level rows, not unique targets, and no products are downloaded here.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HUB-0007 — JPL SBDB resolves '433' to 433 Eros (A898 PA) (Amor-class, NEO=True, PHA=False): H = 10.40, diameter = 16.84 km, albedo = 0.25, rotation period = 5.27 h, a = 1.46 au, e = 0.223, i = 10.8 deg, orbital period = 643 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "433", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T20:08:50Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0007_sbdb.api` · 12,074 bytes · `unknown`
- **SHA-256:** `9d3edf4eaaa4d05974e064a579cf4f94c35f9e7f942da6a536603e08d52ad40e`
- **Excerpt from the raw response:** `{"object": {"kind": "an", "pha": false, "fullname": "433 Eros (A898 PA)", "shortname": "433 Eros", "spkid": "20000433", "prefix": null, "orbit_class": {"code": "AMO", "name": "Amor"}, "des": "433", "neo": true, "orbit_id": "659"}, "orbit": {"epoch": "2461200.5", "elements": [{"sigma": "9.4e-09", "units": null, "name": "e", "value": "0.223", "label": "e", "title": "eccentricity"}, {"label": "a", "value": "1.46", "title": "semi-major axis", "name": "a", "sigma": "1.5e-10", "units": "au"}, {"title": "perihelion distance", "value": "1.13", "label": "q", "name": "q", "units": "au", "sigma": "1.4e-08"}, {"name": "i", "sigma": "1.2e-06", "units": "deg", "value": "10.8", "label": "i", "title": "inclination; angle with respect to x-y ecliptic plane"}, {"sigma": "3.6e-06", "units": "deg", "name": "om", "value": "304", "label": "node", "title": "longitude of the ascending node"}, {"value": "179", "label": "peri", "title": "argument of perihelion", "sigma": "4e-06", "units": "deg", "name": "w"}, {"sigma": "1.5e-06", "units": "deg", "name": "ma", "label": "M", "value": "62.5", "title": "mean anomaly"}, {"label": "tp", "value": "2461088.813", "title": "time of perihelion passage", "name": "tp", "sigma": "2.6e-06", "units": "TDB"}, {"label": "period", "value": "643", "title": "sidereal orbital period", "sigma": "1e-07", "units": "d", "name": "per"}, {"value": "0.56", "label": "n", "title": "…`
- **Interpretation (why this is evidence):** JPL SBDB is the authoritative reference for the object's identity, orbit class and physical parameters. It confirms what the designation refers to (e.g. 433 Eros, an Amor-class near-Earth asteroid) and gives H, diameter and rotation period for the dossier; it does not give a sky position, which is obtained from Horizons.
- **Caveats:** Physical parameters (diameter, albedo) are model-dependent and carry the references stored in SBDB; orbital elements refer to the epoch recorded in the response.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1> · <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433>

### EV-HUB-0008 — JPL Horizons predicts 433 Eros at RA 18 25 30.51, Dec -25 04 42.1 (ICRF, geocentric) on 2026-Dec-01 00:00 UT: delta = 2.587 au, deldot = 9.897 km/s, S-T-O angle = 14.86 deg; 2 ephemeris row(s) returned.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272026-12-01%27&STOP_TIME=%272026-12-02%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "START_TIME": "2026-12-01", "STOP_TIME": "2026-12-02", "STEP_SIZE": "1d", "QUANTITIES": "1,20,24", "CENTER": "500@399"}`
- **Retrieved (UTC):** 2026-12-21T20:08:51Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0008_horizons.api` · 7,515 bytes · `unknown`
- **SHA-256:** `ab6fe4e958c6cf75989373c365e2f2da8e98b748f91523089e0aa5fd6a395e64`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN": "2026-Dec-01 00:00", "col1": "", "col2": "", "R.A._(ICRF)": "18 25 30.51", "DEC__(ICRF)": "-25 04 42.1", "delta": "2.58689075145468", "deldot": "9.8973961", "S-T-O": "14.8585", "col8": ""}, {"Date__(UT)__HR:MN": "2026-Dec-02 00:00", "col1": "", "col2": "", "R.A._(ICRF)": "18 28 06.03", "DEC__(ICRF)": "-25 00 06.2", "delta": "2.59256479088301", "deldot": "9.7507988", "S-T-O": "14.6324", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the asteroid's orbit to the stated epoch and gives the predicted astrometric RA/Dec, geocentric distance and Sun-target-observer phase angle. This fixes the sky position at which the generic archives are queried for an asteroid dossier, and provides the reference ephemeris needed to interpret any actual detection as an O-C residual.
- **Caveats:** The ephemeris is for a fixed reproducible epoch (2026-12-01 to 2026-12-02, geocentric), not for today; the asteroid moves quickly, so the position is not valid at other epochs.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272026-12-01%27&STOP_TIME=%272026-12-02%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27> · <https://ssd.jpl.nasa.gov/horizons/>

### EV-HUB-0009 — MPC get-obs returns 21,303 OBS80 observation line(s) for 433 (433 Eros), spanning 1893 10 29.4132 to 2026 09 19.038792 (first observatory code 802, last W68).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["433"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T20:08:55Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0009_get-obs.bin` · 1,746,932 bytes · `unknown`
- **SHA-256:** `c688da69568413c541fb619e546009b92a98c7aca18578a399210db35a9599ac`
- **Excerpt from the raw response:** `{"n_observations": 21303, "first_date": "1893 10 29.4132", "last_date": "2026 09 19.038792", "first_line": "00433         A1893 10 29.4132  06 08 59.32 +53 39 04.2                 HA053802", "last_line": "00433        0C2026 09 19.03879215 11 44.232-24 08 04.16         13.74oVES080W68"}`
- **Interpretation (why this is evidence):** The Minor Planet Center archive holds the astrometric observations from which asteroid orbits are determined. A large number of OBS80 lines spanning more than a century shows that the object is very well observed and its orbit is secure; the count and date range are recorded without echoing the full observation list.
- **Caveats:** OBS80 lines mix photographic, amateur and CCD astrometry of very different precision; the count measures observational history, not data quality.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs> · <https://www.minorplanetcenter.net/db_search/show_object?object_id=433>

### EV-HUB-0010 — Fink /api/v1/sso query for n_or_d='433' failed

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json>
- **Query parameters:** `{"n_or_d": "433", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T20:08:56Z
- **HTTP status:** 400
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0010_sso.bin` · 122 bytes · `unknown`
- **SHA-256:** `e40e926f0dd98c5a9f61047bc731f52ddf349fc270059ad5fab3bf5c68ffdae5`
- **Excerpt from the raw response:** `{'status': 'error', 'text': 'We have found 0 packed designation in the aliases for the object 433 according to quaero.\n'}`
- **Interpretation (why this is evidence):** Fink's quaero resolver rejected or failed to answer this designation; the raw HTTP error response is preserved and a fallback designation is tried if one is available.
- **Caveats:** Query failed: RuntimeError: Fink sso HTTP 400: {'status': 'error', 'text': 'We have found 0 packed designation in the aliases for the object 433 according to quaero.\n'}
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json>

### EV-HUB-0011 — Fink /api/v1/sso for n_or_d='Eros' returns an empty list (0 Rubin SSO detections) for 433 Eros.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=Eros&output-format=json>
- **Query parameters:** `{"n_or_d": "Eros", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T20:08:56Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0011_sso.bin` · 2 bytes · `unknown`
- **SHA-256:** `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Fink's /api/v1/sso endpoint returns Rubin difference-imaging detections linked by Solar System Processing to a known designation. Detections would be direct Rubin observations of the asteroid that could be compared with the Horizons ephemeris as O-C residuals; an empty list means Fink currently holds no Rubin SSO detections for this designation.
- **Caveats:** Coverage depends on Rubin's footprint and Fink's SSO processing; an empty result is not evidence of absence. Designations are resolved by Fink's quaero alias service.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=Eros&output-format=json> · <https://lsst.fink-portal.org/>

### EV-HUB-0012 — NASA Exoplanet Archive pscomppars returns no confirmed-planet row within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T20:08:58Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0012_sync.bin` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite parameters. A positional match identifies the system and supplies planet parameters for the dossier; it is a cross-reference, not a new detection. Because this dossier is centred on an asteroid's predicted epoch position, any planet row found here would be a chance line-of-sight coincidence rather than a property of the asteroid.
- **Caveats:** Coordinates in pscomppars are the host star's position, not the planet's; parameters are literature composites and change as new analyses appear.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29&format=json> · <https://exoplanetarchive.ipac.caltech.edu/>

### EV-HUB-0013 — Gaia DR3 returns 10 source(s) within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361); nearest source_id 4077169233930859008 at 3.833 arcsec (G = 19.79, RUWE = 0.9391, parallax = 0.2728 mas).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29>
- **Query parameters:** `{"ADQL": "SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T20:09:05Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0013_sync.bin` · 3,415 bytes · `unknown`
- **SHA-256:** `176fb75e5e79e02ea736ec088e58756e489f65ed972110e0cb9b61612c4b9d15`
- **Excerpt from the raw response:** `[{"source_id": 4077169229546562176, "ra": 276.3819110918494, "dec": -25.080013581046696, "parallax": 0.14057557081626926, "parallax_error": 0.038712338, "pmra": 0.05362206118450521, "pmdec": -1.2580911299576727, "ruwe": 0.9474473, "phot_g_mean_mag": 15.3644905, "bp_rp": 1.8266401}, {"source_id": 4077168855882096512, "ra": 276.37255950634295, "dec": -25.081671346758487, "parallax": 0.14478585772219837, "parallax_error": 0.055512574, "pmra": -3.837939516645509, "pmdec": -7.0672944505085376, "ruwe": 0.9321644, "phot_g_mean_mag": 15.296846, "bp_rp": 2.1342268}, {"source_id": 4077169229589131008, "ra": 276.37620269309986, "dec": -25.07651082460472, "parallax": 1.0770166101891445, "parallax_error": 0.57021064, "pmra": -1.161771904917021, "pmdec": -6.7166029462474865, "ruwe": 1.1031774, "phot_g_mean_mag": 19.595701, "bp_rp": 1.3396587}]`
- **Interpretation (why this is evidence):** Gaia DR3 supplies sub-milliarcsecond optical astrometry and quality indicators (RUWE, parallax, proper motion) for the nearest star(s). For an exoplanet host the nearest Gaia source should be the host star itself; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. For an asteroid cone the Gaia stars are line-of-sight field stars.
- **Caveats:** Gaia positions are at epoch J2016.0 and are not propagated to other epochs here. The query is capped at TOP 10 rows and is not ordered by distance, so in crowded fields the returned rows are an arbitrary subset: the count is a lower limit and the 'nearest' is the nearest among the returned rows.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HUB-0014 — Hipparcos-2 (VizieR I/311/hip2) returns no star within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361) (HTTP 200, empty table).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=276.377125+-25.078361&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "276.377125 -25.078361", "-c.rs": "20", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}`
- **Retrieved (UTC):** 2026-12-21T20:09:05Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0014_asu-tsv.bin` · 2,132 bytes · `unknown`
- **SHA-256:** `0128b4585cb8d5b34b77b35c62872b2f1acd00b73b4f32a9e4339581c92e59ab`
- **Excerpt from the raw response:** `VizieR ASU response with header comments only: zero data rows.`
- **Interpretation (why this is evidence):** Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25, 117,955 stars, complete to about V ~ 7-9). An empty result for a V ~ 12 exoplanet host is expected and is recorded as an honest non-match; it means the star is too faint for Hipparcos, not that the query failed.
- **Caveats:** Hipparcos is magnitude-limited and its positions refer to J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=276.377125+-25.078361&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2>

### EV-HUB-0015 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 0 source(s) in the box around 433 Eros (RA 276.377125, Dec -25.078361) and none within 20 arcsec (field may be outside the DR10 footprint or sources too faint).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+276.370991+and+276.383259%29%29+and+dec+between+-25.083917+and+-25.072806>
- **Query parameters:** `{"ADQL": "select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 276.370991 and 276.383259)) and dec between -25.083917 and -25.072806"}`
- **Retrieved (UTC):** 2026-12-21T20:09:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0015_sync.bin` · 3,266 bytes · `unknown`
- **SHA-256:** `45908416c88e2e7d714fc8586df121e104861f7a71776a75a40ce396f1282e33`
- **Excerpt from the raw response:** `VOTable with zero rows.`
- **Interpretation (why this is evidence):** The Legacy Survey DR10 Tractor catalogue gives deep griz optical imaging sources near the position. For a stellar target the nearest Tractor source is the optical counterpart of the star and its magnitudes and type (PSF/REX/DEV/EXP) describe the light; for an asteroid cone the Tractor sources are static field stars/galaxies at that epoch, not the moving object.
- **Caveats:** Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at TOP 200 rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+276.370991+and+276.383259%29%29+and+dec+between+-25.083917+and+-25.072806> · <https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15>

### EV-HUB-0016 — Fink/LSST conesearch returns no alert rows within 60 arcsec of 433 Eros (RA 276.377125, Dec -25.078361) (HTTP 200, empty list).

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=276.37712500000004&dec=-25.07836111111111&radius=60.0&n=20&output-format=json>
- **Query parameters:** `{"ra": 276.37712500000004, "dec": -25.07836111111111, "radius": 60.0, "n": 20, "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T20:09:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0016_conesearch.bin` · 2 bytes · `unknown`
- **SHA-256:** `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Fink serves Rubin/LSST difference-imaging alerts (transients, variables and moving objects). A cone match would be a time-domain lead worth following up with light-curve and image inspection; an empty list means Fink currently has no alert at this position and is a common, honest outcome.
- **Caveats:** Alerts are detected at their own epochs and are not counterparts at the catalogue epoch; the 60 arcsec Fink radius is wider than the dossier cone.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=276.37712500000004&dec=-25.07836111111111&radius=60.0&n=20&output-format=json> · <https://lsst.fink-portal.org/>

### EV-HUB-0017 — MAST CAOM (Mast.Caom.Cone, radius 20 arcsec) returns 9 observation(s) whose footprint overlaps 433 Eros (RA 276.377125, Dec -25.078361); collections: PS1 5, HLSP 2, TESS 2. Nearest field centre: rings.v3.skycell.0777.075.stk.g (PS1, GPC1) with s_ra/s_dec 300.984 arcsec from the cone centre.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 276.37712500000004, "dec": -25.07836111111111, "radius": 0.005555555555555556}}`
- **Retrieved (UTC):** 2026-12-21T20:13:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T200334Z/evidence_raw/EV-HUB-0017_invoke.bin` · 10,724 bytes · `unknown`
- **SHA-256:** `3fbd68490e2965ac26f41fdedfd07655652b61fe6126abc5117c0f5d1803b89c`
- **Excerpt from the raw response:** `{"n_observations": 9, "by_collection": [["PS1", 5], ["HLSP", 2], ["TESS", 2]], "examples": [{"obs_id": "rings.v3.skycell.0777.075.stk.g", "obs_collection": "PS1", "target_name": "0777.075", "instrument_name": "GPC1", "proposal_id": null, "t_exptime": 1100, "dataproduct_type": "image", "t_min": 55007.4837057, "t_max": 56479.403628085165, "dataURL": "http://ps1images.stsci.edu/rings.v3.skycell/0777/075/rings.v3.skycell.0777.075.stk.g.unconv.fits", "s_ra": 276.3641915277178, "s_dec": -24.995579596652668, "separation_arcsec": 300.984}, {"obs_id": "rings.v3.skycell.0777.075.stk.i", "obs_collection": "PS1", "target_name": "0777.075", "instrument_name": "GPC1", "proposal_id": null, "t_exptime": 855, "dataproduct_type": "image", "t_min": 55367.4790319, "t_max": 56528.29332213336, "dataURL": "http://ps1images.stsci.edu/rings.v3.skycell/0777/075/rings.v3.skycell.0777.075.stk.i.unconv.fits", "s_ra": 276.3641915277178, "s_dec": -24.995579596652668, "separation_arcsec": 300.984}, {"obs_id": "rings.v3.skycell.0777.075.stk.r", "obs_collection": "PS1", "target_name": "0777.075", "instrument_name": "GPC1", "proposal_id": null, "t_exptime": 672, "dataproduct_type": "image", "t_min": 54998.5470015, "t_max": 56488.40399756296, "dataURL": "http://ps1images.stsci.edu/rings.v3.skycell/0777/075/rings.v3.skycell.0777.075.stk.r.unconv.fits", "s_ra": 276.3641915277178, "s_dec": -24.995579596652668, "separation_arcsec": 300.984}]}`
- **Interpretation (why this is evidence):** The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission (TESS, Kepler, JWST, HST, GALEX, SDSS, Pan-STARRS, ...). It tells an astronomer which facilities have data on this field or target; it is a data-availability summary, not a detection.
- **Caveats:** Wide-field observations (e.g. TESS full-frame images) overlap the cone without being targeted at the position; counts are observation-level rows, not unique targets, and no products are downloaded here.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
