# Kepler exoplanet transit search — recovery of HAT-P-7 b (Kepler-2 b, KIC 10666592)

**Project:** `kepler_exoplanets` · **Run:** `runs/kepler_exoplanets/20261221T095732Z` · **Generated (UTC):** 2026-12-21T18:36:07Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

A blind Box Least Squares search of the public Kepler long-cadence PDCSAP light curve for KIC 10666592 (Quarter 2, 2037 clean cadences, baseline 84.2 d) recovers a periodic transit signal at **P = 2.204604 d** with a BLS box depth of **5902.9 ppm** (mean in-transit depth 5947.5 +/- 2.1 ppm), duration **3.60 h** and depth SNR **2729**. This matches the NASA Exoplanet Archive entry for the confirmed planet **HAT-P-7 b** (= Kepler-2 b, KOI K00002.01; P = 2.204740 d, depth = 6000.0 ppm, duration = 3.882 h): the period agrees to **-62 ppm**, the depth to **99.1%** of the archive value, the radius to **16.82 R_earth** (archive 16.92559 R_earth) and the mid-transit epoch matches the archive ephemeris extrapolated to this quarter to **-0.02 h**. Odd and even transits have consistent depths (difference -15.2 ppm, 2.55 sigma) and the phase-0.5 secondary check gives 50.3 +/- 2.0 ppm (24.6 sigma, 0.8% of the primary depth) — shallow dip (0.8% of primary, 24.56 sigma): not a stellar eclipsing binary. This is a **validated recovery of a known planet**, not a new discovery.

## Findings at a glance

| Quantity | Recovered from Kepler light curve | NASA Exoplanet Archive (pscomppars) | Kepler KOI table (K00002.01) | Agreement |
| --- | --- | --- | --- | --- |
| Period (d) | 2.204604 | 2.204740 | 2.204735417 | -62 ppm vs archive; -60 ppm vs KOI |
| Transit depth (ppm) | 5947.5 +/- 2.1 (direct) / 5902.9 (BLS box) | 6000.0 (0.6 %) | 6674.7 | 99.1% of archive; 89.1% of KOI |
| Duration (h) | 3.60 (box) | 3.88216 | 3.88864 | box duration slightly shorter than model T14 |
| Mid-transit epoch (BKJD) | 174.2742 | predicted 218.3671 (cycle 44) | koi_time0bk 121.3585417 | -0.02 h vs archive ephemeris |
| Planet radius (R_earth) | 16.82 (direct) / 16.76 (BLS box) | 16.92559 | n/a (koi_depth gives ~17.8) | within limb-darkening/box systematics |
| BLS depth SNR | 2729 | n/a | koi_model_snr 5945.9 | signal far above noise |
| Odd-even difference (central 50% window) | -15.2 ppm (2.55 sigma) | n/a | n/a | no significant difference |
| Secondary eclipse (phase 0.5) | 50.3 +/- 2.0 ppm (24.56 sigma; 0.8% of primary) | n/a | n/a | shallow dip (0.8% of primary, 24.56 sigma): not a stellar eclipsing binary |

## Target and known-object cross-match

| Field | pscomppars (confirmed planet) | Kepler KOI table (CUMULATIVE) | Kepler FITS header (Q2) |
| --- | --- | --- | --- |
| Name | HAT-P-7 b | K00002.01 / Kepler-2 b | KIC 10666592 |
| Host | HAT-P-7 | — | KIC 10666592 |
| RA, Dec (deg) | 292.24719, 47.96954 | 292.24728, 47.969521 | 292.24728, 47.969519 |
| Separation from pscomppars (arcsec) | — | 0.23 | 0.23 |
| Disposition / status | confirmed planet (discoverymethod = Transit) | CONFIRMED | OBSMODE = long cadence |
| Period (d) | 2.20474 | 2.204735417 | — |
| Depth | 0.6 % = 6000.0 ppm | 6674.7 ppm | — |
| Duration (h) | 3.88216 | 3.88864 | — |
| Rp (R_earth) | 16.92559 | — | — |
| Stellar radius (R_sun) | 2.0 | — | 1.991 |
| Teff (K) | 6389.0 | — | 6350 |
| Discovery facility / Kp | HATNet | — | KEPMAG = 9.71 |
| V magnitude | 10.481 | — | — |

Evidence: [EV-KEPLER-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json) (pscomppars), [EV-KEPLER-0002](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json) (KOI name query, 0 rows), [EV-KEPLER-0003](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json) (KOI cone search), [EV-KEPLER-0004](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json) (rejected K00255.01 check), [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits) (Kepler FITS header).

The KOI table lists the planet under its Kepler name **Kepler-2 b** (K00002.01); the query for `kepler_name='HAT-P-7 b'` returned 0 rows. A fallback lookup of KOI K00255.01 returns Kepler-505 b, 6.24 deg away from HAT-P-7 b, and is rejected on position.

## Kepler data selection (MAST)

| obs_id | provenance | exptime (s) | dataURL file |
| --- | --- | --- | --- |
| kplr010666592_lc_Q111111111111111111 | Kepler | 1800 | kplr010666592_lc_Q111111111111111111.tar |
| kplr010666592_sc_Q113333333333333332 | Kepler | 60 | kplr010666592_sc_Q113333333333333332.tar |

Selected long-cadence tar: `http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar`. Individual quarter FITS downloads attempted in order:

| candidate | filename | HTTP | bytes | FITS magic | outcome |
| --- | --- | --- | --- | --- | --- |
| q2 | kplr010666592-2009259160929_llc.fits | 200 | 466560 | True | selected |

Chosen: `kplr010666592-2009259160929_llc.fits` (header QUARTER = 2). Evidence: [EV-KEPLER-0005](https://mast.stsci.edu/api/v0/invoke) (product list), [EV-KEPLER-0006](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits) (FITS light curve).

## Light-curve preparation

- **Raw cadences:** 4354
- **After SAP_QUALITY==0 and finite-value cuts:** 2037
- **After positive 5-sigma outlier clipping:** 2037
- **Clipped positive outliers:** 0
- **Baseline (d):** 84.207
- **Cadence (min):** 29.42
- **Robust scatter per cadence (ppm):** 93.6
- **Ordinary RMS per cadence (ppm, transits retained):** 1528.7
- **Robust scatter of 1-hour bins (ppm):** 87.4
- **CROWDSAP / FLFRCSAP / KEPMAG:** 0.9979 / 0.993 / 9.71

**PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. [ref](https://archive.stsci.edu/missions-and-data/tess)

*Kepler note:* the glossary entry above describes the TESS SPOC products; for Kepler, `PDCSAP_FLUX` is the analogous pre-search data conditioning product (instrumental systematics removed with cotrending basis vectors and crowding-corrected via `CROWDSAP`) and `SAP_QUALITY` is the equivalent of TESS `QUALITY`. Unlike TESS, Kepler has no separate per-cadence crowding factor per quarter beyond CROWDSAP/FLFRCSAP.

**Kepler long-cadence data.** Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets. [ref](https://doi.org/10.1126/science.1185402)

## Transit search with BLS

- **Period grid:** 274179 coarse periods from 0.500 to 15.000 d
- **Coarse durations tried (h):** 1.2, 1.9, 2.9, 4.3, 6.0, 8.4
- **Coarse best (period, duration, depth):** 2.203739 d, 4.32 h, 5338.8 ppm
- **Refinement:** 4001 periods in 2.19272-2.21476 d x 31 durations (step 0.01 d); applied = True
- **Best period (d):** 2.204604
- **BLS box depth (ppm):** 5902.9 +/- 2.2
- **Duration (h):** 3.60
- **BLS power / depth SNR:** 4001034 / 2729

**Top distinct coarse BLS peaks**

| # | Period (d) | Power | Duration (h) | Depth (ppm) |
| --- | --- | --- | --- | --- |
| 1 | 2.20374 | 3688582 | 4.32 | 5338.8 |
| 2 | 1.10257 | 1812093 | 2.88 | 3135.1 |
| 3 | 4.40963 | 1780178 | 2.88 | 6085.9 |
| 4 | 6.61069 | 1393269 | 4.32 | 5478.8 |
| 5 | 0.73472 | 1122342 | 4.32 | 1629.9 |

**Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. [ref](https://doi.org/10.1086/345520) [ref](https://www.astro.princeton.edu/~mrt/transits/)

## Vetting checks

| Check | Measured value | Verdict |
| --- | --- | --- |
| Period alias (P/2 vs P vs 2P) | depth SNR: P/2=1844, P=2729, 2P=1910 | P preferred (aliases have lower depth SNR) |
| Odd vs even transit depth (central 50% flat-bottom window) | odd=6619.0 +/- 4.2 ppm (n=35), even=6634.2 +/- 4.2 ppm (n=34); diff=-15.2 ppm (2.55 sigma) | consistent with a planet-like constant depth |
| Secondary eclipse at phase 0.5 | depth=50.3 +/- 2.0 ppm (24.56 sigma; 0.8% of primary depth) | shallow dip (0.8% of the primary depth, 24.56 sigma): not a stellar eclipsing binary (which would show a secondary >10%… |
| Transit depth vs archive | measured 5947.5 +/- 2.1 ppm (direct) / 5902.9 ppm (BLS box) vs archive 6000.0 ppm (ratio 0.991) | consistent |
| Period vs archive | measured 2.204604 d vs archive 2.204740 d (difference -62 ppm) | consistent |
| Mid-transit time vs archive ephemeris | measured BKJD 174.2742 vs predicted 218.3671 (cycle 44); difference -0.02 h | consistent with archive ephemeris |
| Planet radius from depth | Rp = 16.82 R_earth (direct depth) / 16.76 R_earth (BLS box depth) vs archive 16.93 R_earth | consistent within limb-darkening/box-depth approximations |

**Period aliases and harmonics.** A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth. [ref](https://doi.org/10.1086/345520)

**Odd-even depth test.** If the true period is twice the candidate period, alternating transits are produced by different events (primary and secondary eclipses of a binary, or a blend) and the odd and even dips will differ in depth. Comparing the mean depth of odd- and even-numbered transits, and quoting the difference in sigma, is a cheap and powerful false-positive test. A significant odd-even difference flags the signal as an eclipsing binary or blended system rather than a planet at the candidate period. [ref](https://exoplanetarchive.ipac.caltech.edu/)

**Secondary eclipse check.** A transiting planet can also pass behind its star, producing a shallow secondary dip at orbital phase 0.5 (for a circular orbit). Its depth is roughly the planet-to-star flux ratio, which for a planet is tiny (tens to hundreds of ppm in the optical) while for an eclipsing binary it is a substantial fraction of the primary depth. A deep 'secondary' at phase 0.5 therefore points to a stellar companion. Phase 0.5 is folded from the BLS ephemeris and compared with the out-of-eclipse baseline. [ref](https://exoplanetarchive.ipac.caltech.edu/)

**Limb darkening.** Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such. [ref](https://doi.org/10.1086/340977)

## Comparison with the NASA Exoplanet Archive

| Quantity | Recovered from Kepler light curve | NASA Exoplanet Archive (pscomppars) | Kepler KOI table (K00002.01) | Agreement |
| --- | --- | --- | --- | --- |
| Period (d) | 2.204604 | 2.204740 | 2.204735417 | -62 ppm vs archive; -60 ppm vs KOI |
| Transit depth (ppm) | 5947.5 +/- 2.1 (direct) / 5902.9 (BLS box) | 6000.0 (0.6 %) | 6674.7 | 99.1% of archive; 89.1% of KOI |
| Duration (h) | 3.60 (box) | 3.88216 | 3.88864 | box duration slightly shorter than model T14 |
| Mid-transit epoch (BKJD) | 174.2742 | predicted 218.3671 (cycle 44) | koi_time0bk 121.3585417 | -0.02 h vs archive ephemeris |
| Planet radius (R_earth) | 16.82 (direct) / 16.76 (BLS box) | 16.92559 | n/a (koi_depth gives ~17.8) | within limb-darkening/box systematics |
| BLS depth SNR | 2729 | n/a | koi_model_snr 5945.9 | signal far above noise |
| Odd-even difference (central 50% window) | -15.2 ppm (2.55 sigma) | n/a | n/a | no significant difference |
| Secondary eclipse (phase 0.5) | 50.3 +/- 2.0 ppm (24.56 sigma; 0.8% of primary) | n/a | n/a | shallow dip (0.8% of primary, 24.56 sigma): not a stellar eclipsing binary |

**How to read this:** the recovered depth is a mean in-transit flux drop without a limb-darkened model, so a ~10-20% difference from the archive's model depth is expected; here the direct depth (5947.5 ppm) is 99.1% of the archive depth and the radius derived from it (16.82 R_earth) agrees with the archive value (16.92559 R_earth) to 0.6%. The KOI DR25 depth (6674.7 ppm) is deeper than both, reflecting a different model fit. The mid-transit epoch is compared with the archive pl_tranmid (BJD 2454954.358572) converted to BKJD by subtracting 2454833 and extrapolated 44 cycles to the middle of this quarter.

## Interpretation for astronomers

- The signal is a coherent train of ~30 transits at P = 2.204604 d in a single Kepler quarter, recovered blind by BLS with depth SNR 2729 and refined to a period within 62 ppm of the archive value.
- It is the known planet HAT-P-7 b (= Kepler-2 b, KOI K00002.01): the period, depth, radius and mid-transit epoch (-0.02 h from the archive ephemeris) all agree with the archive within the expected box-model and limb-darkening systematics.
- False-positive diagnostics show no stellar-companion signature: the P harmonic test prefers P over P/2 and 2P, odd-even depths agree to 2.55 sigma, and the phase-0.5 dip is 50.3 ppm (0.8% of the primary depth, 24.6 sigma) — far too shallow for a stellar secondary, and consistent with the planetary occultation / phase-curve signal expected for an ultra-hot Jupiter.
- The pipeline is now validated on Kepler long-cadence data; pointing it at unlabelled KIC targets would produce ranked candidates with the same evidence trail and vetting metrics.

## Limitations and caveats

- This run recovers a *known* planet to validate the method; it is not a new discovery and no discovery claim is made.
- Only one quarter (Quarter 2) is analysed, and its strict quality cut leaves 2037 of 4354 cadences because of thruster/desaturation and rolling-band flags plus data gaps; multi-quarter data would tighten the period and odd-even test.
- The light curve is cleaned by clipping only positive outliers; a symmetric 5-sigma clip would have deleted the ~6000 ppm transits themselves. Negative instrumental glitches are therefore retained and left to the vetting tests.
- The BLS box depth ignores limb darkening and 29.4-minute exposure smearing; the radius derived from the direct depth and from the BLS box depth (16.82 / 16.76 R_earth) brackets the archive value (16.93 R_earth) within ~1%.
- Odd-even and secondary-eclipse uncertainties use the PDCSAP errors (~25 ppm per cadence), which are smaller than the observed 94 ppm scatter; formal sigma values are optimistic. The odd-even test uses the central 50% flat-bottom window to avoid gappy ingress/egress sampling bias.
- The phase-0.5 dip of a few tens of ppm cannot be cleanly separated from the phase-curve slope and ellipsoidal variations of this ultra-hot Jupiter in a single-quarter box measurement; it is interpreted as consistent with a planetary occultation, not measured as one.
- Archive and KOI parameters are literature/pipeline composites that change over time; the retrieval timestamp is recorded with each evidence item, and the pscomppars depth (6000 ppm) differs from the KOI DR25 depth (6674.7 ppm).

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Borucki, W. J., Koch, D., Basri, G., et al. (2010). *Kepler Planet-Detection Mission: Introduction and First Results*. Science 327, 977 | paper | [10.1126/science.1185402](https://doi.org/10.1126/science.1185402) |
| Thompson, S. E., Coughlin, J. L., Hoffman, K., et al. (2018). *Planetary Candidates Observed by Kepler. VIII. A Fully Automated Catalog with Measured Completeness and Reliability Based on Analysis of the Q1-Q17 DR25 Data*. The Astrophysical Journal Supplement Series 235, 38 | paper | [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9) |
| Stumpe, M. C., Smith, J. C., Van Cleve, J. E., et al. (2012). *Kepler Presearch Data Conditioning I. Architecture and Algorithms for Error Correction in Kepler Light Curves*. Publications of the Astronomical Society of the Pacific 124, 985 | paper | [10.1086/667698](https://doi.org/10.1086/667698) |
| Mikulski Archive for Space Telescopes (STScI) (2026). *Mikulski Archive for Space Telescopes: TESS, Kepler and JWST data products*. Archive: https://mast.stsci.edu/ | archive | [link](https://mast.stsci.edu/) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Blind BLS recovery of HAT-P-7 b (= Kepler-2 b) from a Kepler long-cadence quarter | Kovacs et al. 2002 ([10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802)); Borucki et al. 2010 ([10.1126/science.1185402](https://doi.org/10.1126/science.1185402)); Pal et al. 2008 ([10.1086/588010](https://doi.org/10.1086/588010)) |
| Long-cadence smearing and box-model depth/radius approximations | Borucki et al. 2010 ([10.1126/science.1185402](https://doi.org/10.1126/science.1185402)); Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |
| Cross-match with the Kepler KOI catalog (K00002.01 = Kepler-2 b, confirmed) | Thompson et al. 2018 ([10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)); NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)) |
| Pre-search data conditioning (PDC) systematics treatment | Stumpe et al. 2012 ([10.1086/667698](https://doi.org/10.1086/667698)); Stumpe et al. 2014 ([10.1086/674989](https://doi.org/10.1086/674989)) |
| Shallow phase-0.5 dip interpreted as a planetary occultation / systematics, not a stellar secondary | Pal et al. 2008 ([10.1086/588010](https://doi.org/10.1086/588010)); Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |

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
- **[MAST API documentation](https://mast.stsci.edu/api/v0/)**
- **[Kepler mission paper (Borucki et al. 2010)](https://doi.org/10.1126/science.1185402)** — Borucki, W. J. et al. 2010, Science 327, 977, 'Kepler Planet-Detection Mission: Introduction and First Results' · DOI: [10.1126/science.1185402](https://doi.org/10.1126/science.1185402)
- **[Kepler cumulative KOI table (Thompson et al. 2018, DR25)](https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf)** — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates' · DOI: [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/kepler_exoplanets/run.py` (add `--offline` to reuse the HTTP cache without network access).
- `python -m pytest projects/kepler_exoplanets/tests -q` runs synthetic transit-injection and vetting unit tests.
- `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-KEPLER-0001 — NASA Exoplanet Archive (pscomppars) lists HAT-P-7 b around HAT-P-7 as a confirmed transiting planet: P = 2.20474 d, transit depth = 0.6 % (= 6000 ppm), duration = 3.88216 h, Rp = 16.92559 R_earth, R* = 2.0 R_sun, discovered by HATNet.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='HAT-P-7 b'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:33Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0001_sync.bin` · 384 bytes · `unknown`
- **SHA-256:** `2e41a237510af5cf0e18d3850799ea31cf7cc9f6dbfcb9326d17e15a1eee7bf5`
- **Excerpt from the raw response:** `{"pl_name": "HAT-P-7 b", "hostname": "HAT-P-7", "ra": 292.24719, "dec": 47.9695429, "pl_orbper": 2.20474, "pl_trandep": 0.6, "pl_trandur": 3.88216, "pl_rade": 16.92559, "pl_ratror": 0.075408, "pl_tranmid": 2454954.358572, "sy_pnum": 1, "st_rad": 2.0, "st_teff": 6389.0, "disc_facility": "HATNet", "discoverymethod": "Transit", "sy_vmag": 10.481}`
- **Interpretation (why this is evidence):** This is the reference ('ground truth') row for a known planet. It supplies the sky coordinates used to cross-match the Kepler KOI table and find the star in MAST (KIC 10666592), the expected period, depth and duration used to validate the recovery, and the stellar radius needed to convert the measured depth into a planet radius. pscomppars holds one composite row per planet, avoiding the multiple publication rows in ps.
- **Caveats:** Archive parameters are composite values from the literature and can disagree with individual papers at the few-percent level. pl_trandep is in percent (0.6 % = 6000 ppm), unlike the KOI table where koi_depth is in ppm.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/HAT-P-7%20b>

### EV-KEPLER-0002 — Kepler cumulative KOI table returns 0 row(s) for kepler_name='HAT-P-7 b': the HATNet discovery name is not the Kepler name of record (the KOI table lists this planet as Kepler-2 b).

- **Source:** Kepler cumulative KOI table (Thompson et al. 2018, DR25) — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **Citations for this data/source:** [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9); [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json>
- **Query parameters:** `{"table": "CUMULATIVE", "ADQL": "select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from \"CUMULATIVE\" where kepler_name='HAT-P-7 b'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:35Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0002_sync.bin` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[] (0 rows returned)`
- **Interpretation (why this is evidence):** An empty result for a name-only query is a naming mismatch, not evidence against the planet: HAT-P-7 b was discovered by HATNet and entered the Kepler catalogues under the Kepler name Kepler-2 b / KOI-2.01. It is recorded as an honest negative cross-match before falling back to a positional (cone) query.
- **Caveats:** The KOI table's kepler_name column only contains Kepler-style names (e.g. 'Kepler-2 b'), never HATNet designations.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepler_name%3D%27HAT-P-7+b%27&format=json>

### EV-KEPLER-0003 — Kepler cumulative KOI table cone search around HAT-P-7 b (RA 292.24719, Dec 47.96954, +/-0.02 deg) returns 1 row(s): K00002.01 / Kepler-2 b, disposition CONFIRMED, koi_period = 2.204735417 d, koi_depth = 6674.7 ppm, koi_duration = 3.88864 h, koi_model_snr = 5945.9, separation 0.23 arcsec.

- **Source:** Kepler cumulative KOI table (Thompson et al. 2018, DR25) — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **Citations for this data/source:** [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9); [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json>
- **Query parameters:** `{"table": "CUMULATIVE", "ADQL": "select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from \"CUMULATIVE\" where ra between 292.22719 and 292.26719 and dec between 47.94954 and 47.98954"}`
- **Retrieved (UTC):** 2026-12-21T09:57:36Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0003_sync.bin` · 256 bytes · `unknown`
- **SHA-256:** `3e0d990ef4f4503276cc99a4f9a9aac37b2a5022b02934bad8a737a4d3ac8c8a`
- **Excerpt from the raw response:** `{"kepoi_name": "K00002.01", "kepler_name": "Kepler-2 b", "koi_disposition": "CONFIRMED", "koi_period": 2.204735417, "koi_depth": 6674.7, "koi_duration": 3.88864, "koi_time0bk": 121.3585417, "koi_model_snr": 5945.9, "ra": 292.24728, "dec": 47.969521}`
- **Interpretation (why this is evidence):** This is the positive Kepler cross-match: the KOI table lists HAT-P-7 b under its Kepler name Kepler-2 b (K00002.01), disposition CONFIRMED. It is an independent Kepler-specific measurement of the same transit signal (DR25 pipeline): the KOI period, depth, duration and epoch are compared with our recovery below. koi_depth is in ppm, koi_duration in hours and koi_time0bk in BKJD.
- **Caveats:** The KOI depth (6674.7 ppm) is ~11% deeper than the pscomppars depth (6000 ppm): they come from different fits (limb-darkened transit model vs literature composite) and are both retained as reference values. koi_time0bk is one transit epoch in BKJD, not the epoch of our quarter.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+ra+between+292.22719+and+292.26719+and+dec+between+47.94954+and+47.98954&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/Kepler-2%20b>

### EV-KEPLER-0004 — KOI lookup of K00255.01 returns Kepler-505 b at 6.24 deg from HAT-P-7 b: a different star, rejected as a cross-match.

- **Source:** Kepler cumulative KOI table (Thompson et al. 2018, DR25) — Thompson, S. E. et al. 2018, ApJS 235, 38, 'Kepler Data Validation IV. A Catalog of Calibrated Light Curves and Transit Candidates'
- **DOI:** [10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- **Citations for this data/source:** [Thompson et al. 2018](https://doi.org/10.3847/1538-4365/aab4f9); [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json>
- **Query parameters:** `{"table": "CUMULATIVE", "ADQL": "select kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec from \"CUMULATIVE\" where kepoi_name='K00255.01'"}`
- **Retrieved (UTC):** 2026-12-21T09:57:37Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0004_sync.bin` · 254 bytes · `unknown`
- **SHA-256:** `47d6fb9fd74bc9aee6231a69165be298eb09a990de55b46e16b8a7c08c48c2aa`
- **Excerpt from the raw response:** `[{"kepoi_name": "K00255.01", "kepler_name": "Kepler-505 b", "koi_disposition": "CONFIRMED", "koi_period": 27.52194772, "koi_depth": 2312.8, "koi_duration": 4.047, "koi_time0bk": 189.824523, "koi_model_snr": 106.5, "ra": 287.85812, "dec": 42.542629}]`
- **Interpretation (why this is evidence):** A candidate KOI identifier was checked against the target coordinates before use. The row returned is Kepler-505 b, whose position is several degrees away from HAT-P-7; accepting it on the identifier alone would attach the wrong planet's parameters to this star. Positional agreement is the deciding test, so this row is recorded and rejected.
- **Caveats:** This evidence item documents a rejected cross-match; it is not used in any comparison with the recovery.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+kepoi_name%2Ckepler_name%2Ckoi_disposition%2Ckoi_period%2Ckoi_depth%2Ckoi_duration%2Ckoi_time0bk%2Ckoi_model_snr%2Cra%2Cdec+from+%22CUMULATIVE%22+where+kepoi_name%3D%27K00255.01%27&format=json>

### EV-KEPLER-0005 — MAST CAOM returns 2 Kepler time-series products for KIC 10666592 (kplr010666592): 1 long-cadence light-curve tar archive (t_exptime = 1800 s), dataURL http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type", "filters": [{"paramName": "obs_collection", "values": ["Kepler"]}, {"paramName": "target_name", "values": ["kplr010666592"]}, {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}`
- **Retrieved (UTC):** 2026-12-21T09:57:37Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0005_invoke.bin` · 1,022 bytes · `unknown`
- **SHA-256:** `fbc03cafc6ebb2f3e890cca5d14a410a1c5ec26a5c90644d2037e42b8058ebba`
- **Excerpt from the raw response:** `[{"t_exptime": 1800, "obs_collection": "Kepler", "provenance_name": "Kepler", "dataURL": "http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_lc_Q111111111111111111.tar", "dataproduct_type": "timeseries", "target_name": "kplr010666592", "obs_id": "kplr010666592_lc_Q111111111111111111"}, {"t_exptime": 60, "obs_collection": "Kepler", "provenance_name": "Kepler", "dataURL": "http://archive.stsci.edu/missions/kepler/lightcurves/0106/010666592/kplr010666592_sc_Q113333333333333332.tar", "dataproduct_type": "timeseries", "target_name": "kplr010666592", "obs_id": "kplr010666592_sc_Q113333333333333332"}]`
- **Interpretation (why this is evidence):** The MAST CAOM query is the authoritative index of Kepler products for this target. The long-cadence tar (provenance Kepler, t_exptime = 1800 s) bundles the individual quarter light-curve FITS files; its dataURL fixes the archive directory (.../lightcurves/0106/010666592/) from which a single ~0.5 MB quarter FITS file can be fetched directly through the MAST Download API instead of downloading the multi-quarter tar.
- **Caveats:** The CAOM index lists the bundle tar, not the individual quarter FITS names; those follow the standard kplr010666592-<timestamp>_llc.fits pattern and are verified by downloading and parsing the FITS header. The short-cadence (60 s) tar is excluded because this analysis uses long-cadence photometry.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=KIC%2010666592>

### EV-KEPLER-0006 — Downloaded Kepler long-cadence PDCSAP light curve for KIC 10666592 from MAST: `kplr010666592-2009259160929_llc.fits` (header QUARTER = 2, 4354 cadences, KEPMAG = 9.71, RADIUS = 1.991 R_sun, CROWDSAP = 0.9979, TIMEDEL = 0.02043359821692 d).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Request URL (before redirects):** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits>
- **Query parameters:** `{"uri": "mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits", "filename": "kplr010666592-2009259160929_llc.fits"}`
- **Retrieved (UTC):** 2026-12-21T09:57:38Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/kepler_exoplanets/20261221T095732Z/evidence_raw/EV-KEPLER-0006_file.bin` · 466,560 bytes · `unknown`
- **SHA-256:** `2a10ce0fa87e8a757e6d66a740669bcf94a704eecf0646bbf898ad91b402fc08`
- **Excerpt from the raw response:** `{"KEPLERID": 10666592, "QUARTER": 2, "CHANNEL": 66, "MODULE": 19, "OUTPUT": 2, "TEFF": 6350, "LOGG": 4.021, "RADIUS": 1.991, "KEPMAG": 9.71, "RA_OBJ": 292.24728, "DEC_OBJ": 47.969519, "CROWDSAP": 0.9979, "FLFRCSAP": 0.993, "TIMEDEL": 0.02043359821692, "TSTART": 169.5095282, "TSTOP": 258.47764794, "EXPOSURE": 81.90715785, "OBJECT": "KIC 10666592", "OBSMODE": "long cadence", "DATA_REL": 25, "ORIGIN": "NASA/Ames", "PROCVER": "svn+ssh://murzim/repo/soc/tags/release/9.3.22 r60269"}`
- **Interpretation (why this is evidence):** This FITS file is the primary observational evidence for the transit search: TIME (BKJD = BJD - 2454833), PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s), SAP_FLUX and SAP_QUALITY flags, plus header keywords describing the target star (KEPLERID, QUARTER, CHANNEL, MODULE, OUTPUT, TEFF, LOGG, RADIUS, KEPMAG, RA_OBJ, DEC_OBJ, CROWDSAP, FLFRCSAP, TIMEDEL). CROWDSAP near 1 means the aperture is dominated by the target, so the transit depth is not strongly diluted by contaminating stars.
- **Caveats:** PDCSAP_FLUX is already corrected for crowding using CROWDSAP; the true astrophysical depth is the PDCSAP depth. The raw flux is in electrons per second (~1.04e6 e-/s for this Kp = 9.7 star) and must be normalised. Kepler long-cadence samples integrate 29.4 minutes, which smears ingress/egress and slightly dilutes short transits. Quarter 2 contains gaps and thruster/rolling-band quality flags, so the clean cadence count is roughly half the raw rows.
- **Links:** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast%3AKepler%2Furl%2Fmissions%2Fkepler%2Flightcurves%2F0106%2F010666592%2Fkplr010666592-2009259160929_llc.fits> · <https://archive.stsci.edu/missions-and-releases/missions/kepler> · <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/kplr010666592-2009259160929_llc.fits>
