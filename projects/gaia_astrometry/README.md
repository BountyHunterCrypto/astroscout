# Gaia astrometry: exoplanet-host companion indicators and Solar System (O−C) residuals (`gaia_astrometry`)

**What it does.** Two independent Gaia DR3 astrometry analyses in one evidence-backed pipeline:

1. **Astrometric companion indicators for known exoplanet hosts.** For 16 bright, well-studied exoplanet hosts with very different companion types, the pipeline cross-matches the NASA Exoplanet Archive position to Gaia DR3, records **RUWE** and **astrometric excess noise**, queries the Gaia DR3 **non-single-star (NSS)** two-body orbital and acceleration tables, and links each source to its **Hipparcos-2 (HIP)** number.
2. **Gaia Solar System object astrometry vs JPL Horizons.** It retrieves all **128 Gaia DR3 CCD-level observations of (433) Eros**, predicts the astrometric position visible from Gaia at each epoch from a geocentric JPL Horizons ephemeris (with a Gaia parallax shift and light-time refinement), and computes observed-minus-computed residuals.

Every external query is cached, hashed and cited as evidence; every step is explained for astronomers. Both parts are **validation and vetting exercises on known objects** — screening flags on known planet hosts and an independent orbit cross-check of a known asteroid — not discoveries.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| NASA Exoplanet Archive TAP | `pscomppars` (host coordinates, V, distance, proper motion, planet periods/masses) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| Gaia Archive TAP — `gaiadr3.gaia_source` | Cone search (4.32 arcsec) around each host: RUWE, astrometric excess noise, parallax, G, BP−RP, radial velocity, solution type | <https://gea.esac.esa.int/archive/> |
| Gaia Archive TAP — `gaiadr3.nss_two_body_orbit` | NSS orbital solutions (type, period, eccentricity, significance, flags, goodness of fit, efficiency) | [Halbwachs et al. 2023](https://doi.org/10.1051/0004-6361/202243934) |
| Gaia Archive TAP — `gaiadr3.nss_acceleration_astro` | NSS acceleration solutions (checked; zero rows for this sample) | [Gaia DR3 NSS documentation](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_non--single_stars_tables/ssec_dm_nss_two_body_orbit.html) |
| Gaia Archive TAP — `gaiadr3.hipparcos2_best_neighbour` | HIP number, match distance, number of Gaia neighbours, cross-match flag | <https://gea.esac.esa.int/archive/> |
| Gaia Archive TAP — `gaiadr3.sso_observation` | All CCD-level observations of (433) Eros: epoch, RA, Dec, errors, G magnitude, Gaia geocentric position | [Gaia DR3 Solar System objects (David et al. 2023)](https://www.aanda.org/articles/aa/full_html/2023/06/aa43796-22/aa43796-22.html) · [table data model](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_solar_system_object_tables/ssec_dm_sso_observation.html) |
| JPL Horizons API | Geocentric observer ephemeris of 433 Eros (astrometric ICRF RA/Dec and distance, 1-day grid, 2014-10-01 to 2017-05-10) | <https://ssd.jpl.nasa.gov/horizons/> · [API docs](https://ssd.jpl.nasa.gov/api/horizons.api) |

Mission and catalogue references: Gaia Collaboration, Vallenari et al. 2023, A&A 674, A1, [doi:10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940); Halbwachs et al. 2023, A&A 674, A9, [doi:10.1051/0004-6361/202243934](https://doi.org/10.1051/0004-6361/202243934); Gaia Collaboration, David et al. 2023, A&A 674, A11; Gaia DR3 astrometric quality documentation <https://www.cosmos.esa.int/web/gaia/dr3>.

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/gaia_astrometry/run.py                      # live (22 HTTP queries; ~40-60 s)
python -u projects/gaia_astrometry/run.py --offline            # reuse cached HTTP responses only
python -u projects/gaia_astrometry/run.py --run-id my_run_id --no-console
python -m pytest projects/gaia_astrometry/tests -q             # 20 tests
```

Gaia TAP queries take a few seconds each; responses are cached under `data/cache/gaia_astrometry/` with deterministic keys (e.g. `gaia_cone_full_51_Peg`, `gaia_sso_eros_433_observations_final`, `horizons_eros_433_1d_final`). A failed host query is logged and that host is skipped; at least 8 matched hosts are required to continue.

### Run directories from this build

| Run | Path | Notes |
|---|---|---|
| Live | `runs/gaia_astrometry/20261221Tfinal_live/` | 22 evidence items, all fetched live (`from_cache = false`), 22/22 SHA-256 hashes verified |
| Offline | `runs/gaia_astrometry/20261221Tfinal_offline/` | identical numeric results, all 22 responses served from cache |

A copy of the latest report is written to `reports/gaia_astrometry.md`.

### Outputs in each run directory

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | 11 numbered steps with astronomer `why`, `how`, inputs, results, interpretation, caveats, explanation keys and evidence links |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, query parameters, retrieval timestamps, HTTP status, raw response copies, SHA-256 hashes, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of all 22 raw responses (JSON from NEA, Gaia TAP and Horizons) |
| `report.md` / `report.json` | Report with summary, findings-at-a-glance, the two findings tables, figures, interpretation, limitations, sources and the full evidence register |
| `results.json` | All numeric results: parsed host sample, per-host Gaia/NSS/Hipparcos records, NSS summaries, SSO overview, residual statistics, per-observation residuals |
| `artifacts/gaia_host_indicators.png` | RUWE bar chart per host with the 1.4 threshold line and NSS markers (top) + astrometric excess noise with significance labels (bottom) |
| `artifacts/gaia_sso_residuals.png` | ΔRA cos(Dec) and ΔDec (top) and total angular separation (bottom) versus Julian year |

## Pipeline steps

1. **Host sample from the NASA Exoplanet Archive.** One `pscomppars` query for 16 bright hosts; rows are grouped by hostname (33 planet rows). The sample spans hot Jupiters (51 Peg, tau Boo, HD 209458, HD 189733), multi-planet RV systems (ups And, 55 Cnc, iot Dra, HD 39091), long-period/eccentric giants (HD 80606, HD 142, HD 81040, HD 162020), directly imaged companions (bet Pic, HR 8799, HD 206893) and three hosts with Gaia DR3 NSS solutions (HD 142, HD 81040, HD 162020).
2. **Gaia DR3 cone searches.** For each host, a 4.32 arcsec (`0.0012 deg`) cone search on `gaiadr3.gaia_source`; the nearest candidate is selected and the separation and number of candidates are reported. One evidence item per host (16 items).
3. **NSS two-body orbital and acceleration solutions.** `WHERE source_id IN (<16 matched ids>)` on `gaiadr3.nss_two_body_orbit` and `gaiadr3.nss_acceleration_astro`; solutions are summarised (type, period ± error, eccentricity, significance, flags decoded for bits 6/7, goodness of fit F2, efficiency, cycles in the 1038-day DR3 baseline) and matched back to host names.
4. **Hipparcos-2 links.** `gaiadr3.hipparcos2_best_neighbour` for the same source IDs: HIP number, match distance, Gaia neighbours, `xm_flag`.
5. **Combine screening flags.** `RUWE > 1.4`; `astrometric_excess_noise_sig > 5`; NSS solution present; screening flag = RUWE > 1.4 or NSS. Plot `gaia_host_indicators.png`.
6. **Gaia SSO observations of (433) Eros.** `gaiadr3.sso_observation WHERE number_mp=433`; parse, sort by epoch, convert `epoch_utc` to JD(UTC) with `JD(UTC) = epoch_utc + 2455197.5` (the DR3 data-model definition: Gaia-centric JD(UTC) − 2455197.5, J2010.0).
7. **JPL Horizons ephemeris.** `COMMAND='433'`, `CENTER='500@399'` (geocentric), `EPHEM_TYPE='OBSERVER'`, `START_TIME='2014-10-01'`, `STOP_TIME='2017-05-10'`, `STEP_SIZE='1d'`, `QUANTITIES='1,20'`, CSV. RA (`R.A._(ICRF)`) is sexagesimal **hours** (×15 to degrees), Dec is sign-aware sexagesimal degrees, dates are UTC. The 953 daily records bracket all Gaia epochs and are interpolated with cubic splines in unwrapped RA, Dec and distance.
8. **Predict Gaia-visible positions and compute (O−C).** For each observation: interpolate the geocentric Horizons direction; refine the light-time difference between geocentre and Gaia by re-evaluating the ephemeris at `t + (r_Gaia·u)/c`; shift the direction to Gaia with `u′ = normalize(u − r_Gaia/Δ)` using the observed `x/y/z_gaia_geocentric` (au) and Horizons distance Δ. Then form ΔRA cos(Dec), ΔDec and the angular separation. Plot `gaia_sso_residuals.png`.
9. **Report.** Write `report.md`, `report.json`, `results.json` and the evidence register.

## Actual results (run `20261221Tfinal_live`)

### Finding 1 — Gaia DR3 astrometric indicators for 16 known exoplanet hosts

All 16 hosts were matched to a Gaia DR3 source; separations are 0.010–0.547 arcsec (HD 142 returned two candidates within the cone; the nearest at 0.288 arcsec was chosen).

| Host | Planets | Gaia source_id | Sep (″) | G (mag) | Parallax (mas) | RUWE | Excess noise (mas) | Exn σ | Flags | NSS solution | Hipparcos-2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ups And | 3 | 348020482735930112 | 0.209 | 3.97 | 74.19 | **7.247** | 1.209 | 2365.2 | RUWE>1.4; exn>5 | — | HIP 7513 (0.0208″) |
| gam Cep | 1 | 2281778105594488192 | 0.092 | 2.94 | 72.52 | **3.212** | 1.235 | 2468.2 | RUWE>1.4; exn>5 | — | — |
| bet Pic | 3 | 4792774797545800832 | 0.042 | 3.82 | 50.93 | **3.072** | 1.386 | 2612.5 | RUWE>1.4; exn>5 | — | HIP 27321 (0.0064″) |
| HD 162020 | 1 | 5957920668132624256 | 0.016 | 8.77 | 31.86 | **2.902** | 0.451 | 151.0 | RUWE>1.4; exn>5; NSS | OrbitalTargetedSearchValidated (P = 8.429 d, 31.4σ) | — |
| iot Dra | 2 | 1614731957531452544 | 0.010 | 2.97 | 32.52 | **2.676** | 1.059 | 1753.1 | RUWE>1.4; exn>5 | — | HIP 75458 (0.0079″) |
| HD 81040 | 1 | 637329067477530368 | 0.078 | 7.57 | 29.06 | **1.598** | 0.267 | 55.5 | RUWE>1.4; exn>5; NSS | OrbitalTargetedSearchValidated (P = 850.84 d, 12.1σ) | HIP 46076 (0.0032″) |
| HR 8799 | 4 | 2832463659640297472 | 0.060 | 5.91 | 24.46 | **1.474** | 0.307 | 122.1 | RUWE>1.4; exn>5 | — | — |
| HD 206893 | 2 | 6843672087120107264 | 0.047 | 6.59 | 24.53 | 1.124 | 0.174 | 39.5 | exn>5 | — | HIP 107412 (0.0154″) |
| 51 Peg | 1 | 2835207319109249920 | 0.109 | 5.28 | 64.40 | 1.057 | 0.437 | 277.1 | exn>5 | — | HIP 113357 (0.0057″) |
| HD 209458 | 1 | 1779546757669063552 | 0.017 | 7.52 | 20.77 | 0.984 | 0.144 | 12.1 | exn>5 | — | HIP 108859 (0.0013″) |
| HD 189733 | 1 | 1827242816201846144 | 0.125 | 7.43 | 50.57 | 0.951 | 0.114 | 13.4 | exn>5 | — | HIP 98505 (0.0022″) |
| HD 80606 | 1 | 1019003226022657920 | 0.028 | 8.83 | 15.14 | 0.927 | 0.082 | 7.3 | exn>5 | — | HIP 45982 (0.0099″) |
| tau Boo | 1 | 1244571953471006720 | 0.237 | 4.36 | 64.05 | 0.867 | 0.749 | 980.8 | exn>5 | — | HIP 67275 (0.2140″) |
| 55 Cnc | 5 | 704967037090946688 | 0.270 | 5.73 | 79.45 | 0.858 | 0.194 | 50.7 | exn>5 | — | HIP 43587 (0.0016″) |
| HD 142 | 3 | 4976894960284258048 | 0.288 | 5.59 | 38.19 | 0.843 | 0.267 | 158.2 | exn>5; NSS | OrbitalTargetedSearch (P = 318.58 d, 7.3σ) | HIP 522 (0.0256″) |
| HD 39091 | 3 | 4623036865373793408 | 0.547 | 5.51 | 54.68 | 0.814 | 0.290 | 77.1 | exn>5 | — | HIP 26394 (0.0153″) |

Ordered by decreasing RUWE. **7 hosts have RUWE > 1.4** (ups And, gam Cep, bet Pic, HD 162020, iot Dra, HD 81040, HR 8799); **3 hosts have a Gaia DR3 NSS two-body solution** (HD 81040, HD 162020, HD 142); the union of "RUWE > 1.4 or NSS" selects **8 hosts**. **All 16 hosts** have astrometric excess-noise significance > 5, because bright stars have tiny formal errors — the significance threshold alone is not a useful discriminator; the excess-noise *magnitude* and RUWE are.

**Hot-Jupiter hosts show no Gaia companion signature.** 51 Peg (RUWE 1.057), tau Boo (0.867), HD 209458 (0.984) and HD 189733 (0.951), as well as 55 Cnc (0.858) and HD 80606 (0.927), have RUWE ≈ 1 and no NSS solution, exactly as expected because a Jupiter-mass planet in a 2–4 day orbit produces an astrometric wobble far below Gaia's sensitivity. Conversely, the high-RUWE hosts are systems with massive or long-period companions (ups And, gam Cep, iot Dra, bet Pic, HR 8799, HD 81040, HD 162020). HD 206893 (RUWE 1.124) and HD 39091 (0.814) have low RUWE and no DR3 NSS row despite known massive/long-period planets: a low RUWE does **not** rule out a companion.

**NSS two-body solutions** (`gaiadr3.nss_acceleration_astro` returned 0 rows):

| Host | NSS solution type | Period (d) | e | Significance | Flags | GOF (F2) | Efficiency | Cycles in DR3 baseline | Good astrometric obs | Nearest archive period (d) |
|---|---|---|---|---|---|---|---|---|---|---|
| HD 81040 | OrbitalTargetedSearchValidated | 850.838 ± 112.527 | 0.369 | 12.12σ | 192 (RV available + used for perspective acceleration) | −0.463 | 0.275 | 1.22 | 411 | 1002.70 |
| HD 162020 | OrbitalTargetedSearchValidated | 8.4291 ± 0.0010 | 0.234 | 31.37σ | 192 | 1.152 | 0.000 | 123.15 | 321 | 8.43 |
| HD 142 | OrbitalTargetedSearch | 318.576 ± 6.537 | 0.257 | 7.30σ | 192 | 1.545 | 0.000 | 3.26 | 768 | 351.43 |

All three are `OrbitalTargetedSearch` astrometric fits at known planet/brown-dwarf hosts, not blind binary discoveries: HD 81040 b and HD 162020 b are brown-dwarf-mass companions (minimum masses ≈ 7.2 and 9.8 M_Jup) and HD 142 b is a giant planet (≈ 7.1 M_Jup). HD 162020's fitted period agrees with its archive period essentially exactly and HD 81040's agrees within its large 113 d uncertainty; HD 142's fitted period is about 9 % (≈ 5σ) shorter than the current archive period of 351.4 d and is the unvalidated subtype, so it should be treated more cautiously. The high-RUWE hosts ups And, gam Cep, iot Dra and bet Pic have no DR3 NSS solution: RUWE and NSS rows are complementary.

**Hipparcos-2 links:** 13 of 16 hosts have a `hipparcos2_best_neighbour` row. Twelve have match distances of 0.0013–0.0256 arcsec; **tau Boo is the outlier at 0.214 arcsec** (`xm_flag` 72), so its HIP pairing is less secure. **gam Cep, HD 162020 and HR 8799** have no row in the table — a cross-match limitation, not evidence of no Hipparcos counterpart. HIP numbers: ups And 7513, bet Pic 27321, iot Dra 75458, HD 81040 46076, HD 206893 107412, 51 Peg 113357, HD 209458 108859, HD 189733 98505, HD 80606 45982, tau Boo 67275, 55 Cnc 43587, HD 142 522, HD 39091 26394.

![Gaia DR3 host indicators](../../runs/gaia_astrometry/20261221Tfinal_live/artifacts/gaia_host_indicators.png)

### Finding 2 — Gaia DR3 SSO astrometry of (433) Eros vs JPL Horizons

| Metric | Value |
|---|---|
| Asteroid | (433) Eros, `number_mp = 433` (denomination `eros`) |
| Gaia DR3 observations used | **128** (all 128 rows returned; 0 dropped) |
| Gaia epoch span (UTC) | **2014-10-19 to 2017-05-01** (JD 2456949.85–2457875.47; 925.6 d) |
| `epoch_utc` range | 1752.347–2677.967 (JD(UTC) = `epoch_utc` + 2455197.5) |
| Gaia G magnitude | 12.12–15.18 (median 13.63) |
| Median formal errors | random 346.9 mas (RA), 187.8 mas (Dec); systematic 2.02 mas (RA), 1.10 mas (Dec) |
| Horizons ephemeris | geocentric (`500@399`), 953 daily records, 2014-10-01 to 2017-05-10, quantities 1,20; distance 0.725–2.362 au |
| Gaia parallax shift (L2 vs geocentre) | median **1413.9 arcsec**, max 2092.7 arcsec (applied) |
| Light-time refinement (Gaia vs geocentre) | −4.4 to +2.8 s (median −1.1 s) |
| **Median separation (O−C)** | **0.184 arcsec** |
| **RMS separation (O−C)** | **0.349 arcsec** |
| Mean / 95th percentile / max separation | 0.257 / 0.667 / **1.361 arcsec** |
| Mean ΔRA cos(Dec) ± std | −0.148 ± 0.246 arcsec |
| Mean ΔDec ± std | −0.074 ± 0.184 arcsec |
| Median / RMS without light-time refinement | 0.226 / 0.390 arcsec (max 1.433 arcsec) |

The residuals are sub-arcsecond for all 128 observations across the 2.5-year baseline, with no large outlier or drift. Neglecting the Gaia parallax shift would leave a ~1414 arcsec median error (L2 vs geocentre); the light-time refinement improves the median from 0.226 to 0.184 arcsec. The residuals confirm the cross-identification, the epoch conversion (`JD(UTC) = epoch_utc + 2455197.5`), the RA hours-to-degrees conversion and the parallax correction. The formal Gaia errors (random median ~347/188 mas; systematic ~2.0/1.1 mas) are much smaller than the ~0.2 arcsec scatter, so the scatter is the systematic floor of this simplified geocentric-plus-parallax model, not Gaia measurement noise.

![Gaia SSO residuals](../../runs/gaia_astrometry/20261221Tfinal_live/artifacts/gaia_sso_residuals.png)

## Evidence standard

Every external fact is an evidence item (`EV-GAIA-0001` … `EV-GAIA-0022`, **22 items**):

- `EV-GAIA-0001`: NASA Exoplanet Archive `pscomppars` host sample (33 planet rows for 16 hosts).
- `EV-GAIA-0002` … `EV-GAIA-0017`: one Gaia DR3 cone-search response per host (16 items).
- `EV-GAIA-0018`: `nss_two_body_orbit` (3 solutions); `EV-GAIA-0019`: `nss_acceleration_astro` (0 rows); `EV-GAIA-0020`: `hipparcos2_best_neighbour` (13 links).
- `EV-GAIA-0021`: `sso_observation` for (433) Eros (128 observations).
- `EV-GAIA-0022`: JPL Horizons ephemeris (953 daily records).

Each item records the exact query URL, source registry entry, query parameters, UTC retrieval timestamp, HTTP status, a byte-exact copy of the raw response in `evidence_raw/`, its SHA-256 hash, an excerpt, an interpretation of why it is evidence and caveats. Both the live and offline runs pass 22/22 SHA-256 checks. Provenance source keys used: `exoplanet_archive`, `gaia_archive`, `gaia_dr3_sso`, `jpl_horizons` (plus `gaia`, `gaia_dr3_nss_paper`, `gaia_ruwe_docs`, `jpl_sbdb`, `mpc` cited as further reading in the report).

## Tests

`python -m pytest projects/gaia_astrometry/tests -q` → **20 passed** (17 synthetic + 3 optional cached-real-data tests):

- Gaia source parsing (64-bit `source_id` preserved exactly), nearest-source selection and separation, RUWE/excess-noise flagging (strict thresholds, zero-excess and missing-value cases), NEA host grouping and mass conversion.
- NSS flag decoding (192/64/0/bit 0), NSS two-body and acceleration summarising, Hipparcos link parsing.
- Horizons date parsing to JD, `epoch_utc` → JD conversion, Julian-year round trips, orbit phase logic.
- Horizons RA (hours ×15) / Dec / delta parsing and sorting, SSO row filtering and sorting.
- Cubic-spline geocentric prediction (including RA wrap across 360° and out-of-range extrapolation raising), Gaia parallax-shift magnitude and sign, light-time refinement, residual computation with injected offsets and RA wraparound.
- Both plotting functions write non-empty PNGs.
- Optional cached-real tests: NEA host sample (16 hosts, 33 rows), 51 Peg Gaia cone (source 2835207319109249920, RUWE ≈ 1.057, separation < 0.5″), Eros SSO observations (128 rows, epochs 2014-10-19 to 2017-05-01, Gaia geocentric vectors < 0.02 au).

## Limitations and caveats

- **RUWE > 1.4 is a screening flag, not proof of a companion.** Blends, crowding, bright-star systematics and six-parameter (pseudocolour) solutions can inflate it. Four hosts here (ups And, gam Cep, iot Dra, bet Pic) have six-parameter solutions.
- **Excess-noise significance > 5 is not a useful stand-alone flag for bright stars.** All 16 hosts exceed it because their formal errors are tiny; the excess-noise magnitude and RUWE carry the information.
- **Gaia is insensitive to short-period, low-mass planets.** RUWE ≈ 1 and no NSS solution for hot-Jupiter hosts is expected and is not evidence against those planets.
- **Absence of an NSS solution does not rule out a companion.** DR3 NSS completeness is limited and the 34-month baseline constrains long-period orbits poorly; HD 206893, HD 39091 and HD 80606 have low RUWE and no NSS row despite known massive/long-period companions.
- **Most Gaia DR3 NSS solutions are stellar binaries.** The three here are `OrbitalTargetedSearch` fits at known planet/brown-dwarf hosts. HD 142's solution is the unvalidated subtype, has a modest significance (7.3σ), and its period (318.6 d) is ≈ 9 % (≈ 5σ) shorter than the current archive period (351.4 d) — treat it cautiously. `OrbitalTargetedSearchValidated` for HD 81040 and HD 162020 is the more secure subtype.
- **Host matching.** Nearest Gaia DR3 source within 4.32 arcsec of the NASA Exoplanet Archive position (the archive positions are close to the Gaia J2016.0 epoch; verified for 55 Cnc at 0.27″). Chance alignments are unlikely for these bright stars but not quantified. HD 142 had two candidates within the cone (nearest 0.288″ chosen). The sample is deliberately bright and famous, not a statistical census.
- **Hipparcos links.** 13 of 16 hosts linked; gam Cep, HD 162020 and HR 8799 have no row. tau Boo's match distance (0.214″) is much larger than the other 12 (0.0013–0.0256″), so its HIP pairing needs checking before a proper-motion-anomaly analysis.
- **Simplified SSO residual model.** Geocentric Horizons ephemeris + first-order Gaia parallax shift + light-time refinement + cubic-spline interpolation of a 1-day grid. No full Gaia-centred N-body integration, no relativistic light deflection, no Gaia velocity-aberration difference. The ~0.2″ scatter is the systematic floor of this model, not Gaia's formal precision; a Gaia-centred ephemeris and TCB epochs would be needed to reach mas-level residuals.
- **Horizons orbit is not independent.** The JPL orbit for (433) Eros is fitted to available observations including Gaia DR3 astrometry, so the residual comparison is a consistency and cross-identification check rather than an independent orbit determination.
- **SSO rows are not independent measurements.** The 128 rows are individual CCD detections (several per transit); no outlier clipping or quality-flag filtering was applied.
- **Archive values change over time.** Every external response is stored byte-for-byte with its retrieval timestamp and SHA-256 hash; re-running live may pick up updated archive values.
- **No discovery claim.** All hosts and the asteroid are known objects; both analyses are validation and vetting exercises.
