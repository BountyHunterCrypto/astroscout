# Kepler exoplanet transit search (`kepler_exoplanets`)

**What it does.** A blind Box Least Squares (BLS) transit search on a public Kepler long-cadence PDCSAP light curve (Quarter 2, 29.4-minute cadence), followed by false-positive vetting and a cross-match against the NASA Exoplanet Archive and the Kepler cumulative KOI table. The default demo recovers the confirmed transiting planet **HAT-P-7 b** (= **Kepler-2 b**, KOI-2.01 / K00002.01, KIC 10666592, host HAT-P-7) and validates every recovered quantity against the archive.

This is a **recovery of a known planet** to validate the method; it is not a discovery and makes no discovery claim.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| NASA Exoplanet Archive TAP | `pscomppars` (confirmed-planet reference row for HAT-P-7 b) | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| NASA Exoplanet Archive TAP | Kepler cumulative KOI table `CUMULATIVE` (DR25; the planet is listed as Kepler-2 b / K00002.01) | <https://exoplanetarchive.ipac.caltech.edu/docs/KSCI-19116-001.pdf> |
| MAST CAOM API | Kepler time-series product list for `kplr010666592` (long- and short-cadence tar bundles) | <https://mast.stsci.edu/> · [API docs](https://mast.stsci.edu/api/v0/) |
| MAST Download API | Individual quarter long-cadence PDCSAP FITS light curve `kplr010666592-2009259160929_llc.fits` (Quarter 2, 466,560 bytes) | <https://archive.stsci.edu/missions-and-releases/missions/kepler> |

Mission and catalogue references: Borucki et al. 2010, Science 327, 977, [doi:10.1126/science.1185402](https://doi.org/10.1126/science.1185402) (Kepler mission); Thompson et al. 2018, ApJS 235, 38, [doi:10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9) (Kepler DR25 KOI catalogue). The KIC 10666592 FITS header itself cites TEFF = 6350 K, LOGG = 4.021, RADIUS = 1.991 R_sun, KEPMAG = 9.71, CROWDSAP = 0.9979, FLFRCSAP = 0.993.

## How to run

```bash
# from the astroscout/ workspace root
python projects/kepler_exoplanets/run.py            # live (uses cache when present)
python projects/kepler_exoplanets/run.py --offline  # reuse cached HTTP responses only
python -m pytest projects/kepler_exoplanets/tests -q
```

Optional flags: `--run-id RUNID` (default: UTC timestamp), `--no-console`.

Each run creates `runs/kepler_exoplanets/<run_id>/` containing:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | Step-by-step run log with astronomer explanations, inputs, results, interpretation, caveats, evidence links |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, retrieval timestamps, raw response copies, SHA-256 hashes, excerpts, interpretations, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (TAP JSON, MAST JSON, FITS light curve) |
| `report.md` / `report.json` | Final report with findings table, vetting checks, comparison with the archive, limitations, full evidence register |
| `results.json` | All numeric results and the verdict (`recovered_known_planet`) |
| `artifacts/lightcurve_folded.png` | Full light curve with predicted transit times + phase-folded transit with the BLS box model |

A copy of the latest report is written to `reports/kepler_exoplanets.md`.

## Pipeline steps (and what each one means for an astronomer)

1. **Resolve target and cross-match with the NASA Exoplanet Archive and the Kepler KOI table.** Queries `pscomppars` for `HAT-P-7 b` (confirmed planet; P = 2.20474 d, depth 0.6 % = 6000 ppm, duration 3.88216 h, Rp = 16.92559 R_earth, R* = 2.0 R_sun, RA 292.24719, Dec 47.9695429, discovered by HATNet). Then queries the KOI table `CUMULATIVE`:
   - `kepler_name='HAT-P-7 b'` returns **0 rows**: HAT-P-7 b is the HATNet discovery name, not the Kepler name of record. This is recorded as an honest negative cross-match, not evidence against the planet.
   - A positional (cone) search around the pscomppars position (±0.02 deg) returns **K00002.01 / Kepler-2 b**, disposition CONFIRMED, at 0.23 arcsec separation, with koi_period = 2.204735417 d, koi_depth = 6674.7 ppm, koi_duration = 3.88864 h, koi_time0bk = 121.3585417, koi_model_snr = 5945.9. This is the positive Kepler cross-match.
   - A fallback lookup of **K00255.01** returns **Kepler-505 b** (P = 27.52 d) at **6.24 deg** from HAT-P-7. It is a different star and is rejected on position; the evidence item is kept to document the rejection.
2. **Find the Kepler products in MAST.** `Mast.Caom.Filtered` for `obs_collection=Kepler`, `target_name=kplr010666592`, `dataproduct_type=timeseries` returns 2 products: the long-cadence light-curve tar (1800 s) and the short-cadence tar (60 s). The long-cadence tar bundles every quarter; its dataURL fixes the archive directory `.../lightcurves/0106/010666592/`.
3. **Download and parse one quarter FITS file.** Individual quarter FITS files are fetched from the MAST Download API with `uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/<filename>`, trying quarter candidates in order (Q2 first). The first candidate, `kplr010666592-2009259160929_llc.fits`, returned HTTP 200 and a valid FITS (466,560 bytes, header QUARTER = 2, 4354 rows). Failed attempts would be recorded as evidence and the next candidate tried. Reads `TIME` (BKJD = BJD − 2454833), `PDCSAP_FLUX`, `PDCSAP_FLUX_ERR`, `SAP_FLUX`, `SAP_QUALITY` and header keywords (`KEPLERID`, `QUARTER`, `CHANNEL`, `MODULE`, `OUTPUT`, `TEFF`, `LOGG`, `RADIUS`, `KEPMAG`, `RA_OBJ`, `DEC_OBJ`, `CROWDSAP`, `FLFRCSAP`, `TIMEDEL`, ...). Note that the standard filename timestamp `2010078095331` actually carries QUARTER = 4 in its header; the FITS `QUARTER` keyword is authoritative.
4. **Prepare the light curve.** Keep `SAP_QUALITY == 0` and finite positive flux and errors; normalise by the median; reject only **positive** outliers beyond 5 robust sigma (1.4826 × MAD). A symmetric 5σ clip would delete the ~6000 ppm transits themselves (they are ~60 robust sigma below the baseline), so the default clip is one-sided and the scatter diagnostics are MAD-based. Reports per-cadence and 1-hour-binned scatter.
5. **Run BLS.** `astropy.timeseries.BoxLeastSquares` over periods 0.5 d to 15.0 d (about half the 84.2 d baseline, capped at 15 d), trial durations [0.05, 0.08, 0.12, 0.18, 0.25, 0.35] d, weighted by the PDCSAP errors, likelihood objective. Top distinct peaks are logged so alias structure is visible. A second, local pass refines the best solution on 4001 periods within ±0.5 % of the coarse peak and 31 durations from 0.05 to 0.35 d in 0.01 d steps, removing the bias from the coarse grid's nearest duration (0.18 d vs the true ~0.16 d).
6. **Vet and compare.** Period-alias check at P/2, P, 2P; odd–even transit depth test on the central 50 % flat-bottom window; secondary-eclipse check at phase 0.5 with a ratio-aware verdict (eclipsing-binary-like only if |σ| ≥ 5 **and** depth > 10 % of the primary depth); convert depth to Rp/R* and Rp (R_sun = 109.076 R_earth); compare period, depth, duration, mid-transit epoch (archive `pl_tranmid` is BJD; subtract 2454833 for BKJD and extrapolate to the quarter) and radius with the archive and KOI values.
7. **Plot and report.** Writes `artifacts/lightcurve_folded.png`, `results.json`, `report.md` / `report.json` (with the full evidence register embedded) and `log.md` / `log.jsonl`.

## Result of the actual run

Authoritative live run: `runs/kepler_exoplanets/20261221T083441Z` (retrieved 2026-12-21T08:34 UTC); offline verification run: `runs/kepler_exoplanets/20261221T083500Z` (identical numeric results, all 6 evidence items served from the HTTP cache). Latest report copy: `reports/kepler_exoplanets.md`.

**Light curve:** KIC 10666592, Kepler Quarter 2 (`kplr010666592-2009259160929_llc.fits`), 4354 raw cadences → 2037 with `SAP_QUALITY == 0` and finite positive flux/error → 2037 after positive 5σ clipping (0 clipped). Baseline 84.21 d, cadence 29.42 min, robust scatter 93.6 ppm per cadence and 87.4 ppm in 1-hour bins (ordinary RMS 1528.7 ppm because the transits are retained), CROWDSAP = 0.9979, FLFRCSAP = 0.993, KEPMAG = 9.71, RADIUS = 1.991 R_sun, TEFF = 6350 K.

| Quantity | Recovered from Kepler light curve | NASA Exoplanet Archive (`pscomppars`) | Kepler KOI table (K00002.01) |
|---|---|---|---|
| Period (d) | **2.204604** | 2.204740 (−62 ppm) | 2.204735417 (−60 ppm) |
| Transit depth (ppm) | **5947.5 ± 2.1** (direct mean) / **5902.9 ± 2.2** (BLS box) | 6000.0 (0.6 %) → 99.1 % of archive | 6674.7 → 89.1 % of KOI |
| Duration (h) | 3.60 (BLS box, refined 0.15 d grid) | 3.88216 | 3.88864 |
| Mid-transit epoch (BKJD) | 174.2742 | archive `pl_tranmid` = 2454954.358572 BJD = BKJD 121.358572; cycle 44 predicted 218.3671 → **−0.02 h** | koi_time0bk = 121.3585417 |
| Rp (R_earth) | **16.82** (direct depth) / **16.76** (BLS box depth) | 16.92559 | — (koi_depth implies ~17.8) |
| BLS depth SNR | **2729** (BLS power 4,001,034) | — | koi_model_snr 5945.9 |
| Period alias check (depth SNR) | P/2 = 1844, **P = 2729**, 2P = 1910 | — | — |
| Odd–even (central 50 % window) | odd 6619.0 ± 4.2 ppm (n = 35), even 6634.2 ± 4.2 ppm (n = 34); difference **−15.2 ppm, 2.55σ** | — | — |
| Secondary eclipse (phase 0.5) | **50.3 ± 2.0 ppm, 24.56σ, 0.8 % of primary depth** | — | — |

**BLS search:** 274,179 coarse periods (0.5–15.0 d) × 6 durations (1.2–8.4 h). Coarse best: P = 2.203739 d, duration 0.18 d (4.32 h), depth 5338.8 ppm, power 3,688,582. Refined best: P = 2.204604 d, duration 0.15 d (3.60 h), depth 5902.9 ppm, power 4,001,034. Top distinct coarse peaks: 2.20374 d (power 3.69e6), 1.10257 d (1.81e6, P/2), 4.40963 d (1.78e6, 2P), 6.61069 d (1.39e6, 3P), 0.73472 d (1.12e6, P/3).

**Vetting verdicts.**
- *Period alias:* P is preferred; P/2 and 2P have lower depth SNR (1844 and 1910 vs 2729).
- *Odd–even:* difference −15.2 ppm (2.55σ formal), consistent with a planet-like constant depth. (Measured on the central 50 % flat-bottom window: in gappy data the ingress/egress sampling differs between odd and even transits, and a full-box mean gives a spurious ~1–4 % of depth difference.)
- *Secondary eclipse:* 50.3 ± 2.0 ppm at 24.56σ formal, but only **0.8 % of the primary depth** — far below the >10 % expected for a stellar secondary. Ratio-aware verdict: *"shallow dip (0.8 % of the primary depth, 24.56σ): not a stellar eclipsing binary; could be a planetary occultation or residual systematics."* This is consistent with the real optical occultation / phase-curve signal expected for the ultra-hot Jupiter HAT-P-7 b, though a single-quarter box measurement cannot separate the occultation from the phase-curve slope.
- *Depth, period, epoch, radius vs archive:* depth 99.1 % of archive, period −62 ppm, epoch −0.02 h from the archive ephemeris extrapolated 44 cycles into the quarter, radius 16.82 R_earth vs 16.93 R_earth (−0.6 %).

**Verdict: `recovered_known_planet`** — the blind search recovers HAT-P-7 b with a period agreeing with the archive to 62 ppm (well inside the 0.1 % = 1000 ppm threshold), the correct depth, radius and transit ephemeris, and no false-positive signature.

> Exact numbers depend on the quarter fetched and on the archive/KOI table state at retrieval time; see the latest `runs/kepler_exoplanets/*/results.json` and `reports/kepler_exoplanets.md` for the authoritative run.

## Evidence standard

Every external fact is an evidence item (`EV-KEPLER-0001`, ...) with:

- the exact query URL / API request (for the FITS download: the full MAST Download URL including the `uri=mast:Kepler/url/...` parameter),
- the source registry entry (landing page, citation, DOI when verified),
- the UTC retrieval timestamp, HTTP status, and whether the response came from the cache,
- a byte-exact copy of the raw response in `evidence_raw/` and its SHA-256,
- a short excerpt, an interpretation of why it is evidence, and caveats.

The run recorded **6 evidence items**:

| ID | Source key | What it is |
|---|---|---|
| `EV-KEPLER-0001` | `exoplanet_archive` | `pscomppars` row for HAT-P-7 b (384 bytes) |
| `EV-KEPLER-0002` | `kepler_koi` | KOI `CUMULATIVE` query `kepler_name='HAT-P-7 b'` → 0 rows (`[]`, 4 bytes): negative cross-match |
| `EV-KEPLER-0003` | `kepler_koi` | KOI `CUMULATIVE` cone search ±0.02 deg → K00002.01 / Kepler-2 b at 0.23 arcsec (256 bytes) |
| `EV-KEPLER-0004` | `kepler_koi` | KOI lookup `kepoi_name='K00255.01'` → Kepler-505 b at 6.24 deg: rejected cross-match (254 bytes) |
| `EV-KEPLER-0005` | `mast` | MAST CAOM product list for KIC 10666592: 2 products (1022 bytes) |
| `EV-KEPLER-0006` | `mast` | Kepler Quarter 2 long-cadence FITS light curve (466,560 bytes) |

`python scripts/verify_evidence.py` (if present in the workspace) re-hashes every stored raw file; the hashes are also recorded in `evidence.json` and `evidence.md`.

## Tests

`python -m pytest projects/kepler_exoplanets/tests -q` → **10 passed** (including the real cached light-curve parse test).

`tests/test_pipeline.py` injects synthetic box transits into a Kepler-like noisy light curve and checks that:

- BLS recovers the injected period, depth and duration (and that the local refinement is applied and the top coarse peak is the argmax);
- the P/2, P and 2P alias check prefers the true period;
- a clean synthetic planet passes vetting (direct depth near 6000 ppm, odd–even < 3σ, no significant secondary);
- alternating odd/even depths are detected at >4σ;
- a deep secondary eclipse is detected at >5σ and classified as eclipsing-binary-like;
- `classify_secondary` is ratio-aware (a significant 50 ppm dip on a 6000 ppm primary is *not* called an eclipsing binary; a deep >10 % secondary is; a deep but <5σ dip is not);
- depth→radius conversion is correct (including the HAT-P-7 b-like 0.006 depth around a 2 R_sun star → 16.9 R_earth);
- cleaning removes bad quality flags, NaNs and positive outliers, preserves deep negative transits (one-sided clip) and is not inflated by them, while a symmetric clip would remove them;
- the cached real Kepler FITS light curve (if present) parses with KEPLERID 10666592, CROWDSAP > 0.99 and RADIUS ≈ 1.991 R_sun.

## Limitations and caveats

- **Recovery, not discovery.** The demo recovers a known planet to validate the method; no discovery claim is made.
- **Single quarter, strict quality cut.** Only Quarter 2 is analysed, and its `SAP_QUALITY == 0` cut leaves 2037 of 4354 cadences (thruster/desaturation flags, rolling-band flags and data gaps remove roughly half). Multi-quarter data (Q2–Q17) would tighten the period and odd–even test; a documented, less strict flag policy could recover more cadences.
- **One-sided clipping.** Clipping only positive outliers is deliberate: a symmetric 5σ clip would remove the ~6000 ppm transits themselves. Negative instrumental glitches are therefore retained and left to BLS and the vetting tests.
- **Box-model depth and duration.** BLS uses a rectangular box and ignores limb darkening and 29.4-minute exposure smearing. The BLS box duration (3.60 h) is slightly shorter than the archive model T14 (3.88 h); the direct mean depth (5947.5 ppm) and the BLS box depth (5902.9 ppm) both sit slightly below the archive model depth (6000 ppm), and the derived radii (16.82 / 16.76 R_earth) are within ~1 % of the archive value (16.93 R_earth).
- **Optimistic formal errors.** PDCSAP errors (~25 ppm per cadence) are smaller than the observed 94 ppm scatter, so sigma values quoted from them (e.g. secondary 24.6σ, odd–even 2.55σ) are optimistic; using the robust scatter the secondary dip is still ~7σ and the odd–even difference ~1σ.
- **Odd–even window.** The odd–even test uses the central 50 % flat-bottom window because gappy ingress/egress sampling biases a full-box odd/even mean by a few percent of the depth (full-box difference ~−70 ppm, still <2 % of the depth and not binary-like).
- **Secondary eclipse interpretation.** HAT-P-7 b is an ultra-hot Jupiter with a strong optical phase curve (thermal emission and ellipsoidal variations) and a genuine shallow occultation. The 50 ppm in-phase-0.5 dip is consistent with a planetary occultation, but a single-quarter box measurement cannot separate occultation from phase-curve slope; it is not evidence for a stellar companion.
- **Archive/KOI values are composites.** pscomppars (literature composite, depth in percent = 6000 ppm) and the KOI DR25 table (depth 6674.7 ppm, ~11 % deeper) come from different fits; both are reported and each evidence record keeps its retrieval timestamp and hash.
- **Naming and cross-match pitfalls.** HAT-P-7 b is not a Kepler name: the KOI table lists it as Kepler-2 b / K00002.01, and KOI K00255.01 is a different star (Kepler-505 b, 6.24 deg away) that was explicitly rejected on position. An empty name-based query is a naming mismatch, not a non-detection.
- **Filename timestamps.** The standard Kepler quarter filename timestamps are processing stamps: e.g. `2010078095331` carries QUARTER = 4 in its header. The pipeline always reports the FITS `QUARTER` keyword, and tries Q2 first.

## Extending to unlabelled targets

The numerical core (`pipeline.py`) is target-agnostic. Pointing it at unlabelled Kepler long-cadence KIC targets produces ranked candidates with the same evidence trail; a limb-darkened transit fit, centroid-offset test, multi-quarter ephemeris and a documented quality-flag policy would be the next additions before claiming a new planet.
