# Legacy Survey DR10 known-object cross-match and imaging triage (`legacysurvey_asteroids`)

**What it does.** Two archival, known-object experiments on public DESI Legacy Imaging Surveys **DR10** data, each fully logged, cached and backed by raw evidence:

- **Part A - exoplanet host WASP-39.** Cross-match the NASA Exoplanet Archive position of the confirmed planet host WASP-39 with the DR10 **Tractor** catalog (NOIRLab Astro Data Lab TAP), the pre-computed **Tractor-Gaia DR3** cross-match table and the **Gaia DR3** archive; download the Legacy Survey **cutout** FITS cube, parse its TAN WCS, run a matched-filter source detection, compare detected peaks with the Tractor neighbours, and quantify **blend dilution** of the 2.34 % transit depth.
- **Part B - asteroid (433) Eros archival triage.** Take the JPL **SBDB** physical parameters (H, G, diameter) and a JPL **Horizons** 2014-2019 sky track, intersect the track with DR10 **brick** boundaries, measure each brick's Tractor exposure MJD coverage and reconstruct its actual visit epochs, predict Eros's position and V magnitude at the brick epochs, fetch DR10 **cutouts** at the predicted positions, search for a source there, and report an honest detection / non-detection verdict.

Both parts are cross-matches and triage of **known** objects. No discovery is claimed; non-detections and mismatches are reported plainly.

## Data sources and links

| Source | What is used | Link |
|---|---|---|
| NASA Exoplanet Archive TAP | `pscomppars` row for WASP-39 b (host position, transit depth, V, stellar radius) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| NOIRLab Astro Data Lab TAP | `ls_dr10.tractor` (cone/box search, full rows, brick MJD coverage and visit epochs), `ls_dr10.bricks`, `ls_dr10.x1p5__tractor__gaia_dr3__gaia_source` | <https://datalab.noirlab.edu/> · API `https://datalab.noirlab.edu/tap/sync` |
| ESA Gaia Archive TAP | `gaiadr3.gaia_source` cone search around WASP-39 | <https://gea.esac.esa.int/archive/> |
| Legacy Survey viewer cutout service | `cutout.fits?ra=...&dec=...&layer=ls-dr10&size=64|128` FITS cubes in nanomaggies with TAN WCS | <https://www.legacysurvey.org/viewer> · [DR10 description](https://www.legacysurvey.org/dr10/description/) |
| JPL Small-Body Database API | `sbdb.api?sstr=433&phys-par=1` physical parameters and orbit summary | <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html> |
| JPL Horizons API | Observer ephemerides (RA/Dec, r, Delta, S-T-O phase angle) for (433) Eros | <https://ssd.jpl.nasa.gov/horizons/> |

Legacy Survey reference: Dey, A. et al. 2019, AJ 157, 168, [doi:10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d).

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/legacysurvey_asteroids/run.py            # live; every response cached under data/cache/legacysurvey_asteroids/
python -u projects/legacysurvey_asteroids/run.py --offline  # reuse cached HTTP responses only (no network)
python -m pytest projects/legacysurvey_asteroids/tests -q
```

`--run-id ID` names the run directory, `--no-console` suppresses console output. Data Lab TAP is intermittently overloaded (it can return an HTTP 200 VOTable with `QUERY_STATUS = ERROR`, e.g. a JDBC pool timeout); `run.py` purges cached error VOTables before retrying and, if all live attempts fail, falls back to a previously cached valid VOTable (marked `from_cache` with the failure as `stale_reason`). All critical Data Lab responses are therefore cached for offline reproduction.

## Outputs

Each run creates `runs/legacysurvey_asteroids/<UTC timestamp>/`:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | 16 explained steps: astronomer `why`, `how`, inputs, results, interpretation, caveats, glossary explanations, evidence links |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval timestamps, HTTP status, raw copies, SHA-256, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (JSON, VOTable, FITS cutouts, error pages) |
| `report.md` / `report.json` | Final report: summary, findings at a glance, tables, interpretation, limitations, full evidence register |
| `results.json` | All numeric results and verdicts (`wasp39`, `eros`, `artifacts`, `evidence_ids`) |
| `artifacts/wasp39_cutout.png` | griz RGB + r-band cutout of WASP-39 with Tractor host, Tractor neighbours, Gaia DR3 position and 15-arcsec circle |
| `artifacts/eros_track_and_cutouts.png` | 2014-2019 Eros sky track with brick crossings and the four selected bricks, plus 64x64 r-band cutout stamps at the crossing positions with predicted pixel and 2-arcsec search circle |

A copy of the latest report is written to `reports/legacysurvey_asteroids.md`.

## Pipeline steps

### Part A - WASP-39 host

1. **Resolve the host in the NASA Exoplanet Archive** (`pscomppars`): RA 217.3266477, Dec -3.4444994; P = 4.0552941 d; depth 2.34348052 % (23434.8 ppm); duration 2.8032 h; Rp = 14.336 R_earth; V = 12.095.
2. **Tractor cross-match** (Data Lab `ls_dr10.tractor`). Data Lab's ADQL parser rejected `CONTAINS(POINT('ICRS', ra, dec), CIRCLE(...))` with "function point(...) does not exist", so an 18-arcsec RA/Dec box is queried and filtered to a 15-arcsec circle in Python with the haversine formula. Full rows give the quality flags, and `ls_dr10.bricks` gives the brick footprint.
3. **Gaia DR3 cross-match.** `ls_dr10.x1p5__tractor__gaia_dr3__gaia_source` keyed on Tractor `ls_id` (columns `id1, ra1, dec1, id2, ra2, dec2, distance`; there is no `ra` column) plus an independent Gaia TAP cone search (radius 7.2 arcsec) with RUWE, excess noise, parallax and proper motion.
4. **Cutout download and WCS.** 128x128x4 `ls-dr10` cutout (33.5 arcsec FOV, 0.262 arcsec/pix) parsed into a `(4, 128, 128)` nanomaggie cube with an explicit 2-D TAN WCS; Tractor and Gaia positions mapped to 0-based pixels; per-band sigma-clipped sky noise and 5-sigma depth; masked-core fill pixels identified.
5. **Source detection in the cutout.** Gaussian matched filter (sigma = 2.0 pix, 5-sigma threshold, 3x3 local maxima, quadratic sub-pixel refinement) per band; Tractor neighbours within 15 arcsec matched to the nearest r-band peak (2 arcsec radius).
6. **Blend / dilution analysis.** Tractor fluxes of all sources within 15 arcsec (and a 10-arcsec aperture proxy) summed per band; host fraction, blend fraction and depth correction factor `(F_host + F_blend)/F_host`; applied to the archive transit depth.
7. **Figure** `artifacts/wasp39_cutout.png`.

### Part B - (433) Eros archival triage

8. **SBDB lookup** for `433`: H = 10.40, G = 0.46 (JPL value, used for the headline magnitudes; G = 0.15 is also evaluated), diameter 16.84 km, albedo 0.25, rotation 5.27 h, Amor-class NEO, orbit solution 659.
9. **Horizons track**: `COMMAND='433'`, `CENTER='500@399'`, 2014-01-01 to 2019-12-31, step 10 d, `QUANTITIES='1,20,24'` -> 220 rows. Eros is a fast NEO: the track wraps through RA = 0 h and spans Dec -37 to +62 deg (up to 23.8 deg per 10 days), so the full-sky bounding box is useless for a single brick query.
10. **Compact apparition window and brick crossings.** Track rows 73-80 (2016-01-01 to 2016-03-11, MJD 57388-57458): a small RA/Dec box (RA 16.47-20.30, Dec -29.98 to -25.61 deg) inside the DECaLS footprint. `ls_dr10.bricks` returns 276 bricks in the box; linear subdivision of the 10-day segments (80 sub-steps) yields **30 brick crossings**.
11. **MJD coverage and brick selection.** Sixteen candidate crossings sampled evenly (quantiles 0.05-0.95); one batched Tractor query `select brickid, min(mjd_min), max(mjd_max), count(*) ... group by brickid` gives coverage for all 16 (all have Tractor rows). Four bricks closest to target quantiles 0.03 / 0.34 / 0.66 / 0.97 are selected: **0169m290, 0182m295, 0190m280, 0198m262**. All four have coverage bracketing their 2016 crossing.
12. **Visit epochs from Tractor rows.** One batched query groups `ls_dr10.tractor` by `(brickid, mjd_min, mjd_max)`; the distinct `mjd_min`/`mjd_max` values are actual contributing-exposure mid-times. Merging values within 0.05 day reconstructs 6-13 visit epochs per brick, showing the nearest visit to each crossing is **145-547 days away** - no contemporaneous exposure exists.
13. **Horizons at brick epochs.** For each brick at `mjd_min`, crossing MJD and `mjd_max`: single-epoch Horizons query (`START_TIME='JD<jd>'`, `QUANTITIES='1,19,20,24'`, adding heliocentric range `r`) -> exact RA/Dec, r, Delta, phase angle; expected V magnitude via the HG system with SBDB H = 10.4, G = 0.46 (and G = 0.15); inside-brick flag.
14. **Cutouts, source search and verdicts.** 64x64 `ls-dr10` cutouts at all 12 predicted positions (8 valid; the four `mjd_max` positions near RA 4.5 deg, Dec +62.3 deg lie outside DR10 and return HTTP 500). Per valid cutout: r-band sky noise and 5-sigma point-source depth, matched-filter detection, nearest source to the predicted pixel, aperture photometry at the predicted pixel, and a verdict from `pipeline.detection_verdict`. A source is a *candidate* only if it is within 2 arcsec, SNR >= 5 and no more than 1.5 mag fainter than predicted; otherwise it is reported as too faint to be the asteroid.
15. **Figure** `artifacts/eros_track_and_cutouts.png`.
16. **Report and `results.json`.**

## Results of the run

Authoritative numbers are in the latest `runs/legacysurvey_asteroids/*/results.json` and `reports/legacysurvey_asteroids.md`; the values below are from the completed live run (36 evidence items, all retrieved live).

### Part A - WASP-39

| Quantity | NASA Exoplanet Archive | Legacy Survey DR10 Tractor | Gaia DR3 |
|---|---|---|---|
| Identifier | WASP-39 b / WASP-39 | ls_id 10995442468783549, objid 1469, brick 2174m035 | source_id 3643098875168270592 |
| RA, Dec (deg) | 217.3266477, -3.4444994 | 217.3266451, -3.4444993 | 217.32664509, -3.44449930 |
| Separation from NEA | - | **0.009 arcsec** | 0.009 arcsec |
| Brightness | V = 12.095 | g 12.489, r 12.010, i 11.889, z 11.887 | G 11.881, BP-RP 0.964 |
| Parallax / distance | 4.6448 mas / 214.0 pc | - | 4.643 +/- 0.014 mas / 215.4 pc |
| Proper motion (mas/yr) | -19.053, +0.345 | -19.041, +0.437 | -19.041, +0.437 |
| Quality flags | confirmed planet | type PSF, fracmasked_r 0.958, rchisq_r 28.7, psfdepth_r 0, ref_cat GE | RUWE 1.059, AEN 0.085 mas (sig 11.2), variable flag 'VARIABLE' |

- **Tractor counterpart:** ls_id 10995442468783549, brick 2174m035 (brickid 311080), **0.009 arcsec** from the Exoplanet Archive position. Tractor `ref_cat = 'GE'`, `ref_id = 3643098875168270592`, so Tractor adopted Gaia astrometry for this star.
- **Gaia match:** the pre-computed x1p5 table gives separation **2.04e-10 arcsec** (direct Tractor-Gaia 1.83e-10 arcsec); the independent Gaia TAP cone search returns the same source. Tractor mag_g - Gaia G = +0.61 mag (consistent filter difference).
- **Saturation:** the host is bright (V ~ 12.1) and saturated. `fracmasked` = 0.905 / 0.958 / 0.969 / 0.961 (g/r/i/z), `rchisq` = 121.0 / 28.7 / 27.6 / 23.6, `psfdepth` = 0; the cutout's masked core is filled with a constant **10 nanomaggies** (42 / 79 / 146 / 159 pixels in g/r/i/z) and the star's wings are bright out to several arcsec. The Tractor host magnitudes are therefore approximate model values, not clean photometry.
- **Cutout:** 128x128x4, 267,840 bytes, FOV 33.54 arcsec, 0.262 arcsec/pix; host at pixel (63.54, 63.50). 5-sigma **point-source** depths (AB): g 25.44, r 25.18, i 23.92, z 24.43 (per-pixel 5-sigma: 27.57 / 27.31 / 26.05 / 26.56). Sky sigma: 0.0019 / 0.0024 / 0.0076 / 0.0048 nanomaggies.
- **Detections vs Tractor:** 18 r-band peaks (10/18/12/21 in g/r/i/z). The brightest "detections" are artefacts of the host: pixel (62.6, 59.7), 1.03 arcsec from the host, matched-filter flux 680 nMgy, formal SNR 40128; pixel (84.3, 63.3), 5.44 arcsec, 636 nMgy, SNR 37522; pixel (101.6, 63.8), 9.98 arcsec, 13.8 nMgy, SNR 813. These trace the masked-core edge and bright wings, not real point sources. **1 of 4** Tractor neighbours within 15 arcsec is recovered within 2 arcsec: the 14.43-arcsec neighbour (cutout r = 24.23 vs Tractor r = 24.88, peak 0.10 arcsec away). The 7.18-arcsec red neighbour is buried in the host's wings, and the 13.60 / 14.30-arcsec neighbours are lost in the background gradient (nearest peaks 11.7 and 9.5 arcsec away). This mismatch between simple peak finding and Tractor is expected around a saturated star; the forward-model catalog is the better source list here.
- **Blend / dilution:** 4 Tractor neighbours within 15 arcsec (nearest 7.18 arcsec, r = 21.78, i-z ~ 0.7). Combined blend flux / host flux:

| Band | Host flux (nMgy) | Blend flux <15" (nMgy) | Blend fraction | Host fraction | Depth correction | Blend flux <10" (nMgy) |
|---|---|---|---|---|---|---|
| g | 10099.7 | 1.147 | 1.14e-4 | 0.999886 | 1.000114 | 0.903 |
| r | 15704.6 | 2.341 | **1.49e-4** | 0.999851 | **1.000149** | 1.940 |
| i | 17548.6 | 7.840 | 4.47e-4 | 0.999553 | 1.000447 | 7.345 |
| z | 17580.2 | 14.381 | 8.17e-4 | 0.999183 | 1.000818 | 13.706 |

  The r-band correction changes the 2.34348 % transit depth by **+0.00035 % (+3.49 ppm)** - negligible. Dilution from catalogued neighbours within 15 arcsec is irrelevant for WASP-39 b. (The host flux itself is uncertain because of saturation, but the blend ratio is ~1e-4, so even a factor-of-two error cannot change this.)

### Part B - (433) Eros

- **Track:** 220 rows, 2014-01-01 to 2019-12-31, RA 0.05-23.74 deg, Dec -37.0 to +62.1 deg, max motion 23.81 deg per 10 d.
- **Window:** 2016-01-01 to 2016-03-11 (MJD 57388-57458), 276 bricks in the bounding box, **30 brick crossings**, 16 candidates sampled, 4 selected (all with Tractor rows and coverage bracketing the crossing).
- **Expected brightness vs depth:** at the crossings Eros was predicted at V = 13.75-13.98 mag (G = 0.46; 14.06-14.38 mag with G = 0.15), about **11 mag brighter** than the DR10 r-band 5-sigma point-source depth (25.15-25.53 mag).

| Brick | Crossing (UTC, MJD) | Coverage mjd_min - mjd_max | Visits | Nearest visit (|dt|) | Expected V | r 5-sigma depth | Nearest r source to prediction | Crossing verdict | Brick verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0169m290 | 2016-01-02 07:30 (57389.31) | 2014-09-30 to 2018-11-30 | 10 | 2014-12-26 (372.2 d) | 13.75 | 25.15 | none (0 detections) | non_detection_below_expected_brightness | non-detection, no contemporaneous exposure |
| 0182m295 | 2016-01-27 01:30 (57414.06) | 2014-09-30 to 2018-11-30 | 13 | 2015-09-04 (144.7 d) | 13.89 | 25.34 | 0.93 arcsec, SNR 6.3, r = 25.09 | faint_source_near_prediction_not_expected_object | non-detection, no contemporaneous exposure |
| 0190m280 | 2016-02-21 01:30 (57439.06) | 2014-08-25 to 2018-11-30 | 9 | 2014-09-07 (531.8 d) | 13.97 | 25.53 | 6.05 arcsec, SNR 7.2, r = 25.13 (outside 2") | non_detection_below_expected_brightness | non-detection, no contemporaneous exposure |
| 0198m262 | 2016-03-07 10:30 (57454.44) | 2014-09-07 to 2018-11-29 | 6 | 2014-09-07 (547.2 d) | 13.98 | 25.27 | 2.53 arcsec, SNR 7.9, r = 24.77 (outside 2") | non_detection_below_expected_brightness | non-detection, no contemporaneous exposure |

- **Exact Horizons positions at the crossing epochs:** 0169m290: RA 16.8322, Dec -29.0039 (inside brick); 0182m295: RA 18.0647, Dec -29.6218 (inside brick); 0190m280: RA 19.2140, Dec -28.1281 (11 arcsec outside the south edge - interpolation error of the 10-day track); 0198m262: RA 19.8580, Dec -26.3836 (31 arcsec outside the south edge). Cutouts are centred on the exact predicted position in every case.
- **Visit epochs:** reconstructed exposure mid-times (e.g. 0169m290: 2014-09-30, 2014-12-26, 2017-11-23/28, 2017-12-09/11/23, 2018-10-21, 2018-11-16, 2018-11-30; 0198m262: 2014-09-07, 2017-12-07/11, 2018-10-27, 2018-11-16, 2018-11-29). None is within 144 days of the corresponding crossing: the coadds were simply not exposed while Eros was in these bricks.
- **Other epochs:** at `mjd_min` Eros was predicted at RA 17.8-18.5 deg, Dec -21.7 to -25.3 deg (V = 12.75-13.47; valid cutouts, no source consistent with Eros: nearest detected sources are 3.8-7.5 arcsec away with r = 23.9-25.3). At `mjd_max` (2018-11-29/30, near close approach) Eros was predicted at RA 4.52 deg, Dec +62.26 deg with V = 9.1-9.2, but all four cutout requests return **HTTP 500** - the position is outside the DR10 footprint (recorded as `cutout_unavailable_outside_dr10`).
- **Verdict:** `non_detection_expected_no_contemporaneous_exposure`; 0 candidate detections. The non-detection is fully explained by the observing cadence, independently of whether the coadd pipeline would reject a moving source. 8 of 12 cutouts are valid DR10 images.

## Evidence standard

Every external fact is an evidence item (`EV-LEGACY-0001` ... `EV-LEGACY-0036` in the reference run) with:

- the exact query URL / API request and query parameters,
- the source registry entry (landing page, citation, DOI when verified),
- the UTC retrieval timestamp and HTTP status,
- a byte-exact copy of the raw response in `evidence_raw/` and its SHA-256,
- a short excerpt, an interpretation of why it is evidence, and caveats.

The reference run produced **36 evidence items**: 1 NASA Exoplanet Archive, 7 Data Lab (Tractor box, Tractor full rows, brick, x1p5, bricks in window box, MJD coverage, visit epochs), 1 Gaia DR3, 1 SBDB, 13 Horizons (1 track + 12 single-epoch), and 13 Legacy Survey cutout requests (1 WASP-39 + 12 Eros, of which 4 are HTTP 500 error pages kept as evidence of missing coverage). `python scripts/verify_evidence.py` re-hashes every stored raw file. The full evidence register is appended to `report.md` and lives separately in `evidence.md`.

## Tests

`python -m pytest projects/legacysurvey_asteroids/tests -q` -> **28 passed**:

- cutout FITS parsing + WCS round-trip on a synthetic 64x64x4 cube (centre pixel, east/west/north orientation, off-centre round trip, garbage rejection);
- Gaussian matched-filter source detection (position, flux, SNR, two-source resolution, noise-only false positives, WCS sky coordinates), 5-sigma point-source depth scaling, aperture photometry;
- AB magnitude <-> nanomaggies conversion;
- separation math (equator, foreshortening at Dec 60, RA wrap, small-angle steps);
- H-G phase function and expected magnitude (zero-phase limit, hand-computed alpha = 30 deg, Eros-like epoch, monotonicity), SBDB physical-parameter extraction;
- Horizons row parsing (both date formats, missing `r`, phase-angle sign), MJD/JD conversion;
- track interpolation across RA = 0, point-in-brick (including RA-wrap bricks), brick crossings, deterministic subset selection, brick coverage, visit-epoch extraction/clustering, nearest epoch;
- host record comparison (separations, flag logic), catalogue matching, blend dilution math, detection verdict logic;
- optional cached-real-data tests (WASP-39 cutout, Tractor host row, Horizons track) that skip if the cache is absent.

## Limitations and caveats

- Both parts are **known-object cross-matches / triage** on public data; no new object, planet or asteroid detection is claimed.
- WASP-39 is **saturated** in Legacy Survey DR10 (fracmasked > 0.9, rchisq 24-121, masked core filled with 10 nanomaggies): Tractor host magnitudes are approximate and the cutout cannot be used for host photometry. The cutout is used for WCS verification, depth estimation and neighbour inspection only.
- Tractor astrometry of the host is inherited from Gaia DR3 (`ref_cat='GE'`), so the Tractor-Gaia agreement (~1e-10 arcsec) is by construction; the direct Gaia TAP cone search provides the independent position.
- Blend dilution uses Tractor model fluxes within 15 arcsec (and a 10-arcsec aperture proxy); actual transit-survey apertures were not modelled, but the contamination is ~1.5e-4 and cannot change the conclusion.
- The 2014-2019 Eros track loops across the whole sky, so only one compact 2016 apparition window (30 brick crossings) was triaged, with four bricks selected deterministically for the detailed test. Other apparitions were not examined; the absence of a detection here does not mean Eros was never imaged by the Legacy Surveys.
- Brick crossing epochs come from linear subdivision of 10-day Horizons samples (+/-0.2 day); exact positions at those epochs were recomputed with Horizons. The interpolated crossing position can fall just outside the brick bounds when the true crossing was slightly earlier/later (seen for 0190m280 and 0198m262).
- Brick visit epochs were reconstructed from Tractor `mjd_min`/`mjd_max` values, not from the survey exposure logs; they are accurate to about a minute but could miss an exposure with no modelled sources.
- DR10 cutouts are median coadds; moving objects present in only some contributing exposures are usually rejected or attenuated. Because no selected brick had a contemporaneous exposure, this run does **not** measure that rejection rate; testing it requires a brick whose visit coincides with a crossing (or single-epoch DECaLS imaging at the predicted positions).
- Expected asteroid magnitudes use the rotation-averaged HG system with SBDB H = 10.4, G = 0.46 in V band; Eros's 5.27 h rotation, elongated shape (~0.5-1 mag) and the V-to-r colour term are not modelled. The ~11 mag gap to the survey depth makes these effects irrelevant to the verdicts.
- The four `mjd_max` cutouts (RA ~4.5 deg, Dec ~+62.3 deg) have no DR10 coverage and return HTTP 500; they are kept as evidence and marked unavailable. Data Lab TAP is intermittently overloaded (JDBC pool timeouts); `run.py` retries, purges cached error VOTables, falls back to cached valid VOTables when needed, and logs failures rather than silently dropping them.

## Extending

- **Eros:** search single-epoch DECaLS images (or the survey exposure logs) at the predicted positions for the 2016 crossings; extend the brick/visit-epoch matching over more apparitions and crossings to find bricks with a contemporaneous exposure, then test coadd rejection of moving objects directly.
- **WASP-39:** the same host cross-match and blend analysis can be run for any exoplanet host in the Legacy Survey footprint; for bright hosts use Gaia or Exoplanet Archive photometry rather than saturated Tractor magnitudes.
