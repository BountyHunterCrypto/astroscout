# TESS exoplanet transit search (`tess_exoplanets`)

**What it does.** A blind Box Least Squares (BLS) transit search on a public TESS SPOC 2-minute light curve, followed by false-positive vetting and a cross-match against the NASA Exoplanet Archive. The default demo recovers the confirmed transiting planet **pi Men c** (TOI-144.01, TIC 261136679, host HD 39091) and validates every recovered quantity against the archive.

This project is the reference implementation of the AstroScout pattern: every external query is logged, cached, hashed and cited as evidence; every step is explained for astronomers.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| NASA Exoplanet Archive TAP | `pscomppars` (confirmed-planet reference row), `toi` (TESS candidate row) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| MAST CAOM API | TESS time-series product list for TIC 261136679 | <https://mast.stsci.edu/> · [API docs](https://mast.stsci.edu/api/v0/) |
| MAST Download API | SPOC 2-minute PDCSAP light curve FITS (sector with longest baseline) | <https://archive.stsci.edu/missions-and-data/tess> |

Mission references: Ricker et al. 2015, JATIS 1, 014003, [doi:10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003).

## How to run

```bash
# from the astroscout/ workspace root
python projects/tess_exoplanets/run.py            # live (uses cache when present)
python projects/tess_exoplanets/run.py --offline  # reuse cached HTTP responses only
python -m pytest projects/tess_exoplanets/tests -q
```

Each run creates `runs/tess_exoplanets/<UTC timestamp>/` containing:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | Step-by-step run log with astronomer explanations, inputs, results, interpretation, caveats, evidence links |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval timestamps, raw response copies, SHA-256 hashes, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (JSON from the archive, FITS light curve) |
| `report.md` / `report.json` | Final report with findings table, vetting checks, comparison with the archive, limitations, full evidence register |
| `results.json` | All numeric results and the verdict (`recovered_known_planet`) |
| `artifacts/lightcurve_folded.png` | Full light curve with predicted transit times + phase-folded transit with the BLS box model |

A copy of the latest report is written to `reports/tess_exoplanets.md`.

## Pipeline steps (and what each one means for an astronomer)

1. **Resolve target and cross-match with the NASA Exoplanet Archive.** Queries `pscomppars` for `pi Men c` and `toi` for TOI 144.01. Gives coordinates (to find MAST data), expected period/depth/duration (to validate a recovery), and stellar radius (to convert depth to radius).
2. **Find the TESS SPOC light curve in MAST.** `Mast.Caom.Filtered` for `obs_collection=TESS`, `target_name=261136679`, `dataproduct_type=timeseries`; keeps `provenance_name=SPOC`, `t_exptime=120 s`, `*_lc.fits`; picks the sector with the longest baseline (the run recorded sector 89, 2025).
3. **Download and parse the FITS light curve.** Reads `TIME` (BTJD = BJD − 2457000), `PDCSAP_FLUX`, `PDCSAP_FLUX_ERR`, `SAP_FLUX`, `QUALITY` and header keywords (`TICID`, `SECTOR`, `TESSMAG`, `CROWDSAP`, `RADIUS`, `TIMEDEL`, ...). PDCSAP is the systematics- and crowding-corrected SPOC product; `CROWDSAP = 0.9996` means the aperture is essentially pure target light, so there is no significant dilution.
4. **Prepare the light curve.** Keep `QUALITY == 0`, finite positive flux and errors; normalise by the median; MAD-clip 5σ outliers. Reports per-cadence scatter and 1-hour-binned scatter (the noise floor for transit detection).
5. **Run BLS.** `astropy.timeseries.BoxLeastSquares` over periods 0.5 d to about half the baseline and box durations 0.72–6.0 h, weighted by the PDCSAP errors, likelihood objective. The top distinct peaks are logged so alias structure is visible.
6. **Vet and compare.** Period-alias check at P/2, P, 2P; odd–even transit depth test; secondary-eclipse check at phase 0.5; convert depth to Rp/R* and Rp (R_sun = 109.076 R_earth); compare period, depth, duration, mid-transit epoch (converted to BTJD) and radius with the archive values.
7. **Report.** Writes the Markdown/JSON report, evidence register, log and results; the full evidence register is embedded in the report so every number can be traced to bytes and URLs.

## Result of the reference run

| Quantity | Recovered from TESS light curve | NASA Exoplanet Archive (`pscomppars`) | TESS TOI table |
|---|---|---|---|
| Period (d) | 6.268315 | 6.267823 (+79 ppm) | 6.2678139 |
| Transit depth (ppm) | 270.9 ± 4.3 | 267.6 | 321 |
| Duration (h) | 2.88 (box) | 2.969 | 2.789 |
| Mid-transit | BTJD 3719.8117 | archive ephemeris extrapolated to the sector: agrees to +0.006 h | — |
| Rp (R_earth) | 2.14 (direct depth) / 2.13 (BLS box depth) | 2.107 | 1.998 |
| BLS depth SNR | 62.2 | — | — |
| Odd–even | −19.1 ppm, 2.18σ | — | — |
| Secondary (phase 0.5) | 14.7 ± 4.8 ppm, 3.08σ = 5.4 % of primary depth | — | — |

**Verdict: `recovered_known_planet`.** The blind search recovers pi Men c with a period agreeing to ~80 ppm and a mid-transit time agreeing with the archive ephemeris to ~0.006 h. The odd–even difference is not significant. The phase-0.5 check shows a marginal 3.1σ shallow dip of 15 ppm; at 5 % of the primary depth this is **not** the signature of a stellar eclipsing binary (which would produce a deep secondary), and is consistent with noise, residual systematics or a weak planetary occultation. It is recorded as a caveat, not a detection.

> Exact numbers depend on which sector MAST returns as the longest baseline; see the latest `runs/tess_exoplanets/*/results.json` and `reports/tess_exoplanets.md` for the authoritative run.

## Evidence standard

Every external fact is an evidence item (`EV-TESS-0001`, ...) with:

- the exact query URL / API request,
- the source registry entry (landing page, citation, DOI when verified),
- the UTC retrieval timestamp and HTTP status,
- a byte-exact copy of the raw response in `evidence_raw/` and its SHA-256,
- a short excerpt, an interpretation of why it is evidence, and caveats.

`python scripts/verify_evidence.py` re-hashes every stored raw file. The full evidence register is appended to `report.md` and lives separately in `evidence.md`.

## Tests

`tests/test_pipeline.py` injects synthetic box transits into a noisy light curve and checks that BLS recovers the period and depth, that the odd–even and secondary-eclipse tests respond correctly to injected false positives, that depth→radius conversion is right, and (if a cached real light curve exists) that the real TESS data parse with the expected header values.

## Limitations and caveats

- The demo is a **recovery of a known planet** to validate the method; it is not a discovery and makes no discovery claim.
- A single TESS sector covers ~4–5 transits, limiting period precision and the odd–even test; a multi-sector fit would tighten both.
- BLS uses a rectangular box; limb darkening and exposure smearing make the box depth differ slightly from a full Mandel–Agol fit. The radius derived from the direct depth (2.14 R_earth) and BLS depth (2.13 R_earth) brackets the archive value (2.11 R_earth).
- Uncertainties treat PDCSAP errors as uncorrelated; correlated noise can inflate them, so the odd–even and secondary checks are interpreted with that in mind.
- Archive values are literature composites that change over time; each evidence record keeps its retrieval timestamp.

## Extending to unlabelled targets

The numerical core (`pipeline.py`) is target-agnostic. Pointing it at unlabelled TESS 2-minute targets produces ranked candidates with the same evidence trail; a limb-darkened fit, centroid-offset test and multi-sector ephemeris would be the next additions before claiming a new planet.
