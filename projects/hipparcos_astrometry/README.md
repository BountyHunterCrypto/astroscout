# Hipparcos–Gaia proper-motion anomaly screening of known exoplanet hosts (`hipparcos_astrometry`)

**What it does.** Pairs Hipparcos-2 astrometry (van Leeuwen 2007, VizieR `I/311/hip2`, epoch **J1991.25**) with Gaia DR3 astrometry (epoch **J2016.0**) for a curated sample of **15 bright, well-known exoplanet hosts** spanning hot Jupiters, warm/cool giants, an eccentric giant, directly imaged companions and evolved stars. For every star with both epochs it measures the **24.75-yr long-baseline proper motion** `mu_HG` from the two positions, compares it with the Hipparcos and Gaia proper motions with full uncertainty propagation, computes 1D and 2D anomaly significances, flags **acceleration candidates**, and interprets each flag alongside the system's **known planets** (reflex acceleration and velocity scales from the NASA Exoplanet Archive parameters).

This is a transparent, simplified version of the **Hipparcos–Gaia Catalog of Accelerations (HGCA; Brandt 2021)** methodology. It is a screening and interpretation exercise on known systems — **not a planet search and not a new-discovery claim**. A significant anomaly means the star is accelerating; it can be caused by a massive planet, a brown dwarf, a stellar companion, a debris disk or catalogue systematics.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| NASA Exoplanet Archive TAP (`pscomppars`) | Host sample, coordinates, known planets (period, eccentricity, minimum mass `pl_bmasse` in Earth masses, semi-major axis, host mass) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| Hipparcos-2, VizieR `I/311/hip2` (van Leeuwen 2007) | J1991.25 positions, proper motions, parallaxes, formal errors (`e_RArad`, `e_DErad`, `e_pmRA`, `e_pmDE`), `Hpmag` | <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2> · [Harvard ASU mirror](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2) · DOI [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) |
| Gaia DR3 `gaiadr3.hipparcos2_best_neighbour` | Canonical HIP ↔ Gaia `source_id` link with cross-match separation and quality flags | <https://gea.esac.esa.int/archive/> · [Gaia DR3](https://www.cosmos.esa.int/web/gaia/dr3) |
| Gaia DR3 `gaiadr3.gaia_source` | J2016.0 positions, parallaxes, proper motions, formal errors, RUWE, G magnitude, radial velocity | <https://gea.esac.esa.int/archive/> · DOI [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |
| HGCA methodology (Brandt 2021) | Reference for the Hipparcos–Gaia long-baseline proper-motion anomaly | DOI [10.3847/1538-4365/abf93c](https://doi.org/10.3847/1538-4365/abf93c) |

The main CDS VizieR host was unreachable from this machine, so Hipparcos-2 is queried through the **Harvard VizieR mirror** (`https://vizier.cfa.harvard.edu/viz-bin/asu-tsv`) via `astroscout_core.crossmatch.vizier_asu`. Gaia queries use the official ESA TAP service via `astroscout_core.crossmatch.gaia_tap`.

### Notes from verifying the data recipes

- `gaiadr3.hipparcos2_best_neighbour` in Gaia DR3 has columns `source_id, original_ext_source_id, angular_distance, number_of_neighbours, xm_flag` — there is **no `number_of_mates` column** in this table (a query requesting it returns HTTP 400). The pipeline selects `xm_flag` instead.
- `I/311/hip2` provides position errors `e_RArad`, `e_DErad` (mas) and Gaia `gaia_source` provides `ra_error`, `dec_error` (mas); these are requested and used for the position-error propagation in `mu_HG` (with documented fallbacks if missing).
- The NEA query uses `sy_vmag < 9.5` (not 6.5) so that the key hot-Jupiter, eccentric and imaging hosts HD 209458 (V = 7.65), HD 189733 (V = 7.67), HD 206893 (V = 6.69) and HD 80606 (V = 9.06) are included. The literal brightest-first ordering of the query is dominated by evolved stars, so the pipeline takes a **pre-specified curated subset of 15 hosts from the 932 returned rows** (all 15 verified present in the response).
- Only **11 of 15** hosts have a canonical `hipparcos2_best_neighbour` row. For the four missing hosts (gam Cep, HR 8799, eps Eri, HD 62509) the pipeline runs a **fallback cone search** (radius 5 arcsec) on `gaiadr3.gaia_source` at the Hipparcos position propagated to J2016.0 and accepts a unique five-parameter source within **2 arcsec**. This recovers gam Cep (1.04″), HR 8799 (0.015″) and eps Eri (0.014″); HD 62509 (Pollux, V = 1.13) has no Gaia DR3 five-parameter solution and is recorded as unmatched.

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/hipparcos_astrometry/run.py              # live (re-queries the archives, refreshes the cache)
python -u projects/hipparcos_astrometry/run.py --offline    # reuse cached HTTP responses only
python -u projects/hipparcos_astrometry/run.py --run-id my_run --no-console
python -m pytest projects/hipparcos_astrometry/tests -q     # 21 tests
python scripts/verify_evidence.py --project hipparcos_astrometry
```

Each run creates `runs/hipparcos_astrometry/<UTC timestamp>/` containing:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | 9-step run log with astronomer `why` / `how` / `interpretation` / `caveats`, inputs, results, evidence links and valid glossary `explanation_keys` |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval timestamps, raw response copies, SHA-256 hashes, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (1 NEA JSON, 15 VizieR TSV, 1 Gaia best-neighbour JSON, 4 Gaia cone-search JSON, 1 Gaia source JSON) |
| `report.md` / `report.json` | Final report: summary, findings table, sample/astrometry tables, method, per-host interpretation, limitations, full evidence register |
| `results.json` | All numeric results: per-host NEA, Hipparcos, Gaia, link, PMa metrics, residuals, interpretations, counts, evidence IDs |
| `artifacts/hipparcos_gaia_pma.png` | Three-panel figure: per-host 2D anomaly significances (metrics a/b/c) with 4σ and 5σ threshold lines; `mu_HG` vs Gaia proper motion for RA* and Dec with error bars and the 1:1 line |
| `artifacts/hipparcos_gaia_pma.csv` | Flat table of all per-host PMa inputs and metrics |

A copy of the latest report is written to `reports/hipparcos_astrometry.md`.

## Pipeline steps

1. **Select the host sample and known-planet context (NASA Exoplanet Archive).** One TAP query to `pscomppars` (`sy_vmag < 9.5`, discovery method Radial Velocity or Imaging, ordered by V) returns 932 rows for 678 distinct hosts; the 15 pre-specified hosts are extracted with their planets, periods, eccentricities, masses, semi-major axes and stellar masses. Sample: 51 Peg, ups And, tau Boo, 55 Cnc, HD 209458, HD 189733, gam Cep, iot Dra, HD 39091 (pi Men), HD 80606, HD 206893, bet Pic, HR 8799, eps Eri, HD 62509 (Pollux).
2. **Query Hipparcos-2 per host (VizieR `I/311/hip2`, Harvard mirror).** A 60 arcsec cone search around each NEA position; VizieR units/dash rows are skipped and the candidate closest to the target **after propagating each Hipparcos candidate to J2016.0 with its own proper motion** is selected. All 15 hosts match; raw TSV stored as one evidence item per host.
3. **Link to Gaia DR3 via `gaiadr3.hipparcos2_best_neighbour`.** One small `IN (...)` query for the 15 HIP numbers returns 11 canonical links, each with `number_of_neighbours = 1`.
4. **Fallback Gaia cone search for the four unlinked hosts.** Propagate the Hipparcos position to J2016.0 and query `gaiadr3.gaia_source` in a 5 arcsec cone; accept the nearest five-parameter source within 2 arcsec. Recovers gam Cep, HR 8799 and eps Eri; HD 62509 has no Gaia DR3 five-parameter solution (only a G = 14.7 background star 13″ away, rejected).
5. **Retrieve Gaia DR3 astrometry** for all 14 linked `source_id`s in one query (positions, parallaxes, proper motions, errors, RUWE, G magnitude, radial velocity).
6. **Compute PMa metrics** for every host with both epochs (14 hosts): `mu_HG`, metrics (a), (b), (c), position-space residuals, 1D/2D significances and flags.
7. **Interpret alongside known planets.** For each planet estimate the stellar reflex velocity semi-amplitude `K` (mas/yr) and characteristic acceleration (mas/yr²) from the NEA period, minimum mass, semi-major axis, eccentricity, host mass and Hipparcos parallax; compare the observed proper-motion difference with `2K`. Flags are labelled "acceleration candidate consistent with a massive companion" (or "exceeds known-planet reflex scale"), never "planet detection".
8. **Plot and write the results table.**
9. **Write `report.md`/`report.json`, `results.json` and the evidence register.**

## Method and formulas (implemented in `pipeline.py`, unit-tested)

With Hipparcos-2 at J1991.25 and Gaia DR3 at J2016.0, **ΔT = 24.75 yr**:

- Tangent-plane position difference: `Δα* = (α_G − α_H) cos δ_mean`, `Δδ = δ_G − δ_H` (mas; RA wrap handled).
- Long-baseline proper motion: `μ_HG = Δposition / ΔT` (mas/yr), with `σ(μ_HG) = sqrt(σ_pos,H² + σ_pos,G²) / ΔT` using Hipparcos `e_RArad/e_DErad` and Gaia `ra_error/dec_error` (fallbacks 1.0 mas and 0.1 mas if missing; flagged in the results).
- **(a) `gaia_minus_hip`:** `dμ = μ_G − μ_H`, `σ = sqrt(σ_μG² + σ_μH²)` per component. Classic Gaia−Hipparcos proper-motion difference.
- **(b) `hg_minus_gaia`:** `dμ = μ_HG − μ_G`, `σ = sqrt(σ_μHG² + σ_μG²)` per component. In position space: residual `Δposition − μ_G ΔT` (mas).
- **(c) `hg_minus_hip`:** `dμ = μ_HG − μ_H`, `σ = sqrt(σ_μHG² + σ_μH²)` per component. In position space: residual `Δposition − μ_H ΔT`, i.e. the consistency check of the observed position difference with the Hipparcos proper motion propagated over 24.75 yr.
- Per component `z = dμ/σ`; 2D significance `χ_2D = sqrt(z_RA² + z_Dec²)`.
- **Flag rule:** any of (a), (b), (c) with `χ_2D >= 4.0` **or** any single component `|z| >= 4.0`. **Strong tier:** `χ_2D >= 5.0`. All per-metric values are reported so a reader can apply a stricter cut.
- For a constant acceleration `a`: `μ_G − μ_H = a ΔT`, `μ_HG − μ_G = −a ΔT/2`, `μ_HG − μ_H = +a ΔT/2`. Metric (a) therefore has twice the signal of (b)/(c), while (b) has much smaller noise when Gaia's proper-motion error is small (Hipparcos position errors divided by 24.75 yr are tiny). This is why (b) is the most sensitive metric for most stars here.

## Actual results (live run `runs/hipparcos_astrometry/20261221T084334Z`)

**Counts:** 15 hosts in the sample · **15 matched in Hipparcos-2** · 11 canonical Gaia best-neighbour links + 3 cone-search fallbacks = **14 hosts with Gaia DR3 five-parameter astrometry** (HD 62509 unmatched) · **8 of 14 flagged as acceleration candidates at 4σ**, **7 at the 5σ strong tier** · 22 evidence items · 21/21 tests pass. An `--offline` rerun (`20261221T084400Z`) reproduces the identical counts and numbers from the 22 cached responses (all evidence `from_cache = true`, 0 stale). All evidence hashes verify with `scripts/verify_evidence.py`.

### Per-host results

Proper motions in mas/yr (`RA*, Dec`); `chi2 (a)/(b)/(c)` are the 2D significances in σ. ΔT = 24.75 yr for every row.

| Host | HIP | Gaia DR3 source_id | RUWE | mu_Hip | mu_Gaia | mu_HG | chi2 (a)/(b)/(c) | PMa max (σ) | Flag | Known planets |
|---|---|---|---|---|---|---|---|---|---|---|
| 51 Peg | 113357 | 2835207319109249920 | 1.06 | 207.25, 60.34 | 207.33, 61.16 | 207.55, 61.11 | 2.7 / 2.6 / 2.7 | 2.7 | no | 51 Peg b |
| ups And | 7513 | 348020482735930112 | 7.25 | −173.33, −381.80 | −171.89, −381.82 | −172.68, −381.52 | 4.3 / 3.7 / 3.9 | 4.3 | **YES** | ups And b, c, d |
| tau Boo | 67275 | 1244571953471006720 | 0.87 | −479.53, 53.49 | −468.92, 63.47 | −475.70, 58.10 | 87.8 / 101.8 / 42.7 | 101.8 | **YES** | tau Boo b |
| 55 Cnc | 43587 | 704967037090946688 | 0.86 | −485.80, −234.05 | −485.68, −233.52 | −485.63, −233.55 | 0.8 / 1.3 / 0.8 | 1.3 | no | 55 Cnc e, b, c, f, d |
| HD 209458 | 108859 | 1779546757669063552 | 0.98 | 28.55, −18.81 | 29.77, −17.98 | 29.73, −18.01 | 1.9 / 1.4 / 1.8 | 1.9 | no | HD 209458 b |
| HD 189733 | 98505 | 1827242816201846144 | 0.95 | −2.14, −251.40 | −3.21, −250.32 | −3.12, −250.36 | 3.4 / 4.0 / 3.2 | 4.0 (3.96) | no (borderline) | HD 189733 b |
| gam Cep | 116727 | 2281778105594488192 (fallback) | 3.21 | −47.96, 126.59 | −64.86, 171.16 | −51.24, 168.46 | 111.0 / 96.4 / 104.9 | 111.0 | **YES** | gam Cep b |
| iot Dra | 75458 | 1614731957531452544 | 2.68 | −8.36, 17.08 | −8.18, 17.30 | −8.50, 17.33 | 1.5 / 1.9 / 3.0 | 3.0 | no | iot Dra b, c |
| HD 39091 (pi Men) | 26394 | 4623036865373793408 | 0.81 | 312.01, 1050.38 | 310.91, 1049.06 | 310.83, 1049.61 | 6.7 / 9.2 / 5.7 | 9.2 | **YES** | HD 39091 b, pi Men d |
| HD 80606 | 45982 | 1019003226022657920 | 0.93 | 45.76, 16.56 | 56.02, 10.33 | 55.79, 10.66 | 2.1 / 2.2 / 2.0 | 2.2 | no | HD 80606 b |
| HD 206893 | 107412 | 6843672087120107264 | 1.12 | 93.67, 0.33 | 94.11, −0.46 | 94.21, 0.15 | 2.2 / 21.3 / 1.0 | 21.3 | **YES** | HD 206893 b, c |
| bet Pic | 27321 | 4792774797545800832 | 3.07 | 4.65, 83.10 | 5.16, 84.04 | 4.92, 83.95 | 4.5 / 1.3 / 6.2 | 6.2 | **YES** | bet Pic b, c, d |
| HR 8799 | 114189 | 2832463659640297472 (fallback) | 1.47 | 107.93, −49.63 | 108.28, −50.04 | 108.53, −49.68 | 1.1 / 7.1 / 1.0 | 7.1 | **YES** | HR 8799 b, c, d, e |
| eps Eri | 16537 | 5164707970261890560 (fallback) | 2.72 | −975.17, 19.49 | −974.76, 20.88 | −975.19, 20.05 | 6.1 / 7.4 / 2.8 | 7.4 | **YES** | eps Eri b |
| HD 62509 (Pollux) | 37826 | — | — | −626.55 ± 0.30, −45.80 ± 0.18 | no Gaia DR3 5-parameter solution | — | — | — | not measured | HD 62509 b |

### Flagged acceleration candidates and their interpretation

| Host | max χ_2D | Driving metric (z_RA, z_Dec) | RUWE | Known massive companion(s) | K_max (mas/yr) | PM diff of driver (mas/yr) | Interpretation |
|---|---|---|---|---|---|---|---|
| gam Cep | 111.0σ | (a) Gaia−Hip (−35.8, +105.1) | 3.21 | gam Cep b: 9.4 Mjup, P = 904 d | 2.52 | 47.67 | **Exceeds planet scale (~9× 2K).** gam Cep is a known binary with a low-mass stellar companion; the stellar companion and/or bright-star systematics likely dominate. Not evidence for planet b. |
| tau Boo | 101.8σ | (b) mu_HG−Gaia (−71.2, −72.8) | 0.87 | tau Boo b: 5.95 Mjup, P = 3.31 d | 9.31 | 8.64 | **Consistent with the known massive hot Jupiter.** tau Boo b is one of the most massive hot Jupiters known; its reflex velocity (K ≈ 9 mas/yr) does not fully average out of the Hipparcos/Gaia windows. |
| HD 206893 | 21.3σ | (b) mu_HG−Gaia (+2.5, +21.2) | 1.12 | HD 206893 b: 19.5 Mjup, ~10.8 au; c: 11.1 Mjup, ~3.7 au | 0.82 | 0.62 | **Consistent with the known imaged companions.** Both have K ≈ 0.8 mas/yr; Gaia's Dec proper motion differs from mu_HG by 0.61 mas/yr at 21σ. |
| HD 39091 (pi Men) | 9.2σ | (b) mu_HG−Gaia (−1.6, +9.1) | 0.81 | HD 39091 b: 12.4 Mjup, P = 2089 d (5.7 yr), ~3.1 au | 2.65 | 0.56 | **Consistent with the known super-Jupiter** (K ≈ 2.6 mas/yr; observed 1–2 mas/yr differences). |
| eps Eri | 7.4σ | (b) mu_HG−Gaia (−2.7, −6.9) | 2.72 | eps Eri b: 1.0 Mjup, P = 2680 d (7.3 yr), ~3.5 au | 1.09 | 0.93 | **Consistent in order of magnitude with planet b** (K ≈ 1.1 mas/yr); debris disk and RUWE = 2.72 mean the interpretation is not unique. |
| HR 8799 | 7.1σ | (b) mu_HG−Gaia (+4.0, +5.9) | 1.47 | HR 8799 e: 10.0 Mjup, ~16.4 au (innermost of 4 imaged planets) | 0.29 | 0.44 | **Small absolute anomaly (~0.4 mas/yr), comparable to planet e's reflex scale**; bright γ Dor variable with debris disk, cone-search fallback link and RUWE = 1.47 → plausible but not decisive. |
| bet Pic | 6.2σ | (c) mu_HG−Hip (+2.4, +5.7) | 3.07 | bet Pic c: 8.7 Mjup, P = 1202 d; b: 8.7 Mjup, P = 8682 d (~24 yr); d | 1.29 | 0.89 | **Consistent in order of magnitude with the known imaged planets/debris disk**; RUWE = 3.07 limits the Gaia astrometry. |
| ups And | 4.3σ | (a) Gaia−Hip (+4.3, −0.1) | 7.25 | ups And c: 14.0 Mjup, P = 241 d; d: 10.3 Mjup, P = 1276 d | 6.14 | 1.44 | **Marginal flag, not robust:** RUWE = 7.25 means the Gaia single-star solution is very poor; formal significance is likely overstated. Planet d could contribute; c is mostly averaged out. |

**Not flagged:** 51 Peg (2.7σ), 55 Cnc (1.3σ), HD 209458 (1.9σ), HD 189733 (3.96σ, borderline), iot Dra (3.0σ), HD 80606 (2.2σ). This is consistent with expectations: hot Jupiters induce small, rapidly oscillating reflex motions that largely average out over the multi-year catalogue windows (the exception is the very massive tau Boo b); planets with P ≪ 3 yr are averaged out (iot Dra b, ups And c); 55 Cnc d (P = 13.1 yr, 3.9 Mjup, K ≈ 0.9 mas/yr) is consistent with the non-detection; and HD 80606's Hipparcos proper-motion errors (6.7 and 4.3 mas/yr for V = 9.1) are too large for its expected signal. A non-detection is not evidence against a planet.

### Example numeric PMa values

- **51 Peg (no anomaly):** `Δα* = +5136.872 mas`, `Δδ = +1512.451 mas` → `mu_HG = (207.55, 61.11) mas/yr` vs `mu_Hip = (207.25, 60.34)` and `mu_Gaia = (207.33, 61.16)`. Metric (a): `dμ = (+0.08, +0.82) mas/yr`, `σ = (0.322, 0.309)` → `z = (+0.24, +2.67)`, `χ_2D = 2.68`. Metric (b): `dμ = (+0.22, −0.06)`, `σ = (0.089, 0.075)` → `χ_2D = 2.60`. Metric (c): `dμ = (+0.30, +0.77)`, `σ = (0.31, 0.30)` → `χ_2D = 2.74`. Position residual vs Hipparcos: `(+7.43, +19.04) mas`; vs Gaia: `(+5.51, −1.36) mas`. **Not flagged** (2.7σ).
- **tau Boo (large anomaly consistent with tau Boo b):** `Δα* = −11773.497 mas`, `Δδ = +1437.940 mas` → `mu_HG = (−475.70, 58.10)`. Metric (a): `dμ = (+10.61, +9.98) mas/yr`, `σ = (0.186, 0.149)` → `z = (+57.0, +66.8)`, `χ_2D = 87.8`. Metric (b): `dμ = (−6.77, −5.37)`, `σ = (0.095, 0.074)` → `z = (−71.2, −72.8)`, `χ_2D = 101.8`. Metric (c): `dμ = (+3.83, +4.61)`, `σ = (0.16, 0.13)` → `χ_2D = 42.7`. Residual vs Hipparcos: `(+94.9, +114.1) mas`; vs Gaia: `(−167.7, −132.9) mas`. **Flagged (101.8σ, strong).**
- **HD 206893 (subtle long-baseline vs Gaia discrepancy):** `Δα* = +2331.789 mas`, `Δδ = +3.696 mas` → `mu_HG = (94.21, 0.15)` vs `mu_Hip = (93.67, 0.33)`, `mu_Gaia = (94.11, −0.46)`. Metric (a) is only 2.24σ (Gaia agrees with Hipparcos within its larger errors), but metric (b) gives `dμ = (+0.10, +0.61)`, `σ = (0.040, 0.029)` → `z = (+2.5, +21.2)`, `χ_2D = 21.3`. **Flagged (21.3σ, strong).**
- **gam Cep (too large for the planet):** `Δα* = −1268.213 mas`, `Δδ = +4169.355 mas` → `mu_HG = (−51.24, 168.46)` vs `mu_Hip = (−47.96, 126.59)`, `mu_Gaia = (−64.86, 171.16)`. Metric (a): `dμ = (−16.90, +44.57)`, `σ = (0.472, 0.424)` → `z = (−35.8, +105.1)`, `χ_2D = 111.0`. Metric (b): `χ_2D = 96.4`; metric (c): `χ_2D = 104.9`. Residual vs Hipparcos: `(−81.2, +1036.3) mas`. **Flagged (111.0σ, strong) but attributed to the stellar companion and/or bright-star systematics, not planet b.**
- **HD 39091 / pi Men:** metric (b) `dμ = (−0.08, +0.55)`, `σ = (0.047, 0.061)` → `z = (−1.6, +9.1)`, `χ_2D = 9.23`; metric (a) 6.69σ; metric (c) 5.73σ. **Flagged (9.23σ, strong).**
- **eps Eri:** metric (b) `dμ = (−0.43, −0.83)`, `σ = (0.160, 0.121)` → `z = (−2.7, −6.9)`, `χ_2D = 7.38`; metric (a) 6.14σ; metric (c) 2.79σ. **Flagged (7.38σ, strong).**
- **HR 8799:** metric (b) `dμ = (+0.24, +0.37)`, `σ = (0.061, 0.062)` → `z = (+4.0, +5.9)`, `χ_2D = 7.10`; metrics (a)/(c) are 1.06/1.00σ. **Flagged (7.10σ, strong).**
- **bet Pic:** metric (c) `dμ = (+0.27, +0.85)`, `σ = (0.11, 0.15)` → `z = (+2.4, +5.7)`, `χ_2D = 6.16`; metric (a) 4.51σ; metric (b) 1.30σ. **Flagged (6.16σ, strong).**
- **ups And:** metric (a) `dμ = (+1.44, −0.02)`, `σ = (0.336, 0.184)` → `z = (+4.28, −0.08)`, `χ_2D = 4.28`; metrics (b)/(c) 3.69/3.87σ. **Flagged (4.28σ) but RUWE = 7.25 → not robust.**

## Evidence standard

Every external fact is an evidence item (`EV-HIP-0001` … `EV-HIP-0022`) with the exact query URL/parameters, the source registry entry (landing page, citation, DOI where verified), UTC retrieval timestamp and HTTP status, a byte-exact copy of the raw response in `evidence_raw/` with its SHA-256, a raw excerpt, an interpretation of why it is evidence, and caveats. This run has **22 evidence items**:

- 1 × NASA Exoplanet Archive `pscomppars` JSON (`exoplanet_archive`, EV-HIP-0001),
- 15 × Hipparcos-2 VizieR TSV responses, one per host (`hip2_catalog`, EV-HIP-0002 … EV-HIP-0016),
- 1 × Gaia DR3 `hipparcos2_best_neighbour` JSON (`gaia_archive`, EV-HIP-0017),
- 4 × Gaia DR3 `gaia_source` fallback cone-search JSON, one per unlinked host (`gaia_archive`, EV-HIP-0018 … EV-HIP-0021),
- 1 × Gaia DR3 `gaia_source` astrometry JSON for all 14 linked sources (`gaia_archive`, EV-HIP-0022).

Source keys used: `exoplanet_archive`, `hip2_catalog`, `vizier`, `hipparcos`, `gaia_archive`, `gaia`, `hgca_paper`. `python scripts/verify_evidence.py --project hipparcos_astrometry` re-hashes every stored raw file; all 22 hashes verify for the live run and the offline run (0 failed, 0 citation-only, 0 stale-cache fallbacks). Every log step has astronomer `why`, `interpretation`, `caveats`, and glossary `explanation_keys` drawn only from valid keys (`proper_motion_anomaly`, `gaia_hipparcos_link`, `gaia_astrometry`, `ruwe`, `crossmatch_radius`, `astrometric_excess_noise`, `evidence_standard`, `caveats_general`).

## Tests

`tests/test_pipeline.py` — **21 tests, all passing** (`python -m pytest projects/hipparcos_astrometry/tests -q`):

- **Synthetic no-anomaly star** with known Hipparcos/Gaia positions and proper motions gives zero `dμ`, χ_2D < 10⁻⁵ and is not flagged; a star with 1σ random proper-motion noise stays below 4σ.
- **Injected constant acceleration** `(0.8, −0.6) mas/yr²` recovers the analytic relations `μ_G − μ_H = aΔT`, `μ_HG − μ_G = −aΔT/2`, `μ_HG − μ_H = +aΔT/2`, position residuals `±aΔT²/2`, high significance (> 5σ in all three metrics) and the correct flag/metric.
- **Epoch propagation** (including the `1/cos δ` factor, RA wrap-around and tangent-plane round trip), angular separation, and Hipparcos match selection by propagated position.
- **Exact error propagation**: `σ(dμ) = sqrt(σ_G² + σ_H²)`, `σ(μ_HG) = sqrt(σ_pos,H² + σ_pos,G²)/ΔT`, exact z/χ_2D for a constructed 2σ offset, equality of the position-space residual z with the corresponding proper-motion z, and documented fallbacks when position errors are missing.
- **Flag threshold boundary** (3.9σ not flagged vs 4.1σ flagged), missing Gaia proper motion raises, missing Hipparcos pm error gives NaN rather than a crash or false flag.
- **Companion reflex scaling** (Kepler's third law, `a_char = K·2π/P` relation, Earth-to-Jupiter mass conversion, classification) and **plotting** (writes a PNG).
- **Optional cached-real-data test**: parses the cached VizieR TSV and Gaia JSON responses and computes a PMa when the cache exists (it ran and passed here).

## Limitations and caveats

- **Simplified PMa, not the full HGCA (Brandt 2021).** Catalogue positions and proper motions are combined without their full covariance matrices, Hipparcos error inflation, or scan-law re-reduction. The Hipparcos position–proper-motion correlation is ignored, so `σ(μ_HG)` and the (c) significances are approximate.
- **Finite catalogue windows.** Gaia DR3 proper motions average over 34 months and Hipparcos over ~3 years; they are not instantaneous, and short-period companions are partly or wholly averaged out (e.g. iot Dra b, ups And c, the hot Jupiters except tau Boo b).
- **Uninflated errors / high RUWE.** Formal errors are used as published. ups And (RUWE 7.25), gam Cep (3.21), bet Pic (3.07), eps Eri (2.72), iot Dra (2.68) and HR 8799 (1.47) have likely underestimated uncertainties; their significances are optimistic, and ups And's flag is not robust.
- **Fallback links.** gam Cep, HR 8799 and eps Eri are not in `hipparcos2_best_neighbour`; they were linked by a positional cone search at the propagated Hipparcos position (accepted within 2 arcsec), which is not vetted by the Gaia cross-match team. HD 62509 has no Gaia DR3 five-parameter solution at all and is excluded.
- **Acceleration ≠ planet.** Stellar companions (e.g. gam Cep B), brown dwarfs, debris disks and bright-star/crowding systematics can all produce significant signals. Flags are "acceleration candidate consistent with a massive companion" (or "exceeds known-planet reflex scale"), never "planet detection".
- **Small, biased sample.** 15 hosts, deliberately curated towards bright stars with known massive or long-period companions; the 8/14 flag rate is not an intrinsic occurrence rate. The brightest hosts are also those with the largest systematics.
- **Multiple testing.** Three correlated metrics per star with a 4σ cut imply ~1–2 false positives at ~4σ among 14 stars from noise alone. The 5σ strong tier and per-host physical interpretation are more reliable than the 4σ boundary.
- **NEA context is approximate.** Masses, periods, eccentricities, semi-major axes and host masses are literature composites; `pl_bmasse` is m sin i for RV planets; K and a_char assume circular/edge-on orbits and are order-of-magnitude scales only. `pscomppars` may return fewer rows than `sy_pnum` (55 Cnc has sy_pnum = 7, 5 composite rows).
- **No new discoveries.** Every host is a known exoplanet system and every flagged acceleration is interpreted alongside the already-known companions. A full HGCA-style covariance analysis, Gaia NSS orbit cross-checks and dedicated RV/imaging follow-up would be the next steps.

## Files in this project

| File | Purpose |
|---|---|
| `pipeline.py` | Pure numerical/parsing functions: VizieR TSV and Gaia JSON parsing, row normalisation, epoch propagation, tangent-plane offsets, Hipparcos match selection, `compute_pma` (metrics a/b/c, residuals, flags), companion reflex acceleration/velocity scales, classification, plotting. No network or logging. |
| `run.py` | CLI (`--offline`, `--run-id`, `--no-console`): NEA sample → VizieR Hipparcos-2 per host → Gaia best-neighbour link → fallback cone search → Gaia astrometry → PMa metrics → known-planet interpretation → plot/CSV → report/results; evidence for every external query, full run log, try/except failure logging. |
| `tests/test_pipeline.py` | 21 pytest tests (synthetic stars, injected acceleration, epoch/error propagation, threshold boundary, plotting, optional cached real data). |
| `README.md` | This file. |
