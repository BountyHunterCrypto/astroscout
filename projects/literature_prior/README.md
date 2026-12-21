# Literature-prior check (`literature_prior`)

**What it does.** Answers "is this object already known?" for named astronomical objects with *sentence-level grounding*. For each object the pipeline searches **arXiv**, **OpenAlex** and **Crossref** (metadata search), records every query and retrieved item as byte-exact evidence, deduplicates the hits across sources, flags which works actually mention the object name (or an alias) in the title or abstract, runs **catalogue prior checks** (NASA Exoplanet Archive `pscomppars` for planets; JPL SBDB and MPC for asteroids) and builds a deterministic **grounded digest**: every sentence restates retrieved fields and carries a `[W#]` citation marker mapped to a references table with DOI/arXiv links and the source API, or an explicit source status such as *"No prior work retrieved from Crossref …"*. Zero-result searches are recorded in the **negative-evidence registry**, and a fabricated control name (`AstroScout-99999 b`) validates the not-found path.

Default objects: `WASP-39 b`, `pi Men c`, `(433) Eros`. Default control: `AstroScout-99999 b`.

## Data sources and links

| Source | What is used | Link |
|---|---|---|
| arXiv API | Atom XML metadata search (`search_query=all:"<name>"`, `start=0`, `max_results=N`, `sortBy=relevance`); broader fallback phrase when the exact phrase returns < 3 entries; ~3 s between calls | <https://export.arxiv.org/api/query> · [API docs](https://info.arxiv.org/help/api/index.html) |
| OpenAlex works API | JSON search (`search=<name>`, `per-page=N`, `select=id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index`); abstracts reconstructed from `abstract_inverted_index`; HTTP 429 retried after 5 s and 15 s | <https://api.openalex.org/works> · [docs](https://docs.openalex.org/) |
| Crossref REST API | JSON `query.bibliographic=<name>`, `rows=N`, `select=DOI,title,author,issued,container-title,type`; at most one polite retry on HTTP 429; 429 is a caveat, never negative evidence | <https://api.crossref.org/works> |
| NASA Exoplanet Archive | TAP `pscomppars` name/host substring query (planets only); zero rows → negative evidence | <https://exoplanetarchive.ipac.caltech.edu/> · [TAP docs](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) |
| JPL Small-Body Database | `sbdb_lookup` by asteroid designation → full name, orbit class, H, diameter (asteroids only) | <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html> · <https://ssd-api.jpl.nasa.gov/sbdb.api> |
| Minor Planet Center | `get-obs` OBS80 for the designation → number of observation lines, earliest/latest date, observatory-code count (lines never printed) | <https://www.minorplanetcenter.net/> · <https://data.minorplanetcenter.net/api/get-obs> |

Source keys used in evidence: `arxiv`, `openalex`, `crossref`, `exoplanet_archive`, `jpl_sbdb`, `mpc` (all registered in `astroscout_core/provenance.py` with citations; `ReportBuilder` adds the `literature_prior` project citations automatically).

## How to run

```bash
# from the astroscout/ workspace root
python -u projects/literature_prior/run.py                 # live run (default objects, max 10 results per source)
python -u projects/literature_prior/run.py --offline       # reuse cached HTTP responses only
python -u projects/literature_prior/run.py --objects "WASP-39 b,pi Men c,(433) Eros" --max-results 10 \
    --control-name "AstroScout-99999 b" --run-id myrun --no-console

python -m pytest projects/literature_prior/tests -q        # 17 unit tests (synthetic + optional cached real data)
python -u scripts/replay_run.py --project literature_prior # replay the latest run from evidence_raw/ only
python scripts/verify_evidence.py --project literature_prior
```

`--objects` is a comma-separated list; an object is treated as an asteroid when the name starts with `(N)`, `N Name` or a provisional designation such as `2015 QM18`, otherwise as a planet. `--max-results` caps the results per source per object (default 10).

## Outputs

Each run creates `runs/literature_prior/<UTC timestamp>/`:

| File | Contents |
|---|---|
| `report.md` / `report.json` | Summary, findings table, methods, per-object sections (source status & queries, catalogue prior, prior-work table, grounded digest, references), negative control, **negative-evidence registry**, interpretation for astronomers, limitations, citations, reproduction steps and the full evidence register. A copy of the latest report is written to `reports/literature_prior.md`. |
| `results.json` | Deterministic machine-readable results: per-object `name`, `kind`, `aliases`, `sources_status`, `counts`, `source_details` (queries, attempts, evidence ids), `works` (`id`, `doi`, `title`, `year`, `first_author`, `sources`, `matched_title`, `matched_abstract`, `snippet`, …), `digest`, `references`, `catalogue` matches, `negative_ids`; `control`; `negatives_count`; `verdict` (`literature_prior_check_completed`); `artifacts`; `source_keys`. No timestamps or run paths, so replays compare field-for-field. |
| `log.md` / `log.jsonl` | Step-by-step astronomer-facing log: `why`, `how`, inputs, results, interpretation, caveats, glossary explanations, evidence links. |
| `evidence.json` / `.md` / `.jsonl` + `evidence_raw/` | Every query and raw response (Atom XML, OpenAlex/Crossref/NEA JSON, SBDB JSON, MPC JSON) with exact query URL, UTC retrieval time, HTTP status, byte-exact copy and SHA-256. |
| `negatives.json` / `.md` / `.jsonl` + `negatives_raw/` | Negative-evidence registry: every zero-result search with exact query URL, raw empty response, SHA-256, completeness note and caveats. |
| `artifacts/prior_works.csv` | One row per unique work for all objects plus the control (`role,object,id,year,first_author,title,venue,arxiv_id,doi,url,sources,matched_title,matched_abstract,abstract_available,snippet`). |
| `artifacts/prior_works.json` | Same rows with the digest and references per object. |
| `artifacts/literature_prior.png` | Grouped bar chart: returned counts per source, unique works and title-matched works per object and control. |
| `replay_receipt.json` / `.md` | Written by `scripts/replay_run.py`: status, fields compared, mismatches, requests served from evidence, hash check. |

## How the grounded digest works

- **Deduplication.** Records from the three sources are merged when they share a normalised DOI (lower-case, resolver prefix and arXiv sentence punctuation removed; Crossref DOIs keep a legitimate trailing period), an arXiv identifier (version stripped) or a normalised title (accent-folded, alphanumeric, ≥ 12 characters, small number words folded: `2-Limbs` ≡ `Two-limbs`). Merging is transitive; a merged work lists all contributing sources and prefers arXiv > OpenAlex > Crossref for shared fields.
- **Match flags.** `matched_title` / `matched_abstract` are true when the object name or an alias occurs as a whole word/phrase in the retrieved title / abstract. Aliases: spacing (`WASP-39 b` → `WASP-39b`), Greek/LaTeX letter (`pi Men c` → `π Men c`; `$\pi$`, `$$\pi$$`, `\pi` are normalised for matching) and parentheses (`(433) Eros` → `433 Eros`, `Eros`; the bare short asteroid name is matched case-sensitively). `~` (LaTeX non-breaking space) counts as whitespace.
- **Ordering.** Works are sorted by year descending (unknown years last), then normalised title, DOI and arXiv id, and numbered `W1..Wn` per object.
- **Snippets.** First sentence of the retrieved abstract/summary containing the object name or an alias, else the first sentence; capped at 300 characters. If the source returned no abstract, the snippet is the title plus `[abstract not available from this source]`.
- **Digest.** Fixed templates restate only retrieved counts, titles, years, first authors and identifiers. Every sentence carries either `[W#]` markers (resolved in the References list to a full citation with DOI/arXiv URL and the source API) or a source status. Zero-result sources get *"No prior work retrieved from `<source>` for '<name>' (0 results returned by the metadata query; recorded as negative evidence NEG-LIT-…)"*; rate-limited/failed sources get an explicit caveat sentence instead (never a negative record). Works that do not mention the object are listed as possible name-ambiguity hits and are **not** counted as prior work.
- **Grounding rule: no citation, no claim.** Nothing about the object is added beyond what was retrieved; the digest and references are generated by pure functions in `pipeline.py`.

## Evidence and negative-evidence standard

- Every external fact is an `EV-LIT-NNNN` evidence item with the exact query URL/params, source registry entry, UTC retrieval time, HTTP status, a byte-exact raw copy in `evidence_raw/` and its SHA-256, plus an interpretation and caveats. All HTTP calls go through `HttpClient(project="literature_prior")`, so responses are cached and replayable.
- Every zero-result search (arXiv/OpenAlex/Crossref for the control or an object; NASA Exoplanet Archive `pscomppars` when no planet row matches; MPC when zero observation lines are returned) is a `NEG-LIT-NNNN` record with the exact query URL, raw empty response, SHA-256, a fixed search-date label (`2026-12-21`), tags (`negative-control`/`zero-result`, `not-found`) and a completeness note stating what the non-detection does and does not imply. HTTP 429 and other errors are recorded as evidence caveats, **not** as negative evidence.
- `nstore.markdown()` is embedded in the report as the "Negative-evidence registry" section; `scripts/verify_evidence.py` re-hashes both `evidence_raw/` and `negatives_raw/`.

## Actual results of the live run (`runs/literature_prior/20261221T190315Z`)

**Verdict: `literature_prior_check_completed`.** 17 evidence items (`EV-LIT-0001` … `EV-LIT-0017`), 2 negative-evidence records (`NEG-LIT-0001`, `NEG-LIT-0002`), 17 raw evidence files and 2 raw negative files, all hashes verified.

| Object | Kind | arXiv (status) | OpenAlex (status) | Crossref (status) | Unique works | Title-matched | Abstract-matched | Mentioned anywhere | Catalogue prior |
|---|---|---|---|---|---|---|---|---|---|
| WASP-39 b | planet | 10 (ok) | 10 (ok) | 10 (ok) | 25 | 13 | 13 | 15 | NEA `pscomppars`: WASP-39 b around WASP-39, P = 4.055294 d, Rp = 14.3363 R_earth, depth = 2.34348 %, SuperWASP, Transit |
| pi Men c | planet | 7 (ok) | 10 (ok) | 10 (ok) | 27 | 6 | 9 | 11 | NEA `pscomppars`: pi Men c around HD 39091, P = 6.267823 d, Rp = 2.10729 R_earth, depth = 0.026759 %, TESS, Transit |
| (433) Eros | asteroid | 10 (ok) | 10 (ok) | 10 (ok) | 25 | 22 | 15 | 25 | JPL SBDB: **433 Eros (A898 PA)**, orbit class Amor (AMO), NEO, H = 10.40, diameter 16.84 ± 0.06 km; MPC: **21,303** OBS80 observation lines, 1893-10-29 → 2026-09-19, 375 observatory codes |
| AstroScout-99999 b (control) | planet | 0 (empty, exact + fallback) | 0 (empty) | 10 (ok, 0 matched) | 10 | 0 | 0 | 0 | not queried |

**Top retrieved works (from the live run; full table in `report.md` / `artifacts/prior_works.csv`):**

- **WASP-39 b** — 25 unique works, 15 mentioning the object. Earliest dated matching work: 2016, Gracjan Maciejewski et al., *New transit observations for HAT-P-30 b, HAT-P-37 b, TrES-5 b, WASP-28 b, WASP-36 b, and WASP-39 b* [W17]; most recent: 2026, William Alexander Aldred, *WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budget and Detection Significance* [W3]. Other top hits: Srivastava 2026 *Data and posterior samples for LightCurve-aware Atmospheric Retrieval (LiCAR) I: JWST NIRSpec observations of WASP-39 b* [W1]; Savel 2026 *Precise Determination of the Metallicity and C/O of WASP-39~b …* [W2]; Ma 2025 *A new look into the atmospheric composition of WASP-39 b* (ApJ 1002, 208; arXiv:2504.07823) [W4]; Chen 2025 *Asymmetry and Dynamical Constraints in 2-Limbs Retrieval of WASP-39 b …* (AJ; arXiv:2504.00419, merged arXiv+OpenAlex) [W6]; Carter 2024 *A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b* (Nature Astronomy) [W8]; Espinoza 2024 *Inhomogeneous terminators on the exoplanet WASP-39 b* (Nature; arXiv:2407.10294) [W12]. Crossref's 10 fuzzy hits were mostly unrelated ("Wasp Allegory", "The Wasp", wasp nests) or about other WASP planets (e.g. Skaf 2024 on WASP-127 b/79 b/62 b, Hellier et al. on WASP-130b…142b and WASP-47b…67b) — all 10 flagged `matched_title=false, matched_abstract=false` and excluded from prior work.
- **pi Men c** — 27 unique works, 11 mentioning the object. Earliest dated matching work: 2018, D. Gandolfi et al., *TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae* [W14] (matched in abstract); most recent: 2026, Jake Turner, *Pi Men c: TESS data* (OpenAlex, no abstract) [W2]. Other matching hits: *Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$ Men c* (2025) [W3]; Huber et al. 2021 *A 20-Second Cadence View of Solar-Type Stars and Their Planets with TESS* [W7]; Kalinicheva et al. 2021 *On the thermal atmospheric escape of π Men c* [W9]; García Muñoz 2019 *Is pi Men c's atmosphere hydrogen-dominated? …* [W12]; *Pi Men c: The first confirmed water world?* (2019) [W13]; Hatzes et al. 2022 *A Radial Velocity Study of the Planetary System of Pi Mensae* [W6] (abstract match). OpenAlex and Crossref also returned 17 non-matching records (medical/other papers containing "men", "PI", "π") that the match flags correctly exclude.
- **(433) Eros** — 25 unique works, all 25 mentioning the object (22 in the title, 15 in the abstract). Earliest dated matching work: 1899, Henry Norris Russell, *Elements of (433) Eros* (Astronomical Journal) [W24]; most recent: 2025, J. L. Rizos et al., *An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Objects* (A&A 703, A178; arXiv:2510.03192) [W1]. Top hits include Rizza 2024 *Gradient based reachability analysis … Application to Eros proximity operations* [W2]; Korda 2023 *(433) Eros and (25143) Itokawa surface properties from reflectance spectra* (A&A 675, A50) [W3]; Inamdar 2018 *The (Non-)Magnetization of 433 Eros …* [W6]; Rivkin 2017 *Evidence for OH or H2O on the surface of 433 Eros and 1036 Ganymed* [W7]; Rozitis 2016 *The Surface Roughness of (433) Eros as Measured by Thermal-Infrared Beaming* [W9]; Cheng 2002 *Ponded deposits on asteroid 433 Eros* [W14]; Robinson 2002 *The geology of 433 Eros* [W15]; Zuber 2000 *The Shape of 433 Eros from the NEAR-Shoemaker Laser Rangefinder* (Science) [W19]; Bottke 1998 *1620 Geographos and 433 Eros: Shaped by Planetary Tides?* [W20]; and Crossref-only historical papers (Barnard 1900, Russell 1899).
- **Negative control `AstroScout-99999 b`** — arXiv exact phrase `all:"AstroScout-99999 b"` returned 0 entries and the fallback `all:"AstroScout-99999"` also returned 0 (`EV-LIT-0014`, `EV-LIT-0015`) → `NEG-LIT-0001`; OpenAlex returned 0 works (`EV-LIT-0016`) → `NEG-LIT-0002`; Crossref's fuzzy bibliographic query returned 10 items (`EV-LIT-0017`), **none** mentioning the control string (they are unrelated DOI records, some with the DOI repeated as title or author "xxxxxxxxxx xxxxxxxxxx"), so the control digest says *"None of the 10 retrieved works mentions 'AstroScout-99999 b' … not counted as prior work"* and still emits the two explicit *"No prior work retrieved from arXiv/OpenAlex"* sentences. No negative record was created for Crossref because it did not return zero results.
- **Negative-evidence registry** — 2 records, both from the control: `NEG-LIT-0001` (arXiv metadata search, raw empty Atom feed, 726 bytes) and `NEG-LIT-0002` (OpenAlex works search, raw empty JSON, 1,070 bytes). None of the three real objects had a zero-result source in this run, and no source was rate-limited (all requests returned HTTP 200 on the first attempt).

**Verification of this run**

- `python -m pytest projects/literature_prior/tests -q` → **17 passed** (synthetic Atom XML, `abstract_inverted_index` reconstruction, Crossref parsing, DOI/arXiv-id/title dedupe incl. `2-Limbs` ≡ `Two-limbs`, alias/match flags, snippet extraction and caps, grounded-digest content and sentence-by-sentence grounding, rate-limit/error caveat sentences, all-empty and unmatched-only digests, deterministic ordering, CSV/JSON exports, SBDB/MPC parsing, optional cached real-data test).
- `python -u scripts/replay_run.py --project literature_prior` → **`[reproduced] literature_prior/20261221T190315Z: fields_compared=1741, mismatches=0, requests_from_evidence=17, evidence_hashes=17/17, runtime=3.7 s`**.
- `python scripts/verify_evidence.py --project literature_prior` → 17 evidence items, 17 hashes verified, 0 failed; negatives: 2 (2 verified, 0 failed).

> Live APIs change: a re-run can return a different Crossref ranking (its bibliographic query is fuzzy), new arXiv/OpenAlex items or HTTP 429 responses. The committed run directory, `results.json` and `replay_receipt.md` are the authoritative record of the run reported above.

## Limitations and caveats

- **Metadata search only, not full text.** arXiv titles/abstracts, OpenAlex titles plus reconstructed abstracts (OpenAlex itself matches full text, but only title and abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text, tables or figures are missed; ADS full-text search was not available (no ADS token).
- **Coverage differs by source.** arXiv is preprint-heavy; OpenAlex mixes journals and preprints with variable abstract availability (many records have no `abstract_inverted_index`); Crossref indexes DOI metadata only (no abstracts in the selected fields) and its `query.bibliographic` is fuzzy, returning unrelated records even for a fabricated name.
- **Name ambiguity.** `pi Men c` collides with medical and other papers in OpenAlex and Crossref; `WASP-39 b` collides with other WASP planets and with wasps; `(433) Eros` can appear in unrelated contexts. Match flags are lexical (object name or alias as a whole word/phrase) and do not by themselves prove a paper is about the same physical object; unrelated hits are kept in the table but excluded from prior work.
- **Alias coverage is limited** to spacing, Greek/LaTeX letter and parentheses variants; other catalogue designations (e.g. `HD 39091 c` for pi Men c, or `A898 PA` for Eros) are not matched automatically. Near-duplicate titles that differ by more than accents/punctuation/number words may not merge (one such pair, `2-Limbs` vs `Two-limbs`, is merged by the number-word folding).
- **Rate limits.** arXiv requests are spaced by 3 s; OpenAlex shares a free daily budget without an API key and may return HTTP 429 (retried after 5 s and 15 s); Crossref may return HTTP 429 (at most one retry). A persistent rate limit leaves that source's status `rate_limited` and is recorded as a caveat, not as zero results — the digest then says *"No prior work retrieved from `<source>` … recorded as a caveat, not as negative evidence"*.
- **Caps.** Per-source result lists are capped at `--max-results` (default 10), so counts are "returned", not total matches (for `WASP-39 b` the APIs report 31 total arXiv entries, ~98,800 OpenAlex full-text matches and ~1.8 million Crossref fuzzy matches); ranking is arXiv relevance / OpenAlex relevance / Crossref fuzzy as returned.
- **Catalogue checks are name-substring queries.** NASA Exoplanet Archive `pscomppars` holds confirmed planets only (candidates in TOI/KOI tables are not queried); SBDB and MPC confirm prior identification of asteroids but say nothing about the literature; MPC observation lines are summarised (count, date span, observatory-code count), not reproduced, and the raw MPC response is ~1.7 MB.
- **Zero results are non-detections, not proof of absence.** Each negative record documents one query at run time; indices and coverage change over time.
- **Metadata quirks.** Titles, author names and venues are reproduced as returned (LaTeX such as `WASP-39~b`, `$\pi$`, trailing commas, Crossref records with the DOI as title or "xxxxxxxxxx xxxxxxxxxx" as author, one replacement character in a Crossref author name). The raw evidence preserves the exact bytes.
