# host_catalog — cross-facility exoplanet-host dossier catalog + negative-evidence registry

For a deterministic sample of bright **confirmed transiting exoplanet hosts** (NASA Exoplanet Archive `pscomppars`),
this project assembles one dossier row per host from several independent facilities and records **every empty
cross-match as a negative-evidence record** with its search footprint and a completeness note.

Every external fact is stored as evidence: exact query URL, source registry entry, retrieval time, HTTP status, a
byte-exact copy of the raw response in `evidence_raw/` and its SHA-256. Empty cross-matches go into the
`NegativeStore` (`negatives.json`, `negatives.md`, `negatives_raw/` with `NEG-HOST-NNNN` identifiers) together with the
search centre, radius, epoch and a `completeness_note` stating what the non-detection does and does not imply.

- `pipeline.py` — pure functions (no network, no logging): sample selection/dedup, separation math, nearest-match
  selection, Hipparcos-2 TSV cleaning, NSS summarisation, blend fraction / dilution computation, MAST collection
  counts, dossier-row assembly, deterministic CSV/JSON export.
- `run.py` — CLI: archive queries, evidence + negative-evidence recording, astronomer-facing run log, report, results.
- `tests/test_pipeline.py` — pytest suite (synthetic data + optional cached-real-data tests).

## Data sources

| Facility / catalogue | What is queried | Endpoint / link |
| --- | --- | --- |
| NASA Exoplanet Archive (`pscomppars`) | confirmed planets, host coordinates, V magnitude, transit depth/duration, Rp, R*, Teff, discovery method/facility | <https://exoplanetarchive.ipac.caltech.edu/TAP/sync> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| ESA Gaia Archive (`gaiadr3.gaia_source`) | nearest source within 3 arcsec: position, parallax, proper motion, G, BP−RP, RUWE, excess noise, `non_single_star`, radial velocity | <https://gea.esac.esa.int/tap-server/tap/sync> · [Gaia archive](https://gea.esac.esa.int/archive/) |
| ESA Gaia Archive (`gaiadr3.nss_two_body_orbit`) | one IN-list query for all matched `source_id`s: `nss_solution_type, period, eccentricity, mass_ratio, significance` | [Gaia DR3 NSS paper](https://doi.org/10.1051/0004-6361/202243934) |
| Hipparcos-2 (VizieR `I/311/hip2`, Harvard mirror) | nearest entry within 30 arcsec: `HIP, RArad, DErad, Plx, pmRA, pmDE, Hpmag` (`-out.max=5`) | <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv> · [VizieR I/311/hip2](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2) |
| Legacy Survey DR10 Tractor (`ls_dr10.tractor`, NOIRLab Astro Data Lab TAP) | sources in a ±0.006 deg (21.6 arcsec) RA/Dec box around each host (TOP 500), filtered in Python to ≤ 15 arcsec; griz magnitudes/fluxes, `fracmasked_r`, `rchisq_r`, `psfdepth_r`, `mjd_min/mjd_max` | <https://datalab.noirlab.edu/tap/sync> · [Legacy Survey DR10](https://www.legacysurvey.org/dr10/description/) |
| MAST CAOM (`Mast.Caom.Cone`, fallback `Mast.Caom.Filtered`) | observations associated with each host position (radius 0.003 deg = 10.8 arcsec), counted by `obs_collection` | <https://mast.stsci.edu/api/v0/invoke> · [MAST API](https://mast.stsci.edu/api/v0/) |
| Fink/LSST conesearch (optional, `--include-fink`, default **off**) | Rubin/LSST alerts within 60 arcsec (`n=20`) | <https://api.lsst.fink-portal.org/api/v1/conesearch> · [Fink](https://lsst.fink-portal.org/) |

## Sample definition (deterministic)

Parent query (one TAP request, cached under `host_catalog_nea_pscomppars_sample_v1`):

```sql
select hostname, pl_name, ra, dec, pl_orbper, pl_trandep, pl_trandur, pl_rade, st_rad, st_teff, sy_vmag,
       discoverymethod, disc_facility
from pscomppars
where pl_trandep is not null and sy_vmag is not null and sy_vmag < 11.5
order by sy_vmag asc
```

The query returns **756 rows for 628 distinct hosts** (2026-12-21). Selection rules applied in `pipeline.select_host_sample`:

1. keep rows with a host name, usable RA/Dec/V, a non-null `pl_trandep` and **`discoverymethod='Transit'`** (736 rows,
   614 hosts). This keeps the sample a sample of *transiting*-planet hosts: four of the ten brightest hosts in the raw
   result (HD 219134, HD 136352, 55 Cnc, HD 158259) are radial-velocity discoveries whose non-null `pl_trandep` is not a
   transit detection;
2. **one representative planet per host**: the transiting planet with the largest `pl_trandep`, ties broken by `pl_name`
   ascending (multi-planet hosts: HR 858 b/c/d, HD 50554 c/d, HD 25463 b/c, HD 63433 b/c);
3. sort hosts by `(sy_vmag, hostname)` ascending and take the first `--limit` (default **10**) hosts.

## Per-host queries

1. **Gaia DR3 cone** — `SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe,
   astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity
   FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', <ra>, <dec>, 0.001))`.
   The ADQL circle is 0.001 deg = 3.6 arcsec; matches are required to be within **3.0 arcsec** (haversine separation via
   `angular_sep_arcsec`) and the nearest source is kept. Cache key `host_catalog_gaia_<slug>`. Queries are spaced by 1 s
   because Gaia TAP intermittently returns HTTP 503 under bursts; the HTTP client retries with backoff.
2. **Gaia DR3 NSS two-body solutions** — one query after all hosts are matched:
   `SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit
   WHERE source_id IN (<sorted ids>)` (cache key `host_catalog_nss_two_body_all`). Column names were verified with
   `SELECT TOP 1 * FROM gaiadr3.nss_two_body_orbit`. Each matched host whose `source_id` is absent receives a
   `NegativeStore` record (catalogue `Gaia DR3 non-single-star (nss_two_body_orbit)`, source `gaia_archive`, the shared NSS
   response as raw response, search centre = host position, radius 3.0 arcsec, epoch `Gaia DR3 (epoch J2016.0)`, tags
   `["gaia","nss","negative"]`). Hosts with an NSS row carry the solution in the dossier and get no negative record.
3. **Hipparcos-2** — `crossmatch.vizier_asu` with `-source=I/311/hip2`, `-c=<ra> <dec>`, `-c.rs=30`,
   `-out=HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag`, `-out.max=5` (cache key `host_catalog_hip_<slug>`). VizieR TSV responses
   contain a units line and a dashed separator line that the generic TSV parser turns into pseudo-rows; `clean_hip2_rows`
   strips them so an empty table is never mistaken for a detection. Hit → nearest HIP entry in the dossier; empty table →
   negative record (radius 30 arcsec, epoch `Hipparcos epoch J1991.25`, completeness note quoting the host's V magnitude).
4. **Legacy Survey DR10 Tractor** — `crossmatch.datalab_tap` with
   `select top 500 <cols> from ls_dr10.tractor where (<ra between …>) and dec between … and …` in a ±0.006 deg box
   (RA condition split at RA = 0/360), filtered in Python to ≤ 15 arcsec (cache key `host_catalog_datalab_<slug>`).
   Data Lab is slow and flaky, so the host queries run concurrently in a thread pool (5 workers) while the Gaia, NSS and
   Hipparcos steps execute; evidence is recorded in host order. Each host is attempted up to 3 times at a 75 s timeout
   (network errors) in addition to `datalab_tap`'s own JDBC pool-error retries. No source within 15 arcsec → negative
   record (radius 15 arcsec, catalogue `Legacy Survey DR10 Tractor (ls_dr10.tractor)`, source `datalab`).
5. **MAST CAOM** — first a single short `Mast.Caom.Cone` probe (`{"service":"Mast.Caom.Cone","format":"json","params":{"ra":…,"dec":…,"radius":0.003}}`,
   10 s timeout, one attempt). `Mast.Caom.Cone` hangs/times out for minutes on these positions from this environment, so
   when the probe fails the failure is recorded as evidence and **`Mast.Caom.Filtered`** is used for all hosts
   (`s_ra`/`s_dec` box: ±0.003 deg in Dec, ±0.003/cos(dec) in RA, up to 3 attempts at a 45 s timeout because MAST
   intermittently answers slowly or with an HTTP 200 `{"status":"ERROR"}` payload). If the cone probe succeeds, the cone
   is tried per host with the same 10 s single attempt and the filtered query is used only for hosts whose cone request
   fails. Rows are counted by `obs_collection`; zero rows → negative record; failures → evidence + caveat, never a
   negative record. The POST envelope is identical to `crossmatch.mast_query`; it is inlined in `run.py` so the
   short-timeout probe and any failure payload can be captured as evidence and replayed deterministically.
6. **Fink/LSST alerts (optional)** — `--include-fink` runs `crossmatch.fink_conesearch(client, ra, dec, 60, n=20)` per host
   (cache key `host_catalog_fink_<slug>`); empty results → negative record, hits → evidence. **Off by default**; when off a
   log note records that the alert cross-match was skipped and no alert-based match or non-detection is claimed.

### Blend fraction and dilution (Legacy Survey DR10)

Within 15 arcsec of the host, the nearest Tractor source is the counterpart. With `flux_r` in nanomaggies:

- negative or non-finite `flux_r` values are clipped to zero (a source cannot contribute negative light; such sources are
  counted in `n_nonpositive_flux`);
- `blend_fraction_r = Σ flux_r(neighbours) / Σ flux_r(all sources within 15 arcsec) = 1 − F_host / F_total`;
- `dilution_factor_r = 1 / (1 − blend_fraction_r)` for `0 ≤ blend_fraction_r < 1` (else undefined);
- the observed depth is diluted as `d_obs = d_true · (1 − blend_fraction_r) = d_true / dilution_factor_r`, so
  `dilution_correction_ppm = archive_depth_ppm · (dilution_factor_r − 1)` is the depth hidden by the blend and
  `corrected_depth_ppm = archive_depth_ppm · dilution_factor_r` is the undiluted depth, with
  `archive_depth_ppm = pl_trandep (%) · 1e4`;
- a counterpart with `fracmasked_r > 0.5` or `psfdepth_r ≤ 0` is flagged `saturated`; numbers are still computed but
  `blend_reliable` is False. A counterpart with no positive r-band flux (TOI-480) gives an undefined blend fraction, not 0.

## How to run

```bash
python projects/host_catalog/run.py                       # live run, 10 hosts, Fink off
python projects/host_catalog/run.py --offline             # reuse the HTTP cache (no network)
python projects/host_catalog/run.py --limit 5             # smaller sample
python projects/host_catalog/run.py --include-fink        # also run the optional Fink alert conesearch
python projects/host_catalog/run.py --run-id myrun --no-console
```

The whole pipeline takes **~2.5–4.5 minutes** live from a cold cache (the final run took 201.2 s; other live runs
during development took 145–257 s depending on Data Lab and MAST load), and ~14 s with `--offline`. Every per-host query is cached with a
deterministic cache key (`host_catalog_<service>_<slug>`). Note that online runs always re-request live and refresh the
cache; the cache is used by `--offline` and as a fallback on network errors.

A failure of any single host/service query is recorded as failure evidence and a caveat and does not abort the run;
only failure of the NASA Exoplanet Archive sample query stops the pipeline.

## Outputs (per run, `runs/host_catalog/<run_id>/`)

| File | Content |
| --- | --- |
| `artifacts/host_catalog.csv` | one row per host, 74 fixed columns (see below); nested values are compact key-sorted JSON in the cell |
| `artifacts/host_catalog.json` | the same rows plus nested detail (`legacy_neighbours`, `nss_solutions`) |
| `results.json` | deterministic machine-readable results: `sample`, `hosts`, `negatives`, `n_negatives`, `summary_stats`, `verdict` (`host_catalog_built_with_negative_evidence`), `source_keys`, `artifacts`, `evidence_count`, `evidence_ids`, `negative_ids` |
| `evidence.json` / `.jsonl` / `.md`, `evidence_raw/` | every external fact and derived artifact with query URL, raw bytes and SHA-256 |
| `negatives.json` / `.jsonl` / `.md`, `negatives_raw/` | the negative-evidence registry with search footprints and completeness notes |
| `log.md` / `.jsonl` | astronomer-facing run log (`why`, `how`, `result`, `interpretation`, `caveats`, `explanation_keys`) |
| `report.md` / `report.json` | findings table, sample table, per-host dossier tables, blend/dilution table, "Negative-evidence registry (this run)", interpretation, limitations, citations, reproducibility, full evidence register |
| `replay_receipt.json` / `.md` | written by `scripts/replay_run.py`: hash check + field-by-field replay comparison |

**CSV columns (74).** Host/planet: `hostname, planet, ra, dec, sy_vmag, pl_orbper_d, pl_trandep_pct, pl_trandep_ppm,
pl_trandur_h, pl_rade_rearth, st_rad_rsun, st_teff_k, discoverymethod, disc_facility, host_planets_transiting`.
Gaia: `gaia_status, gaia_source_id, gaia_sep_arcsec, gaia_g, parallax, parallax_error, pmra, pmdec, bp_rp, ruwe,
excess_noise, excess_noise_sig, ruwe_flag, excess_noise_flag, gaia_non_single_star, gaia_n_in_cone`.
NSS: `nss_status, nss_solution, nss_solution_types, nss_period_d, nss_eccentricity, nss_mass_ratio, nss_significance`.
Hipparcos-2: `hip_status, hip_id, hip_sep_arcsec, hip_plx, hip_pmra, hip_pmdec, hip_hpmag, hip_n_in_cone`.
Legacy Survey DR10: `legacy_status, legacy_ls_id, legacy_sep_arcsec, legacy_mag_r, legacy_type, legacy_n_box_rows,
legacy_n_within_15arcsec, legacy_n_neighbours, legacy_blend_fraction_r, legacy_dilution_factor_r,
legacy_dilution_correction_ppm, legacy_corrected_depth_ppm, legacy_fracmasked_r, legacy_rchisq_r, legacy_psfdepth_r,
legacy_saturated, legacy_blend_reliable`.
MAST: `mast_status, mast_service, mast_n_observations, mast_counts_by_collection`. Fink: `fink_status, fink_n_alerts`.
Bookkeeping: `n_negatives, negative_ids, service_status, links, evidence_ids`.

The CSV bytes are themselves stored as evidence (`EV-HOST-0044`, raw file `evidence_raw/EV-HOST-0044_host_catalog.csv`)
under the NASA Exoplanet Archive source key `exoplanet_archive` (the provenance registry has no `nasa_exoplanet_archive`
key; that string is the citation key attached automatically).

## Evidence and negative-evidence standard

- **Evidence**: every archive response used is recorded with the exact query URL (including parameters), the source
  registry entry, UTC retrieval time, HTTP status, a byte-exact copy of the response and its SHA-256. Failure records keep
  the error payload when one exists (otherwise the error text) and are tagged `failed`; a failed query is **never**
  recorded as a non-detection.
- **Negative evidence**: a `NegativeRecord` requires `n_results == 0` (passing more raises `ValueError`) and a non-empty
  `completeness_note` (omitting it raises `ValueError`). Each record carries the catalogue, source, query URL/parameters,
  search centre (`{"ra","dec","frame":"ICRS"}`), search radius in arcsec, epoch/date, a copy of the raw empty (or shared
  query) response with SHA-256, an interpretation, caveats and tags. The negative registry is saved with
  `NegativeStore.save()` and its Markdown (`nstore.markdown()`) is embedded in the report section
  **"Negative-evidence registry (this run)"**.
- `python scripts/verify_evidence.py --project host_catalog` re-hashes every raw evidence file and every negative raw file.

## Actual results of the final run (`runs/host_catalog/20261221T195353Z`)

Live run, 201.2 s, 10 hosts, **44 evidence items** (6.0 MB of raw responses: 2 NASA Exoplanet Archive, 11 Gaia Archive,
10 Hipparcos-2/VizieR, 10 Data Lab, 11 MAST) and **12 negative-evidence records**. `pytest`: 20 passed. Replay:
`[reproduced] fields_compared=1416, mismatches=0, requests_from_evidence=43, evidence_hashes=44/44, runtime=11.9 s`.

### Sample (10 brightest confirmed transiting hosts with a tabulated depth and V < 11.5)

| Host | Planet | V (mag) | P (d) | Depth (ppm) | R* (R_sun) | Teff (K) | Other transiting planets in query |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | pi Men c | 5.650 | 6.26782 | 267.6 | 1.190 | 5998 | — |
| HR 858 | HR 858 b | 6.380 | 3.58529 | 213.7 | 1.258 | 6354 | HR 858 c, HR 858 d |
| HD 50554 | HD 50554 d | 6.856 | 28.06940 | 154.3 | 1.146 | 5968 | HD 50554 c |
| HD 73344 | HD 73344 b | 6.894 | 15.61100 | 520.5 | 1.220 | 6253 | — |
| HD 25463 | HD 25463 b | 6.911 | 7.04914 | 300.5 | 1.418 | 6353 | HD 25463 c |
| HD 63433 | HD 63433 c | 6.920 | 20.54383 | 799.4 | 0.934 | 5553 | HD 63433 b |
| TOI-4307 | TOI-4307 b | 7.170 | 32.69684 | 108.5 | 1.098 | 6079 | — |
| TOI-2128 | TOI-2128 b | 7.221 | 16.34136 | 372.1 | 1.117 | 5968 | — |
| TOI-480 | TOI-480 b | 7.280 | 6.86620 | 334.0 | 1.488 | 6174 | — |
| TOI-5807 | TOI-5807 b | 7.289 | 14.24184 | 225.0 | 1.647 | 6816 | — |

### Cross-match results

| Host | Gaia DR3 source_id | Gaia sep (") | G | Plx (mas) | RUWE | Excess noise (mas / σ) | NSS | HIP (sep ") | DR10 ls_id (sep ") | r mag | Blend frac | Dilution corr (ppm) | MAST obs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | 4623036865373793408 | 0.547 | 5.512 | 54.683 | 0.814 | 0.290 / 77.1 | none | HIP 26394 (26.55) | 10995121117993653 (0.55) | 5.46 | 0.000009 | 0.00 | 64 (HST 36, HLSP 28) |
| HR 858 | 5064574724769475968 | 0.081 | 6.265 | 31.542 | 0.889 | 0.224 / 90.8 | none | HIP 13363 (3.95) | 10995285792654038 (0.08) | 11.07 | 0.480599 | 197.74 | 7973 (SPITZER_SHA 7923, HLSP 28, TESS 16, HST 6) |
| HD 50554 | 3380479015342121600 | 0.051 | 6.715 | 32.185 | 1.002 | 0.131 / 13.3 | none | HIP 33212 (2.50) | none (0 box rows) | — | — | — | 2752 (SPITZER_SHA 2719, HLSP 16, TESS 9, HST 6, K2 2) |
| HD 73344 | 666427539629086976 | 0.078 | 6.763 | 28.376 | 0.976 | 0.123 / 17.9 | none | HIP 42403 (3.78) | 10995602784521210 (0.08) | 8.29 | 0.000009 | 0.00 | 3636 (SPITZER_SHA 3600, HLSP 17, TESS 10, HST 6, K2 3) |
| HD 25463 | 3301771025223950336 | 0.094 | 6.792 | 22.131 | 1.027 | 0.137 / 20.9 | none | HIP 18893 (4.57) | 10995518621616691 (0.09) | 8.29 | 0.001934 | 0.58 | 37 (HLSP 24, TESS 13) |
| HD 63433 | 875071278432954240 | 0.008 | 6.737 | 44.685 | 0.991 | 0.131 / 22.6 | none | HIP 38228 (0.37) | 10995621857069264 (0.01) | 7.91 | 0.001918 | 1.54 | 314 (SPITZER_SHA 207, HST 71, HLSP 19, TESS 15, GALEX 2) |
| TOI-4307 | 4648266774581927296 | 0.163 | 7.035 | 27.685 | 0.939 | 0.119 / 13.8 | none | HIP 25351 (7.91) | 10995127065537601 (0.16) | 9.83 | 0.013277 | 1.46 | 229 (HLSP 153, TESS 71, HST 5) |
| TOI-2128 | 1334288219648212352 | 0.084 | 7.081 | 27.269 | 1.070 | 0.140 / 23.5 | none | HIP 83827 (4.06) | 10995647342710731 (0.08) | 8.87 | 0.018047 | 6.84 | 37 (HLSP 26, TESS 9, HST 2) |
| TOI-480 | 2992025233741516928 | 0.050 | 7.159 | 18.423 | 0.986 | 0.115 / 13.2 | none | HIP 27849 (2.42) | 10995366152376685 (0.05) | n/a (flux 0) | undefined | undefined | 33 (TESS 14, HLSP 13, HST 6) |
| TOI-5807 | 2069743094972936832 | 0.040 | 7.184 | 13.687 | 0.962 | 0.132 / 17.2 | none | HIP 101511 (1.91) | none (0 box rows) | — | — | — | 34 (HLSP 25, TESS 9) |

Key numeric results:

- **Gaia DR3**: 10/10 hosts matched, separations 0.008–0.547 arcsec (one Gaia source per 3.6 arcsec circle).
  RUWE 0.814–1.070, **0 hosts above 1.4**; astrometric excess noise significant at > 5σ for all 10 (0.115–0.290 mas,
  13–91σ) because formal errors of bright stars are tiny — significance alone is not a companion flag.
- **Gaia DR3 NSS two-body solutions**: the IN-list query over all 10 `source_id`s returns **0 rows** → **10 negative
  records** (`NEG-HOST-0001` … `NEG-HOST-0010`), one per host, each with the 3 arcsec footprint, J2016.0 epoch and the
  NSS completeness note. No host has a DR3 two-body/acceleration solution in this table.
- **Hipparcos-2**: 10/10 hosts have an entry within 30 arcsec (all hosts are brighter than V = 7.3, inside Hipparcos
  completeness), separations 0.37–26.55 arcsec from the J2000 archive position — dominated by 24.75 yr of proper motion
  between J1991.25 and the archive epoch (largest for pi Men / HD 39091, pm ≈ 1.09 arcsec/yr). 0 Hipparcos negatives.
- **Legacy Survey DR10**: 8/10 hosts have a Tractor counterpart within 15 arcsec. Numbers of Tractor sources inside
  15 arcsec: HD 39091 4 (of 4 in the box), HR 858 10 (of 12), HD 73344 2 (of 5), HD 25463 10 (of 28), HD 63433 10 (of 14),
  TOI-4307 6 (of 7), TOI-2128 2 (of 3), TOI-480 14 (of 20). **HD 50554 and TOI-5807 have zero Tractor rows in the
  ±0.006 deg box** → 2 negative records (`NEG-HOST-0011`, `NEG-HOST-0012`). Blend fractions (r band, within 15 arcsec):
  HD 39091 0.000009, HR 858 0.480599, HD 73344 0.000009, HD 25463 0.001934, HD 63433 0.001918, TOI-4307 0.013277,
  TOI-2128 0.018047; TOI-480 undefined (all 14 Tractor rows inside 15 arcsec have `flux_r = 0`, `mag_r = inf`).
  Dilution corrections: 0.00, 197.74, 0.00, 0.58, 1.54, 1.46, 6.84 ppm respectively (dilution factors 1.000009,
  1.925295, 1.000009, 1.001937, 1.001921, 1.013455, 1.018379). **All 8 counterparts are saturated** (`fracmasked_r`
  0.998–1.006, `psfdepth_r = 0`), so `blend_reliable = false` for every host; HR 858's 48% blend fraction comes from a
  second almost fully masked source 4.3 arcsec away (flux 33 982 nMgy vs host 37 243 nMgy), which is plausibly
  saturation bleed rather than a physical neighbour.
- **MAST CAOM**: `Mast.Caom.Cone` failed its single 10 s probe (read timeout) → failure evidence `EV-HOST-0033` and the
  `Mast.Caom.Filtered` fallback for all 10 hosts. Observations found for **10/10 hosts** (15 109 CAOM rows in total);
  sample totals: SPITZER_SHA 14 449, HLSP 349, TESS 166, HST 138, K2 5, GALEX 2. TESS appears for 9/10 hosts; HD 39091 has only HST (36) and
  HLSP (28) rows in the field-centre fallback box (TESS observations whose field centre is not within 10.8 arcsec of the
  host are missed by the fallback — a known limitation of the field-centre search). Large Spitzer Heritage Archive row
  sets dominate HR 858, HD 50554 and HD 73344.
- **Fink/LSST alerts**: skipped (default off); noted in the log and report.
- **Negative-evidence registry**: 12 records — 10 Gaia DR3 NSS + 2 Legacy Survey DR10. Every host has at least one
  negative record; HD 50554 and TOI-5807 have two.

## Verification

```text
python -m pytest projects/host_catalog/tests -q
  -> 20 passed in 1.23s   (18 synthetic tests + 2 optional tests on the cached real responses; they skip if no cache)

python scripts/replay_run.py --project host_catalog
  -> [reproduced] host_catalog/20261221T195353Z: fields_compared=1416, mismatches=0,
     requests_from_evidence=43, evidence_hashes=44/44, runtime=11.9 s
     note: evidence records not requested during replay: ['EV-HOST-0044']   (the derived CSV artifact, not an HTTP response)

python scripts/verify_evidence.py --project host_catalog
  -> 44 evidence items, 44 hashes verified, 0 failed; negatives: 12 (12 verified, 0 failed)

python projects/host_catalog/run.py --offline --run-id offline_check
  -> 14.1 s; 42/44 evidence items served from cache (the MAST cone timeout has no HTTP response to cache, and the CSV
     artifact is derived); hosts identical to the live run; temporary run directory removed afterwards
```

`results.json` contains no timestamps, run ids or other non-deterministic fields; every list is built in a fixed order
(sample order, sorted counts, sorted NSS types), so the replay compares 1416 fields with zero mismatches.

## Limitations and caveats

- **Small, bright-biased sample**: 10 hosts with V = 5.65–7.29, the brightest confirmed transiting hosts with a
  tabulated depth. It is not volume-complete and cannot be used for population statistics. With `--limit` other sample
  sizes can be built from the same deterministic ordering.
- **Catalogue footprints and sensitivities differ**: Hipparcos-2 is complete only to V ≈ 7.3–9 (all hosts here are
  brighter, hence 10/10 entries); Legacy Survey DR10 covers ~20,000 deg² mostly in the northern sky; MAST holdings
  depend on which missions observed the field; Gaia NSS solutions exist only for companions producing detectable
  astrometric/spectroscopic non-single-star signatures.
- **Non-detection is not absence**: no Gaia NSS solution, no DR10 source within 15 arcsec, or no MAST observation means
  only that the object is absent from that catalogue within the stated radius and selection function. It does not rule
  out planets or companions. Failed queries are never converted into negative records.
- **Tractor saturation**: every DR10 counterpart in this bright sample has `fracmasked_r` ≈ 1 and `psfdepth_r = 0`;
  Tractor `flux_r` of the saturated host cores is not reliable photometry, so the blend fractions and dilution
  corrections are indicative only and all are flagged `blend_reliable = false`. A bright masked neighbour close to a
  saturated star (HR 858 at 4.3 arcsec) may be bleed rather than a physical blend. TOI-480 has zero r-band flux in all
  Tractor rows inside 15 arcsec, so its blend fraction is undefined rather than zero.
- **r band only**: blend fractions use Tractor `flux_r`, whereas transit depths were measured in the discovery bandpass
  (TESS/K2); no colour-dependent correction is applied, and negative fluxes are clipped to zero.
- **RUWE screening is not proof**: RUWE ≤ 1.4 does not exclude companions; the > 5σ excess-noise significance of these
  bright stars reflects tiny formal errors rather than detected companions.
- **Epoch differences**: NASA Exoplanet Archive coordinates (near J2000), Gaia DR3 (J2016.0) and Hipparcos-2 (J1991.25)
  refer to different epochs; no proper-motion propagation is applied, so Hipparcos separations (up to 26.5 arcsec) mix
  epoch motion with position errors and are cross-match diagnostics, not astrometric residuals.
- **MAST search method**: `Mast.Caom.Cone` timed out in its single 10 s probe, so `Mast.Caom.Filtered` (field-centre box)
  was used for every host. That fallback counts observations whose field centre lies within ±0.003 deg of the host,
  misses wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) and includes field-centre
  matches whose footprint may not cover the host. Counts are observation-level CAOM rows, not unique targets, datasets or
  downloaded products. MAST intermittently answers slowly or with HTTP 200 `status=ERROR` payloads; the pipeline retries
  up to 3 times and records any remaining failure as a caveat.
- **Data Lab flakiness**: Data Lab TAP is slow and intermittently returns JDBC pool errors or times out; queries run in a
  thread pool with retries, and a host whose query still fails is marked `failed` (not a non-detection). In the trial runs
  before the final one, 2 of 10 hosts failed this way; the final run had 0 Data Lab failures.
- **Fink/LSST alerts** are skipped by default; with `--include-fink` they are time-domain detections at their own epochs
  and a positional coincidence is a lead, not an identification.
- **Archive snapshots**: all values reflect the single retrieval recorded in the evidence items; archives are revised over
  time. Re-run rather than editing the report.
