# Alert-to-dossier service for the Rubin era (`alert_dossier`)

**What it does.** Given a Rubin/LSST alert (default demo: a real recent alert fetched from the public Fink/LSST API) or an arbitrary sky position, build an evidence-backed dossier: alert metadata, explicit time normalisation (MJD TAI → UTC/TDB), Gaia DR3 neighbours, Legacy Survey DR10 Tractor sources, a known-exoplanet-host check and MAST observation coverage. Empty catalogue results are recorded in the negative-evidence registry, and the same queries are exposed as a small local HTTP API (`--serve PORT`) so brokers or follow-up tools can call the service on demand.

Every external query is logged with astronomer-facing explanations, cached, hashed and cited as evidence, following the same pattern as `projects/tess_exoplanets`.

## Data sources and links

| Source | What we use | Link |
|---|---|---|
| Fink/LSST public API | `/api/v1/tags` (tag registry, API-support flag) and `/api/v1/tags?tag=<tag>&n=1&output-format=json` (Rubin alert packet with `r:`, `i:`, `f:` schema-prefixed keys) | <https://api.lsst.fink-portal.org/> · [portal](https://lsst.fink-portal.org/) |
| Gaia DR3 TAP | `gaiadr3.gaia_source` cone search (TOP 10): position, parallax, proper motion, RUWE, G, BP−RP | <https://gea.esac.esa.int/archive/> |
| NOIRLab Astro Data Lab TAP | `ls_dr10.tractor` RA/Dec box (TOP 200) + angular-separation filter: `ls_id`, type, griz magnitudes, brick, coadd MJD range | <https://datalab.noirlab.edu/> · [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/) |
| NASA Exoplanet Archive TAP | `pscomppars` cone search for confirmed planets and host-star positions (box fallback) | <https://exoplanetarchive.ipac.caltech.edu/> |
| MAST CAOM API | `Mast.Caom.Cone` (fallback `Mast.Caom.Filtered`) observation counts by `obs_collection` | <https://mast.stsci.edu/> · [API docs](https://mast.stsci.edu/api/v0/) |
| Astropy (`astroscout_core.time_audit`) | MJD(TAI) → JD(UTC) → JD(TDB) conversion and offsets at the alert epoch | <https://docs.astropy.org/en/stable/time/> |

Public links shown in every dossier and API response: Fink portal <https://lsst.fink-portal.org/>, Gaia archive <https://gea.esac.esa.int/archive/>, Legacy Survey viewer `https://www.legacysurvey.org/viewer?ra=<ra>&dec=<dec>&layer=ls-dr10`, NASA Exoplanet Archive <https://exoplanetarchive.ipac.caltech.edu/> (planet overview page when there is a match), MAST portal <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>.

## How to run

```bash
# from the astroscout/ workspace root
python projects/alert_dossier/run.py                          # demo: most recent alert for Fink tag extragalactic_new_candidate
python projects/alert_dossier/run.py --offline                # reuse cached HTTP responses only
python projects/alert_dossier/run.py --tag early_snia_candidate
python projects/alert_dossier/run.py --ra 137.3145 --dec 1.2995 --radius 15   # position-only dossier (no alert metadata)
python projects/alert_dossier/run.py --alert-json saved_alert.json             # dossier from a saved Fink alert JSON (list or single object)
python projects/alert_dossier/run.py --run-id my_run --no-console             # explicit run id, quiet console
python -m pytest projects/alert_dossier/tests -q
python scripts/replay_run.py --project alert_dossier          # re-execute from evidence_raw/ and compare results.json
```

Flags: `--offline`, `--run-id ID`, `--no-console`, `--ra RA --dec DEC` (ICRS degrees, both required together), `--alert-json FILE`, `--tag TAG` (default `extragalactic_new_candidate`; if the default tag returns no usable alert the pipeline falls back to `extragalactic_lt20mag_candidate`, `early_snia_candidate`), `--radius ARCSEC` (default 15; allowed 1–120; Gaia is additionally capped at 72 arcsec = 0.02 deg), `--serve PORT`.

If the requested tag is not API-supported or returns nothing usable, the run fails with a clear error (and still writes the run log/evidence); the fallback tags are only tried when `--tag` was not pinned.

### Local HTTP API (`--serve PORT`)

```bash
python projects/alert_dossier/run.py --serve 8765
# or, reusing cached responses for previously queried positions:
python projects/alert_dossier/run.py --serve 8765 --offline
```

The server is stdlib `http.server.ThreadingHTTPServer` (no extra dependencies), binds to `127.0.0.1` and runs until interrupted (Ctrl+C). It reuses the same query functions, dossier assembly and caveats as the CLI run; it does **not** write evidence per request.

```bash
curl "http://127.0.0.1:8765/health"
# {"status": "ok", "service": "alert_dossier", "version": "1.0", "endpoints": ["/health", "/dossier?ra=<deg>&dec=<deg>&radius=<arcsec>"]}

curl "http://127.0.0.1:8765/dossier?ra=137.3145254741&dec=1.2995094105&radius=15"
# 200 application/json: summary, target, alert (null in position mode), time_normalisation (null in position mode),
# services{gaia_archive, datalab, exoplanet_archive, mast}, service_counts, negatives, negative_count,
# not_queried, links, caveats

curl -i "http://127.0.0.1:8765/dossier?ra=abc&dec=1"
# HTTP/1.1 400 Bad Request  {"status": "error", "error": "ra must be a finite number in degrees (got 'abc')"}
```

| Route | Behaviour |
|---|---|
| `GET /health` | `200` with service status, version and endpoint list |
| `GET /dossier?ra=<deg>&dec=<deg>[&radius=<arcsec>]` | `200` with the JSON dossier summary + links + caveats. `ra` in [0, 360), `dec` in [-90, 90], `radius` in [1, 120] arcsec (default 15). Missing, non-numeric, non-finite or out-of-range parameters → `400` with `{"status": "error", "error": "..."}` and no archive query is made. An upstream archive exception → `502`. Unknown paths → `404`. |

The API is position-only (no alert metadata). Its JSON payload is produced by `pipeline.json_safe_summary(dossier)` — the same function used to build the CLI summary text — so `caveats`, `not_queried`, `negatives` (question + completeness note) and `links` are identical to a position-only CLI run. Negative records returned by the API carry no `NEG-...` id because no registry file is written per request; the CLI run records them as `NEG-ALERT-NNNN`.

## What each step does (and why it matters for an astronomer)

1. **Fink tag registry and alert fetch (demo mode).** `GET /api/v1/tags` confirms from Fink's own registry that the demo tag is `API support: true` and records its definition; then `GET /api/v1/tags?tag=<tag>&n=1&output-format=json` returns the alert packet. The first record is parsed with a prefix-aware picker (`r:` diaSource → `i:` diaObject/PRV → `f:` Fink-added → bare key), so the dossier is robust to the exact key naming. Extracted: `diaObjectId`, `diaSourceId`, `ra`, `dec` (+ uncertainties), `midpointMjdTai`, `band`, `psfFlux`/`psfFluxErr` (+ derived AB magnitude), `snr` (or computed from PSF flux/error), aperture flux, visit/detector/exposure, reliability, extendedness, `ssObjectId`, all `f:clf_*` classifier fields (scores, class indices, and −1.0 "not available" sentinels) and Fink's own non-null `f:xm_*` cross-match annotations. `--alert-json` and position-only mode skip this step (and say so in the log and report).
2. **Time normalisation.** `JD(TAI) = MJD(TAI) + 2400000.5` → `JD(UTC)` via `astroscout_core.time_audit.tai_to_utc_jd` → `JD(TDB)` via `utc_to_tdb_jd`; offsets from `scale_offsets_seconds`. The computed table is stored as evidence with source `astropy`. Skipped in position-only mode (recorded as "not queried").
3. **Gaia DR3 cone search.** `SELECT TOP 10 … FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', ra, dec, r))` with `r = min(radius, 72 arcsec) / 3600` deg. Rows are filtered by great-circle separation in Python and sorted nearest-first. For the nearest source the dossier also reports a linear proper-motion propagation from the Gaia epoch J2016.0 to the alert epoch as a secondary diagnostic. Empty → negative-evidence record.
4. **Legacy Survey DR10 Tractor (Data Lab TAP).** `select top 200 … from ls_dr10.tractor where (ra between …) and dec between …` with a `1/cos(dec)` RA margin (split at RA = 0/360 when the box wraps), then filtered to `separation ≤ radius` and sorted nearest-first. Empty → negative-evidence record.
5. **NASA Exoplanet Archive.** `select … from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', ra, dec, r))`; if that fails, a small RA/Dec box query filtered in Python (the fallback is recorded explicitly). Empty → negative-evidence record.
6. **MAST CAOM.** `POST {"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": …, "dec": …, "radius": radius_deg}}`; fallback `Mast.Caom.Filtered` on `s_ra`/`s_dec` if the cone service fails. Rows are summarised by `obs_collection`, and the nearest field centres / distinct examples are listed. MAST rows are observations whose footprint overlaps the cone, not counterparts; MAST empties are not negative-evidence records (heterogeneous coverage).
7. **Dossier assembly and report.** Status counts, nearest matches, negative ids, caveats, not-queried items and links are assembled into `results.json`, `report.md`, `negatives.md` and the evidence register.

**Not queried (stated explicitly, never faked as a negative):** Solar System object cross-match (SBDB/MPC). When the alert has no `ssObjectId` the dossier records *"alert metadata does not associate this alert with a known Solar System object (no ssObjectId); no SBDB/MPC cross-match is performed for a generic sky position"*; if an `ssObjectId` were present it would be reported and follow-up left to `projects/rubin_asteroids`. Also not queried: other Fink alerts at the position (only the supplied alert is used), and — in position-only mode — alert time normalisation.

## Outputs

Each CLI run creates `runs/alert_dossier/<run_id>/`:

| File | Contents |
|---|---|
| `log.md` / `log.jsonl` | Step-by-step run log: why (for astronomers), how, inputs, result, interpretation, caveats, evidence links, glossary explanations |
| `evidence.json` / `evidence.md` / `evidence.jsonl` | Full evidence register: exact query URLs, source registry entry, retrieval timestamps, HTTP status, raw file path, SHA-256, excerpt, interpretation, caveats |
| `evidence_raw/` | Byte-exact copies of every raw response (`fink_tags.json`, `fink_alert_<tag>.json`, `time_normalisation.json`, `gaia_dr3_cone.json`, `ls_dr10_tractor.xml`, `nea_pscomppars.json`, `mast_caom_cone.json`) |
| `negatives.json` / `negatives.md` / `negatives.jsonl` | Negative-evidence registry: question, catalogue, search centre (ICRS), radius, epoch/date, query URL, completeness note, caveats, raw empty response and SHA-256 |
| `negatives_raw/` | Byte-exact copies of the raw empty responses |
| `report.md` / `report.json` | Summary, findings table, alert metadata + classifier table + broker cross-match annotations, time-normalisation table, per-service dossier tables (status, matches, nearest, separation, properties, link), negative-evidence registry, interpretation for astronomers, limitations, reproduction, citations, full evidence register |
| `results.json` | Deterministic machine-readable results (alert, time normalisation, per-service status/counts/nearest/separations/matches, negatives, links, caveats, evidence ids, verdict `alert_dossier_built`, artifacts, source keys) |
| `replay_receipt.json` / `replay_receipt.md` | Written by `scripts/replay_run.py`: reproducibility receipt |

A copy of the latest report is written to `reports/alert_dossier.md`. `results.json` contains no retrieval/generation timestamps, so replaying the run from `evidence_raw/` reproduces it field-for-field.

## Evidence and negative-evidence standard

- **Evidence.** Every external fact is an `EV-ALERT-NNNN` item with the exact request URL, the registry source (landing page, citation, DOI where one exists), UTC retrieval time, HTTP status, a byte-exact raw copy in `evidence_raw/` and its SHA-256, plus an excerpt, an interpretation (why it is evidence) and caveats. `python scripts/verify_evidence.py --project alert_dossier` re-hashes every file.
- **Negative evidence.** An empty Gaia DR3, Legacy Survey DR10 or NASA Exoplanet Archive result becomes a `NEG-ALERT-NNNN` record (`negatives.json`/`.md`) holding the question, catalogue, search centre `{"ra", "dec", "frame": "ICRS"}`, radius in arcsec, epoch/date (the alert UTC epoch when there is an alert, otherwise the search date), the exact query URL, a byte-exact copy of the raw empty response and its SHA-256, a **completeness note** (what the non-detection does and does not imply: Gaia depth G ≈ 21 / TOP-10 cap; Legacy Survey DR10 footprint and depth ≈ 23.5–24 mag in r; NEA confirmed planets only, host-star coordinates) and caveats. A **failed** query is never recorded as a negative; it is evidence with `status: failed` and a caveat in the dossier. A Solar System cross-match that was not attempted is recorded under `not_queried`, not in the negative registry.
- **Citations.** `ReportBuilder` adds `PROJECT_CITATIONS["alert_dossier"]` (data and conclusions) and `SOURCE_CITATIONS` for every evidence source automatically; `citations.py` is not modified.

## Results of the reference run

Run directory: `runs/alert_dossier/20261221T190830Z` (live run, 2026-12-21). All numbers below are copied from its `results.json` / `report.md`.

**Alert** (Fink tag `extragalactic_new_candidate`, fetched live):

| Field | Value |
|---|---|
| diaObjectId / diaSourceId | `171369954607628332` / `171369954921152518` |
| RA, Dec (ICRS) | 137.3145254741°, +1.2995094105° (09h09m15.49s, +01d17m58.2s) |
| Band / SNR | i / 7.184 |
| PSF flux | 30216.5 ± 4043.6 nJy ≈ 20.199 ± 0.145 AB mag (difference-image flux) |
| Visit / detector / exposure | 2026122000541 / 8 / 30 s (`singles_i`) |
| Reliability / extendedness | 0.999958 (v0.3) / 0.4475 |
| SSObject association | `ssObjectId = 0` → none (not queried, not a negative) |
| Broker classifier scores (`f:clf_*`) | cats = 0.7856 (class index 11), snnSnVsOthers = 0.7659, earlySNIa = −1.0 (not available) |
| Broker cross-match annotations (`f:xm_*`) | `gaiadr3_DR3Name = Fail`, `gaiadr3_VarFlag = 0`, `simbad_otype = Fail` |
| Packet | 144 keys, prefixes `f` and `r`; Fink broker 5.0rc0, science 9.7.0, LSST schema `lsst.v11_2` |

**Time normalisation** (`midpointMjdTai` is MJD TAI):

| Scale | Value |
|---|---|
| MJD (TAI) / JD (TAI) | 61395.359215336 / 2461395.859215336 |
| JD (UTC) / MJD (UTC) | 2461395.858787095 / 61395.358787095 |
| UTC (ISO) | **2026-12-21 08:36:39.205** |
| JD (TDB) / MJD (TDB) | 2461395.859587831 / 61395.359587831 |
| TDB (ISO) | 2026-12-21 08:37:48.389 |
| TAI − UTC / TT − UTC / TDB − UTC | 37.000 s / 69.184014 s / 69.183612 s (TDB − TT = −0.402 ms) |

**Service outcomes** (15 arcsec cone):

| Service | Status | Matches / rows | Nearest match | Sep (arcsec) | Key properties |
|---|---|---|---|---|---|
| Gaia DR3 | ok | 2 / 2 | `3843602001678679936` | 0.157 | G = 18.20, BP−RP = 2.00, parallax 1.088 ± 0.157 mas, pmRA = −2.64, pmDec = +7.99 mas/yr, RUWE = 0.981 |
| Legacy Survey DR10 | ok | 3 / 6 | `10995470819133901` | 0.157 | PSF, g = 19.67, r = 18.24, i = 17.44, z = 17.10, brick `1373p012`, coadd MJD 58146.2–58923.2 (UTC) |
| NASA Exoplanet Archive | empty | 0 / 0 | — | — | non-detection → `NEG-ALERT-0001` |
| MAST CAOM | ok | 72 / 72 | `sdss_image_000308-6-0207` (nearest field centre) | 76.4 | SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3 |

- **Gaia proper-motion propagation:** linear propagation from J2016.0 to the alert epoch (Δt = +10.970 yr, total proper motion 92.3 mas) moves the star to RA 137.3144990, Dec +1.2994943 → separation **0.110 arcsec** (from 0.157 arcsec at J2016.0).
- **Cross-archive agreement:** the Gaia DR3 and Legacy Survey DR10 nearest counterparts coincide (mutual separation 0.000 arcsec) — two independent catalogues identify the same red point source (Gaia G = 18.20, BP−RP = 2.00; Tractor r = 18.24, type PSF) 0.16 arcsec from the alert position. Notably Fink's own `f:xm_gaiadr3_DR3Name` annotation is `Fail` (no broker match); the dossier reports both and treats the broker annotation as advisory.
- **Other Legacy sources in the cone:** `10995470819133845` at 11.49 arcsec (PSF, r = 20.62) and `10995470819134015` at 13.42 arcsec (SER, r = 20.38).
- **Negatives:** 1 — `NEG-ALERT-0001` (no confirmed exoplanet host in `pscomppars` within 15 arcsec; raw response `[]`, 4 bytes, SHA-256 `3fbbd4c6d761…`). Gaia and Legacy Survey both have matches, so no other negative was recorded.
- **Evidence:** 7 items, `EV-ALERT-0001` … `EV-ALERT-0007` (Fink tag registry, Fink alert, astropy time normalisation, Gaia, Data Lab, Exoplanet Archive, MAST). `scripts/verify_evidence.py --project alert_dossier`: 7/7 hashes verified, 1/1 negative raw file verified.
- **Verdict:** `alert_dossier_built` — a positional cross-match and triage product, not a classification. (The alert is a SNR ≈ 7 difference-image detection 0.16 arcsec from a red G ≈ 18.2 star; whether it is a transient associated with that star, a variable, or an artefact requires image and light-curve inspection.)

> The Fink tag endpoint is a live stream: a later live run may return a different alert, and therefore different positions and archive answers. The run directory and `results.json` are the authoritative record; `--offline` reproduces the cached responses of the alert fetched above.

**Tests and replay (actual):**

- `python -m pytest projects/alert_dossier/tests -q` → **45 passed** (synthetic alert parsing for `r:`/`i:`/`f:`/bare keys, TAI→UTC 37 s normalisation, matching, dossier assembly, link builders, MAST summaries, parameter validation, threaded HTTP API tests with patched archive functions including 400/404/502 paths, plus optional cached-real-alert and latest-run tests).
- `python -u scripts/replay_run.py --project alert_dossier` → `[reproduced] alert_dossier/20261221T190830Z: fields_compared=497, mismatches=0, requests_from_evidence=6, evidence_hashes=7/7, runtime=1.69 s` (the only evidence record not requested is `EV-ALERT-0003`, the locally computed time-normalisation table, which has no HTTP response).

## Limitations and caveats

- **Not a classification or discovery.** Matches are positional candidates with quoted separations; a small separation does not prove physical association, and an empty cone does not prove absence. Follow-up (difference-image and cutout inspection, light-curve extraction, spectroscopy) is required.
- **Broker metadata is probabilistic.** Fink classifier scores and tags are recorded as metadata, not used to label the source; a score of −1.0 means the classifier did not run / is not applicable. Fink's own `f:xm_*` cross-match annotations are advisory (for this alert its Gaia annotation is `Fail` while the independent cone search finds a star at 0.157 arcsec).
- **Gaia DR3.** Positions refer to epoch J2016.0; the J2016.0 separation is quoted first and linear proper-motion propagation to the alert epoch is only a diagnostic (no perspective acceleration or parallax). The query is `TOP 10` without `ORDER BY distance`, so in crowded fields the count is a lower limit; RUWE > 1.4 is a screening flag, not proof of a companion; DR3 is magnitude-limited (G ≈ 21).
- **Legacy Survey DR10.** Static coadd imaging (here MJD 58146–58923, i.e. 2018–2020) from an earlier epoch, no Galactic-plane coverage; a missing source can mean outside-footprint rather than faint; Tractor photometry is forward-modelled and uncertain near the detection limit. Data Lab TAP is slow (tens of seconds to minutes) and occasionally returns JDBC pool errors; the helper retries and a failure is recorded, not hidden.
- **NASA Exoplanet Archive.** `pscomppars` lists confirmed planets only, with host-star (not planet) coordinates and literature-composite parameters that change over time.
- **MAST.** CAOM rows are observations whose footprint overlaps the cone, including wide-field survey images (TESS FFIs, PS1 skycells, …) not targeted at this position; counts are observation-level rows, not unique targets, and no products were downloaded or analysed.
- **Alert payload.** Fluxes are difference-image PSF fluxes in nJy (the AB magnitude derived from them is approximate and ignores colour terms); alerts are single-epoch detections and can be revised by the broker. The alert is a snapshot at retrieval time.
- **Solar System objects.** No SBDB/MPC cross-match is performed for a generic sky position; the absence of `ssObjectId` is recorded as "not queried", never as a negative result.
- **HTTP API.** Position-only (no alert metadata); no evidence or negative-registry files are written per request; responses are computed live from the archives (or the local HTTP cache with `--offline`), so latency and upstream availability apply. The server has no authentication and binds to `127.0.0.1` only.
- **Replay.** `results.json` is deterministic; the replay receipt ignores only timestamp/run-id keys and the deterministic `*_utc_s` time-offset fields. Failed-query error text is kept in the report/log/evidence, not in `results.json`, so a replay after a transient upstream failure still compares equal on status.

## Files

- `pipeline.py` — pure functions (no network, no logging): Fink alert parsing/normalisation, time normalisation via `astroscout_core.time_audit`, Gaia epoch propagation, nearest-source matching, MAST summaries, negative-evidence templates, dossier assembly, link builders, JSON-safe summary (`json_safe_summary` / `api_payload`), parameter validation.
- `run.py` — CLI, archive query functions with evidence/negative recording, run log, report, `results.json`, and the HTTP API (`make_server`, `DossierAPIHandler`, `serve`, `build_api_dossier`).
- `tests/test_pipeline.py` — pytest suite (no network).
- `README.md` — this file.
