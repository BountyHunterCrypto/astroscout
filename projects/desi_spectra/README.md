# DESI DR1 spectroscopic cross-match (`desi_spectra`)

**What it does.** Inspects real DESI DR1 spectra of tile 1 (petal/camera 0, cumulative through 20210406): reads the Redrock redshift fits and the DESI emission-line fits, deterministically selects one high-confidence **QSO**, one **GALAXY** and one **STAR**, extracts their B/R/Z spectra from the 223 MB coadd FITS with **HTTP Range requests** (never downloading the full file), combines the cameras, estimates a continuum and independently measures the expected emission/absorption lines at the Redrock redshift. It then cross-matches all 500 tile-1 fibres against NASA Exoplanet Archive confirmed exoplanet hosts, performs an optional extra-tile probe near the nearest bright hosts, and cross-matches the three selected targets with Gaia DR3.

This is an **independent verification of published DESI pipeline products and a positional cross-match** — not a new discovery, not a re-reduction of raw CCD frames and not a re-fit of the redshifts (Redrock remains the authoritative fit).

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| DESI DR1 public data portal (`iron` reduction) | `redrock-0-1-thru20210406.fits` (636,480 B), `emline-0-1-thru20210406.fits` (192,960 B), `tile-qa-1-thru20210406.fits` (645,120 B) — downloaded whole | <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/> |
| DESI DR1 coadd FITS | `coadd-0-1-thru20210406.fits` (~223 MB) — read **only** with HTTP Range requests (`FIBERMAP`, `*_WAVELENGTH`, single rows of `*_FLUX`, `*_IVAR`, `*_MASK`) | <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles/cumulative/1/20210406/coadd-0-1-thru20210406.fits> |
| DESI DR1 tile index | `tiles-iron.csv` (6,101 tiles: centre, survey/program, LASTNIGHT, effective time) | <https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/tiles-iron.csv> |
| DESI DR1 documentation | file layout, data model, caveats | <https://data.desi.lbl.gov/doc/releases/dr1/> |
| NASA Exoplanet Archive TAP | `pscomppars` (confirmed planets): tile-1 box, wider sanity box, bright-host search for the optional extra-tile probe | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| Gaia Archive TAP | `gaiadr3.gaia_source` cone search (2.16 arcsec) around the three selected targets | <https://gea.esac.esa.int/archive/> |

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/desi_spectra/run.py            # live: uses HTTP cache when present; Range-reads only on first run
python -u projects/desi_spectra/run.py --offline  # reuse HTTP cache + locally cached Range-read extractions (no network)
python -m pytest projects/desi_spectra/tests -q
python scripts/verify_evidence.py --project desi_spectra
```

Optional flags: `--run-id RUNID`, `--no-console`.

Range-read results (FIBERMAP rows, the three combined spectra and the extra-tile probe summary) are cached locally under `data/cache/desi_spectra/extracted/` so that `--offline` runs are reproducible without network access. Delete that folder to force fresh HTTP Range reads.

Each run creates `runs/desi_spectra/<run_id>/`:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | 13 fully explained steps: why (for astronomers), how, inputs, results, interpretation, caveats, explanation keys, evidence links |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register (21 items in the reference run): exact URLs, retrieval timestamps, raw byte copies, SHA-256, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of the small FITS/CSV/JSON responses, the three extracted-spectrum CSVs, FIBERMAP JSON, Range-read summaries and archive JSON |
| `report.md` / `report.json` | Full report: findings table, tile/QA, target selection, Range-read extraction, line-by-line verification, exoplanet-host and Gaia cross-matches, interpretation, limitations, complete evidence register |
| `results.json` | All numeric results, line tables, classification checks, cross-match outputs, verdicts, evidence IDs |
| `artifacts/desi_spectra.png` | Three stacked panels (QSO, galaxy, star): flux vs observed wavelength, continuum overplotted, expected emission (dashed, red if SNR≥5) and absorption (dotted, teal if depth SNR≥5) lines marked with their SNRs |

A copy of the latest report is written to `reports/desi_spectra.md`.

## Pipeline steps

1. **Download and inspect Redrock fits** — parse HDUs/columns of `redrock-0-1-thru20210406.fits`: 500 rows (389 GALAXY, 95 QSO, 16 STAR; 377 with ZWARN==0), Redrock 0.17.0.
2. **Select targets** — deterministic filter: `ZWARN==0`, requested `SPECTYPE`, redshift window placing diagnostic lines inside 3600–9824 Å, then largest `DELTACHI2`.
3. **Download emission-line fits** — parse `EMLINEFIT` (500 rows × 80 columns) and record DESI's own O II/H-delta/H-gamma/H-beta/[O III]/H-alpha fluxes and SNRs for the selected targets.
4. **Tile context and QA** — parse `tile-qa` (`FIBERQA`, `PETALQA`) and `tiles-iron.csv`; tile 1 is `sv3/dark`, centre RA 150.04°, Dec 2.286°, 3 exposures, 2299.4 s total, EFFTIME_SPEC 1616.7 s, LASTNIGHT 20210406; all three selected fibres have `QAFIBERSTATUS=0`.
5. **Coadd FIBERMAP via Range requests** — read all 500 rows (`TARGETID`, `TARGET_RA`, `TARGET_DEC`, `OBJTYPE`, `COADD_FIBERSTATUS`, `COADD_NUMEXP`) with `astroscout_core.fits_http.read_bintable_rows`; map TARGETID → row index; 499 of 500 rows have finite coordinates (one sky placeholder is NaN).
6. **Extract and verify each target** (three steps) — Range-read `B/R/Z_WAVELENGTH` (1-D) and the single requested row of `B/R/Z_FLUX`, `B/R/Z_IVAR`, `B/R/Z_MASK`; combine cameras sorted by wavelength; flag pixels with `mask != 0`, `ivar <= 0` or non-finite values; estimate a continuum with an iteratively 3σ-clipped running median (121 Å window); measure rest-frame lines at `(1+z)·λ_rest` in ±500 km/s windows (inverse-variance matched-filter SNR; unweighted window sum for integrated flux); for the star measure absorption features and a matched-filter radial velocity; run the classification sanity checks. Each combined spectrum is saved as CSV evidence.
7. **Exoplanet-host cross-match** — NEA TAP box query around tile 1 (RA 148.5–152.0, Dec 0.0–4.0) and a wider sanity box (RA 147.5–153.0, Dec −1.0–5.0); compare every returned planet position with all 500 FIBERMAP positions using `angular_sep_arcsec`.
8. **Optional extra-tile probe** — query bright (V<9) known hosts in RA 140–160, Dec −5–10; find their nearest DESI tiles in `tiles-iron.csv` (nearest bright-program tile and nearest tile overall within 1.7°); list each tile's cumulative night directory; Range-read all 10 petal FIBERMAPs (5,000 fibres per tile) and compute separations from every fibre to the host.
9. **Gaia DR3 cross-match** — cone search (radius 0.0006° = 2.16 arcsec) around each selected FIBERMAP position for `source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ruwe`; recompute separations.
10. **Plot, report, results** — `artifacts/desi_spectra.png`, `report.md`/`report.json`, `results.json`, evidence register.

## Results of the reference run

Reference live run: **`runs/desi_spectra/20261221T084954Z`** (offline reproduction: `runs/desi_spectra/offline_check`; both 21 evidence items, all three verdicts `consistent`). Live run had 0 cached HTTP responses; offline run had 15/21 HTTP responses served from cache plus all Range-read extractions from local cache.

### Targets selected from Redrock (tile 1, petal 0)

| Role | TARGETID | Row | RA (deg) | Dec (deg) | SPECTYPE (SUBTYPE) | Z | ZERR | DELTACHI2 | Independent line evidence | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| QSO | 39627805360656681 | 169 | 149.94511 | 0.82185 | QSO (HIZ) | 2.252412 | 6.0e-5 | 108,579 | Ly-α 1216 (20.6σ), C IV 1549 (54.4σ), C III] 1909 (5.9σ), Mg II 2798 (10.5σ) | **consistent** |
| GALAXY | 39627817440251136 | 39 | 149.88161 | 1.16300 | GALAXY (–) | 0.369967 | 2.4e-6 | 14,021 | [O II] 3727 (19.1σ), H-γ 4342 (6.6σ), H-β 4863 (10.7σ), [O III] 4960 (16.4σ), [O III] 5008 (25.3σ), H-α 6565 (15.7σ); 6 lines ≥5σ | **consistent** |
| STAR | 39627811400452228 | 98 | 149.83826 | 1.10958 | STAR (G) | −0.000175 | 1.9e-6 | 93,997 | 8 absorption features ≥5σ: Ca II H 3969 (101σ), Ca II K 3934 (88σ), H-β 4863 (59σ), H-α 6565 (53σ), Ca II 8542 (16σ), Ca II 8662 (13σ), Na D 5892 (11σ), Mg I 5175 (7σ); G band 4304 4.7σ (below threshold); no emission ≥5σ | **consistent** |

All three spectra have 7,958 extracted pixels (B 2,751 + R 2,326 + Z 2,881), all good (no masked pixels), covering 3600–9824 Å. Fluxes are in DESI coadd units of 1e-17 erg/s/cm²/Å.

### Line measurements (independent pixel-level analysis, ±500 km/s windows)

**QSO 39627805360656681 (z = 2.252412):**

| Line | rest (Å) | obs (Å) | SNR | flux (1e-17 erg/s/cm²) | FWHM (km/s) |
|---|---|---|---|---|---|
| Ly-α 1216 | 1215.67 | 3953.9 | 20.6 | 135.93 ± 6.42 | 593 |
| C IV 1549 | 1549.48 | 5039.5 | 54.4 | 182.74 ± 3.36 | 3112 |
| C III] 1909 | 1908.73 | 6208.0 | 5.9 | 12.25 ± 2.05 | 169 |
| Mg II 2798 | 2798.75 | 9102.7 | 10.5 | 18.17 ± 1.72 | 136 |

The optical galaxy lines ([O II], H-β, [O III], H-α) are redshifted beyond 9824 Å and correctly reported as outside coverage. C IV is clearly broad (FWHM ≈ 3100 km/s); the crude half-maximum widths of the other lines are underestimates caused by the running-median continuum partly absorbing broad wings and by noise in the Z camera (Mg II).

**GALAXY 39627817440251136 (z = 0.369967):**

| Line | obs (Å) | SNR | flux (this work) | emlinefit flux | emlinefit SNR |
|---|---|---|---|---|---|
| [O II] 3727 | 5106.0 | 19.1 | 41.25 ± 1.94 | 41.80 | 28.1 |
| H-δ 4102 | 5620.8 | 4.3 | 7.65 ± 1.77 | 7.06 | 6.9 |
| H-γ 4342 | 5948.0 | 6.6 | 9.19 ± 1.27 | 9.18 | 12.6 |
| H-β 4863 | 6661.7 | 10.7 | 17.99 ± 0.97 | 19.03 | 31.5 |
| [O III] 4960 | 6795.4 | 16.4 | 32.03 ± 1.02 | — (blend) | — |
| [O III] 5008 | 6861.1 | 25.3 | 96.12 ± 1.42 | 128.42 (4959+5007 blend) | 71.8 |
| H-α 6565 | 8993.3 | 15.7 | 61.28 ± 1.60 | 57.18 | 40.2 |
| [N II] 6585 | 9021.6 | 1.5 | 0.98 ± 0.69 | — | — |
| [S II] 6718 / 6733 | 9203.8 / 9223.5 | 4.7 / 2.8 | 3.15 / 1.91 | — | — |

Fluxes agree with DESI's own Gaussian emlinefit table where comparable; the emlinefit `OIII` entry is the [O III] 4959+5007 blend and matches our sum 32.03 + 96.12 = 128.15 vs 128.42. Our ±500 km/s SNRs are lower than emlinefit's because emlinefit fits a narrow Gaussian (σ ≈ 1 Å) while our window also integrates noise. Line ratios: [N II]/H-α = 0.02, [O III]/H-β = 5.34 → high-excitation star-forming-like, low [N II].

**STAR 39627811400452228 (z = −0.000175):** Ca II H&K, H-β, H-α, Mg I, Na D, Ca II 8542/8662 are all detected in absorption (8 features ≥5σ; G band 4304 is marginal at 4.7σ). Emission windows at H-δ/H-γ/H-β/H-α show strong negative SNR (−47σ to −65σ), i.e. Balmer absorption, not emission; maximum emission-window SNR is +0.9σ. Matched-filter radial velocity over 9 absorption features: **RV = −18.30 ± 0.24 km/s** (formal statistical only; z_RV = −0.000061, peak score 131.4), consistent with Redrock z = −0.000175 (−52 km/s) within the method's limitations; no wavelength-calibration systematics are included.

### Exoplanet-host cross-match — negative result

- **Tile 1 box query** (RA 148.5–152.0°, Dec 0.0–4.0° around centre 150.04°, +2.286°): **0 confirmed planets** in NASA Exoplanet Archive `pscomppars`. No fibre of the 500 coincides with a known exoplanet host.
- **Wider sanity query** (RA 147.5–153.0°, Dec −1.0–5.0°): **1 planet**, HD 88072 b around HD 88072 (V = 7.55, RA 152.3467°, Dec 2.3711°). Its nearest tile-1 fibre (row 257, a SKY fibre) is **8,012 arcsec = 2.23° away** — no match at 2 arcsec or any plausible radius. This positive control shows the query path works.
- **Optional extra-tile probe** (5 tiles covering the nearest bright V<9 hosts 24 Sex, HD 88072, HD 86081; 10/10 petal FIBERMAPs read per tile = 5,000 fibres each):

| Tile | Night | Program | Host | Host→tile centre (deg) | Nearest TARGET (arcsec) | Nearest fibre any type (arcsec) | Fibres within 2 arcsec |
|---|---|---|---|---|---|---|---|
| 26245 | 20211217 | bright | 24 Sex | 0.667 | 108.42 | 88.12 (SKY) | 0 |
| 11918 | 20220226 | dark | HD 88072 | 0.383 | 73.68 | 73.68 (TGT) | 0 |
| 24634 | 20211219 | bright | HD 88072 | 1.541 | 126.62 | 126.62 (TGT) | 0 |
| 8778 | 20220103 | dark | HD 86081 | 0.242 | 143.70 | 90.93 (SKY) | 0 |
| 21558 | 20220311 | bright | HD 86081 | 0.858 | 78.45 | 78.45 (TGT) | 0 |

**Conclusion: negative.** No probed DESI tile assigns a fibre within 2 arcsec of these known exoplanet hosts, so no DESI spectrum of an exoplanet host is analysed in this run. This is reported as a genuine negative cross-match result.

### Gaia DR3 cross-match (2.16 arcsec cone)

| Role | TARGETID | Matches | Gaia DR3 source_id | Separation (arcsec) | G mag | Parallax (mas) | RUWE |
|---|---|---|---|---|---|---|---|
| QSO | 39627805360656681 | 1 | 3834402559687256192 | 0.002 | 18.079 | 0.062 | 1.094 |
| GALAXY | 39627817440251136 | 0 | — | — | — | — | — |
| STAR | 39627811400452228 | 1 | 3834426547080039808 | 0.008 | 16.429 | 0.188 | 1.040 |

The QSO and star each have a single, sub-arcsecond Gaia counterpart with RUWE ≈ 1 (well-behaved single-star astrometry; the star's proper motion is pmRA = +7.20, pmDec = −13.87 mas/yr). The galaxy has no Gaia DR3 point source within 2.16 arcsec, as expected for an extended object. For the QSO, the Gaia source could in principle be a foreground star at the same position; the DESI spectrum establishes the QSO nature.

### Reference run summary

- Run directory: `runs/desi_spectra/20261221T084954Z` (offline check: `runs/desi_spectra/offline_check`).
- Evidence items: **21** in the live run (`EV-DESI-0001` … `EV-DESI-0021`) and 21 in the offline run; `python scripts/verify_evidence.py --project desi_spectra` verified all hashes (0 failures).
- Tests: `python -m pytest projects/desi_spectra/tests -q` → **18 passed** (15 synthetic tests + 3 tests on the cached real DESI files/extracted spectra).
- Verdicts: QSO `consistent`, GALAXY `consistent`, STAR `consistent`; exoplanet-host cross-match negative; Gaia counterparts as expected.

## Evidence standard

Every external fact is an evidence item (`EV-DESI-0001`, …) with the exact query URL, the source registry entry (`desi_dr1`, `exoplanet_archive`, `gaia_archive`), UTC retrieval timestamp, HTTP status (where applicable), a byte-exact raw copy in `evidence_raw/`, SHA-256, excerpt, interpretation and caveats. The 21 items cover: Redrock FITS, emline FITS, tile-QA FITS, `tiles-iron.csv`, coadd FIBERMAP rows (JSON), bundled selected-target rows (JSON), the three extracted spectra (CSV with `wavelength_A, flux, ivar, mask, camera, TARGETID`), three NEA TAP responses (tile-1 box, wider sanity box, bright hosts), five tile directory listings, the extra-tile FIBERMAP probe summary (JSON), and three Gaia TAP responses.

**Important caveat on Range-read evidence:** HTTP Range reads do not produce a single HTTP response body. For those items the raw file is a deterministic serialisation of the parsed rows (JSON for FIBERMAP/extra-tile summaries, CSV for spectra), and the evidence record stores the URL, HDU names, row indices, columns and byte-range method so the read can be repeated. The 223 MB coadd FITS is never downloaded in full.

## Tests

`tests/test_pipeline.py` contains synthetic tests (no network) for: redshift → observed wavelength, velocity windows, camera combining (sorting, overlap retention, mask/ivar/non-finite flagging, length checks), continuum recovery on a curved baseline with emission lines and masked artefacts, emission-line detection in a noisy synthetic galaxy spectrum (SNR, flux recovery, out-of-coverage reporting), SNR scaling as √noise and linearly with line amplitude, absorption-line detection and radial-velocity recovery in a synthetic star, classification-sanity behaviour for QSO (broad lines consistent; narrow galaxy-like lines partially consistent), passive galaxy (inconclusive), star with emission (partially consistent), unknown type, CSV round-trip, and optional tests on cached real DESI Redrock/emline files and extracted spectra (parsing, target selection, re-analysis verdicts).

## Limitations and caveats

- **Verification only:** line presence/SNR and a crude FWHM estimate; we do not re-fit redshifts or re-run Redrock. Redrock is the authoritative fit.
- **SNR assumptions:** SNRs treat DESI coadd inverse variances as correct and uncorrelated; sky-subtraction, flux-calibration and fibre-throughput residuals are not captured. Our ±500 km/s window SNRs are systematically lower than emlinefit's narrow-Gaussian SNRs for the galaxy.
- **Continuum:** 121 Å σ-clipped running median; it partly absorbs broad QSO line wings, so broad-line fluxes and FWHMs are approximate. The QSO Mg II FWHM of ~136 km/s is clearly an underestimate from the crude estimator and Z-camera noise.
- **Fluxes:** coadd units (1e-17 erg/s/cm²) without extinction or aperture corrections beyond DESI's processing; emlinefit fluxes are integrated Gaussian fluxes and its `OIII` entry is the 4959+5007 blend.
- **Radial velocity:** formal matched-filter Fisher error only (0.24 km/s); DESI wavelength-calibration systematics of a few km/s are not included. The −18 km/s RV differs from z·c = −52 km/s at the ~34 km/s level, consistent with a crude low-resolution cross-correlation and template mismatch.
- **Coverage:** one tile, one petal (camera 0), one cumulative night; three deliberately high-confidence, high-S/N targets (largest DELTACHI2), not a random sample. Results are not representative of the full DESI survey.
- **Cross-matches:** `pscomppars` contains confirmed planets only; catalogue-epoch positions without proper-motion propagation; the tile-1 box is a rectangle larger than the circular fibre footprint. The extra-tile probe covers only 5 tiles near the three brightest (V<9) hosts, not a survey-wide search.
- **Gaia:** DR3 positions are at epoch J2016.0, not propagated to the 2021 DESI epoch; a positional match is an association, not physical proof. RUWE > 1.4 is a screening flag, not a companion detection (none here exceeds 1.4).
- **Range-read evidence:** hashes cover serialised parsed rows/CSV rather than a raw HTTP body; the method and identifiers are recorded for reproducibility.
- **No discovery claim:** this is an independent check of published DESI DR1 products and a known-object cross-match, including an honest negative exoplanet-host result.
