# Legacy Survey DR10 known-object cross-match and imaging triage — WASP-39 host and (433) Eros archival search

**Project:** `legacysurvey_asteroids` · **Run:** `runs/legacysurvey_asteroids/20261221T095826Z` · **Generated (UTC):** 2026-12-21T18:36:07Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

**Part A - WASP-39.** The Legacy Survey DR10 Tractor catalog contains the host of WASP-39 b as ls_id 10995442468783549 in brick 2174m035, 0.009 arcsec from the NASA Exoplanet Archive position, with Tractor mag_g/r/i/z = 12.489/12.010/11.889/11.887. It is exactly Gaia DR3 source 3643098875168270592 (separation ~1e-10 arcsec in the x1p5 table; the Tractor row carries Gaia astrometry), Gaia G = 11.881, parallax 4.643 +/- 0.014 mas, RUWE 1.059. The host is saturated and mostly masked in the DR10 coadds (fracmasked_r = 0.96, rchisq_r = 28.7; the cutout's masked core is filled with 10 nanomaggies), so its Tractor magnitudes are approximate. Only 4 Tractor neighbours lie within 15 arcsec (closest at 7.18 arcsec, r = 21.78); their combined r-band flux is 1.49e-04 of the host's, so blend dilution of the 2.3435 % transit depth is negligible (correction factor 1.000149).

**Part B - (433) Eros.** Horizons predicts that Eros crossed 30 DR10 bricks during the compact 2016-Jan-01 00:00 to 2016-Mar-11 00:00 window. Four crossed bricks with Tractor data were tested (0169m290, 0182m295, 0190m280, 0198m262): all four had coadd coverage bracketing the 2016 crossings, but reconstructing the actual contributing-exposure epochs from Tractor mjd_min/mjd_max values shows that the nearest visit was 145-547 days away from each crossing. Eros was predicted at V = 13.75-13.98 mag there, about 11.2 mag brighter than the DR10 r-band 5-sigma point-source depth (25.15-25.53 mag). Cutouts at all crossing positions show no source consistent with Eros (the nearest detections are faint background objects or none); the result is a **non-detection explained by the absence of contemporaneous exposures**. This is a known-object triage, not a discovery claim.

## Findings at a glance

| Quantity | Result | Reference / expectation | Assessment |
| --- | --- | --- | --- |
| WASP-39: Tractor counterpart | ls_id 10995442468783549, brick 2174m035, RA 217.3266451, Dec -3.4444993 | NEA RA 217.3266477, Dec -3.4444994 | 0.009 arcsec separation - exact counterpart |
| WASP-39: Tractor griz magnitudes | g 12.489, r 12.010, i 11.889, z 11.887 | NEA V 12.095 | consistent, but saturated/masked (fracmasked_r 0.96, rchisq_r 28.7) - approximate |
| WASP-39: Gaia DR3 match | source_id 3643098875168270592, sep 1.83e-10 arcsec (x1p5: 2.04e-10 arcsec) | Gaia G 11.881, RUWE 1.059 | same star; Tractor adopted Gaia astrometry (not independent), direct Gaia TAP confirms position |
| WASP-39: blend dilution (r, within 15 arcsec) | 4 neighbours, blend fraction 1.49e-04, correction 1.000149 | transit depth 2.3435 % -> 2.34383 % | negligible dilution (change < 0.001 %) |
| WASP-39: cutout r-band 5-sigma point-source depth | 25.18 AB mag (sky sigma 0.0024 nMgy) | host saturated core filled with 10 nMgy | cutout valid for WCS/depth/neighbours; host photometry unusable |
| Eros: brick 0169m290 (crossing 2016-01-02 07:30) | expected V 13.75; r depth 25.15; no source detected | coverage 56930.2-58452.2; nearest visit 372.2 d from crossing | non-detection (non_detection_below_expected_brightness); no contemporaneous exposure |
| Eros: brick 0182m295 (crossing 2016-01-27 01:30) | expected V 13.89; r depth 25.34; nearest source 0.93 arcsec, r = 25.09 | coverage 56930.2-58452.2; nearest visit 144.7 d from crossing | non-detection (faint_source_near_prediction_not_expected_object); no contemporaneous exposure |
| Eros: brick 0190m280 (crossing 2016-02-21 01:30) | expected V 13.97; r depth 25.53; nearest source 6.05 arcsec, r = 25.13 | coverage 56894.3-58452.2; nearest visit 531.8 d from crossing | non-detection (non_detection_below_expected_brightness); no contemporaneous exposure |
| Eros: brick 0198m262 (crossing 2016-03-07 10:30) | expected V 13.98; r depth 25.27; nearest source 2.53 arcsec, r = 24.77 | coverage 56907.3-58451.1; nearest visit 547.2 d from crossing | non-detection (non_detection_below_expected_brightness); no contemporaneous exposure |

## Part A - WASP-39 host in Legacy Survey DR10

| Quantity | NASA Exoplanet Archive | Legacy Survey DR10 Tractor | Gaia DR3 |
| --- | --- | --- | --- |
| Identifier | WASP-39 b / WASP-39 | ls_id 10995442468783549, objid 1469, brick 2174m035 | source_id 3643098875168270592 |
| RA (deg) | 217.3266477 | 217.3266451 | 217.32664509 |
| Dec (deg) | -3.4444994 | -3.4444993 | -3.44449930 |
| Separation from NEA (arcsec) | - | 0.009 | 0.009 |
| Brightness | V = 12.095 | g 12.489, r 12.010, i 11.889, z 11.887 | G 11.881, BP-RP 0.964 |
| Parallax / distance | 4.64482 mas / 213.982 pc | - | 4.643 +/- 0.014 mas / 215.4 pc |
| Proper motion (mas/yr) | -19.0528, 0.345245 | -19.041, 0.437 | -19.041, 0.437 |
| Quality / flags | confirmed planet | type PSF, fracmasked_r 0.958, rchisq_r 28.7, ref_cat GE | RUWE 1.059, AEN 0.085 mas (sig 11.2), variable flag 'VARIABLE' |

Evidence: [EV-LEGACY-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json) (NEA), [EV-LEGACY-0002](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+100+ra%2C+dec%2C+ls_id%2C+brickid%2C+brickname%2C+objid%2C+type%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003) (Tractor box), [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003) (Tractor full rows), [EV-LEGACY-0005](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+id1%2C+ra1%2C+dec1%2C+id2%2C+ra2%2C+dec2%2C+distance+from+ls_dr10.x1p5__tractor__gaia_dr3__gaia_source+where+id1+%3D+10995442468783549) (x1p5 Tractor-Gaia table), [EV-LEGACY-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=select+top+20+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+phot_g_mean_mag%2C+bp_rp%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_variable_flag%2C+ref_epoch+from+gaiadr3.gaia_source+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.002%29%29) (Gaia DR3 TAP), [EV-LEGACY-0004](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+brickname%3D%272174m035%27) (brick).

**The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. [ref](https://www.legacysurvey.org/dr10/description/)

## WASP-39 neighbours within 15 arcsec and blend/dilution analysis

| # | Tractor ls_id | Sep (arcsec) | Type | g | r | i | z | flux_r (nMgy) | rchisq_r |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10995442468783634 | 7.18 | PSF | 22.61 | 21.78 | 20.34 | 19.66 | 1.940 | 8.75 |
| 2 | 10995442468783754 | 13.60 | PSF | 24.85 | 24.23 | 24.27 | 23.95 | 0.203 | 1.04 |
| 3 | 10995442468783740 | 14.30 | PSF | 26.02 | 25.16 | 24.26 | 23.80 | 0.086 | 0.93 |
| 4 | 10995442468783599 | 14.43 | PSF | 25.10 | 24.88 | 24.99 | 24.89 | 0.112 | 1.06 |

## WASP-39 cutout: imaging, depth and detection

| Band | Sky median (nMgy) | Sky sigma (nMgy) | 5-sigma point-source depth (AB) | Per-pixel 5-sigma (AB) | Pixels at 10 nMgy fill |
| --- | --- | --- | --- | --- | --- |
| g | 0.0007 | 0.0019 | 25.44 | 27.57 | 42 |
| r | 0.0013 | 0.0024 | 25.18 | 27.31 | 79 |
| i | 0.0006 | 0.0076 | 23.92 | 26.05 | 146 |
| z | 0.0024 | 0.0048 | 24.43 | 26.56 | 159 |

**r-band matched-filter detections within 25 arcsec of the host** (5-sigma threshold, sigma_PSF = 2 pix)

| Sep from host (arcsec) | x (pix) | y (pix) | SNR | Flux (nMgy) | AB mag |
| --- | --- | --- | --- | --- | --- |
| 1.03 | 62.57 | 59.69 | 40128.1 | 680.501 | 15.42 |
| 5.44 | 84.28 | 63.35 | 37521.6 | 636.300 | 15.49 |
| 9.98 | 101.61 | 63.81 | 813.0 | 13.788 | 19.65 |
| 16.75 | 112.96 | 104.04 | 19.9 | 0.337 | 23.68 |
| 15.11 | 38.81 | 115.6 | 14.2 | 0.242 | 24.04 |
| 14.37 | 52.06 | 9.88 | 12.0 | 0.203 | 24.23 |
| 14.92 | 59.12 | 6.72 | 9.3 | 0.158 | 24.50 |
| 15.19 | 105.18 | 103.85 | 8.7 | 0.147 | 24.58 |
| 21.31 | 120.69 | 5.61 | 8.6 | 0.146 | 24.59 |
| 15.03 | 46.47 | 8.72 | 7.5 | 0.128 | 24.73 |
| 10.38 | 65.43 | 103.06 | 6.8 | 0.116 | 24.84 |
| 15.18 | 11.93 | 89.88 | 6.6 | 0.112 | 24.88 |

**Tractor neighbours vs cutout detections (r band)**

| Tractor ls_id | Tractor sep (arcsec) | Tractor r | Nearest cutout peak sep (arcsec) | Cutout r | Cutout SNR | Matched <=2" |
| --- | --- | --- | --- | --- | --- | --- |
| 10995442468783634 | 7.18 | 21.78 | 6.37 | 15.42 | 40128.1 | no |
| 10995442468783754 | 13.60 | 24.23 | 11.72 | 24.88 | 6.6 | no |
| 10995442468783740 | 14.30 | 25.16 | 9.55 | 24.73 | 7.5 | no |
| 10995442468783599 | 14.43 | 24.88 | 0.10 | 24.23 | 12.0 | yes |

**How to read this.** The host is saturated: the cutout contains a flat 10-nanomaggie plateau where its core is masked, and its bright wings dominate the matched-filter map near the centre. Peaks on the masked-core edge or on the wings are artefacts with huge formal SNR, not sources. Simple peak detection recovers 1 of the 4 Tractor neighbours within 2 arcsec: 10995442468783599 (cutout r = 24.23 vs Tractor r = 24.88, peak 0.10 arcsec away). Not recovered: 10995442468783634 at 7.18 arcsec (Tractor r = 21.78; nearest cutout peak 6.37 arcsec away, r = 15.42), 10995442468783754 at 13.60 arcsec (Tractor r = 24.23; nearest cutout peak 11.72 arcsec away, r = 24.88), 10995442468783740 at 14.30 arcsec (Tractor r = 25.16; nearest cutout peak 9.55 arcsec away, r = 24.73). The 7.2-arcsec red neighbour sits on the host's wings, and the fainter 13-14 arcsec neighbours (Tractor r ~ 24-25) are lost in the host's background gradient. The Tractor forward model is the better source list in this regime; the cutout is used for WCS verification, depth estimation and visual inspection.

Figure: `artifacts/wasp39_cutout.png`. Evidence: [EV-LEGACY-0007](https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128) (cutout FITS), [EV-LEGACY-0003](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003) (Tractor rows).

## Part B - (433) Eros: orbit, track and brick crossings

- **Object:** 433 Eros (A898 PA) (Amor NEO, orbit solution 659)
- **H / G (SBDB):** 10.4 / 0.46 (default G = 0.15 also evaluated)
- **Diameter / albedo / rotation:** 16.84 km / 0.25 / 5.27 h
- **Horizons track:** 220 rows, 2014-Jan-01 00:00 to 2019-Dec-31 00:00, 10 d steps, geocentric (500@399), QUANTITIES 1,20,24
- **Track extent:** RA 0.0-23.7 deg (through 0 h), Dec -37.0 to 62.1 deg; max motion 23.81 deg / 10 d
- **Selected window:** track rows 73-80: 2016-Jan-01 00:00 to 2016-Mar-11 00:00 (MJD 57388.0-57458.0)
- **Brick query box:** RA [16.47, 20.30], Dec [-29.98, -25.61] deg -> 276 bricks, 30 crossings

Evidence: [EV-LEGACY-0008](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1) (SBDB), [EV-LEGACY-0009](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-01-01%27&STOP_TIME=%272019-12-31%27&STEP_SIZE=%2710d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27) (Horizons track), [EV-LEGACY-0010](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608) (bricks in window bbox).

**Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. [ref](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)

## Eros: selected bricks, exposure epochs and predicted positions

| Brick | brickid | Crossing (UTC, MJD) | Coverage mjd_min - mjd_max (UTC) | Tractor rows | Distinct visit epochs | Nearest visit to crossing (UTC) | \|dt\| (days) | Contemporaneous exposure? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | 170319 | 2016-01-02 07:30 (57389.31) | 2014-09-30 05:18 - 2018-11-30 04:40 | 9962 | 10 | 2014-12-26 02:52 | 372.2 | no |
| 0182m295 | 167809 | 2016-01-27 01:30 (57414.06) | 2014-09-30 05:18 - 2018-11-30 04:44 | 10005 | 13 | 2015-09-04 09:31 | 144.7 | no |
| 0190m280 | 175391 | 2016-02-21 01:30 (57439.06) | 2014-08-25 07:49 - 2018-11-30 04:36 | 10517 | 9 | 2014-09-07 06:21 | 531.8 | no |
| 0198m262 | 184373 | 2016-03-07 10:30 (57454.44) | 2014-09-07 06:31 - 2018-11-29 03:27 | 10622 | 6 | 2014-09-07 06:35 | 547.2 | no |

**Visit epochs reconstructed from Tractor mjd_min/mjd_max values**

- **0169m290** (crossed 2016-01-02 07:30): 2014-09-30 05:19, 2014-12-26 02:52, 2017-11-23 02:01, 2017-11-28 00:58, 2017-12-09 00:52, 2017-12-11 03:42, 2017-12-23 02:42, 2018-10-21 03:55, 2018-11-16 01:25, 2018-11-30 04:39
- **0182m295** (crossed 2016-01-27 01:30): 2014-09-30 05:19, 2015-01-13 01:52, 2015-01-24 01:12, 2015-01-28 00:54, 2015-09-04 09:31, 2016-11-09 05:44, 2017-10-03 03:32, 2017-10-20 07:13, 2017-11-01 02:15, 2017-11-27 02:29, 2017-12-11 03:47, 2018-10-21 03:59, 2018-11-30 04:43
- **0190m280** (crossed 2016-02-21 01:30): 2014-08-25 07:49, 2014-09-07 06:21, 2017-11-23 02:03, 2017-11-28 01:05, 2017-12-09 00:50, 2017-12-11 03:39, 2018-09-21 05:20, 2018-11-16 01:22, 2018-11-30 04:35
- **0198m262** (crossed 2016-03-07 10:30): 2014-09-07 06:35, 2017-12-07 01:07, 2017-12-11 02:52, 2018-10-27 04:38, 2018-11-16 01:16, 2018-11-29 03:26

**Horizons predictions and expected brightness at each epoch**

| Brick | Epoch | UTC (MJD) | RA (deg) | Dec (deg) | Inside brick? | r (au) | Delta (au) | Phase (deg) | V (G=0.46) | V (G=0.15) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | mjd_min | 2014-09-30 05:18:20 (56930.22) | 18.4852 | -21.7139 | no | 1.778 | 1.469 | 34.29 | 13.47 | 13.91 |
| 0169m290 | cross | 2016-01-02 07:30:00 (57389.31) | 16.8322 | -29.0039 | yes | 1.525 | 2.331 | 17.14 | 13.75 | 14.06 |
| 0169m290 | mjd_max | 2018-11-30 04:40:08 (58452.19) | 4.5190 | 62.2620 | no | 1.226 | 0.296 | 31.64 | 9.12 | 9.55 |
| 0182m295 | mjd_min | 2014-09-30 05:18:20 (56930.22) | 18.4852 | -21.7139 | no | 1.778 | 1.469 | 34.29 | 13.47 | 13.91 |
| 0182m295 | cross | 2016-01-27 01:30:00 (57414.06) | 18.0647 | -29.6218 | yes | 1.594 | 2.283 | 21.25 | 13.89 | 14.24 |
| 0182m295 | mjd_max | 2018-11-30 04:44:06 (58452.20) | 4.5189 | 62.2620 | no | 1.226 | 0.296 | 31.64 | 9.12 | 9.55 |
| 0190m280 | mjd_min | 2014-08-25 07:49:34 (56894.33) | 17.8038 | -25.3272 | no | 1.781 | 1.094 | 30.83 | 12.75 | 13.17 |
| 0190m280 | cross | 2016-02-21 01:30:00 (57439.06) | 19.2140 | -28.1281 | no | 1.655 | 2.184 | 25.37 | 13.97 | 14.36 |
| 0190m280 | mjd_max | 2018-11-30 04:36:13 (58452.19) | 4.5190 | 62.2620 | no | 1.226 | 0.296 | 31.64 | 9.12 | 9.55 |
| 0198m262 | mjd_min | 2014-09-07 06:31:09 (56907.27) | 17.9851 | -23.8604 | no | 1.783 | 1.227 | 33.02 | 13.05 | 13.48 |
| 0198m262 | cross | 2016-03-07 10:30:00 (57454.44) | 19.8580 | -26.3836 | no | 1.687 | 2.098 | 27.78 | 13.98 | 14.38 |
| 0198m262 | mjd_max | 2018-11-29 03:27:55 (58451.14) | 4.5383 | 62.2523 | no | 1.229 | 0.300 | 31.71 | 9.16 | 9.58 |

Evidence: [EV-LEGACY-0011](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+min%28mjd_min%29+as+mjd_min%2C+max%28mjd_max%29+as+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+169062%2C+167806%2C+166555%2C+166556%2C+167809%2C+169066%2C+170325%2C+171588%2C+172853%2C+175391%2C+176666%2C+177943%2C+180506%2C+183080%2C+184373%29+group+by+brickid) (MJD coverage), [EV-LEGACY-0012](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+mjd_min%2C+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+167809%2C+175391%2C+184373%29+group+by+brickid%2C+mjd_min%2C+mjd_max+order+by+brickid%2C+n+desc) (visit epochs), plus the twelve Horizons epoch queries listed in the evidence register.

## Eros: cutout triage at predicted positions

| Brick | Epoch | UTC | Expected V | r 5-sigma depth (AB) | r detections | Nearest source: sep (arcsec) / SNR / r mag | Aperture SNR at centre | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0169m290 | mjd_min | 2014-09-30 05:18:20 | 13.47 | 25.48 | 3 | 7.49 / 6.7 / 25.16 | -1.1 | non_detection_below_expected_brightness |
| 0169m290 | cross | 2016-01-02 07:30:00 | 13.75 | 25.15 | 0 | none | -1.3 | non_detection_below_expected_brightness |
| 0169m290 | mjd_max | 2018-11-30 04:40:08 | 9.12 | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 |
| 0182m295 | mjd_min | 2014-09-30 05:18:20 | 13.47 | 25.48 | 3 | 7.49 / 6.7 / 25.16 | -1.1 | non_detection_below_expected_brightness |
| 0182m295 | cross | 2016-01-27 01:30:00 | 13.89 | 25.34 | 4 | 0.93 / 6.3 / 25.09 | 1.6 | faint_source_near_prediction_not_expected_object |
| 0182m295 | mjd_max | 2018-11-30 04:44:06 | 9.12 | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 |
| 0190m280 | mjd_min | 2014-08-25 07:49:34 | 12.75 | 25.33 | 2 | 7.34 / 18.8 / 23.89 | -0.1 | non_detection_below_expected_brightness |
| 0190m280 | cross | 2016-02-21 01:30:00 | 13.97 | 25.53 | 3 | 6.05 / 7.2 / 25.13 | -2.1 | non_detection_below_expected_brightness |
| 0190m280 | mjd_max | 2018-11-30 04:36:13 | 9.12 | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 |
| 0198m262 | mjd_min | 2014-09-07 06:31:09 | 13.05 | 25.34 | 3 | 3.83 / 5.1 / 25.32 | -1.4 | non_detection_below_expected_brightness |
| 0198m262 | cross | 2016-03-07 10:30:00 | 13.98 | 25.27 | 3 | 2.53 / 7.9 / 24.77 | 0.5 | non_detection_below_expected_brightness |
| 0198m262 | mjd_max | 2018-11-29 03:27:55 | 9.16 | n/a | n/a | n/a | n/a | cutout_unavailable_outside_dr10 |

**Brick-level verdicts**

| Brick | Verdict | Reason |
| --- | --- | --- |
| 0169m290 | non_detection_expected_no_contemporaneous_exposure | nearest contributing exposure 372.2 d from the crossing; Eros predicted at V = 13.75 vs r depth 25.15 |
| 0182m295 | non_detection_expected_no_contemporaneous_exposure | nearest contributing exposure 144.7 d from the crossing; Eros predicted at V = 13.89 vs r depth 25.34 |
| 0190m280 | non_detection_expected_no_contemporaneous_exposure | nearest contributing exposure 531.8 d from the crossing; Eros predicted at V = 13.97 vs r depth 25.53 |
| 0198m262 | non_detection_expected_no_contemporaneous_exposure | nearest contributing exposure 547.2 d from the crossing; Eros predicted at V = 13.98 vs r depth 25.27 |

**How to read this.** At the crossing epochs Eros was predicted at V = 13.75-13.98 mag, about 11.2 mag brighter than the DR10 r-band 5-sigma point-source depth (25.15-25.53 mag). A source consistent with Eros would therefore be an unmistakable, saturated object at the predicted pixel. None of the crossing-epoch cutouts contains such a source: the nearest detections are ~25 mag objects (about 11 mag too faint) and are background stars/galaxies, or there is no detection within 2 arcsec at all. The visit-epoch table explains why: none of the four bricks had a contributing exposure within 145-547 days of the crossing, so the coadd never recorded the asteroid at that position. The mjd_min/mjd_max cutouts probe where Eros was years earlier/later; they are not expected to contain it, and 4 of the 12 requested cutouts (the mjd_max positions at RA ~4.5 deg, Dec ~+62.3 deg) lie outside the DR10 footprint.

Figure: `artifacts/eros_track_and_cutouts.png`. Evidence: [EV-LEGACY-0025](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64), [EV-LEGACY-0026](https://www.legacysurvey.org/viewer/cutout.fits?ra=16.832155555555556&dec=-29.00386111111111&layer=ls-dr10&size=64), [EV-LEGACY-0027](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518988888888889&dec=62.26197222222222&layer=ls-dr10&size=64), [EV-LEGACY-0028](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64), [EV-LEGACY-0029](https://www.legacysurvey.org/viewer/cutout.fits?ra=18.06465&dec=-29.621805555555557&layer=ls-dr10&size=64), [EV-LEGACY-0030](https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518938888888889&dec=62.26197222222222&layer=ls-dr10&size=64), ... (all cutout items in the register).

## Interpretation for astronomers

**WASP-39.** The DR10 Tractor catalog identifies the host with the Gaia DR3 star 3643098875168270592 at the Exoplanet Archive position to 0.009 arcsec. The star is bright enough (V ~ 12.1) to saturate the Legacy Survey coadds: its core is masked and filled in the cutout, fracmasked exceeds 0.9 and rchisq is 24-121, so the Tractor griz magnitudes should be quoted with a caveat. This does not affect the key result: the field within 15 arcsec is clean, with a total contaminating flux of only ~1.5e-4 of the host in r band, so the 2.34 % transit depth of WASP-39 b suffers no measurable dilution from catalogued neighbours.

**Eros.** The archival triage illustrates the two conditions for finding a moving object in a static coadd: the object must cross the field (here satisfied - 30 brick crossings in the 10-week window) and an exposure must be taken while it is there. Reconstructing exposure epochs from the Tractor mjd_min/mjd_max values shows that none of the four selected bricks was exposed within 145-547 days of Eros's crossing, so the non-detection is fully explained by cadence. The same method applied to a brick with a contemporaneous visit would give a meaningful test of whether the coadd pipeline rejected the asteroid; that is the natural next step (e.g. searching single-epoch DECaLS images at the predicted positions, or extending the window search to bricks whose visit epochs coincide with a crossing).

## Limitations and caveats

- Both parts are known-object cross-matches / triage experiments on public data; no new object, planet or asteroid detection is claimed.
- WASP-39 is saturated in Legacy Survey DR10 (fracmasked > 0.9, rchisq 24-121, masked core filled with 10 nanomaggies): Tractor magnitudes of the host are approximate and the cutout cannot be used for host photometry.
- Tractor astrometry of the host is inherited from Gaia DR3 (ref_cat='GE'), so the Tractor-Gaia agreement is by construction, not an independent check; the direct Gaia TAP cone search provides the independent position.
- Blend dilution is computed from Tractor model fluxes within 15 arcsec (and a 10-arcsec aperture proxy); the actual transit-survey apertures were not modelled, though the contamination is so small that this cannot change the conclusion.
- The 2014-2019 Horizons track of Eros loops across the whole sky, so the full-sky brick bounding box is unusable; only one compact 2016 apparition window (30 brick crossings) was triaged, with 4 bricks selected deterministically for the detailed test. Other apparitions were not examined.
- Brick crossing epochs come from linear subdivision of 10-day Horizons samples (+/-0.2 day); exact positions at those epochs were recomputed with Horizons, and the interpolated crossing position can fall just outside the brick bounds when the true crossing was slightly earlier/later.
- Brick visit epochs were reconstructed from Tractor mjd_min/mjd_max values, not from the survey exposure logs; they are accurate to about a minute but could miss an exposure with no modelled sources.
- DR10 cutouts are median coadds; moving objects present in only some contributing exposures are usually rejected or attenuated. Because no selected brick had a contemporaneous exposure, this run does not measure that rejection rate.
- Expected asteroid magnitudes use the rotation-averaged HG system with SBDB H = 10.4, G = 0.46 (V band); Eros's 5.27 h rotation, elongated shape (~0.5-1 mag) and the V-to-r colour term are not modelled. The ~11 mag gap to the survey depth makes these effects irrelevant to the verdicts.
- 4 cutout requests (the mjd_max positions of all four bricks, near RA 4.5 deg, Dec +62.3 deg) have no DR10 coverage and return HTTP 500; they are recorded as 'cutout unavailable' with the raw error page as evidence. Data Lab TAP is intermittently overloaded (JDBC pool timeouts); a cached ERROR VOTable is purged before retrying, and if all live attempts fail the wrapper falls back to a previously cached valid VOTable (marked from_cache with the failure as stale_reason) or logs and skips the step.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| Dey, A., Schlegel, D. J., Lang, D., et al. (2019). *Overview of the DESI Legacy Imaging Surveys*. The Astronomical Journal 157, 168 | paper | [10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d) |
| Legacy Surveys project (2023). *DESI Legacy Imaging Surveys Data Release 10 (griz imaging, Tractor catalogs, viewer and cutout service)*. Data release: https://www.legacysurvey.org/dr10/description/ | data | [link](https://www.legacysurvey.org/dr10/description/) |
| NOIRLab Astro Data Lab (2026). *NOIRLab Astro Data Lab TAP service (Legacy Survey DR10 tables and cross-matches)*. Service: https://datalab.noirlab.edu/ | archive | [link](https://datalab.noirlab.edu/) |
| Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023). *Gaia Data Release 3: Summary of the content and survey properties*. Astronomy & Astrophysics 674, A1 | paper | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Small-Body Database (SBDB) and API: orbits, physical parameters and close approaches*. Service: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html | archive | [link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Horizons ephemeris system and API*. Service: https://ssd.jpl.nasa.gov/horizons/ | archive | [link](https://ssd.jpl.nasa.gov/horizons/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| WASP-39 host identified in Legacy Survey DR10 and cross-matched with Gaia DR3 | Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); Legacy Survey DR10 ([link](https://www.legacysurvey.org/dr10/description/)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Faedi et al. 2011 ([10.1051/0004-6361/201116671](https://doi.org/10.1051/0004-6361/201116671)) |
| Tractor photometry and blend/dilution analysis around the saturated host | Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); Lang et al. 2016 (Tractor) ([link](https://ascl.net/1604.008)) |
| Asteroid ephemeris triage across DR10 bricks; coadd non-detection explained by exposure epochs | JPL Horizons ([link](https://ssd.jpl.nasa.gov/horizons/)); JPL Small-Body Database ([link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)); Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); Bowell et al. 1989 ([link](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)) |
| Saturation/masking caveat for bright stars in Tractor magnitudes | Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); Legacy Survey DR10 ([link](https://www.legacysurvey.org/dr10/description/)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Legacy Survey (DESI Legacy Imaging Surveys)](https://www.legacysurvey.org/)** — Dey, A. et al. 2019, AJ 157, 168, 'Overview of the DESI Legacy Imaging Surveys' · DOI: [10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)
- **[Legacy Survey viewer and cutout service](https://www.legacysurvey.org/viewer)** — Legacy Survey viewer (legacysurvey.org) · API: `https://www.legacysurvey.org/viewer/cutout.fits?ra=<ra>&dec=<dec>&layer=ls-dr10&size=<pixels>`
- **[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)** — NOIRLab Astro Data Lab (Legacy Survey DR10 tables) · API: `https://datalab.noirlab.edu/tap/sync`
  - *Note:* TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.
- **[Legacy Survey DR10 documentation](https://www.legacysurvey.org/dr10/description/)**
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.
- **[JPL Small-Body Database (SBDB) and API](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)** — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API · API: `https://ssd-api.jpl.nasa.gov/sbdb.api`
- **[JPL Horizons ephemeris system and API](https://ssd.jpl.nasa.gov/horizons/)** — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API · API: `https://ssd.jpl.nasa.gov/api/horizons.api`
  - *Note:* Use format=json; the ephemeris table sits between $$SOE and $$EOE in result. COMMAND='433' for asteroid 433; CENTER='500@399' for geocentric.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/legacysurvey_asteroids/run.py` (add `--offline` to reuse the HTTP cache without network access; `--run-id ID` to name the run).
- `python -m pytest projects/legacysurvey_asteroids/tests -q` runs the synthetic unit tests (WCS round-trip, source detection, AB magnitudes, HG phase curve, separations, track/brick crossing, verdict logic) plus optional tests on cached real responses.
- `python scripts/verify_evidence.py` re-hashes every stored raw evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-LEGACY-0001 — NASA Exoplanet Archive (pscomppars) gives the confirmed transiting planet WASP-39 b around WASP-39 at RA = 217.3266477 deg, Dec = -3.4444994 deg; P = 4.0552941 d, transit depth = 2.34348052 %, duration = 2.8032 h, Rp = 14.336311 R_earth, V = 12.095.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_ratror,pl_trandep,pl_trandur,pl_rade,st_rad,st_teff,sy_vmag,sy_plx,sy_dist,sy_pmra,sy_pmdec,disc_facility,discoverymethod,pl_tranmid from pscomppars where pl_name='WASP-39 b'"}`
- **Retrieved (UTC):** 2026-12-21T09:58:28Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0001_sync.bin` · 466 bytes · `unknown`
- **SHA-256:** `72642f46c1575d3f1429c2eefc5a5ecbcdbac223c1b2b8a08ac70418cdcd4802`
- **Excerpt from the raw response:** `{"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.0552941, "pl_ratror": 0.1457, "pl_trandep": 2.34348052, "pl_trandur": 2.8032, "pl_rade": 14.336311, "st_rad": 0.939, "st_teff": 5485.0, "sy_vmag": 12.095, "sy_plx": 4.64482, "sy_dist": 213.982, "sy_pmra": -19.0528, "sy_pmdec": 0.345245, "disc_facility": "SuperWASP", "discoverymethod": "Transit", "pl_tranmid": 2455342.96913}`
- **Interpretation (why this is evidence):** Reference ('ground truth') row for the known host and planet: it supplies the sky position used for the Tractor cone search, the Gaia cross-match and the cutout request, plus the stellar radius, V magnitude and transit depth against which the blend/dilution analysis is interpreted. pscomppars holds one composite row per confirmed planet.
- **Caveats:** Archive parameters are literature composites; the coordinates are the host position (ICRS, Gaia-era epoch) and the V magnitude is a catalogue value, not a simultaneous measurement.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_ratror%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cst_rad%2Cst_teff%2Csy_vmag%2Csy_plx%2Csy_dist%2Csy_pmra%2Csy_pmdec%2Cdisc_facility%2Cdiscoverymethod%2Cpl_tranmid+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json>

### EV-LEGACY-0002 — NOIRLab Astro Data Lab TAP (ls_dr10.tractor) returns 15 Tractor sources in an 18-arcsec box around WASP-39; the nearest is ls_id 10995442468783549 at RA = 217.3266451, Dec = -3.4444993, 0.009 arcsec from the NASA Exoplanet Archive position, with mag_g/r/i/z = 12.489/12.010/11.889/11.887 (type PSF, brick 2174m035).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+100+ra%2C+dec%2C+ls_id%2C+brickid%2C+brickname%2C+objid%2C+type%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 100 ra, dec, ls_id, brickid, brickname, objid, type, flux_g, flux_r, flux_i, flux_z, mag_g, mag_r, mag_i, mag_z, mjd_min, mjd_max from ls_dr10.tractor where ra between 217.3216477 and 217.3316477 and dec between -3.4494994 and -3.4394994000000003", "note": "Data Lab ADQL rejected CONTAINS(POINT('ICRS', ra, dec), CIRCLE(...)) with 'function point(...) does not exist'; an 18-arcsec RA/Dec box was queried and filtered to a 15-arcsec circle in Python."}`
- **Retrieved (UTC):** 2026-12-21T09:59:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0002_sync.bin` · 8,391 bytes · `unknown`
- **SHA-256:** `8f219e7e961295fcf346bea871d622dd300d6e94fb565f0a37cae579a134be0a`
- **Excerpt from the raw response:** `[{"ls_id": 10995442468783549, "brickname": "2174m035", "ra": 217.326645091873, "dec": -3.444499301214581, "type": "PSF", "mag_g": 12.489228248596191, "mag_r": 12.00993537902832, "mag_i": 11.889395713806152, "mag_z": 11.887442588806152}, {"ls_id": 10995442468783634, "brickname": "2174m035", "ra": 217.3281523205152, "dec": -3.445812140242245, "type": "PSF", "mag_g": 22.61137580871582, "mag_r": 21.78066635131836, "mag_i": 20.33504295349121, "mag_z": 19.657686233520508}, {"ls_id": 10995442468783754, "brickname": "2174m035", "ra": 217.3301909766832, "dec": -3.445829085421829, "type": "PSF", "mag_g": 24.854299545288086, "mag_r": 24.23221206665039, "mag_i": 24.267608642578125, "mag_z": 23.954830169677734}, {"ls_id": 10995442468783740, "brickname": "2174m035", "ra": 217.3299140343489, "dec": -3.44676876225981, "type": "PSF", "mag_g": 26.023927688598633, "mag_r": 25.158565521240234, "mag_i": 24.2586669921875, "mag_z": 23.800687789916992}, {"ls_id": 10995442468783599, "brickname": "2174m035", "ra": 217.3275047710403, "dec": -3.448414619964075, "type": "PSF", "mag_g": 25.101123809814453, "mag_r": 24.88091278076172, "mag_i": 24.990678787231445, "mag_z": 24.89122200012207}]`
- **Interpretation (why this is evidence):** This is the primary Legacy Survey counterpart of WASP-39: a bright PSF source whose Tractor position agrees with the Exoplanet Archive position to a few hundredths of an arcsecond. The griz magnitudes are Tractor forward-model fluxes (AB, nanomaggies converted by the Tractor) for the same object, and the brick name locates the coadd that contains it.
- **Caveats:** A cone search returns all sources in the box; the host is identified as the nearest match and every source within 15 arcsec is listed in the report. Tractor photometry of a V ~ 12 star can be affected by saturation/masking (quantified from the full rows below).
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+100+ra%2C+dec%2C+ls_id%2C+brickid%2C+brickname%2C+objid%2C+type%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003>

### EV-LEGACY-0003 — Full ls_dr10.tractor rows for the 15 sources in the 18-arcsec WASP-39 box: the host ls_id 10995442468783549 has ref_cat = GE, ref_id = 3643098875168270592, fracmasked_g/r/i/z = 0.905/0.958/0.969/0.961, rchisq_g/r/i/z = 121.0/28.7/27.6/23.6, psfdepth_g/r/i/z = 0.0/0.0/0.0/0.0, mjd_min = 57123.25, mjd_max = 59352.29.

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 50 * from ls_dr10.tractor where ra between 217.3216477 and 217.3316477 and dec between -3.4494994 and -3.4394994000000003"}`
- **Retrieved (UTC):** 2026-12-21T10:00:23Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0003_sync.bin` · 87,444 bytes · `unknown`
- **SHA-256:** `009e03ebec7de1c6d4bb9d9eef510a76d97f04d9eb82aba0aafd65c9e4c9c2e6`
- **Excerpt from the raw response:** `{"ls_id": 10995442468783549, "brickid": 311080, "brickname": "2174m035", "objid": 1469, "type": "PSF", "ra": 217.326645091873, "dec": -3.444499301214581, "maskbits": 51422, "fitbits": 4323, "ref_cat": "GE", "ref_id": 3643098875168270592, "flux_g": 10099.70703125, "flux_r": 15704.5673828125, "flux_i": 17548.5703125, "flux_z": 17580.166015625, "mag_g": 12.489228248596191, "mag_r": 12.00993537902832, "mag_i": 11.889395713806152, "mag_z": 11.887442588806152, "fracmasked_g": 0.9046024084091187, "fracmasked_r": 0.9582771062850952, "fracmasked_i": 0.9691439270973206, "fracmasked_z": 0.9609359502792358, "rchisq_g": 121.0199966430664, "rchisq_r": 28.74016761779785, "rchisq_i": 27.624128341674805, "rchisq_z": 23.58551025390625, "psfdepth_r": 0.0, "nobs_g": 25, "nobs_r": 21, "nobs_i": 3, "nobs_z": 20, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074, "gaia_phot_g_mean_mag": 11.880778312683105}`
- **Interpretation (why this is evidence):** The full Tractor row shows how the host's photometry was obtained. fracmasked_r ~ 0.96 means ~96% of the r-band model pixels are masked (the saturated core of the star), rchisq is 24-121 (a poor PSF fit), and psfdepth is zero because the field depth is dominated by this bright star. ref_cat='GE' with ref_id equal to the Gaia DR3 source_id shows that Tractor adopted Gaia astrometry for this star.
- **Caveats:** Because the host is saturated and mostly masked, its Tractor magnitudes are approximate (likely lower limits or model extrapolations), in contrast to the reliable Gaia and Exoplanet Archive magnitudes. The neighbour fluxes come from the same joint fit and are more reliable because their pixels are unmasked.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+50+%2A+from+ls_dr10.tractor+where+ra+between+217.3216477+and+217.3316477+and+dec+between+-3.4494994+and+-3.4394994000000003>

### EV-LEGACY-0004 — ls_dr10.bricks lists brick 2174m035 (brickid 311080): centre RA = 217.4270, Dec = -3.5000; bounds RA [217.3018, 217.5522], Dec [-3.6250, -3.3750].

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+brickname%3D%272174m035%27>
- **Query parameters:** `{"table": "ls_dr10.bricks", "ADQL": "select ... from ls_dr10.bricks where brickname='2174m035'"}`
- **Retrieved (UTC):** 2026-12-21T10:01:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0004_sync.bin` · 1,768 bytes · `unknown`
- **SHA-256:** `a10e8b281cedd6be296bed4c34e80b57a1731d6cdf39da590fd622cb27c43119`
- **Excerpt from the raw response:** `{"brickname": "2174m035", "brickid": 311080, "ra": 217.4269819193324, "dec": -3.5, "ra1": 217.30180806675935, "ra2": 217.5521557719054, "dec1": -3.625, "dec2": -3.375}`
- **Interpretation (why this is evidence):** The brick record places the host inside the DR10 brick tiling and gives the sky footprint used for the coadd cutout.
- **Caveats:** The bricks table has no exposure or MJD information; the epoch range comes from the Tractor rows.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+brickname%3D%272174m035%27>

### EV-LEGACY-0005 — Data Lab pre-computed cross-match ls_dr10.x1p5__tractor__gaia_dr3__gaia_source: Tractor ls_id 10995442468783549 matches Gaia DR3 source_id 3643098875168270592 with distance = 2.043e-10 arcsec.

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+id1%2C+ra1%2C+dec1%2C+id2%2C+ra2%2C+dec2%2C+distance+from+ls_dr10.x1p5__tractor__gaia_dr3__gaia_source+where+id1+%3D+10995442468783549>
- **Query parameters:** `{"table": "ls_dr10.x1p5__tractor__gaia_dr3__gaia_source", "ADQL": "select id1, ra1, dec1, id2, ra2, dec2, distance from ls_dr10.x1p5__tractor__gaia_dr3__gaia_source where id1 = 10995442468783549"}`
- **Retrieved (UTC):** 2026-12-21T10:02:00Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0005_sync.bin` · 1,819 bytes · `unknown`
- **SHA-256:** `2463c1bade193e60a1ee9828f55a0afa33c24631ac18e6567f5394f0753df1c4`
- **Excerpt from the raw response:** `{"id1": 10995442468783549, "ra1": 217.326645091873, "dec1": -3.444499301214581, "id2": 3643098875168270592, "ra2": 217.32664509187305, "dec2": -3.4444993012145813, "distance": 2.0427288166436522e-10}`
- **Interpretation (why this is evidence):** This table joins every Tractor source to the nearest Gaia DR3 source within 1.5 arcsec and stores the separation. A match with a separation of ~1e-10 arcsec means the Tractor position was copied from Gaia (Tractor used Gaia astrometry as its reference for this star), confirming the identification but not providing an independent positional check by itself.
- **Caveats:** The x1p5 table columns are id1 (Tractor ls_id), ra1/dec1, id2 (Gaia source_id), ra2/dec2 and distance (arcsec); a tiny distance reflects shared astrometry, not an independent measurement.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+id1%2C+ra1%2C+dec1%2C+id2%2C+ra2%2C+dec2%2C+distance+from+ls_dr10.x1p5__tractor__gaia_dr3__gaia_source+where+id1+%3D+10995442468783549>

### EV-LEGACY-0006 — Gaia DR3 TAP cone search (radius 0.002 deg = 7.2 arcsec) around WASP-39 returns 1 source(s): source_id 3643098875168270592, RA = 217.32664509, Dec = -3.44449930, parallax = 4.6435 +/- 0.0144 mas, pmRA = -19.0409, pmDec = 0.4373 mas/yr, G = 11.8808, BP-RP = 0.9642, RUWE = 1.059.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=select+top+20+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+phot_g_mean_mag%2C+bp_rp%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_variable_flag%2C+ref_epoch+from+gaiadr3.gaia_source+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.002%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "select top 20 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_variable_flag, ref_epoch from gaiadr3.gaia_source where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.002))"}`
- **Retrieved (UTC):** 2026-12-21T10:02:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0006_sync.bin` · 2,963 bytes · `unknown`
- **SHA-256:** `c316fc3cbf007d594ee028ceff65e528cf93149be112cab27dd6241f32588bc7`
- **Excerpt from the raw response:** `{"source_id": 3643098875168270592, "ra": 217.32664509187305, "dec": -3.4444993012145813, "parallax": 4.643469078192418, "parallax_error": 0.014352859, "pmra": -19.040859819447252, "pmdec": 0.4372539555508002, "phot_g_mean_mag": 11.880778, "bp_rp": 0.9642458, "ruwe": 1.0594568, "astrometric_excess_noise": 0.08476414, "astrometric_excess_noise_sig": 11.210432, "phot_variable_flag": "VARIABLE", "ref_epoch": 2016.0}`
- **Interpretation (why this is evidence):** Gaia DR3 provides an independent, sub-milliarcsecond position, parallax, proper motion and quality indicators for the host. A single source within 7.2 arcsec with RUWE ~ 1 means there is no bright unresolved astrometric companion contaminating the Gaia solution, and the parallax fixes the distance.
- **Caveats:** Gaia phot_variable_flag = 'VARIABLE' for this source, which can reflect low-level variability or systematics in a bright star; RUWE ~ 1 is a screening statistic, not proof of a single star.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=select+top+20+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+phot_g_mean_mag%2C+bp_rp%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_variable_flag%2C+ref_epoch+from+gaiadr3.gaia_source+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.002%29%29>

### EV-LEGACY-0007 — Legacy Survey viewer cutout FITS (layer ls-dr10, size 128x128, 4 bands) centred on WASP-39: 267840 bytes, LegacySurvey DR10, BANDS = griz, pixel scale 0.2620 arcsec/pix, field of view 33.54 x 33.54 arcsec, reference pixel RA = 217.3266477, Dec = -3.4444994.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 217.3266477, "dec": -3.4444994, "layer": "ls-dr10", "size": 128}`
- **Retrieved (UTC):** 2026-12-21T10:02:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0007_cutout.fits` · 267,840 bytes · `unknown`
- **SHA-256:** `d3d4a77f7a8950634624d68d5d421bb4d8f1c19e51a256596ed25ff548218ed2`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 128, "NAXIS2": 128, "NAXIS3": 4, "CRVAL1": 217.3266477, "CRVAL2": -3.4444994, "CRPIX1": 64.5, "CRPIX2": 64.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [33.536000000000016, 33.536000000000016]}`
- **Interpretation (why this is evidence):** The cutout is the primary imaging evidence for the host: a griz FITS cube calibrated in nanomaggies with a TAN WCS that maps the Tractor and Gaia positions onto pixels. It is used to measure the local sky noise and 5-sigma depth, to run a matched-filter source search, and to compare the image with the Tractor neighbours.
- **Caveats:** The cutout is a coadd of exposures spanning years (the Tractor rows give MJD 57123-59352 for this brick). The bright host is saturated; the viewer fills the masked core with a constant 10 nanomaggies per pixel, which is not real flux. Pixel values are in nanomaggies (AB = 22.5 - 2.5 log10(flux)).
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&size=128>

### EV-LEGACY-0008 — JPL SBDB lookup for '433': 433 Eros (A898 PA) (Amor class, orbit solution 659), H = 10.4, G = 0.46, diameter = 16.84 km, albedo = 0.25, rotation period = 5.27 h, spectral type S.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "433", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T10:02:09Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0008_sbdb.api` · 12,074 bytes · `unknown`
- **SHA-256:** `5d7c8cb848eb3a18509a3fcfcbea811d9c7affc4312ad7d06f3a7831b2cd5f0a`
- **Excerpt from the raw response:** `{"object": {"orbit_id": "659", "kind": "an", "des": "433", "prefix": null, "pha": false, "fullname": "433 Eros (A898 PA)", "spkid": "20000433", "orbit_class": {"code": "AMO", "name": "Amor"}, "shortname": "433 Eros", "neo": true}, "phys_par": [{"title": "absolute magnitude", "desc": "absolute magnitude (magnitude at 1 au from Sun and observer)", "sigma": null, "ref": "E2026L10", "name": "H", "value": "10.40", "units": null, "notes": null}, {"title": "magnitude slope", "value": "0.46", "notes": "Fit", "units": null, "ref": "PDS3 (MPC 17258)", "name": "G", "sigma": null, "desc": "magnitude slope parameter used in the standard asteroid H/G magnitude law"}, {"name": "diameter", "ref": "Yeomans et al. (2000) Science v.289,pp.2085-2088", "units": "km", "notes": "sphere having the measured volume of 2503 +/- 25 km^3", "value": "16.84", "desc": "effective body diameter", "sigma": "0.06", "title": "diameter"}, {"title": "extent", "ref": "Veverka et al. (2000) Science v.289,pp.2088-2097", "name": "extent", "value": "34.4x11.2x11.2", "notes": null, "units": "km", "desc": "tri(or bi)-axial body dimensions", "sigma": null}, {"notes": null, "units": "km^3/s^2", "value": "4.463e-04", "name": "GM", "ref": "Yeomans et al. (2000) Science v.289,pp.2085-2088", "sigma": "0.001e-04", "desc": "standard gravitational parameter: product of the mass (M) and gravitational constant (G)", "title": "GM"}, {"value": "2.67", "notes": "based on a volume of 2503 +/- 25 km^3. Porosity 10-30%.", "units": "g/cm^`
- **Interpretation (why this is evidence):** The SBDB record supplies the physical parameters needed to predict Eros's brightness. H = 10.4 is the absolute magnitude and G = 0.46 is JPL's slope parameter for Eros (it is unusually high compared with the default 0.15 because Eros is a high-albedo S-type with a strong opposition surge); together with the heliocentric and geocentric distances and the phase angle from Horizons they give the apparent V magnitude.
- **Caveats:** H and G are phase-curve parameters fitted to photometry; Eros is an elongated rotating body (5.27 h, 34 x 11 x 11 km) so its brightness can vary by ~0.5-1 mag with rotation phase around the mean HG prediction. The predicted V magnitude is also a V-band value, while Legacy Survey observes griz bands, so the comparison with r-band depth is approximate.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1>

### EV-LEGACY-0009 — JPL Horizons geocentric observer ephemeris for (433) Eros (COMMAND='433', CENTER='500@399'), 2014-01-01 to 2019-12-31 UT, step 10 d, QUANTITIES='1,20,24': 220 rows; RA spans 0.0-23.7 deg (wrapping through 0 h) and Dec spans -37.0 to 62.1 deg; maximum motion 23.81 deg per 10 d.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-01-01%27&STOP_TIME=%272019-12-31%27&STEP_SIZE=%2710d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "2014-01-01", "STOP_TIME": "2019-12-31", "STEP_SIZE": "10d", "QUANTITIES": "1,20,24"}`
- **Retrieved (UTC):** 2026-12-21T10:02:10Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0009_horizons.api` · 27,790 bytes · `unknown`
- **SHA-256:** `7e448d72c1c2c3da71ff57cd6e46c9fedd79e45af58c9eb5ef50200cc8d38e18`
- **Excerpt from the raw response:** `[{"date": "2014-Jan-01 00:00", "mjd": 56658.0, "jd": 2456658.5, "ra_deg": 14.625044444444445, "dec_deg": -23.54136111111111, "r_au": null, "delta_au": 1.48775328864012, "deldot_kms": -2.8248266, "rdot_kms": null, "phase_angle_deg": 40.9712}, {"date": "2014-Jan-11 00:00", "mjd": 56668.0, "jd": 2456668.5, "ra_deg": 15.143925, "dec_deg": -26.568944444444444, "r_au": null, "delta_au": 1.46956096826638, "deldot_kms": -3.4896731, "rdot_kms": null, "phase_angle_deg": 41.2207}, {"date": "2014-Jan-21 00:00", "mjd": 56678.0, "jd": 2456678.5, "ra_deg": 15.6617, "dec_deg": -29.149, "r_au": null, "delta_au": 1.44721369628583, "deldot_kms": -4.2730924, "rdot_kms": null, "phase_angle_deg": 41.4715}, {"date": "2019-Dec-21 00:00", "mjd": 58838.0, "jd": 2458838.5, "ra_deg": 19.52718611111111, "dec_deg": -21.880805555555558, "r_au": null, "delta_au": 2.65037328842712, "deldot_kms": 7.4281204, "rdot_kms": null, "phase_angle_deg": 12.2661}, {"date": "2019-Dec-31 00:00", "mjd": 58848.0, "jd": 2458848.5, "ra_deg": 19.93423888888889, "dec_deg": -20.41097222222222, "r_au": null, "delta_au": 2.68842058812792, "deldot_kms": 5.735511, "rdot_kms": null, "phase_angle_deg": 9.9901}]`
- **Interpretation (why this is evidence):** The Horizons table is the predicted astrometric track (ICRF RA/Dec, geocentric range Delta and range-rate, and the Sun-target-observer phase angle S-T-O) of Eros across the DR10 era. Because Eros is a near-Earth object, its apparent path loops across most of the sky over six years (Dec -37 to +62 deg, RA through 24 h), so the full-sky bounding box is useless for locating bricks: the track must be cut into compact apparition windows.
- **Caveats:** The 10-day sampling is much coarser than Eros's apparent motion (up to ~0.9 deg/day near close approach); linear interpolation between samples locates brick crossings only to ~0.1-0.3 deg, which is why exact Horizons positions are queried at each brick epoch afterwards. Coordinates are geocentric (CENTER='500@399') astrometric ICRF, appropriate for comparing with the astrometric Legacy Survey catalog.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-01-01%27&STOP_TIME=%272019-12-31%27&STEP_SIZE=%2710d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0010 — NOIRLab Astro Data Lab TAP (ls_dr10.bricks) returns 276 DR10 bricks in the bounding box of the 2016-Jan-01 00:00 to 2016-Mar-11 00:00 segment of Eros's track (RA 16.47-20.30 deg, Dec -29.98 to -25.61 deg).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608>
- **Query parameters:** `{"table": "ls_dr10.bricks", "ADQL": "select brickname, brickid, ra, dec, ra1, ra2, dec1, dec2 from ls_dr10.bricks where ra2>=16.465 and ra1<=20.300 and dec2>=-29.981 and dec1<=-25.608"}`
- **Retrieved (UTC):** 2026-12-21T10:03:26Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0010_sync.bin` · 47,193 bytes · `unknown`
- **SHA-256:** `1af3db9aa4d396bf165e7a6a38e768a82870601206f8481b9c9035bf7729e2ca`
- **Excerpt from the raw response:** `[{"brickname": "0165m300", "brickid": 165301, "ra": 16.56, "dec": -30.0, "ra1": 16.415999999999997, "ra2": 16.704000000000008, "dec1": -30.125, "dec2": -29.875}, {"brickname": "0168m300", "brickid": 165302, "ra": 16.848, "dec": -30.0, "ra1": 16.704000000000008, "ra2": 16.99200000000002, "dec1": -30.125, "dec2": -29.875}, {"brickname": "0171m300", "brickid": 165303, "ra": 17.136, "dec": -30.0, "ra1": 16.99200000000002, "ra2": 17.279999999999973, "dec1": -30.125, "dec2": -29.875}]`
- **Interpretation (why this is evidence):** The bricks table defines the 0.25-deg x 0.25-deg DR10 coadd tiles and their exact sky bounds. Querying only the bounding box of a compact apparition segment keeps the result small (hundreds of bricks) and allows the track-brick intersection to be computed exactly in Python.
- **Caveats:** The bricks table lists the DR10 brick tiling; some listed bricks have no Tractor sources (not observed/processed), which is checked through the Tractor rows below. Brick RA bounds can be slightly non-uniform because they follow the survey's custom brick grid, so the Python point-in-brick test uses the tabulated ra1/ra2/dec1/dec2.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickname%2C+brickid%2C+ra%2C+dec%2C+ra1%2C+ra2%2C+dec1%2C+dec2+from+ls_dr10.bricks+where+ra2%3E%3D16.465+and+ra1%3C%3D20.300+and+dec2%3E%3D-29.981+and+dec1%3C%3D-25.608>

### EV-LEGACY-0011 — ls_dr10.tractor MJD coverage for 16 candidate bricks crossed by Eros (16 have Tractor rows): brick 166555: mjd_min = 56930.22, mjd_max = 58452.20, n = 9794; brick 166556: mjd_min = 56930.22, mjd_max = 58452.20, n = 11085; brick 167806: mjd_min = 56930.22, mjd_max = 58452.20, n = 8301; brick 167809: mjd_min = 56930.22, mjd_max = 58452.20, n = 10005; brick 169062: mjd_min = 56930.22, mjd_max = 58452.19, n = 9680; brick 169066: mjd_min = 56930.22, mjd_max = 58452.20, n = 9517; brick 170319: mjd_min = 56930.22, mjd_max = 58452.19, n = 9962; brick 170325: mjd_min = 56930.22, mjd_max = 58452.20, n = 9339; brick 171588: mjd_min = 56930.22, mjd_max = 58452.20, n = 9369; brick 172853: mjd_min = 56894.33, mjd_max = 58452.20, n = 10260; brick 175391: mjd_min = 56894.33, mjd_max = 58452.19, n = 10517; brick 176666: mjd_min = 56894.33, mjd_max = 58452.19, n = 10289; brick 177943: mjd_min = 56894.33, mjd_max = 58452.19, n = 10822; brick 180506: mjd_min = 56894.33, mjd_max = 58452.19, n = 11039; brick 183080: mjd_min = 56894.33, mjd_max = 58451.14, n = 10711; brick 184373: mjd_min = 56907.27, mjd_max = 58451.14, n = 10622

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+min%28mjd_min%29+as+mjd_min%2C+max%28mjd_max%29+as+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+169062%2C+167806%2C+166555%2C+166556%2C+167809%2C+169066%2C+170325%2C+171588%2C+172853%2C+175391%2C+176666%2C+177943%2C+180506%2C+183080%2C+184373%29+group+by+brickid>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select brickid, min(mjd_min) as mjd_min, max(mjd_max) as mjd_max, count(*) as n from ls_dr10.tractor where brickid in (170319, 169062, 167806, 166555, 166556, 167809, 169066, 170325, 171588, 172853, 175391, 176666, 177943, 180506, 183080, 184373) group by brickid"}`
- **Retrieved (UTC):** 2026-12-21T10:04:58Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0011_sync.bin` · 2,422 bytes · `unknown`
- **SHA-256:** `9b6a62edba25b4069a8fda628cbd9b2f3a6f9d24f9fa45c3463af4128d7dcc2b`
- **Excerpt from the raw response:** `[{"brickid": 166555, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 9794}, {"brickid": 166556, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 11085}, {"brickid": 167806, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 8301}, {"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 10005}, {"brickid": 169062, "mjd_min": 56930.22107030259, "mjd_max": 58452.19454523074, "n": 9680}, {"brickid": 169066, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 9517}, {"brickid": 170319, "mjd_min": 56930.22107030259, "mjd_max": 58452.19454523074, "n": 9962}, {"brickid": 170325, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 9339}, {"brickid": 171588, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 9369}, {"brickid": 172853, "mjd_min": 56894.32609879259, "mjd_max": 58452.19729228074, "n": 10260}, {"brickid": 175391, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "n": 10517}, {"brickid": 176666, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "n": 10289}, {"brickid": 177943, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "n": 10822}, {"brickid": 180506, "mjd_min": 56894.32609879259, "mjd_max": 58452.19181980075, "n": 11039}, {"brickid": 183080, "mjd_min": 56894.32609879259, "mjd_max": 58451.14439398074, "n": 10711}, {"brickid": 184373, "mjd_min": 56907.2716358526, "mjd_max": 58451.14439398074, "n": 10622}]`
- **Interpretation (why this is evidence):** For each brick, min(mjd_min) and max(mjd_max) over its Tractor rows bracket every exposure that contributed to the coadd. Comparing the crossing MJD with this range tells us whether Eros crossed the brick before, during or after the period in which the brick was imaged.
- **Caveats:** The range [mjd_min, mjd_max] spans all visits to the brick and can be years wide; being inside the range is necessary but not sufficient for a contemporaneous exposure. The distinct exposure epochs are extracted separately. Bricks with zero Tractor rows are listed in ls_dr10.bricks but have no DR10 catalog data and are excluded.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+min%28mjd_min%29+as+mjd_min%2C+max%28mjd_max%29+as+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+169062%2C+167806%2C+166555%2C+166556%2C+167809%2C+169066%2C+170325%2C+171588%2C+172853%2C+175391%2C+176666%2C+177943%2C+180506%2C+183080%2C+184373%29+group+by+brickid>

### EV-LEGACY-0012 — ls_dr10.tractor distinct (mjd_min, mjd_max) pairs with source counts for the 4 selected bricks: 83 rows; distinct contributing-exposure epochs per brick: 0169m290: 10 visits; 0182m295: 13 visits; 0190m280: 9 visits; 0198m262: 6 visits

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+mjd_min%2C+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+167809%2C+175391%2C+184373%29+group+by+brickid%2C+mjd_min%2C+mjd_max+order+by+brickid%2C+n+desc>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select brickid, mjd_min, mjd_max, count(*) as n from ls_dr10.tractor where brickid in (170319, 167809, 175391, 184373) group by brickid, mjd_min, mjd_max order by brickid, n desc"}`
- **Retrieved (UTC):** 2026-12-21T10:06:14Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0012_sync.bin` · 8,444 bytes · `unknown`
- **SHA-256:** `9a90ac2a1894f198a68a286be1459a03b1ecd17a632df9c7df52825009a79cb2`
- **Excerpt from the raw response:** `[{"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58452.19729228074, "n": 7342}, {"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58058.09389791074, "n": 731}, {"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58098.15851261074, "n": 636}, {"brickid": 167809, "mjd_min": 56930.22244519259, "mjd_max": 58452.19729228074, "n": 490}, {"brickid": 167809, "mjd_min": 57046.05037712259, "mjd_max": 58452.19729228074, "n": 388}, {"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58412.16641141075, "n": 120}, {"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58452.19592773075, "n": 58}, {"brickid": 167809, "mjd_min": 57269.39708386667, "mjd_max": 58452.19729228074, "n": 53}, {"brickid": 167809, "mjd_min": 57046.05037712259, "mjd_max": 58098.15851261074, "n": 52}, {"brickid": 167809, "mjd_min": 57035.07725612258, "mjd_max": 58452.19729228074, "n": 50}, {"brickid": 167809, "mjd_min": 56930.22244519259, "mjd_max": 58058.09389791074, "n": 25}, {"brickid": 167809, "mjd_min": 56930.22107030259, "mjd_max": 58029.14750887073, "n": 21}]`
- **Interpretation (why this is evidence):** Each Tractor source was modelled in a subset of the brick's exposures, so its mjd_min and mjd_max are mid-times of actual contributing exposures. Collecting the distinct mjd_min and mjd_max values across all sources in a brick (and merging values within 0.05 day that come from the same exposure) reconstructs the list of visit epochs that built the coadd. This is the decisive test: an asteroid can only appear in the coadd if a visit epoch is within minutes-to-hours of its crossing.
- **Caveats:** This reconstructs exposure epochs only from sources that were modelled; an exposure with no modelled sources would be missed. Sub-pixel header differences split one exposure into values differing by ~0.001 day, merged by the 0.05-day clustering. mjd_min/mjd_max are exposure mid-times in the Tractor convention.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+brickid%2C+mjd_min%2C+mjd_max%2C+count%28%2A%29+as+n+from+ls_dr10.tractor+where+brickid+in+%28170319%2C+167809%2C+175391%2C+184373%29+group+by+brickid%2C+mjd_min%2C+mjd_max+order+by+brickid%2C+n+desc>

### EV-LEGACY-0013 — JPL Horizons observer ephemeris for (433) Eros at 2014-09-30 05:18 UTC (JD 2456930.72107, first contributing exposure (mjd_min) of brick 0169m290): RA = 18.48518 deg, Dec = -21.71389 deg, r = 1.7775 au, Delta = 1.4688 au, phase angle = 34.29 deg, expected V = 13.47 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2456930.72107", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2014-09-30 05:18:20"}`
- **Retrieved (UTC):** 2026-12-21T10:06:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0013_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `c40f082932668743e5badec3fb8002085696648c19f26e1fb4fa988e02bd3658`
- **Excerpt from the raw response:** `{"date": "2014-Sep-30 05:18:20.448", "mjd": 56930.22107, "jd": 2456930.72107, "ra_deg": 18.485180555555555, "dec_deg": -21.71388888888889, "r_au": 1.777535286818, "delta_au": 1.46881664455114, "deldot_kms": 18.1888422, "rdot_kms": -0.7899386, "phase_angle_deg": 34.2912}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_min epoch of brick 0169m290. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.47 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0014 — JPL Horizons observer ephemeris for (433) Eros at 2016-01-02 07:30 UTC (JD 2457389.81250, interpolated brick crossing of brick 0169m290): RA = 16.83216 deg, Dec = -29.00386 deg, r = 1.5246 au, Delta = 2.3314 au, phase angle = 17.14 deg, expected V = 13.75 (G = 0.46); inside brick bounds: True.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457389.81250%27&STOP_TIME=%27JD2457390.01250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2457389.81250", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2016-01-02 07:30:00"}`
- **Retrieved (UTC):** 2026-12-21T10:06:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0014_horizons.api` · 7,902 bytes · `unknown`
- **SHA-256:** `3901ac7fc18892cb657dc1f80e78a05ee2790c7e2a1e6618d04b2e2005b2ca44`
- **Excerpt from the raw response:** `{"date": "2016-Jan-02 07:30", "mjd": 57389.3125, "jd": 2457389.8125, "ra_deg": 16.832155555555556, "dec_deg": -29.00386111111111, "r_au": 1.524577012954, "delta_au": 2.3314328463063, "deldot_kms": -1.7634338, "rdot_kms": 5.1406992, "phase_angle_deg": 17.1434}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the cross epoch of brick 0169m290. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.75 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is inside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457389.81250%27&STOP_TIME=%27JD2457390.01250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0015 — JPL Horizons observer ephemeris for (433) Eros at 2018-11-30 04:40 UTC (JD 2458452.69455, last contributing exposure (mjd_max) of brick 0169m290): RA = 4.51899 deg, Dec = 62.26197 deg, r = 1.2261 au, Delta = 0.2962 au, phase angle = 31.64 deg, expected V = 9.12 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69455%27&STOP_TIME=%27JD2458452.89455%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2458452.69455", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2018-11-30 04:40:08"}`
- **Retrieved (UTC):** 2026-12-21T10:06:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0015_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `5c798094995635c80d9dbb978662a636758b3fb1016ae21ff2b940a2e7339a61`
- **Excerpt from the raw response:** `{"date": "2018-Nov-30 04:40:09.120", "mjd": 58452.19455, "jd": 2458452.69455, "ra_deg": 4.518988888888889, "dec_deg": 62.26197222222222, "r_au": 1.226098353365, "delta_au": 0.29615657088298, "deldot_kms": -6.125925, "rdot_kms": -4.5709294, "phase_angle_deg": 31.6383}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_max epoch of brick 0169m290. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 9.12 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69455%27&STOP_TIME=%27JD2458452.89455%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0016 — JPL Horizons observer ephemeris for (433) Eros at 2014-09-30 05:18 UTC (JD 2456930.72107, first contributing exposure (mjd_min) of brick 0182m295): RA = 18.48518 deg, Dec = -21.71389 deg, r = 1.7775 au, Delta = 1.4688 au, phase angle = 34.29 deg, expected V = 13.47 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2456930.72107", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2014-09-30 05:18:20"}`
- **Retrieved (UTC):** 2026-12-21T10:06:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0016_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `c40f082932668743e5badec3fb8002085696648c19f26e1fb4fa988e02bd3658`
- **Excerpt from the raw response:** `{"date": "2014-Sep-30 05:18:20.448", "mjd": 56930.22107, "jd": 2456930.72107, "ra_deg": 18.485180555555555, "dec_deg": -21.71388888888889, "r_au": 1.777535286818, "delta_au": 1.46881664455114, "deldot_kms": 18.1888422, "rdot_kms": -0.7899386, "phase_angle_deg": 34.2912}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_min epoch of brick 0182m295. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.47 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456930.72107%27&STOP_TIME=%27JD2456930.92107%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0017 — JPL Horizons observer ephemeris for (433) Eros at 2016-01-27 01:30 UTC (JD 2457414.56250, interpolated brick crossing of brick 0182m295): RA = 18.06465 deg, Dec = -29.62181 deg, r = 1.5941 au, Delta = 2.2830 au, phase angle = 21.25 deg, expected V = 13.89 (G = 0.46); inside brick bounds: True.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457414.56250%27&STOP_TIME=%27JD2457414.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2457414.56250", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2016-01-27 01:30:00"}`
- **Retrieved (UTC):** 2026-12-21T10:06:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0017_horizons.api` · 7,902 bytes · `unknown`
- **SHA-256:** `abca94ecfffaabe00b3529c718f9e2490cfcc483bb8e3f82d48549bc4388b6c9`
- **Excerpt from the raw response:** `{"date": "2016-Jan-27 01:30", "mjd": 57414.0625, "jd": 2457414.5625, "ra_deg": 18.06465, "dec_deg": -29.621805555555557, "r_au": 1.594094279097, "delta_au": 2.28302472666688, "deldot_kms": -5.0543116, "rdot_kms": 4.5599224, "phase_angle_deg": 21.2475}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the cross epoch of brick 0182m295. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.89 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is inside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457414.56250%27&STOP_TIME=%27JD2457414.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0018 — JPL Horizons observer ephemeris for (433) Eros at 2018-11-30 04:44 UTC (JD 2458452.69729, last contributing exposure (mjd_max) of brick 0182m295): RA = 4.51894 deg, Dec = 62.26197 deg, r = 1.2261 au, Delta = 0.2961 au, phase angle = 31.64 deg, expected V = 9.12 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69729%27&STOP_TIME=%27JD2458452.89729%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2458452.69729", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2018-11-30 04:44:06"}`
- **Retrieved (UTC):** 2026-12-21T10:06:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0018_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `d3d9339d70446ae558920844df5a0f229bc88bb4135addd1d62730f74869aa50`
- **Excerpt from the raw response:** `{"date": "2018-Nov-30 04:44:05.856", "mjd": 58452.19729, "jd": 2458452.69729, "ra_deg": 4.518938888888889, "dec_deg": 62.26197222222222, "r_au": 1.226091119898, "delta_au": 0.29614687686965, "deldot_kms": -6.1256197, "rdot_kms": -4.5708079, "phase_angle_deg": 31.6381}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_max epoch of brick 0182m295. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 9.12 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69729%27&STOP_TIME=%27JD2458452.89729%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0019 — JPL Horizons observer ephemeris for (433) Eros at 2014-08-25 07:49 UTC (JD 2456894.82610, first contributing exposure (mjd_min) of brick 0190m280): RA = 17.80376 deg, Dec = -25.32719 deg, r = 1.7806 au, Delta = 1.0942 au, phase angle = 30.83 deg, expected V = 12.75 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456894.82610%27&STOP_TIME=%27JD2456895.02610%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2456894.82610", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2014-08-25 07:49:34"}`
- **Retrieved (UTC):** 2026-12-21T10:06:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0019_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `e56abfc5185962b77f41309438130d7846c04df03776249616be004164f8a85a`
- **Excerpt from the raw response:** `{"date": "2014-Aug-25 07:49:35.040", "mjd": 56894.3261, "jd": 2456894.8261, "ra_deg": 17.803755555555558, "dec_deg": -25.327194444444444, "r_au": 1.780578591566, "delta_au": 1.09419569135197, "deldot_kms": 17.2095913, "rdot_kms": 0.4968747, "phase_angle_deg": 30.8261}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_min epoch of brick 0190m280. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 12.75 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456894.82610%27&STOP_TIME=%27JD2456895.02610%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0020 — JPL Horizons observer ephemeris for (433) Eros at 2016-02-21 01:30 UTC (JD 2457439.56250, interpolated brick crossing of brick 0190m280): RA = 19.21398 deg, Dec = -28.12806 deg, r = 1.6549 au, Delta = 2.1843 au, phase angle = 25.37 deg, expected V = 13.97 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457439.56250%27&STOP_TIME=%27JD2457439.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2457439.56250", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2016-02-21 01:30:00"}`
- **Retrieved (UTC):** 2026-12-21T10:06:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0020_horizons.api` · 7,902 bytes · `unknown`
- **SHA-256:** `4e2c1aa721be7bc3eb2f9e85ef410f4b4252e0f3c8a8bfcae7052c8f3218d40a`
- **Excerpt from the raw response:** `{"date": "2016-Feb-21 01:30", "mjd": 57439.0625, "jd": 2457439.5625, "ra_deg": 19.213980555555555, "dec_deg": -28.128055555555555, "r_au": 1.654900849517, "delta_au": 2.18429389579806, "deldot_kms": -8.6114676, "rdot_kms": 3.8456902, "phase_angle_deg": 25.3738}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the cross epoch of brick 0190m280. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.97 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457439.56250%27&STOP_TIME=%27JD2457439.76250%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0021 — JPL Horizons observer ephemeris for (433) Eros at 2018-11-30 04:36 UTC (JD 2458452.69182, last contributing exposure (mjd_max) of brick 0190m280): RA = 4.51904 deg, Dec = 62.26197 deg, r = 1.2261 au, Delta = 0.2962 au, phase angle = 31.64 deg, expected V = 9.12 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69182%27&STOP_TIME=%27JD2458452.89182%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2458452.69182", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2018-11-30 04:36:13"}`
- **Retrieved (UTC):** 2026-12-21T10:06:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0021_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `dd2737c649be0a46bb0fbe559535f0f92b2edd6baf880a1339a6298183ea8085`
- **Excerpt from the raw response:** `{"date": "2018-Nov-30 04:36:13.248", "mjd": 58452.19182, "jd": 2458452.69182, "ra_deg": 4.519038888888889, "dec_deg": 62.26197222222222, "r_au": 1.226105560624, "delta_au": 0.29616622999714, "deldot_kms": -6.1262291, "rdot_kms": -4.5710504, "phase_angle_deg": 31.6384}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_max epoch of brick 0190m280. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 9.12 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458452.69182%27&STOP_TIME=%27JD2458452.89182%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0022 — JPL Horizons observer ephemeris for (433) Eros at 2014-09-07 06:31 UTC (JD 2456907.77164, first contributing exposure (mjd_min) of brick 0198m262): RA = 17.98511 deg, Dec = -23.86036 deg, r = 1.7826 au, Delta = 1.2266 au, phase angle = 33.02 deg, expected V = 13.05 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456907.77164%27&STOP_TIME=%27JD2456907.97164%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2456907.77164", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2014-09-07 06:31:09"}`
- **Retrieved (UTC):** 2026-12-21T10:06:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0022_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `99e401450ff48448c9b1beaac696da615628d51882a124496caaa989c087ddc0`
- **Excerpt from the raw response:** `{"date": "2014-Sep-07 06:31:09.696", "mjd": 56907.27164, "jd": 2456907.77164, "ra_deg": 17.98511388888889, "dec_deg": -23.860361111111114, "r_au": 1.782558152123, "delta_au": 1.22659799187206, "deldot_kms": 18.0787019, "rdot_kms": 0.0325577, "phase_angle_deg": 33.0187}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_min epoch of brick 0198m262. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.05 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2456907.77164%27&STOP_TIME=%27JD2456907.97164%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0023 — JPL Horizons observer ephemeris for (433) Eros at 2016-03-07 10:30 UTC (JD 2457454.93750, interpolated brick crossing of brick 0198m262): RA = 19.85795 deg, Dec = -26.38364 deg, r = 1.6869 au, Delta = 2.0983 au, phase angle = 27.78 deg, expected V = 13.98 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457454.93750%27&STOP_TIME=%27JD2457455.13750%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2457454.93750", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2016-03-07 10:30:00"}`
- **Retrieved (UTC):** 2026-12-21T10:06:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0023_horizons.api` · 7,902 bytes · `unknown`
- **SHA-256:** `712df5ba700f0369131d74788ab6d6a9824592e274a3805c5c4587cc75d537cf`
- **Excerpt from the raw response:** `{"date": "2016-Mar-07 10:30", "mjd": 57454.4375, "jd": 2457454.9375, "ra_deg": 19.857950000000002, "dec_deg": -26.38363888888889, "r_au": 1.686930248706, "delta_au": 2.09828838491809, "deldot_kms": -10.7585254, "rdot_kms": 3.3636734, "phase_angle_deg": 27.779}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the cross epoch of brick 0198m262. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 13.98 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2457454.93750%27&STOP_TIME=%27JD2457455.13750%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0024 — JPL Horizons observer ephemeris for (433) Eros at 2018-11-29 03:27 UTC (JD 2458451.64439, last contributing exposure (mjd_max) of brick 0198m262): RA = 4.53827 deg, Dec = 62.25231 deg, r = 1.2289 au, Delta = 0.2999 au, phase angle = 31.71 deg, expected V = 9.16 (G = 0.46); inside brick bounds: False.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458451.64439%27&STOP_TIME=%27JD2458451.84439%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "CENTER": "500@399", "START_TIME": "JD2458451.64439", "STEP_SIZE": "1d", "QUANTITIES": "1,19,20,24", "epoch_utc": "2018-11-29 03:27:55"}`
- **Retrieved (UTC):** 2026-12-21T10:06:17Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0024_horizons.api` · 7,944 bytes · `unknown`
- **SHA-256:** `7adf1eb49314c8fde2bb3f436dcdba608906e909684c63fc385ea212dfc811e0`
- **Excerpt from the raw response:** `{"date": "2018-Nov-29 03:27:55.296", "mjd": 58451.14439, "jd": 2458451.64439, "ra_deg": 4.538266666666667, "dec_deg": 62.25230555555556, "r_au": 1.228884769923, "delta_au": 0.29990751146415, "deldot_kms": -6.242647, "rdot_kms": -4.6169318, "phase_angle_deg": 31.7145}`
- **Interpretation (why this is evidence):** Exact Horizons position and geometry of Eros at the mjd_max epoch of brick 0198m262. The heliocentric distance r, geocentric distance Delta and phase angle alpha give the predicted apparent V magnitude 9.16 through the HG system with Eros's SBDB parameters (H = 10.4, G = 0.46). The predicted position is outside the RA/Dec bounds of the brick at this epoch.
- **Caveats:** QUANTITIES='1,19,20,24' extends the track's '1,20,24' by the heliocentric range r (quantity 19) needed for the HG magnitude. The HG magnitude is a rotation-averaged V-band value; Eros's 5.27 h rotation and elongated shape cause ~0.5-1 mag variations, and Legacy Survey r band differs slightly from V. Geocentric astrometric positions ignore topocentric parallax (a few arcsec at most).
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%27JD2458451.64439%27&STOP_TIME=%27JD2458451.84439%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C19%2C20%2C24%27&CSV_FORMAT=%27YES%27>

### EV-LEGACY-0025 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0169m290 mjd_min epoch 2014-09-30 05:18:20 UTC: RA = 18.485181, Dec = -21.713889. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 18.485180555555555, "dec": -21.71388888888889, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:17Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0025_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `f7e7e2f98f72e7218e4e51f336e056482c1d9c53c0a442e1edb0cb06e3bceb10`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 18.4851805555556, "CRVAL2": -21.7138888888889, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64>

### EV-LEGACY-0026 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0169m290 cross epoch 2016-01-02 07:30:00 UTC: RA = 16.832156, Dec = -29.003861. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=16.832155555555556&dec=-29.00386111111111&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 16.832155555555556, "dec": -29.00386111111111, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0026_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `f4491744028c367f1e54f9bc9d1c1e13c5bc1a18a76bc81891a86d523eea5cc0`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 16.8321555555556, "CRVAL2": -29.0038611111111, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=16.832155555555556&dec=-29.00386111111111&layer=ls-dr10&size=64>

### EV-LEGACY-0027 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0169m290 mjd_max epoch 2018-11-30 04:40:08 UTC: RA = 4.518989, Dec = 62.261972. The cutout service returned HTTP 500 (145 bytes, unknown content type), i.e. no FITS image for this position.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518988888888889&dec=62.26197222222222&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 4.518988888888889, "dec": 62.26197222222222, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:30Z
- **HTTP status:** 500
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0027_cutout.fits` · 145 bytes · `unknown`
- **SHA-256:** `fd62a53afdd49595ccd111b6ac06466a1690e7c8da4aeb0e884b5e0f4e937624`
- **Excerpt from the raw response:** `
<!doctype html>
<html lang="en">
<head>
  <title>Server Error (500)</title>
</head>
<body>
  <h1>Server Error (500)</h1><p></p>
</body>
</html>
`
- **Interpretation (why this is evidence):** The Legacy Survey cutout service has no ls-dr10 image at this position (it answered with an error page, not a FITS cube). This predicted position therefore lies outside the DR10 footprint or in a gap, and no imaging test is possible there.
- **Caveats:** An HTTP error from the cutout service is treated as 'no DR10 coverage at this position'; the raw error page is stored as evidence.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518988888888889&dec=62.26197222222222&layer=ls-dr10&size=64>

### EV-LEGACY-0028 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0182m295 mjd_min epoch 2014-09-30 05:18:20 UTC: RA = 18.485181, Dec = -21.713889. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 18.485180555555555, "dec": -21.71388888888889, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0028_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `f7e7e2f98f72e7218e4e51f336e056482c1d9c53c0a442e1edb0cb06e3bceb10`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 18.4851805555556, "CRVAL2": -21.7138888888889, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=18.485180555555555&dec=-21.71388888888889&layer=ls-dr10&size=64>

### EV-LEGACY-0029 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0182m295 cross epoch 2016-01-27 01:30:00 UTC: RA = 18.064650, Dec = -29.621806. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=18.06465&dec=-29.621805555555557&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 18.06465, "dec": -29.621805555555557, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0029_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `ca0843d3c46ff9eda69ca6d1b910c9d1b7063fd782780bf681e414db2bf334ce`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 18.06465, "CRVAL2": -29.6218055555556, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=18.06465&dec=-29.621805555555557&layer=ls-dr10&size=64>

### EV-LEGACY-0030 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0182m295 mjd_max epoch 2018-11-30 04:44:06 UTC: RA = 4.518939, Dec = 62.261972. The cutout service returned HTTP 500 (145 bytes, unknown content type), i.e. no FITS image for this position.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518938888888889&dec=62.26197222222222&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 4.518938888888889, "dec": 62.26197222222222, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:43Z
- **HTTP status:** 500
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0030_cutout.fits` · 145 bytes · `unknown`
- **SHA-256:** `fd62a53afdd49595ccd111b6ac06466a1690e7c8da4aeb0e884b5e0f4e937624`
- **Excerpt from the raw response:** `
<!doctype html>
<html lang="en">
<head>
  <title>Server Error (500)</title>
</head>
<body>
  <h1>Server Error (500)</h1><p></p>
</body>
</html>
`
- **Interpretation (why this is evidence):** The Legacy Survey cutout service has no ls-dr10 image at this position (it answered with an error page, not a FITS cube). This predicted position therefore lies outside the DR10 footprint or in a gap, and no imaging test is possible there.
- **Caveats:** An HTTP error from the cutout service is treated as 'no DR10 coverage at this position'; the raw error page is stored as evidence.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.518938888888889&dec=62.26197222222222&layer=ls-dr10&size=64>

### EV-LEGACY-0031 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0190m280 mjd_min epoch 2014-08-25 07:49:34 UTC: RA = 17.803756, Dec = -25.327194. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=17.803755555555558&dec=-25.327194444444444&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 17.803755555555558, "dec": -25.327194444444444, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:44Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0031_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `5356f36e029ea395161a61e1247d4ba914d962b10ea56ce86413c57d9fafeb31`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 17.8037555555556, "CRVAL2": -25.3271944444444, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=17.803755555555558&dec=-25.327194444444444&layer=ls-dr10&size=64>

### EV-LEGACY-0032 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0190m280 cross epoch 2016-02-21 01:30:00 UTC: RA = 19.213981, Dec = -28.128056. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=19.213980555555555&dec=-28.128055555555555&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 19.213980555555555, "dec": -28.128055555555555, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:45Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0032_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `17dfec782a10d9b41c8c84fb72bf0b3a59a177f1ee5f5a4b5627181fab9c3b0b`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 19.2139805555556, "CRVAL2": -28.1280555555556, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=19.213980555555555&dec=-28.128055555555555&layer=ls-dr10&size=64>

### EV-LEGACY-0033 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0190m280 mjd_max epoch 2018-11-30 04:36:13 UTC: RA = 4.519039, Dec = 62.261972. The cutout service returned HTTP 500 (145 bytes, unknown content type), i.e. no FITS image for this position.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.519038888888889&dec=62.26197222222222&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 4.519038888888889, "dec": 62.26197222222222, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:57Z
- **HTTP status:** 500
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0033_cutout.fits` · 145 bytes · `unknown`
- **SHA-256:** `fd62a53afdd49595ccd111b6ac06466a1690e7c8da4aeb0e884b5e0f4e937624`
- **Excerpt from the raw response:** `
<!doctype html>
<html lang="en">
<head>
  <title>Server Error (500)</title>
</head>
<body>
  <h1>Server Error (500)</h1><p></p>
</body>
</html>
`
- **Interpretation (why this is evidence):** The Legacy Survey cutout service has no ls-dr10 image at this position (it answered with an error page, not a FITS cube). This predicted position therefore lies outside the DR10 footprint or in a gap, and no imaging test is possible there.
- **Caveats:** An HTTP error from the cutout service is treated as 'no DR10 coverage at this position'; the raw error page is stored as evidence.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.519038888888889&dec=62.26197222222222&layer=ls-dr10&size=64>

### EV-LEGACY-0034 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0198m262 mjd_min epoch 2014-09-07 06:31:09 UTC: RA = 17.985114, Dec = -23.860361. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=17.98511388888889&dec=-23.860361111111114&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 17.98511388888889, "dec": -23.860361111111114, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:58Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0034_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `7061517caeaeab7384b90b1e106fa75c31072acc2f9571d106a0b8e4ded9a21b`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 17.9851138888889, "CRVAL2": -23.8603611111111, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=17.98511388888889&dec=-23.860361111111114&layer=ls-dr10&size=64>

### EV-LEGACY-0035 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0198m262 cross epoch 2016-03-07 10:30:00 UTC: RA = 19.857950, Dec = -26.383639. 69120 bytes; LegacySurvey DR10, BANDS = griz.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=19.857950000000002&dec=-26.38363888888889&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 19.857950000000002, "dec": -26.38363888888889, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:06:59Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0035_cutout.fits` · 69,120 bytes · `unknown`
- **SHA-256:** `33960d557c26d019f4487c4725cb799c0408e978532c4123ee93bb305af0b9d2`
- **Excerpt from the raw response:** `{"SURVEY": "LegacySurvey", "VERSION": "DR10", "BANDS": "griz", "NAXIS1": 64, "NAXIS2": 64, "NAXIS3": 4, "CRVAL1": 19.85795, "CRVAL2": -26.3836388888889, "CRPIX1": 32.5, "CRPIX2": 32.5, "CD1_1": -7.27777777777778e-05, "CD2_2": 7.27777777777778e-05, "pixel_scale_arcsec": 0.2620000000000001, "fov_arcsec": [16.768000000000008, 16.768000000000008]}`
- **Interpretation (why this is evidence):** This is the imaging test for this brick/epoch: the cutout is centred on the exact Horizons-predicted position, so the predicted pixel is the image centre. The r-band cutout is searched for a source within 2.0 arcsec (7.6 pixels) of the centre and its noise sets the 5-sigma depth against which the predicted magnitude is compared.
- **Caveats:** The cutout is a median coadd, not a single exposure; a moving object present in only one of several contributing exposures would be rejected or heavily attenuated. The cutout is centred on the predicted position, so it may straddle brick boundaries and include pixels from neighbouring coadds.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=19.857950000000002&dec=-26.38363888888889&layer=ls-dr10&size=64>

### EV-LEGACY-0036 — Legacy Survey DR10 cutout (layer ls-dr10, size 64) at the predicted position of (433) Eros for brick 0198m262 mjd_max epoch 2018-11-29 03:27:55 UTC: RA = 4.538267, Dec = 62.252306. The cutout service returned HTTP 500 (145 bytes, unknown content type), i.e. no FITS image for this position.

- **Source:** Legacy Survey viewer and cutout service — Legacy Survey viewer (legacysurvey.org)
- **Citations for this data/source:** [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d); [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/)
- **Landing page:** <https://www.legacysurvey.org/viewer>
- **Exact query / download URL:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.538266666666667&dec=62.25230555555556&layer=ls-dr10&size=64>
- **Query parameters:** `{"url": "https://www.legacysurvey.org/viewer/cutout.fits", "ra": 4.538266666666667, "dec": 62.25230555555556, "layer": "ls-dr10", "size": 64}`
- **Retrieved (UTC):** 2026-12-21T10:07:11Z
- **HTTP status:** 500
- **Raw response (byte-exact copy):** `runs/legacysurvey_asteroids/20261221T095826Z/evidence_raw/EV-LEGACY-0036_cutout.fits` · 145 bytes · `unknown`
- **SHA-256:** `fd62a53afdd49595ccd111b6ac06466a1690e7c8da4aeb0e884b5e0f4e937624`
- **Excerpt from the raw response:** `
<!doctype html>
<html lang="en">
<head>
  <title>Server Error (500)</title>
</head>
<body>
  <h1>Server Error (500)</h1><p></p>
</body>
</html>
`
- **Interpretation (why this is evidence):** The Legacy Survey cutout service has no ls-dr10 image at this position (it answered with an error page, not a FITS cube). This predicted position therefore lies outside the DR10 footprint or in a gap, and no imaging test is possible there.
- **Caveats:** An HTTP error from the cutout service is treated as 'no DR10 coverage at this position'; the raw error page is stored as evidence.
- **Links:** <https://www.legacysurvey.org/viewer/cutout.fits?ra=4.538266666666667&dec=62.25230555555556&layer=ls-dr10&size=64>
