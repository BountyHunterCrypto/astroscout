# Rubin/LSST Solar System objects — Fink light curves, JPL/MPC cross-match, (O−C) astrometric residuals and H-G phase curves

**Project:** `rubin_asteroids` · **Run:** `runs/rubin_asteroids/20261221T095757Z` · **Generated (UTC):** 2026-12-21T14:53:24Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

We analysed **5 known Solar System objects** selected deterministically from the Fink/LSST SSoFT table (79,027 rows, SSoFT version 202612) using **437 real Rubin difference-image detections** from the public Fink SSO endpoint. Every object's identity was independently confirmed against JPL SBDB and the MPC archive (**5/5 fully verified**). Compared with JPL Horizons topocentric ephemerides at the exact exposure epochs (TAI→UTC 37 s applied), the astrometric O−C residuals have median separations of **0.051–0.084 arcsec** (per-target RMS 0.060–0.095 arcsec, worst single detection 0.269 arcsec). H-G phase curves were fitted for **5/5** targets. In each target's reference band (r, or the best-sampled band where r has too few points: i, r), the fitted LSST absolute magnitude agrees with Fink's SSoFT value within **0.037 mag** (joint multi-band fits with a shared G: within 0.330 mag; the largest joint-fit offsets occur where the shared G differs from the per-band G or the photometric scatter is large). JPL SBDB V-band H differs from the fitted H_ref by -0.80 to -0.21 mag, which includes the V−r colour term. **These are known objects already associated by Rubin Solar System Processing; no new object or discovery is claimed.**

## Findings at a glance

| Target (SSoFT) | No. | Det. | Arc (d) | Phase α (deg) | O−C median (″) | O−C RMS (″) | O−C max (″) | H fit (band) | G fit | SSoFT H_r / G_r | SBDB H (V) | Cross-match |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 | 470000 | 53 | 138.6 | 21.2–32.9 | 0.084 | 0.095 | 0.216 | 17.944 ± 0.006 (i, single) | 0.00 | 18.455 / 0.13 | 18.74 | verified_known_object |
| 2003 BU55 | 174505 | 104 | 54.0 | 12.5–19.0 | 0.051 | 0.067 | 0.269 | 13.981 ± 0.001 (r, single) | 0.02 | 13.954 / 0.00 | 14.35 | verified_known_object |
| 2010 LD94 | 833837 | 84 | 51.0 | 11.2–16.9 | 0.074 | 0.092 | 0.254 | 16.272 ± 0.012 (r, single) | 0.00 | 16.263 / 0.00 | 16.62 | verified_known_object |
| 2001 ON57 | 249834 | 98 | 45.0 | 13.5–20.1 | 0.052 | 0.060 | 0.163 | 15.873 ± 0.005 (r, single) | 0.00 | 15.878 / 0.00 | 16.26 | verified_known_object |
| 2001 TB192 | 252444 | 98 | 45.0 | 12.6–18.2 | 0.051 | 0.065 | 0.182 | 15.798 ± 0.004 (r, single) | 0.34 | 15.762 / 0.22 | 15.88 | verified_known_object |

## Scope: independent verification of known objects, not a discovery

- **What this is.** Rubin's Solar System Processing (SSP) associates difference-image detections (diaSources) with known orbits and Fink republishes them through `/api/v1/sso`. This pipeline starts from those already-associated detections and asks an independent question: do they agree with external archives (JPL SBDB, MPC) and with an independent ephemeris and phase-curve model (JPL Horizons, H-G fit)?
- **What this is not.** No new Solar System object is discovered or claimed. The `/api/v1/sso` endpoint returns only objects already matched to a known designation; unassociated alerts are a different data product.
- **Why it is still useful.** It validates the Rubin→Fink→SSP chain end to end on real data (astrometry at the ~0.05 arcsec level, photometry at the ~0.01–0.02 mag level), establishes the conventions needed to work with Rubin SSO data (nJy fluxes, TAI timestamps, schema-prefixed columns, band-in-value), and exercises the evidence standard on live astronomy APIs. It is the necessary calibration before attempting unassociated-alert triage.

## Target selection from Fink SSoFT

Source table: `https://api.lsst.fink-portal.org/api/v1/ssoft` with `output-format=json&columns=sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase` — 79,027 rows, 11.44 MB (evidence [EV-RUBIN-0002](https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase); schema [EV-RUBIN-0001](https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True)). Counts: 78,606 rows with a name, 23,409 with H_r, 19,134 numbered, 244 with n_obs >= 50, 141 also spanning >= 5.0 deg in phase angle, 141 eligible; the 5 with the largest `last_jd` were selected.

| # | SSoFT name | IAU no. | last_jd | last date (UTC) | H_r (SSoFT) | n_obs | Phase range (deg) | Span (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2006 KC102 | 470000 | 2461357.5292 | 2026-11-13 | 18.455 | 53 | 21.22–32.89 | 11.67 |
| 2 | 2003 BU55 | 174505 | 2461189.5330 | 2026-05-29 | 13.954 | 104 | 12.52–18.99 | 6.46 |
| 3 | 2010 LD94 | 833837 | 2461186.4795 | 2026-05-25 | 16.263 | 84 | 11.21–16.93 | 5.72 |
| 4 | 2001 ON57 | 249834 | 2461180.4992 | 2026-05-19 | 15.878 | 98 | 13.48–20.07 | 6.58 |
| 5 | 2001 TB192 | 252444 | 2461180.4992 | 2026-05-19 | 15.762 | 98 | 12.58–18.16 | 5.58 |

**Criteria.** {"non_empty_sso_name": true, "non_null_H_r": true, "plausible_H_r_range": [5.0, 25.0], "numbered_object": true, "min_n_obs": 50, "min_phase_span_deg": 5.0, "sort": "last_jd descending, then n_obs descending, then sso_name ascending", "n_targets": 5}

**Why these cuts.** Requiring an IAU number makes SBDB/MPC/Horizons resolution unambiguous; a non-null H_r gives an SSoFT reference value; n_obs >= 50 gives enough photometric points for per-band fits; and a phase-angle span >= 5 deg is the minimum needed to constrain the H-G slope G rather than only the overall brightness. `last_jd` descending favours objects Rubin observed most recently.

## Rubin/Fink light curves

| Target | Detections | Valid phot. | Bands (N) | MJD (TAI) range | Arc (d) | AB mag range | Median σ_m (mag) | Flux column | Fink eph. columns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 (470000) | 53 | 53 | i:46, r:2, z:5 | 61218.39–61357.03 | 138.6 | 21.33–22.16 | 0.046 | r:psfFlux | yes |
| 2003 BU55 (174505) | 104 | 104 | g:12, i:18, r:21, u:32, z:21 | 61135.00–61189.03 | 54.0 | 19.02–22.39 | 0.009 | r:psfFlux | yes |
| 2010 LD94 (833837) | 84 | 84 | g:20, i:25, r:21, z:18 | 61135.00–61185.98 | 51.0 | 21.61–23.43 | 0.068 | r:psfFlux | yes |
| 2001 ON57 (249834) | 98 | 98 | g:24, i:28, r:19, u:3, z:24 | 61135.00–61180.00 | 45.0 | 20.64–23.24 | 0.027 | r:psfFlux | yes |
| 2001 TB192 (252444) | 98 | 98 | g:24, i:25, r:23, u:2, z:24 | 61135.00–61180.00 | 45.0 | 20.47–23.18 | 0.027 | r:psfFlux | yes |

**What the Fink SSO records contain (determined empirically).** Each record is a flat dictionary with 151 columns (target-dependent). Every Rubin/LSST field carries the schema prefix `r:` (`r:psfFlux`, `r:psfFluxErr`, `r:apFlux`, `r:midpointMjdTai`, `r:ra`, `r:dec`, `r:designation`, `r:band`, ...) and Fink adds `f:sso_name`. **The prefix is not the filter band**: the physical filter is the *value* of `r:band` (`u`, `g`, `r`, `i`, `z`, `y`), which is why a record can begin with `r:` while its band is `g` or `i`. The standard response (no `withEphem` flag needed) already includes Miriade-style ephemeris columns per detection: `r:phaseAngle` (deg), `r:helioRange` (r, au), `r:topoRange` (Δ, au), `r:ephRa`, `r:ephDec` and `r:ephOffset` (arcsec). We use `psfFlux`/`psfFluxErr` (point-source optimal for moving objects; all flags false for these targets) and convert to AB magnitudes with m = −2.5 log10(F_nJy) + 31.4.

**Photometric quality.** Median formal magnitude errors range from 0.009 to 0.068 mag across the sample, while the per-band scatter around the H-G phase curve (single-band fits) ranges from 0.012 to 0.281 mag rms: formal psfFlux errors underestimate the true dispersion, especially for the fainter objects. The fit RMS is quoted for that reason. Fink's SSoFT per-object rows (evidence links below) carry Fink's own fit diagnostics for comparison.

**Per-target Fink SSO evidence:** 2006 KC102 EV-RUBIN-0004 · 2003 BU55 EV-RUBIN-0010 · 2010 LD94 EV-RUBIN-0016 · 2001 ON57 EV-RUBIN-0022 · 2001 TB192 EV-RUBIN-0028.

## Independent cross-match: Fink ↔ JPL SBDB ↔ MPC

| Target | Fink designation | SBDB fullname | Class | H (V) | D (km) | Albedo | SBDB n_obs | MPC lines | MPC date range | Packed no. / stem matches | MPC X05 lines | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 (470000) | 2006 KC102 | 470000 (2006 KC102) | Main-belt Asteroid | 18.74 | — | — | 153 | 191 | 2006 05 23.35399 → 2026 10 01.414282 | 191 / 71 | 0 | verified_known_object |
| 2003 BU55 (174505) | 2003 BU55 | 174505 (2003 BU55) | Main-belt Asteroid | 14.35 | 4.636 | 0.226 | 1916 | 1581 | 1999 09 08.34436 → 2026 05 14.171763 | 1581 / 107 | 0 | verified_known_object |
| 2010 LD94 (833837) | 2010 LD94 | 833837 (2010 LD94) | Main-belt Asteroid | 16.62 | — | — | 93 | 108 | 2009 01 26.47605 → 2026 03 15.583634 | 0 / 64 | 0 | verified_known_object |
| 2001 ON57 (249834) | 2001 ON57 | 249834 (2001 ON57) | Main-belt Asteroid | 16.26 | — | — | 515 | 518 | 2001 07 16.42925 → 2026 03 12.236786 | 518 / 58 | 0 | verified_known_object |
| 2001 TB192 (252444) | 2001 TB192 | 252444 (2001 TB192) | Main-belt Asteroid | 15.88 | 2.002 | 0.305 | 830 | 850 | 2001 10 14.32841 → 2026 04 19.311641 | 850 / 162 | 0 | verified_known_object |

**Checks performed for every target** (full detail in `results.json` → `targets[].crossmatch.checks`): `fink_designation_equals_ssoft_name`, `fink_sso_name_equals_ssoft_name`, `sbdb_des_equals_ssoft_number`, `sbdb_fullname_contains_ssoft_name`, `mpc_packed_number_matches` (packed IAU number, e.g. 174505 → `H4505`), `mpc_provisional_stem_matches` (century+year+half-month token, e.g. 2003 BU55 → `K03B`; used for numbers ≥ 620000 whose extended packing is not implemented) and `mpc_first_date_matches_sbdb_first_obs`. A target is `verified_known_object` when Fink, SBDB and/or MPC agree with no contradiction.

**MPC X05 (Rubin) lines.** None of the MPC get-obs responses contains observatory code X05 (Rubin Observatory). The public MPC archive therefore does not yet mirror Rubin's SSP astrometry for these objects (or it is submitted under a different route); the MPC cross-match rests on the packed designations and on the earliest observation dates agreeing with SBDB. This is a statement about archive coverage, not about data quality.

**Evidence:** 2006 KC102: SBDB EV-RUBIN-0005, MPC EV-RUBIN-0006 · 2003 BU55: SBDB EV-RUBIN-0011, MPC EV-RUBIN-0012 · 2010 LD94: SBDB EV-RUBIN-0017, MPC EV-RUBIN-0018 · 2001 ON57: SBDB EV-RUBIN-0023, MPC EV-RUBIN-0024 · 2001 TB192: SBDB EV-RUBIN-0029, MPC EV-RUBIN-0030.

## Astrometric residuals: Rubin observed minus JPL Horizons predicted

| Target | N | Median (″) | RMS (″) | Max (″) | Med ΔRA·cosδ (″) | Med ΔDec (″) | RMS ΔRA·cosδ (″) | RMS ΔDec (″) | Fink ephOffset median / RMS (″) | Max \|Δα\| vs Fink (deg) | Max \|ΔΔ\| vs Fink (au) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 (470000) | 53 | 0.084 | 0.095 | 0.216 | -0.018 | +0.063 | 0.056 | 0.076 | 0.065 / 0.081 | 0.0076 | 0.000000 |
| 2003 BU55 (174505) | 104 | 0.051 | 0.067 | 0.269 | +0.020 | -0.010 | 0.053 | 0.041 | 0.019 / 0.043 | 0.0069 | 0.000000 |
| 2010 LD94 (833837) | 84 | 0.074 | 0.092 | 0.254 | -0.023 | -0.025 | 0.064 | 0.067 | 0.054 / 0.076 | 0.0067 | 0.000000 |
| 2001 ON57 (249834) | 98 | 0.052 | 0.060 | 0.163 | +0.006 | +0.001 | 0.047 | 0.037 | 0.029 / 0.038 | 0.0070 | 0.000000 |
| 2001 TB192 (252444) | 98 | 0.051 | 0.065 | 0.182 | -0.007 | +0.003 | 0.051 | 0.039 | 0.021 / 0.038 | 0.0069 | 0.000000 |

**Method.** JPL Horizons observer ephemerides (`QUANTITIES=1,20,24`, `CSV_FORMAT=YES`) were requested with `TLIST` at every detection epoch, from `CENTER='X05@399'` — the Simonyi Survey Telescope at Rubin Observatory (topocentric; geocentric predictions would leave up to ~1–4 arcsec of parallax). `R.A._(ICRF)` is printed in hours (multiplied by 15), `DEC__(ICRF)` in degrees; `delta` is the topocentric range in au and `S-T-O` the Sun-Target-Observer phase angle (deg). Rubin `midpointMjdTai` is in **TAI**; we convert to UTC with JD_UTC = midpointMjdTai + 2400000.5 − 37/86400 before building TLIST. Horizons caps TLIST at ~80 epochs per call, so requests are batched at 60 epochs and the parsed epochs are checked against the requested ones (< 1 s).

**Time-scale check (evidence [EV-RUBIN-0008](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894766+2461218.895244+2461218.924693+2461218.925180+2461219.899701+2461219.913098+2461221.867019+2461221.896787+2461233.849767+2461233.850218+2461233.878877+2461233.879322+2461343.565941+2461350.547072+2461350.547527+2461350.548413+2461350.548860+2461354.521173+2461355.663475+2461356.524163%27)).** For 2006 KC102 (first 20 epochs) we repeated the Horizons query treating `midpointMjdTai` as if it were UTC: median O−C = 0.303 arcsec and RMS 0.371 arcsec, versus median 0.080 arcsec and RMS 0.086 arcsec after subtracting TAI−UTC = 37 s. The along-track shift from 37 s of motion is tens of milliarcseconds and, more importantly, changes sign as the object's apparent motion reverses; applying the time-scale correction is mandatory for sub-0.1 arcsec work.

**Reading the numbers.** Sub-arcsecond median residuals of a few tens of milliarcseconds mean the Rubin positions agree with the JPL orbit of the same object; the per-detection formal Rubin astrometric errors are ~1–40 mas. The residuals are not identical to Fink's `r:ephOffset` because Fink uses its own ephemeris (Miriade-style) and matching orbit; the ratio (quoted in `results.json` as `median_sep_over_fink_eph_offset`) is a useful diagnostic of how tightly SSP matched detections to its own prediction.

## H-G phase curves and absolute magnitudes

| Target | N phot | α range (deg) | α span (deg) | Fit? | Ref band | Joint G (1σ grid) | H_ref joint ± (mag) | H_ref single ± (mag) | G single | SSoFT H_ref ± | Δ joint−SSoFT | Δ single−SSoFT | SBDB H (V) | Δ joint−H_V |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 (470000) | 53 | 21.22–32.89 | 11.67 | yes | i | 0.00 (0.00–0.00) | 17.944 ± 0.006 | 17.944 ± 0.006 | 0.00 | 17.929 (err n/a) | +0.015 | +0.015 | 18.74 | -0.796 |
| 2003 BU55 (174505) | 104 | 12.52–18.99 | 6.46 | yes | r | 0.01 (0.01–0.02) | 13.968 ± 0.001 | 13.981 ± 0.001 | 0.02 | 13.954 ± 0.105 | +0.014 | +0.027 | 14.35 | -0.382 |
| 2010 LD94 (833837) | 84 | 11.21–16.93 | 5.72 | yes | r | 0.00 (0.00–0.04) | 16.272 ± 0.012 | 16.272 ± 0.012 | 0.00 | 16.263 ± 0.281 | +0.009 | +0.009 | 16.62 | -0.348 |
| 2001 ON57 (249834) | 98 | 13.48–20.07 | 6.58 | yes | r | 0.14 (0.12–0.16) | 16.051 ± 0.005 | 15.873 ± 0.005 | 0.00 | 15.878 ± 0.199 | +0.173 | -0.005 | 16.26 | -0.209 |
| 2001 TB192 (252444) | 98 | 12.58–18.16 | 5.58 | yes | r | 0.00 (0.00–0.01) | 15.432 ± 0.004 | 15.798 ± 0.004 | 0.34 | 15.762 ± 0.741 | -0.330 | +0.037 | 15.88 | -0.448 |

**Method.** Fluxes (psfFlux, nJy) → AB magnitude m = −2.5 log10(F) + 31.4 with σ_m = 1.0857 σ_F/F. Reduced magnitude m_red = m − 5 log10(r·Δ) using Fink's per-detection `r:helioRange` (r) and `r:topoRange` (Δ) and phase angle `r:phaseAngle` (α), which agree with Horizons to the level quoted in the residual table. Bowell et al. (1989) H-G: Φ1 = exp(−3.33 tan(α/2)^0.63), Φ2 = exp(−1.87 tan(α/2)^1.22), m_red = H − 2.5 log10((1−G)Φ1 + GΦ2). For each trial G in [0, 1] (step 0.01) H is solved by inverse-variance weighted least squares (closed form) and the G with minimum χ² is adopted; the 1σ G interval is the grid with χ² ≤ χ²_min + 1. The **joint multi-band fit** uses one shared G and a free H per band, which constrains G with all detections while allowing the asteroid's colour offsets; the **single-band fit** uses only the reference band (r, or the best-sampled band when r has too few points). Fits are attempted only with ≥ 5 valid detections spanning > 5 deg in phase angle.

**Per-band comparison (joint H vs single-band H vs SSoFT H_band).**

| Target | Band | N | H joint ± | H single ± | G single | χ²_red single | RMS single (mag) | SSoFT H_band | SSoFT err_H | SSoFT G_band | Δ joint−SSoFT | Δ single−SSoFT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 KC102 | i | 46 | 17.944 ± 0.006 | 17.944 ± 0.006 | 0.00 | 8.10 | 0.104 | 17.929 | n/a | n/a | +0.015 | +0.015 |
| 2006 KC102 | r | 2 | 18.202 ± 0.019 | — | — | — | — | 18.455 | 1.03e+05 | 0.132 | -0.253 | — |
| 2006 KC102 | z | 5 | 18.126 ± 0.029 | 18.148 ± 0.029 | 0.01 | 9.79 | 0.208 | 18.159 | n/a | n/a | -0.033 | -0.011 |
| 2003 BU55 | g | 12 | 14.648 ± 0.003 | 14.635 ± 0.003 | 0.00 | 2.81 | 0.012 | 14.630 | n/a | 1.64e-19 | +0.018 | +0.005 |
| 2003 BU55 | i | 18 | 13.720 ± 0.002 | 13.720 ± 0.002 | 0.01 | 5.42 | 0.016 | 13.704 | n/a | n/a | +0.016 | +0.016 |
| 2003 BU55 | r | 21 | 13.968 ± 0.001 | 13.981 ± 0.001 | 0.02 | 9.48 | 0.021 | 13.954 | 0.105 | 0 | +0.014 | +0.027 |
| 2003 BU55 | u | 32 | 16.301 ± 0.011 | — | — | — | — | 16.294 | n/a | n/a | +0.007 | — |
| 2003 BU55 | z | 21 | 13.642 ± 0.002 | 13.680 ± 0.002 | 0.04 | 7.04 | 0.024 | 13.691 | n/a | n/a | -0.048 | -0.011 |
| 2010 LD94 | g | 20 | 16.736 ± 0.013 | 16.883 ± 0.013 | 0.13 | 4.28 | 0.138 | 16.858 | n/a | 0.0739 | -0.121 | +0.025 |
| 2010 LD94 | i | 25 | 16.079 ± 0.012 | 16.135 ± 0.012 | 0.05 | 5.46 | 0.148 | 16.225 | n/a | n/a | -0.146 | -0.090 |
| 2010 LD94 | r | 21 | 16.272 ± 0.012 | 16.272 ± 0.012 | 0.00 | 4.80 | 0.103 | 16.263 | 0.281 | 4.31e-34 | +0.009 | +0.009 |
| 2010 LD94 | z | 18 | 15.938 ± 0.021 | 16.202 ± 0.021 | 0.25 | 2.37 | 0.140 | 16.450 | n/a | n/a | -0.512 | -0.248 |
| 2001 ON57 | g | 24 | 16.543 ± 0.005 | 16.631 ± 0.005 | 0.22 | 6.90 | 0.074 | 16.690 | n/a | 0.27 | -0.148 | -0.059 |
| 2001 ON57 | i | 28 | 15.796 ± 0.004 | 16.125 ± 0.004 | 0.48 | 7.89 | 0.065 | 16.187 | n/a | n/a | -0.391 | -0.063 |
| 2001 ON57 | r | 19 | 16.051 ± 0.005 | 15.873 ± 0.005 | 0.00 | 17.84 | 0.088 | 15.878 | 0.199 | 1.33e-24 | +0.173 | -0.005 |
| 2001 ON57 | u | 3 | 17.996 ± 0.070 | — | — | — | — | 18.098 | n/a | n/a | -0.102 | — |
| 2001 ON57 | z | 24 | 15.901 ± 0.008 | 15.730 ± 0.008 | 0.00 | 6.77 | 0.094 | 15.734 | n/a | n/a | +0.167 | -0.004 |
| 2001 TB192 | g | 24 | 16.051 ± 0.005 | 16.051 ± 0.005 | 0.00 | 57.44 | 0.210 | 16.103 | n/a | 0 | -0.052 | -0.052 |
| 2001 TB192 | i | 25 | 15.221 ± 0.004 | 15.221 ± 0.004 | 0.00 | 76.77 | 0.217 | 15.298 | n/a | n/a | -0.077 | -0.077 |
| 2001 TB192 | r | 23 | 15.432 ± 0.004 | 15.798 ± 0.004 | 0.34 | 133.53 | 0.275 | 15.762 | 0.741 | 0.223 | -0.330 | +0.037 |
| 2001 TB192 | u | 2 | 17.496 ± 0.093 | — | — | — | — | 17.807 | n/a | n/a | -0.311 | — |
| 2001 TB192 | z | 24 | 15.302 ± 0.008 | 15.718 ± 0.008 | 0.40 | 44.24 | 0.281 | 15.684 | n/a | n/a | -0.383 | +0.034 |

**Reading the numbers.** For bands where the single-band fit is available, its H should be close to the joint-fit H (the joint fit trades a shared G for more leverage) and both should be close to SSoFT's H for the same band. Differences of a few hundredths of a magnitude are expected because Fink uses its own flux selection, ephemerides and fit settings; for the high-scatter targets (rms 0.10–0.28 mag) the shared-G joint H can depart from SSoFT by a few tenths of a magnitude while the single-band reference H remains close. `chi2red > 1` with rms from ~0.01 to ~0.3 mag shows that formal psfFlux errors are smaller than the real photometric scatter (calibration, trailing, template residuals, rotation), so H_err values are formal lower bounds. Best-fit G at the boundary 0 or 1 means the phase slope is only weakly constrained over the observed phase-angle interval. **SBDB H is V band**: the offset H_r − H_V is dominated by the asteroid's V − r colour (plus any G difference between Fink's fit and the H value SBDB adopts) and is not an error.

## Interpretation for astronomers

- **2006 KC102 (470000)** — 53 detections in 3 bands; identity verified_known_object (SBDB: Main-belt Asteroid, MPC: 191 archived observations); O−C median 0.084″, RMS 0.095″, max 0.216″. H-G fit (joint, shared G = 0.00): H_i = 17.944 ± 0.006, single-band H_i = 17.944 ± 0.006 (G = 0.00); SSoFT H_i = 17.929 (Δ = +0.015 mag); SBDB H_V = 18.74 (H_i − H_V = -0.80 mag, colour + fit convention).
- **2003 BU55 (174505)** — 104 detections in 5 bands; identity verified_known_object (SBDB: Main-belt Asteroid, MPC: 1581 archived observations); O−C median 0.051″, RMS 0.067″, max 0.269″. H-G fit (joint, shared G = 0.01): H_r = 13.968 ± 0.001, single-band H_r = 13.981 ± 0.001 (G = 0.02); SSoFT H_r = 13.954 (Δ = +0.014 mag); SBDB H_V = 14.35 (H_r − H_V = -0.38 mag, colour + fit convention).
- **2010 LD94 (833837)** — 84 detections in 4 bands; identity verified_known_object (SBDB: Main-belt Asteroid, MPC: 108 archived observations); O−C median 0.074″, RMS 0.092″, max 0.254″. H-G fit (joint, shared G = 0.00): H_r = 16.272 ± 0.012, single-band H_r = 16.272 ± 0.012 (G = 0.00); SSoFT H_r = 16.263 (Δ = +0.009 mag); SBDB H_V = 16.62 (H_r − H_V = -0.35 mag, colour + fit convention).
- **2001 ON57 (249834)** — 98 detections in 5 bands; identity verified_known_object (SBDB: Main-belt Asteroid, MPC: 518 archived observations); O−C median 0.052″, RMS 0.060″, max 0.163″. H-G fit (joint, shared G = 0.14): H_r = 16.051 ± 0.005, single-band H_r = 15.873 ± 0.005 (G = 0.00); SSoFT H_r = 15.878 (Δ = +0.173 mag); SBDB H_V = 16.26 (H_r − H_V = -0.21 mag, colour + fit convention).
- **2001 TB192 (252444)** — 98 detections in 5 bands; identity verified_known_object (SBDB: Main-belt Asteroid, MPC: 850 archived observations); O−C median 0.051″, RMS 0.065″, max 0.182″. H-G fit (joint, shared G = 0.00): H_r = 15.432 ± 0.004, single-band H_r = 15.798 ± 0.004 (G = 0.34); SSoFT H_r = 15.762 (Δ = -0.330 mag); SBDB H_V = 15.88 (H_r − H_V = -0.45 mag, colour + fit convention).

**Notes on individual objects.**
- **2006 KC102** has only 2 r-band detection(s) (bands: {'i': 46, 'r': 2, 'z': 5}), so no single-band r fit is attempted; the primary comparison uses the i band, where the fit agrees with SSoFT H_i to +0.015 mag. SSoFT's own H_r = 18.46 (G_r = 0.132) rests on the same 2 r-band point(s) and carries a formal error of 1.03e+05 mag.
- **2006 KC102** shows large photometric scatter: joint-fit rms 0.117 mag (chi2red 8.0); single-band rms values are i 0.104, z 0.208 mag. Rotational brightness variation and/or residual systematics for a fainter object are the likely causes; G is poorly constrained, and the shared-G joint H differs from SSoFT by +0.015 mag while the single-band reference H matches to +0.015 mag.
- **2010 LD94** shows large photometric scatter: joint-fit rms 0.135 mag (chi2red 4.2); single-band rms values are g 0.138, i 0.148, r 0.103, z 0.140 mag. Rotational brightness variation and/or residual systematics for a fainter object are the likely causes; G is poorly constrained, and the shared-G joint H differs from SSoFT by +0.009 mag while the single-band reference H matches to +0.009 mag.
- **2001 ON57** shows large photometric scatter: joint-fit rms 0.083 mag (chi2red 9.6); single-band rms values are g 0.074, i 0.065, r 0.088, z 0.094 mag. Rotational brightness variation and/or residual systematics for a fainter object are the likely causes; G is poorly constrained, and the shared-G joint H differs from SSoFT by +0.173 mag while the single-band reference H matches to -0.005 mag.
- **2001 TB192** shows large photometric scatter: joint-fit rms 0.244 mag (chi2red 74.8); single-band rms values are g 0.210, i 0.217, r 0.275, z 0.281 mag. Rotational brightness variation and/or residual systematics for a fainter object are the likely causes; G is poorly constrained, and the shared-G joint H differs from SSoFT by -0.330 mag while the single-band reference H matches to +0.037 mag.

**Overall.** Across all targets the Rubin/Fink detections of these known asteroids are astrometrically consistent with independent JPL Horizons ephemerides at the tens-of-milliarcseconds level (sub-arcsecond in every case, with no large trends), and their average photometry follows asteroid H-G phase curves whose LSST absolute magnitudes reproduce Fink's SSoFT values closely in the reference band (with substantial scatter for the fainter targets). Together with the Fink↔SBDB↔MPC identity checks, this is a clean independent confirmation that the Rubin SSP associations exposed by Fink are correct for these objects. It is a validation of the data chain and of this pipeline's conventions (nJy→AB, TAI→UTC, band-in-value schema, topocentric ephemerides), not a discovery.

## Next step: unassociated alerts (described, not claimed)

This project deliberately analyses `/api/v1/sso`, which returns only detections already matched by Rubin SSP to a known designation. A natural next mode — **not implemented or claimed here** — would triage *unassociated* Rubin alerts: (1) pull alert packets or Fink `/api/v1/objects`/`/api/v1/explore`/`/api/v1/conesearch` records for SSP-unassociated moving sources; (2) group detections into same-night tracklets and fit linear motions; (3) link tracklets across nights into candidate orbits (e.g. heliocentric Gauss/attribution or a Keplerian least-squares fit); (4) test each linked tracklet against known-object ephemerides (Horizons/MPC) to reject known objects and against archival images for precovery; (5) only after a multi-night arc and orbit fit, submit to the MPC and never label single-night candidates as discoveries. AstroScout's `tracklet` and `precovery` glossary entries describe the required standard of evidence. That mode would reuse the parsing, magnitude conversion, residual and evidence machinery built here, but it is future work and no new-object claim is made by this run.

## Limitations and caveats

- **Known objects only.** Fink's `/api/v1/sso` returns detections already associated with known Solar System objects by Rubin SSP; this pipeline independently verifies those associations and makes no discovery or new-object claim.
- **Early Rubin/Fink data.** SSoFT and SSO contents are a snapshot of an actively growing survey and broker product (SSoFT version 202612 in this run); object counts, H values and coverage will change. Some SSoFT fits are based on short arcs with huge formal errors (e.g. 2006 KC102 H_r rests on 2 r-band points and has err_H_r ~ 1e5 mag).
- **Small, non-random sample.** Five recently observed, numbered, well-covered main-belt asteroids were selected deterministically; they are not a statistical sample and brighter/better-sampled objects are over-represented.
- **Photometric scatter.** Formal psfFlux errors (median 0.009–0.068 mag across these targets) underestimate the real per-band scatter (0.012–0.281 mag rms here) from calibration, trailing, template subtraction, rotational variability and band-dependent systematics; chi2red > 1 and quoted H_err values are formal lower bounds. The AB zero point is taken as 31.4 instead of 31.4086 (0.009 mag).
- **Band-prefix schema.** Fink SSO columns are prefixed 'r:' regardless of filter; the physical band is the value of `r:band`. Code that reads the prefix as the band would mix filters; this pipeline parses the band value explicitly and documents the column set it observed.
- **H-G systematics.** The joint fit assumes a single G shared across LSST bands with free per-band H; single-band fits with < 5 points or < 5 deg phase span are not attempted. Best-fit G at 0 or 1 is a boundary/limit, and LSST colours mean H_r should not equal SBDB's V-band H exactly.
- **Ephemeris frame and time.** Horizons predictions are topocentric at X05 in ICRF astrometric RA/Dec and use the current JPL orbit (which may already include Rubin astrometry), so residuals measure consistency rather than an independent orbit. Rubin `midpointMjdTai` is TAI and is converted to UTC with a constant 37 s offset (valid since 2017; no leap second has been added since). S-T-O differs from true phase angle by a few arcsec; Fink's phaseAngle/helioRange/topoRange are used for reduced magnitudes and cross-checked against Horizons.
- **MPC archive coverage.** The public MPC get-obs archive returned no X05 (Rubin) lines for these objects at run time, so MPC cross-matching relies on packed designations and first-observation dates; MPC counts are living values that differ from SBDB's fitted-observation counts.
- **SSoFT is not independent.** Fink's SSoFT H values come from the same Rubin detections analysed here, so agreement between our fit and SSoFT validates the implementation and Fink's product but is not an independent measurement of H.
- **Skipped targets.** Any target that failed an external query would be logged and excluded; see `skipped_targets` in `results.json` for this run.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Moller, A., Peloton, J., Ishida, E. E. O., et al. (2021). *fink, a new generation of broker for the LSST community*. Monthly Notices of the Royal Astronomical Society 501, 3272 | paper | [10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602) |
| Fink broker collaboration (2026). *Fink/LSST public REST API (objects, sources, conesearch, SSO, SSoFT)*. API documentation: https://api.lsst.fink-portal.org/ | archive | [link](https://api.lsst.fink-portal.org/) |
| NSF-DOE Vera C. Rubin Observatory (2026). *Legacy Survey of Space and Time Prompt Products: alert packets*. Rubin Observatory data release, DOI 10.71929/rubin/3020139 | data | [10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139) |
| Ivezic, Z., Kahn, S. M., Tyson, J. A., et al. (2019). *LSST: From Science Drivers to Reference Design and Anticipated Data Products*. The Astrophysical Journal 873, 111 | paper | [10.3847/1538-4357/ab042c](https://doi.org/10.3847/1538-4357/ab042c) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Small-Body Database (SBDB) and API: orbits, physical parameters and close approaches*. Service: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html | archive | [link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html) |
| Minor Planet Center (IAU) (2026). *Minor Planet Center: astrometric observations, orbits and designations of Solar System objects (get-obs API)*. Service: https://www.minorplanetcenter.net/ | archive | [link](https://www.minorplanetcenter.net/) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Horizons ephemeris system and API*. Service: https://ssd.jpl.nasa.gov/horizons/ | archive | [link](https://ssd.jpl.nasa.gov/horizons/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Rubin/LSST difference-image alerts and Solar System processing; Fink SSO and SSoFT products | Rubin Observatory 2026 (alert packets) ([10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139)); Moller et al. 2021 ([10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602)); Ivezic et al. 2019 ([10.3847/1538-4357/ab042c](https://doi.org/10.3847/1538-4357/ab042c)) |
| H-G phase-curve fitting of Rubin absolute magnitudes | Bowell et al. 1989 ([link](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)); Muinonen et al. 2010 ([10.1016/j.icarus.2010.04.003](https://doi.org/10.1016/j.icarus.2010.04.003)) |
| Observed-minus-computed astrometric residuals against JPL Horizons ephemerides | JPL Horizons ([link](https://ssd.jpl.nasa.gov/horizons/)); Minor Planet Center ([link](https://www.minorplanetcenter.net/)); JPL Small-Body Database ([link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)) |
| Independent identity verification of Fink designations against JPL SBDB and MPC observations | JPL Small-Body Database ([link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)); Minor Planet Center ([link](https://www.minorplanetcenter.net/)); Moller et al. 2021 ([10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[Vera C. Rubin Observatory](https://rubinobservatory.org/)** — NSF-DOE Vera C. Rubin Observatory
- **[Rubin alerts and brokers (Prompt Products documentation)](https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers)** — NSF-DOE Vera C. Rubin Observatory (2026), Legacy Survey of Space and Time Prompt Products: alerts · DOI: [10.71929/rubin/3020139](https://doi.org/10.71929/rubin/3020139) · API: `https://prompt-products.lsst.io/`
  - *Note:* Alerts are public; the Rubin Science Platform (PPDB, DP1/DP2 images) requires an RSP account with data rights.
- **[Fink/LSST public API](https://api.lsst.fink-portal.org/)** — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API · DOI: [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385) · API: `https://api.lsst.fink-portal.org/swagger.json`
  - *Note:* Read endpoints are public. Some endpoints are slow or return the doc string when called without required parameters; always check the response content type.
- **[Fink/LSST Solar System Object Fink Table (SSoFT)](https://api.lsst.fink-portal.org/api/v1/ssoft)** — Fink/LSST SSoFT (Fink broker) · API: `https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True`
  - *Note:* Default output format is parquet; use output-format=json or csv for small requests.
- **[Fink/LSST Solar System Object light curves](https://api.lsst.fink-portal.org/api/v1/sso)** — Fink/LSST SSO endpoint; Rubin Solar System Processing · API: `https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=<designation>&output-format=json`
- **[LSST science book paper (Ivezic et al. 2019)](https://doi.org/10.3847/1538-4357/ab042c)** — Ivezic, Z. et al. 2019, ApJ 873, 111, 'LSST: From Science Drivers to Reference Design and Anticipated Data Products' · DOI: [10.3847/1538-4357/ab042c](https://doi.org/10.3847/1538-4357/ab042c)
- **[Minor Planet Center (IAU)](https://www.minorplanetcenter.net/)** — Minor Planet Center (IAU), https://www.minorplanetcenter.net/ · API: `https://data.minorplanetcenter.net/api/get-obs`
  - *Note:* The get-obs endpoint takes a GET request with a JSON body and Content-Type: application/json: {'desigs': ['<name or number>'], 'output_format': ['OBS80']}. A plain POST returns 405.
- **[JPL Small-Body Database (SBDB) and API](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)** — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API · API: `https://ssd-api.jpl.nasa.gov/sbdb.api`
- **[JPL Horizons ephemeris system and API](https://ssd.jpl.nasa.gov/horizons/)** — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API · API: `https://ssd.jpl.nasa.gov/api/horizons.api`
  - *Note:* Use format=json; the ephemeris table sits between $$SOE and $$EOE in result. COMMAND='433' for asteroid 433; CENTER='500@399' for geocentric.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/rubin_asteroids/20261221T095757Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python -u projects/rubin_asteroids/run.py` (live run; uses the HTTP cache when a deterministic cache key is already present).
- `python -u projects/rubin_asteroids/run.py --offline --run-id <id>` re-runs entirely from cached responses under `data/cache/rubin_asteroids/`.
- `python -m pytest projects/rubin_asteroids/tests -q` runs synthetic unit tests (flux→mag, H-G fit, residuals, parsing) plus optional cached-real-data checks.
- `python scripts/verify_evidence.py` (if present) re-hashes every stored raw evidence file; each evidence record stores the exact query URL, UTC retrieval time and SHA-256.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-RUBIN-0001 — Fink/LSST SSoFT schema lists 79 columns, including sso_name, sso_number, last_jd, per-band H (H_u..H_y) and G with uncertainties, n_obs/n_days, min/max phase, chi2red, fit/status flags, astrometry statistics and the SSoFT version string.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True>
- **Query parameters:** `{"endpoint": "https://api.lsst.fink-portal.org/api/v1/ssoft", "params": {"schema": "True"}}`
- **Retrieved (UTC):** 2026-12-21T09:57:58Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0001_ssoft.bin` · 9,591 bytes · `unknown`
- **SHA-256:** `59548b499b6650090fdc765cd71c9023cfa39f4d80ec8537f5b2ee07a1432243`
- **Excerpt from the raw response:** `{"sso_name": {"type": "str", "description": "Official name or provisional designation of the SSO"}, "sso_number": {"type": "int", "description": "IAU number of the SSO"}, "last_jd": {"type": "double", "description": "Julian Date for the last detection in Fink, in UTC"}, "H_u": {"type": "double", "description": "Absolute magnitude for the LSST filter band u"}, "H_g": {"type": "double", "description": "Absolute magnitude for the LSST filter band g"}, "H_r": {"type": "double", "description": "Absolute magnitude for the LSST filter band r"}, "H_i": {"type": "double", "description": "Absolute magnitude for the LSST filter band i"}, "H_z": {"type": "double", "description": "Absolute magnitude for the LSST filter band z"}}`
- **Interpretation (why this is evidence):** The schema is the authoritative description of what SSoFT contains. It tells us which columns are safe to request (so the table download stays small), that H is tabulated per LSST band, and that SSoFT already provides its own H-G fit quality metrics (G_r, err_H_r, chi2red, min/max phase, n_obs) that we can compare our independent fit against.
- **Caveats:** The schema describes columns, not values: many rows have null H in some or all bands and the per-band fits can be poorly constrained. SSoFT is a Fink auxiliary product derived from Rubin detections and its own ephemeris fits, so it is not an independent truth reference by itself.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?schema=True>

### EV-RUBIN-0002 — Fink SSoFT selected-column extract: 79,027 objects (11.44 MB JSON) for columns sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase; 78,606 have an sso_name, 23,490 a non-null H_r and 61,880 an IAU number.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase>
- **Query parameters:** `{"columns": "sso_name,sso_number,last_jd,H_r,n_obs,min_phase,max_phase", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:57:59Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0002_ssoft.bin` · 11,437,087 bytes · `unknown`
- **SHA-256:** `7e4be10d8570cec5d902466d65f811b34c2c411f1a3dd8271038818b11249c3f`
- **Excerpt from the raw response:** `{"sso_name": "Davidcohn", "sso_number": 22675.0, "last_jd": 2461359.5251903743, "H_r": 14.0503136461, "n_obs": 8.0, "min_phase": 19.1330471039, "max_phase": 21.9530963898} ... {"sso_name": "2014 WK25", "sso_number": 557568.0, "last_jd": 2461235.7413986963, "H_r": 17.958697249, "n_obs": 6.0, "min_phase": 1.8488981724, "max_phase": 8.7687330246}`
- **Interpretation (why this is evidence):** This is the population from which targets are drawn: every object that Fink's SSoFT lists as detected in Rubin alerts, with its LSST r-band absolute magnitude H_r, number of observations, and minimum/maximum phase angle. Restricting the request to seven columns keeps the response at about 11 MB instead of the ~29 MB needed for 19 columns (and far less than the full table), while still supporting a deterministic, documented selection.
- **Caveats:** A JSON extract of ~79,000 rows is large; the raw bytes are stored once in evidence_raw/ and hashed. Rows are sorted by Fink's internal order, not by any physical quantity. Many objects have null H_r or only a handful of detections, and SSoFT H values from very short phase arcs can have huge formal uncertainties.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Clast_jd%2CH_r%2Cn_obs%2Cmin_phase%2Cmax_phase>

### EV-RUBIN-0003 — Fink SSoFT per-object row for 2006 KC102 (470000): H_r = 18.4552156588 ± 103124.5985617125, G_r = 0.1316251303, chi2red = 11.8373062994, n_obs = 53.0, phase 21.2235202789–32.8888130188 deg, mean_astrometry = 0.0714860871 arcsec, version 202612.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2006+KC102>
- **Query parameters:** `{"sso_name": "2006 KC102", "columns": "sso_name,sso_number,designation,last_jd,H_u,H_g,H_r,H_i,H_z,H_y,err_H_r,G_r,G_g,err_G_r,n_obs,n_days,min_phase,max_phase,chi2red,rms,median_error_phot,mean_astrometry,std_astrometry,fit,status,version", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:05Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0003_ssoft.bin` · 546 bytes · `unknown`
- **SHA-256:** `9d432ce539d8fb309c3ee7d676084781e7263197b4f84e61b9c6241aceae0284`
- **Excerpt from the raw response:** `{"sso_name": "2006 KC102", "sso_number": 470000.0, "designation": "2006 KC102", "last_jd": 2461357.5292146197, "H_u": null, "H_g": null, "H_r": 18.4552156588, "H_i": 17.9287212695, "H_z": 18.1590492657, "H_y": null, "err_H_r": 103124.5985617125, "G_r": 0.1316251303, "G_g": null, "err_G_r": 60767.9811568594, "n_obs": 53.0, "n_days": 138.6348768696, "min_phase": 21.2235202789, "max_phase": 32.8888130188, "chi2red": 11.8373062994, "rms": 0.1155929657, "median_error_phot": 0.0457103401, "mean_astrometry": 0.0714860871, "std_astrometry": 0.037749402, "fit": 0, "status": 2, "version": "202612"}`
- **Interpretation (why this is evidence):** This is Fink's own full record for the object: per-band H and G, formal errors, fit quality (chi2red), phase coverage and Fink's astrometric offset statistics. It provides the like-for-like comparison for our independently fitted H_r and G_r and an independent (Fink/Miriade-based) astrometric residual scale to compare with our JPL Horizons O-C residuals.
- **Caveats:** SSoFT values are produced by Fink from the same Rubin detections we analyse, so agreement with SSoFT validates our pipeline and the SSoFT product but is not an independent external measurement of H; err_H_r can be enormous when a band has very few detections.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2006+KC102>

### EV-RUBIN-0004 — Fink /api/v1/sso returns 53 Rubin difference-imaging detections for 2006 KC102 (470000) in bands {'i': 46, 'r': 2, 'z': 5} over MJD 61218.39–61357.03 (138.6 d); psfFlux used (r:psfFlux), median magnitude error 0.046 mag, phase angle 21.22–32.89 deg.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json>
- **Query parameters:** `{"n_or_d": "2006 KC102", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0004_sso.bin` · 207,834 bytes · `unknown`
- **SHA-256:** `16b96467705a48b405cfa5b6942386f5b34ee5edab625c3d9a61c23c439de384`
- **Excerpt from the raw response:** `{"n_detections": 53, "n_columns": 151, "prefixes": ["f", "r"], "band_counts": {"i": 46, "r": 2, "z": 5}, "first_detection_fields": {"r:band": "i", "r:psfFlux": 8254.409, "r:psfFluxErr": 343.95206, "r:apFlux": 7820.8613, "r:apFluxErr": 675.6362, "r:midpointMjdTai": 61357.0296428604, "r:ra": 351.992169782, "r:dec": -9.9077461771, "r:designation": "2006 KC102", "r:phaseAngle": 24.472935, "r:helioRange": 2.1037965, "r:topoRange": 1.4456306, "r:ephRa": 351.9921673698, "r:ephDec": -9.907752372, "r:ephOffset": 0.023886038}}`
- **Interpretation (why this is evidence):** These are the primary observational data: individual Rubin diaSources that Rubin Solar System Processing (via Fink) has associated with this known object. Each record carries a schema prefix 'r:' on every Rubin field, but the prefix is not the filter — the actual filter band is the value of 'r:band' (here a mix of u, g, r, i, z). psfFlux/psfFluxErr (nJy) are point-spread-function fluxes preferred for moving point sources over aperture fluxes. The same records already include Miriade-style ephemeris quantities (phaseAngle, helioRange, topoRange, ephRa/ephDec, ephOffset), which we use for reduced magnitudes and cross-check against our own JPL Horizons query.
- **Caveats:** Only detections already matched to a known object by Rubin SSP appear on this endpoint; unassociated alerts are not accessible here. Fluxes are difference-image (template-subtracted) PSF fluxes in nJy, not calibrated total magnitudes, and may be affected by trailing, template residuals or blends. midpointMjdTai is in the TAI time scale, not UTC.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json>

### EV-RUBIN-0005 — JPL SBDB: 470000 (2006 KC102) is a Main-belt Asteroid (orbit solution 21) with a = 2.2 au, e = 0.19, i = 7.02 deg, absolute magnitude H = 18.74 mag; 153 observations used, orbit RMS 0.6 arcsec, arc 6859.0 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=470000&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "470000", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T09:58:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0005_sbdb.api` · 2,182 bytes · `unknown`
- **SHA-256:** `d1e81e5dea825e685d0cd944cbbb35cfd7ad04e3daa209c40516d3f16d852062`
- **Excerpt from the raw response:** `{"fullname": "470000 (2006 KC102)", "des": "470000", "spkid": "20470000", "kind": "an", "orbit_class": "Main-belt Asteroid", "orbit_class_code": "MBA", "neo": false, "pha": false, "orbit_id": "21", "H": 18.74, "diameter_km": null, "albedo": null, "phys_par": {"H": "18.74"}, "a_au": 2.2, "e": 0.19, "i_deg": 7.02, "q_au": 1.78, "moid_au": 0.777, "n_obs_used": 153, "rms_arcsec": 0.6, "data_arc_days": 6859.0, "first_obs": "2006-05-23", "last_obs": "2025-03-03", "n_close_approaches": 0}`
- **Interpretation (why this is evidence):** JPL SBDB is an independent authoritative source for the object's identity, orbit class, orbit elements and physical parameters. Its 'fullname' and 'des' let us verify that the Fink/SSoFT designation and number refer to the same body, and its V-band H magnitude and diameter give an external sanity check on the phase-curve absolute magnitude (after accounting for the V vs LSST r-band colour difference).
- **Caveats:** SBDB H is the IAU V-band absolute magnitude from the literature/orbit solution, not an LSST r-band value; comparing it directly with H_r mixes passbands (V - r is typically ~0.2-0.4 mag for main-belt asteroids). SBDB parameters are updated as new observations arrive.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=470000&phys-par=1&ca-data=1>

### EV-RUBIN-0006 — MPC get-obs returns 191 archived OBS80 observations for 470000 (2006 KC102) from 10 observatories spanning 2006 05 23.35399 to 2026 10 01.414282; 191 lines carry packed number 'l0000', 71 carry provisional stem 'K06K'; 0 lines are from Rubin (X05).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["470000"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T09:58:11Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0006_get-obs.bin` · 15,748 bytes · `unknown`
- **SHA-256:** `2deba1c34f82aacf276f0d7ae3271b98122d366c0892f589b1e90f3def44f3be`
- **Excerpt from the raw response:** `191 lines; first: l0000K06KA2C  C2006 05 23.35399 16 33 59.55 -06 37 57.6          20.3 Vcr4004691 ; last: l0000        0C2026 10 01.41428223 31 03.260-08 26 54.60         21.04wX     F52`
- **Interpretation (why this is evidence):** The Minor Planet Center archive is the independent record of astrometric observations that define the object's orbit. Matching the packed number or provisional designation stem in the 80-column records confirms that MPC's archive entry is the same body, and the earliest MPC date should equal SBDB's first_obs. Counting observatory codes shows whether Rubin (X05) astrometry has reached the public MPC archive yet.
- **Caveats:** The MPC get-obs archive is a living database; counts grow with time and can differ from SBDB's n_obs_used (which uses a subset of observations). The absence of X05 lines would mean Rubin astrometry is not yet mirrored in this public endpoint (or is submitted under another code), not that Rubin data are wrong. Provisional-designation stem matching is a conservative token match, not a full unpacking of the designation.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs>

### EV-RUBIN-0007 — JPL Horizons topocentric ephemeris for 470000 (2006 KC102) at 53 Rubin detection epochs (batch 1/1, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894338+2461218.894816+2461218.924265+2461218.924751+2461219.899273+2461219.912670+2461221.866591+2461221.896359+2461233.849339+2461233.849790+2461233.878449+2461233.878894+2461343.565512+2461350.546644+2461350.547099+2461350.547985+2461350.548432+2461354.520745+2461355.663047+2461356.523735+2461356.524589+2461356.525036+2461356.525464+2461356.525884+2461356.526350+2461356.526777+2461356.527198+2461356.527653+2461356.528091+2461356.528511+2461356.528949+2461356.529376+2461356.529798+2461356.530228+2461356.530655+2461356.531081+2461356.531523+2461356.535260+2461356.560825+2461357.523081+2461357.523979+2461357.524397+2461357.524826+2461357.525273+2461357.525699+2461357.526137+2461357.526586+2461357.527023+2461357.527456+2461357.527904+2461357.528325+2461357.528764+2461357.529215%27>
- **Query parameters:** `{"COMMAND": "470000", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461218.894338 2461218.894816 2461218.924265 2461218.924751 2461219.899273 2461219.912670 2461221.866591 2461221.896359 2461233.849339 2461233.849790 2461233.878449 2461233.878894 2461343.565512 2461350.546644 2461350.547099 2461350.547985 2461350.548432 2461354.520745 2461355.663047 2461356.523735 2461356.524589 2461356.525036 2461356.525464 2461356.525884 2461356.526350 2461356.526777 2461356.527198 2461356.527653 2461356.528091 2461356.528511 2461356.528949 2461356.529376 2461356.529798 2461356.530228 2461356.530655 2461356.531081 2461356.531523 2461356.535260 2461356.560825 2461357.523081 2461357.523979 246…`
- **Retrieved (UTC):** 2026-12-21T09:58:11Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0007_horizons.api` · 13,274 bytes · `unknown`
- **SHA-256:** `9fa09757ef52e61537d1ec1e2d92332b2601de302015de2a27f89eae115c73ca`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Jun-27 09:27:50.803", "col1": "", "col2": "m", "R.A._(ICRF)": "23 35 03.29", "DEC__(ICRF)": "+00 15 28.4", "delta": "1.34884078392460", "deldot": "-14.2197500", "S-T-O": "32.8944", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Jun-27 09:28:32.102", "col1": "", "col2": "m", "R.A._(ICRF)": "23 35 03.33", "DEC__(ICRF)": "+00 15 28.6", "delta": "1.34883685866498", "deldot": "-14.2185307", "S-T-O": "32.8943", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894338+2461218.894816+2461218.924265+2461218.924751+2461219.899273+2461219.912670+2461221.866591+2461221.896359+2461233.849339+2461233.849790+2461233.878449+2461233.878894+2461343.565512+2461350.546644+2461350.547099+2461350.547985+2461350.548432+2461354.520745+2461355.663047+2461356.523735+2461356.524589+2461356.525036+2461356.525464+2461356.525884+2461356.526350+2461356.526777+2461356.527198+2461356.527653+2461356.528091+2461356.528511+2461356.528949+2461356.529376+2461356.529798+2461356.530228+2461356.530655+2461356.531081+2461356.531523+2461356.535260+2461356.560825+2461357.523081+2461357.523979+2461357.524397+2461357.524826+2461357.525273+2461357.525699+2461357.526137+2461357.526586+2461357.527023+2461357.527456+2461357.527904+2461357.528325+2461357.528764+2461357.529215%27>

### EV-RUBIN-0008 — Time-scale sensitivity for 2006 KC102: the same 20 Rubin detections compared with Horizons when midpointMjdTai is treated as UTC give median O-C 0.303 arcsec, versus 0.080 arcsec after subtracting TAI-UTC = 37 s.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894766+2461218.895244+2461218.924693+2461218.925180+2461219.899701+2461219.913098+2461221.867019+2461221.896787+2461233.849767+2461233.850218+2461233.878877+2461233.879322+2461343.565941+2461350.547072+2461350.547527+2461350.548413+2461350.548860+2461354.521173+2461355.663475+2461356.524163%27>
- **Query parameters:** `{"COMMAND": "470000", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461218.894766 2461218.895244 2461218.924693 2461218.925180 2461219.899701 2461219.913098 2461221.867019 2461221.896787 2461233.849767 2461233.850218 2461233.878877 2461233.879322 2461343.565941 2461350.547072 2461350.547527 2461350.548413 2461350.548860 2461354.521173 2461355.663475 2461356.524163'", "note": "deliberately unshifted JD = midpointMjdTai + 2400000.5 (TAI treated as UTC)"}`
- **Retrieved (UTC):** 2026-12-21T09:58:12Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0008_horizons.api` · 9,974 bytes · `unknown`
- **SHA-256:** `6d78605b9da7d56aa978a244ea3e372854309931924dea3057342a79e35cfb18`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Jun-27 09:28:27.782", "col1": "", "col2": "m", "R.A._(ICRF)": "23 35 03.32", "DEC__(ICRF)": "+00 15 28.6", "delta": "1.34883726924060", "deldot": "-14.2186583", "S-T-O": "32.8944", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Jun-27 09:29:09.082", "col1": "", "col2": "m", "R.A._(ICRF)": "23 35 03.36", "DEC__(ICRF)": "+00 15 28.7", "delta": "1.34883334428241", "deldot": "-14.2174386", "S-T-O": "32.8943", "col8": ""}]`
- **Interpretation (why this is evidence):** A controlled comparison showing that the 37 s TAI-UTC offset is required: treating Rubin midpointMjdTai as UTC shifts the predicted position along the asteroid's apparent motion (~0.2-1 arcsec/day for main-belt objects, i.e. tens of milliarcsec over 37 s, plus a direction-dependent sign) and inflates the O-C residuals. This validates the time-scale conversion used for all targets.
- **Caveats:** Only the first 20 epochs of one target are used; the offset is a constant 37 s since 2017-01-01, and Horizons uses the last known leap second for future dates.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27470000%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-26%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.894766+2461218.895244+2461218.924693+2461218.925180+2461219.899701+2461219.913098+2461221.867019+2461221.896787+2461233.849767+2461233.850218+2461233.878877+2461233.879322+2461343.565941+2461350.547072+2461350.547527+2461350.548413+2461350.548860+2461354.521173+2461355.663475+2461356.524163%27>

### EV-RUBIN-0009 — Fink SSoFT per-object row for 2003 BU55 (174505): H_r = 13.953871944 ± 0.1054375739, G_r = 0.0, chi2red = 4.99722518, n_obs = 104.0, phase 12.5206651688–18.9856338501 deg, mean_astrometry = 0.0303597868 arcsec, version 202612.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2003+BU55>
- **Query parameters:** `{"sso_name": "2003 BU55", "columns": "sso_name,sso_number,designation,last_jd,H_u,H_g,H_r,H_i,H_z,H_y,err_H_r,G_r,G_g,err_G_r,n_obs,n_days,min_phase,max_phase,chi2red,rms,median_error_phot,mean_astrometry,std_astrometry,fit,status,version", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:12Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0009_ssoft.bin` · 551 bytes · `unknown`
- **SHA-256:** `f88734ada0f18810f45baf8667566e8cab7f340c9f9802066fc460b6b58c87de`
- **Excerpt from the raw response:** `{"sso_name": "2003 BU55", "sso_number": 174505.0, "designation": "2003 BU55", "last_jd": 2461189.5330484556, "H_u": 16.293943094, "H_g": 14.6304144161, "H_r": 13.953871944, "H_i": 13.7041863816, "H_z": 13.6908608343, "H_y": null, "err_H_r": 0.1054375739, "G_r": 0.0, "G_g": 1.639166274e-19, "err_G_r": 0.0774542764, "n_obs": 104.0, "n_days": 54.0339421127, "min_phase": 12.5206651688, "max_phase": 18.9856338501, "chi2red": 4.99722518, "rms": 0.0497817944, "median_error_phot": 0.0091206334, "mean_astrometry": 0.0303597868, "std_astrometry": 0.0309322444, "fit": 0, "status": 2, "version": "202612"}`
- **Interpretation (why this is evidence):** This is Fink's own full record for the object: per-band H and G, formal errors, fit quality (chi2red), phase coverage and Fink's astrometric offset statistics. It provides the like-for-like comparison for our independently fitted H_r and G_r and an independent (Fink/Miriade-based) astrometric residual scale to compare with our JPL Horizons O-C residuals.
- **Caveats:** SSoFT values are produced by Fink from the same Rubin detections we analyse, so agreement with SSoFT validates our pipeline and the SSoFT product but is not an independent external measurement of H; err_H_r can be enormous when a band has very few detections.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2003+BU55>

### EV-RUBIN-0010 — Fink /api/v1/sso returns 104 Rubin difference-imaging detections for 2003 BU55 (174505) in bands {'g': 12, 'i': 18, 'r': 21, 'u': 32, 'z': 21} over MJD 61135.00–61189.03 (54.0 d); psfFlux used (r:psfFlux), median magnitude error 0.009 mag, phase angle 12.52–18.99 deg.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json>
- **Query parameters:** `{"n_or_d": "2003 BU55", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:13Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0010_sso.bin` · 401,823 bytes · `unknown`
- **SHA-256:** `48c6f868171382c6314e718126e840174a8692f68bbc1ec823918edb56816908`
- **Excerpt from the raw response:** `{"n_detections": 104, "n_columns": 151, "prefixes": ["f", "r"], "band_counts": {"g": 12, "i": 18, "r": 21, "u": 32, "z": 21}, "first_detection_fields": {"r:band": "g", "r:psfFlux": 19732.621, "r:psfFluxErr": 464.7979, "r:apFlux": 20262.133, "r:apFluxErr": 978.0584, "r:midpointMjdTai": 61189.0334766965, "r:ra": 151.8994056198, "r:dec": 2.3965903788, "r:designation": "2003 BU55", "r:phaseAngle": 18.985634, "r:helioRange": 3.106541, "r:topoRange": 3.012568, "r:ephRa": 151.8993997722, "r:ephDec": 2.3965875077, "r:ephOffset": 0.023435192}}`
- **Interpretation (why this is evidence):** These are the primary observational data: individual Rubin diaSources that Rubin Solar System Processing (via Fink) has associated with this known object. Each record carries a schema prefix 'r:' on every Rubin field, but the prefix is not the filter — the actual filter band is the value of 'r:band' (here a mix of u, g, r, i, z). psfFlux/psfFluxErr (nJy) are point-spread-function fluxes preferred for moving point sources over aperture fluxes. The same records already include Miriade-style ephemeris quantities (phaseAngle, helioRange, topoRange, ephRa/ephDec, ephOffset), which we use for reduced magnitudes and cross-check against our own JPL Horizons query.
- **Caveats:** Only detections already matched to a known object by Rubin SSP appear on this endpoint; unassociated alerts are not accessible here. Fluxes are difference-image (template-subtracted) PSF fluxes in nJy, not calibrated total magnitudes, and may be affected by trailing, template residuals or blends. midpointMjdTai is in the TAI time scale, not UTC.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json>

### EV-RUBIN-0011 — JPL SBDB: 174505 (2003 BU55) is a Main-belt Asteroid (orbit solution 47) with a = 3.17 au, e = 0.26, i = 14.8 deg, absolute magnitude H = 14.35 mag, diameter = 4.636 km, albedo = 0.226; 1916 observations used, orbit RMS 0.54 arcsec, arc 9690.0 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=174505&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "174505", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T09:58:13Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0011_sbdb.api` · 3,824 bytes · `unknown`
- **SHA-256:** `d244c3e310eeb634cfad09586f5f22b6a83179560957411db66462af888e2588`
- **Excerpt from the raw response:** `{"fullname": "174505 (2003 BU55)", "des": "174505", "spkid": "20174505", "kind": "an", "orbit_class": "Main-belt Asteroid", "orbit_class_code": "MBA", "neo": false, "pha": false, "orbit_id": "47", "H": 14.35, "diameter_km": 4.636, "albedo": 0.226, "phys_par": {"H": "14.35", "diameter": "4.636", "albedo": "0.226"}, "a_au": 3.17, "e": 0.26, "i_deg": 14.8, "q_au": 2.35, "moid_au": 1.36, "n_obs_used": 1916, "rms_arcsec": 0.54, "data_arc_days": 9690.0, "first_obs": "1999-09-08", "last_obs": "2026-03-20", "n_close_approaches": 7}`
- **Interpretation (why this is evidence):** JPL SBDB is an independent authoritative source for the object's identity, orbit class, orbit elements and physical parameters. Its 'fullname' and 'des' let us verify that the Fink/SSoFT designation and number refer to the same body, and its V-band H magnitude and diameter give an external sanity check on the phase-curve absolute magnitude (after accounting for the V vs LSST r-band colour difference).
- **Caveats:** SBDB H is the IAU V-band absolute magnitude from the literature/orbit solution, not an LSST r-band value; comparing it directly with H_r mixes passbands (V - r is typically ~0.2-0.4 mag for main-belt asteroids). SBDB parameters are updated as new observations arrive.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=174505&phys-par=1&ca-data=1>

### EV-RUBIN-0012 — MPC get-obs returns 1581 archived OBS80 observations for 174505 (2003 BU55) from 32 observatories spanning 1999 09 08.34436 to 2026 05 14.171763; 1581 lines carry packed number 'H4505', 107 carry provisional stem 'K03B'; 0 lines are from Rubin (X05).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["174505"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T09:58:14Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0012_get-obs.bin` · 129,728 bytes · `unknown`
- **SHA-256:** `e587e0381c7d33d70865bfaa8bd6b8e5215e8ac7c36e196493b559e58f7b11d7`
- **Excerpt from the raw response:** `1581 lines; first: H4505K03B55U  C1999 09 08.34436 23 06 28.96 +04 56 25.4          17.6  ai1543704 ; last: H4505        1C2026 05 14.17176309 59 50.442+03 07 00.16         19.85GV     G96`
- **Interpretation (why this is evidence):** The Minor Planet Center archive is the independent record of astrometric observations that define the object's orbit. Matching the packed number or provisional designation stem in the 80-column records confirms that MPC's archive entry is the same body, and the earliest MPC date should equal SBDB's first_obs. Counting observatory codes shows whether Rubin (X05) astrometry has reached the public MPC archive yet.
- **Caveats:** The MPC get-obs archive is a living database; counts grow with time and can differ from SBDB's n_obs_used (which uses a subset of observations). The absence of X05 lines would mean Rubin astrometry is not yet mirrored in this public endpoint (or is submitted under another code), not that Rubin data are wrong. Provisional-designation stem matching is a conservative token match, not a full unpacking of the designation.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs>

### EV-RUBIN-0013 — JPL Horizons topocentric ephemeris for 174505 (2003 BU55) at 60 Rubin detection epochs (batch 1/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461138.575896+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461142.564715+2461142.565271+2461142.567251+2461142.569689+2461142.570154+2461143.502242+2461143.502800+2461143.503359+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.558773+2461143.559326+2461143.559883+2461144.560090+2461144.563106+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.626296+2461145.628231+2461145.628787+2461145.629345+2461145.630080+2461145.630639+2461146.580392+2461146.591951+2461160.505674+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461161.590614+2461161.591085+2461162.569513+2461172.502342+2461172.504223+2461172.504689%27>
- **Query parameters:** `{"COMMAND": "174505", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461135.499106 2461135.499575 2461135.502393 2461136.519937 2461136.520405 2461136.522893 2461136.523360 2461138.575896 2461138.578782 2461138.579249 2461140.578608 2461140.579073 2461140.580841 2461140.581307 2461141.572401 2461141.574722 2461141.575195 2461141.624841 2461141.625313 2461141.671771 2461142.564715 2461142.565271 2461142.567251 2461142.569689 2461142.570154 2461143.502242 2461143.502800 2461143.503359 2461143.554201 2461143.554664 2461143.556432 2461143.556896 2461143.558773 2461143.559326 2461143.559883 2461144.560090 2461144.563106 2461144.565533 2461144.565999 2461144.567945 2461144.592619 246…`
- **Retrieved (UTC):** 2026-12-21T09:58:14Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0013_horizons.api` · 13,974 bytes · `unknown`
- **SHA-256:** `24ba11380dc55db0ac7c40cec7f600b915bd4f396c0f910db3c5c2998c10fcfd`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:58:42.758", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 48.87", "DEC__(ICRF)": "+03 24 54.9", "delta": "2.45289032558270", "deldot": "12.6476037", "S-T-O": "12.5138", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:59:23.280", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 48.86", "DEC__(ICRF)": "+03 24 55.0", "delta": "2.45289375168461", "deldot": "12.6488076", "S-T-O": "12.5139", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461138.575896+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461142.564715+2461142.565271+2461142.567251+2461142.569689+2461142.570154+2461143.502242+2461143.502800+2461143.503359+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.558773+2461143.559326+2461143.559883+2461144.560090+2461144.563106+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.626296+2461145.628231+2461145.628787+2461145.629345+2461145.630080+2461145.630639+2461146.580392+2461146.591951+2461160.505674+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461161.590614+2461161.591085+2461162.569513+2461172.502342+2461172.504223+2461172.504689%27>

### EV-RUBIN-0014 — JPL Horizons topocentric ephemeris for 174505 (2003 BU55) at 44 Rubin detection epochs (batch 2/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.480362+2461173.480832+2461173.482697+2461173.483252+2461173.483812+2461173.484413+2461173.484978+2461173.485533+2461173.487902+2461177.486414+2461177.486894+2461177.489201+2461177.490119+2461178.495998+2461178.497838+2461178.498593+2461178.499166+2461178.499772+2461178.501735+2461178.504214+2461178.504696+2461179.480768+2461179.482788+2461179.483255+2461179.486467+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.493570+2461180.495643+2461180.496199+2461180.496783+2461180.498732+2461180.499208+2461186.476790+2461186.477257+2461186.479024+2461186.479491+2461187.463543+2461187.475145+2461187.480545+2461187.481023+2461189.533048%27>
- **Query parameters:** `{"COMMAND": "174505", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461173.480362 2461173.480832 2461173.482697 2461173.483252 2461173.483812 2461173.484413 2461173.484978 2461173.485533 2461173.487902 2461177.486414 2461177.486894 2461177.489201 2461177.490119 2461178.495998 2461178.497838 2461178.498593 2461178.499166 2461178.499772 2461178.501735 2461178.504214 2461178.504696 2461179.480768 2461179.482788 2461179.483255 2461179.486467 2461180.469627 2461180.481979 2461180.491217 2461180.491683 2461180.493570 2461180.495643 2461180.496199 2461180.496783 2461180.498732 2461180.499208 2461186.476790 2461186.477257 2461186.479024 2461186.479491 2461187.463543 2461187.475145 246…`
- **Retrieved (UTC):** 2026-12-21T09:58:14Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0014_horizons.api` · 12,374 bytes · `unknown`
- **SHA-256:** `5a89e399150543282b6ad55881656119578921c998178845f20395e55960a0e9`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-May-12 23:31:43.277", "col1": "", "col2": "", "R.A._(ICRF)": "09 59 23.00", "DEC__(ICRF)": "+03 09 38.4", "delta": "2.82944171855561", "deldot": "19.6681838", "S-T-O": "18.4895", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-May-12 23:32:23.885", "col1": "", "col2": "", "R.A._(ICRF)": "09 59 23.01", "DEC__(ICRF)": "+03 09 38.3", "delta": "2.82944705776367", "deldot": "19.6693928", "S-T-O": "18.4896", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27174505%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.480362+2461173.480832+2461173.482697+2461173.483252+2461173.483812+2461173.484413+2461173.484978+2461173.485533+2461173.487902+2461177.486414+2461177.486894+2461177.489201+2461177.490119+2461178.495998+2461178.497838+2461178.498593+2461178.499166+2461178.499772+2461178.501735+2461178.504214+2461178.504696+2461179.480768+2461179.482788+2461179.483255+2461179.486467+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.493570+2461180.495643+2461180.496199+2461180.496783+2461180.498732+2461180.499208+2461186.476790+2461186.477257+2461186.479024+2461186.479491+2461187.463543+2461187.475145+2461187.480545+2461187.481023+2461189.533048%27>

### EV-RUBIN-0015 — Fink SSoFT per-object row for 2010 LD94 (833837): H_r = 16.2628921237 ± 0.2811176042, G_r = 4.314534465e-34, chi2red = 4.9890766191, n_obs = 84.0, phase 11.2055902481–16.9252967834 deg, mean_astrometry = 0.0621888124 arcsec, version 202612.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2010+LD94>
- **Query parameters:** `{"sso_name": "2010 LD94", "columns": "sso_name,sso_number,designation,last_jd,H_u,H_g,H_r,H_i,H_z,H_y,err_H_r,G_r,G_g,err_G_r,n_obs,n_days,min_phase,max_phase,chi2red,rms,median_error_phot,mean_astrometry,std_astrometry,fit,status,version", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0015_ssoft.bin` · 553 bytes · `unknown`
- **SHA-256:** `db0003e0fbece6431d85b5cb704936cc521ed4b70b4930388e1f1f1432c44db6`
- **Excerpt from the raw response:** `{"sso_name": "2010 LD94", "sso_number": 833837.0, "designation": "2010 LD94", "last_jd": 2461186.4794909735, "H_u": null, "H_g": 16.8576472972, "H_r": 16.2628921237, "H_i": 16.2248586082, "H_z": 16.4498442012, "H_y": null, "err_H_r": 0.2811176042, "G_r": 4.314534465e-34, "G_g": 0.0738741062, "err_G_r": 0.2317911023, "n_obs": 84.0, "n_days": 50.9803846306, "min_phase": 11.2055902481, "max_phase": 16.9252967834, "chi2red": 4.9890766191, "rms": 0.129971374, "median_error_phot": 0.0678219832, "mean_astrometry": 0.0621888124, "std_astrometry": 0.0436663942, "fit": 0, "status": 2, "version": "202612"}`
- **Interpretation (why this is evidence):** This is Fink's own full record for the object: per-band H and G, formal errors, fit quality (chi2red), phase coverage and Fink's astrometric offset statistics. It provides the like-for-like comparison for our independently fitted H_r and G_r and an independent (Fink/Miriade-based) astrometric residual scale to compare with our JPL Horizons O-C residuals.
- **Caveats:** SSoFT values are produced by Fink from the same Rubin detections we analyse, so agreement with SSoFT validates our pipeline and the SSoFT product but is not an independent external measurement of H; err_H_r can be enormous when a band has very few detections.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2010+LD94>

### EV-RUBIN-0016 — Fink /api/v1/sso returns 84 Rubin difference-imaging detections for 2010 LD94 (833837) in bands {'g': 20, 'i': 25, 'r': 21, 'z': 18} over MJD 61135.00–61185.98 (51.0 d); psfFlux used (r:psfFlux), median magnitude error 0.068 mag, phase angle 11.21–16.93 deg.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json>
- **Query parameters:** `{"n_or_d": "2010 LD94", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0016_sso.bin` · 324,835 bytes · `unknown`
- **SHA-256:** `0ee2f107d7d5e4e1fff9242a3c4721541363ed64a380b974f81f4da41a4264f7`
- **Excerpt from the raw response:** `{"n_detections": 84, "n_columns": 151, "prefixes": ["f", "r"], "band_counts": {"g": 20, "i": 25, "r": 21, "z": 18}, "first_detection_fields": {"r:band": "z", "r:psfFlux": 5699.5967, "r:psfFluxErr": 739.8602, "r:apFlux": 11664.552, "r:apFluxErr": 2031.5237, "r:midpointMjdTai": 61185.9799192142, "r:ra": 151.7200776794, "r:dec": 2.9123560355, "r:designation": "2010 LD94", "r:phaseAngle": 16.925297, "r:helioRange": 3.47777, "r:topoRange": 3.3571644, "r:ephRa": 151.7200483192, "r:ephDec": 2.912406463, "r:ephOffset": 0.20999835}}`
- **Interpretation (why this is evidence):** These are the primary observational data: individual Rubin diaSources that Rubin Solar System Processing (via Fink) has associated with this known object. Each record carries a schema prefix 'r:' on every Rubin field, but the prefix is not the filter — the actual filter band is the value of 'r:band' (here a mix of u, g, r, i, z). psfFlux/psfFluxErr (nJy) are point-spread-function fluxes preferred for moving point sources over aperture fluxes. The same records already include Miriade-style ephemeris quantities (phaseAngle, helioRange, topoRange, ephRa/ephDec, ephOffset), which we use for reduced magnitudes and cross-check against our own JPL Horizons query.
- **Caveats:** Only detections already matched to a known object by Rubin SSP appear on this endpoint; unassociated alerts are not accessible here. Fluxes are difference-image (template-subtracted) PSF fluxes in nJy, not calibrated total magnitudes, and may be affected by trailing, template residuals or blends. midpointMjdTai is in the TAI time scale, not UTC.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json>

### EV-RUBIN-0017 — JPL SBDB: 833837 (2010 LD94) is a Main-belt Asteroid (orbit solution 17) with a = 3.09 au, e = 0.231, i = 13.2 deg, absolute magnitude H = 16.62 mag; 93 observations used, orbit RMS 0.51 arcsec, arc 6237.0 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=833837&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "833837", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T09:58:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0017_sbdb.api` · 3,339 bytes · `unknown`
- **SHA-256:** `78c9d83f6bf9b4ed211f52d65c4f5b6cbe7cf7d0bcafd03261ddba215a9f680c`
- **Excerpt from the raw response:** `{"fullname": "833837 (2010 LD94)", "des": "833837", "spkid": "20833837", "kind": "an", "orbit_class": "Main-belt Asteroid", "orbit_class_code": "MBA", "neo": false, "pha": false, "orbit_id": "17", "H": 16.62, "diameter_km": null, "albedo": null, "phys_par": {"H": "16.62"}, "a_au": 3.09, "e": 0.231, "i_deg": 13.2, "q_au": 2.38, "moid_au": 1.36, "n_obs_used": 93, "rms_arcsec": 0.51, "data_arc_days": 6237.0, "first_obs": "2009-01-26", "last_obs": "2026-02-23", "n_close_approaches": 7}`
- **Interpretation (why this is evidence):** JPL SBDB is an independent authoritative source for the object's identity, orbit class, orbit elements and physical parameters. Its 'fullname' and 'des' let us verify that the Fink/SSoFT designation and number refer to the same body, and its V-band H magnitude and diameter give an external sanity check on the phase-curve absolute magnitude (after accounting for the V vs LSST r-band colour difference).
- **Caveats:** SBDB H is the IAU V-band absolute magnitude from the literature/orbit solution, not an LSST r-band value; comparing it directly with H_r mixes passbands (V - r is typically ~0.2-0.4 mag for main-belt asteroids). SBDB parameters are updated as new observations arrive.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=833837&phys-par=1&ca-data=1>

### EV-RUBIN-0018 — MPC get-obs returns 108 archived OBS80 observations for 833837 (2010 LD94) from 10 observatories spanning 2009 01 26.47605 to 2026 03 15.583634; 0 lines carry packed number 'None', 64 carry provisional stem 'K10L'; 0 lines are from Rubin (X05).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["833837"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T09:58:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0018_get-obs.bin` · 8,942 bytes · `unknown`
- **SHA-256:** `ad0fa7c53cf317a3f9fcb91c6fa0fc22942fe72ac4c754e0571afd906e7a7112`
- **Excerpt from the raw response:** `108 lines; first: ~0tczK10L94D *C2009 01 26.47605 08 49 09.86 +19 44 34.5          21.9 ro~5ils568 ; last: ~0tcz         C2026 03 15.58363410 14 52.552+02 09 49.89         22.21gW     O18`
- **Interpretation (why this is evidence):** The Minor Planet Center archive is the independent record of astrometric observations that define the object's orbit. Matching the packed number or provisional designation stem in the 80-column records confirms that MPC's archive entry is the same body, and the earliest MPC date should equal SBDB's first_obs. Counting observatory codes shows whether Rubin (X05) astrometry has reached the public MPC archive yet.
- **Caveats:** The MPC get-obs archive is a living database; counts grow with time and can differ from SBDB's n_obs_used (which uses a subset of observations). The absence of X05 lines would mean Rubin astrometry is not yet mirrored in this public endpoint (or is submitted under another code), not that Rubin data are wrong. Provisional-designation stem matching is a conservative token match, not a full unpacking of the designation.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs>

### EV-RUBIN-0019 — JPL Horizons topocentric ephemeris for 833837 (2010 LD94) at 60 Rubin detection epochs (batch 1/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542889+2461136.519937+2461136.520405+2461136.522893+2461136.559888+2461136.560330+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607620+2461137.610117+2461137.610584+2461137.665290+2461137.665759+2461137.668477+2461138.575896+2461138.578782+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461140.605541+2461140.629889+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.671771+2461141.685930+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.567945+2461144.568390+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.591951+2461151.527742+2461151.534926+2461151.535392+2461152.582715+2461152.585090+2461152.585562+2461160.505674+2461160.507963+2461160.508437+2461160.570261+2461160.572570%27>
- **Query parameters:** `{"COMMAND": "833837", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461135.499106 2461135.499575 2461135.502393 2461135.502860 2461135.542889 2461136.519937 2461136.520405 2461136.522893 2461136.559888 2461136.560330 2461137.570352 2461137.570818 2461137.573307 2461137.573781 2461137.607620 2461137.610117 2461137.610584 2461137.665290 2461137.665759 2461137.668477 2461138.575896 2461138.578782 2461140.578608 2461140.579073 2461140.580841 2461140.581307 2461140.605541 2461140.629889 2461141.572401 2461141.574722 2461141.575195 2461141.624841 2461141.671771 2461141.685930 2461142.567251 2461142.570154 2461143.554201 2461143.554664 2461143.556432 2461143.556896 2461144.560090 246…`
- **Retrieved (UTC):** 2026-12-21T09:58:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0019_horizons.api` · 13,974 bytes · `unknown`
- **SHA-256:** `bddec10ce9761d95579b65a657d6259914d204952ec11abaf6db0922f6802268`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:58:42.758", "col1": "", "col2": "m", "R.A._(ICRF)": "10 03 06.77", "DEC__(ICRF)": "+02 59 38.6", "delta": "2.76853092586603", "deldot": "14.4463056", "S-T-O": "11.1989", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:59:23.280", "col1": "", "col2": "m", "R.A._(ICRF)": "10 03 06.76", "DEC__(ICRF)": "+02 59 38.6", "delta": "2.76853483916578", "deldot": "14.4475089", "S-T-O": "11.1990", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542889+2461136.519937+2461136.520405+2461136.522893+2461136.559888+2461136.560330+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607620+2461137.610117+2461137.610584+2461137.665290+2461137.665759+2461137.668477+2461138.575896+2461138.578782+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461140.605541+2461140.629889+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.671771+2461141.685930+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.567945+2461144.568390+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.591951+2461151.527742+2461151.534926+2461151.535392+2461152.582715+2461152.585090+2461152.585562+2461160.505674+2461160.507963+2461160.508437+2461160.570261+2461160.572570%27>

### EV-RUBIN-0020 — JPL Horizons topocentric ephemeris for 833837 (2010 LD94) at 24 Rubin detection epochs (batch 2/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.591085+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461186.479491%27>
- **Query parameters:** `{"COMMAND": "833837", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461161.591085 2461162.565776 2461162.567634 2461162.569513 2461172.501880 2461172.502342 2461172.504223 2461172.504689 2461173.480362 2461173.487439 2461173.487902 2461177.486414 2461177.486894 2461178.504214 2461178.504696 2461179.480135 2461179.480768 2461179.482788 2461179.483255 2461180.469627 2461180.481979 2461180.491217 2461180.491683 2461186.479491'", "note": "JD_UTC = midpointMjdTai + 2400000.5 - 37/86400"}`
- **Retrieved (UTC):** 2026-12-21T09:58:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0020_horizons.api` · 10,374 bytes · `unknown`
- **SHA-256:** `9ba67e12773b80e32011c74a12f48860ac04556865a4ed6cdb1bbf93405e8e2a`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-May-01 02:11:09.744", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 07.90", "DEC__(ICRF)": "+03 25 09.7", "delta": "3.04326719406319", "deldot": "21.0760382", "S-T-O": "15.5947", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-May-02 01:34:43.046", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 14.20", "DEC__(ICRF)": "+03 25 00.5", "delta": "3.05504910298801", "deldot": "21.1514821", "S-T-O": "15.6965", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27833837%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.591085+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461186.479491%27>

### EV-RUBIN-0021 — Fink SSoFT per-object row for 2001 ON57 (249834): H_r = 15.8777554653 ± 0.1987283789, G_r = 1.333120889e-24, chi2red = 10.1598914447, n_obs = 98.0, phase 13.4825553894–20.0669078827 deg, mean_astrometry = 0.0329162759 arcsec, version 202612.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+ON57>
- **Query parameters:** `{"sso_name": "2001 ON57", "columns": "sso_name,sso_number,designation,last_jd,H_u,H_g,H_r,H_i,H_z,H_y,err_H_r,G_r,G_g,err_G_r,n_obs,n_days,min_phase,max_phase,chi2red,rms,median_error_phot,mean_astrometry,std_astrometry,fit,status,version", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0021_ssoft.bin` · 562 bytes · `unknown`
- **SHA-256:** `b1bbaa0215b5b08eb5831e26e72223cd02dc5c9a03f049e0f0c1021026a34621`
- **Excerpt from the raw response:** `{"sso_name": "2001 ON57", "sso_number": 249834.0, "designation": "2001 ON57", "last_jd": 2461180.499207614, "H_u": 18.0981251351, "H_g": 16.690295478, "H_r": 15.8777554653, "H_i": 16.1872895505, "H_z": 15.7336870354, "H_y": null, "err_H_r": 0.1987283789, "G_r": 1.333120889e-24, "G_g": 0.2696482044, "err_G_r": 0.1398848364, "n_obs": 98.0, "n_days": 45.0001012711, "min_phase": 13.4825553894, "max_phase": 20.0669078827, "chi2red": 10.1598914447, "rms": 0.0792682341, "median_error_phot": 0.0265962929, "mean_astrometry": 0.0329162759, "std_astrometry": 0.0194050529, "fit": 0, "status": 2, "version": "202612"}`
- **Interpretation (why this is evidence):** This is Fink's own full record for the object: per-band H and G, formal errors, fit quality (chi2red), phase coverage and Fink's astrometric offset statistics. It provides the like-for-like comparison for our independently fitted H_r and G_r and an independent (Fink/Miriade-based) astrometric residual scale to compare with our JPL Horizons O-C residuals.
- **Caveats:** SSoFT values are produced by Fink from the same Rubin detections we analyse, so agreement with SSoFT validates our pipeline and the SSoFT product but is not an independent external measurement of H; err_H_r can be enormous when a band has very few detections.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+ON57>

### EV-RUBIN-0022 — Fink /api/v1/sso returns 98 Rubin difference-imaging detections for 2001 ON57 (249834) in bands {'g': 24, 'i': 28, 'r': 19, 'u': 3, 'z': 24} over MJD 61135.00–61180.00 (45.0 d); psfFlux used (r:psfFlux), median magnitude error 0.027 mag, phase angle 13.48–20.07 deg.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json>
- **Query parameters:** `{"n_or_d": "2001 ON57", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:17Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0022_sso.bin` · 379,212 bytes · `unknown`
- **SHA-256:** `8a33113f6da1d88e0cb6b443cbfd17fa939814426cc1af3f1a85b40a76516860`
- **Excerpt from the raw response:** `{"n_detections": 98, "n_columns": 151, "prefixes": ["f", "r"], "band_counts": {"g": 24, "i": 28, "r": 19, "u": 3, "z": 24}, "first_detection_fields": {"r:band": "z", "r:psfFlux": 8572.752, "r:psfFluxErr": 615.52936, "r:apFlux": 13233.219, "r:apFluxErr": 1924.9567, "r:midpointMjdTai": 61179.9996358547, "r:ra": 151.2178403368, "r:dec": 1.8489072647, "r:designation": "2001 ON57", "r:phaseAngle": 20.066908, "r:helioRange": 2.9421082, "r:topoRange": 2.694895, "r:ephRa": 151.2178342537, "r:ephDec": 1.8489109649, "r:ephOffset": 0.025622675}}`
- **Interpretation (why this is evidence):** These are the primary observational data: individual Rubin diaSources that Rubin Solar System Processing (via Fink) has associated with this known object. Each record carries a schema prefix 'r:' on every Rubin field, but the prefix is not the filter — the actual filter band is the value of 'r:band' (here a mix of u, g, r, i, z). psfFlux/psfFluxErr (nJy) are point-spread-function fluxes preferred for moving point sources over aperture fluxes. The same records already include Miriade-style ephemeris quantities (phaseAngle, helioRange, topoRange, ephRa/ephDec, ephOffset), which we use for reduced magnitudes and cross-check against our own JPL Horizons query.
- **Caveats:** Only detections already matched to a known object by Rubin SSP appear on this endpoint; unassociated alerts are not accessible here. Fluxes are difference-image (template-subtracted) PSF fluxes in nJy, not calibrated total magnitudes, and may be affected by trailing, template residuals or blends. midpointMjdTai is in the TAI time scale, not UTC.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+ON57&output-format=json>

### EV-RUBIN-0023 — JPL SBDB: 249834 (2001 ON57) is a Main-belt Asteroid (orbit solution 29) with a = 2.68 au, e = 0.18, i = 10.3 deg, absolute magnitude H = 16.26 mag; 515 observations used, orbit RMS 0.53 arcsec, arc 9005.0 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=249834&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "249834", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T09:58:17Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0023_sbdb.api` · 2,185 bytes · `unknown`
- **SHA-256:** `4a70e8a5c8827d47addeb025929cd0a3fc0bc5f9fe7e09b3a827a403bf8057c8`
- **Excerpt from the raw response:** `{"fullname": "249834 (2001 ON57)", "des": "249834", "spkid": "20249834", "kind": "an", "orbit_class": "Main-belt Asteroid", "orbit_class_code": "MBA", "neo": false, "pha": false, "orbit_id": "29", "H": 16.26, "diameter_km": null, "albedo": null, "phys_par": {"H": "16.26"}, "a_au": 2.68, "e": 0.18, "i_deg": 10.3, "q_au": 2.19, "moid_au": 1.18, "n_obs_used": 515, "rms_arcsec": 0.53, "data_arc_days": 9005.0, "first_obs": "2001-07-16", "last_obs": "2026-03-12", "n_close_approaches": 0}`
- **Interpretation (why this is evidence):** JPL SBDB is an independent authoritative source for the object's identity, orbit class, orbit elements and physical parameters. Its 'fullname' and 'des' let us verify that the Fink/SSoFT designation and number refer to the same body, and its V-band H magnitude and diameter give an external sanity check on the phase-curve absolute magnitude (after accounting for the V vs LSST r-band colour difference).
- **Caveats:** SBDB H is the IAU V-band absolute magnitude from the literature/orbit solution, not an LSST r-band value; comparing it directly with H_r mixes passbands (V - r is typically ~0.2-0.4 mag for main-belt asteroids). SBDB parameters are updated as new observations arrive.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=249834&phys-par=1&ca-data=1>

### EV-RUBIN-0024 — MPC get-obs returns 518 archived OBS80 observations for 249834 (2001 ON57) from 23 observatories spanning 2001 07 16.42925 to 2026 03 12.236786; 518 lines carry packed number 'O9834', 58 carry provisional stem 'K01O'; 0 lines are from Rubin (X05).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["249834"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T09:58:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0024_get-obs.bin` · 42,562 bytes · `unknown`
- **SHA-256:** `f9a55cb420c7d983245b97633828588ec73db32b353d1a17cfedcbb55718b4ac`
- **Excerpt from the raw response:** `518 lines; first: O9834K01O57N* C2001 07 16.42925 21 57 11.47 -07 29 31.6          20.0  cd2509608 ; last: O9834        1C2026 03 12.23678610 13 57.421-00 10 37.09         20.88GV~9lpZG96`
- **Interpretation (why this is evidence):** The Minor Planet Center archive is the independent record of astrometric observations that define the object's orbit. Matching the packed number or provisional designation stem in the 80-column records confirms that MPC's archive entry is the same body, and the earliest MPC date should equal SBDB's first_obs. Counting observatory codes shows whether Rubin (X05) astrometry has reached the public MPC archive yet.
- **Caveats:** The MPC get-obs archive is a living database; counts grow with time and can differ from SBDB's n_obs_used (which uses a subset of observations). The absence of X05 lines would mean Rubin astrometry is not yet mirrored in this public endpoint (or is submitted under another code), not that Rubin data are wrong. Provisional-designation stem matching is a conservative token match, not a full unpacking of the designation.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs>

### EV-RUBIN-0025 — JPL Horizons topocentric ephemeris for 249834 (2001 ON57) at 60 Rubin detection epochs (batch 1/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.610584+2461137.643771+2461137.665759+2461137.668009+2461137.668477+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.569689+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.562409+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.530153+2461151.530712+2461151.531271+2461151.534926%27>
- **Query parameters:** `{"COMMAND": "249834", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461135.499106 2461135.499575 2461135.502393 2461135.502860 2461135.542007 2461136.519937 2461136.520405 2461136.522893 2461136.523360 2461136.655349 2461137.570352 2461137.570818 2461137.573307 2461137.573781 2461137.607132 2461137.607620 2461137.610117 2461137.610584 2461137.643771 2461137.665759 2461137.668009 2461137.668477 2461138.578782 2461138.579249 2461140.578608 2461140.579073 2461140.580841 2461140.581307 2461141.572401 2461141.574722 2461141.575195 2461141.624841 2461141.625313 2461141.671771 2461141.672242 2461142.567251 2461142.569689 2461142.570154 2461143.554201 2461143.554664 2461143.556432 246…`
- **Retrieved (UTC):** 2026-12-21T09:58:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0025_horizons.api` · 13,974 bytes · `unknown`
- **SHA-256:** `f234519a5f39fd3757bc3674a5352d682474301343ad8e8df56ec62e0c0225f3`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:58:42.758", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 03.29", "DEC__(ICRF)": "+01 14 27.1", "delta": "2.20536524329260", "deldot": "13.9851829", "S-T-O": "13.4756", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:59:23.280", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 03.27", "DEC__(ICRF)": "+01 14 27.2", "delta": "2.20536903169209", "deldot": "13.9863866", "S-T-O": "13.4758", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.610584+2461137.643771+2461137.665759+2461137.668009+2461137.668477+2461138.578782+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.569689+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461143.562409+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.530153+2461151.530712+2461151.531271+2461151.534926%27>

### EV-RUBIN-0026 — JPL Horizons topocentric ephemeris for 249834 (2001 ON57) at 38 Rubin detection epochs (batch 2/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461152.583180+2461152.585090+2461152.585562+2461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.565776+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.501735+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.499208%27>
- **Query parameters:** `{"COMMAND": "249834", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461152.583180 2461152.585090 2461152.585562 2461160.505674 2461160.506151 2461160.507963 2461160.508437 2461160.569792 2461160.570261 2461160.572103 2461160.572570 2461161.590614 2461161.591085 2461161.593001 2461161.593484 2461162.565776 2461162.569513 2461172.501880 2461172.502342 2461172.504223 2461172.504689 2461173.480362 2461173.480832 2461173.487439 2461173.487902 2461177.486414 2461177.486894 2461178.501735 2461178.504696 2461179.480135 2461179.480768 2461179.482788 2461179.483255 2461180.469627 2461180.481979 2461180.491217 2461180.491683 2461180.499208'", "note": "JD_UTC = midpointMjdTai + 2400000.5 …`
- **Retrieved (UTC):** 2026-12-21T09:58:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0026_horizons.api` · 11,774 bytes · `unknown`
- **SHA-256:** `c876621f76a8fceeea1809ad64792dade5096bf43ccf517df94d43fd6445fd18`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Apr-22 01:59:46.752", "col1": "", "col2": "m", "R.A._(ICRF)": "09 55 59.84", "DEC__(ICRF)": "+01 53 11.9", "delta": "2.36871443893480", "deldot": "18.6807177", "S-T-O": "17.2531", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Apr-22 02:02:31.776", "col1": "", "col2": "m", "R.A._(ICRF)": "09 55 59.84", "DEC__(ICRF)": "+01 53 12.1", "delta": "2.36873504912585", "deldot": "18.6856079", "S-T-O": "17.2534", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27249834%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461152.583180+2461152.585090+2461152.585562+2461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.565776+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461177.486894+2461178.501735+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.499208%27>

### EV-RUBIN-0027 — Fink SSoFT per-object row for 2001 TB192 (252444): H_r = 15.7617973884 ± 0.7413972003, G_r = 0.223095365, chi2red = 91.8784644633, n_obs = 98.0, phase 12.5784063339–18.1629981995 deg, mean_astrometry = 0.028237326 arcsec, version 202612.

- **Source:** Fink/LSST Solar System Object Fink Table (SSoFT) — Fink/LSST SSoFT (Fink broker)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/ssoft>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+TB192>
- **Query parameters:** `{"sso_name": "2001 TB192", "columns": "sso_name,sso_number,designation,last_jd,H_u,H_g,H_r,H_i,H_z,H_y,err_H_r,G_r,G_g,err_G_r,n_obs,n_days,min_phase,max_phase,chi2red,rms,median_error_phot,mean_astrometry,std_astrometry,fit,status,version", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0027_ssoft.bin` · 548 bytes · `unknown`
- **SHA-256:** `9ad6797d008d794593ef8ee91d8931855e9a13a05f4b4bad04343966ea827ef1`
- **Excerpt from the raw response:** `{"sso_name": "2001 TB192", "sso_number": 252444.0, "designation": "2001 TB192", "last_jd": 2461180.499207614, "H_u": 17.8067334211, "H_g": 16.10336202, "H_r": 15.7617973884, "H_i": 15.2977476653, "H_z": 15.6841561743, "H_y": null, "err_H_r": 0.7413972003, "G_r": 0.223095365, "G_g": 0.0, "err_G_r": 0.7116502955, "n_obs": 98.0, "n_days": 45.0001012711, "min_phase": 12.5784063339, "max_phase": 18.1629981995, "chi2red": 91.8784644633, "rms": 0.2319754751, "median_error_phot": 0.026981133, "mean_astrometry": 0.028237326, "std_astrometry": 0.0260450943, "fit": 0, "status": 2, "version": "202612"}`
- **Interpretation (why this is evidence):** This is Fink's own full record for the object: per-band H and G, formal errors, fit quality (chi2red), phase coverage and Fink's astrometric offset statistics. It provides the like-for-like comparison for our independently fitted H_r and G_r and an independent (Fink/Miriade-based) astrometric residual scale to compare with our JPL Horizons O-C residuals.
- **Caveats:** SSoFT values are produced by Fink from the same Rubin detections we analyse, so agreement with SSoFT validates our pipeline and the SSoFT product but is not an independent external measurement of H; err_H_r can be enormous when a band has very few detections.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/ssoft?output-format=json&columns=sso_name%2Csso_number%2Cdesignation%2Clast_jd%2CH_u%2CH_g%2CH_r%2CH_i%2CH_z%2CH_y%2Cerr_H_r%2CG_r%2CG_g%2Cerr_G_r%2Cn_obs%2Cn_days%2Cmin_phase%2Cmax_phase%2Cchi2red%2Crms%2Cmedian_error_phot%2Cmean_astrometry%2Cstd_astrometry%2Cfit%2Cstatus%2Cversion&sso_name=2001+TB192>

### EV-RUBIN-0028 — Fink /api/v1/sso returns 98 Rubin difference-imaging detections for 2001 TB192 (252444) in bands {'g': 24, 'i': 25, 'r': 23, 'u': 2, 'z': 24} over MJD 61135.00–61180.00 (45.0 d); psfFlux used (r:psfFlux), median magnitude error 0.027 mag, phase angle 12.58–18.16 deg.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json>
- **Query parameters:** `{"n_or_d": "2001 TB192", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T09:58:19Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0028_sso.bin` · 379,190 bytes · `unknown`
- **SHA-256:** `625ae7516d7f6c505c0d079e040c0a96ee8ce27fd96b0e1da332d290d5a0ea49`
- **Excerpt from the raw response:** `{"n_detections": 98, "n_columns": 151, "prefixes": ["f", "r"], "band_counts": {"g": 24, "i": 25, "r": 23, "u": 2, "z": 24}, "first_detection_fields": {"r:band": "z", "r:psfFlux": 12147.432, "r:psfFluxErr": 671.4143, "r:apFlux": 5453.8843, "r:apFluxErr": 2141.9622, "r:midpointMjdTai": 61179.9996358547, "r:ra": 151.5666235528, "r:dec": 2.7798291301, "r:designation": "2001 TB192", "r:phaseAngle": 18.162998, "r:helioRange": 3.238402, "r:topoRange": 3.0083053, "r:ephRa": 151.5666226821, "r:ephDec": 2.7798292504, "r:ephOffset": 0.0031604622}}`
- **Interpretation (why this is evidence):** These are the primary observational data: individual Rubin diaSources that Rubin Solar System Processing (via Fink) has associated with this known object. Each record carries a schema prefix 'r:' on every Rubin field, but the prefix is not the filter — the actual filter band is the value of 'r:band' (here a mix of u, g, r, i, z). psfFlux/psfFluxErr (nJy) are point-spread-function fluxes preferred for moving point sources over aperture fluxes. The same records already include Miriade-style ephemeris quantities (phaseAngle, helioRange, topoRange, ephRa/ephDec, ephOffset), which we use for reduced magnitudes and cross-check against our own JPL Horizons query.
- **Caveats:** Only detections already matched to a known object by Rubin SSP appear on this endpoint; unassociated alerts are not accessible here. Fluxes are difference-image (template-subtracted) PSF fluxes in nJy, not calibrated total magnitudes, and may be affected by trailing, template residuals or blends. midpointMjdTai is in the TAI time scale, not UTC.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2001+TB192&output-format=json>

### EV-RUBIN-0029 — JPL SBDB: 252444 (2001 TB192) is a Main-belt Asteroid (orbit solution 34) with a = 2.76 au, e = 0.181, i = 7.73 deg, absolute magnitude H = 15.88 mag, diameter = 2.002 km, albedo = 0.305; 830 observations used, orbit RMS 0.49 arcsec, arc 8922.0 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=252444&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "252444", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T09:58:19Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0029_sbdb.api` · 3,064 bytes · `unknown`
- **SHA-256:** `e47e1f2ca082c1d5f09ede00a06d755db4e2e8a68437593194f99da575067696`
- **Excerpt from the raw response:** `{"fullname": "252444 (2001 TB192)", "des": "252444", "spkid": "20252444", "kind": "an", "orbit_class": "Main-belt Asteroid", "orbit_class_code": "MBA", "neo": false, "pha": false, "orbit_id": "34", "H": 15.88, "diameter_km": 2.002, "albedo": 0.305, "phys_par": {"H": "15.88", "diameter": "2.002", "rot_per": "36.851", "albedo": "0.305"}, "a_au": 2.76, "e": 0.181, "i_deg": 7.73, "q_au": 2.26, "moid_au": 1.27, "n_obs_used": 830, "rms_arcsec": 0.49, "data_arc_days": 8922.0, "first_obs": "2001-10-14", "last_obs": "2026-03-19", "n_close_approaches": 0}`
- **Interpretation (why this is evidence):** JPL SBDB is an independent authoritative source for the object's identity, orbit class, orbit elements and physical parameters. Its 'fullname' and 'des' let us verify that the Fink/SSoFT designation and number refer to the same body, and its V-band H magnitude and diameter give an external sanity check on the phase-curve absolute magnitude (after accounting for the V vs LSST r-band colour difference).
- **Caveats:** SBDB H is the IAU V-band absolute magnitude from the literature/orbit solution, not an LSST r-band value; comparing it directly with H_r mixes passbands (V - r is typically ~0.2-0.4 mag for main-belt asteroids). SBDB parameters are updated as new observations arrive.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=252444&phys-par=1&ca-data=1>

### EV-RUBIN-0030 — MPC get-obs returns 850 archived OBS80 observations for 252444 (2001 TB192) from 23 observatories spanning 2001 10 14.32841 to 2026 04 19.311641; 850 lines carry packed number 'P2444', 162 carry provisional stem 'K01T'; 0 lines are from Rubin (X05).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["252444"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T09:58:20Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0030_get-obs.bin` · 69,786 bytes · `unknown`
- **SHA-256:** `97fda3c6acdf0a8b99b6fbcc698c59091168059dc07435fb9774f03c9e8aeed2`
- **Excerpt from the raw response:** `850 lines; first: P2444K01TJ2B* C2001 10 14.32841 04 11 47.75 +27 49 34.9          19.4  ce0986704 ; last: P2444        0C2026 04 19.31164109 57 12.299+02 15 49.57         21.02wX     F52`
- **Interpretation (why this is evidence):** The Minor Planet Center archive is the independent record of astrometric observations that define the object's orbit. Matching the packed number or provisional designation stem in the 80-column records confirms that MPC's archive entry is the same body, and the earliest MPC date should equal SBDB's first_obs. Counting observatory codes shows whether Rubin (X05) astrometry has reached the public MPC archive yet.
- **Caveats:** The MPC get-obs archive is a living database; counts grow with time and can differ from SBDB's n_obs_used (which uses a subset of observations). The absence of X05 lines would mean Rubin astrometry is not yet mirrored in this public endpoint (or is submitted under another code), not that Rubin data are wrong. Provisional-designation stem matching is a conservative token match, not a full unpacking of the designation.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs>

### EV-RUBIN-0031 — JPL Horizons topocentric ephemeris for 252444 (2001 TB192) at 60 Rubin detection epochs (batch 1/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.665759+2461137.668009+2461137.668477+2461138.575896+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.531830+2461151.532386+2461151.534926+2461151.535392+2461152.582715+2461152.583180+2461152.585090+2461152.585562%27>
- **Query parameters:** `{"COMMAND": "252444", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461135.499106 2461135.499575 2461135.502393 2461135.502860 2461135.542007 2461136.519937 2461136.520405 2461136.522893 2461136.523360 2461136.655349 2461137.570352 2461137.570818 2461137.573307 2461137.573781 2461137.607132 2461137.607620 2461137.610117 2461137.665759 2461137.668009 2461137.668477 2461138.575896 2461138.579249 2461140.578608 2461140.579073 2461140.580841 2461140.581307 2461141.572401 2461141.574722 2461141.575195 2461141.624841 2461141.625313 2461141.671771 2461141.672242 2461142.567251 2461142.570154 2461143.554201 2461143.554664 2461143.556432 2461143.556896 2461144.560090 2461144.565533 246…`
- **Retrieved (UTC):** 2026-12-21T09:58:20Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0031_horizons.api` · 13,974 bytes · `unknown`
- **SHA-256:** `b7d8f3c9325ba25e3073fb4e6a3a36a6f9c75e1f766ddd28c021e4571e9759a5`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:58:42.758", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 21.31", "DEC__(ICRF)": "+01 26 58.5", "delta": "2.42030019760264", "deldot": "17.5543541", "S-T-O": "12.5715", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Apr-04 23:59:23.280", "col1": "", "col2": "m", "R.A._(ICRF)": "09 59 21.30", "DEC__(ICRF)": "+01 26 58.6", "delta": "2.42030495274534", "deldot": "17.5555602", "S-T-O": "12.5716", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.499106+2461135.499575+2461135.502393+2461135.502860+2461135.542007+2461136.519937+2461136.520405+2461136.522893+2461136.523360+2461136.655349+2461137.570352+2461137.570818+2461137.573307+2461137.573781+2461137.607132+2461137.607620+2461137.610117+2461137.665759+2461137.668009+2461137.668477+2461138.575896+2461138.579249+2461140.578608+2461140.579073+2461140.580841+2461140.581307+2461141.572401+2461141.574722+2461141.575195+2461141.624841+2461141.625313+2461141.671771+2461141.672242+2461142.567251+2461142.570154+2461143.554201+2461143.554664+2461143.556432+2461143.556896+2461144.560090+2461144.565533+2461144.565999+2461144.567945+2461144.592619+2461145.625832+2461145.626296+2461145.633209+2461145.633674+2461146.580392+2461146.591951+2461151.527742+2461151.528208+2461151.531830+2461151.532386+2461151.534926+2461151.535392+2461152.582715+2461152.583180+2461152.585090+2461152.585562%27>

### EV-RUBIN-0032 — JPL Horizons topocentric ephemeris for 252444 (2001 TB192) at 38 Rubin detection epochs (batch 2/2, MJD_TAI→JD_UTC minus 37 s): RA/Dec (ICRF astrometric), observer range delta, and S-T-O phase angle, observed from site X05 (Simonyi Survey Telescope, Rubin Observatory).

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.563925+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461178.501735+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.498732+2461180.499208%27>
- **Query parameters:** `{"COMMAND": "252444", "CENTER": "X05@399", "QUANTITIES": "1,20,24", "TLIST": "'2461160.505674 2461160.506151 2461160.507963 2461160.508437 2461160.569792 2461160.570261 2461160.572103 2461160.572570 2461161.590614 2461161.591085 2461161.593001 2461161.593484 2461162.563925 2461162.565776 2461162.567634 2461162.569513 2461172.501880 2461172.502342 2461172.504223 2461172.504689 2461173.480362 2461173.480832 2461173.487439 2461173.487902 2461177.486414 2461178.501735 2461178.504214 2461178.504696 2461179.480135 2461179.480768 2461179.482788 2461179.483255 2461180.469627 2461180.481979 2461180.491217 2461180.491683 2461180.498732 2461180.499208'", "note": "JD_UTC = midpointMjdTai + 2400000.5 …`
- **Retrieved (UTC):** 2026-12-21T09:58:20Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/rubin_asteroids/20261221T095757Z/evidence_raw/EV-RUBIN-0032_horizons.api` · 11,774 bytes · `unknown`
- **SHA-256:** `5d561506f71a3cb902a727a72920b394db440832da89cbdc8b06af273af3c626`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN:SC.fff": "2026-Apr-30 00:08:10.234", "col1": "", "col2": "m", "R.A._(ICRF)": "09 58 24.05", "DEC__(ICRF)": "+02 38 24.9", "delta": "2.72465461282576", "deldot": "23.5804367", "S-T-O": "16.9093", "col8": ""}, {"Date__(UT)__HR:MN:SC.fff": "2026-Apr-30 00:08:51.446", "col1": "", "col2": "m", "R.A._(ICRF)": "09 58 24.05", "DEC__(ICRF)": "+02 38 25.0", "delta": "2.72466110926484", "deldot": "23.5817103", "S-T-O": "16.9094", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the JPL orbit solution to predict the asteroid's astrometric ICRF position, topocentric range and Sun-Target-Observer phase angle at each Rubin exposure midpoint. Using CENTER='X05@399' places the observer at the Simonyi Survey Telescope on Cerro Pachón, removing geocentric parallax (up to ~1-4 arcsec for main-belt objects). Subtracting the prediction from the Rubin observed position gives the O-C residual that tests the SSP association and orbit.
- **Caveats:** Horizons predictions use the current JPL orbit solution (which already includes some Rubin astrometry), so residuals test consistency rather than a fully independent orbit. Horizons TLIST is in UTC while Rubin midpointMjdTai is TAI; we subtract TAI-UTC = 37 s. The S-T-O angle differs from the true phase angle by a few arcsec. TLIST is limited to ~80 epochs per call, hence batching.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27252444%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-03%27&STOP_TIME=%272026-05-21%27&STEP_SIZE=%2710+d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27&TLIST=%272461160.505674+2461160.506151+2461160.507963+2461160.508437+2461160.569792+2461160.570261+2461160.572103+2461160.572570+2461161.590614+2461161.591085+2461161.593001+2461161.593484+2461162.563925+2461162.565776+2461162.567634+2461162.569513+2461172.501880+2461172.502342+2461172.504223+2461172.504689+2461173.480362+2461173.480832+2461173.487439+2461173.487902+2461177.486414+2461178.501735+2461178.504214+2461178.504696+2461179.480135+2461179.480768+2461179.482788+2461179.483255+2461180.469627+2461180.481979+2461180.491217+2461180.491683+2461180.498732+2461180.499208%27>
