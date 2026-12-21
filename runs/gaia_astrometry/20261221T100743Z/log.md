# Run log — Gaia DR3 astrometric companion indicators for exoplanet hosts and Gaia SSO astrometry cross-check with JPL Horizons

- **Project:** `gaia_astrometry` · **Run directory:** `runs/gaia_astrometry/20261221T100743Z` · **Started (UTC):** 2026-12-21T10:07:43Z
## 0. Scientific question and context

**Question.** Which known exoplanet hosts show Gaia DR3 astrometric signatures of unseen companions (high RUWE, significant excess noise, NSS orbital solutions), and can Gaia's Solar System astrometry of (433) Eros be reproduced with JPL Horizons at the sub-arcsecond level?

This pipeline probes Gaia DR3 astrometry in two complementary regimes. First, it screens 16 bright, well-studied exoplanet hosts spanning hot Jupiters, multi-planet radial-velocity systems, directly imaged companions and hosts with Gaia non-single-star solutions. For each host it finds the Gaia DR3 source, records RUWE and astrometric excess noise, looks for NSS two-body orbital and acceleration solutions, and links the source to its Hipparcos-2 (HIP) number. Second, it takes every Gaia DR3 observation of the bright Amor asteroid (433) Eros, predicts the astrometric position visible from Gaia at each observation epoch using a JPL Horizons geocentric ephemeris plus Gaia parallax and light-time corrections, and computes observed-minus-computed residuals. Both parts are cross-checks of known objects and methods, not discoveries.

**Targets / inputs.**

- **host_sample:**
  - 51 Peg
  - ups And
  - tau Boo
  - 55 Cnc
  - HD 209458
  - HD 189733
  - gam Cep
  - iot Dra
  - HD 39091
  - HD 80606
  - HD 206893
  - bet Pic
  - HR 8799
  - HD 142
  - HD 81040
  - HD 162020
- **cone_radius_deg:** 0.0012
- **asteroid:** (433) Eros
- **asteroid_number_mp:** 433

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars)
- Gaia Archive TAP: gaiadr3.gaia_source, gaiadr3.nss_two_body_orbit, gaiadr3.nss_acceleration_astro, gaiadr3.hipparcos2_best_neighbour, gaiadr3.sso_observation
- JPL Horizons API (observer ephemeris, geocentric, quantities 1,20)

**Why this matters (for astronomers).** Gaia's five-parameter astrometric solution assumes a single star moving in a straight line. An unseen companion makes the photocentre wobble, so the fit residuals grow: RUWE (renormalised unit-weight error) rises above ~1.4 and the astrometric excess noise becomes significant. For sufficiently well-constrained orbits, Gaia DR3 also publishes non-single-star (NSS) orbital or acceleration solutions. Short-period, low-mass planets such as hot Jupiters induce signals far below Gaia's sensitivity, so their hosts should have RUWE ~ 1 and no NSS solution; massive, long-period companions can produce measurable signals. Separately, Gaia observes asteroids with sub-mas precision; comparing those positions with an independent JPL Horizons orbit is a stringent test of epoch handling, coordinate frames and cross-identification.

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Gaia non-single-star two-body orbital solutions.** The Gaia DR3 nss_two_body_orbit table contains astrometric and spectroscopic orbital solutions for stars whose motion is not a straight line, including astrometric orbits where the photocentre wobbles. Columns include period, eccentricity, semi-major axis, inclination, mass ratio, and Thiele-Innes constants. Such solutions are sensitive to companions with masses down to a few tens of Jupiter masses at separations of a few au, so they complement transits and radial velocities. Not every solution is a planet: most are stellar binaries, and the table should be filtered by solution type and quality. <https://doi.org/10.1051/0004-6361/202243934>

> **Gaia astrometry of Solar System objects.** Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>
## 1. Define the exoplanet-host sample from the NASA Exoplanet Archive

*Step key:* `select_host_sample` · *UTC:* 2026-12-21T10:07:44Z

**Why (for astronomers).** A meaningful test of Gaia companion indicators needs known ground truth. We choose bright hosts whose planets span very different masses and orbital periods (hot Jupiters, cold gas giants, brown-dwarf-mass companions, directly imaged planets) plus three hosts with Gaia DR3 NSS orbital solutions. The archive gives the sky positions for the Gaia cone searches and the planet properties against which the astrometric flags are interpreted.

**How.** One TAP/ADQL query to pscomppars selecting hostname, pl_name, ra, dec, pl_orbper, pl_rade, pl_bmasse, sy_vmag, sy_pnum, discoverymethod, sy_pmra, sy_pmdec, sy_plx, sy_dist for the 16 hostnames; rows are grouped by hostname in pipeline.parse_host_sample.

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

**Inputs.**

- **ADQL:** select hostname, pl_name, ra, dec, pl_orbper, pl_rade, pl_bmasse, sy_vmag, sy_pnum, discoverymethod, sy_pmra, sy_pmdec, sy_plx, sy_dist from pscomppars where hostname in ('51 Peg','ups And','tau Boo','55 Cnc','HD 209458','HD 189733','gam Cep','iot Dra','HD 39091','HD 80606','HD 206893','bet Pic','HR 8799','HD 142','HD 81040','HD 162020') order by hostname, pl_orbper
- **requested_hosts:**
  - 51 Peg
  - ups And
  - tau Boo
  - 55 Cnc
  - HD 209458
  - HD 189733
  - gam Cep
  - iot Dra
  - HD 39091
  - HD 80606
  - HD 206893
  - bet Pic
  - HR 8799
  - HD 142
  - HD 81040
  - HD 162020

**Result.**

- **n_hosts:** 16
- **n_planet_rows:** 33
- **hosts_missing_from_archive:** []
- **hosts:**
| hostname | ra | dec | sy_vmag | n_planet_rows | planet_names | min_period_days | max_period_days | max_planet_mass_jup | discovery_methods |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 344.368 | 20.7691 | 5.45309 | 1 | ["51 Peg b"] | 4.2308 | 4.2308 | 0.610001 | ["Radial Velocity"] |
| 55 Cnc | 133.147 | 28.3298 | 5.95084 | 5 | ["55 Cnc e", "55 Cnc b", "55 Cnc c", "55 Cnc f", "55 Cnc d"] | 0.736547 | 4799 | 3.87786 | ["Radial Velocity"] |
| HD 142 | 1.58368 | -49.0754 | 5.7 | 3 | ["HD 142 A d", "HD 142 b", "HD 142 c"] | 108.453 | 10159.6 | 10.901 | ["Radial Velocity"] |
| HD 162020 | 267.66 | -40.3185 | 9.1 | 1 | ["HD 162020 b"] | 8.4282 | 8.4282 | 9.84006 | ["Radial Velocity"] |
| HD 189733 | 300.182 | 22.7098 | 7.67 | 1 | ["HD 189733 b"] | 2.21858 | 2.21858 | 1.13001 | ["Radial Velocity"] |
| HD 206893 | 326.342 | -12.7834 | 6.68804 | 2 | ["HD 206893 c", "HD 206893 b"] | 2290 | 11100 | 19.5 | ["Imaging"] |
| HD 209458 | 330.795 | 18.8842 | 7.65 | 1 | ["HD 209458 b"] | 3.52475 | 3.52475 | 0.730005 | ["Radial Velocity"] |
| HD 39091 | 84.2993 | -80.4646 | 5.65 | 3 | ["pi Men c", "pi Men d", "HD 39091 b"] | 6.26782 | 2088.7 | 12.4 | ["Radial Velocity", "Transit"] |
| HD 80606 | 140.657 | 50.6038 | 9.06 | 1 | ["HD 80606 b"] | 111.437 | 111.437 | 4.16411 | ["Radial Velocity"] |
| HD 81040 | 140.946 | 20.3646 | 7.72 | 1 | ["HD 81040 b"] | 1002.7 | 1002.7 | 7.24001 | ["Radial Velocity"] |
| HR 8799 | 346.87 | 21.134 | 5.98 | 4 | ["HR 8799 e", "HR 8799 d", "HR 8799 c", "HR 8799 b"] | 20815.6 | 170000 | 10.0001 | ["Imaging"] |
| bet Pic | 86.8212 | -51.0661 | 3.85 | 3 | ["bet Pic c", "bet Pic b", "bet Pic d"] | 1202 | 33200 | 8.70001 | ["Imaging", "Radial Velocity"] |
| gam Cep | 354.836 | 77.6331 | 3.23006 | 1 | ["gam Cep b"] | 904 | 904 | 9.40001 | ["Radial Velocity"] |
| iot Dra | 231.232 | 58.9661 | 3.29668 | 2 | ["iot Dra b", "iot Dra c"] | 510.854 | 25000 | 15.6 | ["Radial Velocity"] |
| tau Boo | 206.813 | 17.4572 | 4.48635 | 1 | ["tau Boo b"] | 3.31246 | 3.31246 | 5.94976 | ["Radial Velocity"] |
| ups And | 24.1984 | 41.4038 | 4.09565 | 3 | ["ups And b", "ups And c", "ups And d"] | 4.61703 | 1276.46 | 13.98 | ["Radial Velocity"] |

**Interpretation.** All 16 requested hosts are present in pscomppars (33 planet rows). The sample spans V = 3.23-9.10 mag and distances 12.6-66.5 pc. It includes hot Jupiters with P < 5 d (51 Peg, tau Boo, HD 209458, HD 189733), multi-planet RV systems (ups And, 55 Cnc, iot Dra, HD 39091), eccentric or long-period giants (HD 80606, HD 142, HD 81040, HD 162020) and directly imaged companions (bet Pic, HR 8799, HD 206893).

**Caveats & limitations.**

- The sample is deliberately bright and famous, not a statistical census: it is a validation set for the indicators.
- pl_bmasse is m sin i (minimum mass) for RV planets; true masses can be larger for non-transiting orbits.
- Host coordinates come from the archive at its own reference epoch; a 4.32 arcsec cone search is wide enough for these bright stars but each match separation is still reported.

**Evidence & links.**

- [EV-GAIA-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_rade%2C+pl_bmasse%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+sy_pmra%2C+sy_pmdec%2C+sy_plx%2C+sy_dist+from+pscomppars+where+hostname+in+%28%2751+Peg%27%2C%27ups+And%27%2C%27tau+Boo%27%2C%2755+Cnc%27%2C%27HD+209458%27%2C%27HD+189733%27%2C%27gam+Cep%27%2C%27iot+Dra%27%2C%27HD+39091%27%2C%27HD+80606%27%2C%27HD+206893%27%2C%27bet+Pic%27%2C%27HR+8799%27%2C%27HD+142%27%2C%27HD+81040%27%2C%27HD+162020%27%29+order+by+hostname%2C+pl_orbper&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/>
## 2. Cross-match each host to Gaia DR3 and extract RUWE and astrometric excess noise

*Step key:* `gaia_cone_searches` · *UTC:* 2026-12-21T10:08:43Z

**Why (for astronomers).** The first step of the companion screening is to identify the Gaia DR3 source for each host and read its astrometric quality indicators. RUWE measures how poorly a single-star five-parameter model fits the along-scan astrometry (renormalised so a good single star has RUWE ~ 1); astrometric excess noise is the extra error term (mas) needed to make the residuals consistent with that model. Both respond to an unresolved companion's reflex motion, so they are the primary Gaia screening flags.

**How.** For each of the 16 hosts, a Gaia Archive TAP/ADQL cone search of radius 0.0012 deg (4.32 arcsec) around the NASA Exoplanet Archive position, selecting source_id, position, parallax, proper motions, RUWE, astrometric_excess_noise(_sig), G magnitude, BP-RP, non_single_star, radial velocity and astrometric_params_solved. The nearest candidate is selected; the separation and the number of candidates are recorded. Each query is cached and stored as evidence.

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_radius_arcsec:** 4.32
- **hosts:**
  - 51 Peg
  - ups And
  - tau Boo
  - 55 Cnc
  - HD 209458
  - HD 189733
  - gam Cep
  - iot Dra
  - HD 39091
  - HD 80606
  - HD 206893
  - bet Pic
  - HR 8799
  - HD 142
  - HD 81040
  - HD 162020

**Result.**

- **n_hosts:** 16
- **n_matched:** 16
- **failures:** []
- **table:**
| host | n_cand | source_id | sep_arcsec | G_mag | parallax_mas | RUWE | excess_noise_mas | excess_noise_sig | solution |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ups And | 1 | 348020482735930112 | 0.209 | 3.97 | 74.194 | 7.247 | 1.209 | 2365.2 | 6-parameter (pseudocolour) |
| gam Cep | 1 | 2281778105594488192 | 0.092 | 2.94 | 72.517 | 3.212 | 1.235 | 2468.2 | 6-parameter (pseudocolour) |
| bet Pic | 1 | 4792774797545800832 | 0.042 | 3.82 | 50.931 | 3.072 | 1.386 | 2612.5 | 6-parameter (pseudocolour) |
| HD 162020 | 1 | 5957920668132624256 | 0.016 | 8.77 | 31.862 | 2.902 | 0.451 | 151 | 5-parameter |
| iot Dra | 1 | 1614731957531452544 | 0.01 | 2.97 | 32.524 | 2.676 | 1.059 | 1753.1 | 6-parameter (pseudocolour) |
| HD 81040 | 1 | 637329067477530368 | 0.078 | 7.57 | 29.063 | 1.598 | 0.267 | 55.5 | 5-parameter |
| HR 8799 | 1 | 2832463659640297472 | 0.06 | 5.91 | 24.462 | 1.474 | 0.307 | 122.1 | 5-parameter |
| HD 206893 | 1 | 6843672087120107264 | 0.047 | 6.59 | 24.528 | 1.124 | 0.174 | 39.5 | 5-parameter |
| 51 Peg | 1 | 2835207319109249920 | 0.109 | 5.28 | 64.405 | 1.057 | 0.437 | 277.1 | 5-parameter |
| HD 209458 | 1 | 1779546757669063552 | 0.017 | 7.52 | 20.769 | 0.984 | 0.144 | 12.1 | 5-parameter |
| HD 189733 | 1 | 1827242816201846144 | 0.125 | 7.43 | 50.567 | 0.951 | 0.114 | 13.4 | 5-parameter |
| HD 80606 | 1 | 1019003226022657920 | 0.028 | 8.83 | 15.144 | 0.927 | 0.082 | 7.3 | 5-parameter |
| tau Boo | 1 | 1244571953471006720 | 0.237 | 4.36 | 64.047 | 0.867 | 0.749 | 980.8 | 5-parameter |
| 55 Cnc | 1 | 704967037090946688 | 0.27 | 5.73 | 79.448 | 0.858 | 0.194 | 50.7 | 5-parameter |
| HD 142 | 2 | 4976894960284258048 | 0.288 | 5.59 | 38.195 | 0.843 | 0.267 | 158.2 | 5-parameter |
| HD 39091 | 1 | 4623036865373793408 | 0.547 | 5.51 | 54.683 | 0.814 | 0.29 | 77.1 | 5-parameter |

**Interpretation.** 16 of 16 hosts have a Gaia DR3 source within 4.32 arcsec (all separations are <= 0.547 arcsec). The RUWE values split the sample cleanly: the hot-Jupiter hosts 51 Peg, tau Boo, HD 209458 and HD 189733 have RUWE = 51 Peg 1.06, HD 189733 0.95, HD 209458 0.98, tau Boo 0.87, whereas ups And, gam Cep, iot Dra, bet Pic, HR 8799, HD 81040 and HD 162020 exceed the 1.4 threshold. Four bright hosts (ups And, gam Cep, iot Dra, bet Pic) have six-parameter (pseudocolour) solutions, which is itself a sign of imperfect single-star astrometry. Astrometric excess noise is significant (> 5 sigma) for every host because these bright stars have very small formal errors; the magnitude of the excess noise and RUWE are therefore more discriminating than the significance alone.

**Caveats & limitations.**

- RUWE and excess noise are screening flags, not companion detections: blends, crowding and bright-star systematics can also raise them.
- Excess-noise significance > 5 is satisfied by all 16 bright hosts here, so it must not be used as a stand-alone companion flag.
- The cone search selects the nearest source within 4.32 arcsec; HD 142 returned two candidates and the nearest (0.288 arcsec) was chosen. Separations are reported so the match can be audited.
- The archive coordinates are close to the Gaia epoch; for very high proper-motion stars a J2000 position would fall outside a 4.32 arcsec cone, so this small radius relies on the archive positions being near J2016.0 (verified for 55 Cnc).

**Evidence & links.**

- [EV-GAIA-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+344.3675399%2C+20.7690958%2C+0.0012%29%29)
- [EV-GAIA-0003](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+133.1468373%2C+28.3298154%2C+0.0012%29%29)
- [EV-GAIA-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+1.5836771%2C+-49.0753625%2C+0.0012%29%29)
- [EV-GAIA-0005](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+267.6599252%2C+-40.3184646%2C+0.0012%29%29)
- [EV-GAIA-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+300.1821223%2C+22.7097759%2C+0.0012%29%29)
- [EV-GAIA-0007](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+326.3416874%2C+-12.7833522%2C+0.0012%29%29)
- [EV-GAIA-0008](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+330.7950219%2C+18.8842419%2C+0.0012%29%29)
- [EV-GAIA-0009](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.0012%29%29)
- [EV-GAIA-0010](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.6569501%2C+50.6037764%2C+0.0012%29%29)
- [EV-GAIA-0011](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.9455027%2C+20.3646078%2C+0.0012%29%29)
- [EV-GAIA-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.8701486%2C+21.1340376%2C+0.0012%29%29)
- [EV-GAIA-0013](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+86.8212337%2C+-51.066148%2C+0.0012%29%29)
- [EV-GAIA-0014](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.8358233%2C+77.6331009%2C+0.0012%29%29)
- [EV-GAIA-0015](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+231.2323227%2C+58.9661403%2C+0.0012%29%29)
- [EV-GAIA-0016](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+206.8134593%2C+17.4571647%2C+0.0012%29%29)
- [EV-GAIA-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+24.1983534%2C+41.4038147%2C+0.0012%29%29)
- <https://gea.esac.esa.int/archive/>
- <https://www.cosmos.esa.int/web/gaia/dr3>
## 3. Query Gaia DR3 non-single-star two-body orbital and acceleration solutions for the matched hosts

*Step key:* `query_nss_solutions` · *UTC:* 2026-12-21T10:08:53Z

**Why (for astronomers).** RUWE and excess noise say that the single-star model fits poorly, but they do not say why or provide an orbit. The Gaia DR3 NSS tables publish actual orbital solutions (period, eccentricity, significance, quality flags) for stars whose astrometric or spectroscopic motion is non-linear, plus acceleration solutions for long-period perturbers. Checking these tables separates hosts with a published Gaia orbit from hosts that only show a poor single-star fit.

**How.** Two Gaia Archive TAP/ADQL queries with WHERE source_id IN (<matched Gaia source_ids>): one on gaiadr3.nss_two_body_orbit and one on gaiadr3.nss_acceleration_astro. Rows are summarised by pipeline.summarise_nss / summarise_acceleration, flags are decoded (bits 6 and 7) and matched back to host names by source_id.

> **Gaia non-single-star two-body orbital solutions.** The Gaia DR3 nss_two_body_orbit table contains astrometric and spectroscopic orbital solutions for stars whose motion is not a straight line, including astrometric orbits where the photocentre wobbles. Columns include period, eccentricity, semi-major axis, inclination, mass ratio, and Thiele-Innes constants. Such solutions are sensitive to companions with masses down to a few tens of Jupiter masses at separations of a few au, so they complement transits and radial velocities. Not every solution is a planet: most are stellar binaries, and the table should be filtered by solution type and quality. <https://doi.org/10.1051/0004-6361/202243934>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

**Inputs.**

- **source_ids:**
  - 2835207319109249920
  - 704967037090946688
  - 4976894960284258048
  - 5957920668132624256
  - 1827242816201846144
  - 6843672087120107264
  - 1779546757669063552
  - 4623036865373793408
  - 1019003226022657920
  - 637329067477530368
  - 2832463659640297472
  - 4792774797545800832
  - 2281778105594488192
  - 1614731957531452544
  - 1244571953471006720
  - 348020482735930112
- **ADQL_two_body:** SELECT source_id, nss_solution_type, period, period_error, eccentricity, eccentricity_error, semi_amplitude_primary, mass_ratio, significance, flags, goodness_of_fit, efficiency, inclination, arg_periastron, astrometric_n_obs_al, astrometric_n_good_obs_al, rv_n_obs_primary FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (2835207319109249920,704967037090946688,4976894960284258048,5957920668132624256,1827242816201846144,6843672087120107264,1779546757669063552,4623036865373793408,1019003226022657920,637329067477530368,2832463659640297472,4792774797545800832,2281778105594488192,1614731957531452544,1244571953471006720,348020482735930112)
- **ADQL_acceleration:** SELECT source_id, nss_solution_type, significance, flags, goodness_of_fit, accel_ra, accel_ra_error, accel_dec, accel_dec_error, astrometric_n_obs_al, astrometric_n_good_obs_al FROM gaiadr3.nss_acceleration_astro WHERE source_id IN (2835207319109249920,704967037090946688,4976894960284258048,5957920668132624256,1827242816201846144,6843672087120107264,1779546757669063552,4623036865373793408,1019003226022657920,637329067477530368,2832463659640297472,4792774797545800832,2281778105594488192,1614731957531452544,1244571953471006720,348020482735930112)

**Result.**

- **n_two_body_solutions:** 3
- **n_acceleration_solutions:** 0
- **two_body_solutions:**
| host | source_id | type | period_d | period_err_d | ecc | significance | flags | flags_decoded | goodness_of_fit | efficiency | cycles_in_dr3_baseline | astrometric_n_good_obs_al |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 81040 | 637329067477530368 | OrbitalTargetedSearchValidated | 850.838 | 112.527 | 0.369 | 12.12 | 192 | RV available (bit 6); RV used for perspective-acceleration correction (bit 7) | -0.46267 | 0.275028 | 1.22 | 411 |
| HD 162020 | 5957920668132624256 | OrbitalTargetedSearchValidated | 8.4291 | 0.001 | 0.234 | 31.37 | 192 | RV available (bit 6); RV used for perspective-acceleration correction (bit 7) | 1.15158 | 0 | 123.15 | 321 |
| HD 142 | 4976894960284258048 | OrbitalTargetedSearch | 318.576 | 6.5366 | 0.257 | 7.3 | 192 | RV available (bit 6); RV used for perspective-acceleration correction (bit 7) | 1.5451 | 0 | 3.26 | 768 |
- **acceleration_solutions:** []
- **query_errors:**
  - **two_body:** n/a
  - **acceleration:** n/a

**Interpretation.** Gaia DR3 publishes 3 two-body solution(s) among the 16 matched hosts: HD 81040 (OrbitalTargetedSearchValidated, P = 850.84 d, e = 0.37, significance 12.1 sigma), HD 162020 (OrbitalTargetedSearchValidated, P = 8.43 d, e = 0.23, significance 31.4 sigma), HD 142 (OrbitalTargetedSearch, P = 318.58 d, e = 0.26, significance 7.3 sigma). All three are 'OrbitalTargetedSearch' astrometric solutions, i.e. targeted fits at known planet/brown-dwarf hosts rather than blind discoveries; HD 81040 and HD 162020 are the 'Validated' subtype, while HD 142 is the unvalidated subtype with a modest significance. Fitted periods versus the nearest archive periods: HD 81040: 850.8379 ± 112.5271 d (nearest archive period 1002.70 d); HD 162020: 8.4291 ± 0.0010 d (nearest archive period 8.43 d); HD 142: 318.5760 ± 6.5366 d (nearest archive period 351.43 d). HD 162020 agrees with its archive period essentially exactly, HD 81040 agrees within its large 113 d period uncertainty, but HD 142's fitted period is about 9% (≈5σ) shorter than the current archive period of 351.4 d, reinforcing caution about the unvalidated solution. Flags are 192 for all three (RV available and used for perspective acceleration correction). The acceleration table returns 0 rows. Notably, the high-RUWE hosts ups And, gam Cep, iot Dra and bet Pic have no DR3 NSS two-body or acceleration solution, and HD 142 has an NSS solution despite a low RUWE of 0.84: the indicators are complementary.

**Caveats & limitations.**

- NSS solutions are dominated by stellar binaries; here the three solutions are targeted-search fits for known planetary/sub-stellar companions and should not be read as Gaia discoveries.
- 'OrbitalTargetedSearch' without 'Validated' (HD 142, significance 7.3 sigma) is less secure than the validated subtype.
- No NSS row does not mean no companion: DR3 NSS completeness is limited, and orbits longer than the 34-month baseline are hard to constrain.
- Flags 192 only mean that a radial velocity was available and used for perspective-acceleration correction; they are not a quality score. goodness_of_fit is a Gaussianised chi-square (F2) that should be near 0 for a good fit.

**Evidence & links.**

- [EV-GAIA-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+period_error%2C+eccentricity%2C+eccentricity_error%2C+semi_amplitude_primary%2C+mass_ratio%2C+significance%2C+flags%2C+goodness_of_fit%2C+efficiency%2C+inclination%2C+arg_periastron%2C+astrometric_n_obs_al%2C+astrometric_n_good_obs_al%2C+rv_n_obs_primary+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- [EV-GAIA-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+significance%2C+flags%2C+goodness_of_fit%2C+accel_ra%2C+accel_ra_error%2C+accel_dec%2C+accel_dec_error%2C+astrometric_n_obs_al%2C+astrometric_n_good_obs_al+FROM+gaiadr3.nss_acceleration_astro+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- <https://doi.org/10.1051/0004-6361/202243934>
## 4. Link the matched Gaia sources to Hipparcos-2 (HIP) numbers

*Step key:* `link_hipparcos` · *UTC:* 2026-12-21T10:08:55Z

**Why (for astronomers).** Hipparcos measured the same bright stars at epoch J1991.25, about 24.75 years before Gaia DR3. Linking the Gaia source to its HIP number turns each host into a long-baseline astrometric target: a companion that changes the instantaneous proper motion produces a Hipparcos-Gaia proper-motion anomaly. Even before that analysis, the HIP identifier is the standard cross-catalogue name.

**How.** One Gaia Archive TAP/ADQL query on gaiadr3.hipparcos2_best_neighbour with WHERE source_id IN (<matched source_ids>), selecting original_ext_source_id (the HIP number), angular_distance, number_of_neighbours and xm_flag.

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **source_ids:**
  - 2835207319109249920
  - 704967037090946688
  - 4976894960284258048
  - 5957920668132624256
  - 1827242816201846144
  - 6843672087120107264
  - 1779546757669063552
  - 4623036865373793408
  - 1019003226022657920
  - 637329067477530368
  - 2832463659640297472
  - 4792774797545800832
  - 2281778105594488192
  - 1614731957531452544
  - 1244571953471006720
  - 348020482735930112
- **ADQL:** SELECT source_id, original_ext_source_id, angular_distance, number_of_neighbours, xm_flag FROM gaiadr3.hipparcos2_best_neighbour WHERE source_id IN (2835207319109249920,704967037090946688,4976894960284258048,5957920668132624256,1827242816201846144,6843672087120107264,1779546757669063552,4623036865373793408,1019003226022657920,637329067477530368,2832463659640297472,4792774797545800832,2281778105594488192,1614731957531452544,1244571953471006720,348020482735930112)

**Result.**

- **n_linked:** 13
- **linked_hosts:**
  - 51 Peg
  - 55 Cnc
  - HD 142
  - HD 189733
  - HD 206893
  - HD 209458
  - HD 39091
  - HD 80606
  - HD 81040
  - bet Pic
  - iot Dra
  - tau Boo
  - ups And
- **unlinked_hosts:**
  - HD 162020
  - HR 8799
  - gam Cep
- **query_error:** n/a
- **table:**
| host | source_id | hip_number | angular_distance_arcsec | number_of_neighbours | xm_flag |
| --- | --- | --- | --- | --- | --- |
| ups And | 348020482735930112 | 7513 | 0.0207846 | 1 | 8 |
| gam Cep | 2281778105594488192 | n/a | n/a | n/a | n/a |
| bet Pic | 4792774797545800832 | 27321 | 0.00642658 | 1 | 8 |
| HD 162020 | 5957920668132624256 | n/a | n/a | n/a | n/a |
| iot Dra | 1614731957531452544 | 75458 | 0.00794896 | 1 | 8 |
| HD 81040 | 637329067477530368 | 46076 | 0.0031748 | 1 | 8 |
| HR 8799 | 2832463659640297472 | n/a | n/a | n/a | n/a |
| HD 206893 | 6843672087120107264 | 107412 | 0.0153759 | 1 | 72 |
| 51 Peg | 2835207319109249920 | 113357 | 0.00570383 | 1 | 8 |
| HD 209458 | 1779546757669063552 | 108859 | 0.00132489 | 1 | 8 |
| HD 189733 | 1827242816201846144 | 98505 | 0.00221964 | 1 | 8 |
| HD 80606 | 1019003226022657920 | 45982 | 0.00985409 | 1 | 8 |
| tau Boo | 1244571953471006720 | 67275 | 0.214041 | 1 | 72 |
| 55 Cnc | 704967037090946688 | 43587 | 0.00162495 | 1 | 8 |
| HD 142 | 4976894960284258048 | 522 | 0.025562 | 1 | 72 |
| HD 39091 | 4623036865373793408 | 26394 | 0.0152824 | 1 | 72 |

**Interpretation.** 13 of 16 matched hosts have a Hipparcos-2 link (51 Peg, 55 Cnc, HD 142, HD 189733, HD 206893, HD 209458, HD 39091, HD 80606, HD 81040, bet Pic, iot Dra, tau Boo, ups And); HD 162020, HR 8799, gam Cep has no row in the table. 12 of the 13 linked hosts have match separations of 0.0013-0.0256 arcsec, confirming secure identifications; tau Boo is the outlier at 0.2140 arcsec (xm_flag 72), so its HIP pairing is less secure and should be checked before a proper-motion-anomaly analysis. The links make these hosts directly usable for a future Hipparcos-Gaia proper-motion-anomaly analysis, which is more sensitive to long-period giant planets than RUWE alone.

**Caveats & limitations.**

- gam Cep has no hipparcos2_best_neighbour row in this query, so the absence of a link is a cross-match limitation, not evidence that the star is absent from Hipparcos.
- angular_distance is a positional match distance in arcsec; it does not include the 24.75-year proper-motion propagation.
- A HIP link by itself says nothing about companions; it is the baseline for a later acceleration analysis.

**Evidence & links.**

- [EV-GAIA-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- <https://gea.esac.esa.int/archive/>
## 5. Combine RUWE, excess-noise, NSS and Hipparcos indicators into the host screening table

*Step key:* `flag_host_indicators` · *UTC:* 2026-12-21T10:08:55Z

**Why (for astronomers).** No single Gaia indicator is definitive. RUWE > 1.4 flags a poor single-star fit; astrometric excess noise significance > 5 says the excess is statistically real; an NSS row gives an actual orbit; and the HIP link provides the long-baseline context. Putting them side by side for hosts with known planets shows which indicators respond to which kind of companion, and which do not.

**How.** For each matched host: ruwe_flag = RUWE > 1.4; excess_noise_flag = astrometric_excess_noise_sig > 5 (with positive excess noise); nss flag = any row in nss_two_body_orbit or nss_acceleration_astro; screening flag = RUWE > 1.4 OR an NSS solution. The table is ordered by decreasing RUWE.

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Gaia non-single-star two-body orbital solutions.** The Gaia DR3 nss_two_body_orbit table contains astrometric and spectroscopic orbital solutions for stars whose motion is not a straight line, including astrometric orbits where the photocentre wobbles. Columns include period, eccentricity, semi-major axis, inclination, mass ratio, and Thiele-Innes constants. Such solutions are sensitive to companions with masses down to a few tens of Jupiter masses at separations of a few au, so they complement transits and radial velocities. Not every solution is a planet: most are stellar binaries, and the table should be filtered by solution type and quality. <https://doi.org/10.1051/0004-6361/202243934>

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **ruwe_threshold:** 1.4
- **excess_noise_sig_threshold:** 5
- **n_matched_hosts:** 16

**Result.**

- **summary:**
  - **n_hosts_requested:** 16
  - **n_hosts_in_nea:** 16
  - **n_matched:** 16
  - **n_unmatched:** 0
  - **n_ruwe_flagged:** 7
  - **ruwe_flagged_hosts:**
    - HD 162020
    - HD 81040
    - HR 8799
    - bet Pic
    - gam Cep
    - iot Dra
    - ups And
  - **n_excess_noise_flagged:** 16
  - **excess_noise_flagged_hosts:**
    - 51 Peg
    - 55 Cnc
    - HD 142
    - HD 162020
    - HD 189733
    - HD 206893
    - HD 209458
    - HD 39091
    - HD 80606
    - HD 81040
    - HR 8799
    - bet Pic
    - gam Cep
    - iot Dra
    - tau Boo
    - ups And
  - **n_nss_hosts:** 3
  - **nss_hosts:**
    - HD 142
    - HD 162020
    - HD 81040
  - **n_screening_flagged:** 8
  - **screening_flagged_hosts:**
    - HD 142
    - HD 162020
    - HD 81040
    - HR 8799
    - bet Pic
    - gam Cep
    - iot Dra
    - ups And
  - **n_any_flag:** 16
  - **any_flag_hosts:**
    - 51 Peg
    - 55 Cnc
    - HD 142
    - HD 162020
    - HD 189733
    - HD 206893
    - HD 209458
    - HD 39091
    - HD 80606
    - HD 81040
    - HR 8799
    - bet Pic
    - gam Cep
    - iot Dra
    - tau Boo
    - ups And
  - **n_hipparcos_linked:** 13
  - **query_failures:** []
- **table:**
| host | n_planets | source_id | sep_arcsec | G_mag | parallax_mas | RUWE | excess_noise_mas | excess_noise_sig | flags | NSS | HIP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ups And | 3 | 348020482735930112 | 0.209 | 3.97 | 74.19 | 7.247 | 1.209 | 2365.2 | RUWE>1.4; exn_sig>5 | — | HIP 7513 (0.0208") |
| gam Cep | 1 | 2281778105594488192 | 0.092 | 2.94 | 72.52 | 3.212 | 1.235 | 2468.2 | RUWE>1.4; exn_sig>5 | — | — |
| bet Pic | 3 | 4792774797545800832 | 0.042 | 3.82 | 50.93 | 3.072 | 1.386 | 2612.5 | RUWE>1.4; exn_sig>5 | — | HIP 27321 (0.0064") |
| HD 162020 | 1 | 5957920668132624256 | 0.016 | 8.77 | 31.86 | 2.902 | 0.451 | 151 | RUWE>1.4; exn_sig>5; NSS | OrbitalTargetedSearchValidated (P=8.429 d, 31.4σ) | — |
| iot Dra | 2 | 1614731957531452544 | 0.01 | 2.97 | 32.52 | 2.676 | 1.059 | 1753.1 | RUWE>1.4; exn_sig>5 | — | HIP 75458 (0.0079") |
| HD 81040 | 1 | 637329067477530368 | 0.078 | 7.57 | 29.06 | 1.598 | 0.267 | 55.5 | RUWE>1.4; exn_sig>5; NSS | OrbitalTargetedSearchValidated (P=850.838 d, 12.1σ) | HIP 46076 (0.0032") |
| HR 8799 | 4 | 2832463659640297472 | 0.06 | 5.91 | 24.46 | 1.474 | 0.307 | 122.1 | RUWE>1.4; exn_sig>5 | — | — |
| HD 206893 | 2 | 6843672087120107264 | 0.047 | 6.59 | 24.53 | 1.124 | 0.174 | 39.5 | exn_sig>5 | — | HIP 107412 (0.0154") |
| 51 Peg | 1 | 2835207319109249920 | 0.109 | 5.28 | 64.4 | 1.057 | 0.437 | 277.1 | exn_sig>5 | — | HIP 113357 (0.0057") |
| HD 209458 | 1 | 1779546757669063552 | 0.017 | 7.52 | 20.77 | 0.984 | 0.144 | 12.1 | exn_sig>5 | — | HIP 108859 (0.0013") |
| HD 189733 | 1 | 1827242816201846144 | 0.125 | 7.43 | 50.57 | 0.951 | 0.114 | 13.4 | exn_sig>5 | — | HIP 98505 (0.0022") |
| HD 80606 | 1 | 1019003226022657920 | 0.028 | 8.83 | 15.14 | 0.927 | 0.082 | 7.3 | exn_sig>5 | — | HIP 45982 (0.0099") |
| tau Boo | 1 | 1244571953471006720 | 0.237 | 4.36 | 64.05 | 0.867 | 0.749 | 980.8 | exn_sig>5 | — | HIP 67275 (0.2140") |
| 55 Cnc | 5 | 704967037090946688 | 0.27 | 5.73 | 79.45 | 0.858 | 0.194 | 50.7 | exn_sig>5 | — | HIP 43587 (0.0016") |
| HD 142 | 3 | 4976894960284258048 | 0.288 | 5.59 | 38.19 | 0.843 | 0.267 | 158.2 | exn_sig>5; NSS | OrbitalTargetedSearch (P=318.576 d, 7.3σ) | HIP 522 (0.0256") |
| HD 39091 | 3 | 4623036865373793408 | 0.547 | 5.51 | 54.68 | 0.814 | 0.29 | 77.1 | exn_sig>5 | — | HIP 26394 (0.0153") |

**Interpretation.** Of 16 matched hosts, 7 have RUWE > 1.4 (HD 162020, HD 81040, HR 8799, bet Pic, gam Cep, iot Dra, ups And), 3 have a Gaia DR3 NSS solution (HD 142, HD 162020, HD 81040), and the union of the two screening flags selects 8 hosts (HD 142, HD 162020, HD 81040, HR 8799, bet Pic, gam Cep, iot Dra, ups And). All 16 hosts exceed the 5 sigma excess-noise threshold because their formal errors are tiny, which is why that threshold is reported but not used alone. The four hot-Jupiter hosts (51 Peg, tau Boo, HD 209458, HD 189733) and the warm Neptune host 55 Cnc all have RUWE < 1.1 and no NSS solution, exactly as expected for short-period low-mass planets. The high-RUWE hosts are the ones with massive or long-period companions (ups And, gam Cep, iot Dra, bet Pic, HR 8799, HD 81040, HD 162020). HD 142 is the instructive exception: low RUWE (0.84) but a published targeted-search NSS solution. HD 206893, HD 39091 and HD 80606 also have low RUWE and no NSS row, showing that low RUWE does not rule out a companion.

**Caveats & limitations.**

- These are screening flags on known planet hosts, not companion discoveries; no new companion is claimed.
- RUWE can be inflated by blends, crowding and bright-star systematics; six-parameter solutions (ups And, gam Cep, iot Dra, bet Pic) are themselves a warning that the five-parameter model is imperfect.
- Excess-noise significance > 5 selects every bright host here and is therefore not a useful stand-alone discriminator.
- Gaia is insensitive to short-period, low-mass planets: RUWE ~ 1 for hot-Jupiter hosts is expected and does not contradict the planets' existence.
- NSS solutions are incomplete for long-period orbits and most DR3 NSS solutions are stellar binaries; the three here are targeted fits at known planet/brown-dwarf hosts.
- One host (gam Cep) has no Hipparcos-2 link row, and one host (HD 142) had two Gaia candidates within the cone; separations and candidate counts are reported in the evidence.

**Evidence & links.**

- [EV-GAIA-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_rade%2C+pl_bmasse%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+sy_pmra%2C+sy_pmdec%2C+sy_plx%2C+sy_dist+from+pscomppars+where+hostname+in+%28%2751+Peg%27%2C%27ups+And%27%2C%27tau+Boo%27%2C%2755+Cnc%27%2C%27HD+209458%27%2C%27HD+189733%27%2C%27gam+Cep%27%2C%27iot+Dra%27%2C%27HD+39091%27%2C%27HD+80606%27%2C%27HD+206893%27%2C%27bet+Pic%27%2C%27HR+8799%27%2C%27HD+142%27%2C%27HD+81040%27%2C%27HD+162020%27%29+order+by+hostname%2C+pl_orbper&format=json)
- [EV-GAIA-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+344.3675399%2C+20.7690958%2C+0.0012%29%29)
- [EV-GAIA-0003](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+133.1468373%2C+28.3298154%2C+0.0012%29%29)
- [EV-GAIA-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+1.5836771%2C+-49.0753625%2C+0.0012%29%29)
- [EV-GAIA-0005](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+267.6599252%2C+-40.3184646%2C+0.0012%29%29)
- [EV-GAIA-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+300.1821223%2C+22.7097759%2C+0.0012%29%29)
- [EV-GAIA-0007](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+326.3416874%2C+-12.7833522%2C+0.0012%29%29)
- [EV-GAIA-0008](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+330.7950219%2C+18.8842419%2C+0.0012%29%29)
- [EV-GAIA-0009](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.0012%29%29)
- [EV-GAIA-0010](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.6569501%2C+50.6037764%2C+0.0012%29%29)
- [EV-GAIA-0011](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.9455027%2C+20.3646078%2C+0.0012%29%29)
- [EV-GAIA-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.8701486%2C+21.1340376%2C+0.0012%29%29)
- [EV-GAIA-0013](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+86.8212337%2C+-51.066148%2C+0.0012%29%29)
- [EV-GAIA-0014](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.8358233%2C+77.6331009%2C+0.0012%29%29)
- [EV-GAIA-0015](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+231.2323227%2C+58.9661403%2C+0.0012%29%29)
- [EV-GAIA-0016](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+206.8134593%2C+17.4571647%2C+0.0012%29%29)
- [EV-GAIA-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+24.1983534%2C+41.4038147%2C+0.0012%29%29)
- [EV-GAIA-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+period_error%2C+eccentricity%2C+eccentricity_error%2C+semi_amplitude_primary%2C+mass_ratio%2C+significance%2C+flags%2C+goodness_of_fit%2C+efficiency%2C+inclination%2C+arg_periastron%2C+astrometric_n_obs_al%2C+astrometric_n_good_obs_al%2C+rv_n_obs_primary+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- [EV-GAIA-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+significance%2C+flags%2C+goodness_of_fit%2C+accel_ra%2C+accel_ra_error%2C+accel_dec%2C+accel_dec_error%2C+astrometric_n_obs_al%2C+astrometric_n_good_obs_al+FROM+gaiadr3.nss_acceleration_astro+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- [EV-GAIA-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- <https://www.cosmos.esa.int/web/gaia/dr3>
- <https://doi.org/10.1051/0004-6361/202243934>
## 6. Plot RUWE and astrometric excess noise for the host sample

*Step key:* `plot_host_indicators` · *UTC:* 2026-12-21T10:08:57Z

**Why (for astronomers).** A bar chart ordered by RUWE makes the separation between the single-star-like hot-Jupiter hosts and the companion-indicator hosts immediately visible, and shows which hosts have published NSS solutions. The excess-noise panel exposes the significance-versus-magnitude caveat.

**How.** pipeline.make_host_indicators_plot: two shared-axis panels, RUWE (red above 1.4) with NSS markers, and astrometric excess noise in mas labelled with significance.

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

**Outputs.**

- **plot:** artifacts/gaia_host_indicators.png

**Result.**

- **n_hosts_plotted:** 16
- **ruwe_flagged:**
  - HD 162020
  - HD 81040
  - HR 8799
  - bet Pic
  - gam Cep
  - iot Dra
  - ups And
- **nss_hosts:**
  - HD 142
  - HD 162020
  - HD 81040

**Interpretation.** Seven hosts stand above the RUWE = 1.4 line and three carry NSS solutions (two of which, HD 81040 and HD 162020, are also above 1.4). The plot is a screening overview only: a bar above the line means 'worth follow-up', not 'companion confirmed'.

**Caveats & limitations.**

- Bar height depends on the Gaia astrometric solution type; six-parameter (pseudocolour) solutions can have inflated RUWE.
- The excess-noise significance labels are all > 5, illustrating why magnitude and RUWE carry more information than the significance threshold alone.

**Evidence & links.**

- [EV-GAIA-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_rade%2C+pl_bmasse%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+sy_pmra%2C+sy_pmdec%2C+sy_plx%2C+sy_dist+from+pscomppars+where+hostname+in+%28%2751+Peg%27%2C%27ups+And%27%2C%27tau+Boo%27%2C%2755+Cnc%27%2C%27HD+209458%27%2C%27HD+189733%27%2C%27gam+Cep%27%2C%27iot+Dra%27%2C%27HD+39091%27%2C%27HD+80606%27%2C%27HD+206893%27%2C%27bet+Pic%27%2C%27HR+8799%27%2C%27HD+142%27%2C%27HD+81040%27%2C%27HD+162020%27%29+order+by+hostname%2C+pl_orbper&format=json)
- [EV-GAIA-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+344.3675399%2C+20.7690958%2C+0.0012%29%29)
- [EV-GAIA-0003](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+133.1468373%2C+28.3298154%2C+0.0012%29%29)
- [EV-GAIA-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+1.5836771%2C+-49.0753625%2C+0.0012%29%29)
- [EV-GAIA-0005](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+267.6599252%2C+-40.3184646%2C+0.0012%29%29)
- [EV-GAIA-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+300.1821223%2C+22.7097759%2C+0.0012%29%29)
- [EV-GAIA-0007](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+326.3416874%2C+-12.7833522%2C+0.0012%29%29)
- [EV-GAIA-0008](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+330.7950219%2C+18.8842419%2C+0.0012%29%29)
- [EV-GAIA-0009](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.0012%29%29)
- [EV-GAIA-0010](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.6569501%2C+50.6037764%2C+0.0012%29%29)
- [EV-GAIA-0011](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.9455027%2C+20.3646078%2C+0.0012%29%29)
- [EV-GAIA-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.8701486%2C+21.1340376%2C+0.0012%29%29)
- [EV-GAIA-0013](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+86.8212337%2C+-51.066148%2C+0.0012%29%29)
- [EV-GAIA-0014](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.8358233%2C+77.6331009%2C+0.0012%29%29)
- [EV-GAIA-0015](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+231.2323227%2C+58.9661403%2C+0.0012%29%29)
- [EV-GAIA-0016](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+206.8134593%2C+17.4571647%2C+0.0012%29%29)
- [EV-GAIA-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+24.1983534%2C+41.4038147%2C+0.0012%29%29)
## 7. Retrieve all Gaia DR3 observations of (433) Eros and convert the Gaia epochs to JD(UTC)

*Step key:* `query_gaia_sso` · *UTC:* 2026-12-21T10:09:00Z

**Why (for astronomers).** Asteroids are the other place where Gaia's microarcsecond astrometry is transformative: each transit gives a precise position at a precisely known epoch. (433) Eros is a bright Amor asteroid with well-determined orbit and a long Gaia baseline, making it ideal for checking that we can reproduce its observed positions from an independent ephemeris. This also validates our epoch and coordinate handling.

**How.** One Gaia Archive TAP/ADQL query on gaiadr3.sso_observation with WHERE number_mp=433, selecting epoch, epoch_utc, ra, dec, random/systematic errors, g_mag and Gaia's geocentric x/y/z. Rows are parsed by pipeline.parse_sso_observations, sorted by epoch, and converted with JD(UTC) = epoch_utc + 2455197.5 (the Gaia DR3 data-model definition of epoch_utc).

> **Gaia astrometry of Solar System objects.** Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

**Inputs.**

- **ADQL:** SELECT number_mp, denomination, epoch, epoch_utc, ra, dec, ra_error_random, dec_error_random, ra_error_systematic, dec_error_systematic, ra_dec_correlation_random, g_mag, x_gaia_geocentric, y_gaia_geocentric, z_gaia_geocentric FROM gaiadr3.sso_observation WHERE number_mp=433
- **number_mp:** 433

**Result.**

- **number_mp:** 433
- **denomination:** eros
- **n_records:** 128
- **n_used:** 128
- **n_dropped:** 0
- **epoch_utc_min:** 1752.35
- **epoch_utc_max:** 2677.97
- **jd_utc_min:** 2.45695e+06
- **jd_utc_max:** 2.45788e+06
- **utc_start:** 2014-10-19
- **utc_end:** 2017-05-01
- **span_days:** 925.62
- **ra_min_deg:** 21.9804
- **ra_max_deg:** 341.07
- **dec_min_deg:** -25.4263
- **dec_max_deg:** 23.3065
- **g_mag_min:** 12.1228
- **g_mag_median:** 13.6251
- **g_mag_max:** 15.1771
- **median_ra_error_random_mas:** 346.923
- **median_dec_error_random_mas:** 187.842
- **median_ra_error_systematic_mas:** 2.01933
- **median_dec_error_systematic_mas:** 1.10192
- **gaia_geocentric_distance_au_min:** 0.00926239
- **gaia_geocentric_distance_au_max:** 0.0108755

**Interpretation.** Gaia DR3 contains 128 usable observations of Eros from 2014-10-19 to 2017-05-01 (a 925.6-day baseline). epoch_utc values of 1752.35-2677.97 are Gaia-centric JD(UTC) minus 2455197.5, giving JD(UTC) 2456949.847-2457875.467; treating them as Julian years or MJD would be wrong by months to decades. Eros moves through roughly 22-341 deg in RA over the baseline, so the ephemeris must cover the whole interval. Gaia's geocentric distance is 0.0093-0.0109 au from Earth (L2), which is why a geocentric Horizons prediction needs a ~1000 arcsec parallax correction.

**Caveats & limitations.**

- Epochs are given in UTC as a convenience by the Gaia SSO team; for sub-mas work the TCB epoch column should be used instead.
- The table has one row per CCD transit, so the effective number of independent epochs is smaller than the row count.
- g_mag is missing for a few rows (kept as NaN; they still have valid positions).

**Evidence & links.**

- [EV-GAIA-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+number_mp%2C+denomination%2C+epoch%2C+epoch_utc%2C+ra%2C+dec%2C+ra_error_random%2C+dec_error_random%2C+ra_error_systematic%2C+dec_error_systematic%2C+ra_dec_correlation_random%2C+g_mag%2C+x_gaia_geocentric%2C+y_gaia_geocentric%2C+z_gaia_geocentric+FROM+gaiadr3.sso_observation+WHERE+number_mp%3D433)
- <https://gea.esac.esa.int/archive/>
## 8. Fetch and parse the JPL Horizons geocentric ephemeris of (433) Eros

*Step key:* `horizons_ephemeris` · *UTC:* 2026-12-21T10:09:00Z

**Why (for astronomers).** To turn Gaia positions into (O-C) residuals we need an independent predicted position at each Gaia epoch. JPL Horizons provides high-precision astrometric RA/Dec for Eros from its fitted orbit. The ephemeris must cover the full Gaia baseline and its time scale and units must be handled explicitly: Horizons dates are UTC, RA is in sexagesimal hours and Dec in sexagesimal degrees.

**How.** GET JPL Horizons API with COMMAND='433', CENTER='500@399', EPHEM_TYPE='OBSERVER', START_TIME='2014-10-01', STOP_TIME='2017-05-10', STEP_SIZE='1d', QUANTITIES='1,20' and CSV output. pipeline.parse_horizons_ephemeris parses Date__(UT)__HR:MN to JD(UTC), R.A._(ICRF) hours x15 to degrees, DEC__(ICRF) to degrees and delta to au.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Gaia astrometry of Solar System objects.** Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands. <https://www.cosmos.esa.int/web/gaia/dr3>

**Inputs.**

- **Horizons request:**
  - **command:** 433
  - **center:** 500@399 (geocentric)
  - **start:** 2014-10-01
  - **stop:** 2017-05-10
  - **step:** 1d
  - **quantities:** 1,20

**Result.**

- **n_records:** 953
- **n_used:** 953
- **jd_min:** 2.45693e+06
- **jd_max:** 2.45788e+06
- **utc_start:** 2014-10-01
- **utc_end:** 2017-05-10
- **delta_au_min:** 0.725003
- **delta_au_max:** 2.36186
- **columns:**
  - Date__(UT)__HR:MN
  - col1
  - col2
  - R.A._(ICRF)
  - DEC__(ICRF)
  - delta
  - deldot
  - col7
- **first_record:**
  - **Date__(UT)__HR:MN:** 2014-Oct-01 00:00
  - **col1:** 
  - **col2:** 
  - **R.A._(ICRF):** 18 30 18.80
  - **DEC__(ICRF):** -21 38 38.8
  - **delta:** 1.47699385688220
  - **deldot:** 18.1631657
  - **col7:** 
- **last_record:**
  - **Date__(UT)__HR:MN:** 2017-May-10 00:00
  - **col1:** 
  - **col2:** 
  - **R.A._(ICRF):** 06 16 18.27
  - **DEC__(ICRF):** +22 18 47.3
  - **delta:** 1.60940915160911
  - **deldot:** 2.7548278
  - **col7:** 

**Interpretation.** The ephemeris contains 953 daily records covering JD(UTC) 2456931.500-2457883.500 (2014-10-01 to 2017-05-10), which brackets all 128 Gaia epochs (2456949.847-2457875.467). Eros was 0.725-2.362 au from Earth during this interval. The first record is RA = 18 30 18.80 h, Dec = -21 38 38.8 deg at 2014-Oct-01 00:00 UT.

**Caveats & limitations.**

- Horizons observer tables are geocentric here; the prediction must be shifted to Gaia's L2 position before comparing with Gaia RA/Dec.
- Quantity 1 is astrometric RA/Dec (light-time and aberration corrected, no gravitational deflection), matching the Gaia SSO convention of aberration but no Solar System light deflection only to first order.
- The Horizons orbit incorporates Gaia astrometry, so residuals measure consistency with the orbit solution, not a fully independent test.
- The grid bounds are checked before interpolation: extrapolating the cubic spline beyond the grid would produce spurious tens-of-thousands-of-arcsec residuals.

**Evidence & links.**

- [EV-GAIA-0022](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-10-01%27&STOP_TIME=%272017-05-10%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27)
- <https://ssd.jpl.nasa.gov/horizons/>
## 9. Predict Gaia-visible positions for Eros and compute observed-minus-computed residuals

*Step key:* `sso_residuals` · *UTC:* 2026-12-21T10:09:01Z

**Why (for astronomers).** This is the quantitative test of the Solar System half of the pipeline. If the epoch conversion, the Horizons parsing, the Gaia parallax shift and the light-time treatment are right, the Gaia observed positions should agree with the Horizons prediction at the sub-arcsecond level. Large or drifting residuals would reveal a units, time or frame error, or a mis-identification.

**How.** pipeline.predict_gaia_positions: (1) cubic-spline interpolation of the geocentric Horizons RA, Dec and delta at each JD(UTC); (2) light-time refinement, evaluating the geocentric ephemeris at t + (r_gaia . u)/c, the difference in emission time between geocentre and Gaia; (3) parallax shift u' = normalize(u - r_gaia/delta) using the observed x/y/z_gaia_geocentric. pipeline.compute_residuals then forms dRA*cos(Dec), dDec and the angular separation in arcsec. The calculation is repeated without the light-time refinement for comparison.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Gaia astrometry of Solar System objects.** Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

**Inputs.**

- **n_observations:** 128
- **ephemeris_grid_points:** 953

**Result.**

- **n:** 128
- **median_sep_arcsec:** 0.183577
- **rms_sep_arcsec:** 0.348719
- **mean_sep_arcsec:** 0.257434
- **max_sep_arcsec:** 1.36079
- **p95_sep_arcsec:** 0.66727
- **mean_dra_cosdec_arcsec:** -0.147979
- **std_dra_cosdec_arcsec:** 0.245518
- **rms_dra_cosdec_arcsec:** 0.286665
- **median_abs_dra_cosdec_arcsec:** 0.0996342
- **mean_ddec_arcsec:** -0.0736876
- **std_ddec_arcsec:** 0.184387
- **rms_ddec_arcsec:** 0.198566
- **median_abs_ddec_arcsec:** 0.0803587
- **stats_without_light_time_refinement:**
  - **n:** 128
  - **median_sep_arcsec:** 0.226361
  - **rms_sep_arcsec:** 0.389993
  - **mean_sep_arcsec:** 0.286662
  - **max_sep_arcsec:** 1.43285
  - **p95_sep_arcsec:** 0.712811
  - **mean_dra_cosdec_arcsec:** -0.185603
  - **std_dra_cosdec_arcsec:** 0.276111
  - **rms_dra_cosdec_arcsec:** 0.332695
  - **median_abs_dra_cosdec_arcsec:** 0.099021
  - **mean_ddec_arcsec:** -0.0799691
  - **std_ddec_arcsec:** 0.18712
  - **rms_ddec_arcsec:** 0.203492
  - **median_abs_ddec_arcsec:** 0.0873641
- **parallax_shift_arcsec_median:** 1413.85
- **parallax_shift_arcsec_max:** 2092.68
- **light_time_correction_seconds_min:** -4.37546
- **light_time_correction_seconds_max:** 2.80077
- **light_time_correction_seconds_median:** -1.1493

**Interpretation.** Across 128 Gaia observations of (433) Eros the Gaia-minus-Horizons angular separation has median 0.184 arcsec, RMS 0.349 arcsec, mean 0.257 arcsec and maximum 1.361 arcsec. The median component offsets are dRA*cos(Dec) = -0.148 arcsec and dDec = -0.074 arcsec (scatter 0.246 and 0.184 arcsec). All residuals are below 1.5 arcsec. Neglecting the Gaia parallax shift would give a median error of ~1414 arcsec (L2 vs geocentre), and the light-time refinement changes the median separation from 0.226 to 0.184 arcsec. The residuals are sub-arcsecond, confirming the cross-identification, the epoch conversion (JD_UTC = epoch_utc + 2455197.5), the RA hours-to-degrees conversion and the parallax correction.

**Caveats & limitations.**

- The Horizons ephemeris is geocentric plus a first-order parallax and light-time correction; it is not a full Gaia-centred N-body ephemeris, so a ~0.1-0.2 arcsec systematic offset/floor from geocentre light-time and aberration differences is expected and is what we see.
- No relativistic light deflection, Gaia velocity aberration difference or Gaia orbit refinement is modelled.
- The Horizons orbit for Eros is fitted using Gaia data, so agreement is a consistency check, not an independent orbit determination.
- The formal Gaia random errors (~0.1-0.6 arcsec here) and systematic errors (~1-2 mas) are far smaller than the ~0.2 arcsec scatter, so the scatter measures the approximation floor of this method rather than Gaia's astrometric precision.
- No outlier rejection was applied; all 128 observations enter the statistics.

**Evidence & links.**

- [EV-GAIA-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+number_mp%2C+denomination%2C+epoch%2C+epoch_utc%2C+ra%2C+dec%2C+ra_error_random%2C+dec_error_random%2C+ra_error_systematic%2C+dec_error_systematic%2C+ra_dec_correlation_random%2C+g_mag%2C+x_gaia_geocentric%2C+y_gaia_geocentric%2C+z_gaia_geocentric+FROM+gaiadr3.sso_observation+WHERE+number_mp%3D433)
- [EV-GAIA-0022](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-10-01%27&STOP_TIME=%272017-05-10%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27)
- <https://ssd.jpl.nasa.gov/horizons/>
## 10. Plot Gaia-minus-Horizons residuals of (433) Eros versus time

*Step key:* `plot_sso_residuals` · *UTC:* 2026-12-21T10:09:02Z

**Why (for astronomers).** A time series of the residuals shows at a glance whether the agreement is uniform over the 2.6-year baseline or whether there is a drift, a jump, or a subset of discrepant observations that the summary statistics would hide.

**How.** pipeline.make_sso_residuals_plot: top panel dRA*cos(Dec) and dDec vs Julian year; bottom panel total angular separation with median and RMS lines.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Gaia astrometry of Solar System objects.** Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands. <https://www.cosmos.esa.int/web/gaia/dr3>

**Outputs.**

- **plot:** artifacts/gaia_sso_residuals.png

**Result.**

- **n_points:** 128
- **median_sep_arcsec:** 0.183577
- **rms_sep_arcsec:** 0.348719
- **max_sep_arcsec:** 1.36079

**Interpretation.** The residuals are flat across the 926-day baseline with no large outliers: the worst observation is 1.361 arcsec and the median is 0.184 arcsec. The small mean offsets in dRA*cos(Dec) and dDec are consistent with the simplified geocentric-to-Gaia prediction rather than with a time-dependent drift.

**Caveats & limitations.**

- Points are individual CCD detections, so clusters of points at nearly the same epoch are not independent measurements.
- The plot uses the UTC-based JD; the TCB/UTC difference (~seconds) is negligible at the ~0.2 arcsec level shown here.

**Evidence & links.**

- [EV-GAIA-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+number_mp%2C+denomination%2C+epoch%2C+epoch_utc%2C+ra%2C+dec%2C+ra_error_random%2C+dec_error_random%2C+ra_error_systematic%2C+dec_error_systematic%2C+ra_dec_correlation_random%2C+g_mag%2C+x_gaia_geocentric%2C+y_gaia_geocentric%2C+z_gaia_geocentric+FROM+gaiadr3.sso_observation+WHERE+number_mp%3D433)
- [EV-GAIA-0022](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-10-01%27&STOP_TIME=%272017-05-10%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27)
## 11. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T10:09:02Z

**Why (for astronomers).** A screening result is only useful if an astronomer can audit how every number was derived. The report embeds the full evidence register (exact query URLs, retrieval times, raw response copies and SHA-256 hashes) next to the two findings tables and plots, and results.json holds every numeric output for downstream use.

**How.** ReportBuilder writes report.md, report.json and a copy at reports/gaia_astrometry.md; results.json contains the host sample, per-host Gaia/NSS/Hipparcos results, NSS summaries, SSO overview, residual statistics and per-observation residuals.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **report_json:** report.json
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **host_plot:** artifacts/gaia_host_indicators.png
- **sso_plot:** artifacts/gaia_sso_residuals.png

**Result.**

- **n_hosts_matched:** 16
- **n_ruwe_flagged:** 7
- **n_nss_hosts:** 3
- **sso_n_observations:** 128
- **sso_median_residual_arcsec:** 0.183577
- **sso_rms_residual_arcsec:** 0.348719
- **evidence_count:** 22

**Interpretation.** The report records both findings with their tables and figures: 16 hosts matched, 7 with RUWE > 1.4, 3 with NSS solutions, and 128 Eros observations with median/RMS residuals of 0.184/0.349 arcsec. Every external query is an evidence item with a raw response copy.

**Caveats & limitations.**

- The report is a screening and validation product on known objects; it does not claim new planets or companions.
- Cached responses are reused on re-runs; the evidence register keeps the original retrieval timestamp and the cache status.

**Evidence & links.**

- [EV-GAIA-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_rade%2C+pl_bmasse%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+sy_pmra%2C+sy_pmdec%2C+sy_plx%2C+sy_dist+from+pscomppars+where+hostname+in+%28%2751+Peg%27%2C%27ups+And%27%2C%27tau+Boo%27%2C%2755+Cnc%27%2C%27HD+209458%27%2C%27HD+189733%27%2C%27gam+Cep%27%2C%27iot+Dra%27%2C%27HD+39091%27%2C%27HD+80606%27%2C%27HD+206893%27%2C%27bet+Pic%27%2C%27HR+8799%27%2C%27HD+142%27%2C%27HD+81040%27%2C%27HD+162020%27%29+order+by+hostname%2C+pl_orbper&format=json)
- [EV-GAIA-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+344.3675399%2C+20.7690958%2C+0.0012%29%29)
- [EV-GAIA-0003](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+133.1468373%2C+28.3298154%2C+0.0012%29%29)
- [EV-GAIA-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+1.5836771%2C+-49.0753625%2C+0.0012%29%29)
- [EV-GAIA-0005](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+267.6599252%2C+-40.3184646%2C+0.0012%29%29)
- [EV-GAIA-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+300.1821223%2C+22.7097759%2C+0.0012%29%29)
- [EV-GAIA-0007](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+326.3416874%2C+-12.7833522%2C+0.0012%29%29)
- [EV-GAIA-0008](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+330.7950219%2C+18.8842419%2C+0.0012%29%29)
- [EV-GAIA-0009](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.0012%29%29)
- [EV-GAIA-0010](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.6569501%2C+50.6037764%2C+0.0012%29%29)
- [EV-GAIA-0011](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+140.9455027%2C+20.3646078%2C+0.0012%29%29)
- [EV-GAIA-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.8701486%2C+21.1340376%2C+0.0012%29%29)
- [EV-GAIA-0013](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+86.8212337%2C+-51.066148%2C+0.0012%29%29)
- [EV-GAIA-0014](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.8358233%2C+77.6331009%2C+0.0012%29%29)
- [EV-GAIA-0015](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+231.2323227%2C+58.9661403%2C+0.0012%29%29)
- [EV-GAIA-0016](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+206.8134593%2C+17.4571647%2C+0.0012%29%29)
- [EV-GAIA-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity%2C+radial_velocity_error%2C+parallax_over_error%2C+astrometric_params_solved+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+24.1983534%2C+41.4038147%2C+0.0012%29%29)
- [EV-GAIA-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+period_error%2C+eccentricity%2C+eccentricity_error%2C+semi_amplitude_primary%2C+mass_ratio%2C+significance%2C+flags%2C+goodness_of_fit%2C+efficiency%2C+inclination%2C+arg_periastron%2C+astrometric_n_obs_al%2C+astrometric_n_good_obs_al%2C+rv_n_obs_primary+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- [EV-GAIA-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+significance%2C+flags%2C+goodness_of_fit%2C+accel_ra%2C+accel_ra_error%2C+accel_dec%2C+accel_dec_error%2C+astrometric_n_obs_al%2C+astrometric_n_good_obs_al+FROM+gaiadr3.nss_acceleration_astro+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- [EV-GAIA-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+source_id+IN+%282835207319109249920%2C704967037090946688%2C4976894960284258048%2C5957920668132624256%2C1827242816201846144%2C6843672087120107264%2C1779546757669063552%2C4623036865373793408%2C1019003226022657920%2C637329067477530368%2C2832463659640297472%2C4792774797545800832%2C2281778105594488192%2C1614731957531452544%2C1244571953471006720%2C348020482735930112%29)
- [EV-GAIA-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+number_mp%2C+denomination%2C+epoch%2C+epoch_utc%2C+ra%2C+dec%2C+ra_error_random%2C+dec_error_random%2C+ra_error_systematic%2C+dec_error_systematic%2C+ra_dec_correlation_random%2C+g_mag%2C+x_gaia_geocentric%2C+y_gaia_geocentric%2C+z_gaia_geocentric+FROM+gaiadr3.sso_observation+WHERE+number_mp%3D433)
- [EV-GAIA-0022](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-10-01%27&STOP_TIME=%272017-05-10%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T10:09:02Z · Steps: 11

### Summary

Matched 16/16 hosts in Gaia DR3; RUWE > 1.4 for 7 (HD 162020, HD 81040, HR 8799, bet Pic, gam Cep, iot Dra, ups And); NSS solutions for 3 (HD 142, HD 162020, HD 81040); (433) Eros: 128 Gaia observations, median residual 0.184 arcsec, RMS 0.349 arcsec, max 1.361 arcsec.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **host indicators plot:** `artifacts/gaia_host_indicators.png`
- **SSO residuals plot:** `artifacts/gaia_sso_residuals.png`

### Suggested next steps

- Add a Hipparcos-Gaia proper-motion-anomaly analysis for the linked hosts (using the HIP numbers reported here) to probe long-period companions beyond RUWE.
- Extend the host sample to a statistical set of bright RV hosts and compare RUWE/NSS detection rates against companion mass and separation.
- For SSO residuals, use a Gaia-centred ephemeris (or Horizons observer at Gaia) and TCB epochs to reach the mas-level formal precision.
- Cross-check the NSS solutions against the literature orbits for HD 81040, HD 162020 and HD 142.
