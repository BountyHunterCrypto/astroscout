# Injection-recovery sensitivity calibration of the TESS transit search — pi Men c (TIC 261136679), planet present and planet removed

**Project:** `injection_recovery` · **Run:** `runs/injection_recovery/20261221T190251Z` · **Generated (UTC):** 2026-12-21T19:03:12Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

Two injection-recovery calibrations on the TESS SPOC 2-minute PDCSAP light curve of TIC 261136679 (sector 89, 20250 clean cadences, 28.81 d baseline) calibrate the same local BLS search that recovers **pi Men c** at **P = 6.267722 d** (archive 6.267823 d), box depth **269.4 +/- 4.3 ppm** and depth SNR **62.1**. **Planet present** (light curve as delivered, real pi Men c transits retained): 90 synthetic box transits (9 depths x 10 random epochs, seed 42) at P0 = 6.267823 d and duration 2.969 h give 50% completeness at **231.1 ppm (Rp = 1.97 R_earth)** and 90% completeness at **262.2 ppm (Rp = 2.10 R_earth)**; the real 270 ppm depth bin is recovered in **10/10 (100%)** of injections. **Planet removed** (planet-free sensitivity: 459 cadences, 2.27% of the light curve, masked within +/-0.063938 d of the baseline BLS mid-transit times, leaving 19791 cadences): the identical grid gives 50% completeness at **160.0 ppm (Rp = 1.64 R_earth)** and 90% completeness at **200.0 ppm (Rp = 1.84 R_earth)**; the real 270 ppm depth bin is recovered in 10/10 (100%) injections. Removing the planet lowers the 50% threshold from 231.1 ppm (Rp = 1.97 R_earth) to 160.0 ppm (Rp = 1.64 R_earth) and the 90% threshold from 262.2 ppm (Rp = 2.10 R_earth) to 200.0 ppm (Rp = 1.84 R_earth); the planet-free gain is limited by a residual ~105 ppm, 4.4 h correlated-noise/systematic feature at P ~ 6.72 d (formal SNR 27), which becomes the strongest peak once the planet is masked. The calibrated meaning of the SNR 62 detection is that a pi Men c-like transit at 6.27 d in this sector is recovered essentially every time, while the intrinsic planet-free sensitivity of this light curve and search reaches 50%/90% completeness at 160.0 ppm (Rp = 1.64 R_earth) / 200.0 ppm (Rp = 1.84 R_earth).

## Findings at a glance

| Injected depth (ppm) | Rp (R_earth) | Planet present: recovered | Planet present: completeness | Planet removed: recovered | Planet removed: completeness |
| --- | --- | --- | --- | --- | --- |
| 50 | 0.92 | 0/10 | 0% | 0/10 | 0% |
| 75 | 1.12 | 0/10 | 0% | 0/10 | 0% |
| 100 | 1.30 | 0/10 | 0% | 0/10 | 0% |
| 150 | 1.59 | 0/10 | 0% | 4/10 | 40% |
| 200 | 1.84 | 1/10 | 10% | 9/10 | 90% |
| 270 | 2.13 | 10/10 | 100% | 10/10 | 100% |
| 350 | 2.43 | 10/10 | 100% | 10/10 | 100% |
| 450 | 2.75 | 10/10 | 100% | 10/10 | 100% |
| 600 | 3.18 | 10/10 | 100% | 10/10 | 100% |

## Target, archive reference values and TESS light curve

| Field | Value (NASA Exoplanet Archive pscomppars) |
| --- | --- |
| Planet / host | pi Men c / HD 39091 (TIC 261136679) |
| RA, Dec (deg) | 84.29928, -80.46460 |
| Orbital period P0 (d) | 6.267823 |
| Transit depth | 0.026759 % = 267.59 ppm |
| Transit duration | 2.969 h = 0.123708 d |
| Rp (archive) / Rp/R* | 2.10728837 R_earth / 0.0171 |
| Stellar radius R* | 1.19 R_sun |
| T_eff / V mag | 5998.0 K / 5.65 mag |
| Discovery | Transiting Exoplanet Survey Satellite (TESS) (Transit) |

Evidence: [EV-INJ-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json) (archive row), [EV-INJ-0002](https://mast.stsci.edu/api/v0/invoke) (MAST product list), [EV-INJ-0003](https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits) (FITS light curve). Selected product: `mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits` (sector 89).

**Light-curve preparation**

- **Raw cadences:** 20745
- **After QUALITY==0 and finite-value cuts:** 20251
- **After 5-sigma MAD outlier clipping:** 20250
- **Baseline (d):** 28.806
- **Cadence (min):** 2.00
- **Scatter per 2-min cadence (ppm):** 170.5
- **Scatter of 1-hour bins (ppm):** 77.9
- **CROWDSAP / TESSMAG / TIMEDEL:** 0.99960339 / 5.10540009 / 0.0013888888888889 d

**PDCSAP_FLUX versus SAP_FLUX.** TESS SPOC light curves provide SAP_FLUX (simple aperture photometry) and PDCSAP_FLUX (pre-search data conditioning). PDCSAP removes instrumental systematics and crowding using cotrending basis vectors and includes a crowding correction, so it is the preferred product for transit searches. The CROWDSAP keyword gives the fraction of flux in the aperture from the target star; a value well below 1 means a bright blend dilutes the transit depth. QUALITY bit flags mark cadences affected by momentum dumps, scattered light and other anomalies. [ref](https://archive.stsci.edu/missions-and-data/tess)

**TESS SPOC light-curve products.** The TESS Science Processing Operations Center (SPOC) at NASA Ames reduces the raw pixel data into target pixel files and light curves. Each 2-minute cadence target gets a *_lc.fits file with TIME (BTJD = BJD - 2457000), SAP_FLUX, PDCSAP_FLUX, their errors and a QUALITY bitmask. The header records the TIC ID, sector, camera/CCD, TESS magnitude, stellar radius and crowding metrics; using the official SPOC product means the systematics correction is the one the TESS team validated. [ref](https://archive.stsci.edu/missions-and-data/tess)

## Baseline transit search with BLS

- **Period grid:** 405 periods from 5.500 to 6.999 d (frequency_factor=1.0)
- **Durations tried (h):** 1.9, 2.4, 2.9, 3.6, 4.3
- **Best period (d):** 6.267722 (archive 6.267823; difference -16 ppm)
- **BLS box depth (ppm):** 269.4 +/- 4.3 (archive 267.6; ratio 1.007)
- **Duration (h):** 2.88 (archive 2.97)
- **BLS power / depth SNR:** 1969.4 / 62.1
- **Mid-transit (BTJD):** 3719.8137
- **Rp from BLS depth / archive depth (R_earth):** 2.13 / 2.12 (archive 2.11)

**Top distinct BLS peaks**

| # | Period (d) | Power | Duration (h) | Depth (ppm) |
| --- | --- | --- | --- | --- |
| 1 | 6.26772 | 1969.4 | 2.88 | 269.4 |
| 2 | 5.80147 | 414.7 | 2.88 | 138.2 |
| 3 | 6.71835 | 330.1 | 4.42 | 99.1 |
| 4 | 6.93856 | 297.9 | 4.42 | 94.4 |
| 5 | 5.92407 | 296.0 | 3.65 | 100.4 |

**Period-alias check (P/2, P, 2P)**

| Harmonic | Period (d) | Box depth (ppm) | Depth SNR | Transits |
| --- | --- | --- | --- | --- |
| P_over_2 | 3.13386 | 156.0 | 47.9 | 9 |
| P | 6.26772 | 269.4 | 62.1 | 5 |
| P_times_2 | 12.53544 | 274.1 | 49.2 | 3 |

**Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. [ref](https://doi.org/10.1086/345520) [ref](https://www.astro.princeton.edu/~mrt/transits/)

**Period aliases and harmonics.** A transit train with true period P also fits (less well) at P/2, P/3, 2P, 3P and other rational multiples because some or all transits still line up. A blind BLS search can therefore return an alias. AstroScout checks the folded light curve at the best period and at P/2 and 2P, and reports the number of transits covered, so the alias structure is visible. Confirming a period requires the transits at the alias period to be absent or inconsistent with a constant depth. [ref](https://doi.org/10.1086/345520)

## Injection-recovery method (two calibrations)

The aim is to measure the **completeness** of the identical BLS search as a function of transit depth at the candidate period. Two complementary calibrations are run with the same depths, epochs, grid and recovery criterion:

- **Planet present** (curve A): the light curve is used as delivered, so the real pi Men c transits remain in every injected copy. Completeness measures the detectability of an *additional* transit train at P0 alongside the known planet.
- **Planet removed** (curve B): the real pi Men c transits are cut out of the light curve at the baseline BLS ephemeris (see the masking section below) before any injection. Completeness then measures the intrinsic, *planet-free* sensitivity of this light curve and search, i.e. the minimum detectable depth and planet radius at P0.

Because both runs use the same seed, each injected transit in curve B is at the same epoch t0 as its partner in curve A (paired design), so the difference between the curves is caused by the presence of the real planet and the mask, not by different random phases. The procedure for each injection is:

1. **Choose an epoch.** Draw a mid-transit epoch t0 uniformly in [0, P0) from `numpy.random.default_rng(42)`, so every injection lands at a different phase relative to the real transits (and, for curve B, relative to the masked transit windows).
2. **Inject a box transit.** Subtract a rectangular dip of depth d (one of 50, 75, 100, 150, 200, 270, 350, 450, 600 ppm), duration 0.123708 d (the archive duration 2.969 h), and period P0 = 6.267823 d from a copy of the cleaned PDCSAP flux (or of the planet-removed flux for curve B). Masked cadences are absent from the curve-B arrays, so injections never land in masked gaps.
3. **Re-run the identical search.** Evaluate `BoxLeastSquares.power` with the likelihood objective on the same precomputed grid (405 periods from 5.5 to 7.0 d x durations 1.9, 2.4, 2.9, 3.6, 4.3 h) and the same normalised errors.
4. **Apply the recovery criterion.** An injection counts as recovered when the best BLS period is within 1% of P0 **and** the best box depth is within 25% of the injected depth. The depth tolerance allows for the fact that the injected duration (0.1237 d) falls between trial durations (0.12 and 0.15 d) and for noise.
5. **Measure completeness.** For each depth, completeness = recovered / n_injections, with binomial uncertainty sqrt(p(1-p)/n) (zero at p = 0 or 1 by construction). The depths at 50% and 90% completeness are found by linear interpolation between adjacent depth-grid points (reported as upper bounds if already reached at the shallowest depth tested, or as lower limits if never reached), and converted to planet radii with Rp = R* sqrt(depth), R* = 1.19 R_sun, 1 R_sun = 109.076 R_earth.

**Box Least Squares (BLS) period search.** BLS fits a periodic train of rectangular dips (a 'box') to a light curve over a grid of trial periods and durations, and returns the period/duration/epoch that minimises the chi-square (maximises the signal-to-noise). It is the standard blind transit search because it is fast and close to optimal for the sharp, short dips produced by transiting planets. The returned depth is the box depth, not the true planet-to-star radius ratio: limb darkening, exposure smearing and any crowding dilution must be modelled or corrected before converting depth to Rp/R*. [ref](https://doi.org/10.1086/345520) [ref](https://www.astro.princeton.edu/~mrt/transits/)

**Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. [ref](https://doi.org/10.1086/340977)

**Limb darkening.** Stellar disks are brighter at the centre than at the limb; a transiting planet therefore produces a rounded-bottom dip whose depth and shape depend on wavelength and impact parameter. BLS uses a box, which underestimates the true (Rp/R*)^2 slightly and ignores ingress/egress shape. For precision radii and transit timing one fits a Mandel & Agol (2002) model with quadratic limb-darkening coefficients; AstroScout's quick-look depths are therefore lower bounds/approximations and are labelled as such. [ref](https://doi.org/10.1086/340977)

Computed evidence, planet present: [EV-INJ-0004](https://archive.stsci.edu/missions-and-data/tess) (per-injection CSV table), [EV-INJ-0005](https://archive.stsci.edu/missions-and-data/tess) (completeness summary JSON). Planet removed: [EV-INJ-0006](https://archive.stsci.edu/missions-and-data/tess) (per-injection CSV table), [EV-INJ-0007](https://archive.stsci.edu/missions-and-data/tess) (completeness summary JSON with mask statistics).

## Planet-present results (additional transit train at P0 alongside pi Men c)

Light curve as delivered (20250 clean cadences; the real pi Men c transits at 267.6 ppm remain). Seed 42, 10 injections per depth, P0 = 6.267823 d, duration 0.123708 d (2.969 h), local BLS grid 5.5-7.0 d (405 periods).

| Injected depth (ppm) | Rp (R_earth) | Injections | Recovered | Completeness | Mean recovered depth (ppm) | Mean BLS SNR |
| --- | --- | --- | --- | --- | --- | --- |
| 50 | 0.92 | 10 | 0 | 0% | 268.4 | 61.9 |
| 75 | 1.12 | 10 | 0 | 0% | 267.9 | 61.8 |
| 100 | 1.30 | 10 | 0 | 0% | 267.5 | 61.6 |
| 150 | 1.59 | 10 | 0 | 0% | 266.4 | 61.4 |
| 200 | 1.84 | 10 | 1 | 10% +/- 9 pp | 261.6 | 61.5 |
| 270 | 2.13 | 10 | 10 | 100% | 274.2 | 63.3 |
| 350 | 2.43 | 10 | 10 | 100% | 327.6 | 72.5 |
| 450 | 2.75 | 10 | 10 | 100% | 436.8 | 99.4 |
| 600 | 3.18 | 10 | 10 | 100% | 588.0 | 130.4 |

*Completeness error is the binomial standard error sqrt(p(1-p)/n); it is shown as 0 for p = 0 or 1 (see the rule-of-three caveat below). Rp is the planet radius corresponding to the injected depth for R* = 1.19 R_sun.*

**Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. [ref](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html)

**Signal-to-noise of a transit detection.** The detection SNR combines the depth d, the number of in-transit cadences N_in and the per-cadence photometric scatter sigma: SNR ~ d / sigma * sqrt(N_in) (with red-noise and systematics reducing the effective value). A BLS SNR above ~7-10 is a useful threshold for follow-up, but SNR alone does not prove a planet: eclipsing binaries, blends and instrumental systematics routinely produce high-SNR dips. Vetting diagnostics (odd-even, secondary eclipse, centroid, shape) are what separate planets from false positives. [ref](https://doi.org/10.1086/345520)

**Reading the mean recovered depth column.** The light curve already contains pi Men c at 267.6 ppm. At injected depths of 50-150 ppm the BLS search therefore still recovers a depth close to 268 ppm: it has found the real planet, not the shallower injection, and the depth criterion correctly counts the injection as not recovered. From 270 ppm upward the injected signal matches or dominates the real one and completeness jumps to near unity. Curve A therefore measures the depth at which an additional transit train at P0 becomes at least as detectable as the real planet, and confirms that a pi Men c-depth signal is recovered in essentially every injection.

## Planet-removed light curve (masking the real planet)

To obtain a planet-free sensitivity curve, the real planet's transits are removed from the cleaned light curve before injection. **Mask rule:** using the baseline BLS ephemeris (P = 6.267722 d, t0 = 1.676000 d relative to the first clean cadence) and the archive transit duration 0.123708 d, every cadence satisfying `|phase x P| <= duration/2 + 1.5 x cadence` is removed from the TIME, PDCSAP_FLUX and PDCSAP_FLUX_ERR arrays (cadence = 0.0013889 d, margin = 0.002083 d, half-window = 0.063938 d, full window = 0.127875 d). Removed cadences are absent from the arrays, so no injection can land in a masked gap; the BLS helpers also drop non-finite cadences defensively.

- **Cadences before masking:** 20250
- **Cadences masked:** 459 (2.27% of the light curve)
- **Cadences after masking:** 19791
- **Transit windows in data span:** 5
- **Mask half-window / full window (d):** 0.063938 / 0.127875
- **Margin (1.5 x cadence) (d):** 0.002083
- **Baseline before / after (d):** 28.806 / 28.806
- **RMS scatter before / after (ppm):** 170.5 / 165.9

**What remains in the planet-removed light curve.** Re-running the same local BLS search on the masked light curve no longer finds pi Men c at P0. The strongest peak is P = 6.7183 d, box duration 4.42 h, depth 105.2 +/- 3.9 ppm (formal depth SNR 26.9), followed by 6.9386 d (depth 100.4 ppm, BLS power 337.5), 6.5076 d (depth 98.8 ppm, BLS power 326.7). This ~100 ppm, ~4.4 h feature was already the third-strongest peak in the baseline search (power 330.1 vs 1969.4 for the planet); it is correlated noise / a residual systematic in the PDCSAP light curve, not a planet, and it becomes the limiting background for shallow injections once the real planet is removed.

**Caveats of masking.** Removing the transit windows deletes 2.27% of the cadences, which slightly reduces the effective in-transit coverage and SNR of the light curve relative to an ideal planet-free observation; the mask is tied to the baseline BLS ephemeris and archive duration, so any baseline variation correlated with transit times is removed too; and the sector's correlated noise and systematics remain. The planet-removed light curve is a calibration construct, not a physical planet-free star.

## Planet-removed results (planet-free sensitivity)

Transit-masked light curve (19791 cadences; 459 removed, 2.27%). Seed 42, 10 injections per depth (same t0 epochs as the planet-present run), P0 = 6.267823 d, duration 0.123708 d, local BLS grid 5.5-7.0 d (405 periods).

| Injected depth (ppm) | Rp (R_earth) | Injections | Recovered | Completeness | Mean recovered depth (ppm) | Mean BLS SNR |
| --- | --- | --- | --- | --- | --- | --- |
| 50 | 0.92 | 10 | 0 | 0% | 107.0 | 27.3 |
| 75 | 1.12 | 10 | 0 | 0% | 105.3 | 27.2 |
| 100 | 1.30 | 10 | 0 | 0% | 119.8 | 30.0 |
| 150 | 1.59 | 10 | 4 | 40% +/- 15 pp | 135.2 | 31.0 |
| 200 | 1.84 | 10 | 9 | 90% +/- 9 pp | 189.2 | 40.8 |
| 270 | 2.13 | 10 | 10 | 100% | 269.9 | 58.7 |
| 350 | 2.43 | 10 | 10 | 100% | 333.6 | 73.8 |
| 450 | 2.75 | 10 | 10 | 100% | 441.6 | 96.6 |
| 600 | 3.18 | 10 | 10 | 100% | 594.0 | 131.7 |

*Completeness error is the binomial standard error sqrt(p(1-p)/n). Rp is the planet radius corresponding to the injected depth for R* = 1.19 R_sun.*

**Reading the planet-removed curve.** At injected depths of 50-100 ppm the search does not recover the injection: the mean recovered depth is 107-120 ppm and the recovered period is near the residual peak at 6.718 d, i.e. BLS locks onto the correlated-noise/systematic feature that dominates the masked light curve. At 150 ppm the injection at P0 wins in 4/10 injections, at 200 ppm in 9/10, at 270 ppm in 10/10, and at 350, 450 and 600 ppm in 10/10, 10/10 and 10/10 injections. The real pi Men c depth (270 ppm bin) lies at 100% completeness on this planet-free curve (interpolated 100% at the archive depth 267.6 ppm and 100% at the BLS depth 269.4 ppm).

## Completeness thresholds and calibrated sensitivity

| Quantity | Planet present (additional transit train at P0) | Planet removed (planet-free sensitivity) |
| --- | --- | --- |
| 50% completeness depth | 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm) | 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm) |
| 90% completeness depth | 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm) | 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm) |
| 50% completeness radius Rp (R_earth) | 1.97 | 1.64 |
| 90% completeness radius Rp (R_earth) | 2.10 | 1.84 |
| Real planet depth (archive / BLS) | 267.59 ppm / 269.39 ppm | 267.59 ppm / 269.39 ppm |
| Real planet radius (archive / from BLS depth) | 2.11 / 2.13 R_earth | 2.11 / 2.13 R_earth |
| Recovery at the 270 ppm depth bin | 10/10 = 100% | 10/10 = 100% |
| Interpolated completeness at archive depth | 97% | 100% |
| Interpolated completeness at BLS depth | 99% | 100% |
| Mask / light-curve state | As delivered (20250 cadences) | 459 cadences (2.27%) masked; 19791 remain |

![Injection-recovery completeness curves: planet present and planet removed](artifacts/completeness_curve.png)

*Figure: completeness versus injected transit depth (bottom axis) and corresponding planet radius for R* = 1.19 R_sun (top axis). Left: planet present (light curve as delivered; the real pi Men c transits remain, so the curve measures an additional transit train at P0). Right: planet removed (transit-masked light curve, 459 cadences or 2.27% removed; planet-free sensitivity). Error bars are binomial standard errors; dashed horizontal lines mark 50% and 90% completeness; dotted vertical lines mark the interpolated thresholds; the green dash-dotted line marks the recovered pi Men c depth.*

## Period-dependence probe (planet present; indicative only)

3 injections per cell on the planet-present light curve, seed 42, duration 0.123708 d, local grid P*(1 +/- 10%), same recovery criterion.

| Injected period (d) | 150 ppm (Rp = 1.59 R_earth) | 300 ppm (Rp = 2.25 R_earth) | 450 ppm (Rp = 2.75 R_earth) |
| --- | --- | --- | --- |
| 3.000 | 1/3 (33%) | 3/3 (100%) | 3/3 (100%) |
| 6.268 | 0/3 (0%) | 3/3 (100%) | 3/3 (100%) |
| 10.000 | 0/3 (0%) | 2/3 (67%) | 3/3 (100%) |

Cells show recovered / injections (completeness). The probe is deliberately small: 3 injections per cell quantise completeness in steps of 33 percentage points. The main completeness curves above are calibrated at P0 = 6.267823 d only. Evidence: [EV-INJ-0008](https://archive.stsci.edu/missions-and-data/tess).

## Interpretation for astronomers

- **What the baseline detection means.** The local BLS search recovers pi Men c in the unmodified sector 89 light curve at P = 6.267722 d with box depth 269.4 +/- 4.3 ppm and depth SNR 62.1, in agreement with the archive period (-16 ppm) and depth (101% of archive).
- **Planet present: detectability of an additional transit train at P0.** With 10 injections per depth, the planet-present search is 50% complete at 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm) and 90% complete at 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm); in planet-radius terms (R* = 1.19 R_sun) this is roughly 1.97 R_earth at 50% completeness and 2.10 R_earth at 90% completeness for an additional transit train of duration 2.969 h at P = 6.2678 d.
- **Planet removed: intrinsic, planet-free sensitivity.** After masking the real planet (459 cadences, 2.27% of the light curve), the intrinsic planet-free sensitivity is 50% complete at 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm) and 90% complete at 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm). Removing the planet therefore improves the 50% completeness depth from 231.1 ppm (Rp = 1.97 R_earth) to 160.0 ppm (Rp = 1.64 R_earth) and the 90% depth from 262.2 ppm (Rp = 2.10 R_earth) to 200.0 ppm (Rp = 1.84 R_earth). The improvement is limited by the sector's real correlated noise: once the planet is masked, the strongest remaining BLS peak is a ~105 ppm, 4.4 h feature at P ~ 6.72 d (formal SNR 27), so 50-100 ppm injections are still lost to that background. The planet-free curve is the appropriate sensitivity limit for this light curve and search; the planet-present curve is the appropriate statement about how detectable a second, co-periodic transit signal would be alongside pi Men c.
- **Where the real planet sits.** pi Men c (archive depth 267.6 ppm, Rp = 2.11 R_earth; BLS depth 269.4 ppm, Rp = 2.13 R_earth) lies at the 10/10 = 100% completeness point of the 270 ppm bin on the planet-present curve and 10/10 = 100% on the planet-removed curve. Its SNR 62 detection is therefore a high-completeness detection, not a marginal one: had the planet been any shallower than roughly 262 ppm the planet-present recovery rate would have started to drop.
- **Shape of the completeness curves.** Both transitions are steep because the tested depth grid is coarse near the 50% and 90% thresholds and, in the planet-present case, because the real 270 ppm planet stays in the light curve. Interpolated thresholds depend on the adjacent grid points and inherit the binomial noise of 10 injections per depth (up to ~16 percentage points at p = 0.5).
- **Period dependence.** The small probe (3 injections per cell, planet present) shows recovery counts P=3.000 d, 150 ppm: 1/3; P=3.000 d, 300 ppm: 3/3; P=3.000 d, 450 ppm: 3/3; P=6.268 d, 150 ppm: 0/3; P=6.268 d, 300 ppm: 3/3; P=6.268 d, 450 ppm: 3/3; P=10.000 d, 150 ppm: 0/3; P=10.000 d, 300 ppm: 2/3; P=10.000 d, 450 ppm: 3/3; longer periods have fewer transits in the sector and the 3.0 d window contains the real planet's P/2 alias at 3.134 d, so completeness is not strictly period-independent. A survey-level completeness function would require a full period x depth injection grid over many sectors.

## Limitations and caveats

- Single TESS sector (sector 89, 28.8 d baseline): both completeness curves are calibrated for this sector's noise, gaps and systematics; other sectors or a multi-sector light curve may differ.
- The main completeness curves are calibrated at one period only (P0 = 6.267823 d, the archive period of pi Men c) and one injected duration (0.1237 d, the archive duration). The period probe is coarse (3 injections per cell, planet present only) and indicative only.
- PLANET PRESENT: the real pi Men c transit signal (267.6 ppm) remains in the light curve for every injection. At injected depths below ~200 ppm the BLS search usually recovers the real planet rather than the injection, so low-depth completeness reflects competition with the real signal and is not the sensitivity to an independent co-periodic second planet.
- PLANET REMOVED: masking removes 459 cadences (2.27% of the light curve) within +/-0.063938 d of the baseline BLS mid-transit times, which slightly reduces the effective in-transit coverage and SNR relative to an ideal planet-free observation; the mask is tied to the baseline BLS ephemeris and archive duration and also removes any baseline variation correlated with transit times.
- PLANET REMOVED: the transit-masked light curve still contains the sector's real correlated noise and systematics. The strongest residual BLS peak is a ~105 ppm, 4.4 h feature at P ~ 6.72 d (formal SNR 27), which limits recovery of 50-100 ppm injections; the planet-free thresholds are therefore set by the real noise background of this sector, not by an idealised white-noise floor.
- Injections are rectangular boxes with no limb darkening, ingress/egress or exposure smearing; a real limb-darkened transit with the same (Rp/R*)^2 has a slightly different shape and BLS box depth, so the depth-to-radius conversion Rp = R* sqrt(depth) is approximate (box-model caveat).
- Fixed seed (42) and finite injections (10 per depth): completeness has binomial noise of up to ~16 percentage points at p = 0.5. Bins with 0/n or n/n have zero binomial error by construction, but the 95% confidence interval there is roughly 0-30% (rule of three) and 70-100% respectively; a different seed would shift individual bins by a count or two, and linear interpolation between grid points does not add uncertainty from the coarse grid spacing.
- Correlated noise already present in the real light curve is retained by construction, but the injection itself adds only a white box signal; the experiment does not add extra red noise or astrophysical variability beyond what the sector contains.
- Recovery is defined only by period agreement (<1%) and depth agreement (<25%) with the injection. The experiment does not calibrate false-alarm rates, period-alias rejection or vetting (odd-even, secondary eclipse, centroid) beyond this criterion, and the local search window does not test unrelated periods.
- Archive reference values (period, depth, duration, stellar radius) are literature composites and may change; the retrieved values are stored as evidence with their retrieval timestamps.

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
| Injection-recovery calibration of the BLS transit search: completeness as a function of transit depth and period for the actual TESS light curve | Kovacs et al. 2002 ([10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802)); Ricker et al. 2015 ([10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)); Hippke & Heller 2019 ([10.1051/0004-6361/201834672](https://doi.org/10.1051/0004-6361/201834672)) |
| Calibrated sensitivity / minimum detectable planet radius at the period of pi Men c, and where the recovered signal sits on the completeness curve | Huang et al. 2018 ([10.3847/2041-8213/aaef91](https://doi.org/10.3847/2041-8213/aaef91)); Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)); Kovacs et al. 2002 ([10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802)) |
| Transit depth to Rp/R* conversion and its box-model / limb-darkening caveats | Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |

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

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/injection_recovery/20261221T190251Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/injection_recovery/run.py` (live; uses the HTTP cache when present). Optional: `--n-injections N`, `--seed 42`, `--run-id ID`, `--no-console`.
- `python projects/injection_recovery/run.py --offline` reuses the cached HTTP responses without network access.
- `python -m pytest projects/injection_recovery/tests -q` runs the synthetic unit tests (BLS recovery, completeness interpolation, depth-to-radius, cleaning, deterministic seeding, transit masking, NaN-filtering BLS helpers, planet-removed driver, plotting, optional cached real-data parse).
- `python scripts/replay_run.py --project injection_recovery` re-executes this run from the stored raw evidence and compares results.json field by field (default parameters n_injections=10, seed=42).
- `python scripts/verify_evidence.py --project injection_recovery` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-INJ-0001 — NASA Exoplanet Archive (pscomppars) lists pi Men c around HD 39091 as a confirmed transiting planet: P = 6.267823 d, transit depth = 0.026759 % (= 267.59 ppm), duration = 2.969 h, Rp = 2.10728837 R_earth, stellar radius = 1.19 R_sun.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='pi Men c'"}`
- **Retrieved (UTC):** 2026-12-21T19:02:52Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0001_sync.bin` · 420 bytes · `unknown`
- **SHA-256:** `b92df1c67b9d2476b52b94ec38f80caa5027920453da3f3ff42b85994976e416`
- **Excerpt from the raw response:** `{"pl_name": "pi Men c", "hostname": "HD 39091", "ra": 84.2992798, "dec": -80.4646041, "pl_orbper": 6.267823, "pl_trandep": 0.026759, "pl_trandur": 2.969, "pl_rade": 2.10728837, "pl_ratror": 0.0171, "pl_tranmid": 2458325.5041, "sy_pnum": 3, "st_rad": 1.19, "st_teff": 5998.0, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)", "discoverymethod": "Transit", "sy_vmag": 5.65}`
- **Interpretation (why this is evidence):** This is the ground-truth row that defines the injection-recovery experiment: the archive period P0 sets the period of the injected transits and the local BLS search window, the archive transit duration sets the width of the injected box (and the transit-masking window), and the stellar radius converts injected depths into planet radii. The archive depth is the reference against which the recovered depth and the completeness curves are placed.
- **Caveats:** Archive parameters are literature composite values and can change as new analyses are published; the depth is reported in percent in pscomppars (0.026759 % = 267.59 ppm), not ppm.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json>

### EV-INJ-0002 — MAST CAOM returns 50 TESS time-series products for TIC 261136679, of which 24 are SPOC 2-minute light curves; selected mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits (sector 89).

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max", "filters": [{"paramName": "obs_collection", "values": ["TESS"]}, {"paramName": "target_name", "values": ["261136679"]}, {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:02:53Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0002_invoke.bin` · 16,820 bytes · `unknown`
- **SHA-256:** `45f100037f8fe75004d8db93818a9ae23bedf60f9e864db4c366d55f9ec5f9c2`
- **Excerpt from the raw response:** `[{"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60717.63625011574, "t_max": 60746.443794467596, "target_name": "261136679", "obs_id": "tess2025042113628-s0089-0000000261136679-0286-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2023153011303-s0066-0000000261136679-0260-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 60097.173916099535, "t_max": 60125.92817840278, "target_name": "261136679", "obs_id": "tess2023153011303-s0066-0000000261136679-0260-s"}, {"t_exptime": 120, "obs_collection": "TESS", "provenance_name": "SPOC", "dataURL": "mast:TESS/product/tess2019169103026-s0013-0000000261136679-0146-s_lc.fits", "dataproduct_type": "timeseries", "t_min": 58653.42048966435, "t_max": 58681.85789472222, "target_name": "261136679", "obs_id": "tess2019169103026-s0013-0000000261136679-0146-s"}]`
- **Interpretation (why this is evidence):** The MAST CAOM query is the authoritative index of TESS products. Filtering to provenance_name='SPOC' and 2-minute cadence (*_lc.fits, t_exptime=120 s) selects the official pipeline light curve. Choosing the sector with the longest baseline maximises the number of transits covered, which improves period recovery and gives the injection-recovery experiment the deepest and most representative noise realisation available.
- **Caveats:** A single TESS sector spans ~27-29 days and covers only ~4-5 transits of pi Men c, so the completeness curves are calibrated for this one sector's baseline and noise; other sectors may have different systematics and scattered-light behaviour.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20261136679>

### EV-INJ-0003 — Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC 261136679, sector 89: 20745 cadences, TESSMAG=5.10540009, CROWDSAP=0.99960339, TIMEDEL=0.0013888888888889 d.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Request URL (before redirects):** <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Exact query / download URL:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>
- **Query parameters:** `{"dataURL": "mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits", "download_url": "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits"}`
- **Retrieved (UTC):** 2026-12-21T19:02:54Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0003_tess2025042113628-s0089-0000000261136679-0286-s_lc.fits` · 2,105,280 bytes · `unknown`
- **SHA-256:** `a0689ac12981247a4a33f98fc791fbdd0e599f6acda9277a841bb3a4d06ab08e`
- **Excerpt from the raw response:** `{"TICID": 261136679, "SECTOR": 89, "CAMERA": 4, "CCD": 4, "TESSMAG": 5.10540009, "TEFF": 5992.10009766, "RADIUS": 1.14889002, "RA_OBJ": 84.3043197360584, "DEC_OBJ": -80.4691197969941, "CROWDSAP": 0.99960339, "FLFRCSAP": 0.9798857, "TIMEDEL": 0.0013888888888889, "TSTART": 3718.137050854029, "TSTOP": 3746.944595207644, "EXPOSURE": 22.815575311396, "OBJECT": "TIC 261136679", "ORIGIN": "NASA/Ames", "CREATOR": "101255 LightCurveExporterPipelineModule", "PROCVER": "spoc-5.0.116-20250307", "DATA_REL": 123}`
- **Interpretation (why this is evidence):** This FITS file is the observational substrate of the whole experiment: TIME (BTJD), PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s) and QUALITY flags. Synthetic transits are added to a copy of the cleaned PDCSAP flux (with the real planet present, and with its transits masked for the planet-removed calibration), so the measured completeness reflects this exact photometric noise and sampling. CROWDSAP near 1 means the aperture is dominated by the target, so the PDCSAP depth is not strongly diluted by blends.
- **Caveats:** PDCSAP_FLUX is already corrected for crowding and instrumental systematics by the SPOC pipeline; injection-recovery on PDCSAP therefore calibrates the search on the delivered product, not on raw aperture photometry. Correlated noise already present in the light curve is retained in every injection, but no extra correlated noise is added by the injection itself.
- **Links:** <https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0089/0000/0002/6113/6679/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits> · <https://www.stsci.edu/tess> · <https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess2025042113628-s0089-0000000261136679-0286-s_lc.fits>

### EV-INJ-0004 — [Planet present] Injection-recovery table for the TESS sector 89 light curve of TIC 261136679 as delivered: 90 synthetic box transits (9 depths x 10 random epochs, seed 42) at P = 6.267823 d, duration = 0.123708 d, injected alongside the real pi Men c transits; recovered by the identical local BLS search; 50% completeness at 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm); 90% completeness at 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm).

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_present", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d", "durations_days": [0.08, 0.1, 0.12, 0.15, 0.18], "frequency_factor": 1.0, "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25"}`
- **Retrieved (UTC):** 2026-12-21T19:03:00Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0004_injection_recovery_table.csv` · 7,642 bytes · `unknown`
- **SHA-256:** `a366015e1b93f52f9d19616fb5f599e1b7cf4d70f00a79d21d5929cc016ceb3e`
- **Excerpt from the raw response:** `depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered
50.0,4.851019522128183,6.267721575421127,268.4955559699518,61.88356514136322,False
50.0,2.750812378882028,6.267721575421127,268.3673416162058,61.854013958352255,False
50.0,5.381539790172721,6.267721575421127,268.49548865731543,61.88354962696894,False`
- **Interpretation (why this is evidence):** This table is the per-injection evidence for the PLANET-PRESENT calibration: one row per injection with the injected depth, the random mid-transit epoch t0 (days relative to the first clean cadence), the BLS-recovered period P_rec, the BLS box depth, the BLS depth SNR and the recovery flag. The real pi Men c signal remains in the light curve, so the table measures detectability of an additional transit train at P0 alongside the known planet. Completeness at each depth is the fraction of rows with recovered=True, so any reader can recompute the completeness curve, the binomial errors and the interpolated 50%/90% thresholds from the raw CSV bytes, which are stored verbatim and hashed.
- **Caveats:** The real pi Men c transits (267.6 ppm) are present in every injection. At injected depths well below 270 ppm the BLS search therefore usually locks onto the real planet (recovered depth near 268 ppm) rather than the injection, which the depth criterion counts as not recovered; this is visible in the mean recovered depth column. The table is deterministic for the fixed seed 42 and n_injections, but a different seed would give different random epochs and slightly different binomial counts.
- **Links:** 

### EV-INJ-0005 — [Planet present] Completeness summary for the injection-recovery experiment on TIC 261136679 (sector 89): 50% completeness at 231.1 ppm (Rp = 1.97 R_earth; interpolated between 200 and 270 ppm); 90% completeness at 262.2 ppm (Rp = 2.10 R_earth; interpolated between 200 and 270 ppm); the real 270 ppm bin is recovered in 10/10 injections.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_present", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "stellar_radius_rsun": 1.19, "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d"}`
- **Retrieved (UTC):** 2026-12-21T19:03:00Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0005_injection_completeness_summary.json` · 5,157 bytes · `unknown`
- **SHA-256:** `eb45fbf9bb69bf9812c986df7d9833ed85cf0cff3367505bc436a7d83451d49a`
- **Excerpt from the raw response:** `{
  "curve": "planet_present",
  "period_days": 6.267823,
  "duration_days": 0.12370833333333332,
  "stellar_radius_rsun": 1.19,
  "seed": 42,
  "n_injections": 10,
  "depths_ppm": [
    50.0,
    75.0,
    100.0,
    150.0,
    200.0,
    270.0,
    350.0,
    450.0,
    600.0
  ],
  "period_grid_days": [
    5.5,
    7.0
  ],
  "n_periods_searched": 405,
  "durations_days": [
    0.08,
    0.1,
    0.12,
    0.15,
    0.18
  ],
  "frequency_factor": 1.0,
  "recovery_criterion": {
    "period_tol_relative": 0.01,
    "depth_tol_relative": 0.25,
    "definition": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25"
  },
  "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
  "completeness_table": [
    {
      "depth_inj_ppm": 50.0,
      "n": 10,
      "n_recovered": 0,
      "completeness": 0.0,
      "completeness_err": 0.0,
      "mean_depth_rec_ppm": 268.436966428648,
      "median_depth_rec_ppm": 268.4930790080892,
      "mean_snr": 61.870061269082065,
      "rp_over_rs": 0.007071067811865475,
      "rp_rearth": 0.9178277132499758
    },
    {
      "depth_inj_ppm": 75.0,
      "n": 10,
      "n_recovered": 0,
      "comp`
- **Interpretation (why this is evidence):** The summary JSON condenses the planet-present per-injection table into the completeness curve (n, recovered, completeness, binomial error, mean recovered depth and SNR, planet radius per depth), the interpolated 50% and 90% completeness thresholds with their radius conversions, and the position of the real planet on the curve. It is the machine-readable companion to the CSV table and is embedded verbatim in the run directory.
- **Caveats:** Binomial errors sqrt(p(1-p)/n) are 0 at p=0 or p=1 by construction; with n=10 the 95% confidence interval is not zero there (rule of three: 0/10 is consistent with up to ~30% true completeness and 10/10 with a true completeness as low as ~70%). Linear interpolation between depth grid points does not add uncertainty from the coarse grid spacing.
- **Links:** 

### EV-INJ-0006 — [Planet removed] Injection-recovery table for the transit-masked TESS sector 89 light curve of TIC 261136679 (459 cadences, 2.27%, masked within +/-0.063938 d of the baseline BLS mid-transit times): 90 synthetic box transits (9 depths x 10 random epochs, seed 42) at P = 6.267823 d, duration = 0.123708 d; recovered by the identical local BLS search; 50% completeness at 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm); 90% completeness at 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm).

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_removed", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "mask_rule": "remove cadences with |phase x period| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times", "mask_period_days": 6.267721575421127, "mask_t0_days": 1.6760000000000002, "mask_margin_factor": 1.5, "mask_half_window_days": 0.06393754301179311, "n_masked": 459, "n_after": 19791, "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d", "durations_days": [0.08, 0.1, 0.12, 0.15, 0.18], "frequency_factor": 1.0, "recovery_criterion": "|P_rec - P_i…`
- **Retrieved (UTC):** 2026-12-21T19:03:08Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0006_injection_recovery_table_planet_removed.csv` · 7,659 bytes · `unknown`
- **SHA-256:** `ed29d6230067f896cd1154488ff95f01def60f851797a19af4ca89155a85ffd3`
- **Excerpt from the raw response:** `depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered
50.0,4.851019522128183,6.718345660026946,104.2896666795853,26.664822652800307,False
50.0,2.750812378882028,6.718345660026946,104.1577159215282,26.63108543151543,False
50.0,5.381539790172721,6.735797077648158,109.18907937969823,27.89193837840135,False`
- **Interpretation (why this is evidence):** This table is the per-injection evidence for the PLANET-REMOVED (planet-free sensitivity) calibration: one row per injection into the transit-masked light curve with the injected depth, the random mid-transit epoch t0 (days relative to the first clean cadence; identical to the planet-present epochs for the same seed), the BLS-recovered period P_rec, the BLS box depth, the BLS depth SNR and the recovery flag. Because the real pi Men c transits have been cut out and no injection lands in a masked gap, the recovered depth reflects the injected transit alone, so this table gives the intrinsic sensitivity of the search in this light curve.
- **Caveats:** The mask removes 2.27% of the cadences, slightly reducing the effective baseline coverage and SNR. The planet-removed light curve still contains the sector's correlated noise and systematics: at injected depths of 50-100 ppm the BLS search locks onto a residual ~100 ppm feature at P ~ 6.72 d (the strongest peak of the masked light curve) rather than the injection, so those depths are counted as not recovered. The table is deterministic for the fixed seed 42 and n_injections.
- **Links:** 

### EV-INJ-0007 — [Planet removed] Completeness summary for the transit-masked TIC 261136679 (sector 89) light curve: 50% completeness at 160.0 ppm (Rp = 1.64 R_earth; interpolated between 150 and 200 ppm); 90% completeness at 200.0 ppm (Rp = 1.84 R_earth; interpolated between 150 and 200 ppm); real planet depth bin recovered in 10/10 injections.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_removed", "seed": 42, "n_injections": 10, "period_days": 6.267823, "duration_days": 0.12370833333333332, "depths_ppm": [50, 75, 100, 150, 200, 270, 350, 450, 600], "stellar_radius_rsun": 1.19, "mask_rule": "remove cadences with |phase x period| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times", "n_masked": 459, "n_after": 19791, "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d"}`
- **Retrieved (UTC):** 2026-12-21T19:03:08Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0007_injection_completeness_summary_planet_removed.json` · 5,993 bytes · `unknown`
- **SHA-256:** `256b3363767563c67b4020069f5820915840d6dc3b906433ef09b36a8600099a`
- **Excerpt from the raw response:** `{
  "curve": "planet_removed",
  "period_days": 6.267823,
  "duration_days": 0.12370833333333332,
  "stellar_radius_rsun": 1.19,
  "seed": 42,
  "n_injections": 10,
  "depths_ppm": [
    50.0,
    75.0,
    100.0,
    150.0,
    200.0,
    270.0,
    350.0,
    450.0,
    600.0
  ],
  "period_grid_days": [
    5.5,
    7.0
  ],
  "n_periods_searched": 405,
  "durations_days": [
    0.08,
    0.1,
    0.12,
    0.15,
    0.18
  ],
  "frequency_factor": 1.0,
  "recovery_criterion": {
    "period_tol_relative": 0.01,
    "depth_tol_relative": 0.25,
    "definition": "|P_rec - P_inj|/P_inj < 0.01 AND |depth_rec - depth_inj|/depth_inj < 0.25"
  },
  "bls": "astropy BoxLeastSquares likelihood objective, local period grid 5.5-7.0 d",
  "mask": {
    "rule": "remove cadences with |phase x period| <= duration/2 + 1.5 x cadence = 0.063938 d around the baseline BLS mid-transit times",
    "period_days": 6.267721575421127,
    "t0_days": 1.6760000000000002,
    "duration_days": 0.12370833333333332,
    "cadence_days": 0.0013889175634176354,
    "margin_factor": 1.5,
    "margin_days": 0.002083376345126453,
    "half_window_days": 0.06393754301179311,
    "window_days": 0.12787508602358622,
   `
- **Interpretation (why this is evidence):** The planet-removed summary JSON condenses the masked-light-curve per-injection table into the planet-free completeness curve (n, recovered, completeness, binomial error, mean recovered depth and SNR, planet radius per depth), the interpolated 50% and 90% completeness thresholds with their radius conversions, the exact transit-masking rule and mask statistics, and the position of the real pi Men c depth on this curve for reference. It is the machine-readable companion to the planet-removed CSV table.
- **Caveats:** Binomial errors sqrt(p(1-p)/n) are 0 at p=0 or p=1 by construction; with n=10 the 95% confidence interval is not zero there (rule of three). Linear interpolation between depth grid points does not add uncertainty from the coarse grid spacing. The planet-removed curve calibrates this sector's masked light curve, not an idealised planet-free star.
- **Links:** 

### EV-INJ-0008 — Period-dependence probe (planet present) for TIC 261136679 (sector 89): 27 injections at periods 3.000, 6.268, 10.000 d x depths 150, 300, 450 ppm x 3 injections (seed 42): P=3.000 d, 150 ppm: 1/3; P=3.000 d, 300 ppm: 3/3; P=3.000 d, 450 ppm: 3/3; P=6.268 d, 150 ppm: 0/3; P=6.268 d, 300 ppm: 3/3; P=6.268 d, 450 ppm: 3/3; P=10.000 d, 150 ppm: 0/3; P=10.000 d, 300 ppm: 2/3; P=10.000 d, 450 ppm: 3/3.

- **Source:** TESS Science Processing Operations Center (SPOC) light curves — Jenkins, J. M. et al. 2016, SPIE 9913, 99133E (TESS Science Processing Operations Center)
- **Citations for this data/source:** [Jenkins et al. 2016](https://doi.org/10.1117/12.2233418); [Stumpe et al. 2012](https://doi.org/10.1086/667698); [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://archive.stsci.edu/missions-and-data/tess>
- **Query parameters:** `{"curve": "planet_present", "seed": 42, "n_injections": 3, "probe_periods_days": [3.0, 6.267823, 10.0], "depths_ppm": [150, 300, 450], "duration_days": 0.12370833333333332, "half_width_frac": 0.1, "durations_days": [0.08, 0.1, 0.12, 0.15, 0.18], "bls": "astropy BoxLeastSquares likelihood objective, local period grid P*(1 +/- 0.10)", "recovery_criterion": "|P_rec - P_inj|/P_inj < 0.01 and |depth_rec - depth_inj|/depth_inj < 0.25"}`
- **Retrieved (UTC):** 2026-12-21T19:03:10Z
- **Raw response (byte-exact copy):** `runs/injection_recovery/20261221T190251Z/evidence_raw/EV-INJ-0008_injection_period_probe_table.csv` · 2,512 bytes · `unknown`
- **SHA-256:** `a0b3f4161dcf5868fac3bee499ac957b7325fc127c4a1c6ec5f4a4a031b70289`
- **Excerpt from the raw response:** `period_inj_days,depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered
3.0,150.0,2.32186814566789,3.134004685682737,165.73077050157323,50.89905324511229,False
3.0,150.0,1.3166353192561568,2.9989902087713016,150.80536679293544,48.69689947765796,True
3.0,150.0,2.5757937597341476,3.134004685682737,165.73460327227616,50.90023036146488,False`
- **Interpretation (why this is evidence):** This small side experiment checks whether completeness at fixed depth depends on orbital period within the same sector, using the planet-present light curve. Each trial period uses its own local BLS grid P*(1 +/- 10%) and the same injected duration, depths and recovery criterion as the main experiment. Fewer transits fit in the sector at longer periods and the real planet's P/2 harmonic at 3.134 d lies inside the P = 3.0 d search window, so differences across periods probe both geometric (number of transits) and alias effects.
- **Caveats:** Only 3 injections per (period, depth) cell: completeness is quantised in steps of 1/3 (33 percentage points) and is a qualitative probe, not a calibrated completeness function. The probe was run on the planet-present light curve only; the main curves are calibrated at P0 = 6.268 d only.
- **Links:**
