# Run log — Literature-prior check — is this object already known? (grounded digest)

- **Project:** `literature_prior` · **Run directory:** `runs/literature_prior/20261221T190315Z` · **Started (UTC):** 2026-12-21T19:03:15Z
## 0. Scientific question and context

**Question.** Is each named object already known? For each object, what prior work and catalogue records exist, and can every statement in the resulting digest be traced to a retrieved title/abstract snippet with a DOI or arXiv link?

This pipeline performs a literature-prior check for named astronomical objects. It searches arXiv, OpenAlex and Crossref metadata, deduplicates the retrieved records across sources, flags which works actually mention the object name (or an alias) in the title or abstract, runs catalogue prior checks (NASA Exoplanet Archive for planets, JPL SBDB and MPC for asteroids) and builds a deterministic grounded digest in which every sentence restates retrieved fields and carries a [W#] citation marker or an explicit source status. Zero-result searches are recorded in the negative-evidence registry, and a non-existent control name validates the not-found path.

**Targets / inputs.**

- **objects:**
  - WASP-39 b
  - pi Men c
  - (433) Eros
- **control_name:** AstroScout-99999 b
- **max_results:** 10
- **search_date_label:** 2026-12-21

**Data sources.**

- arXiv API (Atom XML metadata search; 3 s between calls; broader fallback query when the exact phrase returns < 3 entries)
- OpenAlex works API (JSON; search + reconstructed abstracts; HTTP 429 retried after 5 s and 15 s)
- Crossref REST API (JSON; query.bibliographic; at most one polite retry on HTTP 429)
- NASA Exoplanet Archive TAP (pscomppars; planets)
- JPL Small-Body Database API (asteroids)
- Minor Planet Center get-obs API (asteroids; OBS80 summary only)

**Why this matters (for astronomers).** Before claiming a new object, planet, or result, an astronomer has to establish what is already known. Automated literature searches return noisy lists: arXiv and OpenAlex index abstracts (OpenAlex also full text), Crossref's bibliographic search is fuzzy, names are ambiguous ('pi Men c' collides with medical papers in Crossref), and some sources rate-limit. A useful prior-work check therefore has to (1) keep the raw response of every query, (2) say which hits actually mention the object, (3) quote only retrieved text, and (4) distinguish 'zero results' from 'the query failed'. That is what this pipeline records.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>
## 1. Classify the target names, derive aliases and lay out the queries

*Step key:* `plan_queries` · *UTC:* 2026-12-21T19:03:15Z

**Why (for astronomers).** The same string can name a planet or an asteroid, and literature searches fail on harmless spelling variants: 'WASP-39 b' is often written 'WASP-39b' or 'WASP-39~b', 'pi Men c' appears as 'π Men c' or in LaTeX as '\pi Men c', and '(433) Eros' is written '433 Eros'. The alias list drives the relevance flags and snippet selection, while the object class decides which catalogue prior checks apply (exoplanet archive vs SBDB/MPC).

**How.** Planet vs asteroid is decided from the designation syntax (a leading '(N)' or 'N Name' or a provisional designation such as '2015 QM18' is an asteroid; everything else is treated as a planet). For each object we plan an exact arXiv phrase query and a broader fallback (host name without the planet letter, or the asteroid number without parentheses), an OpenAlex works search and a Crossref bibliographic query, capped at 10 results per source.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **objects:**
  - WASP-39 b
  - pi Men c
  - (433) Eros
- **control_name:** AstroScout-99999 b
- **max_results:** 10

**Result.**

- **plan:**
| name | kind | aliases | arxiv_exact | arxiv_fallback | asteroid_designation |
| --- | --- | --- | --- | --- | --- |
| WASP-39 b | planet | ["WASP-39 b", "WASP-39b"] | all:"WASP-39 b" | all:"WASP-39" | n/a |
| pi Men c | planet | ["pi Men c", "π Men c"] | all:"pi Men c" | all:"pi Men" | n/a |
| (433) Eros | asteroid | ["(433) Eros", "433 Eros", "Eros"] | all:"(433) Eros" | all:"433 Eros" | 433 |
- **control:**
  - **name:** AstroScout-99999 b
  - **kind:** planet
  - **aliases:**
    - AstroScout-99999 b
    - AstroScout-99999b
  - **arxiv_exact:** all:"AstroScout-99999 b"
  - **arxiv_fallback:** all:"AstroScout-99999"

**Interpretation.** 2 object(s) are treated as planets (NASA Exoplanet Archive catalogue prior) and 1 as asteroids (JPL SBDB + MPC catalogue prior); the control name 'AstroScout-99999 b' is searched in the literature sources only.

**Caveats & limitations.**

- Classification is syntactic: an unusual designation (e.g. a comet or a star with a planet letter) may need manual adjustment.
- Aliases cover common variants only (spacing, Greek letter, LaTeX, parentheses); other catalogue names (e.g. HD 39091 c for pi Men c) are not searched automatically.
- The control name is searched with the same arXiv fallback rule as the real objects, so the not-found path is exercised identically.
## 2. Search arXiv, OpenAlex and Crossref for prior work on WASP-39 b

*Step key:* `literature_search_WASP-39_b` · *UTC:* 2026-12-21T19:03:18Z

**Why (for astronomers).** This is the core prior-work check: has this object already been studied or even discovered? arXiv covers preprints (titles and abstracts), OpenAlex covers journal and preprint metadata with reconstructed abstracts, and Crossref covers DOI-registered works. Because the three overlap and each returns some noise, the raw responses are kept as evidence, records are deduplicated by DOI / arXiv id / normalised title, and every work is flagged for whether it actually mentions the object name or an alias in its title or abstract.

**How.** arXiv: `all:"WASP-39 b"` (max_results=10, sortBy=relevance), plus the broader fallback `all:"WASP-39"` when the exact phrase returns fewer than 3 entries; calls are spaced by 3 s. OpenAlex: `search=<name>` with per-page cap, HTTP 429 retried after 5 s and 15 s. Crossref: `query.bibliographic=<name>` with rows cap, at most one retry on HTTP 429. Records are merged when they share a normalised DOI, arXiv identifier or normalised title (>= 12 characters); works are sorted by year descending then title and numbered W1..Wn.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **object:** WASP-39 b
- **aliases:**
  - WASP-39 b
  - WASP-39b
- **max_results:** 10

**Result.**

- **sources_status:**
  - **arxiv:** ok
  - **openalex:** ok
  - **crossref:** ok
- **counts:**
  - **arxiv:** 10
  - **openalex:** 10
  - **crossref:** 10
  - **unique_works:** 25
  - **matched_title:** 13
  - **matched_abstract:** 13
  - **matched_any:** 15
  - **abstract_available:** 14
- **negative_ids:** []
- **top_works:**
| id | year | first_author | title | sources | matched_title | matched_abstract |
| --- | --- | --- | --- | --- | --- | --- |
| W1 | 2026 | Divyansh Srivastava | Data and posterior samples for LightCurve-aware Atmospheric Retrieval (LiCAR) I: JWST NIRSpec observations of WASP-39 b | ["openalex"] | True | True |
| W2 | 2026 | Arjun B. Savel | Precise Determination of the Metallicity and C/O of WASP-39~b From a Single JWST Instrument Mode with Phase-Resolved Cr… | ["arxiv"] | True | True |
| W3 | 2026 | William Alexander Aldred | WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budget and Detection Significance | ["openalex"] | True | True |
| W4 | 2025 | Sushuang Ma | A new look into the atmospheric composition of WASP-39 b | ["arxiv", "openalex"] | True | True |
| W5 | 2025 | Tonmoy Deka | A Next-Generation Exoplanet Atmospheric Retrieval Framework for Transmission Spectroscopy (NEXOTRANS): Comparative Char… | ["arxiv"] | True | True |

**Interpretation.** For 'WASP-39 b', arXiv returned 10 (ok), OpenAlex 10 (ok) and Crossref 10 (ok) records; after deduplication there are 25 unique works, of which 13 mention the object in the title, 13 in the abstract/summary and 15 in either. Prior literature on this object was retrieved.

**Caveats & limitations.**

- Metadata search only: arXiv titles/abstracts, OpenAlex title/abstract/full-text index (only title and reconstructed abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text or tables are not detected.
- The per-source result list is capped (max_results), so counts are 'returned', not total matches in each index; arXiv/OpenAlex report many more total matches.
- Crossref query.bibliographic is fuzzy and can return works that do not mention the object at all; those are kept in the table with matched flags 'no' and are not counted as prior work.
- Alias matching is lexical (spacing, Greek/LaTeX letter and parentheses variants); other catalogue designations of the same object are not matched automatically.
- A source that returned zero results is recorded in the negative-evidence registry; a source that failed or was rate-limited is recorded as a caveat, not as a negative.

**Evidence & links.**

- [EV-LIT-0001](https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0002](https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0003](https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 3. Catalogue prior check for WASP-39 b: NASA Exoplanet Archive (pscomppars)

*Step key:* `catalogue_prior_WASP-39_b` · *UTC:* 2026-12-21T19:03:19Z

**Why (for astronomers).** For a planet, the first question is whether it is already a confirmed planet in the NASA Exoplanet Archive. The pscomppars table is the composite catalogue of confirmed exoplanets; a matching row gives the host star, position, period, radius, transit depth and discovery facility, and establishes prior identification independently of the literature search.

**How.** One TAP/ADQL query to pscomppars selecting pl_name, hostname, ra, dec, pl_orbper, pl_rade, pl_trandep, disc_facility, discoverymethod where lower(pl_name) like '%wasp-39 b%' or lower(hostname) like '%wasp-39%'. Zero rows are recorded in the negative-evidence registry.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **object:** WASP-39 b
- **ADQL:** select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod from pscomppars where lower(pl_name) like '%wasp-39 b%' or lower(hostname) like '%wasp-39%'

**Result.**

- **exoplanet_archive:**
  - **queried:** True
  - **status:** ok
  - **n_rows:** 1
  - **exact_name_match:** True
  - **matches:**
    - {"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.0552941, "pl_rade": 14.336311, "pl_trandep": 2.34348052, "disc_facility": "SuperWASP", "discoverymethod": "Transit"}
  - **evidence:** EV-LIT-0004
  - **negative_id:** n/a
  - **link:** https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b
  - **adql:** select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod from pscomppars where lower(pl_name) like '%wasp-39 b%' or lower(hostname) like '%wasp-39%'
  - **error:** n/a

**Interpretation.** For 'WASP-39 b': NASA Exoplanet Archive pscomppars returns 1 row(s) (exact name match: yes); first row: WASP-39 b around WASP-39, P = 4.055294 d, Rp = 14.3363 R_earth, depth = 2.34348 %, discovered by SuperWASP (Transit).

**Caveats & limitations.**

- pscomppars holds confirmed planets only; unconfirmed candidates (TOI/KOI tables) are not queried.
- The substring match on pl_name/hostname can return other planets in the same system or similarly named objects; the returned names are listed verbatim and an exact-name flag is recorded.
- Archive parameters are literature composites and change as new analyses are published.

**Evidence & links.**

- [EV-LIT-0004](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25wasp-39+b%25%27+or+lower%28hostname%29+like+%27%25wasp-39%25%27&format=json)
## 4. Build the grounded digest and references for WASP-39 b

*Step key:* `grounded_digest_WASP-39_b` · *UTC:* 2026-12-21T19:03:19Z

**Why (for astronomers).** A prior-work summary is only useful if every claim in it can be checked. The grounding rule is 'no citation, no claim': the digest is generated deterministically from retrieved fields only, and every sentence carries either a [W#] marker that resolves in the references list to a title with DOI/arXiv link and source API, or an explicit source status (including 'No prior work retrieved from <source>' sentences for zero results). No free-form statements about the object are added.

**How.** pipeline.build_digest writes fixed sentence templates from the retrieved counts, titles, years and first authors; snippets are the first sentence of the retrieved abstract/summary that contains the object name or an alias (else the first sentence), capped at 300 characters, or the title plus 'abstract not available from this source'. pipeline.build_references maps W# to authors, year, title, venue, DOI/arXiv URL and the APIs that returned the work.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **object:** WASP-39 b
- **n_works:** 25
- **negative_ids:** {}

**Result.**

- **digest:** Retrieved 25 unique works for the query 'WASP-39 b' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 10, OpenAlex: 10, Crossref: 10). Unique works by contributing source: arXiv 10, OpenAlex 10, Crossref 10 (a work may be indexed by several sources) [W1]–[W25]. Of these, 15 mention 'WASP-39 b' or an alias in the title or abstract (13 in the title, 13 in the abstract/summary): [W1], [W2], [W3], [W4], [W5], [W6], [W7], [W8], [W10], [W11], [W12], [W13], [W14], [W17], [W18]. Works mentioning the object name or an alias in the title (13): [W1] 'Data and posterior samples for LightCurve-aware Atmospheric Retrieval (LiCAR) I: JWST NIR…'; [W2] 'Precise Determination of the Metallicity and C/O of WASP-39~b From a Single JWST Instrume…'; [W3] 'WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budg…'; [W4] 'A new look into the atmospheric composition of WASP-39 b'; [W5] 'A Next-Generation Exoplanet Atmospheric Retrieval Framework for Transmission Spectroscopy…'; [W6] 'Asymmetry and Dynamical Constraints in 2-Limbs Retrieval of WASP-39 b Inferring from JWST…'; [W8] 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'; [W10] 'Exoplanet Transit Spectroscopy with JWST NIRSpec: Diagnostics and Homogeneous Case Study…'; and 5 more [W12], [W13], [W14], [W17], [W18]. Works mentioning the object only in the abstract/summary (2): [W7] 'Inclusion of sulfur chemistry in a validated C/H/O/N chemical network: identification of…'; [W11] 'HST SHEL: Enabling Comparative Exoplanetology with HST/STIS'. Earliest dated work among those mentioning the object: 2016, Gracjan Maciejewski et al., 'New transit observations for HAT-P-30 b, HAT-P-37 b, TrES-5 b, WASP-28 b, WASP-36 b, and…' [W17]. Most recent dated work among those mentioning the object: 2026, William Alexander Aldred, 'WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budg…' [W3]. Retrieved works that do not mention 'WASP-39 b' or an alias in the title or abstract (possible name-ambiguity hits; not counted as prior work on the object): [W9] 'Characterising the Hot Jupiters WASP-127\,b, WASP-79\,b and WASP-62\,b with HST'; [W15] 'Wasp Allegory'; [W16] 'WASP (Write a Scientific Paper): Writing an academic research proposal'; [W19] 'WASP and WAVE Team Up at the Leading Edge'; [W20] 'WASP-South transiting exoplanets: WASP-130b, WASP-131b, WASP-132b, WASP-139b, WASP-140b,…'; [W21] 'The Wasp'; [W22] 'Seven transiting hot Jupiters from WASP-South, Euler and TRAPPIST: WASP-47b, WASP-55b, WA…'; [W23] 'Do You Believe a “Swimming Wasp” ?'; and 2 more [W24], [W25].
- **references:**
  - [W1] Divyansh Srivastava, et al. (2026). Data and posterior samples for LightCurve-aware Atmospheric Retrieval (LiCAR) I: JWST NIRSpec observations of WASP-39 b. Zenodo (CERN European Organization for Nuclear Research). DOI: https://doi.org/10.5281/zenodo.25384308. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W2] Arjun B. Savel, et al. (2026). Precise Determination of the Metallicity and C/O of WASP-39~b From a Single JWST Instrument Mode with Phase-Resolved Cross-Correlation Retrievals. arXiv: https://arxiv.org/abs/2607.18409. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W3] William Alexander Aldred (2026). WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budget and Detection Significance. Zenodo (CERN European Organization for Nuclear Research). DOI: https://doi.org/10.5281/zenodo.24268397. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W4] Sushuang Ma, et al. (2025). A new look into the atmospheric composition of WASP-39 b. ApJ 1002 208 (2026). DOI: https://doi.org/10.3847/1538-4357/ae5620. arXiv: https://arxiv.org/abs/2504.07823. Retrieved via arXiv API (https://export.arxiv.org/api/query) and OpenAlex API (https://api.openalex.org/works).
  - [W5] Tonmoy Deka, et al. (2025). A Next-Generation Exoplanet Atmospheric Retrieval Framework for Transmission Spectroscopy (NEXOTRANS): Comparative Characterization for WASP-39 b Using JWST NIRISS, NIRSpec PRISM, and MIRI Observations. arXiv: https://arxiv.org/abs/2504.18815. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W6] Zixin Chen, et al. (2025). Asymmetry and Dynamical Constraints in 2-Limbs Retrieval of WASP-39 b Inferring from JWST Data. The Astronomical Journal. DOI: https://doi.org/10.3847/1538-3881/adc803. arXiv: https://arxiv.org/abs/2504.00419. Retrieved via arXiv API (https://export.arxiv.org/api/query) and OpenAlex API (https://api.openalex.org/works).
  - [W7] R. Veillet, et al. (2025). Inclusion of sulfur chemistry in a validated C/H/O/N chemical network: identification of key C/S coupling pathways. A&A 706, A260 (2026). DOI: https://doi.org/10.1051/0004-6361/202555595. arXiv: https://arxiv.org/abs/2505.12152. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W8] Aarynn L. Carter, et al. (2024). A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b. Nature Astronomy. DOI: https://doi.org/10.1038/s41550-024-02292-x. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W9] Nour Skaf (2024). Characterising the Hot Jupiters WASP-127\,b, WASP-79\,b and WASP-62\,b with HST. DOI: https://doi.org/10.5194/epsc2020-834. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W10] Subhajit Sarkar, et al. (2024). Exoplanet Transit Spectroscopy with JWST NIRSpec: Diagnostics and Homogeneous Case Study of WASP-39 b. Monthly Notices of the Royal Astronomical Society. DOI: https://doi.org/10.1093/mnras/stae1230. arXiv: https://arxiv.org/abs/2405.06737. Retrieved via arXiv API (https://export.arxiv.org/api/query) and OpenAlex API (https://api.openalex.org/works).
  - [W11] Natalie H. Allen, et al. (2024). HST SHEL: Enabling Comparative Exoplanetology with HST/STIS. arXiv: https://arxiv.org/abs/2405.20361. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W12] Néstor Espinoza, et al. (2024). Inhomogeneous terminators on the exoplanet WASP-39 b. Nature. DOI: https://doi.org/10.1038/s41586-024-07768-4. arXiv: https://arxiv.org/abs/2407.10294. Retrieved via arXiv API (https://export.arxiv.org/api/query) and OpenAlex API (https://api.openalex.org/works).
  - [W13] Amy J. Louca, et al. (2023). Metallicity and Spectral Evolution of WASP-39 b: The Limited Role of Hydrodynamic Escape. arXiv: https://arxiv.org/abs/2309.09605. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W14] Prajwal Niraula, et al. (2023). Origin and extent of the opacity challenge for atmospheric retrievals of WASP-39 b. The Astrophysical Journal Letters. DOI: https://doi.org/10.3847/2041-8213/acd6f8. arXiv: https://arxiv.org/abs/2303.03383. Retrieved via arXiv API (https://export.arxiv.org/api/query) and OpenAlex API (https://api.openalex.org/works).
  - [W15] Doug Ramspeck (2019). Wasp Allegory. Pleiades: Literature in Context. DOI: https://doi.org/10.1353/plc.2019.0043. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W16] Nikolai Attard (2018). WASP (Write a Scientific Paper): Writing an academic research proposal. Early Human Development. DOI: https://doi.org/10.1016/j.earlhumdev.2018.04.011. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W17] Gracjan Maciejewski, et al. (2016). New transit observations for HAT-P-30 b, HAT-P-37 b, TrES-5 b, WASP-28 b, WASP-36 b, and WASP-39 b. Conicet. DOI: https://doi.org/10.48550/arxiv.1603.03268. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W18] Gracjan Maciejewski, et al. (2016). On the orbital period of the exoplanet WASP-39 b. Leiden Repository (Leiden University). URL: https://openalex.org/W3015528605. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W19] Nicolas Molinie, et al. (2016). WASP and WAVE Team Up at the Leading Edge. Developmental Cell. DOI: https://doi.org/10.1016/j.devcel.2016.10.008. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W20] C. Hellier, et al. (2016). WASP-South transiting exoplanets: WASP-130b, WASP-131b, WASP-132b, WASP-139b, WASP-140b, WASP-141b and WASP-142b. Monthly Notices of the Royal Astronomical Society. DOI: https://doi.org/10.1093/mnras/stw3005. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W21] Morgan Lloyd Malcolm (2015). The Wasp. The Wasp. DOI: https://doi.org/10.5040/9781350209954.00000003. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W22] Coel Hellier, et al. (2012). Seven transiting hot Jupiters from WASP-South, Euler and TRAPPIST: WASP-47b, WASP-55b, WASP-61b, WASP-62b, WASP-63b, WASP-66b and WASP-67b. Monthly Notices of the Royal Astronomical Society. DOI: https://doi.org/10.1111/j.1365-2966.2012.21780.x. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W23] Yoshihiro Hirashima, et al. (1999). Do You Believe a “Swimming Wasp” ? ESAKIA. DOI: https://doi.org/10.5109/2630. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W24] Judith L. Bronstein (1987). Maintenance of Species-Specificity in a Neotropical Fig: Pollinator Wasp Mutualism. Oikos. DOI: https://doi.org/10.2307/3565686. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W25] Author not listed (1941). Wasp Nests 300 Years Old Found in Indian Skulls. The Science News-Letter. DOI: https://doi.org/10.2307/3917833. Retrieved via Crossref API (https://api.crossref.org/works).

**Interpretation.** The digest for 'WASP-39 b' is built from 25 unique retrieved works and 0 zero-result source(s); every sentence is either a [W#] citation or a source status.

**Caveats & limitations.**

- The digest restates metadata only; it does not judge whether a retrieved paper is about the same physical object beyond the name/alias match flag.
- Titles, years and author names are reproduced as returned by the source (LaTeX or accents may appear).
- Zero results and rate limits describe what was retrieved at run time from these APIs, not the state of the literature.

**Evidence & links.**

- [EV-LIT-0001](https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0002](https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0003](https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 5. Search arXiv, OpenAlex and Crossref for prior work on pi Men c

*Step key:* `literature_search_pi_Men_c` · *UTC:* 2026-12-21T19:03:24Z

**Why (for astronomers).** This is the core prior-work check: has this object already been studied or even discovered? arXiv covers preprints (titles and abstracts), OpenAlex covers journal and preprint metadata with reconstructed abstracts, and Crossref covers DOI-registered works. Because the three overlap and each returns some noise, the raw responses are kept as evidence, records are deduplicated by DOI / arXiv id / normalised title, and every work is flagged for whether it actually mentions the object name or an alias in its title or abstract.

**How.** arXiv: `all:"pi Men c"` (max_results=10, sortBy=relevance), plus the broader fallback `all:"pi Men"` when the exact phrase returns fewer than 3 entries; calls are spaced by 3 s. OpenAlex: `search=<name>` with per-page cap, HTTP 429 retried after 5 s and 15 s. Crossref: `query.bibliographic=<name>` with rows cap, at most one retry on HTTP 429. Records are merged when they share a normalised DOI, arXiv identifier or normalised title (>= 12 characters); works are sorted by year descending then title and numbered W1..Wn.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **object:** pi Men c
- **aliases:**
  - pi Men c
  - π Men c
- **max_results:** 10

**Result.**

- **sources_status:**
  - **arxiv:** ok
  - **openalex:** ok
  - **crossref:** ok
- **counts:**
  - **arxiv:** 7
  - **openalex:** 10
  - **crossref:** 10
  - **unique_works:** 27
  - **matched_title:** 6
  - **matched_abstract:** 9
  - **matched_any:** 11
  - **abstract_available:** 13
- **negative_ids:** []
- **top_works:**
| id | year | first_author | title | sources | matched_title | matched_abstract |
| --- | --- | --- | --- | --- | --- | --- |
| W1 | 2026 | Harrison Nicholls | Beyond the mass-radius plane: Integrated radiative-convective and interior structure simulations of the exoplanet conti… | ["arxiv"] | False | True |
| W2 | 2026 | Jake Turner | Pi Men c: TESS data | ["openalex"] | True | False |
| W3 | 2025 | A. A. Avtaeva | Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$ Men c | ["openalex"] | True | True |
| W4 | 2024 | Carlos Eduardo de Castro | FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI | ["crossref"] | False | False |
| W5 | 2023 | n/a | 8 Military men touting their merits | ["crossref"] | False | False |

**Interpretation.** For 'pi Men c', arXiv returned 7 (ok), OpenAlex 10 (ok) and Crossref 10 (ok) records; after deduplication there are 27 unique works, of which 6 mention the object in the title, 9 in the abstract/summary and 11 in either. Prior literature on this object was retrieved.

**Caveats & limitations.**

- Metadata search only: arXiv titles/abstracts, OpenAlex title/abstract/full-text index (only title and reconstructed abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text or tables are not detected.
- The per-source result list is capped (max_results), so counts are 'returned', not total matches in each index; arXiv/OpenAlex report many more total matches.
- Crossref query.bibliographic is fuzzy and can return works that do not mention the object at all; those are kept in the table with matched flags 'no' and are not counted as prior work.
- Alias matching is lexical (spacing, Greek/LaTeX letter and parentheses variants); other catalogue designations of the same object are not matched automatically.
- A source that returned zero results is recorded in the negative-evidence registry; a source that failed or was rate-limited is recorded as a caveat, not as a negative.

**Evidence & links.**

- [EV-LIT-0005](https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0006](https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0007](https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 6. Catalogue prior check for pi Men c: NASA Exoplanet Archive (pscomppars)

*Step key:* `catalogue_prior_pi_Men_c` · *UTC:* 2026-12-21T19:03:30Z

**Why (for astronomers).** For a planet, the first question is whether it is already a confirmed planet in the NASA Exoplanet Archive. The pscomppars table is the composite catalogue of confirmed exoplanets; a matching row gives the host star, position, period, radius, transit depth and discovery facility, and establishes prior identification independently of the literature search.

**How.** One TAP/ADQL query to pscomppars selecting pl_name, hostname, ra, dec, pl_orbper, pl_rade, pl_trandep, disc_facility, discoverymethod where lower(pl_name) like '%pi men c%' or lower(hostname) like '%pi men%'. Zero rows are recorded in the negative-evidence registry.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **object:** pi Men c
- **ADQL:** select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod from pscomppars where lower(pl_name) like '%pi men c%' or lower(hostname) like '%pi men%'

**Result.**

- **exoplanet_archive:**
  - **queried:** True
  - **status:** ok
  - **n_rows:** 1
  - **exact_name_match:** True
  - **matches:**
    - {"pl_name": "pi Men c", "hostname": "HD 39091", "ra": 84.2992798, "dec": -80.4646041, "pl_orbper": 6.267823, "pl_rade": 2.10728837, "pl_trandep": 0.026759, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)", "discoverymethod": "Transit"}
  - **evidence:** EV-LIT-0008
  - **negative_id:** n/a
  - **link:** https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c
  - **adql:** select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod from pscomppars where lower(pl_name) like '%pi men c%' or lower(hostname) like '%pi men%'
  - **error:** n/a

**Interpretation.** For 'pi Men c': NASA Exoplanet Archive pscomppars returns 1 row(s) (exact name match: yes); first row: pi Men c around HD 39091, P = 6.267823 d, Rp = 2.10729 R_earth, depth = 0.026759 %, discovered by Transiting Exoplanet Survey Satellite (TESS) (Transit).

**Caveats & limitations.**

- pscomppars holds confirmed planets only; unconfirmed candidates (TOI/KOI tables) are not queried.
- The substring match on pl_name/hostname can return other planets in the same system or similarly named objects; the returned names are listed verbatim and an exact-name flag is recorded.
- Archive parameters are literature composites and change as new analyses are published.

**Evidence & links.**

- [EV-LIT-0008](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25pi+men+c%25%27+or+lower%28hostname%29+like+%27%25pi+men%25%27&format=json)
## 7. Build the grounded digest and references for pi Men c

*Step key:* `grounded_digest_pi_Men_c` · *UTC:* 2026-12-21T19:03:30Z

**Why (for astronomers).** A prior-work summary is only useful if every claim in it can be checked. The grounding rule is 'no citation, no claim': the digest is generated deterministically from retrieved fields only, and every sentence carries either a [W#] marker that resolves in the references list to a title with DOI/arXiv link and source API, or an explicit source status (including 'No prior work retrieved from <source>' sentences for zero results). No free-form statements about the object are added.

**How.** pipeline.build_digest writes fixed sentence templates from the retrieved counts, titles, years and first authors; snippets are the first sentence of the retrieved abstract/summary that contains the object name or an alias (else the first sentence), capped at 300 characters, or the title plus 'abstract not available from this source'. pipeline.build_references maps W# to authors, year, title, venue, DOI/arXiv URL and the APIs that returned the work.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **object:** pi Men c
- **n_works:** 27
- **negative_ids:** {}

**Result.**

- **digest:** Retrieved 27 unique works for the query 'pi Men c' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 7, OpenAlex: 10, Crossref: 10). Unique works by contributing source: arXiv 7, OpenAlex 10, Crossref 10 (a work may be indexed by several sources) [W1]–[W27]. Of these, 11 mention 'pi Men c' or an alias in the title or abstract (6 in the title, 9 in the abstract/summary): [W1], [W2], [W3], [W6], [W7], [W8], [W9], [W11], [W12], [W13], [W14]. Works mentioning the object name or an alias in the title (6): [W2] 'Pi Men c: TESS data'; [W3] 'Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$…'; [W7] 'A 20-Second Cadence View of Solar-Type Stars and Their Planets with TESS: Asteroseismolog…'; [W9] 'On the thermal atmospheric escape of π Men c'; [W12] 'Is pi Men c's atmosphere hydrogen-dominated? Insights from a non-detecton of Hy Ly-alpha…'; [W13] 'Pi Men c: The first confirmed water world?'. Works mentioning the object only in the abstract/summary (5): [W1] 'Beyond the mass-radius plane: Integrated radiative-convective and interior structure simu…'; [W6] 'A Radial Velocity Study of the Planetary System of Pi Mensae: Improved Planet Parameters…'; [W8] 'Caught in the Act: Core-powered Mass-loss Predictions for Observing Atmospheric Escape'; [W11] 'Stellar wind effects on the atmospheres of close-in giants: a possible reduction in escap…'; [W14] 'TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae'. Earliest dated work among those mentioning the object: 2018, D. Gandolfi et al., 'TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae' [W14]. Most recent dated work among those mentioning the object: 2026, Jake Turner, 'Pi Men c: TESS data' [W2]. Retrieved works that do not mention 'pi Men c' or an alias in the title or abstract (possible name-ambiguity hits; not counted as prior work on the object): [W4] 'FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI'; [W5] '8 Military men touting their merits'; [W10] 'Perilesional Biopsies Increase Detection of Significant Prostate Cancer in Men with PI-RA…'; [W15] 'Older men&rsquo;s satisfaction (or dissatisfaction) with health care delivery in St Cathe…'; [W16] '"We Cannot Shoo These Men to Another Place": The On to Ottawa Trek in Toronto and Ottawa'; [W17] 'Hepatitis C Infection Is Associated with Lower Lipids and High-Sensitivity C-Reactive Pro…'; [W18] 'Periodontal Status in Men With Hypergonadotropic Hypogonadism: Effects of Testosterone De…'; [W19] 'The protease inhibitor PI*S allele and COPD: a meta-analysis'; and 8 more [W20], [W21], [W22], [W23], [W24], [W25], [W26], [W27].
- **references:**
  - [W1] Harrison Nicholls, et al. (2026). Beyond the mass-radius plane: Integrated radiative-convective and interior structure simulations of the exoplanet continuum. Mon Not R Astron Soc (2026). DOI: https://doi.org/10.1093/mnras/stag1489. arXiv: https://arxiv.org/abs/2604.15891. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W2] Jake Turner (2026). Pi Men c: TESS data. Barbara A. Mikulski Archive for Space Telescopes. DOI: https://doi.org/10.17909/wsmt-mv18. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W3] A. A. Avtaeva, et al. (2025). Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$ Men c. Astrophysical Bulletin. DOI: https://doi.org/10.1134/s1990341324600674. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W4] Carlos Eduardo de Castro (2024). FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI. Cadernos Cajuína. DOI: https://doi.org/10.52641/cadcajv7i1.258. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W5] Author not listed (2023). 8 Military men touting their merits. Chinese Autobiographical Writing. DOI: https://doi.org/10.1515/9780295751245-012. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W6] Artie P. Hatzes, et al. (2022). A Radial Velocity Study of the Planetary System of Pi Mensae: Improved Planet Parameters for PI Mensae c and a Third Planet on a 125-d Orbit. DOI: https://doi.org/10.3847/1538-3881/ac5dcb. arXiv: https://arxiv.org/abs/2203.01018. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W7] Daniel Huber, et al. (2021). A 20-Second Cadence View of Solar-Type Stars and Their Planets with TESS: Asteroseismology of Solar Analogs and a Re-characterization of pi Men c. DOI: https://doi.org/10.3847/1538-3881/ac3000. arXiv: https://arxiv.org/abs/2108.09109. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W8] Akash Gupta, et al. (2021). Caught in the Act: Core-powered Mass-loss Predictions for Observing Atmospheric Escape. DOI: https://doi.org/10.1093/mnras/stab1128. arXiv: https://arxiv.org/abs/2103.08785. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W9] Eugenia S. Kalinicheva, et al. (2021). On the thermal atmospheric escape of π Men c. Социально-гуманитарные исследования: векторы развития науки и образования. DOI: https://doi.org/10.15826/b978-5-7996-3229-8.28. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W10] John Lahoud, et al. (2021). Perilesional Biopsies Increase Detection of Significant Prostate Cancer in Men with PI-RADS 4/5 Lesions: Validation of the PI-RADS Steering Committee Recommendation. European Urology. DOI: https://doi.org/10.1016/j.eururo.2021.01.039. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W11] A. A. Vidotto, et al. (2020). Stellar wind effects on the atmospheres of close-in giants: a possible reduction in escape instead of increased erosion. DOI: https://doi.org/10.1093/mnras/staa852. arXiv: https://arxiv.org/abs/2003.10272. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W12] Antonio García Muñoz, et al. (2019). Is pi Men c's atmosphere hydrogen-dominated? Insights from a non-detecton of Hy Ly-alpha absorption. DOI: https://doi.org/10.3847/2041-8213/ab61ff. arXiv: https://arxiv.org/abs/1912.06913. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W13] A. García Muñoz, et al. (2019). Pi Men c: The first confirmed water world? HST Proposal. URL: https://openalex.org/W3128385181. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W14] D. Gandolfi, et al. (2018). TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae. A&A 619, L10 (2018). DOI: https://doi.org/10.1051/0004-6361/201834289. arXiv: https://arxiv.org/abs/1809.07573. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W15] Paul Bourne (2010). Older men&rsquo;s satisfaction (or dissatisfaction) with health care delivery in St Catherine, Jamaica. Patient Intelligence. DOI: https://doi.org/10.2147/pi.s11384. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W16] Steven R Hewitt (2008). "We Cannot Shoo These Men to Another Place": The On to Ottawa Trek in Toronto and Ottawa. Past Imperfect. DOI: https://doi.org/10.21971/p7z301. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W17] Michelle Floris-Moore, et al. (2007). Hepatitis C Infection Is Associated with Lower Lipids and High-Sensitivity C-Reactive Protein in HIV-Infected Men. AIDS Patient Care and STDs. DOI: https://doi.org/10.1089/apc.2006.0150. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W18] Özlem Daltaban, et al. (2006). Periodontal Status in Men With Hypergonadotropic Hypogonadism: Effects of Testosterone Deficiency. Journal of Periodontology. DOI: https://doi.org/10.1902/jop.2006.050286. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W19] Morten Dahl, et al. (2005). The protease inhibitor PI*S allele and COPD: a meta-analysis. European Respiratory Journal. DOI: https://doi.org/10.1183/09031936.05.00135704. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W20] P. Wilson, et al. (2003). Ecology of social discrimination, mental health, & HIV risk among A/PI gay men. PsycEXTRA Dataset. DOI: https://doi.org/10.1037/e628672012-305. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W21] Yves Cadroy, et al. (2001). Role of 4 platelet membrane glycoprotein polymorphisms on experimental arterial thrombus formation in men. Blood. DOI: https://doi.org/10.1182/blood.v98.10.3159. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W22] Steven E. Kahn, et al. (1995). Proinsulin as a Marker for the Development of NIDDM in Japanese-American Men. Diabetes. DOI: https://doi.org/10.2337/diab.44.2.173. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W23] F. Xavier Pi‐Sunyer (1993). Androgens and Body Fat Distribution in Men. Obesity Research. DOI: https://doi.org/10.1002/j.1550-8528.1993.tb00625.x. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W24] Susanne Pi�t (1987). What motivates stunt men? Motivation and Emotion. DOI: https://doi.org/10.1007/bf00992344. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W25] John David Barrow (1984). Pi in the sky. Nature. DOI: https://doi.org/10.1038/312212b0. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W26] B. Esposito, et al. (1981). Measurement on $$\pi ^ + \pi ^ - \pi ^0 \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^0 \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^ + \pi ^ - $$ production cross-sections in e+e− annihilation at (1.45÷1.80) GeV c.m. Energyproduction cross-sections in e+e− annihilation at (1.45÷1.80) GeV c.m. Energy. Lettere Al Nuovo Cimento Series 2. DOI: https://doi.org/10.1007/bf02776174. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W27] E. Malamud, et al. (1969). Analysis of $\pi^- \pi^+$ Scattering in $\pi^+$p $\to$ $\pi^- \pi^+ \pi^+p$ Interactions. DOI: https://doi.org/10.2172/1155236. Retrieved via Crossref API (https://api.crossref.org/works).

**Interpretation.** The digest for 'pi Men c' is built from 27 unique retrieved works and 0 zero-result source(s); every sentence is either a [W#] citation or a source status.

**Caveats & limitations.**

- The digest restates metadata only; it does not judge whether a retrieved paper is about the same physical object beyond the name/alias match flag.
- Titles, years and author names are reproduced as returned by the source (LaTeX or accents may appear).
- Zero results and rate limits describe what was retrieved at run time from these APIs, not the state of the literature.

**Evidence & links.**

- [EV-LIT-0005](https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0006](https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0007](https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 8. Search arXiv, OpenAlex and Crossref for prior work on (433) Eros

*Step key:* `literature_search_433_Eros` · *UTC:* 2026-12-21T19:03:35Z

**Why (for astronomers).** This is the core prior-work check: has this object already been studied or even discovered? arXiv covers preprints (titles and abstracts), OpenAlex covers journal and preprint metadata with reconstructed abstracts, and Crossref covers DOI-registered works. Because the three overlap and each returns some noise, the raw responses are kept as evidence, records are deduplicated by DOI / arXiv id / normalised title, and every work is flagged for whether it actually mentions the object name or an alias in its title or abstract.

**How.** arXiv: `all:"(433) Eros"` (max_results=10, sortBy=relevance), plus the broader fallback `all:"433 Eros"` when the exact phrase returns fewer than 3 entries; calls are spaced by 3 s. OpenAlex: `search=<name>` with per-page cap, HTTP 429 retried after 5 s and 15 s. Crossref: `query.bibliographic=<name>` with rows cap, at most one retry on HTTP 429. Records are merged when they share a normalised DOI, arXiv identifier or normalised title (>= 12 characters); works are sorted by year descending then title and numbered W1..Wn.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **object:** (433) Eros
- **aliases:**
  - (433) Eros
  - 433 Eros
  - Eros
- **max_results:** 10

**Result.**

- **sources_status:**
  - **arxiv:** ok
  - **openalex:** ok
  - **crossref:** ok
- **counts:**
  - **arxiv:** 10
  - **openalex:** 10
  - **crossref:** 10
  - **unique_works:** 25
  - **matched_title:** 22
  - **matched_abstract:** 15
  - **matched_any:** 25
  - **abstract_available:** 15
- **negative_ids:** []
- **top_works:**
| id | year | first_author | title | sources | matched_title | matched_abstract |
| --- | --- | --- | --- | --- | --- | --- |
| W1 | 2025 | J. L. Rizos | An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Objects | ["arxiv"] | False | True |
| W2 | 2024 | Antonio Rizza | Gradient based reachability analysis for goal-oriented guidance. Application to Eros proximity operations | ["arxiv"] | True | True |
| W3 | 2023 | David Korda | (433) Eros and (25143) Itokawa surface properties from reflectance spectra | ["arxiv"] | True | True |
| W4 | 2023 | n/a | Asteroid (433) Eros | ["crossref"] | True | False |
| W5 | 2019 | P. Bartczak | Shaping Asteroids with Genetic Evolution (SAGE) | ["arxiv"] | False | True |

**Interpretation.** For '(433) Eros', arXiv returned 10 (ok), OpenAlex 10 (ok) and Crossref 10 (ok) records; after deduplication there are 25 unique works, of which 22 mention the object in the title, 15 in the abstract/summary and 25 in either. Prior literature on this object was retrieved.

**Caveats & limitations.**

- Metadata search only: arXiv titles/abstracts, OpenAlex title/abstract/full-text index (only title and reconstructed abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text or tables are not detected.
- The per-source result list is capped (max_results), so counts are 'returned', not total matches in each index; arXiv/OpenAlex report many more total matches.
- Crossref query.bibliographic is fuzzy and can return works that do not mention the object at all; those are kept in the table with matched flags 'no' and are not counted as prior work.
- Alias matching is lexical (spacing, Greek/LaTeX letter and parentheses variants); other catalogue designations of the same object are not matched automatically.
- A source that returned zero results is recorded in the negative-evidence registry; a source that failed or was rate-limited is recorded as a caveat, not as a negative.

**Evidence & links.**

- [EV-LIT-0009](https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0010](https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0011](https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 9. Catalogue prior check for (433) Eros: JPL SBDB and Minor Planet Center

*Step key:* `catalogue_prior_433_Eros` · *UTC:* 2026-12-21T19:03:50Z

**Why (for astronomers).** Literature is not the only record of prior identification. For a Solar System object the authoritative prior check is whether the designation is a known asteroid in the JPL Small-Body Database and whether the Minor Planet Center already holds astrometric observations of it. A numbered object with a long observation arc is unambiguously known.

**How.** JPL SBDB lookup for designation '433' (sstr=433, phys-par=1, ca-data=1) and MPC get-obs for the same designation (output_format=OBS80). Only the OBS80 line count, date span and number of observatory codes are reported; the full observation lines are never printed. NASA Exoplanet Archive is not queried for an asteroid designation.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **object:** (433) Eros
- **designation:** 433

**Result.**

- **jpl_sbdb:**
  - **queried:** True
  - **designation:** 433
  - **status:** ok
  - **link:** https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433
  - **object:**
    - **designation:** 433
    - **fullname:** 433 Eros (A898 PA)
    - **shortname:** 433 Eros
    - **orbit_class:** Amor
    - **orbit_class_code:** AMO
    - **neo:** True
    - **pha:** False
    - **spkid:** 20000433
    - **orbit_id:** 659
    - **H:** 10.40
    - **H_units:** n/a
    - **H_sigma:** n/a
    - **diameter:** 16.84
    - **diameter_units:** km
    - **diameter_sigma:** 0.06
  - **evidence:** EV-LIT-0012
  - **error:** n/a
- **mpc:**
  - **queried:** True
  - **designation:** 433
  - **status:** ok
  - **link:** https://www.minorplanetcenter.net/db_search/show_object?object_id=433
  - **negative_id:** n/a
  - **summary:**
    - **n_observations:** 21303
    - **n_dated:** 21303
    - **n_unparsed_dates:** 0
    - **earliest_date:** 1893-10-29
    - **latest_date:** 2026-09-19
    - **n_observatory_codes:** 375
  - **evidence:** EV-LIT-0013
  - **error:** n/a

**Interpretation.** For '(433) Eros' (designation 433): SBDB status ok: 433 Eros (A898 PA) (Amor), H = 10.40, diameter = 16.84 km; MPC status ok: 21303 OBS80 observation line(s) from 1893-10-29 to 2026-09-19 (375 observatory code(s)).

**Caveats & limitations.**

- Catalogue entries confirm prior identification of the object, not what has been published about it (that is the literature step).
- SBDB physical parameters (H, diameter) are compiled from the literature and may be model-dependent; MPC observation counts include heterogeneous stations and do not measure orbit quality.
- A missing SBDB or MPC record is recorded as an error/non-detection with its raw response, never silently ignored.

**Evidence & links.**

- [EV-LIT-0012](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1)
- [EV-LIT-0013](https://data.minorplanetcenter.net/api/get-obs)
## 10. Build the grounded digest and references for (433) Eros

*Step key:* `grounded_digest_433_Eros` · *UTC:* 2026-12-21T19:03:50Z

**Why (for astronomers).** A prior-work summary is only useful if every claim in it can be checked. The grounding rule is 'no citation, no claim': the digest is generated deterministically from retrieved fields only, and every sentence carries either a [W#] marker that resolves in the references list to a title with DOI/arXiv link and source API, or an explicit source status (including 'No prior work retrieved from <source>' sentences for zero results). No free-form statements about the object are added.

**How.** pipeline.build_digest writes fixed sentence templates from the retrieved counts, titles, years and first authors; snippets are the first sentence of the retrieved abstract/summary that contains the object name or an alias (else the first sentence), capped at 300 characters, or the title plus 'abstract not available from this source'. pipeline.build_references maps W# to authors, year, title, venue, DOI/arXiv URL and the APIs that returned the work.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **object:** (433) Eros
- **n_works:** 25
- **negative_ids:** {}

**Result.**

- **digest:** Retrieved 25 unique works for the query '(433) Eros' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 10, OpenAlex: 10, Crossref: 10). Unique works by contributing source: arXiv 10, OpenAlex 10, Crossref 5 (a work may be indexed by several sources) [W1]–[W25]. Of these, 25 mention '(433) Eros' or an alias in the title or abstract (22 in the title, 15 in the abstract/summary): [W1], [W2], [W3], [W4], [W5], [W6], [W7], [W8], [W9], [W10], [W11], [W12], [W13], [W14], [W15], [W16], [W17], [W18], [W19], [W20], [W21], [W22], [W23], [W24], [W25]. Works mentioning the object name or an alias in the title (22): [W2] 'Gradient based reachability analysis for goal-oriented guidance. Application to Eros prox…'; [W3] '(433) Eros and (25143) Itokawa surface properties from reflectance spectra'; [W4] 'Asteroid (433) Eros'; [W6] 'The (Non-)Magnetization of 433 Eros: Possible Mechanisms for the Lack of Magnetism as Mea…'; [W7] 'Evidence for OH or H2O on the surface of 433 Eros and 1036 Ganymed'; [W8] 'Capillary Action in a Crack on the Surface of Asteroids with an Application to 433 Eros'; [W9] 'The Surface Roughness of (433) Eros as Measured by Thermal-Infrared Beaming'; [W10] 'Boulders and ponds on the Asteroid 433 Eros'; and 14 more [W12], [W13], [W14], [W15], [W16], [W17], [W18], [W19], [W20], [W21], [W22], [W23], [W24], [W25]. Works mentioning the object only in the abstract/summary (3): [W1] 'An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Obj…'; [W5] 'Shaping Asteroids with Genetic Evolution (SAGE)'; [W11] 'The effect of the dust size distribution on asteroid polarization'. Earliest dated work among those mentioning the object: 1899, Henry Norris Russell, 'Elements of (433) Eros' [W24]. Most recent dated work among those mentioning the object: 2025, J. L. Rizos et al., 'An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Obj…' [W1].
- **references:**
  - [W1] J. L. Rizos, et al. (2025). An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Objects. A&A 703, A178 (2025). DOI: https://doi.org/10.1051/0004-6361/202556525. arXiv: https://arxiv.org/abs/2510.03192. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W2] Antonio Rizza, et al. (2024). Gradient based reachability analysis for goal-oriented guidance. Application to Eros proximity operations. arXiv: https://arxiv.org/abs/2408.15271. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W3] David Korda, et al. (2023). (433) Eros and (25143) Itokawa surface properties from reflectance spectra. A&A 675, A50 (2023). DOI: https://doi.org/10.1051/0004-6361/202346290. arXiv: https://arxiv.org/abs/2305.05700. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W4] Author not listed (2023). Asteroid (433) Eros. Encyclopedia of Astrobiology. DOI: https://doi.org/10.1007/978-3-662-65093-6_300108. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W5] P. Bartczak, et al. (2019). Shaping Asteroids with Genetic Evolution (SAGE). Monthly Notices of the Royal Astronomical Society, 02/2018, Volume 473, Issue 4, p.5050-5065. DOI: https://doi.org/10.1093/mnras/stx2535. arXiv: https://arxiv.org/abs/1904.08940. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W6] Niraj K. Inamdar (2018). The (Non-)Magnetization of 433 Eros: Possible Mechanisms for the Lack of Magnetism as Measured by NEAR. arXiv: https://arxiv.org/abs/1809.02915. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W7] Andrew S. Rivkin, et al. (2017). Evidence for OH or H2O on the surface of 433 Eros and 1036 Ganymed. DOI: https://doi.org/10.1016/j.icarus.2017.04.006. arXiv: https://arxiv.org/abs/1704.04776. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W8] Yu Jiang, et al. (2016). Capillary Action in a Crack on the Surface of Asteroids with an Application to 433 Eros. DOI: https://doi.org/10.1016/j.newast.2016.03.001. arXiv: https://arxiv.org/abs/1604.04017. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W9] Ben Rozitis (2016). The Surface Roughness of (433) Eros as Measured by Thermal-Infrared Beaming. DOI: https://doi.org/10.1093/mnras/stw2400. arXiv: https://arxiv.org/abs/1609.06909. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W10] Andrew J. Dombard, et al. (2010). Boulders and ponds on the Asteroid 433 Eros. Icarus. DOI: https://doi.org/10.1016/j.icarus.2010.07.006. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W11] Joseph Masiero, et al. (2009). The effect of the dust size distribution on asteroid polarization. DOI: https://doi.org/10.1088/0004-6256/138/6/1557. arXiv: https://arxiv.org/abs/0909.3827. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W12] Author not listed (2003). (433) Eros. Dictionary of Minor Planet Names. DOI: https://doi.org/10.1007/978-3-540-29925-7_434. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W13] Deborah L. Domingue, et al. (2002). Disk-Integrated Photometry of 433 Eros. Icarus. DOI: https://doi.org/10.1006/icar.2001.6764. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W14] Andrew F. Cheng, et al. (2002). Ponded deposits on asteroid 433 Eros. Meteoritics and Planetary Science. DOI: https://doi.org/10.1111/j.1945-5100.2002.tb00880.x. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W15] Mark Southwick Robinson, et al. (2002). The geology of 433 Eros. Meteoritics and Planetary Science. DOI: https://doi.org/10.1111/j.1945-5100.2002.tb01157.x. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W16] Timothy J. McCoy, et al. (2001). The composition of 433 Eros: A mineralogical—chemical synthesis. Meteoritics and Planetary Science. DOI: https://doi.org/10.1111/j.1945-5100.2001.tb01855.x. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W17] Joseph F. Veverka, et al. (2001). The landing of the NEAR-Shoemaker spacecraft on asteroid 433 Eros. Nature. DOI: https://doi.org/10.1038/35096507. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W18] Daniel J. Scheeres, et al. (2000). Evaluation of the Dynamic Environment of an Asteroid: Applications to 433 Eros. Journal of Guidance Control and Dynamics. DOI: https://doi.org/10.2514/2.4552. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W19] Maria T. Zuber, et al. (2000). The Shape of 433 Eros from the NEAR-Shoemaker Laser Rangefinder. Science. DOI: https://doi.org/10.1126/science.289.5487.2097. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W20] W. F. Bottke, et al. (1998). 1620 Geographos and 433 Eros: Shaped by Planetary Tides? DOI: https://doi.org/10.1086/300811. arXiv: https://arxiv.org/abs/astro-ph/9812235. Retrieved via arXiv API (https://export.arxiv.org/api/query).
  - [W21] L. A. Lebofsky, et al. (1979). Thermal properties of 433 Eros. Icarus. DOI: https://doi.org/10.1016/0019-1035(79)90074-5. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W22] J. Lawrence Dunlap (1976). Lightcurves and the axis of rotation of 433 Eros. Icarus. DOI: https://doi.org/10.1016/0019-1035(76)90087-7. Retrieved via OpenAlex API (https://api.openalex.org/works).
  - [W23] E. E. Barnard (1900). Observations of (433) Eros. The Astronomical Journal. DOI: https://doi.org/10.1086/103232. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W24] Henry Norris Russell (1899). Elements of (433) Eros. The Astronomical Journal. DOI: https://doi.org/10.1086/103163. Retrieved via Crossref API (https://api.crossref.org/works).
  - [W25] Henry Norris Russell (1899). Ephemeris of (433) Eros. The Astronomical Journal. DOI: https://doi.org/10.1086/103094. Retrieved via Crossref API (https://api.crossref.org/works).

**Interpretation.** The digest for '(433) Eros' is built from 25 unique retrieved works and 0 zero-result source(s); every sentence is either a [W#] citation or a source status.

**Caveats & limitations.**

- The digest restates metadata only; it does not judge whether a retrieved paper is about the same physical object beyond the name/alias match flag.
- Titles, years and author names are reproduced as returned by the source (LaTeX or accents may appear).
- Zero results and rate limits describe what was retrieved at run time from these APIs, not the state of the literature.

**Evidence & links.**

- [EV-LIT-0009](https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0010](https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0011](https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 11. Negative control: search the non-existent name 'AstroScout-99999 b'

*Step key:* `negative_control` · *UTC:* 2026-12-21T19:03:58Z

**Why (for astronomers).** A not-found path is only trustworthy if it has been shown to return 'not found' for an object that certainly does not exist. Searching a fabricated name through the same arXiv, OpenAlex and Crossref queries checks that zero-result responses are recognised, recorded as negative evidence, and reported with explicit 'No prior work retrieved from <source>' sentences - while fuzzy sources such as Crossref are still filtered by the match flags.

**How.** The control name 'AstroScout-99999 b' is run through the identical literature search procedure (arXiv exact phrase query plus broader fallback when fewer than 3 entries, OpenAlex search, Crossref query.bibliographic, same max_results). Every source returning zero results produces a NegativeStore record tagged 'negative-control'; a source that returns items none of which mention the control string is reported as unmatched, not as prior work.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **control_name:** AstroScout-99999 b
- **max_results:** 10

**Result.**

- **sources_status:**
  - **arxiv:** empty
  - **openalex:** empty
  - **crossref:** ok
- **counts:**
  - **arxiv:** 0
  - **openalex:** 0
  - **crossref:** 10
  - **unique_works:** 10
  - **matched_title:** 0
  - **matched_abstract:** 0
  - **matched_any:** 0
  - **abstract_available:** 0
- **negative_ids:**
  - NEG-LIT-0001
  - NEG-LIT-0002
- **prior_work_found:** False
- **digest:** Retrieved 10 unique works for the query 'AstroScout-99999 b' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 0 [0 results], OpenAlex: 0 [0 results], Crossref: 10). Unique works by contributing source: arXiv 0, OpenAlex 0, Crossref 10 (a work may be indexed by several sources) [W1]–[W10]. None of the 10 retrieved works mentions 'AstroScout-99999 b' or an alias in the title or abstract [W1], [W2], [W3], [W4], [W5], [W6], [W7], [W8], [W9], [W10]; these records are possible name-ambiguity hits from the metadata search and are not counted as prior work on the object. No prior work retrieved from arXiv for 'AstroScout-99999 b' (0 results returned by the metadata query; recorded as negative evidence NEG-LIT-0001). No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (0 results returned by the metadata query; recorded as negative evidence NEG-LIT-0002). arXiv query record (status: empty): 'all:"AstroScout-99999 b"' (exact) returned 0; 'all:"AstroScout-99999"' (fallback) returned 0.

**Interpretation.** For the non-existent control 'AstroScout-99999 b', arXiv returned 0 (empty), OpenAlex 0 (empty) and Crossref 10 (ok) records; 0 of the 10 unique works mention the control string. No prior work was found for the control, validating the not-found path.

**Caveats & limitations.**

- Zero results for a fabricated name validate the not-found path of these metadata queries; they do not measure the completeness of the sources for real objects.
- Crossref's fuzzy bibliographic search returns items even for a non-existent string; those items fail the name/alias match flag and are excluded from prior work, but they show why unflagged retrieval counts must not be read as prior work.
- The control is not a catalogue check (no NASA Exoplanet Archive, SBDB or MPC query is made for it).

**Evidence & links.**

- [EV-LIT-0014](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0015](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0016](https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0017](https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
## 12. Save the negative-evidence registry

*Step key:* `negative_evidence_registry` · *UTC:* 2026-12-21T19:03:58Z

**Why (for astronomers).** Astronomers record what they detect far more often than what they did not detect and how hard they looked. Every zero-result search here (arXiv/OpenAlex/Crossref for the control or for a real object, and NASA Exoplanet Archive pscomppars when no planet row matches) is stored with its exact query URL, the raw empty response, its SHA-256 and a completeness note stating what the non-detection does and does not imply.

**How.** NegativeStore.add is called only when a source returned zero results without an error (HTTP 429 or other errors are recorded as evidence caveats instead). nstore.save() writes negatives.json, negatives.jsonl and negatives.md plus byte-exact raw copies in negatives_raw/; the registry markdown is embedded in the report.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **negative_records:** 2

**Result.**

- **count:** 2
- **by_source:**
  - **arxiv:** 1
  - **openalex:** 1
- **records:**
  - ["NEG-LIT-0001", "arXiv (metadata search)", "arxiv", "No prior work retrieved from arXiv for 'AstroScout-99999 b' (negative control)", 200, "c63627f0b9ea", "negative-control"]
  - ["NEG-LIT-0002", "OpenAlex (works search)", "openalex", "No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (negative control)", 200, "4b070f62d41c", "negative-control"]

**Interpretation.** 2 non-detection(s) recorded: 1 from arxiv, 1 from openalex.

**Caveats & limitations.**

- A negative record documents a specific query at run time; it is not proof that no prior work exists.
- Rate-limited or failed queries are never recorded as negative evidence.
## 13. Export the prior-work tables (CSV/JSON) and the summary chart

*Step key:* `write_artifacts` · *UTC:* 2026-12-21T19:03:59Z

**Why (for astronomers).** The prior-work rows are the data behind every digest sentence: one row per unique work with its W# id, year, first author, title, venue, identifiers, contributing sources, match flags and the verbatim snippet. A flat CSV and JSON export let an astronomer re-check or filter the table without parsing the report.

**How.** pipeline.rows_to_csv writes artifacts/prior_works.csv (one row per work for all objects plus the control, with role/object columns); artifacts/prior_works.json stores the same rows with the digest and references per object; artifacts/literature_prior.png is a grouped bar chart of returned, unique and title-matched counts.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **rows:** 87

**Result.**

- **prior_works_csv:** artifacts/prior_works.csv
- **prior_works_json:** artifacts/prior_works.json
- **chart:** artifacts/literature_prior.png
- **n_rows:** 87

**Interpretation.** Exported 87 prior-work row(s) across 3 object(s) and the control.

**Caveats & limitations.**

- Snippets are capped at 300 characters; the complete abstract is in the raw evidence response.
- The chart is a visual summary only; the table and results.json are authoritative.
## 14. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T19:03:59Z

**Why (for astronomers).** The report must let an astronomer audit every statement of prior work without trusting the pipeline: the grounded digest cites [W#] works, the references give DOI/arXiv links and source APIs, the catalogue tables cite their evidence, the negative-evidence registry is embedded, and the full evidence register (exact query URLs, retrieval times, raw files and SHA-256 hashes) is appended.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/literature_prior.md; results.json holds the per-object statuses, counts, works, digest, references, catalogue matches, control results and negative ids; nstore.markdown() is embedded as the negative-evidence registry section.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **negatives:** negatives.md
- **prior_works_csv:** artifacts/prior_works.csv

**Result.**

- **verdict:** literature_prior_check_completed
- **objects:** 3
- **negatives:** 2
- **evidence_items:** 17

**Interpretation.** The report covers 3 object(s), the negative control 'AstroScout-99999 b', 17 evidence items and 2 negative-evidence record(s).

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.
- Digest and interpretation text is generated from retrieved values; if the sources change, re-run rather than editing the report.

**Evidence & links.**

- [EV-LIT-0001](https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0002](https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0003](https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
- [EV-LIT-0004](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25wasp-39+b%25%27+or+lower%28hostname%29+like+%27%25wasp-39%25%27&format=json)
- [EV-LIT-0005](https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0006](https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0007](https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
- [EV-LIT-0008](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25pi+men+c%25%27+or+lower%28hostname%29+like+%27%25pi+men%25%27&format=json)
- [EV-LIT-0009](https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0010](https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0011](https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
- [EV-LIT-0012](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1)
- [EV-LIT-0013](https://data.minorplanetcenter.net/api/get-obs)
- [EV-LIT-0014](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0015](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999%22&start=0&max_results=10&sortBy=relevance)
- [EV-LIT-0016](https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index)
- [EV-LIT-0017](https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T19:03:59Z · Steps: 14

### Summary

Literature-prior check completed for 3 object(s) and control 'AstroScout-99999 b': 77 unique works retrieved, 51 mentioning their object; 2 zero-result search(es) recorded as negative evidence; 17 evidence items.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **negatives:** `negatives.md`
- **prior works CSV:** `artifacts/prior_works.csv`
- **prior works JSON:** `artifacts/prior_works.json`
- **chart:** `artifacts/literature_prior.png`

### Suggested next steps

- Repeat with ADS full-text search (requires an ADS token) to cover papers that mention an object only in the body text.
- Add an OpenAlex API key to avoid the shared free daily budget and HTTP 429 responses.
- For new candidates, add positional cross-matching (Gaia/Legacy/Exoplanet Archive cone search) so that name ambiguity is resolved by sky position.
