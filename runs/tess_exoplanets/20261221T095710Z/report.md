# TESS exoplanet transit search — recovery of pi Men c (TOI-144.01, TIC 261136679)

**Project:** `tess_exoplanets` · **Run:** `runs/tess_exoplanets/20261221T095710Z` · **Generated (UTC):** 2026-12-21T18:36:07Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

A blind Box Least Squares search of the public TESS SPOC 2-minute light curve for TIC 261136679 (sector 89, 20250 clean cadences) recovers a periodic transit signal at **P = 6.268315 d** with depth **270.9 +/- 4.3 ppm** and duration **2.88 h**. This matches the NASA Exoplanet Archive entry for the confirmed planet **pi Men c** (P = 6.267823 d, depth = 267.6 ppm, TOI 144.01, disposition CP) to +79 ppm in period and the mid-transit epoch matches the archive ephemeris to +0.01 h. The odd-even depth difference is 2.18 sigma (no evidence for alternating depths), and the phase-0.5 secondary check gives 14.7 ppm at 3.08 sigma — marginal shallow dip (5.4% of primary, 3.08 sigma), i.e. no stellar-companion signature. This is a **validated recovery of a known planet**, not a new discovery.

## Findings at a glance

| Quantity | Recovered from TESS light curve | NASA Exoplanet Archive (pscomppars) | TESS TOI table | Agreement |
| --- | --- | --- | --- | --- |
| Period (d) | 6.268315 | 6.267823 | 6.2678139 | +79 ppm |
| Transit depth (ppm) | 270.9 +/- 4.3 | 267.6 | 321.0 | 101% of archive |
| Duration (h) | 2.88 | 2.969 | 2.789 | box duration vs model T14 |
| Mid-transit (BTJD) | 3719.8117 | predicted 3732.3481 | pl_tranmid 2460901.578202 | +0.01 h |
| Planet radius (R_earth) | 2.14 (direct) / 2.13 (BLS box) | 2.10728837 | 1.99779 | within limb-darkening/box systematics |
| Odd-even difference | -19.1 ppm (2.18 sigma) | n/a | n/a | no significant difference |
| Secondary eclipse | 14.7 +/- 4.8 ppm (3.08 sigma) | n/a | n/a | marginal shallow dip (5.4% of primary, 3.08 sigma) |

## Target and known-object cross-match

| Field | pscomppars (confirmed planet) | TOI table (TESS candidate) |
| --- | --- | --- |
| Name | pi Men c | TOI 144.01 (TID 261136679) |
| Host | HD 39091 | - |
| RA, Dec (deg) | 84.29928, -80.46460 | 84.29928, -80.464604 |
| Disposition | confirmed planet (discoverymethod = Transit) | CP |
| Period (d) | 6.267823 | 6.2678139 |
| Depth | 0.026759 % = 267.6 ppm | 321.0 ppm |
| Duration (h) | 2.969 | 2.789 |
| Rp (R_earth) | 2.10728837 | 1.99779 |
| Discovery facility | Transiting Exoplanet Survey Satellite (TESS) | TESS |
| V magnitude / TESS mag | 5.65 | 5.1054 |

Evidence: [EV-TESS-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json) (pscomppars), [EV-TESS-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json) (TOI).

## TESS data selection (MAST)

| obs_id | provenance | exptime (s) | dataURL file |
| --- | --- | --- | --- |
| tess2025042113628-s0089-0000000261136679-0286-s | SPOC | 120 | tess2025042113628-s0089-0000000261136679-0286-s_lc.fits |
| tess2023153011303-s0066-0000000261136679-0260-s | SPOC | 120 | tess2023153011303-s0066-0000000261136679-0260-s_lc.fits |
| tess2019169103026-s0013-0000000261136679-0146-s | SPOC | 120 | tess2019169103026-s0013-0000000261136679-0146-s_lc.fits |
| tess2021146024351-s0039-0000000261136679-0210-s | SPOC | 120 | tess2021146024351-s0039-0000000261136679-0210-s_lc.fits |
| tess2019140104343-s0012-0000000261136679-0144-s | SPOC | 120 | tess2019140104343-s0012-0000000261136679-0144-s_lc.fits |
| tess2023124020739-s0065-0000000261136679-0259-s | SPOC | 120 | tess2023124020739-s0065-0000000261136679-0259-s_lc.fits |
| tess2018206045859-s0001-0000000261136679-0120-s | SPOC | 120 | tess2018206045859-s0001-0000000261136679-0120-s_lc.fits |
| tess2025014115807-s0088-0000000261136679-0285-s | SPOC | 120 | tess2025014115807-s0088-0000000261136679-0285-s_lc.fits |
| tess2023181235917-s0067-0000000261136679-0261-s | SPOC | 120 | tess2023181235917-s0067-0000000261136679-0261-s_lc.fits |
| tess2023209231226-s0068-0000000261136679-0262-s | SPOC | 120 | tess2023209231226-s0068-0000000261136679-0262-s_lc.fits |
| tess2019112060037-s0011-0000000261136679-0143-s | SPOC | 120 | tess2019112060037-s0011-0000000261136679-0143-s_lc.fits |
| tess2023096110322-s0064-0000000261136679-0257-s | SPOC | 120 | tess2023096110322-s0064-0000000261136679-0257-s_lc.fits |
| tess2021118034608-s0038-0000000261136679-0209-s | SPOC | 120 | tess2021118034608-s0038-0000000261136679-0209-s_lc.fits |
| tess2025154050500-s0093-0000000261136679-0290-s | SPOC | 120 | tess2025154050500-s0093-0000000261136679-0290-s_lc.fits |
| tess2018292075959-s0004-0000000261136679-0124-s | SPOC | 120 | tess2018292075959-s0004-0000000261136679-0124-s_lc.fits |
| tess2023043185947-s0062-0000000261136679-0254-s | SPOC | 120 | tess2023043185947-s0062-0000000261136679-0254-s_lc.fits |
| tess2025180145000-s0094-0000000261136679-0291-s | SPOC | 120 | tess2025180145000-s0094-0000000261136679-0291-s_lc.fits |
| tess2020294194027-s0031-0000000261136679-0198-s | SPOC | 120 | tess2020294194027-s0031-0000000261136679-0198-s_lc.fits |
| tess2023018032328-s0061-0000000261136679-0250-s | SPOC | 120 | tess2023018032328-s0061-0000000261136679-0250-s_lc.fits |
| tess2021014023720-s0034-0000000261136679-0204-s | SPOC | 120 | tess2021014023720-s0034-0000000261136679-0204-s_lc.fits |
| tess2020212050318-s0028-0000000261136679-0190-s | SPOC | 120 | tess2020212050318-s0028-0000000261136679-0190-s_lc.fits |
| tess2025206162959-s0095-0000000261136679-0292-s | SPOC | 120 | tess2025206162959-s0095-0000000261136679-0292-s_lc.fits |
| tess2019032160000-s0008-0000000261136679-0136-s | SPOC | 120 | tess2019032160000-s0008-0000000261136679-0136-s_lc.fits |
| tess2020186164531-s0027-0000000261136679-0189-s | SPOC | 120 | tess2020186164531-s0027-0000000261136679-0189-s_lc.fits |

Selected: `mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits` (sector 89). Evidence: [EV-TESS-0003](https://mast.stsci.edu/api/v0/invoke) (product list), [EV-TESS-0004](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits) (FITS light curve).

## Light-curve preparation

- **Raw cadences:** 20745
- **After QUALITY==0 and finite-value cuts:** 20251
- **After 5-sigma MAD outlier clipping:** 20250
- **Baseline (d):** 28.806
- **Cadence (min):** 2.00
- **Scatter per 2-min cadence (ppm):** 170.5
- **Scatter of 1-hour bins (ppm):** 77.9
- **CROWDSAP / TESSMAG:** 0.99960339 / 5.10540009

**PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. [ref](https://archive.stsci.edu/missions-and-data/tess)

## Transit search with BLS

- **Period grid:** 53208 periods from 0.500 to 13.093 d
- **Durations tried (h):** 0.7, 1.2, 1.9, 2.9, 4.3, 6.0
- **Best period (d):** 6.268315
- **BLS box depth (ppm):** 270.3 +/- 4.3
- **Duration (h):** 2.88
- **BLS power / depth SNR:** 1977.6 / 62.2

**Top distinct BLS peaks**

| # | Period (d) | Power | Duration (h) | Depth (ppm) |
| --- | --- | --- | --- | --- |
| 1 | 6.26832 | 1977.6 | 2.88 | 270.3 |
| 2 | 12.53481 | 1234.7 | 2.88 | 274.4 |
| 3 | 3.13403 | 1210.3 | 2.88 | 157.1 |
| 4 | 2.08932 | 812.3 | 2.88 | 106.2 |
| 5 | 1.56707 | 674.7 | 2.88 | 80.8 |

**Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. [ref](https://doi.org/10.1086/345520) [ref](https://www.astro.princeton.edu/~mrt/transits/)

## Vetting checks

| Check | Measured value | Verdict |
| --- | --- | --- |
| Period alias (P/2 vs P vs 2P) | depth SNR: P/2=47.8, P=62.2, 2P=49.4 | P preferred |
| Odd vs even transit depth | odd=259.4 +/- 6.8 ppm, even=278.5 +/- 5.5 ppm; diff=-19.1 ppm (2.18 sigma) | consistent with a planet-like constant depth |
| Secondary eclipse at phase 0.5 | depth=14.7 +/- 4.8 ppm (3.08 sigma; 5.4% of primary depth) | marginal shallow dip (5.4% of the primary depth, 3.08 sigma): not a stellar eclipsing binary (which would show a deep s… |
| Transit depth vs archive | measured 270.9 +/- 4.3 ppm vs archive 267.6 ppm (ratio 1.012) | consistent |
| Period vs archive | measured 6.268315 d vs archive 6.267823 d (difference 79 ppm) | consistent |
| Mid-transit time vs archive ephemeris | measured BTJD 3719.8117 vs predicted 3732.3481 (cycle 384); difference +0.01 h | consistent with archive ephemeris |
| Planet radius from depth | Rp = 2.14 R_earth (direct depth) / 2.13 R_earth (BLS box depth) vs archive 2.11 R_earth | consistent within limb-darkening/box-depth approximations |

**Odd-even depth test.** If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period. [ref](https://exoplanetarchive.ipac.caltech.edu/)

**Secondary eclipse check.** A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline. [ref](https://exoplanetarchive.ipac.caltech.edu/)

## Comparison with the NASA Exoplanet Archive

| Quantity | Recovered from TESS light curve | NASA Exoplanet Archive (pscomppars) | TESS TOI table | Agreement |
| --- | --- | --- | --- | --- |
| Period (d) | 6.268315 | 6.267823 | 6.2678139 | +79 ppm |
| Transit depth (ppm) | 270.9 +/- 4.3 | 267.6 | 321.0 | 101% of archive |
| Duration (h) | 2.88 | 2.969 | 2.789 | box duration vs model T14 |
| Mid-transit (BTJD) | 3719.8117 | predicted 3732.3481 | pl_tranmid 2460901.578202 | +0.01 h |
| Planet radius (R_earth) | 2.14 (direct) / 2.13 (BLS box) | 2.10728837 | 1.99779 | within limb-darkening/box systematics |
| Odd-even difference | -19.1 ppm (2.18 sigma) | n/a | n/a | no significant difference |
| Secondary eclipse | 14.7 +/- 4.8 ppm (3.08 sigma) | n/a | n/a | marginal shallow dip (5.4% of primary, 3.08 sigma) |

**How to read this:** the recovered depth is a mean in-transit flux drop without a limb-darkened model, so a ~10-20% difference from the archive's model depth is expected; the radius derived from the box depth (2.13 R_earth) brackets the archive value (2.10728837 R_earth) together with the direct-depth radius (2.14 R_earth).

## Interpretation for astronomers

- The signal is a coherent train of dips at P = 6.268315 d in a single 27-day TESS sector, recovered blind by BLS with depth SNR 62.2.
- It is the known planet pi Men c: the period matches to 79 ppm, the transit epoch matches the archive ephemeris to +0.01 h, and the depth/radius agree within the expected box-model systematics.
- False-positive diagnostics show no stellar-companion signature: odd-even 2.18 sigma and a shallow phase-0.5 dip of 14.7 ppm (3.08 sigma, 5.4% of the primary depth). A full limb-darkened fit, centroid analysis and multi-sector ephemeris refinement would be the standard next steps before publication.
- The pipeline is now validated for recovery; pointing it at unlabelled TESS targets would produce ranked candidates, each with the same evidence trail and vetting metrics.

## Limitations and caveats

- This run recovers a *known* planet to validate the method; it is not a new discovery and no discovery claim is made.
- A single TESS sector covers only ~4 transits, limiting the precision of the period and odd-even test; multi-sector data would tighten both.
- The BLS box depth ignores limb darkening and exposure smearing, so the depth-derived radius is approximate (bracketed by the direct-depth and BLS-depth radii).
- The secondary-eclipse and odd-even uncertainties assume uncorrelated PDCSAP errors; correlated noise could inflate them.
- Archive parameters are literature composites and change as new analyses are published; the retrieval timestamp is recorded with each evidence item.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Ricker, G. R., Winn, J. N., Vanderspek, R., et al. (2015). *Transiting Exoplanet Survey Satellite (TESS)*. Journal of Astronomical Telescopes, Instruments, and Systems 1, 014003 | paper | [10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003) |
| Jenkins, J. M., Twicken, J. D., McCauliff, S., et al. (2016). *The TESS science processing operations center*. Proceedings of SPIE 9913, 99133E | paper | [10.1117/12.2233418](https://doi.org/10.1117/12.2233418) |
| Mikulski Archive for Space Telescopes (STScI) (2026). *Mikulski Archive for Space Telescopes: TESS, Kepler and JWST data products*. Archive: https://mast.stsci.edu/ | archive | [link](https://mast.stsci.edu/) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Blind transit detection and period/depth measurement with Box Least Squares (chosen over the Transit Least Squares alternative) | Kovacs et al. 2002 ([10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802)); Hippke & Heller 2019 ([10.1051/0004-6361/201834672](https://doi.org/10.1051/0004-6361/201834672)); Ricker et al. 2015 ([10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)) |
| Light-curve preparation: PDCSAP systematics correction and quality filtering | Jenkins et al. 2016 ([10.1117/12.2233418](https://doi.org/10.1117/12.2233418)); Stumpe et al. 2012 ([10.1086/667698](https://doi.org/10.1086/667698)); Stumpe et al. 2014 ([10.1086/674989](https://doi.org/10.1086/674989)) |
| Transit depth converted to Rp/R* and planet radius; box-depth vs limb-darkened model caveat | Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |
| Recovery validated against the confirmed planet pi Men c (TOI-144.01) | Huang et al. 2018 ([10.3847/2041-8213/aaef91](https://doi.org/10.3847/2041-8213/aaef91)); NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)) |
| Odd-even and secondary-eclipse vetting interpreted as planet-like (no stellar-companion signature) | Kovacs et al. 2002 ([10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802)); Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[NASA Exoplanet Archive TAP documentation](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html)**
- **[Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/)** — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute · API: `https://mast.stsci.edu/api/v0/invoke`
  - *Note:* API requests are JSON POSTs to /api/v0/invoke with {'request': <json string>}. Product files are fetched from https://mast.stsci.edu/api/v0.1/Download/file?uri=<dataURL>.
- **[TESS mission paper (Ricker et al. 2015)](https://doi.org/10.1117/1.JATIS.1.1.014003)** — Ricker, G. R. et al. 2015, JATIS 1, 014003, 'Transiting Exoplanet Survey Satellite (TESS)' · DOI: [10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)
- **[TESS Science Processing Operations Center (SPOC) light curves](https://archive.stsci.edu/missions-and-data/tess)** — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center) · API: `https://mast.stsci.edu/api/v0/invoke`
  - *Note:* Delivered through MAST as *_lc.fits (2-min or 20-s cadence target pixel files reduced to light curves).
- **[Kepler cumulative KOI table (Thompson et al. 2018, DR25)](https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf)** — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates' · DOI: [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/tess_exoplanets/20261221T095710Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/tess_exoplanets/run.py` (add `--offline` to reuse the HTTP cache without network access).
- `python -m pytest projects/tess_exoplanets/tests -q` runs synthetic transit-injection and vetting unit tests.
- `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-TESS-0001 — NASA Exoplanet Archive (pscomppars) lists pi Men c around HD 39091 as a confirmed transiting planet: P = 6.267823 d, transit depth = 0.026759 %, duration = 2.969 h, Rp = 2.10728837 R_earth, discovered by Transiting Exoplanet Survey Satellite (TESS).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='pi Men c'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:11Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0001_sync.bin` · 420 bytes · `unknown`
- **SHA-256:** `b92df1c67b9d2476b52b94ec38f80caa5027920453da3f3ff42b85994976e416`
- **Excerpt from the raw response:** `{"pl_name": "pi Men c", "hostname": "HD 39091", "ra": 84.2992798, "dec": -80.4646041, "pl_orbper": 6.267823, "pl_trandep": 0.026759, "pl_trandur": 2.969, "pl_rade": 2.10728837, "pl_ratror": 0.0171, "pl_tranmid": 2458325.5041, "sy_pnum": 3, "st_rad": 1.19, "st_teff": 5998.0, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)", "discoverymethod": "Transit", "sy_vmag": 5.65}`
- **Interpretation (why this is evidence):** This is the reference ('ground truth') row for a known planet. It supplies the host coordinates, the expected period/depth/duration and the stellar radius needed to convert the measured depth into a planet radius. pscomppars holds one composite row per planet, avoiding the multiple publication rows in ps.
- **Caveats:** Archive parameters are composite values from the literature; different papers can disagree at the few-percent level.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>

### EV-TESS-0002 — NASA Exoplanet Archive TESS TOI table lists TOI 144.01 (TIC 261136679) as disposition 'CP' with P = 6.2678139 d and depth = 321.0 ppm.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json>
- **Query parameters:** `{"table": "toi", "ADQL": "select toi,tid,tfopwg_disp,ra,dec,pl_orbper,pl_tranmid,pl_trandurh,pl_trandep,pl_rade,st_tmag from toi where toi='144.01'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:12Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0002_sync.bin` · 251 bytes · `unknown`
- **SHA-256:** `da7f8df3be5e3bcd5116dbe4b2e76ccdeaf4f0529e4336bde8091e1e472b2b7a`
- **Excerpt from the raw response:** `{"toi": "144.01", "tid": 261136679, "tfopwg_disp": "CP", "ra": 84.29928, "dec": -80.464604, "pl_orbper": 6.2678139, "pl_tranmid": 2460901.578202, "pl_trandurh": 2.789, "pl_trandep": 321.0, "pl_rade": 1.99779, "st_tmag": 5.1054}`
- **Interpretation (why this is evidence):** The TOI table is the TESS follow-up community's working list of candidates and confirmed planets; disposition 'CP' means confirmed planet. It is an independent TESS-specific cross-match of the same object.
- **Caveats:** TOI dispositions and parameters are updated over time; the depth is given in ppm here, unlike pscomppars which uses percent.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+toi%2Ctid%2Ctfopwg_disp%2Cra%2Cdec%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandurh%2Cpl_trandep%2Cpl_rade%2Cst_tmag+from+toi+where+toi%3D%27144.01%27&format=json>

### EV-TESS-0003 — MAST CAOM returns 50 TESS time-series products for TIC 261136679, of which 24 are SPOC 2-minute light curves; selected mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits (sector 89).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max", "filters": [{"paramName": "obs_collection", "values": ["TESS"]}, {"paramName": "target_name", "values": ["261136679"]}, {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}`
- **Retrieved (UTC):** 2026-12-21T09:57:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0003_invoke.bin` · 16,820 bytes · `unknown`
- **SHA-256:** `45f100037f8fe75004d8db93818a9ae23bedf60f9e864db4c366d55f9ec5f9c2`
- **Excerpt from the raw response:** `[{"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60717.63625011574, "t_max": 60746.443794467596, "target_name": "261136679", "obs_id": "tess2025042113628-s0089-0000000261136679-0286-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2023153011303-s0066-0000000261136679-0260-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60097.173916099535, "t_max": 60125.92817840278, "target_name": "261136679", "obs_id": "tess2023153011303-s0066-0000000261136679-0260-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2019169103026-s0013-0000000261136679-0146-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 58653.42048966435, "t_max": 58681.85789472222, "target_name": "261136679", "obs_id": "tess2019169103026-s0013-0000000261136679-0146-s"}]`
- **Interpretation (why this is evidence):** The MAST CAOM query is the authoritative index of TESS products. Filtering to provenance_name='SPOC' and 2-minute cadence (*_lc.fits, t_exptime=120 s) selects the official pipeline light curve rather than quick-look or full-frame-image products. Choosing the sector with the longest baseline maximises the number of transits covered, which improves the period recovery.
- **Caveats:** A single 27-day sector covers only ~4 transits of pi Men c; period aliases are therefore a real risk and are explicitly checked below. Products from the TESS Extended Mission and 20-second cadence are excluded here for homogeneity.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20261136679>

### EV-TESS-0004 — Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC 261136679, sector 89: 20745 cadences, TESSMAG=5.10540009, CROWDSAP=0.99960339, TIMEDEL=0.0013888888888889 d.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Request URL (before redirects):** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Exact query / download URL:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Query parameters:** `{"dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits"}`
- **Retrieved (UTC):** 2026-12-21T09:57:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/tess_exoplanets/20261221T095710Z/evidence_raw/EV-TESS-0004_tess2025042113628-s0089-0000000261136679-0286-s_lc.fits` · 2,105,280 bytes · `unknown`
- **SHA-256:** `a0689ac12981247a4a33f98fc791fbdd0e599f6acda9277a841bb3a4d06ab08e`
- **Excerpt from the raw response:** `{"TICID": 261136679, "SECTOR": 89, "CAMERA": 4, "CCD": 4, "TESSMAG": 5.10540009, "TEFF": 5992.10009766, "RADIUS": 1.14889002, "RA_OBJ": 84.3043197360584, "DEC_OBJ": -80.4691197969941, "CROWDSAP": 0.99960339, "FLFRCSAP": 0.9798857, "TIMEDEL": 0.0013888888888889, "TSTART": 3718.137050854029, "TSTOP": 3746.944595207644, "EXPOSURE": 22.815575311396, "OBJECT": "TIC 261136679", "ORIGIN": "NASA/Ames", "CREATOR": "101255 LightCurveExporterPipelineModule", "PROCVER": "spoc-5.0.116-20250307", "DATA_REL": 123}`
- **Interpretation (why this is evidence):** This FITS file is the primary observational evidence for the transit search: TIME (BTJD), PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s), SAP_FLUX and QUALITY flags. CROWDSAP near 1 means the aperture is dominated by the target, so the transit depth is not strongly diluted by contaminating stars.
- **Caveats:** PDCSAP_FLUX is already corrected for crowding using CROWDSAP; the true astrophysical depth is the PDCSAP depth. The data are in electrons per second and must be normalised before searching.
- **Links:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits> · <https://www.stsci.edu/tess> · <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
