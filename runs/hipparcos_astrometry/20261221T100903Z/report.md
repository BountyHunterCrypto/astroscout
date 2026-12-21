# Hipparcos-Gaia proper-motion anomaly screening of known exoplanet hosts

**Project:** `hipparcos_astrometry` · **Run:** `runs/hipparcos_astrometry/20261221T100903Z` · **Generated (UTC):** 2026-12-21T14:53:25Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

We paired Hipparcos-2 (J1991.25) with Gaia DR3 (J2016.0) astrometry for **15 bright, well-known exoplanet hosts**. **15** have a Hipparcos-2 counterpart and **14** have a usable Gaia DR3 five-parameter solution, giving a **24.75-yr** baseline. Using the simplified proper-motion-anomaly statistics defined below (flag threshold: 2D chi >= 4σ or any component >= 4σ), **8 of 14 hosts are flagged as acceleration candidates**: **gam Cep** (111.0σ), **tau Boo** (101.8σ), **HD 206893** (21.3σ), **HD 39091** (9.2σ), **eps Eri** (7.4σ), **HR 8799** (7.1σ), **bet Pic** (6.2σ), **ups And** (4.3σ). 7 reach the strong tier (>= 5σ). The strongest anomalies are tau Boo (consistent with its massive hot Jupiter, K ~ 9 mas/yr) and gam Cep (far too large for its planet; a known stellar binary companion and/or bright-star systematics are more plausible). HD 206893, HD 39091/pi Men, bet Pic, eps Eri and HR 8799 show anomalies consistent in order of magnitude with their known massive long-period or imaged companions; ups And is flagged only marginally and has RUWE = 7.25. Hot-Jupiter hosts with lower-mass planets (51 Peg, HD 209458, HD 189733, 55 Cnc, HD 80606) and iot Dra are not flagged (HD 189733 is borderline at ~4.0σ). **No new planet or companion is discovered here: every flag is a screening result, and a high significance can also come from a stellar companion or catalogue systematics.**

## Findings at a glance

| Host | HIP | Gaia DR3 source_id | ΔT (yr) | mu_Hip RA*, Dec (mas/yr) | mu_Gaia RA*, Dec (mas/yr) | mu_HG RA*, Dec (mas/yr) | chi2 (a)/(b)/(c) | PMa max (σ) | RUWE | Flag | Known planets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 2835207319109249920 | 24.75 | 207.25, 60.34 | 207.33, 61.16 | 207.55, 61.11 | 2.7 / 2.6 / 2.7 | 2.7 | 1.06 | no | 51 Peg b |
| ups And | 7513 | 348020482735930112 | 24.75 | -173.33, -381.80 | -171.89, -381.82 | -172.68, -381.52 | 4.3 / 3.7 / 3.9 | 4.3 | 7.25 | **YES** | ups And b; ups And c; ups And d |
| tau Boo | 67275 | 1244571953471006720 | 24.75 | -479.53, 53.49 | -468.92, 63.47 | -475.70, 58.10 | 87.8 / 101.8 / 42.7 | 101.8 | 0.87 | **YES** | tau Boo b |
| 55 Cnc | 43587 | 704967037090946688 | 24.75 | -485.80, -234.05 | -485.68, -233.52 | -485.63, -233.55 | 0.8 / 1.3 / 0.8 | 1.3 | 0.86 | no | 55 Cnc e; 55 Cnc b; 55 Cnc c; 55 Cnc f; 55 Cnc d |
| HD 209458 | 108859 | 1779546757669063552 | 24.75 | 28.55, -18.81 | 29.77, -17.98 | 29.73, -18.01 | 1.9 / 1.4 / 1.8 | 1.9 | 0.98 | no | HD 209458 b |
| HD 189733 | 98505 | 1827242816201846144 | 24.75 | -2.14, -251.40 | -3.21, -250.32 | -3.12, -250.36 | 3.4 / 4.0 / 3.2 | 4.0 | 0.95 | no | HD 189733 b |
| gam Cep | 116727 | 2281778105594488192 | 24.75 | -47.96, 126.59 | -64.86, 171.16 | -51.24, 168.46 | 111.0 / 96.4 / 104.9 | 111.0 | 3.21 | **YES** | gam Cep b |
| iot Dra | 75458 | 1614731957531452544 | 24.75 | -8.36, 17.08 | -8.18, 17.30 | -8.50, 17.33 | 1.5 / 1.9 / 3.0 | 3.0 | 2.68 | no | iot Dra b; iot Dra c |
| HD 39091 | 26394 | 4623036865373793408 | 24.75 | 312.01, 1050.38 | 310.91, 1049.06 | 310.83, 1049.61 | 6.7 / 9.2 / 5.7 | 9.2 | 0.81 | **YES** | pi Men d; HD 39091 b |
| HD 80606 | 45982 | 1019003226022657920 | 24.75 | 45.76, 16.56 | 56.02, 10.33 | 55.79, 10.66 | 2.1 / 2.2 / 2.0 | 2.2 | 0.93 | no | HD 80606 b |
| HD 206893 | 107412 | 6843672087120107264 | 24.75 | 93.67, 0.33 | 94.11, -0.46 | 94.21, 0.15 | 2.2 / 21.3 / 1.0 | 21.3 | 1.12 | **YES** | HD 206893 c; HD 206893 b |
| bet Pic | 27321 | 4792774797545800832 | 24.75 | 4.65, 83.10 | 5.16, 84.04 | 4.92, 83.95 | 4.5 / 1.3 / 6.2 | 6.2 | 3.07 | **YES** | bet Pic c; bet Pic b; bet Pic d |
| HR 8799 | 114189 | 2832463659640297472 | 24.75 | 107.93, -49.63 | 108.28, -50.04 | 108.53, -49.68 | 1.1 / 7.1 / 1.0 | 7.1 | 1.47 | **YES** | HR 8799 e; HR 8799 d; HR 8799 c; HR 8799 b |
| eps Eri | 16537 | 5164707970261890560 | 24.75 | -975.17, 19.49 | -974.76, 20.88 | -975.19, 20.05 | 6.1 / 7.4 / 2.8 | 7.4 | 2.72 | **YES** | eps Eri b |
| HD 62509 | 37826 | no Gaia astrometry | 24.75 | n/a | n/a | n/a | n/a | n/a | n/a | not measured | HD 62509 b |

## Sample and known planets (NASA Exoplanet Archive)

| Host | V (mag) | NEA discovery method | pscomppars rows | Known planets (P, mass, class) |
| --- | --- | --- | --- | --- |
| 51 Peg | 5.45 | Radial Velocity | 1 | 51 Peg b (hot Jupiter, P=4.231 d, 0.61 Mjup) |
| ups And | 4.10 | Radial Velocity | 3 | ups And b (hot Jupiter, P=4.617 d, 0.69 Mjup); ups And c (cool giant, P=241.3 d, 13.98 Mjup); ups And d (cool giant, P=1276 d, 10.25 Mjup) |
| tau Boo | 4.49 | Radial Velocity | 1 | tau Boo b (hot Jupiter, P=3.312 d, 5.95 Mjup) |
| 55 Cnc | 5.95 | Radial Velocity | 5 | 55 Cnc e (hot Jupiter, P=0.7365 d, 0.03 Mjup); 55 Cnc b (warm giant, P=14.65 d, 0.83 Mjup); 55 Cnc c (warm giant, P=44.39 d, 0.17 Mjup); 55 Cnc f (cool giant, P=260.6 d, 0.14 Mjup); 55 Cnc d (long-period, P=4799 d, 3.88 Mjup) |
| HD 209458 | 7.65 | Radial Velocity | 1 | HD 209458 b (hot Jupiter, P=3.525 d, 0.73 Mjup) |
| HD 189733 | 7.67 | Radial Velocity | 1 | HD 189733 b (hot Jupiter, P=2.219 d, 1.13 Mjup) |
| gam Cep | 3.23 | Radial Velocity | 1 | gam Cep b (cool giant, P=904 d, 9.40 Mjup) |
| iot Dra | 3.30 | Radial Velocity | 2 | iot Dra b (cool giant, P=510.9 d, 11.82 Mjup); iot Dra c (long-period, P=2.5e+04 d, 15.60 Mjup) |
| HD 39091 | 5.65 | Radial Velocity | 2 | pi Men d (cool giant, P=123.1 d, 0.04 Mjup); HD 39091 b (cool giant, P=2089 d, 12.40 Mjup) |
| HD 80606 | 9.06 | Radial Velocity | 1 | HD 80606 b (cool giant, P=111.4 d, 4.16 Mjup) |
| HD 206893 | 6.69 | Imaging | 2 | HD 206893 c (direct imaging, P=2290 d, 11.10 Mjup); HD 206893 b (direct imaging, P=1.11e+04 d, 19.50 Mjup) |
| bet Pic | 3.85 | Radial Velocity | 3 | bet Pic c (cool giant, P=1202 d, 8.70 Mjup); bet Pic b (direct imaging, P=8682 d, 8.70 Mjup); bet Pic d (direct imaging, P=3.32e+04 d, 2.40 Mjup) |
| HR 8799 | 5.98 | Imaging | 4 | HR 8799 e (direct imaging, P=2.082e+04 d, 10.00 Mjup); HR 8799 d (direct imaging, P=3.7e+04 d, 9.44 Mjup); HR 8799 c (direct imaging, P=6.9e+04 d, 9.44 Mjup); HR 8799 b (direct imaging, P=1.7e+05 d, 6.29 Mjup) |
| eps Eri | 3.72 | Radial Velocity | 1 | eps Eri b (cool giant, P=2680 d, 1.00 Mjup) |
| HD 62509 | 1.13 | Radial Velocity | 1 | HD 62509 b (cool giant, P=589.6 d, 2.30 Mjup) |

The sample is a curated 15-host subset of the 932 rows returned by one `pscomppars` TAP query (`sy_vmag < 9.5`, Radial Velocity or Imaging, ordered by V); all 15 hosts are present in the response. Evidence: [EV-HIP-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json) (raw JSON response). The query deliberately spans hot Jupiters, multi-planet systems with long-period giants, eccentric giants, directly imaged companions, debris-disk stars and evolved hosts.

## Hipparcos-2 astrometry (VizieR I/311/hip2, epoch J1991.25)

| Host | HIP | rows in cone | sep raw (arcsec) | sep propagated (arcsec) | Plx (mas) | pmRA* ± (mas/yr) | pmDE ± (mas/yr) | Hp (mag) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 1 | 5.25 | 0.1 | 64.07 | 207.25 +/- 0.31 | 60.34 +/- 0.30 | 5.587 |
| ups And | 7513 | 1 | 10.16 | 0.22 | 74.12 | -173.33 +/- 0.20 | -381.80 +/- 0.13 | 4.212 |
| tau Boo | 67275 | 1 | 11.62 | 0.34 | 64.03 | -479.53 +/- 0.16 | 53.49 +/- 0.13 | 4.595 |
| 55 Cnc | 43587 | 1 | 13.07 | 0.28 | 81.03 | -485.80 +/- 0.97 | -234.05 +/- 0.68 | 6.105 |
| HD 209458 | 108859 | 1 | 0.84 | 0.03 | 20.15 | 28.55 +/- 0.77 | -18.81 +/- 0.82 | 7.772 |
| HD 189733 | 98505 | 1 | 6.07 | 0.15 | 51.41 | -2.14 +/- 0.53 | -251.40 +/- 0.40 | 7.827 |
| gam Cep | 116727 | 1 | 4.27 | 0.95 | 70.91 | -47.96 +/- 0.45 | 126.59 +/- 0.40 | 3.377 |
| iot Dra | 75458 | 1 | 0.47 | 0.0 | 32.23 | -8.36 +/- 0.08 | 17.08 +/- 0.10 | 3.464 |
| HD 39091 | 26394 | 1 | 26.55 | 0.58 | 54.6 | 312.01 +/- 0.24 | 1050.38 +/- 0.26 | 5.785 |
| HD 80606 | 45982 | 2 | 1.38 | 0.27 | 5.63 | 45.76 +/- 6.74 | 16.56 +/- 4.34 | 9.209 |
| HD 206893 | 107412 | 1 | 2.28 | 0.03 | 26.08 | 93.67 +/- 0.66 | 0.33 +/- 0.37 | 6.786 |
| bet Pic | 27321 | 1 | 2.04 | 0.02 | 51.44 | 4.65 +/- 0.11 | 83.10 +/- 0.15 | 3.908 |
| HR 8799 | 114189 | 1 | 2.89 | 0.05 | 25.38 | 107.93 +/- 0.60 | -49.63 +/- 0.46 | 6.042 |
| eps Eri | 16537 | 1 | 23.65 | 0.49 | 310.94 | -975.17 +/- 0.21 | 19.49 +/- 0.20 | 3.865 |
| HD 62509 | 37826 | 1 | 5.94 | 9.61 | 96.54 | -626.55 +/- 0.30 | -45.80 +/- 0.18 | 1.295 |

Each host was queried separately with a 60 arcsec cone on the Harvard VizieR mirror; raw TSV responses are stored as individual evidence items (EV-HIP-0002 … EV-HIP-0016). The 'sep propagated' column is the separation between the NEA position and the Hipparcos position propagated to J2016.0 with the Hipparcos proper motion; the small values confirm the identifications (HD 62509, Pollux, is the exception at 9.6 arcsec, but its HIP match is unambiguous).

## Gaia DR3 link and astrometry (epoch J2016.0)

| Host | HIP | Gaia DR3 source_id | link method | sep (arcsec) | G (mag) | Plx (mas) | pmRA* ± (mas/yr) | pmDE ± (mas/yr) | RUWE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 2835207319109249920 | hipparcos2_best_neighbour | 0.006 | 5.28 | 64.4 | 207.33 +/- 0.09 | 61.16 +/- 0.07 | 1.06 |
| ups And | 7513 | 348020482735930112 | hipparcos2_best_neighbour | 0.021 | 3.97 | 74.19 | -171.89 +/- 0.27 | -381.82 +/- 0.13 | 7.25 |
| tau Boo | 67275 | 1244571953471006720 | hipparcos2_best_neighbour | 0.214 | 4.36 | 64.05 | -468.92 +/- 0.09 | 63.47 +/- 0.07 | 0.87 |
| 55 Cnc | 43587 | 704967037090946688 | hipparcos2_best_neighbour | 0.002 | 5.73 | 79.45 | -485.68 +/- 0.04 | -233.52 +/- 0.04 | 0.86 |
| HD 209458 | 108859 | 1779546757669063552 | hipparcos2_best_neighbour | 0.001 | 7.52 | 20.77 | 29.77 +/- 0.03 | -17.98 +/- 0.02 | 0.98 |
| HD 189733 | 98505 | 1827242816201846144 | hipparcos2_best_neighbour | 0.002 | 7.43 | 50.57 | -3.21 +/- 0.01 | -250.32 +/- 0.01 | 0.95 |
| gam Cep | 116727 | 2281778105594488192 | cone_fallback | 1.039 | 2.94 | 72.52 | -64.86 +/- 0.14 | 171.16 +/- 0.14 | 3.21 |
| iot Dra | 75458 | 1614731957531452544 | hipparcos2_best_neighbour | 0.008 | 2.97 | 32.52 | -8.18 +/- 0.17 | 17.30 +/- 0.17 | 2.68 |
| HD 39091 | 26394 | 4623036865373793408 | hipparcos2_best_neighbour | 0.015 | 5.51 | 54.68 | 310.91 +/- 0.05 | 1049.06 +/- 0.06 | 0.81 |
| HD 80606 | 45982 | 1019003226022657920 | hipparcos2_best_neighbour | 0.01 | 8.83 | 15.14 | 56.02 +/- 0.02 | 10.33 +/- 0.01 | 0.93 |
| HD 206893 | 107412 | 6843672087120107264 | hipparcos2_best_neighbour | 0.015 | 6.59 | 24.53 | 94.11 +/- 0.04 | -0.46 +/- 0.03 | 1.12 |
| bet Pic | 27321 | 4792774797545800832 | hipparcos2_best_neighbour | 0.006 | 3.82 | 50.93 | 5.16 +/- 0.20 | 84.04 +/- 0.19 | 3.07 |
| HR 8799 | 114189 | 2832463659640297472 | cone_fallback | 0.015 | 5.91 | 24.46 | 108.28 +/- 0.06 | -50.04 +/- 0.06 | 1.47 |
| eps Eri | 16537 | 5164707970261890560 | cone_fallback | 0.014 | 3.47 | 310.58 | -974.76 +/- 0.16 | 20.88 +/- 0.12 | 2.72 |

The canonical link is `gaiadr3.hipparcos2_best_neighbour` ([EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)), which returned 11 of 15 HIP stars. Hosts missing from that table were cone-searched at the propagated Hipparcos position (EV-HIP-0018 … EV-HIP-0021); gam Cep, HR 8799, eps Eri yielded a unique five-parameter source within 2 arcsec and HD 62509 had none. Gaia astrometry for all linked sources comes from one `gaia_source` query ([EV-HIP-0022](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29)).

## Method: proper-motion anomaly statistics

For a star with Hipparcos-2 position at J1991.25 and Gaia DR3 position at J2016.0 (baseline ΔT = 24.75 yr):

- Tangent-plane position difference: `Δα* = (α_G − α_H) cos δ_mean`, `Δδ = δ_G − δ_H` (mas).
- Long-baseline proper motion: `μ_HG = Δposition / ΔT` (mas/yr), with `σ(μ_HG) = sqrt(σ_pos,H² + σ_pos,G²) / ΔT` using Hipparcos `e_RArad/e_DErad` and Gaia `ra_error/dec_error`.
- **(a) Gaia − Hipparcos proper-motion difference:** `dμ = μ_G − μ_H`, `σ = sqrt(σ_μG² + σ_μH²)` per component.
- **(b) Long-baseline vs Gaia:** `dμ = μ_HG − μ_G`, `σ = sqrt(σ_μHG² + σ_μG²)` per component. In position space this is the residual `Δposition − μ_G ΔT`.
- **(c) Long-baseline vs Hipparcos:** `dμ = μ_HG − μ_H`, `σ = sqrt(σ_μHG² + σ_μH²)` per component. In position space this is the residual `Δposition − μ_H ΔT`, i.e. the consistency check of the observed position difference with the Hipparcos proper motion propagated over 24.75 yr.
- Per component `z = dμ/σ`; 2D significance `χ_2D = sqrt(z_RA² + z_Dec²)`.
- **Flag:** any of (a), (b), (c) with χ_2D >= 4 or any single component |z| >= 4; **strong tier** χ_2D >= 5. Because a constant acceleration `a` gives `μ_G − μ_H = a ΔT`, `μ_HG − μ_G = −a ΔT/2` and `μ_HG − μ_H = +a ΔT/2`, metric (a) has twice the signal of (b)/(c), while (b) has much smaller noise when Gaia's proper-motion error is small.

**Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. [ref](https://doi.org/10.3847/1538-4365/abf93c) [ref](https://doi.org/10.1051/0004-6361:20078357)

## Proper-motion anomaly results for all measured hosts

| Host | HIP | Gaia DR3 source_id | ΔT (yr) | mu_Hip RA*, Dec (mas/yr) | mu_Gaia RA*, Dec (mas/yr) | mu_HG RA*, Dec (mas/yr) | chi2 (a)/(b)/(c) | PMa max (σ) | RUWE | Flag | Known planets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 2835207319109249920 | 24.75 | 207.25, 60.34 | 207.33, 61.16 | 207.55, 61.11 | 2.7 / 2.6 / 2.7 | 2.7 | 1.06 | no | 51 Peg b |
| ups And | 7513 | 348020482735930112 | 24.75 | -173.33, -381.80 | -171.89, -381.82 | -172.68, -381.52 | 4.3 / 3.7 / 3.9 | 4.3 | 7.25 | **YES** | ups And b; ups And c; ups And d |
| tau Boo | 67275 | 1244571953471006720 | 24.75 | -479.53, 53.49 | -468.92, 63.47 | -475.70, 58.10 | 87.8 / 101.8 / 42.7 | 101.8 | 0.87 | **YES** | tau Boo b |
| 55 Cnc | 43587 | 704967037090946688 | 24.75 | -485.80, -234.05 | -485.68, -233.52 | -485.63, -233.55 | 0.8 / 1.3 / 0.8 | 1.3 | 0.86 | no | 55 Cnc e; 55 Cnc b; 55 Cnc c; 55 Cnc f; 55 Cnc d |
| HD 209458 | 108859 | 1779546757669063552 | 24.75 | 28.55, -18.81 | 29.77, -17.98 | 29.73, -18.01 | 1.9 / 1.4 / 1.8 | 1.9 | 0.98 | no | HD 209458 b |
| HD 189733 | 98505 | 1827242816201846144 | 24.75 | -2.14, -251.40 | -3.21, -250.32 | -3.12, -250.36 | 3.4 / 4.0 / 3.2 | 4.0 | 0.95 | no | HD 189733 b |
| gam Cep | 116727 | 2281778105594488192 | 24.75 | -47.96, 126.59 | -64.86, 171.16 | -51.24, 168.46 | 111.0 / 96.4 / 104.9 | 111.0 | 3.21 | **YES** | gam Cep b |
| iot Dra | 75458 | 1614731957531452544 | 24.75 | -8.36, 17.08 | -8.18, 17.30 | -8.50, 17.33 | 1.5 / 1.9 / 3.0 | 3.0 | 2.68 | no | iot Dra b; iot Dra c |
| HD 39091 | 26394 | 4623036865373793408 | 24.75 | 312.01, 1050.38 | 310.91, 1049.06 | 310.83, 1049.61 | 6.7 / 9.2 / 5.7 | 9.2 | 0.81 | **YES** | pi Men d; HD 39091 b |
| HD 80606 | 45982 | 1019003226022657920 | 24.75 | 45.76, 16.56 | 56.02, 10.33 | 55.79, 10.66 | 2.1 / 2.2 / 2.0 | 2.2 | 0.93 | no | HD 80606 b |
| HD 206893 | 107412 | 6843672087120107264 | 24.75 | 93.67, 0.33 | 94.11, -0.46 | 94.21, 0.15 | 2.2 / 21.3 / 1.0 | 21.3 | 1.12 | **YES** | HD 206893 c; HD 206893 b |
| bet Pic | 27321 | 4792774797545800832 | 24.75 | 4.65, 83.10 | 5.16, 84.04 | 4.92, 83.95 | 4.5 / 1.3 / 6.2 | 6.2 | 3.07 | **YES** | bet Pic c; bet Pic b; bet Pic d |
| HR 8799 | 114189 | 2832463659640297472 | 24.75 | 107.93, -49.63 | 108.28, -50.04 | 108.53, -49.68 | 1.1 / 7.1 / 1.0 | 7.1 | 1.47 | **YES** | HR 8799 e; HR 8799 d; HR 8799 c; HR 8799 b |
| eps Eri | 16537 | 5164707970261890560 | 24.75 | -975.17, 19.49 | -974.76, 20.88 | -975.19, 20.05 | 6.1 / 7.4 / 2.8 | 7.4 | 2.72 | **YES** | eps Eri b |
| HD 62509 | 37826 | no Gaia astrometry | 24.75 | n/a | n/a | n/a | n/a | n/a | n/a | not measured | HD 62509 b |

Values are in mas/yr for proper motions and σ for significances; χ_2D columns are metrics (a) Gaia−Hipparcos, (b) μ_HG−Gaia, (c) μ_HG−Hipparcos. HD 62509 has no Gaia DR3 five-parameter solution and is therefore not measured. The full numeric table (including dμ, z per component, errors and position residuals) is in `artifacts/hipparcos_gaia_pma.csv` and `results.json`.

## Acceleration candidates and comparison with known planets

| Host | max χ_2D (σ) | driver | z RA, Dec | RUWE | link | known planets | K_max (mas/yr) | pm diff of driver (mas/yr) | assessment |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ups And | 4.3 | gaia_minus_hip | +4.3, -0.1 | 7.25 | hipparcos2_best_neighbour | ups And b (hot Jupiter, 0.69 Mjup, K=1.10 mas/yr); ups And c (cool giant, 13.98 Mjup, K=6.14 mas/yr); ups And d (cool giant, 10.25 Mjup, K=2.62 mas/yr) | 6.14 | 1.44 | consistent with known companion scale (RUWE > 1.4 caution) |
| tau Boo | 101.8 | hg_minus_gaia | -71.2, -72.8 | 0.87 | hipparcos2_best_neighbour | tau Boo b (hot Jupiter, 5.95 Mjup, K=9.31 mas/yr) | 9.31 | 8.64 | consistent with known companion scale |
| gam Cep | 111.0 | gaia_minus_hip | -35.8, +105.1 | 3.21 | cone_fallback | gam Cep b (cool giant, 9.40 Mjup, K=2.52 mas/yr) | 2.52 | 47.67 | exceeds known-planet reflex scale (RUWE > 1.4 caution) |
| HD 39091 | 9.2 | hg_minus_gaia | -1.6, +9.1 | 0.81 | hipparcos2_best_neighbour | pi Men d (cool giant, 0.04 Mjup, K=0.02 mas/yr); HD 39091 b (cool giant, 12.40 Mjup, K=2.65 mas/yr) | 2.65 | 0.56 | consistent with known companion scale |
| HD 206893 | 21.3 | hg_minus_gaia | +2.5, +21.2 | 1.12 | hipparcos2_best_neighbour | HD 206893 c (direct imaging, 11.10 Mjup, K=0.82 mas/yr); HD 206893 b (direct imaging, 19.50 Mjup, K=0.81 mas/yr) | 0.82 | 0.62 | consistent with known companion scale |
| bet Pic | 6.2 | hg_minus_hip | +2.4, +5.7 | 3.07 | hipparcos2_best_neighbour | bet Pic c (cool giant, 8.70 Mjup, K=1.29 mas/yr); bet Pic b (direct imaging, 8.70 Mjup, K=0.64 mas/yr); bet Pic d (direct imaging, 2.40 Mjup, K=0.13 mas/yr) | 1.29 | 0.89 | consistent with known companion scale (RUWE > 1.4 caution) |
| HR 8799 | 7.1 | hg_minus_gaia | +4.0, +5.9 | 1.47 | cone_fallback | HR 8799 e (direct imaging, 10.00 Mjup, K=0.29 mas/yr); HR 8799 d (direct imaging, 9.44 Mjup, K=0.28 mas/yr); HR 8799 c (direct imaging, 9.44 Mjup, K=0.22 mas/yr); HR 8799 b (direct imaging, 6.29 Mjup, K=0.09 mas/yr) | 0.29 | 0.44 | consistent with known companion scale (RUWE > 1.4 caution) |
| eps Eri | 7.4 | hg_minus_gaia | -2.7, -6.9 | 2.72 | cone_fallback | eps Eri b (cool giant, 1.00 Mjup, K=1.09 mas/yr) | 1.09 | 0.93 | consistent with known companion scale (RUWE > 1.4 caution) |

**Per-host interpretation (all measured hosts).**

- **51 Peg** — Not flagged: max 2D significance 2.74 sigma (threshold 4.0 sigma). Known companions: 51 Peg b (hot Jupiter, 0.61 Mjup, K=0.98 mas/yr). The proper-motion difference driving the result (0.83 mas/yr, metric hg_minus_hip) is within a factor of 2.4 of the 2K = 1.97 mas/yr reflex scale expected from 51 Peg b (K = 0.98 mas/yr, P = 4.231 d), i.e. consistent in order of magnitude with the known companion. 51 Peg b (P ~ 4.23 d, ~0.6 Mjup) gives a reflex velocity of order 1 mas/yr; the sub-mas/yr Dec difference (~2.7 sigma) is consistent with a partially averaged hot-Jupiter wobble but lies below the flag threshold.
- **ups And** — ACCELERATION CANDIDATE: max 2D significance 4.28 sigma (gaia_minus_hip; z_RA = +4.3, z_Dec = -0.1); component |z| max = 4.3 sigma. Known companions: ups And b (hot Jupiter, 0.69 Mjup, K=1.10 mas/yr); ups And c (cool giant, 13.98 Mjup, K=6.14 mas/yr); ups And d (cool giant, 10.25 Mjup, K=2.62 mas/yr). The proper-motion difference driving the result (1.44 mas/yr, metric gaia_minus_hip) is within a factor of 8.5 of the 2K = 12.28 mas/yr reflex scale expected from ups And c (K = 6.14 mas/yr, P = 241.3 d), i.e. consistent in order of magnitude with the known companion. ups And hosts three known planets; c (P ~ 241 d) is mostly averaged out over the ~3-yr catalogue windows while d (P ~ 3.5 yr) could contribute, but RUWE = 7.25 means the Gaia single-star solution is very poor, so the ~4 sigma flag is not robust. Gaia RUWE = 7.25 > 1.4: the five-parameter single-star solution is a poor fit, so the formal Gaia errors are likely underestimated and the significance should be treated with caution.
- **tau Boo** — ACCELERATION CANDIDATE: max 2D significance 101.85 sigma (hg_minus_gaia; z_RA = -71.2, z_Dec = -72.8); component |z| max = 72.8 sigma. Known companions: tau Boo b (hot Jupiter, 5.95 Mjup, K=9.31 mas/yr). The proper-motion difference driving the result (8.64 mas/yr, metric hg_minus_gaia) is within a factor of 2.2 of the 2K = 18.63 mas/yr reflex scale expected from tau Boo b (K = 9.31 mas/yr, P = 3.312 d), i.e. consistent in order of magnitude with the known companion. tau Boo b is one of the most massive hot Jupiters known, so its astrometric reflex velocity is the largest among the hot-Jupiter hosts in this sample; the huge anomaly is naturally explained by this known planet rather than by a new companion.
- **55 Cnc** — Not flagged: max 2D significance 1.26 sigma (threshold 4.0 sigma). Known companions: 55 Cnc e (hot Jupiter, 0.03 Mjup, K=0.10 mas/yr); 55 Cnc b (warm giant, 0.83 Mjup, K=1.31 mas/yr); 55 Cnc c (warm giant, 0.17 Mjup, K=0.19 mas/yr); 55 Cnc f (cool giant, 0.14 Mjup, K=0.09 mas/yr); 55 Cnc d (long-period, 3.88 Mjup, K=0.89 mas/yr). The proper-motion difference driving the result (0.06 mas/yr, metric hg_minus_gaia) is well below (factor > 10) the 2K = 2.62 mas/yr reflex scale of 55 Cnc b; the companion's wobble is largely averaged out over the catalogue windows or the star is not accelerating at that level. 55 Cnc d (P ~ 13.1 yr, ~3.9 Mjup) gives a reflex velocity of order 1 mas/yr; the observed sub-mas/yr difference is consistent with it but not significant.
- **HD 209458** — Not flagged: max 2D significance 1.88 sigma (threshold 4.0 sigma). Known companions: HD 209458 b (hot Jupiter, 0.73 Mjup, K=0.35 mas/yr). The proper-motion difference driving the result (1.47 mas/yr, metric gaia_minus_hip) is within a factor of 2.1 of the 2K = 0.70 mas/yr reflex scale expected from HD 209458 b (K = 0.35 mas/yr, P = 3.525 d), i.e. consistent in order of magnitude with the known companion. HD 209458 b is a hot Jupiter with a small expected astrometric wobble; the ~2 sigma result is consistent with noise plus a small averaged wobble.
- **HD 189733** — Not flagged: max 2D significance 3.96 sigma (threshold 4.0 sigma). Known companions: HD 189733 b (hot Jupiter, 1.13 Mjup, K=2.27 mas/yr). The proper-motion difference driving the result (0.09 mas/yr, metric hg_minus_gaia) is well below (factor > 10) the 2K = 4.53 mas/yr reflex scale of HD 189733 b; the companion's wobble is largely averaged out over the catalogue windows or the star is not accelerating at that level. HD 189733 b is a hot Jupiter with a reflex velocity of a few mas/yr; the ~1.5 mas/yr Gaia-Hipparcos proper-motion difference is consistent with a partially averaged wobble, and the borderline 3.96 sigma result (metric b: a 0.09 mas/yr offset measured with Gaia's very small error) sits just below the 4 sigma flag cut.
- **gam Cep** — ACCELERATION CANDIDATE: max 2D significance 111.02 sigma (gaia_minus_hip; z_RA = -35.8, z_Dec = +105.1); component |z| max = 105.1 sigma. Known companions: gam Cep b (cool giant, 9.40 Mjup, K=2.52 mas/yr). The proper-motion difference driving the flag (47.67 mas/yr, metric gaia_minus_hip) is ~9x the 2K = 5.05 mas/yr reflex scale of gam Cep b (K = 2.52 mas/yr), so the known planet alone cannot explain it: a stellar companion and/or catalogue systematics likely dominate. gamma Cephei is a known binary with a low-mass stellar companion; the planet alone cannot explain the ~45 mas/yr proper-motion difference, so the stellar companion and/or Hipparcos systematics for this bright star (Hp = 3.38, G = 2.94) are the more plausible drivers. This is not evidence for the planet. Gaia RUWE = 3.21 > 1.4: the five-parameter single-star solution is a poor fit, so the formal Gaia errors are likely underestimated and the significance should be treated with caution. Gaia link is a cone-search fallback (no hipparcos2_best_neighbour row).
- **iot Dra** — Not flagged: max 2D significance 3.04 sigma (threshold 4.0 sigma). Known companions: iot Dra b (cool giant, 11.82 Mjup, K=2.15 mas/yr); iot Dra c (long-period, 15.60 Mjup, K=0.62 mas/yr). The proper-motion difference driving the result (0.29 mas/yr, metric hg_minus_hip) is well below (factor > 10) the 2K = 4.29 mas/yr reflex scale of iot Dra b; the companion's wobble is largely averaged out over the catalogue windows or the star is not accelerating at that level. iot Dra b (P ~ 1.4 yr) is averaged out within the multi-year Hipparcos and Gaia windows; the long-period planet c (P ~ 68 yr at ~19 au) induces only a small reflex velocity, consistent with the low significance. Gaia RUWE = 2.68 > 1.4: the five-parameter single-star solution is a poor fit, so the formal Gaia errors are likely underestimated and the significance should be treated with caution.
- **HD 39091** — ACCELERATION CANDIDATE: max 2D significance 9.23 sigma (hg_minus_gaia; z_RA = -1.6, z_Dec = +9.1); component |z| max = 9.1 sigma. Known companions: pi Men d (cool giant, 0.04 Mjup, K=0.02 mas/yr); HD 39091 b (cool giant, 12.40 Mjup, K=2.65 mas/yr). The proper-motion difference driving the result (0.56 mas/yr, metric hg_minus_gaia) is within a factor of 9.5 of the 2K = 5.30 mas/yr reflex scale expected from HD 39091 b (K = 2.65 mas/yr, P = 2089 d), i.e. consistent in order of magnitude with the known companion. pi Men (HD 39091) b is a ~12 Mjup super-Jupiter at ~3.1 au (P ~ 5.7 yr); its reflex velocity is comparable to the observed ~1-2 mas/yr proper-motion differences, so the anomaly is consistent with the known planet (the system also hosts smaller planets c and d).
- **HD 80606** — Not flagged: max 2D significance 2.16 sigma (threshold 4.0 sigma). Known companions: HD 80606 b (cool giant, 4.16 Mjup, K=0.55 mas/yr). The proper-motion difference driving the result (0.40 mas/yr, metric hg_minus_gaia) is within a factor of 2.8 of the 2K = 1.11 mas/yr reflex scale expected from HD 80606 b (K = 0.55 mas/yr, P = 111.4 d), i.e. consistent in order of magnitude with the known companion. HD 80606 b is a massive eccentric giant (P ~ 111 d, e ~ 0.93); for this V ~ 9.1 star the Hipparcos proper-motion errors (6.7 and 4.3 mas/yr) are too large to detect its expected reflex motion.
- **HD 206893** — ACCELERATION CANDIDATE: max 2D significance 21.33 sigma (hg_minus_gaia; z_RA = +2.5, z_Dec = +21.2); component |z| max = 21.2 sigma. Known companions: HD 206893 c (direct imaging, 11.10 Mjup, K=0.82 mas/yr); HD 206893 b (direct imaging, 19.50 Mjup, K=0.81 mas/yr). The proper-motion difference driving the result (0.62 mas/yr, metric hg_minus_gaia) is within a factor of 2.6 of the 2K = 1.64 mas/yr reflex scale expected from HD 206893 c (K = 0.82 mas/yr, P = 2290 d), i.e. consistent in order of magnitude with the known companion. HD 206893 hosts a directly imaged brown dwarf/planet (b, ~20 Mjup at ~11 au) and planet c (~11 Mjup at ~3.7 au); their reflex velocities are comparable to the observed sub-mas/yr discrepancy between the long-baseline proper motion and Gaia's Dec proper motion.
- **bet Pic** — ACCELERATION CANDIDATE: max 2D significance 6.16 sigma (hg_minus_hip; z_RA = +2.4, z_Dec = +5.7); component |z| max = 5.7 sigma. Known companions: bet Pic c (cool giant, 8.70 Mjup, K=1.29 mas/yr); bet Pic b (direct imaging, 8.70 Mjup, K=0.64 mas/yr); bet Pic d (direct imaging, 2.40 Mjup, K=0.13 mas/yr). The proper-motion difference driving the result (0.89 mas/yr, metric hg_minus_hip) is within a factor of 2.9 of the 2K = 2.57 mas/yr reflex scale expected from bet Pic c (K = 1.29 mas/yr, P = 1202 d), i.e. consistent in order of magnitude with the known companion. beta Pictoris hosts directly imaged giant planets (b at ~10 au with P ~ 24 yr, c at ~2.7 au with P ~ 3.3 yr) and a debris disk; their reflex velocities are comparable to the observed ~0.9 mas/yr mu_HG minus Hipparcos discrepancy, although RUWE = 3.07 limits the Gaia astrometry. Gaia RUWE = 3.07 > 1.4: the five-parameter single-star solution is a poor fit, so the formal Gaia errors are likely underestimated and the significance should be treated with caution.
- **HR 8799** — ACCELERATION CANDIDATE: max 2D significance 7.10 sigma (hg_minus_gaia; z_RA = +4.0, z_Dec = +5.9); component |z| max = 5.9 sigma. Known companions: HR 8799 e (direct imaging, 10.00 Mjup, K=0.29 mas/yr); HR 8799 d (direct imaging, 9.44 Mjup, K=0.28 mas/yr); HR 8799 c (direct imaging, 9.44 Mjup, K=0.22 mas/yr); HR 8799 b (direct imaging, 6.29 Mjup, K=0.09 mas/yr). The proper-motion difference driving the result (0.44 mas/yr, metric hg_minus_gaia) is within a factor of 1.3 of the 2K = 0.58 mas/yr reflex scale expected from HR 8799 e (K = 0.29 mas/yr, P = 2.082e+04 d), i.e. consistent in order of magnitude with the known companion. HR 8799 is a bright gamma Doradus variable with a debris disk; the anomaly is small in absolute terms (~0.4 mas/yr) and of the same order as the reflex scale of the innermost imaged planet e, so a planetary origin is plausible but not decisive; the cone-search fallback link and RUWE = 1.47 warrant caution. Gaia RUWE = 1.47 > 1.4: the five-parameter single-star solution is a poor fit, so the formal Gaia errors are likely underestimated and the significance should be treated with caution. Gaia link is a cone-search fallback (no hipparcos2_best_neighbour row).
- **eps Eri** — ACCELERATION CANDIDATE: max 2D significance 7.38 sigma (hg_minus_gaia; z_RA = -2.7, z_Dec = -6.9); component |z| max = 6.9 sigma. Known companions: eps Eri b (cool giant, 1.00 Mjup, K=1.09 mas/yr). The proper-motion difference driving the result (0.93 mas/yr, metric hg_minus_gaia) is within a factor of 2.3 of the 2K = 2.19 mas/yr reflex scale expected from eps Eri b (K = 1.09 mas/yr, P = 2680 d), i.e. consistent in order of magnitude with the known companion. epsilon Eridani b (~1 Mjup at ~3.5 au, P ~ 7.3 yr) has a reflex velocity comparable to the observed ~1.5 mas/yr proper-motion difference; the star also has a debris disk and RUWE = 2.72, so a planetary interpretation is plausible but not unique. Gaia RUWE = 2.72 > 1.4: the five-parameter single-star solution is a poor fit, so the formal Gaia errors are likely underestimated and the significance should be treated with caution. Gaia link is a cone-search fallback (no hipparcos2_best_neighbour row).

**RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. [ref](https://www.cosmos.esa.int/web/gaia/dr3)

## Interpretation for astronomers

- **What was measured.** 14 of 15 hosts have both Hipparcos-2 and Gaia DR3 astrometry over a 24.75-yr baseline. 8 are flagged as acceleration candidates at the 4σ level and 7 at the 5σ level; the sample was chosen to include massive long-period and imaged companions, so this flag rate is not an unbiased occurrence rate.
- **Anomalies consistent with known massive companions.** tau Boo shows a >100σ anomaly that is naturally explained by its ~5.9 Mjup hot Jupiter (the largest astrometric reflex velocity in the sample, K ~ 9 mas/yr; the orbital wobble does not fully average out of the Hipparcos and Gaia windows). HD 206893 (~21σ) hosts an imaged brown dwarf/planet at ~11 au and a ~11 Mjup planet at ~3.7 au whose reflex velocities match the observed ~0.6 mas/yr discrepancy between μ_HG and Gaia's Dec proper motion. HD 39091/pi Men (~9σ) has a ~12 Mjup super-Jupiter at ~3.1 au (K ~ 2 mas/yr), consistent with its 1-2 mas/yr proper-motion differences. bet Pic (~6σ) and eps Eri (~7σ) have anomalies of the same order as the reflex motion expected from their known giant planets/debris-disk systems, though both are bright stars with high RUWE (3.07 and 2.72). HR 8799 (~7σ) has a small (~0.4 mas/yr) anomaly comparable to the reflex scale of imaged planet e, but its cone-search fallback link and RUWE = 1.47 make this less secure.
- **Anomalies that should not be attributed to the planet.** gam Cep's ~45 mas/yr proper-motion difference (>100σ) is roughly an order of magnitude larger than the reflex motion of planet b (K ~ 2.5 mas/yr). gamma Cephei is a known binary with a low-mass stellar companion, and its Hipparcos/Gaia astrometry is for a very bright star (G = 2.94, RUWE = 3.21) absent from the best-neighbour table; the stellar companion and/or catalogue systematics are the plausible drivers. ups And is flagged only marginally (~4.3σ) and its Gaia RUWE = 7.25 indicates a very poor single-star fit, so the flag is not robust; its known planets c and d could contribute astrometric noise but the formal significance is unreliable.
- **Hot Jupiters and shorter-period giants are mostly not flagged.** 51 Peg (~2.7σ), HD 209458 (~1.9σ), 55 Cnc (~1.3σ), HD 80606 (~2.2σ) and iot Dra (~3.0σ) are below threshold; HD 189733 (~4.0σ) is borderline. This matches expectations: hot Jupiters mostly induce small, rapidly oscillating reflex motions that average out over multi-year catalogue windows (except for the most massive ones such as tau Boo b), planets with P << 3 yr are averaged out, and HD 80606's Hipparcos errors are too large for its expected signal. A non-detection is not evidence against a planet.
- **What would come next.** A full HGCA-style analysis (Brandt 2021) with the Hipparcos-Gaia covariance matrix, error inflation and scan-law re-reduction; checking Gaia DR3 non-single-star orbital solutions; and for the flagged stars with modest amplitudes, dedicated RV or imaging follow-up to separate planetary, brown-dwarf, stellar and systematics contributions.

## Limitations and caveats

- Simplified PMa, not the full HGCA (Brandt 2021): catalogue positions and proper motions are combined without their full covariance matrices, Hipparcos error inflation, or scan-law re-reduction. In particular the Hipparcos position–proper-motion correlation is ignored, so σ(μ_HG) and the (c) significances are approximate.
- Gaia DR3 proper motions average over 34 months and Hipparcos over ~3 years; they are not true instantaneous values, and short-period companions are partly or wholly averaged out.
- Formal Gaia and Hipparcos errors are used as published; high-RUWE hosts (ups And 7.25, gam Cep 3.21, bet Pic 3.07, eps Eri 2.72, iot Dra 2.68) have likely underestimated uncertainties and optimistic significances.
- Four hosts (gam Cep, HR 8799, eps Eri, HD 62509) lack a canonical hipparcos2_best_neighbour row; three were linked by a positional cone-search fallback at the propagated Hipparcos position, which is not vetted by the Gaia cross-match team, and HD 62509 has no Gaia DR3 five-parameter solution at all.
- A proper-motion anomaly measures acceleration, not a planet: stellar companions (e.g. gam Cep B), brown dwarfs, debris disks and bright-star or crowding systematics can all produce significant signals. Flags are labelled 'acceleration candidate consistent with a massive companion', never 'planet detection'.
- The sample is small (15 hosts), deliberately curated and strongly biased towards bright stars with known massive or long-period companions; the flag rate is not an intrinsic occurrence rate. The brightest hosts are also the ones with the largest Gaia/Hipparcos systematics.
- Three correlated tests are applied per star with a 4σ threshold; ~1-2 false positives at ~4σ are expected from noise alone among 14 stars. The 5σ strong tier and the per-host physical interpretation are more reliable than the 4σ boundary.
- NASA Exoplanet Archive parameters (masses, periods, eccentricities, semi-major axes, stellar masses) are literature composites and pl_bmasse is m sin i for RV planets; K and a_char estimates assume circular/edge-on orbits and are order-of-magnitude scales only.
- No new planet or companion is discovered; all hosts are known exoplanet systems and every flagged acceleration is interpreted alongside the already-known companions.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| van Leeuwen, F. (2007). *Validation of the new Hipparcos reduction*. Astronomy & Astrophysics 474, 653 | paper | [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) |
| ESA (1997). *The Hipparcos and Tycho Catalogues*. ESA Special Publication SP-1200 | data | [link](https://www.cosmos.esa.int/web/hipparcos) |
| Ochsenbein, F., Bauer, P., & Marcout, J. (2000). *The VizieR database of astronomical catalogues*. Astronomy & Astrophysics Supplement Series 143, 23 | paper | [10.1051/aas:2000169](https://doi.org/10.1051/aas:2000169) |
| Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023). *Gaia Data Release 3: Summary of the content and survey properties*. Astronomy & Astrophysics 674, A1 | paper | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |
| Lindegren, L., Klioner, S. A., Hernandez, J., et al. (2021). *Gaia Early Data Release 3: The astrometric solution*. Astronomy & Astrophysics 649, A2 | paper | [10.1051/0004-6361/202039709](https://doi.org/10.1051/0004-6361/202039709) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Proper-motion anomaly method (Hipparcos-Gaia long baseline vs instantaneous proper motions) | Brandt 2021 ([10.3847/1538-4365/abf93c](https://doi.org/10.3847/1538-4365/abf93c)); Kervella et al. 2019 ([10.1051/0004-6361/201834371](https://doi.org/10.1051/0004-6361/201834371)) |
| Hipparcos-2 / Gaia DR3 epoch propagation and cross-match via hipparcos2_best_neighbour | van Leeuwen 2007 ([10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Lindegren et al. 2021 ([10.1051/0004-6361/202039709](https://doi.org/10.1051/0004-6361/202039709)) |
| Acceleration candidates interpreted alongside known companions (screening, not planet detection) | Brandt 2021 ([10.3847/1538-4365/abf93c](https://doi.org/10.3847/1538-4365/abf93c)); NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)) |
| Catalogue access through VizieR (Hipparcos-2, I/311/hip2) | Ochsenbein et al. 2000 ([10.1051/aas:2000169](https://doi.org/10.1051/aas:2000169)); van Leeuwen 2007 ([10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[ESA Gaia mission](https://www.cosmos.esa.int/web/gaia)** — Gaia Collaboration, Vallenari, A. et al. 2023, A&A 674, A1 · DOI: [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.
- **[Hipparcos mission (ESA, 1989-1993)](https://www.cosmos.esa.int/web/hipparcos)** — ESA 1997, The Hipparcos and Tycho Catalogues, ESA SP-1200
- **[Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2)** — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction' · DOI: [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) · API: `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2`
  - *Note:* VizieR ASU query parameters: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=<arcsec>, -out=<columns>, -out.max=<n>; response is TSV with '#' comment headers.
- **[VizieR catalogue service (CDS, Strasbourg)](https://vizier.cds.unistra.fr/)** — VizieR Online Data Catalog, CDS, Strasbourg · API: `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv`
- **[Hipparcos-Gaia Catalog of Accelerations (Brandt 2021)](https://doi.org/10.3847/1538-4365/abf93c)** — Brandt, T. D. 2021, ApJS 254, 42, 'The Hipparcos-Gaia Catalog of Accelerations: Gaia EDR3 Edition' · DOI: [10.3847/1538-4365/abf93c](https://doi.org/10.3847/1538-4365/abf93c)

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/hipparcos_astrometry/run.py` from the astroscout root (add `--offline` to reuse the HTTP cache; `--run-id NAME` to name the run).
- `python -m pytest projects/hipparcos_astrometry/tests -q` runs the synthetic PMa, epoch-propagation, error-propagation and plotting tests plus an optional cached-real-data test.
- `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.
- Key outputs: `report.md`, `results.json`, `artifacts/hipparcos_gaia_pma.png`, `artifacts/hipparcos_gaia_pma.csv`, `evidence.md` and `log.md` in this run directory.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-HIP-0001 — NASA Exoplanet Archive pscomppars returns 932 confirmed-planet rows for 678 distinct hosts with sy_vmag < 9.5 and discoverymethod in (Radial Velocity, Imaging); all 15 pre-selected hosts are present, with V from 1.13 to 9.06 mag.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select hostname, pl_name, ra, dec, pl_orbper, pl_orbeccen, pl_rade, pl_bmasse, pl_orbsmax, sy_vmag, sy_pnum, discoverymethod, st_mass from pscomppars where sy_vmag < 9.5 and discoverymethod in ('Radial Velocity','Imaging') order by sy_vmag asc"}`
- **Retrieved (UTC):** 2026-12-21T10:09:04Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0001_sync.bin` · 295,597 bytes · `unknown`
- **SHA-256:** `174605708ecd51bc90b9d2f12735662185fb0999a6ea7842a562deb8001c810f`
- **Excerpt from the raw response:** `{"51 Peg": ["51 Peg b"], "ups And": ["ups And c", "ups And d", "ups And b"], "tau Boo": ["tau Boo b"], "55 Cnc": ["55 Cnc f", "55 Cnc b", "55 Cnc d", "55 Cnc e", "55 Cnc c"], "HD 209458": ["HD 209458 b"], "HD 189733": ["HD 189733 b"], "gam Cep": ["gam Cep b"], "iot Dra": ["iot Dra c", "iot Dra b"], "HD 39091": ["pi Men d", "HD 39091 b"], "HD 80606": ["HD 80606 b"], "HD 206893": ["HD 206893 c", "HD 206893 b"], "bet Pic": ["bet Pic b", "bet Pic d", "bet Pic c"], "HR 8799": ["HR 8799 b", "HR 8799 c", "HR 8799 e", "HR 8799 d"], "eps Eri": ["eps Eri b"], "HD 62509": ["HD 62509 b"]}`
- **Interpretation (why this is evidence):** This query defines the host sample and the known-planet context for the interpretation. pscomppars holds one literature-composite row per confirmed planet, giving host coordinates (used to query Hipparcos-2), V magnitudes, planet names, orbital periods, eccentricities, minimum masses (pl_bmasse, Earth masses), semi-major axes and host stellar masses. The latter quantities let us estimate the reflex acceleration and velocity each known companion should induce.
- **Caveats:** pscomppars is a continuously updated literature composite; values change over time and the retrieval timestamp is recorded. pl_bmasse is a minimum mass (m sin i) for RV planets and a model-dependent mass for imaging companions. pscomppars may return fewer rows than sy_pnum (e.g. 55 Cnc has sy_pnum = 7 but only 5 composite rows). The literal brightest-first ordering of the query is dominated by evolved stars, so we select a pre-specified, curated subset of 15 hosts from the returned rows to span companion types (hot Jupiters, cool/long-period giants, directly imaged companions, evolved stars).
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json> · <https://exoplanetarchive.ipac.caltech.edu/>

### EV-HIP-0002 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around 51 Peg returns 1 source(s); the nearest after propagating to J2016.0 is HIP 113357: RA = 344.3660447 deg, Dec = +20.7686842 deg (ICRS, J1991.25), Plx = 64.07 +/- 0.38 mas, pmRA* = 207.25 +/- 0.31 mas/yr, pmDE = 60.34 +/- 0.30 mas/yr, Hp = 5.587 mag; separation from the NEA position 5.25 arcsec (raw) / 0.10 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=344.367540+%2B20.769096&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "344.367540 +20.769096", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:05Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0002_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `6e0f3616225cd302ad3f23b579e365355339b9413a1854f3cab5b0a25944f03e`
- **Excerpt from the raw response:** `113357	344.36604474	+20.76868422	  0.29	  0.16	  64.07	  0.38	  207.25	  0.31	   60.34	  0.30	 5.5865	 0.666`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=344.367540+%2B20.769096&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0003 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around ups And returns 1 source(s); the nearest after propagating to J2016.0 is HIP 7513: RA = 24.1999040 deg, Dec = +41.4063847 deg (ICRS, J1991.25), Plx = 74.12 +/- 0.19 mas, pmRA* = -173.33 +/- 0.20 mas/yr, pmDE = -381.80 +/- 0.13 mas/yr, Hp = 4.212 mag; separation from the NEA position 10.16 arcsec (raw) / 0.22 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=24.198353+%2B41.403815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "24.198353 +41.403815", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:05Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0003_asu-tsv.bin` · 2,961 bytes · `unknown`
- **SHA-256:** `3d23d001a8403adba1ca2f92bb7eec6351130fb37478e50be6d2e0e1012e8fe4`
- **Excerpt from the raw response:** `7513	024.19990403	+41.40638473	  0.17	  0.12	  74.12	  0.19	 -173.33	  0.20	 -381.80	  0.13	 4.2118	 0.536`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=24.198353+%2B41.403815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0004 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around tau Boo returns 1 source(s); the nearest after propagating to J2016.0 is HIP 67275: RA = 206.8168193 deg, Dec = +17.4567742 deg (ICRS, J1991.25), Plx = 64.03 +/- 0.19 mas, pmRA* = -479.53 +/- 0.16 mas/yr, pmDE = 53.49 +/- 0.13 mas/yr, Hp = 4.595 mag; separation from the NEA position 11.62 arcsec (raw) / 0.34 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=206.813459+%2B17.457165&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "206.813459 +17.457165", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:05Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0004_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `9a2b410a0c8d834c24d9a24035918c35e35dee55a53759bfb12365223cda3ab0`
- **Excerpt from the raw response:** `67275	206.81681931	+17.45677421	  0.16	  0.13	  64.03	  0.19	 -479.53	  0.16	   53.49	  0.13	 4.5949	 0.508`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=206.813459+%2B17.457165&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0005 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around 55 Cnc returns 1 source(s); the nearest after propagating to J2016.0 is HIP 43587: RA = 133.1505536 deg, Dec = +28.3313886 deg (ICRS, J1991.25), Plx = 81.03 +/- 0.75 mas, pmRA* = -485.80 +/- 0.97 mas/yr, pmDE = -234.05 +/- 0.68 mas/yr, Hp = 6.105 mag; separation from the NEA position 13.07 arcsec (raw) / 0.28 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=133.146837+%2B28.329815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "133.146837 +28.329815", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0005_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `181cdcb3fecac26af419839044c4751a20a512575587a27d1515cc57ff1612e4`
- **Excerpt from the raw response:** `43587	133.15055364	+28.33138863	  0.70	  0.40	  81.03	  0.75	 -485.80	  0.97	 -234.05	  0.68	 6.1054	 0.869`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=133.146837+%2B28.329815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0006 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HD 209458 returns 1 source(s); the nearest after propagating to J2016.0 is HIP 108859: RA = 330.7948103 deg, Dec = +18.8843632 deg (ICRS, J1991.25), Plx = 20.15 +/- 0.80 mas, pmRA* = 28.55 +/- 0.77 mas/yr, pmDE = -18.81 +/- 0.82 mas/yr, Hp = 7.772 mag; separation from the NEA position 0.84 arcsec (raw) / 0.03 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=330.795022+%2B18.884242&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "330.795022 +18.884242", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0006_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `75efeee28e78b5af33c556178fec60c60ae7145d1d9f76c38209c60bf138eba7`
- **Excerpt from the raw response:** `108859	330.79481027	+18.88436321	  0.64	  0.66	  20.15	  0.80	   28.55	  0.77	  -18.81	  0.82	 7.7719	 0.594`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=330.795022+%2B18.884242&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0007 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HD 189733 returns 1 source(s); the nearest after propagating to J2016.0 is HIP 98505: RA = 300.1821451 deg, Dec = +22.7114623 deg (ICRS, J1991.25), Plx = 51.41 +/- 0.69 mas, pmRA* = -2.14 +/- 0.53 mas/yr, pmDE = -251.40 +/- 0.40 mas/yr, Hp = 7.827 mag; separation from the NEA position 6.07 arcsec (raw) / 0.15 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=300.182122+%2B22.709776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "300.182122 +22.709776", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0007_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `e29251fd14a68d4edb00dd6db6ea00d2a80fa6f982153cb7d70a78099422e88e`
- **Excerpt from the raw response:** `98505	300.18214509	+22.71146230	  0.50	  0.39	  51.41	  0.69	   -2.14	  0.53	 -251.40	  0.40	 7.8274	 0.932`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=300.182122+%2B22.709776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0008 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around gam Cep returns 1 source(s); the nearest after propagating to J2016.0 is HIP 116727: RA = 354.8374256 deg, Dec = +77.6319667 deg (ICRS, J1991.25), Plx = 70.91 +/- 0.40 mas, pmRA* = -47.96 +/- 0.45 mas/yr, pmDE = 126.59 +/- 0.40 mas/yr, Hp = 3.377 mag; separation from the NEA position 4.27 arcsec (raw) / 0.95 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=354.835823+%2B77.633101&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "354.835823 +77.633101", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0008_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `f018de706924796b3c785c27c9a2fc02712c543e0059260cef2be8e71946811c`
- **Excerpt from the raw response:** `116727	354.83742562	+77.63196666	  0.36	  0.33	  70.91	  0.40	  -47.96	  0.45	  126.59	  0.40	 3.3767	 1.031`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=354.835823+%2B77.633101&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0009 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around iot Dra returns 1 source(s); the nearest after propagating to J2016.0 is HIP 75458: RA = 231.2324337 deg, Dec = +58.9660236 deg (ICRS, J1991.25), Plx = 32.23 +/- 0.10 mas, pmRA* = -8.36 +/- 0.08 mas/yr, pmDE = 17.08 +/- 0.10 mas/yr, Hp = 3.464 mag; separation from the NEA position 0.47 arcsec (raw) / 0.00 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=231.232323+%2B58.966140&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "231.232323 +58.966140", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0009_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `9b56756b690ecf64b6b0d9cb55200c6aa923a2313db07e96e6f6f7c54e1f7177`
- **Excerpt from the raw response:** `75458	231.23243369	+58.96602361	  0.09	  0.09	  32.23	  0.10	   -8.36	  0.08	   17.08	  0.10	 3.4638	 1.166`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=231.232323+%2B58.966140&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0010 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HD 39091 returns 1 source(s); the nearest after propagating to J2016.0 is HIP 26394: RA = 84.2866359 deg, Dec = -80.4716744 deg (ICRS, J1991.25), Plx = 54.60 +/- 0.21 mas, pmRA* = 312.01 +/- 0.24 mas/yr, pmDE = 1050.38 +/- 0.26 mas/yr, Hp = 5.785 mag; separation from the NEA position 26.55 arcsec (raw) / 0.58 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.299280+-80.464604&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "84.299280 -80.464604", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0010_asu-tsv.bin` · 2,959 bytes · `unknown`
- **SHA-256:** `24799088311b22abc75498fe8789bd1fab7c8e1d9f885241a742faa590d5a0d6`
- **Excerpt from the raw response:** `26394	084.28663594	-80.47167440	  0.20	  0.20	  54.60	  0.21	  312.01	  0.24	 1050.38	  0.26	 5.7855	 0.600`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.299280+-80.464604&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0011 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HD 80606 returns 2 source(s); the nearest after propagating to J2016.0 is HIP 45982: RA = 140.6563580 deg, Dec = +50.6037047 deg (ICRS, J1991.25), Plx = 5.63 +/- 6.65 mas, pmRA* = 45.76 +/- 6.74 mas/yr, pmDE = 16.56 +/- 4.34 mas/yr, Hp = 9.209 mag; separation from the NEA position 1.38 arcsec (raw) / 0.27 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=140.656950+%2B50.603776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "140.656950 +50.603776", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0011_asu-tsv.bin` · 3,071 bytes · `unknown`
- **SHA-256:** `b4e99079136d22101d23e11ac3daea7d513a5c2ec1a8956704dd6f3b79b2de42`
- **Excerpt from the raw response:** `45982	140.65635797	+50.60370469	  5.06	  4.36	   5.63	  6.65	   45.76	  6.74	   16.56	  4.34	 9.2087	 0.765 | 45983	140.66536689	+50.60384853	  6.47	  5.49	   4.27	  8.38	   40.64	  8.84	   10.17	  5.60	 9.3935	 0.828`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=140.656950+%2B50.603776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0012 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HD 206893 returns 1 source(s); the nearest after propagating to J2016.0 is HIP 107412: RA = 326.3410366 deg, Dec = -12.7833533 deg (ICRS, J1991.25), Plx = 26.08 +/- 0.53 mas, pmRA* = 93.67 +/- 0.66 mas/yr, pmDE = 0.33 +/- 0.37 mas/yr, Hp = 6.786 mag; separation from the NEA position 2.28 arcsec (raw) / 0.03 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=326.341687+-12.783352&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "326.341687 -12.783352", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0012_asu-tsv.bin` · 2,960 bytes · `unknown`
- **SHA-256:** `0b378f3a4c468ba5881d5e367f7899f64dbf8a3805e5ea44b59ba66c0c9bac47`
- **Excerpt from the raw response:** `107412	326.34103661	-12.78335331	  0.47	  0.33	  26.08	  0.53	   93.67	  0.66	    0.33	  0.37	 6.7861	 0.439`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=326.341687+-12.783352&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0013 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around bet Pic returns 1 source(s); the nearest after propagating to J2016.0 is HIP 27321: RA = 86.8211807 deg, Dec = -51.0667134 deg (ICRS, J1991.25), Plx = 51.44 +/- 0.12 mas, pmRA* = 4.65 +/- 0.11 mas/yr, pmDE = 83.10 +/- 0.15 mas/yr, Hp = 3.908 mag; separation from the NEA position 2.04 arcsec (raw) / 0.02 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=86.821234+-51.066148&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "86.821234 -51.066148", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0013_asu-tsv.bin` · 2,959 bytes · `unknown`
- **SHA-256:** `c6729b38bc73c7960b0a970d5edb42290f04ebbdcfc6e5be48abf95ba170c26e`
- **Excerpt from the raw response:** `27321	086.82118072	-51.06671341	  0.10	  0.11	  51.44	  0.12	    4.65	  0.11	   83.10	  0.15	 3.9077	 0.171`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=86.821234+-51.066148&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0014 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HR 8799 returns 1 source(s); the nearest after propagating to J2016.0 is HIP 114189: RA = 346.8693649 deg, Dec = +21.1343721 deg (ICRS, J1991.25), Plx = 25.38 +/- 0.70 mas, pmRA* = 107.93 +/- 0.60 mas/yr, pmDE = -49.63 +/- 0.46 mas/yr, Hp = 6.042 mag; separation from the NEA position 2.89 arcsec (raw) / 0.05 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=346.870149+%2B21.134038&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "346.870149 +21.134038", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0014_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `8bf404a2166f04ad654d9cc60667a7348bc3bc84e6e7a0bbf272181d6f43e1b9`
- **Excerpt from the raw response:** `114189	346.86936488	+21.13437211	  0.60	  0.45	  25.38	  0.70	  107.93	  0.60	  -49.63	  0.46	 6.0415	 0.259`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=346.870149+%2B21.134038&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0015 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around eps Eri returns 1 source(s); the nearest after propagating to J2016.0 is HIP 16537: RA = 53.2350902 deg, Dec = -9.4583060 deg (ICRS, J1991.25), Plx = 310.94 +/- 0.16 mas, pmRA* = -975.17 +/- 0.21 mas/yr, pmDE = 19.49 +/- 0.20 mas/yr, Hp = 3.865 mag; separation from the NEA position 23.65 arcsec (raw) / 0.49 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=53.228431+-9.458172&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "53.228431 -9.458172", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0015_asu-tsv.bin` · 2,958 bytes · `unknown`
- **SHA-256:** `23d350b96bf4fefbf64b2dea983953adfe8566fb5148f7a0e85df6193f09787d`
- **Excerpt from the raw response:** `16537	053.23509022	-09.45830604	  0.14	  0.11	 310.94	  0.16	 -975.17	  0.21	   19.49	  0.20	 3.8652	 0.881`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=53.228431+-9.458172&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0016 — Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius 60 arcsec around HD 62509 returns 1 source(s); the nearest after propagating to J2016.0 is HIP 37826: RA = 116.3306829 deg, Dec = +28.0263102 deg (ICRS, J1991.25), Plx = 96.54 +/- 0.27 mas, pmRA* = -626.55 +/- 0.30 mas/yr, pmDE = -45.80 +/- 0.18 mas/yr, Hp = 1.295 mag; separation from the NEA position 5.94 arcsec (raw) / 9.61 arcsec (after 24.75-yr propagation).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=116.328824+%2B28.026127&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "116.328824 +28.026127", "-c.rs": "60", "-out": "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V", "-out.max": "10"}`
- **Retrieved (UTC):** 2026-12-21T10:09:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0016_asu-tsv.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `51262bdc9607c7ce058bad9259a7d83a9fefbb5891836a3fbb81b9e2907fb1a8`
- **Excerpt from the raw response:** `37826	116.33068294	+28.02631022	  0.25	  0.14	  96.54	  0.27	 -626.55	  0.30	  -45.80	  0.18	 1.2947	 0.991`
- **Interpretation (why this is evidence):** This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small propagated separation confirms the cone-search match is the same star as the NEA target.
- **Caveats:** Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 inflates them); no inflation is applied here. Values come from the single-star five-parameter solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors are the catalogue's e_RArad/e_DErad in mas.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=116.328824+%2B28.026127&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10>

### EV-HIP-0017 — Gaia DR3 gaiadr3.hipparcos2_best_neighbour returns 11 rows for 15 Hipparcos-2 stars (11 of 15 hosts linked canonically); no best-neighbour row exists for gam Cep (HIP 116727), HR 8799 (HIP 114189), eps Eri (HIP 16537), HD 62509 (HIP 37826).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29>
- **Query parameters:** `{"table": "gaiadr3.hipparcos2_best_neighbour", "ADQL": "SELECT source_id, original_ext_source_id, angular_distance, number_of_neighbours, xm_flag FROM gaiadr3.hipparcos2_best_neighbour WHERE original_ext_source_id IN (7513,16537,26394,27321,37826,43587,45982,67275,75458,98505,107412,108859,113357,114189,116727)"}`
- **Retrieved (UTC):** 2026-12-21T10:09:13Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0017_sync.bin` · 1,494 bytes · `unknown`
- **SHA-256:** `71b3da09acd046e6eb67499d24ecf0e1a8d85695e7bbd83910d846ff5516333b`
- **Excerpt from the raw response:** `[{"source_id": 1614731957531452544, "original_ext_source_id": 75458, "angular_distance": 0.007948959, "number_of_neighbours": 1, "xm_flag": 8}, {"source_id": 704967037090946688, "original_ext_source_id": 43587, "angular_distance": 0.0016249513, "number_of_neighbours": 1, "xm_flag": 8}, {"source_id": 1779546757669063552, "original_ext_source_id": 108859, "angular_distance": 0.001324887, "number_of_neighbours": 1, "xm_flag": 8}, {"source_id": 6843672087120107264, "original_ext_source_id": 107412, "angular_distance": 0.015375857, "number_of_neighbours": 1, "xm_flag": 72}, {"source_id": 2835207319109249920, "original_ext_source_id": 113357, "angular_distance": 0.005703827, "number_of_neighbours": 1, "xm_flag": 8}]`
- **Interpretation (why this is evidence):** hipparcos2_best_neighbour is the canonical Gaia DR3 cross-match between Hipparcos-2 (HIP numbers, original_ext_source_id) and Gaia DR3 source_id. A row gives the Gaia source whose astrometry is paired with Hipparcos; angular_distance is the separation at the cross-match epoch, number_of_neighbours is the number of Gaia sources associated with that HIP star and xm_flag is the cross-match quality bitmask. All returned rows have number_of_neighbours = 1, i.e. no ambiguity in the canonical links.
- **Caveats:** The best-neighbour table only contains stars that passed the Gaia cross-match quality cuts, so a missing row does not prove the star is absent from Gaia DR3. angular_distance is not the 24.75-yr position difference; it is computed at the Gaia reference epoch from the Hipparcos position propagated with the Hipparcos proper motion, so it does not by itself measure the anomaly. xm_flag values are not interpreted in detail here.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29>

### EV-HIP-0018 — No hipparcos2_best_neighbour row for gam Cep (HIP 116727); a Gaia DR3 gaia_source cone search (radius 5 arcsec) at the Hipparcos position propagated to J2016.0 (RA 354.83589, Dec +77.63284 deg) returns 1 source(s), 1 with a five-parameter solution. The nearest is Gaia DR3 2281778105594488192 at 1.039 arcsec (G = 2.94, RUWE = 3.21); accepted as a fallback link (acceptance radius 2 arcsec).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.835886%2C+77.632837%2C+0.001389%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 354.835886, 77.632837, 0.001389))", "purpose": "cone-search fallback for missing best-neighbour"}`
- **Retrieved (UTC):** 2026-12-21T10:09:23Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0018_sync.bin` · 3,217 bytes · `unknown`
- **SHA-256:** `24819e2b092eebfbe82de63389aef409fe49c8ffdfd88112c831e0db2c095236`
- **Excerpt from the raw response:** `{"source_id": 2281778105594488192, "ra": 354.83578083298244, "dec": 77.63312481414683, "ra_error": 0.124728195, "dec_error": 0.12490085, "parallax": 72.51669209892496, "parallax_error": 0.14698927, "pmra": -64.86017762406422, "pmra_error": 0.14331752, "pmdec": 171.15860250258777, "pmdec_error": 0.14084655, "ruwe": 3.2124221, "phot_g_mean_mag": 2.9429574, "radial_velocity": null}`
- **Interpretation (why this is evidence):** The star is missing from the official best-neighbour table, so the link is established by a positional cone search at the Hipparcos position propagated to the Gaia epoch. A unique five-parameter Gaia source within 2 arcsec of the propagated position identifies the counterpart; the Hipparcos-Gaia proper-motion difference of the linked source is itself part of the anomaly signal, so proper-motion agreement is reported but not required for acceptance. The match separation, magnitude and RUWE are recorded so the reader can judge the identification.
- **Caveats:** Fallback links are not quality-controlled by the Gaia cross-match team. The acceptance radius is 2 arcsec at the propagated position; chance alignments are unlikely for these bright stars but cannot be excluded from position alone. For gam Cep the 1.04 arcsec offset is consistent with its large proper-motion anomaly (an accelerating star is displaced from a constant-pm extrapolation).
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.835886%2C+77.632837%2C+0.001389%29%29>

### EV-HIP-0019 — No hipparcos2_best_neighbour row for HR 8799 (HIP 114189); a Gaia DR3 gaia_source cone search (radius 5 arcsec) at the Hipparcos position propagated to J2016.0 (RA 346.87016, Dec +21.13403 deg) returns 1 source(s), 1 with a five-parameter solution. The nearest is Gaia DR3 2832463659640297472 at 0.015 arcsec (G = 5.91, RUWE = 1.47); accepted as a fallback link (acceptance radius 2 arcsec).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.870160%2C+21.134031%2C+0.001389%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 346.870160, 21.134031, 0.001389))", "purpose": "cone-search fallback for missing best-neighbour"}`
- **Retrieved (UTC):** 2026-12-21T10:09:25Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0019_sync.bin` · 3,227 bytes · `unknown`
- **SHA-256:** `6ce37ca00a40ee942815fa86f9662f74138c0a9b188018c48ef3b533dc78c958`
- **Excerpt from the raw response:** `{"source_id": 2832463659640297472, "ra": 346.87016480276117, "dec": 21.134030591019936, "ra_error": 0.037015878, "dec_error": 0.039597515, "parallax": 24.461951706516086, "parallax_error": 0.045453273, "pmra": 108.28364808923558, "pmra_error": 0.05632681, "pmdec": -50.04016524335864, "pmdec_error": 0.059085667, "ruwe": 1.4741439, "phot_g_mean_mag": 5.910741, "radial_velocity": -10.412238}`
- **Interpretation (why this is evidence):** The star is missing from the official best-neighbour table, so the link is established by a positional cone search at the Hipparcos position propagated to the Gaia epoch. A unique five-parameter Gaia source within 2 arcsec of the propagated position identifies the counterpart; the Hipparcos-Gaia proper-motion difference of the linked source is itself part of the anomaly signal, so proper-motion agreement is reported but not required for acceptance. The match separation, magnitude and RUWE are recorded so the reader can judge the identification.
- **Caveats:** Fallback links are not quality-controlled by the Gaia cross-match team. The acceptance radius is 2 arcsec at the propagated position; chance alignments are unlikely for these bright stars but cannot be excluded from position alone. For gam Cep the 1.04 arcsec offset is consistent with its large proper-motion anomaly (an accelerating star is displaced from a constant-pm extrapolation).
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.870160%2C+21.134031%2C+0.001389%29%29>

### EV-HIP-0020 — No hipparcos2_best_neighbour row for eps Eri (HIP 16537); a Gaia DR3 gaia_source cone search (radius 5 arcsec) at the Hipparcos position propagated to J2016.0 (RA 53.22829, Dec -9.45817 deg) returns 1 source(s), 1 with a five-parameter solution. The nearest is Gaia DR3 5164707970261890560 at 0.014 arcsec (G = 3.47, RUWE = 2.72); accepted as a fallback link (acceptance radius 2 arcsec).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+53.228294%2C+-9.458172%2C+0.001389%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 53.228294, -9.458172, 0.001389))", "purpose": "cone-search fallback for missing best-neighbour"}`
- **Retrieved (UTC):** 2026-12-21T10:09:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0020_sync.bin` · 3,215 bytes · `unknown`
- **SHA-256:** `73e9340aab8fd46b4b1c9259d5ebcf9e0923402576b8c06528917987c60cdfff`
- **Excerpt from the raw response:** `{"source_id": 5164707970261890560, "ra": 53.22829341517546, "dec": -9.458168216292322, "ra_error": 0.12144193, "dec_error": 0.09303789, "parallax": 310.5772928005821, "parallax_error": 0.13549915, "pmra": -974.758145249517, "pmra_error": 0.15972257, "pmdec": 20.875840089774208, "pmdec_error": 0.120366044, "ruwe": 2.7166147, "phot_g_mean_mag": 3.465752, "radial_velocity": null}`
- **Interpretation (why this is evidence):** The star is missing from the official best-neighbour table, so the link is established by a positional cone search at the Hipparcos position propagated to the Gaia epoch. A unique five-parameter Gaia source within 2 arcsec of the propagated position identifies the counterpart; the Hipparcos-Gaia proper-motion difference of the linked source is itself part of the anomaly signal, so proper-motion agreement is reported but not required for acceptance. The match separation, magnitude and RUWE are recorded so the reader can judge the identification.
- **Caveats:** Fallback links are not quality-controlled by the Gaia cross-match team. The acceptance radius is 2 arcsec at the propagated position; chance alignments are unlikely for these bright stars but cannot be excluded from position alone. For gam Cep the 1.04 arcsec offset is consistent with its large proper-motion anomaly (an accelerating star is displaced from a constant-pm extrapolation).
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+53.228294%2C+-9.458172%2C+0.001389%29%29>

### EV-HIP-0021 — No hipparcos2_best_neighbour row for HD 62509 (HIP 37826); a Gaia DR3 gaia_source cone search (radius 5 arcsec) at the propagated Hipparcos position (RA 116.32580, Dec +28.02600 deg) returns 0 source(s), none with a five-parameter astrometric solution; no Gaia link is adopted.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+116.325803%2C+28.025995%2C+0.001389%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 116.325803, 28.025995, 0.001389))", "purpose": "cone-search fallback for missing best-neighbour"}`
- **Retrieved (UTC):** 2026-12-21T10:09:33Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0021_sync.bin` · 3,022 bytes · `unknown`
- **SHA-256:** `dab0a90048a18717074031ac9f686cb5d4c855025dc0297b9243f0ad33c4dc4d`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** The host has no canonical best-neighbour link and no acceptable five-parameter Gaia DR3 source within 2 arcsec of the propagated Hipparcos position. The star is therefore excluded from the Hipparcos-Gaia proper-motion anomaly analysis; this is expected for very bright stars (G < ~3) for which Gaia DR3 does not publish a five-parameter solution.
- **Caveats:** A null result within a 5 arcsec cone does not rule out a Gaia source with a larger position offset (e.g. very high proper motion) or a six-parameter/astrometric-poor solution; the Gaia archive was not searched by name.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+116.325803%2C+28.025995%2C+0.001389%29%29>

### EV-HIP-0022 — Gaia DR3 gaiadr3.gaia_source returns five-parameter astrometry, photometry and quality indicators for 14 of 14 linked sources (epoch J2016.0): positions, parallaxes, proper motions and their errors, RUWE, G magnitude and radial velocities where available.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity FROM gaiadr3.gaia_source WHERE source_id IN (348020482735930112,704967037090946688,1019003226022657920,1244571953471006720,1614731957531452544,1779546757669063552,1827242816201846144,2281778105594488192,2832463659640297472,2835207319109249920,4623036865373793408,4792774797545800832,5164707970261890560,6843672087120107264)"}`
- **Retrieved (UTC):** 2026-12-21T10:09:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/hipparcos_astrometry/20261221T100903Z/evidence_raw/EV-HIP-0022_sync.bin` · 5,842 bytes · `unknown`
- **SHA-256:** `faaa715588d62dafde7c40f2c40d290c8201de287b7cf432e099247c9b04fd37`
- **Excerpt from the raw response:** `[{"source_id": 1614731957531452544, "ra": 231.23232031030997, "dec": 58.966142735645974, "ra_error": 0.142813, "dec_error": 0.1336478, "parallax": 32.52388531619131, "parallax_error": 0.13097586, "pmra": -8.182586516680766, "pmra_error": 0.1658386, "pmdec": 17.296024945644415, "pmdec_error": 0.16731367, "ruwe": 2.676171, "phot_g_mean_mag": 2.9729202, "radial_velocity": null}, {"source_id": 1779546757669063552, "ra": 330.79502626424147, "dec": 18.88423938290383, "ra_error": 0.021287126, "dec_error": 0.02266579, "parallax": 20.76938988528237, "parallax_error": 0.02657181, "pmra": 29.76638948770287, "pmra_error": 0.027650503, "pmdec": -17.976036440051033, "pmdec_error": 0.024745557, "ruwe": 0.9842082, "phot_g_mean_mag": 7.5212455, "radial_velocity": -14.7757635}]`
- **Interpretation (why this is evidence):** These rows provide the second astrometric epoch: the Gaia DR3 position at J2016.0 (differenced with Hipparcos to give mu_HG) and Gaia's instantaneous proper motion and formal errors (the modern reference for the anomaly). RUWE indicates whether the five-parameter single-star model fits the Gaia observations well (RUWE ~ 1) or poorly (RUWE > 1.4, often an unresolved companion, crowding or bright-star systematics).
- **Caveats:** Gaia DR3 covers 34 months of data around J2016.0; the published proper motion is an average over that window, not a true instantaneous value, and position and proper motion are correlated. Formal errors are not inflated for high-RUWE sources here. Some linked sources have no radial velocity and some may lack a five-parameter solution (pmra/pmdec/parallax null); those are excluded from the PMa.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29>
