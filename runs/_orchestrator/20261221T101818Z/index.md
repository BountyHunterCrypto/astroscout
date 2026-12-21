# AstroScout — master index

Generated (UTC): 2026-12-21T10:18:18Z · orchestrator run `20261221T101818Z` · mode: **live archives**

Every project below is an independent, runnable pipeline. Each latest report embeds its full evidence register (exact query URLs, retrieval timestamps, raw response copies and SHA-256 hashes). The `evidence` link opens the standalone register; the `log` link opens the astronomer-facing step-by-step log.

## Project dashboard

| Project | ID | This pass | Verdict | Evidence items | Hash verification | Report | Evidence | Log |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **TESS — exoplanet transit search** | tess_exoplanets | existing run | recovered_known_planet | 4 | OK (4/4 hashes) | [report](runs/tess_exoplanets/20261221T095710Z/report.md) | [evidence](runs/tess_exoplanets/20261221T095710Z/evidence.md) | [log](runs/tess_exoplanets/20261221T095710Z/log.md) |
| **Kepler — exoplanet transit search** | kepler_exoplanets | existing run | recovered_known_planet | 6 | OK (6/6 hashes) | [report](runs/kepler_exoplanets/20261221T095732Z/report.md) | [evidence](runs/kepler_exoplanets/20261221T095732Z/evidence.md) | [log](runs/kepler_exoplanets/20261221T095732Z/log.md) |
| **JWST — exoplanet atmosphere follow-up** | jwst_followup | existing run | co2_band_detected_characterisation_of_known_planet | 24 | OK (19/24 hashes) | [report](runs/jwst_followup/20261221T095750Z/report.md) | [evidence](runs/jwst_followup/20261221T095750Z/evidence.md) | [log](runs/jwst_followup/20261221T095750Z/log.md) |
| **Rubin/LSST — asteroid cross-match & light curves** | rubin_asteroids | existing run | verified_known_solar_system_objects | 32 | OK (32/32 hashes) | [report](runs/rubin_asteroids/20261221T095757Z/report.md) | [evidence](runs/rubin_asteroids/20261221T095757Z/evidence.md) | [log](runs/rubin_asteroids/20261221T095757Z/log.md) |
| **Legacy Survey — known-object cross-match & imaging triage** | legacysurvey_asteroids | existing run | host_identified_in_dr10_saturated_photometry_approximate_dilution_negligible; non_detection_below_expected_brightness; cutout_unavailable_outside_dr10; non_detection_e… | 36 | OK (36/36 hashes) | [report](runs/legacysurvey_asteroids/20261221T095826Z/report.md) | [evidence](runs/legacysurvey_asteroids/20261221T095826Z/evidence.md) | [log](runs/legacysurvey_asteroids/20261221T095826Z/log.md) |
| **DESI — spectra, redshifts & cross-match** | desi_spectra | existing run | consistent; detected; broad (>=1000 km/s); star-forming-like (low [N II]/H-alpha); no strong emission; no_known_exoplanet_host_in_tile | 21 | OK (21/21 hashes) | [report](runs/desi_spectra/20261221T100714Z/report.md) | [evidence](runs/desi_spectra/20261221T100714Z/evidence.md) | [log](runs/desi_spectra/20261221T100714Z/log.md) |
| **Gaia — astrometric companion indicators & asteroid astrometry** | gaia_astrometry | existing run | — | 22 | OK (22/22 hashes) | [report](runs/gaia_astrometry/20261221T100743Z/report.md) | [evidence](runs/gaia_astrometry/20261221T100743Z/evidence.md) | [log](runs/gaia_astrometry/20261221T100743Z/log.md) |
| **Hipparcos–Gaia — proper-motion anomalies** | hipparcos_astrometry | existing run | screening_of_known_hosts_acceleration_candidates_no_new_discoveries | 22 | OK (22/22 hashes) | [report](runs/hipparcos_astrometry/20261221T100903Z/report.md) | [evidence](runs/hipparcos_astrometry/20261221T100903Z/evidence.md) | [log](runs/hipparcos_astrometry/20261221T100903Z/log.md) |
| **Cross-match hub — object dossiers & candidate ledger** | crossmatch_hub | existing run | dossiers_built_and_ledger_aggregated | 17 | OK (17/17 hashes) | [report](runs/crossmatch_hub/20261221T101816Z/report.md) | [evidence](runs/crossmatch_hub/20261221T101816Z/evidence.md) | [log](runs/crossmatch_hub/20261221T101816Z/log.md) |

## One-line findings (from each latest report summary)

- **TESS — exoplanet transit search** (`runs/tess_exoplanets/20261221T095710Z`): A blind Box Least Squares search of the public TESS SPOC 2-minute light curve for TIC 261136679 (sector 89, 20250 clean cadences) recovers a periodic transit signal at **P = 6.268315 d** with depth **270.9 +/- 4.3 ppm** and duration **2.88 h**. This matches the NASA Exoplanet Archive entry for the confirmed planet **pi Men c** (P = 6.267823 d, depth = 267.6 ppm, TOI 144.01, disposition CP) to +79 ppm in period and the mid-transit epoch matches the archive ephemeris to +0.01 h. The odd-even depth difference is 2.18 sigma (no evidence for alternating depths), and the phase-0.5 secondary check gives 14.7 ppm at 3.08 sigma — marginal shallow dip (5.4% of primary, 3.08 sigma), i.e. no stellar-…
- **Kepler — exoplanet transit search** (`runs/kepler_exoplanets/20261221T095732Z`): A blind Box Least Squares search of the public Kepler long-cadence PDCSAP light curve for KIC 10666592 (Quarter 2, 2037 clean cadences, baseline 84.2 d) recovers a periodic transit signal at **P = 2.204604 d** with a BLS box depth of **5902.9 ppm** (mean in-transit depth 5947.5 +/- 2.1 ppm), duration **3.60 h** and depth SNR **2729**. This matches the NASA Exoplanet Archive entry for the confirmed planet **HAT-P-7 b** (= Kepler-2 b, KOI K00002.01; P = 2.204740 d, depth = 6000.0 ppm, duration = 3.882 h): the period agrees to **-62 ppm**, the depth to **99.1%** of the archive value, the radius to **16.82 R_earth** (archive 16.92559 R_earth) and the mid-transit epoch matches the archive ephe…
- **JWST — exoplanet atmosphere follow-up** (`runs/jwst_followup/20261221T095750Z`): Four published reductions of the JWST NIRSpec PRISM transmission spectrum of the known hot Jupiter **WASP-39 b** (Zenodo 6959427; ERS programme 1366) all show a ~1,000 ppm absorption bump at **4.2-4.4 μm**. In the combined spectrum the CO2 band depth is **1,035 ± 61 ppm** above the adjacent continuum (3.9-4.1 + 4.5-4.7 μm), a **17.0σ** excess with the conservative correlated-reduction error; the individual reductions give 920-1052 ppm (14.3-19.7σ). A published remove-one-gas model comparison on the FIREFLY reduction over 3.7-4.9 μm gives **χ² = 85.02** for the full ScCHIMERA model versus **χ² = 873.24** for the same model without CO2 (N = 51): **Δχ² = 788.2 (≈28.1σ), ΔBIC = 788.2**, stron…
- **Rubin/LSST — asteroid cross-match & light curves** (`runs/rubin_asteroids/20261221T095757Z`): We analysed **5 known Solar System objects** selected deterministically from the Fink/LSST SSoFT table (79,027 rows, SSoFT version 202612) using **437 real Rubin difference-image detections** from the public Fink SSO endpoint. Every object's identity was independently confirmed against JPL SBDB and the MPC archive (**5/5 fully verified**). Compared with JPL Horizons topocentric ephemerides at the exact exposure epochs (TAI→UTC 37 s applied), the astrometric O−C residuals have median separations of **0.051–0.084 arcsec** (per-target RMS 0.060–0.095 arcsec, worst single detection 0.269 arcsec). H-G phase curves were fitted for **5/5** targets. In each target's reference band (r, or the best…
- **Legacy Survey — known-object cross-match & imaging triage** (`runs/legacysurvey_asteroids/20261221T095826Z`): **Part A - WASP-39.** The Legacy Survey DR10 Tractor catalog contains the host of WASP-39 b as ls_id 10995442468783549 in brick 2174m035, 0.009 arcsec from the NASA Exoplanet Archive position, with Tractor mag_g/r/i/z = 12.489/12.010/11.889/11.887. It is exactly Gaia DR3 source 3643098875168270592 (separation ~1e-10 arcsec in the x1p5 table; the Tractor row carries Gaia astrometry), Gaia G = 11.881, parallax 4.643 +/- 0.014 mas, RUWE 1.059. The host is saturated and mostly masked in the DR10 coadds (fracmasked_r = 0.96, rchisq_r = 28.7; the cutout's masked core is filled with 10 nanomaggies), so its Tractor magnitudes are approximate. Only 4 Tractor neighbours lie within 15 arcsec (closes…
- **DESI — spectra, redshifts & cross-match** (`runs/desi_spectra/20261221T100714Z`): Extracted and independently checked the DESI DR1 spectra of three high-confidence tile-1 targets selected from Redrock (ZWARN=0, largest DELTACHI2): a QSO, a galaxy and a star. Line verification verdicts: QSO 39627805360656681 (QSO, z=2.2524): consistent; GALAXY 39627817440251136 (GALAXY, z=0.3700): consistent; STAR 39627811400452228 (STAR, z=-0.0002): consistent. **QSO** TARGETID 39627805360656681 (z=2.2524) shows the QSO diagnostic lines Ly-alpha 1216 at 3954 Å (SNR 20.6, FWHM≈593 km/s), C IV 1549 at 5040 Å (SNR 54.4, FWHM≈3112 km/s), C III] 1909 at 6208 Å (SNR 5.9, FWHM≈169 km/s), Mg II 2798 at 9103 Å (SNR 10.5, FWHM≈136 km/s). **GALAXY** TARGETID 39627817440251136 (z=0.3700) shows [O …
- **Gaia — astrometric companion indicators & asteroid astrometry** (`runs/gaia_astrometry/20261221T100743Z`): We screened **16 of 16** bright known exoplanet hosts in Gaia DR3 and compared **128 Gaia observations of (433) Eros** with JPL Horizons. **Finding 1 (hosts):** 7 hosts have RUWE > 1.4 (HD 162020, HD 81040, HR 8799, bet Pic, gam Cep, iot Dra, ups And), 3 hosts have a Gaia DR3 non-single-star two-body solution (HD 142, HD 162020, HD 81040), and their union selects 8 hosts. All 16 hosts exceed the 5σ astrometric excess-noise threshold because bright stars have tiny formal errors; RUWE and NSS solutions are the discriminating indicators. The hot-Jupiter hosts 51 Peg, tau Boo, HD 209458 and HD 189733 have RUWE = 0.87-1.06 and no NSS solution, as expected because Gaia is insensitive to short-p…
- **Hipparcos–Gaia — proper-motion anomalies** (`runs/hipparcos_astrometry/20261221T100903Z`): We paired Hipparcos-2 (J1991.25) with Gaia DR3 (J2016.0) astrometry for **15 bright, well-known exoplanet hosts**. **15** have a Hipparcos-2 counterpart and **14** have a usable Gaia DR3 five-parameter solution, giving a **24.75-yr** baseline. Using the simplified proper-motion-anomaly statistics defined below (flag threshold: 2D chi >= 4σ or any component >= 4σ), **8 of 14 hosts are flagged as acceleration candidates**: **gam Cep** (111.0σ), **tau Boo** (101.8σ), **HD 206893** (21.3σ), **HD 39091** (9.2σ), **eps Eri** (7.4σ), **HR 8799** (7.1σ), **bet Pic** (6.2σ), **ups And** (4.3σ). 7 reach the strong tier (>= 5σ). The strongest anomalies are tau Boo (consistent with its massive hot Ju…
- **Cross-match hub — object dossiers & candidate ledger** (`runs/crossmatch_hub/20261221T101816Z`): The hub built **2 object dossiers** and the **master candidate ledger** in one run, recording **17 evidence items** across 10 sources.  **1. WASP-39 b / WASP-39** (RA 217.3266477, Dec -3.4444994; 20 arcsec cone). NASA Exoplanet Archive: WASP-39 b (0.000"). Gaia DR3: 3643098875168270592 (0.009"). Hipparcos-2: empty. Legacy Survey DR10: 10995442468783549 (0.009"). Fink alerts: empty. MAST: 777 observations (HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5). DESI: not queried.  **2. (433) Eros** (Amor-class NEO; SBDB: 433 Eros). Horizons at 2026-12-01T00:00 UTC: 2026-Dec-01 00:00 (0.000"). MPC: 21,303 OBS80 observation lines. Fink SSO: empty. Field context at the Horizons position (20 arcsec…

## Artifacts (plots and derived tables)

- `runs/tess_exoplanets/20261221T095710Z/artifacts/lightcurve_folded.png`
- `runs/kepler_exoplanets/20261221T095732Z/artifacts/lightcurve_folded.png`
- `runs/rubin_asteroids/20261221T095757Z/artifacts/lightcurve_phase_residuals.png`
- `runs/legacysurvey_asteroids/20261221T095826Z/artifacts/wasp39_cutout.png`
- `runs/legacysurvey_asteroids/20261221T095826Z/artifacts/eros_track_and_cutouts.png`
- `runs/desi_spectra/20261221T100714Z/artifacts/desi_spectra.png`
- `runs/gaia_astrometry/20261221T100743Z/artifacts/gaia_host_indicators.png`
- `runs/gaia_astrometry/20261221T100743Z/artifacts/gaia_sso_residuals.png`
- `runs/hipparcos_astrometry/20261221T100903Z/artifacts/hipparcos_gaia_pma.png`
- `runs/hipparcos_astrometry/20261221T100903Z/artifacts/hipparcos_gaia_pma.csv`
- `runs/crossmatch_hub/20261221T101816Z/report.md`
- `runs/crossmatch_hub/20261221T101816Z/evidence.md`
- `runs/crossmatch_hub/20261221T101816Z/log.md`
- `runs/crossmatch_hub/20261221T101816Z/candidate_ledger.md`
- `runs/crossmatch_hub/20261221T101816Z/reports/candidate_ledger.md`

## Verification

`python scripts/verify_evidence.py` re-hashes every evidence file in every run. The table above reports the verification of each project's latest run.

## Reproduction

```bash
pip install -r requirements.txt
python run_all.py              # run every project live
python run_all.py --offline    # rerun everything from the HTTP cache
python scripts/verify_evidence.py
python -m pytest tests projects -q
```
