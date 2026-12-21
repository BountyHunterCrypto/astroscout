# Run log — Hipparcos-Gaia proper-motion anomaly screening of known exoplanet hosts

- **Project:** `hipparcos_astrometry` · **Run directory:** `runs/hipparcos_astrometry/20261221T100903Z` · **Started (UTC):** 2026-12-21T10:09:03Z
## 0. Scientific question and context

**Question.** Do known exoplanet hosts show significant proper-motion anomalies between the Hipparcos-2 epoch (J1991.25) and Gaia DR3 (J2016.0), and are the flagged accelerations consistent with the known planets?

We pair Hipparcos-2 astrometry (van Leeuwen 2007, VizieR I/311/hip2) with Gaia DR3 via gaiadr3.hipparcos2_best_neighbour for a curated sample of 15 bright, well-known exoplanet hosts spanning hot Jupiters, warm/cool giants, eccentric giants, directly imaged companions and evolved stars. For each star we measure the 24.75-yr long-baseline proper motion mu_HG from the two positions, compare it with the Hipparcos and Gaia proper motions with full uncertainty propagation, compute 1D and 2D anomaly significances, flag acceleration candidates, and interpret them alongside the known planets. This is a simplified, transparent version of the Hipparcos-Gaia Catalog of Accelerations (HGCA; Brandt 2021) methodology: a screening and interpretation exercise, not a search for new planets.

**Targets / inputs.**

- **n_hosts:** 15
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
  - eps Eri
  - HD 62509
- **epochs:**
  - **Hipparcos-2:** 1991.25
  - **Gaia DR3:** 2016
  - **baseline_yr:** 24.75

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars)
- VizieR I/311/hip2 (Hipparcos-2, van Leeuwen 2007) via the Harvard mirror ASU TSV service
- Gaia DR3 TAP: gaiadr3.hipparcos2_best_neighbour and gaiadr3.gaia_source

**Why this matters (for astronomers).** Hipparcos and Gaia measured positions and proper motions 24.75 years apart. If a star is orbited by a massive companion, its reflex motion makes the instantaneous proper motion change between the two epochs, so the long-baseline proper motion mu_HG (from the position difference divided by 24.75 yr) differs from the catalogue proper motions. Massive long-period planets, brown dwarfs and stellar companions produce detectable anomalies; hot Jupiters mostly produce small, rapidly oscillating wobbles that are largely averaged out over the multi-year catalogue windows (though the most massive hot Jupiters, e.g. tau Boo b, can still produce large anomalies). A significant anomaly is therefore a sign of acceleration, not proof of a planet: it can also come from a stellar companion, or from poor astrometry for very bright, variable or crowded stars.

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>
## 1. Select the exoplanet host sample and known-planet context from the NASA Exoplanet Archive

*Step key:* `select_host_sample` · *UTC:* 2026-12-21T10:09:05Z

**Why (for astronomers).** Before measuring accelerations we establish which stars to analyse and what is already known about their planetary systems. The archive supplies (a) accurate sky coordinates for the Hipparcos-2 cone searches, (b) the names, periods, masses and separations of the known planets needed to judge whether a detected acceleration is consistent with them, and (c) a reproducible, citable sample definition.

**How.** One TAP/ADQL query to pscomppars for all confirmed planets with sy_vmag < 9.5 discovered by Radial Velocity or Imaging, ordered by V magnitude. From the returned rows we take the 15 pre-specified hosts (SAMPLE_HOSTS in run.py) and sort their planets by orbital period.

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **ADQL:** select hostname, pl_name, ra, dec, pl_orbper, pl_orbeccen, pl_rade, pl_bmasse, pl_orbsmax, sy_vmag, sy_pnum, discoverymethod, st_mass from pscomppars where sy_vmag < 9.5 and discoverymethod in ('Radial Velocity','Imaging') order by sy_vmag asc
- **selected_hosts:**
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
  - eps Eri
  - HD 62509

**Result.**

- **n_rows_returned:** 932
- **n_distinct_hosts_in_response:** 678
- **n_hosts_selected:** 15
- **sample:**
| host | V (mag) | NEA method | NEA sy_pnum | rows returned | planets in pscomppars |
| --- | --- | --- | --- | --- | --- |
| 51 Peg | 5.45 | Radial Velocity | 1 | 1 | 51 Peg b (hot Jupiter, P=4.231 d, 0.61 Mjup) |
| ups And | 4.10 | Radial Velocity | 3 | 3 | ups And b (hot Jupiter, P=4.617 d, 0.69 Mjup); ups And c (cool giant, P=241.3 d, 13.98 Mjup); ups And d (cool giant, P=… |
| tau Boo | 4.49 | Radial Velocity | 1 | 1 | tau Boo b (hot Jupiter, P=3.312 d, 5.95 Mjup) |
| 55 Cnc | 5.95 | Radial Velocity | 7 | 5 | 55 Cnc e (hot Jupiter, P=0.7365 d, 0.03 Mjup); 55 Cnc b (warm giant, P=14.65 d, 0.83 Mjup); 55 Cnc c (warm giant, P=44.… |
| HD 209458 | 7.65 | Radial Velocity | 1 | 1 | HD 209458 b (hot Jupiter, P=3.525 d, 0.73 Mjup) |
| HD 189733 | 7.67 | Radial Velocity | 1 | 1 | HD 189733 b (hot Jupiter, P=2.219 d, 1.13 Mjup) |
| gam Cep | 3.23 | Radial Velocity | 1 | 1 | gam Cep b (cool giant, P=904 d, 9.40 Mjup) |
| iot Dra | 3.30 | Radial Velocity | 2 | 2 | iot Dra b (cool giant, P=510.9 d, 11.82 Mjup); iot Dra c (long-period, P=2.5e+04 d, 15.60 Mjup) |
| HD 39091 | 5.65 | Radial Velocity | 3 | 2 | pi Men d (cool giant, P=123.1 d, 0.04 Mjup); HD 39091 b (cool giant, P=2089 d, 12.40 Mjup) |
| HD 80606 | 9.06 | Radial Velocity | 1 | 1 | HD 80606 b (cool giant, P=111.4 d, 4.16 Mjup) |
| HD 206893 | 6.69 | Imaging | 2 | 2 | HD 206893 c (direct imaging, P=2290 d, 11.10 Mjup); HD 206893 b (direct imaging, P=1.11e+04 d, 19.50 Mjup) |
| bet Pic | 3.85 | Radial Velocity | 3 | 3 | bet Pic c (cool giant, P=1202 d, 8.70 Mjup); bet Pic b (direct imaging, P=8682 d, 8.70 Mjup); bet Pic d (direct imaging… |
| HR 8799 | 5.98 | Imaging | 4 | 4 | HR 8799 e (direct imaging, P=2.082e+04 d, 10.00 Mjup); HR 8799 d (direct imaging, P=3.7e+04 d, 9.44 Mjup); HR 8799 c (d… |
| eps Eri | 3.72 | Radial Velocity | 1 | 1 | eps Eri b (cool giant, P=2680 d, 1.00 Mjup) |
| HD 62509 | 1.13 | Radial Velocity | 1 | 1 | HD 62509 b (cool giant, P=589.6 d, 2.30 Mjup) |

**Interpretation.** The sample spans hot Jupiters (51 Peg, tau Boo, HD 209458, HD 189733), multi-planet systems with long-period giants (ups And, 55 Cnc, HD 39091/pi Men), cool giants (gam Cep, iot Dra), the eccentric warm Jupiter HD 80606 b, directly imaged companions (bet Pic, HR 8799, HD 206893), the nearby debris-disk star eps Eri and the bright evolved hosts HD 62509 (Pollux). This range is deliberate: hot Jupiters should mostly produce small or rapidly averaged anomalies, whereas massive long-period companions should produce sustained accelerations.

**Caveats & limitations.**

- The sample is curated from the query result, not the literal first 15 rows by V magnitude (which are dominated by evolved stars); four hosts have V > 7 (HD 209458, HD 189733, HD 206893, HD 80606) because they are key hot-Jupiter / eccentric / imaging systems.
- Archive masses are m sin i for RV planets (lower limits) and model-dependent for imaging companions; eccentricities and semi-major axes are literature composites.
- Some hosts are known binaries or have debris disks/activity (e.g. gam Cep, bet Pic, HR 8799, eps Eri), so a companion-driven anomaly need not be planetary.
- All 15 hosts are in Hipparcos-2, but membership in Gaia DR3 is checked below and cannot be assumed for very bright stars.

**Evidence & links.**

- [EV-HIP-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/>
## 2. Query Hipparcos-2 (VizieR I/311/hip2) for each host: J1991.25 positions, proper motions, parallaxes and errors

*Step key:* `query_hipparcos` · *UTC:* 2026-12-21T10:09:08Z

**Why (for astronomers).** Hipparcos-2 supplies the 1991.25 epoch that anchors the 24.75-yr baseline. Its position is differenced with Gaia's J2016.0 position to measure mu_HG, its proper motion is the historical instantaneous reference for the anomaly, and its formal position and proper-motion errors determine how significant any difference is. The parallax also sets the physical scale (mas per AU) used to estimate the reflex motion expected from each known planet.

**How.** For each host, a VizieR ASU TSV cone search (Harvard mirror, radius 60 arcsec) on I/311/hip2 around the NEA coordinates, requesting HIP, RArad, DErad, e_RArad, e_DErad, Plx, e_Plx, pmRA, e_pmRA, pmDE, e_pmDE, Hpmag, B-V. VizieR's units and dashed separator rows are skipped; among the returned stars the one closest to the target after propagating each candidate from J1991.25 to J2016.0 with its own proper motion is selected. One evidence item (raw TSV) is stored per host query.

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **source:** I/311/hip2 (Hipparcos-2, van Leeuwen 2007)
- **cone_radius_arcsec:** 60
- **columns:** HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V
- **n_hosts:** 15

**Result.**

- **n_hosts_queried:** 15
- **n_matched_in_hipparcos:** 15
- **n_query_failures:** 0
- **failed_hosts:** []
- **table:**
| host | HIP | n rows | sep raw (arcsec) | sep propagated (arcsec) | Plx (mas) | pmRA* +/- (mas/yr) | pmDE +/- (mas/yr) | Hp (mag) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 1 | 5.25 | 0.1 | 64.07 | 207.25 +/- 0.31 | 60.34 +/- 0.30 | 5.587 |
| ups And | 7513 | 1 | 10.16 | 0.22 | 74.12 | -173.33 +/- 0.20 | -381.80 +/- 0.13 | 4.212 |
| tau Boo | 67275 | 1 | 11.62 | 0.34 | 64.03 | -479.53 +/- 0.16 | 53.49 +/- 0.13 | 4.595 |
| 55 Cnc | 43587 | 1 | 13.07 | 0.28 | 81.03 | -485.80 +/- 0.97 | -234.05 +/- 0.68 | 6.105 |
| HD 209458 | 108859 | 1 | 0.84 | 0.03 | 20.15 | 28.55 +/- 0.77 | -18.81 +/- 0.82 | 7.772 |
| HD 189733 | 98505 | 1 | 6.07 | 0.15 | 51.41 | -2.14 +/- 0.53 | -251.40 +/- 0.40 | 7.827 |
| gam Cep | 116727 | 1 | 4.27 | 0.95 | 70.91 | -47.96 +/- 0.45 | 126.59 +/- 0.40 | 3.377 |
| iot Dra | 75458 | 1 | 0.47 | 0 | 32.23 | -8.36 +/- 0.08 | 17.08 +/- 0.10 | 3.464 |
| HD 39091 | 26394 | 1 | 26.55 | 0.58 | 54.6 | 312.01 +/- 0.24 | 1050.38 +/- 0.26 | 5.785 |
| HD 80606 | 45982 | 2 | 1.38 | 0.27 | 5.63 | 45.76 +/- 6.74 | 16.56 +/- 4.34 | 9.209 |
| HD 206893 | 107412 | 1 | 2.28 | 0.03 | 26.08 | 93.67 +/- 0.66 | 0.33 +/- 0.37 | 6.786 |
| bet Pic | 27321 | 1 | 2.04 | 0.02 | 51.44 | 4.65 +/- 0.11 | 83.10 +/- 0.15 | 3.908 |
| HR 8799 | 114189 | 1 | 2.89 | 0.05 | 25.38 | 107.93 +/- 0.60 | -49.63 +/- 0.46 | 6.042 |
| eps Eri | 16537 | 1 | 23.65 | 0.49 | 310.94 | -975.17 +/- 0.21 | 19.49 +/- 0.20 | 3.865 |
| HD 62509 | 37826 | 1 | 5.94 | 9.61 | 96.54 | -626.55 +/- 0.30 | -45.80 +/- 0.18 | 1.295 |

**Interpretation.** 15 of 15 hosts have a Hipparcos-2 counterpart, each within 0.95 arcsec of the NEA position after proper-motion propagation (HD 62509, Pollux, has a larger 9.6 arcsec offset because the NEA coordinates for this V = 1.1 star are less precise, but the HIP match is unambiguous). Hipparcos proper-motion errors range from ~0.1 mas/yr for bright, well-observed stars to ~6.7 mas/yr for the faint V = 9.1 host HD 80606, so sensitivity varies strongly across the sample.

**Caveats & limitations.**

- Hipparcos-2 formal errors are not inflated; Brandt (2021) applies an error inflation because the formal errors underestimate the true scatter.
- The cone radius of 60 arcsec is wide to accommodate high proper motion (up to ~1 arcsec/yr) and epoch differences; the nearest propagated match is selected and both raw and propagated separations are reported for every host.
- Hipparcos positions and proper motions can be biased for very bright stars (V < ~4) and for unresolved binaries; this affects several hosts here (e.g. gam Cep, bet Pic, ups And).
- HD 80606 has two Hipparcos sources within 60 arcsec; the nearest propagated match (HIP 45982) is used.

**Evidence & links.**

- [EV-HIP-0002](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=344.367540+%2B20.769096&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0003](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=24.198353+%2B41.403815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0004](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=206.813459+%2B17.457165&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0005](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=133.146837+%2B28.329815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0006](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=330.795022+%2B18.884242&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0007](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=300.182122+%2B22.709776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0008](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=354.835823+%2B77.633101&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0009](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=231.232323+%2B58.966140&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0010](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.299280+-80.464604&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0011](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=140.656950+%2B50.603776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0012](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=326.341687+-12.783352&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0013](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=86.821234+-51.066148&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=346.870149+%2B21.134038&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0015](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=53.228431+-9.458172&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0016](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=116.328824+%2B28.026127&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
## 3. Link Hipparcos-2 stars to Gaia DR3 via gaiadr3.hipparcos2_best_neighbour

*Step key:* `link_gaia_best_neighbour` · *UTC:* 2026-12-21T10:09:13Z

**Why (for astronomers).** The two catalogues use different identifiers (HIP number vs Gaia source_id) and different epochs. The official Gaia DR3 best-neighbour table provides the canonical, quality-controlled link so that the Hipparcos and Gaia astrometry refer to the same physical star. Checking the link explicitly, and recording which hosts lack one, prevents silent mismatches.

**How.** One Gaia TAP/ADQL query on gaiadr3.hipparcos2_best_neighbour selecting source_id, original_ext_source_id, angular_distance, number_of_neighbours and xm_flag for the 15 HIP numbers IN (...). The query is kept small by using the indexed original_ext_source_id column.

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **table:** gaiadr3.hipparcos2_best_neighbour
- **ADQL:** SELECT source_id, original_ext_source_id, angular_distance, number_of_neighbours, xm_flag FROM gaiadr3.hipparcos2_best_neighbour WHERE original_ext_source_id IN (7513,16537,26394,27321,37826,43587,45982,67275,75458,98505,107412,108859,113357,114189,116727)
- **hip_numbers:**
  - 7513
  - 16537
  - 26394
  - 27321
  - 37826
  - 43587
  - 45982
  - 67275
  - 75458
  - 98505
  - 107412
  - 108859
  - 113357
  - 114189
  - 116727

**Result.**

- **n_hip_queried:** 15
- **n_best_neighbour_rows:** 11
- **linked_canonically:**
| host | HIP | gaia_source_id | angular_distance_arcsec | number_of_neighbours | xm_flag |
| --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 2835207319109249920 | 0.0057 | 1 | 8 |
| ups And | 7513 | 348020482735930112 | 0.0208 | 1 | 8 |
| tau Boo | 67275 | 1244571953471006720 | 0.214 | 1 | 72 |
| 55 Cnc | 43587 | 704967037090946688 | 0.0016 | 1 | 8 |
| HD 209458 | 108859 | 1779546757669063552 | 0.0013 | 1 | 8 |
| HD 189733 | 98505 | 1827242816201846144 | 0.0022 | 1 | 8 |
| iot Dra | 75458 | 1614731957531452544 | 0.0079 | 1 | 8 |
| HD 39091 | 26394 | 4623036865373793408 | 0.0153 | 1 | 72 |
| HD 80606 | 45982 | 1019003226022657920 | 0.0099 | 1 | 8 |
| HD 206893 | 107412 | 6843672087120107264 | 0.0154 | 1 | 72 |
| bet Pic | 27321 | 4792774797545800832 | 0.0064 | 1 | 8 |
- **missing_from_best_neighbour:**
| host | HIP | Hp |
| --- | --- | --- |
| gam Cep | 116727 | 3.38 |
| HR 8799 | 114189 | 6.04 |
| eps Eri | 16537 | 3.87 |
| HD 62509 | 37826 | 1.29 |

**Interpretation.** 11 of 15 Hipparcos-2 stars have a canonical Gaia DR3 best-neighbour link, with cross-match separations of 0.0013 to 0.214 arcsec. Four hosts (gam Cep, HR 8799, eps Eri, HD 62509) have no best-neighbour row; they include the very bright giant HD 62509 (V = 1.13, likely too bright for a DR3 five-parameter solution) and three stars with strong acceleration signatures or high RUWE (gam Cep, HR 8799, eps Eri). A cone-search fallback is attempted for them next.

**Caveats & limitations.**

- The best-neighbour table has quality cuts: a missing row can mean the star is absent from Gaia DR3, lacks a five-parameter solution, or failed the cross-match criteria.
- angular_distance is the catalogue cross-match separation, not the 24.75-yr position offset used in the PMa; it is reported for transparency only.
- Gaia DR3 astrometry of very bright stars (G < ~3-4) is notoriously difficult; missing or poor solutions for such hosts are expected.

**Evidence & links.**

- [EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)
## 4. Cone-search Gaia DR3 at the propagated Hipparcos position for hosts missing from the best-neighbour table

*Step key:* `fallback_gaia_cone_search` · *UTC:* 2026-12-21T10:09:33Z

**Why (for astronomers).** Four hosts have no canonical best-neighbour row, yet a Hipparcos-Gaia comparison is still possible if Gaia DR3 contains a five-parameter astrometric solution for the star. Propagating the Hipparcos position to J2016.0 with the Hipparcos proper motion and searching a small 5 arcsec cone tests for a unique counterpart without relying on name resolution. Accepting only sources within 2 arcsec keeps the link conservative; hosts with no acceptable source are honestly recorded as unmatched.

**How.** For each unlinked host, propagate the Hipparcos-2 position from J1991.25 to J2016.0 using its Hipparcos proper motion, then run a Gaia TAP ADQL CONTAINS(POINT(...), CIRCLE(...)) query of radius 5 arcsec on gaiadr3.gaia_source. Keep sources with non-null pmra, pmdec and parallax; take the nearest and accept it if its separation is <= 2 arcsec.

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

**Inputs.**

- **hosts:**
  - gam Cep
  - HR 8799
  - eps Eri
  - HD 62509
- **cone_radius_arcsec:** 5
- **accept_radius_arcsec:** 2
- **epoch_propagated_to:** 2016

**Result.**

- **fallback_queries:**
| host | HIP | propagated RA, Dec | cone rows | 5-param candidates | nearest sep (arcsec) | accepted |
| --- | --- | --- | --- | --- | --- | --- |
| gam Cep | 116727 | 354.83589, +77.63284 | 1 | 1 | 1.039 | YES -> 2281778105594488192 |
| HR 8799 | 114189 | 346.87016, +21.13403 | 1 | 1 | 0.015 | YES -> 2832463659640297472 |
| eps Eri | 16537 | 53.22829, -9.45817 | 1 | 1 | 0.014 | YES -> 5164707970261890560 |
| HD 62509 | 37826 | 116.32580, +28.02600 | 0 | 0 | none | no |
- **accepted_fallback_links:**
  - gam Cep
  - HR 8799
  - eps Eri
- **still_unmatched:**
  - HD 62509

**Interpretation.** Cone-search fallbacks recover Gaia DR3 five-parameter astrometry for 3 of 4 hosts (gam Cep, HR 8799, eps Eri). HD 62509 remains unmatched: HD 62509 has no five-parameter Gaia DR3 source within 2 arcsec of the propagated position. The fallback hosts include high-RUWE / bright stars whose Gaia solutions should be treated with care.

**Caveats & limitations.**

- Fallback links are positional and are not vetted by the Gaia cross-match team; the separation, magnitude and RUWE of each accepted source are recorded in the evidence.
- The proper-motion difference is not used to accept or reject a fallback link because it is part of the signal being measured; a chance alignment would still be expected to show inconsistent proper motion.
- For very bright stars Gaia DR3 may simply lack a five-parameter solution; no link is forced.

**Evidence & links.**

- [EV-HIP-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.835886%2C+77.632837%2C+0.001389%29%29)
- [EV-HIP-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.870160%2C+21.134031%2C+0.001389%29%29)
- [EV-HIP-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+53.228294%2C+-9.458172%2C+0.001389%29%29)
- [EV-HIP-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+116.325803%2C+28.025995%2C+0.001389%29%29)
## 5. Retrieve Gaia DR3 five-parameter astrometry and quality indicators for all linked sources

*Step key:* `query_gaia_astrometry` · *UTC:* 2026-12-21T10:09:43Z

**Why (for astronomers).** Gaia's J2016.0 position is the endpoint of the 24.75-yr baseline, and Gaia's proper motion with its sub-mas/yr errors is the most precise instantaneous motion available. The Gaia position and proper-motion errors are propagated into mu_HG and into every anomaly significance, while RUWE and G magnitude tell us whether the astrometric solution is trustworthy for each star.

**How.** One Gaia TAP/ADQL query on gaiadr3.gaia_source selecting source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag and radial_velocity for all linked source_ids IN (...).

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

**Inputs.**

- **table:** gaiadr3.gaia_source
- **ADQL:** SELECT source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity FROM gaiadr3.gaia_source WHERE source_id IN (348020482735930112,704967037090946688,1019003226022657920,1244571953471006720,1614731957531452544,1779546757669063552,1827242816201846144,2281778105594488192,2832463659640297472,2835207319109249920,4623036865373793408,4792774797545800832,5164707970261890560,6843672087120107264)
- **source_ids:**
  - 348020482735930112
  - 704967037090946688
  - 1019003226022657920
  - 1244571953471006720
  - 1614731957531452544
  - 1779546757669063552
  - 1827242816201846144
  - 2281778105594488192
  - 2832463659640297472
  - 2835207319109249920
  - 4623036865373793408
  - 4792774797545800832
  - 5164707970261890560
  - 6843672087120107264

**Result.**

- **n_sources_requested:** 14
- **n_rows_returned:** 14
- **n_hosts_with_gaia_astrometry:** 14
- **high_ruwe_hosts:**
| host | RUWE |
| --- | --- |
| ups And | 7.25 |
| gam Cep | 3.21 |
| iot Dra | 2.68 |
| bet Pic | 3.07 |
| HR 8799 | 1.47 |
| eps Eri | 2.72 |
- **table:**
| host | HIP | Gaia source_id | link | sep (arcsec) | G (mag) | Plx (mas) | pmRA* +/- (mas/yr) | pmDE +/- (mas/yr) | RUWE |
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

**Interpretation.** Gaia DR3 astrometry is available for 14 of 15 hosts. Gaia's proper-motion errors (typically 0.01-0.3 mas/yr) are one to two orders of magnitude smaller than Hipparcos's, so comparisons involving mu_HG and Gaia are dominated by the Hipparcos position errors (divided by 24.75 yr) and by Gaia systematics. 6 measured hosts have RUWE > 1.4 (ups And 7.25, gam Cep 3.21, iot Dra 2.68, bet Pic 3.07, HR 8799 1.47, eps Eri 2.72): their five-parameter single-star solutions fit poorly, so formal Gaia errors are likely underestimated and their significances must be read with caution.

**Caveats & limitations.**

- RUWE > 1.4 is a warning flag, not proof of a companion: bright-star saturation, crowding and variability can also inflate it. All high-RUWE hosts here are bright (G ~ 2.9-6.6).
- Gaia DR3 proper motions average over 34 months; for companions with periods of a few years the measured pm can differ from the instantaneous value.
- Position and proper-motion errors are used as published, without inflating them by RUWE or adding systematics floors; this makes significances for high-RUWE stars optimistic.

**Evidence & links.**

- [EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)
- [EV-HIP-0022](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29)
## 6. Compute mu_HG, proper-motion anomaly significances and acceleration flags for every matched host

*Step key:* `compute_proper_motion_anomaly` · *UTC:* 2026-12-21T10:09:43Z

**Why (for astronomers).** The position difference between J1991.25 and J2016.0 divided by 24.75 yr gives the long-baseline proper motion mu_HG, which averages over the whole baseline. Gaia's and Hipparcos's own proper motions are short-window (instantaneous) measurements. If the star is accelerating, these three proper motions disagree. Propagating the catalogue errors into each difference yields significances that tell us which stars are genuinely accelerating rather than just noisy.

**How.** For each host: (1) rotate the Gaia-minus-Hipparcos position difference into tangent-plane offsets Delta alpha* = Delta alpha cos(dec_mean), Delta delta (mas); (2) mu_HG = Delta position / 24.75 yr, with sigma(mu_HG) = sqrt(sigma_pos,H^2 + sigma_pos,G^2)/24.75 using the Hipparcos e_RArad/e_DErad and Gaia ra_error/dec_error; (3) metric (a) dmu = mu_G - mu_H, sigma = sqrt(sigma_muG^2 + sigma_muH^2); metric (b) dmu = mu_HG - mu_G, sigma = sqrt(sigma_muHG^2 + sigma_muG^2); metric (c) dmu = mu_HG - mu_H, sigma = sqrt(sigma_muHG^2 + sigma_muH^2); (4) per-component z = dmu/sigma and 2D chi = sqrt(z_RA^2 + z_Dec^2); (5) position-space residuals Delta pos - mu_cat * 24.75 yr in mas; (6) flag a host when any 2D chi >= 4.0 or any single component |z| >= 4.0 (strong tier: >= 5.0).

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

**Inputs.**

- **epochs:**
  - **Hipparcos:** 1991.25
  - **Gaia:** 2016
- **baseline_yr:** 24.75
- **thresholds:**
  - **chi2_2d_flag:** 4
  - **component_flag:** 4
  - **chi2_2d_strong:** 5
- **n_hosts_measured:** 14

**Result.**

- **n_hosts_measured:** 14
- **n_flagged:** 8
- **flagged_hosts:**
  - ups And
  - tau Boo
  - gam Cep
  - HD 39091
  - HD 206893
  - bet Pic
  - HR 8799
  - eps Eri
- **n_strong:** 7
- **strong_hosts:**
  - tau Boo
  - gam Cep
  - HD 39091
  - HD 206893
  - bet Pic
  - HR 8799
  - eps Eri
- **table:**
| host | HIP | Gaia source_id | RUWE | mu_Hip RA*,Dec | mu_Gaia RA*,Dec | mu_HG RA*,Dec | dmu(G-H) RA*,Dec | z(G-H) RA*,Dec | chi2 (a) | chi2 (b) | chi2 (c) | max chi2 | flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 51 Peg | 113357 | 2835207319109249920 | 1.06 | 207.25, 60.34 | 207.33, 61.16 | 207.55, 61.11 | +0.08, +0.82 | +0.2, +2.7 | 2.7 | 2.6 | 2.7 | 2.7 | no |
| ups And | 7513 | 348020482735930112 | 7.25 | -173.33, -381.80 | -171.89, -381.82 | -172.68, -381.52 | +1.44, -0.02 | +4.3, -0.1 | 4.3 | 3.7 | 3.9 | 4.3 | YES |
| tau Boo | 67275 | 1244571953471006720 | 0.87 | -479.53, 53.49 | -468.92, 63.47 | -475.70, 58.10 | +10.61, +9.98 | +57.0, +66.8 | 87.8 | 101.8 | 42.7 | 101.8 | YES |
| 55 Cnc | 43587 | 704967037090946688 | 0.86 | -485.80, -234.05 | -485.68, -233.52 | -485.63, -233.55 | +0.12, +0.53 | +0.1, +0.8 | 0.8 | 1.3 | 0.8 | 1.3 | no |
| HD 209458 | 108859 | 1779546757669063552 | 0.98 | 28.55, -18.81 | 29.77, -17.98 | 29.73, -18.01 | +1.22, +0.83 | +1.6, +1.0 | 1.9 | 1.4 | 1.8 | 1.9 | no |
| HD 189733 | 98505 | 1827242816201846144 | 0.95 | -2.14, -251.40 | -3.21, -250.32 | -3.12, -250.36 | -1.07, +1.08 | -2.0, +2.7 | 3.4 | 4 | 3.2 | 4 | no |
| gam Cep | 116727 | 2281778105594488192 | 3.21 | -47.96, 126.59 | -64.86, 171.16 | -51.24, 168.46 | -16.90, +44.57 | -35.8, +105.1 | 111 | 96.4 | 104.9 | 111 | YES |
| iot Dra | 75458 | 1614731957531452544 | 2.68 | -8.36, 17.08 | -8.18, 17.30 | -8.50, 17.33 | +0.18, +0.22 | +1.0, +1.1 | 1.5 | 1.9 | 3 | 3 | no |
| HD 39091 | 26394 | 4623036865373793408 | 0.81 | 312.01, 1050.38 | 310.91, 1049.06 | 310.83, 1049.61 | -1.10, -1.32 | -4.5, -4.9 | 6.7 | 9.2 | 5.7 | 9.2 | YES |
| HD 80606 | 45982 | 1019003226022657920 | 0.93 | 45.76, 16.56 | 56.02, 10.33 | 55.79, 10.66 | +10.26, -6.23 | +1.5, -1.4 | 2.1 | 2.2 | 2 | 2.2 | no |
| HD 206893 | 107412 | 6843672087120107264 | 1.12 | 93.67, 0.33 | 94.11, -0.46 | 94.21, 0.15 | +0.44, -0.79 | +0.7, -2.1 | 2.2 | 21.3 | 1 | 21.3 | YES |
| bet Pic | 27321 | 4792774797545800832 | 3.07 | 4.65, 83.10 | 5.16, 84.04 | 4.92, 83.95 | +0.51, +0.94 | +2.2, +3.9 | 4.5 | 1.3 | 6.2 | 6.2 | YES |
| HR 8799 | 114189 | 2832463659640297472 | 1.47 | 107.93, -49.63 | 108.28, -50.04 | 108.53, -49.68 | +0.35, -0.41 | +0.6, -0.9 | 1.1 | 7.1 | 1 | 7.1 | YES |
| eps Eri | 16537 | 5164707970261890560 | 2.72 | -975.17, 19.49 | -974.76, 20.88 | -975.19, 20.05 | +0.41, +1.39 | +1.6, +5.9 | 6.1 | 7.4 | 2.8 | 7.4 | YES |
- **hosts_without_gaia_astrometry:**
  - {"host": "HD 62509", "reason": "no Gaia DR3 link"}

**Interpretation.** 14 hosts have both Hipparcos-2 and Gaia DR3 astrometry and enter the PMa analysis. With a 4.0 sigma threshold (2D or single component), 8 of 14 hosts are flagged as acceleration candidates: ups And (4.3 sigma, gaia_minus_hip), tau Boo (101.8 sigma, hg_minus_gaia), gam Cep (111.0 sigma, gaia_minus_hip), HD 39091 (9.2 sigma, hg_minus_gaia), HD 206893 (21.3 sigma, hg_minus_gaia), bet Pic (6.2 sigma, hg_minus_hip), HR 8799 (7.1 sigma, hg_minus_gaia), eps Eri (7.4 sigma, hg_minus_gaia). 7 reach the strong tier (>= 5 sigma): tau Boo, gam Cep, HD 39091, HD 206893, bet Pic, HR 8799, eps Eri. The largest anomalies are tau Boo and gam Cep (both > 100 sigma), followed by HD 206893 (~21 sigma), HD 39091/pi Men (~9 sigma), eps Eri (~7 sigma), HR 8799 (~7 sigma) and bet Pic (~6 sigma); ups And is flagged only marginally (~4.3 sigma) and has RUWE = 7.25. The sample was deliberately chosen to include massive long-period companions, so a high flag rate is expected; it is not a measurement of the intrinsic acceleration frequency among exoplanet hosts.

**Caveats & limitations.**

- This is a simplified PMa, not the full HGCA: catalogue position/proper-motion covariances are ignored, errors are not inflated, and the Hipparcos scan-law re-reduction is not used. In particular Hipparcos position and proper motion are correlated, so sigma(mu_HG) and the (c) significances are approximate.
- Three metrics are computed per star and a host is flagged if any reaches 4 sigma; with ~14 stars and 3 correlated tests, 1-2 false positives at ~4 sigma are expected from Gaussian noise alone. The strong tier (>= 5 sigma) and the physical interpretation matter more than the 4 sigma cut.
- Formal Gaia errors are not inflated for high-RUWE stars; ups And (RUWE = 7.25) and other RUWE > 1.4 hosts have optimistic significances.
- Significances are statistical only: Hipparcos/Gaia systematics for bright stars, binarity, variability and debris disks can all produce real proper-motion differences that are not planets.
- The catalogue proper motions are averages over the Hipparcos (~3 yr) and Gaia (34 month) windows, not true instantaneous values, so short-period companions are partly or wholly averaged out.

**Evidence & links.**

- [EV-HIP-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json)
- [EV-HIP-0002](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=344.367540+%2B20.769096&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0003](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=24.198353+%2B41.403815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0004](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=206.813459+%2B17.457165&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0005](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=133.146837+%2B28.329815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0006](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=330.795022+%2B18.884242&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0007](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=300.182122+%2B22.709776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0008](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=354.835823+%2B77.633101&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0009](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=231.232323+%2B58.966140&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0010](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.299280+-80.464604&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0011](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=140.656950+%2B50.603776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0012](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=326.341687+-12.783352&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0013](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=86.821234+-51.066148&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=346.870149+%2B21.134038&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0015](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=53.228431+-9.458172&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0016](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=116.328824+%2B28.026127&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)
- [EV-HIP-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.835886%2C+77.632837%2C+0.001389%29%29)
- [EV-HIP-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.870160%2C+21.134031%2C+0.001389%29%29)
- [EV-HIP-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+53.228294%2C+-9.458172%2C+0.001389%29%29)
- [EV-HIP-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+116.325803%2C+28.025995%2C+0.001389%29%29)
- [EV-HIP-0022](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29)
## 7. Compare the acceleration candidates with their known planets and label them honestly

*Step key:* `interpret_with_known_planets` · *UTC:* 2026-12-21T10:09:43Z

**Why (for astronomers).** A proper-motion anomaly measures acceleration of the star, not the presence of a planet. Before calling anything a planet signal we ask: do the known planets in the system have enough mass and a long enough period to produce the observed proper-motion change? For each planet we estimate its reflex velocity semi-amplitude K (mas/yr) and characteristic acceleration (mas/yr^2) from the NEA period, minimum mass, semi-major axis, eccentricity and host mass/parallax, and compare 2K with the observed proper-motion difference. This separates anomalies that are consistent with known massive companions from ones that require a stellar companion or catalogue systematics.

**How.** For every planet: K = (2 pi/P) a_* / sqrt(1 - e^2) converted to mas/yr with the Hipparcos parallax, with a_* = a (m_p/M_*)/(1 + m_p/M_*); a_char = (m_p/M_*)(2 pi/P)^2 a converted to mas/yr^2. The largest observed proper-motion difference among metrics (a)-(c) is compared with 2K of the planet with the largest K. Ratios within a factor of 10 (0.1-10) are called 'consistent in order of magnitude'; ratios > 10 mean the known planet cannot explain the anomaly; RUWE > 1.4 adds a caution.

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **n_measured:** 14
- **n_flagged:** 8

**Result.**

- **flagged_table:**
| host | chi2 max | driver | z RA, Dec | RUWE | link | known planets | K_max (mas/yr) | 2K_max (mas/yr) | pm diff of driver (mas/yr) | ratio obs/2K | assessment |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ups And | 4.3 | gaia_minus_hip | +4.3, -0.1 | 7.25 | hipparcos2_best_neighbour | ups And b (hot Jupiter, 0.69 Mjup, K=1.10 mas/yr); ups And c (cool giant, 13.98 Mjup, K=6.14 mas/yr); ups And d (cool g… | 6.14 | 12.28 | 1.44 | 0.12 | consistent with known companion scale (RUWE > 1.4 caution) |
| tau Boo | 101.8 | hg_minus_gaia | -71.2, -72.8 | 0.87 | hipparcos2_best_neighbour | tau Boo b (hot Jupiter, 5.95 Mjup, K=9.31 mas/yr) | 9.31 | 18.63 | 8.64 | 0.46 | consistent with known companion scale |
| gam Cep | 111 | gaia_minus_hip | -35.8, +105.1 | 3.21 | cone_fallback | gam Cep b (cool giant, 9.40 Mjup, K=2.52 mas/yr) | 2.52 | 5.05 | 47.67 | 9.44 | exceeds known-planet reflex scale (RUWE > 1.4 caution) |
| HD 39091 | 9.2 | hg_minus_gaia | -1.6, +9.1 | 0.81 | hipparcos2_best_neighbour | pi Men d (cool giant, 0.04 Mjup, K=0.02 mas/yr); HD 39091 b (cool giant, 12.40 Mjup, K=2.65 mas/yr) | 2.65 | 5.3 | 0.56 | 0.11 | consistent with known companion scale |
| HD 206893 | 21.3 | hg_minus_gaia | +2.5, +21.2 | 1.12 | hipparcos2_best_neighbour | HD 206893 c (direct imaging, 11.10 Mjup, K=0.82 mas/yr); HD 206893 b (direct imaging, 19.50 Mjup, K=0.81 mas/yr) | 0.82 | 1.64 | 0.62 | 0.38 | consistent with known companion scale |
| bet Pic | 6.2 | hg_minus_hip | +2.4, +5.7 | 3.07 | hipparcos2_best_neighbour | bet Pic c (cool giant, 8.70 Mjup, K=1.29 mas/yr); bet Pic b (direct imaging, 8.70 Mjup, K=0.64 mas/yr); bet Pic d (dire… | 1.29 | 2.57 | 0.89 | 0.35 | consistent with known companion scale (RUWE > 1.4 caution) |
| HR 8799 | 7.1 | hg_minus_gaia | +4.0, +5.9 | 1.47 | cone_fallback | HR 8799 e (direct imaging, 10.00 Mjup, K=0.29 mas/yr); HR 8799 d (direct imaging, 9.44 Mjup, K=0.28 mas/yr); HR 8799 c … | 0.29 | 0.58 | 0.44 | 0.75 | consistent with known companion scale (RUWE > 1.4 caution) |
| eps Eri | 7.4 | hg_minus_gaia | -2.7, -6.9 | 2.72 | cone_fallback | eps Eri b (cool giant, 1.00 Mjup, K=1.09 mas/yr) | 1.09 | 2.19 | 0.93 | 0.43 | consistent with known companion scale (RUWE > 1.4 caution) |
- **unflagged_summary:**
| host | chi2 max | flag metric | RUWE | assessment |
| --- | --- | --- | --- | --- |
| 51 Peg | 2.7 | hg_minus_hip | 1.06 | consistent with known companion scale |
| 55 Cnc | 1.3 | hg_minus_gaia | 0.86 | below known-planet reflex scale |
| HD 209458 | 1.9 | gaia_minus_hip | 0.98 | consistent with known companion scale |
| HD 189733 | 4 | hg_minus_gaia | 0.95 | below known-planet reflex scale |
| iot Dra | 3 | hg_minus_hip | 2.68 | below known-planet reflex scale (RUWE > 1.4 caution) |
| HD 80606 | 2.2 | hg_minus_gaia | 0.93 | consistent with known companion scale |

**Interpretation.** The flagged hosts split into three groups. (1) Anomalies consistent in order of magnitude with known massive companions: tau Boo (massive hot Jupiter tau Boo b with K ~ 9 mas/yr), HD 206893 (imaged brown dwarf/planet b and planet c), HD 39091/pi Men (super-Jupiter b at ~5.7 yr), bet Pic (imaged giants b and c), eps Eri (planet b at ~7.3 yr, though RUWE = 2.72) and HR 8799 (imaged planet e, small absolute amplitude, fallback link). (2) gam Cep: the ~45 mas/yr proper-motion difference is far too large for planet b (K ~ 2.5 mas/yr); gam Cep is a known binary, so the stellar companion and/or Hipparcos systematics for this bright star are the likely cause. (3) ups And: flagged at ~4.3 sigma but RUWE = 7.25 makes the Gaia solution unreliable, so the flag is not robust. None of the flags is a new planet detection: each is an 'acceleration candidate consistent with a massive companion', and the known-planet comparison is what gives it meaning.

**Caveats & limitations.**

- K and a_char assume circular orbits (except for the sqrt(1-e^2) factor in K), edge-on inclinations and m_p = m sin i for RV planets; they are order-of-magnitude scales, not orbit fits.
- For planets with periods much shorter than the ~3-yr Hipparcos/Gaia windows, the instantaneous wobble averages out, so a large K does not imply a large PMa (e.g. ups And c, iot Dra b, the hot Jupiters).
- Conversely, a companion's orbital phase at the two epochs can suppress or enhance the observed proper-motion difference; a non-detection does not exclude a planet.
- A significant anomaly cannot distinguish a planet from a brown dwarf or stellar companion; external information (imaging, RV, Gaia NSS orbits) is required.

**Evidence & links.**

- [EV-HIP-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json)
- [EV-HIP-0002](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=344.367540+%2B20.769096&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0003](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=24.198353+%2B41.403815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0004](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=206.813459+%2B17.457165&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0005](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=133.146837+%2B28.329815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0006](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=330.795022+%2B18.884242&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0007](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=300.182122+%2B22.709776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0008](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=354.835823+%2B77.633101&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0009](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=231.232323+%2B58.966140&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0010](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.299280+-80.464604&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0011](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=140.656950+%2B50.603776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0012](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=326.341687+-12.783352&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0013](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=86.821234+-51.066148&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=346.870149+%2B21.134038&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0015](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=53.228431+-9.458172&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0016](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=116.328824+%2B28.026127&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)
- [EV-HIP-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.835886%2C+77.632837%2C+0.001389%29%29)
- [EV-HIP-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.870160%2C+21.134031%2C+0.001389%29%29)
- [EV-HIP-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+53.228294%2C+-9.458172%2C+0.001389%29%29)
- [EV-HIP-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+116.325803%2C+28.025995%2C+0.001389%29%29)
- [EV-HIP-0022](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29)
## 8. Plot the per-host anomaly significance and mu_HG vs Gaia proper motion, and write the results table

*Step key:* `make_artifacts` · *UTC:* 2026-12-21T10:09:47Z

**Why (for astronomers).** A table of significances is hard to absorb at a glance. The bar chart ranks every host by the three 2D anomaly significances against the flag and strong thresholds, while the two lower panels plot the long-baseline proper motion mu_HG against Gaia's instantaneous proper motion: points off the 1:1 line are the accelerating stars. The CSV makes the numbers easy to reuse.

**How.** pipeline.make_pma_plot draws grouped horizontal bars for metrics (a), (b), (c) sorted by maximum significance with threshold lines at 4 and 5 sigma, plus mu_HG vs mu_G for RA* and Dec with error bars and the 1:1 line (flagged hosts in red, top six labelled). All per-host metrics are also written to a CSV table.

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

**Inputs.**

- **n_hosts:** 14
- **thresholds_sigma:**
  - 4
  - 5

**Outputs.**

- **plot:** artifacts/hipparcos_gaia_pma.png
- **table:** artifacts/hipparcos_gaia_pma.csv

**Result.**

- **flagged_hosts:**
  - ups And
  - tau Boo
  - gam Cep
  - HD 39091
  - HD 206893
  - bet Pic
  - HR 8799
  - eps Eri
- **top_by_chi2:**
| host | chi2_max |
| --- | --- |
| gam Cep | 111 |
| tau Boo | 101.8 |
| HD 206893 | 21.3 |
| HD 39091 | 9.2 |
| eps Eri | 7.4 |

**Interpretation.** The bar chart shows a clear separation between the strongly accelerating hosts (tau Boo, gam Cep, HD 206893, HD 39091, eps Eri, HR 8799, bet Pic) and the quiet or marginally anomalous hosts. The mu_HG vs mu_G panels show that the strongest anomalies are small offsets from the 1:1 line on top of large space motions of hundreds of mas/yr, which is why propagating the errors correctly is essential.

**Caveats & limitations.**

- Error bars on mu_HG (from ~0.1-5 mas position errors divided by 24.75 yr) are often smaller than the plot symbols; the dominant uncertainty in mu_HG vs mu_G is Gaia's proper-motion error.
- Flagged hosts are coloured red regardless of RUWE; ups And (RUWE = 7.25) should be regarded as a weak, systematics-limited flag.

**Evidence & links.**

- [EV-HIP-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json)
- [EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)
- [EV-HIP-0022](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29)
## 9. Write the evidence-backed report, machine-readable results and artifacts

*Step key:* `write_report` · *UTC:* 2026-12-21T10:09:47Z

**Why (for astronomers).** A screening result is only useful if an astronomer can audit how it was derived. The report embeds the full evidence register (exact query URLs, retrieval times, byte-exact raw files and SHA-256 hashes) alongside the findings table, the method, per-host interpretations and the limitations, while results.json carries every numeric output for reuse.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/hipparcos_astrometry.md; results.json holds the full per-host inputs, PMa metrics and interpretations; artifacts/ holds the three-panel plot and the CSV table.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/hipparcos_gaia_pma.png
- **table:** artifacts/hipparcos_gaia_pma.csv

**Result.**

- **n_hosts_measured:** 14
- **n_flagged:** 8
- **flagged_hosts:**
  - ups And
  - tau Boo
  - gam Cep
  - HD 39091
  - HD 206893
  - bet Pic
  - HR 8799
  - eps Eri
- **n_evidence:** 22

**Interpretation.** The run is complete: 14 hosts measured, 8 flagged as acceleration candidates, 22 evidence items recorded. The report labels every flag as an acceleration candidate consistent with (or exceeding) the known-companion reflex scale and makes no new-discovery claim.

**Caveats & limitations.**

- results.json includes all numeric values; report.md embeds the full evidence register so every external number can be traced to raw bytes.
- Latest-report copies under reports/ are overwritten by subsequent runs; the run directory is the authoritative record.

**Evidence & links.**

- [EV-HIP-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_orbeccen%2C+pl_rade%2C+pl_bmasse%2C+pl_orbsmax%2C+sy_vmag%2C+sy_pnum%2C+discoverymethod%2C+st_mass+from+pscomppars+where+sy_vmag+%3C+9.5+and+discoverymethod+in+%28%27Radial+Velocity%27%2C%27Imaging%27%29+order+by+sy_vmag+asc&format=json)
- [EV-HIP-0002](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=344.367540+%2B20.769096&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0003](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=24.198353+%2B41.403815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0004](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=206.813459+%2B17.457165&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0005](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=133.146837+%2B28.329815&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0006](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=330.795022+%2B18.884242&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0007](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=300.182122+%2B22.709776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0008](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=354.835823+%2B77.633101&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0009](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=231.232323+%2B58.966140&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0010](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.299280+-80.464604&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0011](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=140.656950+%2B50.603776&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0012](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=326.341687+-12.783352&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0013](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=86.821234+-51.066148&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=346.870149+%2B21.134038&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0015](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=53.228431+-9.458172&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0016](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=116.328824+%2B28.026127&-c.rs=60&-out=HIP%2CRArad%2CDErad%2Ce_RArad%2Ce_DErad%2CPlx%2Ce_Plx%2CpmRA%2Ce_pmRA%2CpmDE%2Ce_pmDE%2CHpmag%2CB-V&-out.max=10)
- [EV-HIP-0017](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+original_ext_source_id%2C+angular_distance%2C+number_of_neighbours%2C+xm_flag+FROM+gaiadr3.hipparcos2_best_neighbour+WHERE+original_ext_source_id+IN+%287513%2C16537%2C26394%2C27321%2C37826%2C43587%2C45982%2C67275%2C75458%2C98505%2C107412%2C108859%2C113357%2C114189%2C116727%29)
- [EV-HIP-0018](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+354.835886%2C+77.632837%2C+0.001389%29%29)
- [EV-HIP-0019](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+346.870160%2C+21.134031%2C+0.001389%29%29)
- [EV-HIP-0020](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+53.228294%2C+-9.458172%2C+0.001389%29%29)
- [EV-HIP-0021](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+116.325803%2C+28.025995%2C+0.001389%29%29)
- [EV-HIP-0022](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+ra_error%2C+dec_error%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+phot_g_mean_mag%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+source_id+IN+%28348020482735930112%2C704967037090946688%2C1019003226022657920%2C1244571953471006720%2C1614731957531452544%2C1779546757669063552%2C1827242816201846144%2C2281778105594488192%2C2832463659640297472%2C2835207319109249920%2C4623036865373793408%2C4792774797545800832%2C5164707970261890560%2C6843672087120107264%29)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T10:09:47Z · Steps: 9

### Summary

14 of 15 hosts measured over 24.75 yr (15 in Hipparcos-2, 11 canonical + 3 fallback Gaia links); 8 flagged at 4 sigma: gam Cep 111.0σ, tau Boo 101.8σ, HD 206893 21.3σ, HD 39091 9.2σ, eps Eri 7.4σ, HR 8799 7.1σ, bet Pic 6.2σ, ups And 4.3σ; 22 evidence items.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/hipparcos_gaia_pma.png`
- **table:** `artifacts/hipparcos_gaia_pma.csv`

### Suggested next steps

- Compare the flagged hosts with the published HGCA (Brandt 2021) values and with Gaia DR3 non-single-star orbital solutions.
- Implement the full HGCA-style analysis with Hipparcos-Gaia covariance matrices and error inflation, and re-evaluate high-RUWE hosts such as ups And and gam Cep.
- Extend the sample to a magnitude- and volume-limited set of exoplanet hosts to measure an unbiased acceleration occurrence rate.
- For HD 206893, HD 39091, bet Pic, eps Eri and HR 8799, combine the PMa amplitudes with RV and direct-imaging constraints on companion masses and orbital phases.
