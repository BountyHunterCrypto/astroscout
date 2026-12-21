# Literature-prior check — is this object already known? (grounded digest)

**Project:** `literature_prior` · **Run:** `runs/literature_prior/20261221T190315Z` · **Generated (UTC):** 2026-12-21T19:03:59Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

A literature-prior check was run for **WASP-39 b**, **pi Men c**, **(433) Eros** against arXiv, OpenAlex and Crossref (metadata search, max 10 results per source per object), with catalogue prior checks (NASA Exoplanet Archive `pscomppars` for planets; JPL SBDB and MPC for asteroids) and a negative control (`AstroScout-99999 b`). **WASP-39 b**: 25 unique works (arXiv 10, OpenAlex 10, Crossref 10), 15 mentioning the object; **pi Men c**: 27 unique works (arXiv 7, OpenAlex 10, Crossref 10), 11 mentioning the object; **(433) Eros**: 25 unique works (arXiv 10, OpenAlex 10, Crossref 10), 25 mentioning the object. Across the 3 object(s), 77 unique works were retrieved and 51 mention the object name or an alias in the title or abstract. The control returned 0 matching works, and 2 zero-result search(es) were recorded in the negative-evidence registry. Every statement in the per-object digests is a [W#] citation to a retrieved title/abstract snippet or an explicit source status. **Verdict: `literature_prior_check_completed`.**

## Findings at a glance

| Object | Kind | arXiv | OpenAlex | Crossref | Unique works | Title-matched | Abstract-matched | Catalogue prior | Negative records |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WASP-39 b | planet | 10 | 10 | 10 | 25 | 13 | 13 | NEA pscomppars: WASP-39 b around WASP-39 (exact: yes) | — |
| pi Men c | planet | 7 | 10 | 10 | 27 | 6 | 9 | NEA pscomppars: pi Men c around HD 39091 (exact: yes) | — |
| (433) Eros | asteroid | 10 | 10 | 10 | 25 | 22 | 15 | SBDB: 433 Eros (A898 PA); MPC: 21303 obs (1893-10-29 to 2026-09-19) | — |
| AstroScout-99999 b (control) | planet | 0 (empty) | 0 (empty) | 10 | 10 | 0 | 0 | not queried | NEG-LIT-0001, NEG-LIT-0002 |

## Methods: sources, queries, rate limits and the grounding rule

**What was searched.** Three literature APIs were queried per object (metadata search, not full-text search of PDFs):

- **arXiv API** (<https://export.arxiv.org/api/query>) with `search_query=all:"<name>"`, `start=0`, `max_results=<N>`, `sortBy=relevance`; when the exact phrase returned fewer than 3 entries a broader fallback phrase was also run (planet letter dropped, e.g. `WASP-39 b` -> `WASP-39`; asteroid parentheses dropped, e.g. `(433) Eros` -> `433 Eros`). Requests were spaced by 3 s. The Atom XML feed (titles, abstracts/summaries, authors, dates, DOI, journal_ref, primary_category, links) is stored raw.
- **OpenAlex works API** (<https://api.openalex.org/works>) with `search=<name>`, `per-page=<N>` and `select=id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index`. Abstracts are reconstructed from `abstract_inverted_index` when present. OpenAlex's shared free daily budget can return HTTP 429; the request was retried after 5 s and 15 s, and a persistent 429 is recorded as a caveat (not as zero results).
- **Crossref REST API** (<https://api.crossref.org/works>) with `query.bibliographic=<name>`, `rows=<N>`, `select=DOI,title,author,issued,container-title,type` and a polite User-Agent. Crossref's bibliographic query is a fuzzy search; at most one retry was made on HTTP 429, and a 429 is recorded as a caveat (never as negative evidence).

**Catalogue prior checks.** Planets: NASA Exoplanet Archive TAP `pscomppars` name/host substring query (<https://exoplanetarchive.ipac.caltech.edu/>). Asteroids: JPL SBDB lookup (<https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>) and MPC `get-obs` OBS80 observation summary (<https://www.minorplanetcenter.net/>); NEA is skipped for asteroids.

**Deduplication and match flags.** Records from the three sources are merged when they share a normalised DOI, an arXiv identifier or a normalised title (>= 12 characters; accents, punctuation and small number words such as 'two' vs '2' are folded); a merged work lists all contributing sources and prefers arXiv > OpenAlex > Crossref for shared fields. Each work is flagged `matched_title` / `matched_abstract` when the object name or an alias (spacing, Greek/LaTeX letter, parentheses variants) occurs in the retrieved title / abstract. Works are sorted by year descending then title and numbered `W1..Wn` per object.

**Grounding rule - no citation, no claim.** The digest is generated deterministically from retrieved fields only. Every sentence restates retrieved counts, titles, years, authors or identifiers and carries either a `[W#]` marker (resolved in the References list to a full citation with DOI/arXiv URL and the source API) or an explicit source status, including `No prior work retrieved from <source> ...` sentences for zero-result and rate-limited sources. Snippets are verbatim sentences from the retrieved abstract/summary: the first sentence containing the object name or an alias, else the first sentence, capped at 300 characters; when a source returned no abstract the snippet is the title plus `[abstract not available from this source]`.

**Negative evidence.** A source that returned zero results without an error produces a `NegativeStore` record with the exact query URL, raw empty response, SHA-256 and a completeness note; rate-limited or failed queries are recorded as evidence caveats instead.

**What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. [ref](https://www.ivoa.net/documents/DataLink/)

**General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. [ref](https://exoplanetarchive.ipac.caltech.edu/)

## Prior-work check — WASP-39 b (planet)

**Source status and queries**

| Source | Status | Returned (raw) | Attempts | Query | Evidence (raw response) |
| --- | --- | --- | --- | --- | --- |
| arXiv | ok | 10 | 1 | `all:"WASP-39 b"` (exact): 10 returned | [EV-LIT-0001](https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevance) |
| OpenAlex | ok | 10 | 1 | `search` = `WASP-39 b` | [EV-LIT-0002](https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index) |
| Crossref | ok | 10 | 1 | `query.bibliographic` = `WASP-39 b` | [EV-LIT-0003](https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype) |

**Catalogue prior**

**NASA Exoplanet Archive (`pscomppars`)** — name/host substring query returned 1 row(s) (exact name match: yes):

| pl_name | hostname | RA (deg) | Dec (deg) | P (d) | Rp (R_earth) | Depth (%) | Discovery facility | Method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WASP-39 b | WASP-39 | 217.3266 | -3.444499 | 4.055294 | 14.3363 | 2.34348 | SuperWASP | Transit |

Evidence: [EV-LIT-0004](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25wasp-39+b%25%27+or+lower%28hostname%29+like+%27%25wasp-39%25%27&format=json) · Archive link: <https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b>

**Prior-work table**

| ID | Year | First author | Title | Venue / arXiv | DOI / URL | Sources | In title? | In abstract? | Snippet (verbatim sentence from the retrieved abstract/summary, ≤ 300 chars; title only when no abstract was returned) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | 2026 | Divyansh Srivastava | Data and posterior samples for LightCurve-aware Atmospheric Retrieval (LiCAR) I: JWST NIRSpec observations of WASP-39 b | Zenodo (CERN European Organization for Nuclear Research) | [10.5281/zenodo.25384308](https://doi.org/10.5281/zenodo.25384308) | openalex | yes | yes | Srivastava, A. Niedzielski, Q. Changeat, "LightCurve-aware Atmospheric Retrieval (LiCAR) I. Test on JWST NIRSpec observations of WASP-39 b", to be submitted to MNRAS. |
| W2 | 2026 | Arjun B. Savel | Precise Determination of the Metallicity and C/O of WASP-39~b From a Single JWST Instrument Mode with Phase-Resolved Cross-Correlation Retrievals | arXiv:2607.18409 | [link](https://arxiv.org/abs/2607.18409) | arxiv | yes | yes | By applying this novel analysis technique to an archival single-mode transit of the hot Jupiter WASP-39~b obtained with NIRSpec/G395H, we detect and obtain bounded abundances for all of its major carbon- and oxygen-bearing molecules: H$_2$O ($Δ\ln(Z) = 67$), CO ($Δ\ln(Z) = 25$), CO$_2$ ($Δ\ln(Z) =… |
| W3 | 2026 | William Alexander Aldred | WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budget and Detection Significance | Zenodo (CERN European Organization for Nuclear Research) | [10.5281/zenodo.24268397](https://doi.org/10.5281/zenodo.24268397) | openalex | yes | yes | WASP-39 b, a 0.28 Jupiter-mass, 1.27 Jupiter-radius planet on a 4.06-day orbit, delivered the first clear carbon dioxide detection in an exoplanet atmosphere when JWST near-infrared spectroscopy recorded a prominent absorption peak near 4.3 micrometres during 2022 commissioning-era observations. |
| W4 | 2025 | Sushuang Ma | A new look into the atmospheric composition of WASP-39 b | ApJ 1002 208 (2026) · arXiv:2504.07823 | [10.3847/1538-4357/ae5620](https://doi.org/10.3847/1538-4357/ae5620) | arxiv, openalex | yes | yes | Being one of the first exoplanets observed by the James Webb Space Telescope, WASP-39 b has become an iconic target and many transit spectra recorded with different instruments (NIRISS, NIRCAM, NIRSpec G395H, NIRSpec PRISM and MIRI) are currently available, allowing in-depth studies of its… |
| W5 | 2025 | Tonmoy Deka | A Next-Generation Exoplanet Atmospheric Retrieval Framework for Transmission Spectroscopy (NEXOTRANS): Comparative Characterization for WASP-39 b Using JWST NIRISS, NIRSpec PRISM, and MIRI Observations | arXiv:2504.18815 | [link](https://arxiv.org/abs/2504.18815) | arxiv | yes | yes | We applied NEXOTRANS to JWST observations of the Saturn-mass exoplanet WASP-39 b, spanning wavelengths from 0.6 microns to 12.0 microns using NIRISS, NIRSpec PRISM, and MIRI. |
| W6 | 2025 | Zixin Chen | Asymmetry and Dynamical Constraints in 2-Limbs Retrieval of WASP-39 b Inferring from JWST Data | The Astronomical Journal · arXiv:2504.00419 | [10.3847/1538-3881/adc803](https://doi.org/10.3847/1538-3881/adc803) | arxiv, openalex | yes | yes | Our analysis of WASP-39 b using JWST observations and previous combined datasets (HST, VLT, and Spitzer) strongly favors 2D retrievals over traditional 1D approaches, confirming significant limb asymmetry in this hot Jupiter. |
| W7 | 2025 | R. Veillet | Inclusion of sulfur chemistry in a validated C/H/O/N chemical network: identification of key C/S coupling pathways | A&A 706, A260 (2026) · arXiv:2505.12152 | [10.1051/0004-6361/202555595](https://doi.org/10.1051/0004-6361/202555595) | arxiv | no | yes | The detection of SO2 in both WASP-39 b and WASP-107 b recently brought more attention to the modeling of photochemistry in exoplanets. |
| W8 | 2024 | Aarynn L. Carter | A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b | Nature Astronomy | [10.1038/s41550-024-02292-x](https://doi.org/10.1038/s41550-024-02292-x) | openalex | yes | yes | Here we present a combined analysis of JWST transmission spectroscopy across four different instrumental modes spanning 0.5–5.2 μm using Early Release Science observations of the Saturn-mass exoplanet WASP-39 b. |
| W9 | 2024 | Nour Skaf | Characterising the Hot Jupiters WASP-127\,b, WASP-79\,b and WASP-62\,b with HST | — | [10.5194/epsc2020-834](https://doi.org/10.5194/epsc2020-834) | crossref | no | no | Characterising the Hot Jupiters WASP-127\,b, WASP-79\,b and WASP-62\,b with HST [abstract not available from this source] |
| W10 | 2024 | Subhajit Sarkar | Exoplanet Transit Spectroscopy with JWST NIRSpec: Diagnostics and Homogeneous Case Study of WASP-39 b | Monthly Notices of the Royal Astronomical Society · arXiv:2405.06737 | [10.1093/mnras/stae1230](https://doi.org/10.1093/mnras/stae1230) | arxiv, openalex | yes | yes | We use observations of the hot Saturn WASP-39 b obtained as part of the JWST Transiting Exoplanets ERS program to assess the spectral quality and stability between the two instrument modes at different epochs. |
| W11 | 2024 | Natalie H. Allen | HST SHEL: Enabling Comparative Exoplanetology with HST/STIS | arXiv:2405.20361 | [link](https://arxiv.org/abs/2405.20361) | arxiv | no | yes | We apply our methodology to four notable hot Jupiters: WASP-39 b, WASP-121 b, WASP-69 b, and WASP-17 b, and use these examples to discuss nuances behind analysis with HST/STIS. |
| W12 | 2024 | Néstor Espinoza | Inhomogeneous terminators on the exoplanet WASP-39 b | Nature · arXiv:2407.10294 | [10.1038/s41586-024-07768-4](https://doi.org/10.1038/s41586-024-07768-4) | arxiv, openalex | yes | yes | Under the assumption of precise and accurate orbital parameters on WASP-39 b, here we report the detection of inhomogeneous terminators on the exoplanet WASP-39 b, which allows us to retrieve its morning and evening transmission spectra in the near-infrared ($2-5\ μ$m) using JWST. |
| W13 | 2023 | Amy J. Louca | Metallicity and Spectral Evolution of WASP-39 b: The Limited Role of Hydrodynamic Escape | arXiv:2309.09605 | [link](https://arxiv.org/abs/2309.09605) | arxiv | yes | yes | The recent observations on WASP-39 b by JWST have revealed hints of high metallicity within the atmosphere compared to its host star (Feinstein et al. 2022; Ahrer et al. 2023; Alderson et al. 2023; Rustamkulov et al. 2023; Tsai et al. 2023). |
| W14 | 2023 | Prajwal Niraula | Origin and extent of the opacity challenge for atmospheric retrievals of WASP-39 b | The Astrophysical Journal Letters · arXiv:2303.03383 | [10.3847/2041-8213/acd6f8](https://doi.org/10.3847/2041-8213/acd6f8) | arxiv, openalex | yes | yes | Here, we follow the same approach as N22 to explore the sensitivity of inferences on the atmospheric properties of WASP-39 b to the opacity models used. |
| W15 | 2019 | Doug Ramspeck | Wasp Allegory | Pleiades: Literature in Context | [10.1353/plc.2019.0043](https://doi.org/10.1353/plc.2019.0043) | crossref | no | no | Wasp Allegory [abstract not available from this source] |
| W16 | 2018 | Nikolai Attard | WASP (Write a Scientific Paper): Writing an academic research proposal | Early Human Development | [10.1016/j.earlhumdev.2018.04.011](https://doi.org/10.1016/j.earlhumdev.2018.04.011) | crossref | no | no | WASP (Write a Scientific Paper): Writing an academic research proposal [abstract not available from this source] |
| W17 | 2016 | Gracjan Maciejewski | New transit observations for HAT-P-30 b, HAT-P-37 b, TrES-5 b, WASP-28 b, WASP-36 b, and WASP-39 b | Conicet | [10.48550/arxiv.1603.03268](https://doi.org/10.48550/arxiv.1603.03268) | openalex | yes | no | We present new transit light curves for planets in six extrasolar planetary systems. |
| W18 | 2016 | Gracjan Maciejewski | On the orbital period of the exoplanet WASP-39 b | Leiden Repository (Leiden University) | [link](https://openalex.org/W3015528605) | openalex | yes | no | On the orbital period of the exoplanet WASP-39 b [abstract not available from this source] |
| W19 | 2016 | Nicolas Molinie | WASP and WAVE Team Up at the Leading Edge | Developmental Cell | [10.1016/j.devcel.2016.10.008](https://doi.org/10.1016/j.devcel.2016.10.008) | crossref | no | no | WASP and WAVE Team Up at the Leading Edge [abstract not available from this source] |
| W20 | 2016 | C. Hellier | WASP-South transiting exoplanets: WASP-130b, WASP-131b, WASP-132b, WASP-139b, WASP-140b, WASP-141b and WASP-142b | Monthly Notices of the Royal Astronomical Society | [10.1093/mnras/stw3005](https://doi.org/10.1093/mnras/stw3005) | crossref | no | no | WASP-South transiting exoplanets: WASP-130b, WASP-131b, WASP-132b, WASP-139b, WASP-140b, WASP-141b and WASP-142b [abstract not available from this source] |
| W21 | 2015 | Morgan Lloyd Malcolm | The Wasp | The Wasp | [10.5040/9781350209954.00000003](https://doi.org/10.5040/9781350209954.00000003) | crossref | no | no | The Wasp [abstract not available from this source] |
| W22 | 2012 | Coel Hellier | Seven transiting hot Jupiters from WASP-South, Euler and TRAPPIST: WASP-47b, WASP-55b, WASP-61b, WASP-62b, WASP-63b, WASP-66b and WASP-67b | Monthly Notices of the Royal Astronomical Society | [10.1111/j.1365-2966.2012.21780.x](https://doi.org/10.1111/j.1365-2966.2012.21780.x) | crossref | no | no | Seven transiting hot Jupiters from WASP-South, Euler and TRAPPIST: WASP-47b, WASP-55b, WASP-61b, WASP-62b, WASP-63b, WASP-66b and WASP-67b [abstract not available from this source] |
| W23 | 1999 | Yoshihiro Hirashima | Do You Believe a “Swimming Wasp” ? | ESAKIA | [10.5109/2630](https://doi.org/10.5109/2630) | crossref | no | no | Do You Believe a “Swimming Wasp” ? [abstract not available from this source] |
| W24 | 1987 | Judith L. Bronstein | Maintenance of Species-Specificity in a Neotropical Fig: Pollinator Wasp Mutualism | Oikos | [10.2307/3565686](https://doi.org/10.2307/3565686) | crossref | no | no | Maintenance of Species-Specificity in a Neotropical Fig: Pollinator Wasp Mutualism [abstract not available from this source] |
| W25 | 1941 | — | Wasp Nests 300 Years Old Found in Indian Skulls | The Science News-Letter | [10.2307/3917833](https://doi.org/10.2307/3917833) | crossref | no | no | Wasp Nests 300 Years Old Found in Indian Skulls [abstract not available from this source] |

**Grounded digest** (deterministic; every sentence is a [W#] citation or a source status)

Retrieved 25 unique works for the query 'WASP-39 b' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 10, OpenAlex: 10, Crossref: 10). Unique works by contributing source: arXiv 10, OpenAlex 10, Crossref 10 (a work may be indexed by several sources) [W1]–[W25]. Of these, 15 mention 'WASP-39 b' or an alias in the title or abstract (13 in the title, 13 in the abstract/summary): [W1], [W2], [W3], [W4], [W5], [W6], [W7], [W8], [W10], [W11], [W12], [W13], [W14], [W17], [W18]. Works mentioning the object name or an alias in the title (13): [W1] 'Data and posterior samples for LightCurve-aware Atmospheric Retrieval (LiCAR) I: JWST NIR…'; [W2] 'Precise Determination of the Metallicity and C/O of WASP-39~b From a Single JWST Instrume…'; [W3] 'WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budg…'; [W4] 'A new look into the atmospheric composition of WASP-39 b'; [W5] 'A Next-Generation Exoplanet Atmospheric Retrieval Framework for Transmission Spectroscopy…'; [W6] 'Asymmetry and Dynamical Constraints in 2-Limbs Retrieval of WASP-39 b Inferring from JWST…'; [W8] 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'; [W10] 'Exoplanet Transit Spectroscopy with JWST NIRSpec: Diagnostics and Homogeneous Case Study…'; and 5 more [W12], [W13], [W14], [W17], [W18]. Works mentioning the object only in the abstract/summary (2): [W7] 'Inclusion of sulfur chemistry in a validated C/H/O/N chemical network: identification of…'; [W11] 'HST SHEL: Enabling Comparative Exoplanetology with HST/STIS'. Earliest dated work among those mentioning the object: 2016, Gracjan Maciejewski et al., 'New transit observations for HAT-P-30 b, HAT-P-37 b, TrES-5 b, WASP-28 b, WASP-36 b, and…' [W17]. Most recent dated work among those mentioning the object: 2026, William Alexander Aldred, 'WASP-39 b: The 4.3 Micrometre Carbon Dioxide Feature in Scale Heights, Its Amplitude Budg…' [W3]. Retrieved works that do not mention 'WASP-39 b' or an alias in the title or abstract (possible name-ambiguity hits; not counted as prior work on the object): [W9] 'Characterising the Hot Jupiters WASP-127\,b, WASP-79\,b and WASP-62\,b with HST'; [W15] 'Wasp Allegory'; [W16] 'WASP (Write a Scientific Paper): Writing an academic research proposal'; [W19] 'WASP and WAVE Team Up at the Leading Edge'; [W20] 'WASP-South transiting exoplanets: WASP-130b, WASP-131b, WASP-132b, WASP-139b, WASP-140b,…'; [W21] 'The Wasp'; [W22] 'Seven transiting hot Jupiters from WASP-South, Euler and TRAPPIST: WASP-47b, WASP-55b, WA…'; [W23] 'Do You Believe a “Swimming Wasp” ?'; and 2 more [W24], [W25].

**References** (`W#` -> full citation with DOI/arXiv URL and the source API that returned it)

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

## Prior-work check — pi Men c (planet)

**Source status and queries**

| Source | Status | Returned (raw) | Attempts | Query | Evidence (raw response) |
| --- | --- | --- | --- | --- | --- |
| arXiv | ok | 7 | 1 | `all:"pi Men c"` (exact): 7 returned | [EV-LIT-0005](https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevance) |
| OpenAlex | ok | 10 | 1 | `search` = `pi Men c` | [EV-LIT-0006](https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index) |
| Crossref | ok | 10 | 1 | `query.bibliographic` = `pi Men c` | [EV-LIT-0007](https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype) |

**Catalogue prior**

**NASA Exoplanet Archive (`pscomppars`)** — name/host substring query returned 1 row(s) (exact name match: yes):

| pl_name | hostname | RA (deg) | Dec (deg) | P (d) | Rp (R_earth) | Depth (%) | Discovery facility | Method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pi Men c | HD 39091 | 84.29928 | -80.4646 | 6.267823 | 2.10729 | 0.026759 | Transiting Exoplanet Survey Satellite (TESS) | Transit |

Evidence: [EV-LIT-0008](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25pi+men+c%25%27+or+lower%28hostname%29+like+%27%25pi+men%25%27&format=json) · Archive link: <https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c>

**Prior-work table**

| ID | Year | First author | Title | Venue / arXiv | DOI / URL | Sources | In title? | In abstract? | Snippet (verbatim sentence from the retrieved abstract/summary, ≤ 300 chars; title only when no abstract was returned) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | 2026 | Harrison Nicholls | Beyond the mass-radius plane: Integrated radiative-convective and interior structure simulations of the exoplanet continuum | Mon Not R Astron Soc (2026) · arXiv:2604.15891 | [10.1093/mnras/stag1489](https://doi.org/10.1093/mnras/stag1489) | arxiv | no | yes | By applying this Bayesian approach to case-studies of pi Men c and TOI-421 b, we show that robust physical interpretations are achievable through whole-planet mass-radius retrievals. |
| W2 | 2026 | Jake Turner | Pi Men c: TESS data | Barbara A. Mikulski Archive for Space Telescopes | [10.17909/wsmt-mv18](https://doi.org/10.17909/wsmt-mv18) | openalex | yes | no | Pi Men c: TESS data [abstract not available from this source] |
| W3 | 2025 | A. A. Avtaeva | Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$ Men c | Astrophysical Bulletin | [10.1134/s1990341324600674](https://doi.org/10.1134/s1990341324600674) | openalex | yes | yes | Observations by the Hubble Space Telescope (HST) carried out in the spectral H Ly $$\alpha$$ line for the exoplanet $$\pi$$ Men c did not reveal any absorption in the blue and red wings of the line. |
| W4 | 2024 | Carlos Eduardo de Castro | FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI | Cadernos Cajuína | [10.52641/cadcajv7i1.258](https://doi.org/10.52641/cadcajv7i1.258) | crossref | no | no | FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI [abstract not available from this source] |
| W5 | 2023 | — | 8 Military men touting their merits | Chinese Autobiographical Writing | [10.1515/9780295751245-012](https://doi.org/10.1515/9780295751245-012) | crossref | no | no | 8 Military men touting their merits [abstract not available from this source] |
| W6 | 2022 | Artie P. Hatzes | A Radial Velocity Study of the Planetary System of Pi Mensae: Improved Planet Parameters for PI Mensae c and a Third Planet on a 125-d Orbit | arXiv:2203.01018 | [10.3847/1538-3881/ac5dcb](https://doi.org/10.3847/1538-3881/ac5dcb) | arxiv | no | yes | We constrain the stellar RV semi-amplitude due to the transiting planet, Pi Men c, as K_c = 1.21 +/- 0.12 m/s resulting in a planet mass of M_c = 3.63 +/- 0.38 M_Earth. |
| W7 | 2021 | Daniel Huber | A 20-Second Cadence View of Solar-Type Stars and Their Planets with TESS: Asteroseismology of Solar Analogs and a Re-characterization of pi Men c | arXiv:2108.09109 | [10.3847/1538-3881/ac3000](https://doi.org/10.3847/1538-3881/ac3000) | arxiv | yes | yes | Second, we combine 20-second data and published radial velocities to re-characterize pi Men c, which is now the closest transiting exoplanet for which detailed asteroseismology of the host star is possible. |
| W8 | 2021 | Akash Gupta | Caught in the Act: Core-powered Mass-loss Predictions for Observing Atmospheric Escape | arXiv:2103.08785 | [10.1093/mnras/stab1128](https://doi.org/10.1093/mnras/stab1128) | arxiv | no | yes | Our models predict that the following planets could be losing their atmospheres today at a rate $\gtrsim 10^7$ g/s at 50\% confidence level: pi Men c, Kepler-60 d, Kepler-60 b, HD 86226 c, EPIC 249893012 b, Kepler-107 c, HD 219134 b, Kepler-80 e, Kepler-138 d and GJ 9827 d. |
| W9 | 2021 | Eugenia S. Kalinicheva | On the thermal atmospheric escape of π Men c | Социально-гуманитарные исследования: векторы развития науки и образования | [10.15826/b978-5-7996-3229-8.28](https://doi.org/10.15826/b978-5-7996-3229-8.28) | openalex | yes | yes | In this work we present the results of the modeling of exoplanet pi Men c upper atmosphere, produced using the previously developed one-dimensional self-consistent aeronomic model. |
| W10 | 2021 | John Lahoud | Perilesional Biopsies Increase Detection of Significant Prostate Cancer in Men with PI-RADS 4/5 Lesions: Validation of the PI-RADS Steering Committee Recommendation | European Urology | [10.1016/j.eururo.2021.01.039](https://doi.org/10.1016/j.eururo.2021.01.039) | crossref | no | no | Perilesional Biopsies Increase Detection of Significant Prostate Cancer in Men with PI-RADS 4/5 Lesions: Validation of the PI-RADS Steering Committee Recommendation [abstract not available from this source] |
| W11 | 2020 | A. A. Vidotto | Stellar wind effects on the atmospheres of close-in giants: a possible reduction in escape instead of increased erosion | arXiv:2003.10272 | [10.1093/mnras/staa852](https://doi.org/10.1093/mnras/staa852) | arxiv | no | yes | We investigate confinement of some known exoplanets and find that the atmosphere of several of them, including pi Men c, should be confined by the winds of their host stars, thus potentially preventing escape in highly irradiated planets. |
| W12 | 2019 | Antonio García Muñoz | Is pi Men c's atmosphere hydrogen-dominated? Insights from a non-detecton of Hy Ly-alpha absorption | arXiv:1912.06913 | [10.3847/2041-8213/ab61ff](https://doi.org/10.3847/2041-8213/ab61ff) | arxiv | yes | yes | pi Men c represents a unique target for the atmospheric and compositional characterization of such planets because it is strongly irradiated and its bulk density is consistent with abundant H2O. |
| W13 | 2019 | A. García Muñoz | Pi Men c: The first confirmed water world? | HST Proposal | [link](https://openalex.org/W3128385181) | openalex | yes | no | Pi Men c: The first confirmed water world? [abstract not available from this source] |
| W14 | 2018 | D. Gandolfi | TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae | A&A 619, L10 (2018) · arXiv:1809.07573 | [10.1051/0004-6361/201834289](https://doi.org/10.1051/0004-6361/201834289) | arxiv | no | yes | We report on the confirmation and mass determination of Pi Men c, the first transiting planet discovered by NASA's TESS space mission. |
| W15 | 2010 | Paul Bourne | Older men&rsquo;s satisfaction (or dissatisfaction) with health care delivery in St Catherine, Jamaica | Patient Intelligence | [10.2147/pi.s11384](https://doi.org/10.2147/pi.s11384) | crossref | no | no | Older men&rsquo;s satisfaction (or dissatisfaction) with health care delivery in St Catherine, Jamaica [abstract not available from this source] |
| W16 | 2008 | Steven R Hewitt | "We Cannot Shoo These Men to Another Place": The On to Ottawa Trek in Toronto and Ottawa | Past Imperfect | [10.21971/p7z301](https://doi.org/10.21971/p7z301) | crossref | no | no | "We Cannot Shoo These Men to Another Place": The On to Ottawa Trek in Toronto and Ottawa [abstract not available from this source] |
| W17 | 2007 | Michelle Floris-Moore | Hepatitis C Infection Is Associated with Lower Lipids and High-Sensitivity C-Reactive Protein in HIV-Infected Men | AIDS Patient Care and STDs | [10.1089/apc.2006.0150](https://doi.org/10.1089/apc.2006.0150) | openalex | no | no | Increased cardiovascular risk has been linked to HIV infection and combination antiretroviral therapy, but the impact of hepatitis C virus (HCV) status on indices of cardiovascular risk has not been routinely assessed in the HIV-infected population. |
| W18 | 2006 | Özlem Daltaban | Periodontal Status in Men With Hypergonadotropic Hypogonadism: Effects of Testosterone Deficiency | Journal of Periodontology | [10.1902/jop.2006.050286](https://doi.org/10.1902/jop.2006.050286) | openalex | no | no | BACKGROUND: The purpose of this clinical study was to evaluate the possible influence of testosterone hormone on common clinical measurements of periodontal disease in men with hypergonadotropic hypogonadism. |
| W19 | 2005 | Morten Dahl | The protease inhibitor PI*S allele and COPD: a meta-analysis | European Respiratory Journal | [10.1183/09031936.05.00135704](https://doi.org/10.1183/09031936.05.00135704) | openalex | no | no | In many countries, the protease inhibitor (SERPINA1) PI*S allele is more common than PI*Z, the allele responsible for most cases of chronic obstructive pulmonary disease (COPD) due to severe alpha 1-antitrypsin deficiency. |
| W20 | 2003 | P. Wilson | Ecology of social discrimination, mental health, & HIV risk among A/PI gay men | PsycEXTRA Dataset | [10.1037/e628672012-305](https://doi.org/10.1037/e628672012-305) | crossref | no | no | Ecology of social discrimination, mental health, & HIV risk among A/PI gay men [abstract not available from this source] |
| W21 | 2001 | Yves Cadroy | Role of 4 platelet membrane glycoprotein polymorphisms on experimental arterial thrombus formation in men | Blood | [10.1182/blood.v98.10.3159](https://doi.org/10.1182/blood.v98.10.3159) | openalex | no | no | Role of 4 platelet membrane glycoprotein polymorphisms on experimental arterial thrombus formation in men [abstract not available from this source] |
| W22 | 1995 | Steven E. Kahn | Proinsulin as a Marker for the Development of NIDDM in Japanese-American Men | Diabetes | [10.2337/diab.44.2.173](https://doi.org/10.2337/diab.44.2.173) | openalex | no | no | Disproportionate hyperproinsulinemia is one manifestation of the B-cell dysfunction observed in non-insulin-dependent diabetes mellitus (NIDDM), but it is unclear when this abnormality develops and whether it predicts the development of NIDDM. |
| W23 | 1993 | F. Xavier Pi‐Sunyer | Androgens and Body Fat Distribution in Men | Obesity Research | [10.1002/j.1550-8528.1993.tb00625.x](https://doi.org/10.1002/j.1550-8528.1993.tb00625.x) | crossref | no | no | Androgens and Body Fat Distribution in Men [abstract not available from this source] |
| W24 | 1987 | Susanne Pi�t | What motivates stunt men? | Motivation and Emotion | [10.1007/bf00992344](https://doi.org/10.1007/bf00992344) | crossref | no | no | What motivates stunt men? [abstract not available from this source] |
| W25 | 1984 | John David Barrow | Pi in the sky | Nature | [10.1038/312212b0](https://doi.org/10.1038/312212b0) | openalex | no | no | Pi in the sky [abstract not available from this source] |
| W26 | 1981 | B. Esposito | Measurement on $$\pi ^ + \pi ^ - \pi ^0 \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^0 \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^ + \pi ^ - $$ production cross-sections in e+e− annihilation at (1.45÷1.80) GeV c.m. Energyproduction cross-sections in e+e− annihilation at (1.45÷1.80) GeV c.m. Energy | Lettere Al Nuovo Cimento Series 2 | [10.1007/bf02776174](https://doi.org/10.1007/bf02776174) | crossref | no | no | Measurement on $$\pi ^ + \pi ^ - \pi ^0 \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^0 \pi ^0 $$ , $$\pi ^ + \pi ^ - \pi ^ + \pi ^ - \pi ^ + \pi ^ - $$ production cross-sections in e+e− annihilation at… [abstract not available from this source] |
| W27 | 1969 | E. Malamud | Analysis of $\pi^- \pi^+$ Scattering in $\pi^+$p $\to$ $\pi^- \pi^+ \pi^+p$ Interactions | — | [10.2172/1155236](https://doi.org/10.2172/1155236) | crossref | no | no | Analysis of $\pi^- \pi^+$ Scattering in $\pi^+$p $\to$ $\pi^- \pi^+ \pi^+p$ Interactions [abstract not available from this source] |

**Grounded digest** (deterministic; every sentence is a [W#] citation or a source status)

Retrieved 27 unique works for the query 'pi Men c' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 7, OpenAlex: 10, Crossref: 10). Unique works by contributing source: arXiv 7, OpenAlex 10, Crossref 10 (a work may be indexed by several sources) [W1]–[W27]. Of these, 11 mention 'pi Men c' or an alias in the title or abstract (6 in the title, 9 in the abstract/summary): [W1], [W2], [W3], [W6], [W7], [W8], [W9], [W11], [W12], [W13], [W14]. Works mentioning the object name or an alias in the title (6): [W2] 'Pi Men c: TESS data'; [W3] 'Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$…'; [W7] 'A 20-Second Cadence View of Solar-Type Stars and Their Planets with TESS: Asteroseismolog…'; [W9] 'On the thermal atmospheric escape of π Men c'; [W12] 'Is pi Men c's atmosphere hydrogen-dominated? Insights from a non-detecton of Hy Ly-alpha…'; [W13] 'Pi Men c: The first confirmed water world?'. Works mentioning the object only in the abstract/summary (5): [W1] 'Beyond the mass-radius plane: Integrated radiative-convective and interior structure simu…'; [W6] 'A Radial Velocity Study of the Planetary System of Pi Mensae: Improved Planet Parameters…'; [W8] 'Caught in the Act: Core-powered Mass-loss Predictions for Observing Atmospheric Escape'; [W11] 'Stellar wind effects on the atmospheres of close-in giants: a possible reduction in escap…'; [W14] 'TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae'. Earliest dated work among those mentioning the object: 2018, D. Gandolfi et al., 'TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae' [W14]. Most recent dated work among those mentioning the object: 2026, Jake Turner, 'Pi Men c: TESS data' [W2]. Retrieved works that do not mention 'pi Men c' or an alias in the title or abstract (possible name-ambiguity hits; not counted as prior work on the object): [W4] 'FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI'; [W5] '8 Military men touting their merits'; [W10] 'Perilesional Biopsies Increase Detection of Significant Prostate Cancer in Men with PI-RA…'; [W15] 'Older men&rsquo;s satisfaction (or dissatisfaction) with health care delivery in St Cathe…'; [W16] '"We Cannot Shoo These Men to Another Place": The On to Ottawa Trek in Toronto and Ottawa'; [W17] 'Hepatitis C Infection Is Associated with Lower Lipids and High-Sensitivity C-Reactive Pro…'; [W18] 'Periodontal Status in Men With Hypergonadotropic Hypogonadism: Effects of Testosterone De…'; [W19] 'The protease inhibitor PI*S allele and COPD: a meta-analysis'; and 8 more [W20], [W21], [W22], [W23], [W24], [W25], [W26], [W27].

**References** (`W#` -> full citation with DOI/arXiv URL and the source API that returned it)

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

## Prior-work check — (433) Eros (asteroid)

**Source status and queries**

| Source | Status | Returned (raw) | Attempts | Query | Evidence (raw response) |
| --- | --- | --- | --- | --- | --- |
| arXiv | ok | 10 | 1 | `all:"(433) Eros"` (exact): 10 returned | [EV-LIT-0009](https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=relevance) |
| OpenAlex | ok | 10 | 1 | `search` = `(433) Eros` | [EV-LIT-0010](https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index) |
| Crossref | ok | 10 | 1 | `query.bibliographic` = `(433) Eros` | [EV-LIT-0011](https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype) |

**Catalogue prior**

**NASA Exoplanet Archive** — not queried: object classified as a Solar System body (asteroid designation).

**JPL Small-Body Database** — designation `433`:

| Field | Retrieved value |
| --- | --- |
| Full name | 433 Eros (A898 PA) |
| Designation / SPK ID | 433 / 20000433 |
| Orbit class | Amor (AMO) |
| NEO / PHA | True / False |
| Absolute magnitude H | 10.40 |
| Diameter | 16.84 km ± 0.06 |
| Orbit solution ID | 659 |

Evidence: [EV-LIT-0012](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1) · Lookup link: <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433>

**Minor Planet Center (`get-obs`, OBS80)** — designation `433`: 21303 observation line(s), dated 1893-10-29 to 2026-09-19 (21303 dated, 375 observatory code(s); lines not reproduced). Evidence: [EV-LIT-0013](https://data.minorplanetcenter.net/api/get-obs) · MPC link: <https://www.minorplanetcenter.net/db_search/show_object?object_id=433>

**Prior-work table**

| ID | Year | First author | Title | Venue / arXiv | DOI / URL | Sources | In title? | In abstract? | Snippet (verbatim sentence from the retrieved abstract/summary, ≤ 300 chars; title only when no abstract was returned) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | 2025 | J. L. Rizos | An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Objects | A&A 703, A178 (2025) · arXiv:2510.03192 | [10.1051/0004-6361/202556525](https://doi.org/10.1051/0004-6361/202556525) | arxiv | no | yes | The application, developed in Python and Django, has been validated using well-characterized targets such as (136108) Haumea, (101955) Bennu, and (433) Eros, showing excellent agreement between synthetic and observed light curves and silhouettes. |
| W2 | 2024 | Antonio Rizza | Gradient based reachability analysis for goal-oriented guidance. Application to Eros proximity operations | arXiv:2408.15271 | [link](https://arxiv.org/abs/2408.15271) | arxiv | yes | yes | The methodology is tested in a case study involving proximity operations to asteroid (433) Eros, comparing the proposed approach with other exploration techniques and showing promising results. |
| W3 | 2023 | David Korda | (433) Eros and (25143) Itokawa surface properties from reflectance spectra | A&A 675, A50 (2023) · arXiv:2305.05700 | [10.1051/0004-6361/202346290](https://doi.org/10.1051/0004-6361/202346290) | arxiv | yes | yes | We applied neural-network models on disk-resolved spectra of the Eros and Itokawa asteroids observed by the NEAR Shoemaker and Hayabusa spacecraft. |
| W4 | 2023 | — | Asteroid (433) Eros | Encyclopedia of Astrobiology | [10.1007/978-3-662-65093-6_300108](https://doi.org/10.1007/978-3-662-65093-6_300108) | crossref | yes | no | Asteroid (433) Eros [abstract not available from this source] |
| W5 | 2019 | P. Bartczak | Shaping Asteroids with Genetic Evolution (SAGE) | Monthly Notices of the Royal Astronomical Society, 02/2018, Volume 473, Issue 4, p.5050-5065 · arXiv:1904.08940 | [10.1093/mnras/stx2535](https://doi.org/10.1093/mnras/stx2535) | arxiv | no | yes | We have also modelled (433) Eros and (9) Meti asteroids, as ground truth observations for them exist, allowing us to validate the models. |
| W6 | 2018 | Niraj K. Inamdar | The (Non-)Magnetization of 433 Eros: Possible Mechanisms for the Lack of Magnetism as Measured by NEAR | arXiv:1809.02915 | [link](https://arxiv.org/abs/1809.02915) | arxiv | yes | yes | The Near Earth Asteroid Rendezvous-Shoemaker ("NEAR") spacecraft orbited and ultimately landed on the near-Earth asteroid 433 Eros. |
| W7 | 2017 | Andrew S. Rivkin | Evidence for OH or H2O on the surface of 433 Eros and 1036 Ganymed | arXiv:1704.04776 | [10.1016/j.icarus.2017.04.006](https://doi.org/10.1016/j.icarus.2017.04.006) | arxiv | yes | yes | To test this hypothesis, we used the NASA Infrared Telescope Facility (IRTF) to measure reflectance spectra (2.0 to 4.1 μm) of two large near-Earth asteroids (NEAs) with compositions generally interpreted as anhydrous: 433 Eros and 1036 Ganymed. |
| W8 | 2016 | Yu Jiang | Capillary Action in a Crack on the Surface of Asteroids with an Application to 433 Eros | arXiv:1604.04017 | [10.1016/j.newast.2016.03.001](https://doi.org/10.1016/j.newast.2016.03.001) | arxiv | yes | yes | This result is applied to asteroid 433 Eros, which has an irregular, elongated, and concave shape. |
| W9 | 2016 | Ben Rozitis | The Surface Roughness of (433) Eros as Measured by Thermal-Infrared Beaming | arXiv:1609.06909 | [10.1093/mnras/stw2400](https://doi.org/10.1093/mnras/stw2400) | arxiv | yes | yes | In this work, it is demonstrated how surface roughness can be constrained for near-Earth asteroid (433) Eros (i.e. |
| W10 | 2010 | Andrew J. Dombard | Boulders and ponds on the Asteroid 433 Eros | Icarus | [10.1016/j.icarus.2010.07.006](https://doi.org/10.1016/j.icarus.2010.07.006) | openalex | yes | no | Boulders and ponds on the Asteroid 433 Eros [abstract not available from this source] |
| W11 | 2009 | Joseph Masiero | The effect of the dust size distribution on asteroid polarization | arXiv:0909.3827 | [10.1088/0004-6256/138/6/1557](https://doi.org/10.1088/0004-6256/138/6/1557) | arxiv | no | yes | We test our calculations against new observations of four small (D ~ 1 km) near-Earth asteroids [(85236), (142348), (162900) and 2006 SZ_217] obtained with the Dual Beam Imaging Polarimeter on the University of Hawaii's 2.2 m telescope, as well as previous observations of (25143) Itokawa and (433)… |
| W12 | 2003 | — | (433) Eros | Dictionary of Minor Planet Names | [10.1007/978-3-540-29925-7_434](https://doi.org/10.1007/978-3-540-29925-7_434) | crossref | yes | no | (433) Eros [abstract not available from this source] |
| W13 | 2002 | Deborah L. Domingue | Disk-Integrated Photometry of 433 Eros | Icarus | [10.1006/icar.2001.6764](https://doi.org/10.1006/icar.2001.6764) | openalex | yes | no | Disk-Integrated Photometry of 433 Eros [abstract not available from this source] |
| W14 | 2002 | Andrew F. Cheng | Ponded deposits on asteroid 433 Eros | Meteoritics and Planetary Science | [10.1111/j.1945-5100.2002.tb00880.x](https://doi.org/10.1111/j.1945-5100.2002.tb00880.x) | openalex | yes | yes | In late January 2001 the NEAR—Shoemaker spacecraft performed low‐altitude passes over the surface of 433 Eros. |
| W15 | 2002 | Mark Southwick Robinson | The geology of 433 Eros | Meteoritics and Planetary Science | [10.1111/j.1945-5100.2002.tb01157.x](https://doi.org/10.1111/j.1945-5100.2002.tb01157.x) | openalex | yes | yes | The global high‐resolution imaging of asteroid 433 Eros by the Near‐Earth Asteroid Rendezvous (NEAR) Shoemaker spacecraft has made it possible to develop the first comprehensive picture of the geology of a small S‐type asteroid. |
| W16 | 2001 | Timothy J. McCoy | The composition of 433 Eros: A mineralogical—chemical synthesis | Meteoritics and Planetary Science | [10.1111/j.1945-5100.2001.tb01855.x](https://doi.org/10.1111/j.1945-5100.2001.tb01855.x) | openalex | yes | yes | The near‐Earth asteroid rendezvous (NEAR) mission carried x‐ray/gamma‐ray spectrometers and multi‐spectral imager/near‐infrared spectrometer instrument packages which gave complementary information on the chemistry and mineralogy, respectively, of the target asteroid 433 Eros. |
| W17 | 2001 | Joseph F. Veverka | The landing of the NEAR-Shoemaker spacecraft on asteroid 433 Eros | Nature | [10.1038/35096507](https://doi.org/10.1038/35096507) | openalex | yes | no | The landing of the NEAR-Shoemaker spacecraft on asteroid 433 Eros [abstract not available from this source] |
| W18 | 2000 | Daniel J. Scheeres | Evaluation of the Dynamic Environment of an Asteroid: Applications to 433 Eros | Journal of Guidance Control and Dynamics | [10.2514/2.4552](https://doi.org/10.2514/2.4552) | openalex | yes | yes | Numerical computationsof such an evaluationapplied to the asteroid 433 Eros, the target of the Near Earth Asteroid Rendezvous (NEAR) mission, using preliminary models of the asteroid obtained during NEAR’s December 1998  yby of Eros are presented. |
| W19 | 2000 | Maria T. Zuber | The Shape of 433 Eros from the NEAR-Shoemaker Laser Rangefinder | Science | [10.1126/science.289.5487.2097](https://doi.org/10.1126/science.289.5487.2097) | openalex | yes | yes | Measurements from the Near Earth Asteroid Rendezvous (NEAR)-Shoemaker Laser Rangefinder (NLR) indicate that asteroid 433 Eros is a consolidated body with a complex shape dominated by collisions. |
| W20 | 1998 | W. F. Bottke, | 1620 Geographos and 433 Eros: Shaped by Planetary Tides? | arXiv:astro-ph/9812235 | [10.1086/300811](https://doi.org/10.1086/300811) | arxiv | yes | yes | In addition, our work shows that 433 Eros, which will be visited by the NEAR spacecraft in 1999, is much like Geographos, which suggests that it too may have been molded by tides in the past. |
| W21 | 1979 | L. A. Lebofsky | Thermal properties of 433 Eros | Icarus | [10.1016/0019-1035(79)90074-5](https://doi.org/10.1016/0019-1035(79)90074-5) | openalex | yes | no | Thermal properties of 433 Eros [abstract not available from this source] |
| W22 | 1976 | J. Lawrence Dunlap | Lightcurves and the axis of rotation of 433 Eros | Icarus | [10.1016/0019-1035(76)90087-7](https://doi.org/10.1016/0019-1035(76)90087-7) | openalex | yes | no | Lightcurves and the axis of rotation of 433 Eros [abstract not available from this source] |
| W23 | 1900 | E. E. Barnard | Observations of (433) Eros | The Astronomical Journal | [10.1086/103232](https://doi.org/10.1086/103232) | crossref | yes | no | Observations of (433) Eros [abstract not available from this source] |
| W24 | 1899 | Henry Norris Russell | Elements of (433) Eros | The Astronomical Journal | [10.1086/103163](https://doi.org/10.1086/103163) | crossref | yes | no | Elements of (433) Eros [abstract not available from this source] |
| W25 | 1899 | Henry Norris Russell | Ephemeris of (433) Eros | The Astronomical Journal | [10.1086/103094](https://doi.org/10.1086/103094) | crossref | yes | no | Ephemeris of (433) Eros [abstract not available from this source] |

**Grounded digest** (deterministic; every sentence is a [W#] citation or a source status)

Retrieved 25 unique works for the query '(433) Eros' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 10, OpenAlex: 10, Crossref: 10). Unique works by contributing source: arXiv 10, OpenAlex 10, Crossref 5 (a work may be indexed by several sources) [W1]–[W25]. Of these, 25 mention '(433) Eros' or an alias in the title or abstract (22 in the title, 15 in the abstract/summary): [W1], [W2], [W3], [W4], [W5], [W6], [W7], [W8], [W9], [W10], [W11], [W12], [W13], [W14], [W15], [W16], [W17], [W18], [W19], [W20], [W21], [W22], [W23], [W24], [W25]. Works mentioning the object name or an alias in the title (22): [W2] 'Gradient based reachability analysis for goal-oriented guidance. Application to Eros prox…'; [W3] '(433) Eros and (25143) Itokawa surface properties from reflectance spectra'; [W4] 'Asteroid (433) Eros'; [W6] 'The (Non-)Magnetization of 433 Eros: Possible Mechanisms for the Lack of Magnetism as Mea…'; [W7] 'Evidence for OH or H2O on the surface of 433 Eros and 1036 Ganymed'; [W8] 'Capillary Action in a Crack on the Surface of Asteroids with an Application to 433 Eros'; [W9] 'The Surface Roughness of (433) Eros as Measured by Thermal-Infrared Beaming'; [W10] 'Boulders and ponds on the Asteroid 433 Eros'; and 14 more [W12], [W13], [W14], [W15], [W16], [W17], [W18], [W19], [W20], [W21], [W22], [W23], [W24], [W25]. Works mentioning the object only in the abstract/summary (3): [W1] 'An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Obj…'; [W5] 'Shaping Asteroids with Genetic Evolution (SAGE)'; [W11] 'The effect of the dust size distribution on asteroid polarization'. Earliest dated work among those mentioning the object: 1899, Henry Norris Russell, 'Elements of (433) Eros' [W24]. Most recent dated work among those mentioning the object: 2025, J. L. Rizos et al., 'An Open-Access Web Tool for Light Curve Simulation and Analysis of Small Solar System Obj…' [W1].

**References** (`W#` -> full citation with DOI/arXiv URL and the source API that returned it)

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

## Negative control — AstroScout-99999 b

The fabricated name `AstroScout-99999 b` was run through the identical arXiv, OpenAlex and Crossref searches. Source status: arXiv `empty`, OpenAlex `empty`, Crossref `ok`. Negative records: `NEG-LIT-0001`, `NEG-LIT-0002`.

**Source status and queries**

| Source | Status | Returned (raw) | Attempts | Query | Evidence (raw response) |
| --- | --- | --- | --- | --- | --- |
| arXiv | empty | 0 | 2 | `all:"AstroScout-99999 b"` (exact): 0 returned<br>`all:"AstroScout-99999"` (fallback): 0 returned | [EV-LIT-0014](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance) [EV-LIT-0015](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999%22&start=0&max_results=10&sortBy=relevance) |
| OpenAlex | empty | 0 | 1 | `search` = `AstroScout-99999 b` | [EV-LIT-0016](https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index) |
| Crossref | ok | 10 | 1 | `query.bibliographic` = `AstroScout-99999 b` | [EV-LIT-0017](https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype) |

**Retrieved items**

| ID | Year | First author | Title | Venue / arXiv | DOI / URL | Sources | In title? | In abstract? | Snippet (verbatim sentence from the retrieved abstract/summary, ≤ 300 chars; title only when no abstract was returned) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W1 | 2014 | xxxxxxxxxx xxxxxxxxxx | 10.1538/expanim.63.357 | Experimental Animals | [10.1538/expanim.63.357](https://doi.org/10.1538/expanim.63.357) | crossref | no | no | 10.1538/expanim.63.357 [abstract not available from this source] |
| W2 | 2014 | xxxxxxxxxx xxxxxxxxxx | 10.1538/expanim.63.383 | Experimental Animals | [10.1538/expanim.63.383](https://doi.org/10.1538/expanim.63.383) | crossref | no | no | 10.1538/expanim.63.383 [abstract not available from this source] |
| W3 | 2014 | xxxxxxxxxx xxxxxxxxxx | 10.1538/expanim.63.403 | Experimental Animals | [10.1538/expanim.63.403](https://doi.org/10.1538/expanim.63.403) | crossref | no | no | 10.1538/expanim.63.403 [abstract not available from this source] |
| W4 | 2014 | xxxxxxxxxx xxxxxxxxxx | 10.1538/expanim.63.415 | Experimental Animals | [10.1538/expanim.63.415](https://doi.org/10.1538/expanim.63.415) | crossref | no | no | 10.1538/expanim.63.415 [abstract not available from this source] |
| W5 | 2014 | xxxxxxxxxx xxxxxxxxxx | 10.1538/expanim.63.423 | Experimental Animals | [10.1538/expanim.63.423](https://doi.org/10.1538/expanim.63.423) | crossref | no | no | 10.1538/expanim.63.423 [abstract not available from this source] |
| W6 | 2014 | xxxxxxxxxx xxxxxxxxxx | 10.1538/expanim.63.459 | Experimental Animals | [10.1538/expanim.63.459](https://doi.org/10.1538/expanim.63.459) | crossref | no | no | 10.1538/expanim.63.459 [abstract not available from this source] |
| W7 | 2013 | — | 10.14270/IJCE2013.2.4.c341 | International Journal of Comprehensive Engineering | [10.14270/ijce2013.2.4.c341](https://doi.org/10.14270/ijce2013.2.4.c341) | crossref | no | no | 10.14270/IJCE2013.2.4.c341 [abstract not available from this source] |
| W8 | 2013 | — | 10.14270/IJCE2013.2.4.c345 | International Journal of Comprehensive Engineering | [10.14270/ijce2013.2.4.c345](https://doi.org/10.14270/ijce2013.2.4.c345) | crossref | no | no | 10.14270/IJCE2013.2.4.c345 [abstract not available from this source] |
| W9 | 2012 | xxxxxxxxxx xxxxxxxxxx | 10.2354/psj. | Primate Research | [10.2354/psj.](https://doi.org/10.2354/psj.) | crossref | no | no | 10.2354/psj. [abstract not available from this source] |
| W10 | 2012 | — | 10.2465/jmps. | Journal of Mineralogical and Petrological Sciences | [10.2465/jmps.](https://doi.org/10.2465/jmps.) | crossref | no | no | 10.2465/jmps. [abstract not available from this source] |

**Grounded digest**

Retrieved 10 unique works for the query 'AstroScout-99999 b' after deduplication by DOI, arXiv identifier and normalised title (arXiv: 0 [0 results], OpenAlex: 0 [0 results], Crossref: 10). Unique works by contributing source: arXiv 0, OpenAlex 0, Crossref 10 (a work may be indexed by several sources) [W1]–[W10]. None of the 10 retrieved works mentions 'AstroScout-99999 b' or an alias in the title or abstract [W1], [W2], [W3], [W4], [W5], [W6], [W7], [W8], [W9], [W10]; these records are possible name-ambiguity hits from the metadata search and are not counted as prior work on the object. No prior work retrieved from arXiv for 'AstroScout-99999 b' (0 results returned by the metadata query; recorded as negative evidence NEG-LIT-0001). No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (0 results returned by the metadata query; recorded as negative evidence NEG-LIT-0002). arXiv query record (status: empty): 'all:"AstroScout-99999 b"' (exact) returned 0; 'all:"AstroScout-99999"' (fallback) returned 0.

**References**

- [W1] xxxxxxxxxx xxxxxxxxxx (2014). 10.1538/expanim.63.357. Experimental Animals. DOI: https://doi.org/10.1538/expanim.63.357. Retrieved via Crossref API (https://api.crossref.org/works).
- [W2] xxxxxxxxxx xxxxxxxxxx (2014). 10.1538/expanim.63.383. Experimental Animals. DOI: https://doi.org/10.1538/expanim.63.383. Retrieved via Crossref API (https://api.crossref.org/works).
- [W3] xxxxxxxxxx xxxxxxxxxx (2014). 10.1538/expanim.63.403. Experimental Animals. DOI: https://doi.org/10.1538/expanim.63.403. Retrieved via Crossref API (https://api.crossref.org/works).
- [W4] xxxxxxxxxx xxxxxxxxxx (2014). 10.1538/expanim.63.415. Experimental Animals. DOI: https://doi.org/10.1538/expanim.63.415. Retrieved via Crossref API (https://api.crossref.org/works).
- [W5] xxxxxxxxxx xxxxxxxxxx (2014). 10.1538/expanim.63.423. Experimental Animals. DOI: https://doi.org/10.1538/expanim.63.423. Retrieved via Crossref API (https://api.crossref.org/works).
- [W6] xxxxxxxxxx xxxxxxxxxx (2014). 10.1538/expanim.63.459. Experimental Animals. DOI: https://doi.org/10.1538/expanim.63.459. Retrieved via Crossref API (https://api.crossref.org/works).
- [W7] Author not listed (2013). 10.14270/IJCE2013.2.4.c341. International Journal of Comprehensive Engineering. DOI: https://doi.org/10.14270/ijce2013.2.4.c341. Retrieved via Crossref API (https://api.crossref.org/works).
- [W8] Author not listed (2013). 10.14270/IJCE2013.2.4.c345. International Journal of Comprehensive Engineering. DOI: https://doi.org/10.14270/ijce2013.2.4.c345. Retrieved via Crossref API (https://api.crossref.org/works).
- [W9] xxxxxxxxxx xxxxxxxxxx (2012). 10.2354/psj. Primate Research. DOI: https://doi.org/10.2354/psj.. Retrieved via Crossref API (https://api.crossref.org/works).
- [W10] Author not listed (2012). 10.2465/jmps. Journal of Mineralogical and Petrological Sciences. DOI: https://doi.org/10.2465/jmps.. Retrieved via Crossref API (https://api.crossref.org/works).

## Negative-evidence registry

The 2 non-detection(s) recorded in this run are listed below (full copy: `negatives.md`; raw empty responses: `negatives_raw/`). Each record stores the exact query URL, query parameters, raw response and SHA-256, plus a completeness note describing what the non-detection does and does not imply.

### NEG-LIT-0001 — arXiv (metadata search): No prior work retrieved from arXiv for 'AstroScout-99999 b' (negative control)

- **Catalogue / source:** arXiv API (https://arxiv.org/)
- **Citations:** [arXiv API](https://export.arxiv.org/api/query)
- **Epoch / date of search:** 2026-12-21
- **Results returned:** 0
- **Exact query URL:** <https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance>
- **Query parameters:** `{"search_query": "all:\"AstroScout-99999 b\"", "start": 0, "max_results": 10, "sortBy": "relevance"}`
- **Retrieved (UTC):** 2026-12-21T19:03:53Z
- **Raw empty response:** `runs/literature_prior/20261221T190315Z/negatives_raw/NEG-LIT-0001_query.bin` · 726 bytes · SHA-256 `c63627f0b9eaca3dbe6903c8458e43ddb815b7fcef5c499b3d3f71e7bdaef4ad`
- **Excerpt:** `<?xml version='1.0' encoding='UTF-8'?> <feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom"> <id>https://arxiv.org/api/lqsmz2zvLXqiD4Y+uiIvAdZHjmY</id> <title>arXiv Query: search_query=all:"AstroScout-99999 b"&amp;id_list=&amp;start=0&amp;max_results=10</title> <updated>2026-12-21T18:49:26Z</updated> <link hre`
- **Completeness note (what this non-detection implies):** Phrase/metadata search of arXiv titles+abstracts for the exact string 'AstroScout-99999 b' returned zero entries, and the broader fallback query 'all:"AstroScout-99999"' also returned zero entries; this validates the not-found path but does not prove absence from the full literature (full-text search/ADS not queried).
- **Interpretation:** The exact query for 'AstroScout-99999 b' returned zero results from arXiv. Recorded as a non-detection with its exact query URL, raw empty response and SHA-256 so that 'no prior work retrieved' is auditable rather than an assertion.
- **Caveats:** arXiv metadata search is not exhaustive: name variants, Unicode/LaTeX forms and papers that mention the object only in the body text are not covered, and the arXiv index changes over time.
- **Links:** <https://arxiv.org/search/?query=AstroScout-99999+b&searchtype=all>

### NEG-LIT-0002 — OpenAlex (works search): No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (negative control)

- **Catalogue / source:** OpenAlex (https://openalex.org/)
- **Citations:** [OpenAlex](https://api.openalex.org/works)
- **Epoch / date of search:** 2026-12-21
- **Results returned:** 0
- **Exact query URL:** <https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index>
- **Query parameters:** `{"search": "AstroScout-99999 b", "per-page": 10, "select": "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"}`
- **Retrieved (UTC):** 2026-12-21T19:03:57Z
- **Raw empty response:** `runs/literature_prior/20261221T190315Z/negatives_raw/NEG-LIT-0002_works.bin` · 1,070 bytes · SHA-256 `4b070f62d41c9c27018f7796da9e40ddfd52361bf41296272a919519bef80723`
- **Excerpt:** `{"meta": {"notice": "No API key, so this request shares one free daily budget ($0.10) with everyone on your network's IP address. Get a free key with its own $1/day at https://openalex.org/settings/api and add api_key=YOUR_KEY to your requests. An AI agent can get one for its user in one call: POST https://api.openalex.org/api-keys with {\"email\": \"<your user's email>\"}; we email them a link, a`
- **Completeness note (what this non-detection implies):** OpenAlex works search for the exact string 'AstroScout-99999 b' returned zero works; OpenAlex is broad but not complete, and a zero here does not prove absence from the full literature (ADS/full-text search not queried).
- **Interpretation:** The exact query for 'AstroScout-99999 b' returned zero results from OpenAlex. Recorded as a non-detection with its exact query URL, raw empty response and SHA-256 so that 'no prior work retrieved' is auditable rather than an assertion.
- **Caveats:** OpenAlex coverage and indexing change over time; the shared free daily budget can limit access (HTTP 429 is recorded as a caveat, not as a negative).
- **Links:** <https://openalex.org/works?search=AstroScout-99999%20b>

## Interpretation for astronomers

- **WASP-39 b:** NASA Exoplanet Archive `pscomppars` lists **WASP-39 b** around WASP-39 (P = 4.055294 d, Rp = 14.3363 R_earth, depth = 2.34348 %, discovered by SuperWASP via Transit). Literature: 25 unique works retrieved, 13 mentioning the object in the title and 13 in the abstract/summary; earliest dated matching work 2016 (Gracjan Maciejewski) [W17], most recent 2026 (William Alexander Aldred) [W3] (source status: arXiv `ok`, OpenAlex `ok`, Crossref `ok`). **Already known** on both catalogue and literature evidence - any novelty claim would be unfounded.
- **pi Men c:** NASA Exoplanet Archive `pscomppars` lists **pi Men c** around HD 39091 (P = 6.267823 d, Rp = 2.10729 R_earth, depth = 0.026759 %, discovered by Transiting Exoplanet Survey Satellite (TESS) via Transit). Literature: 27 unique works retrieved, 6 mentioning the object in the title and 9 in the abstract/summary; earliest dated matching work 2018 (D. Gandolfi) [W14], most recent 2026 (Jake Turner) [W2] (source status: arXiv `ok`, OpenAlex `ok`, Crossref `ok`). **Already known** on both catalogue and literature evidence - any novelty claim would be unfounded.
- **(433) Eros:** JPL SBDB lists it as **433 Eros (A898 PA)** (orbit class Amor, H = 10.40, diameter = 16.84 km); the MPC archive holds 21303 OBS80 observation line(s) spanning 1893-10-29 to 2026-09-19. Literature: 25 unique works retrieved, 22 mentioning the object in the title and 15 in the abstract/summary; earliest dated matching work 1899 (Henry Norris Russell) [W24], most recent 2025 (J. L. Rizos) [W1] (source status: arXiv `ok`, OpenAlex `ok`, Crossref `ok`). **Already known** on both catalogue and literature evidence - any novelty claim would be unfounded.
- **Control `AstroScout-99999 b`:** 10 retrieved records, 0 mentioning the control string (source status: arXiv `empty`, OpenAlex `empty`, Crossref `ok`). The not-found path is validated: zero-result sources are recorded as negative evidence and every zero-result/failed source gets an explicit 'No prior work retrieved from <source>' sentence.
- **How to use this for a new candidate:** run the same check on the candidate name. A non-zero `matched_title` count or a catalogue match means the object is already known; a zero count is a recorded non-detection of these metadata queries, not evidence of novelty. Follow up with ADS full-text search and a dedicated orbit/position cross-match before making any claim.

## Limitations and caveats

- Metadata search only: arXiv titles/abstracts, OpenAlex titles plus reconstructed abstracts (OpenAlex itself searches full text, but only title and abstract are inspected here) and Crossref bibliographic metadata. Papers that mention the object only in the body text, tables or figures are not detected; ADS full-text search was not available (no ADS token).
- arXiv, OpenAlex and Crossref cover different literatures: arXiv is preprint-heavy, OpenAlex mixes journals and preprints with variable abstract coverage, and Crossref indexes DOI metadata only (no abstracts in the selected fields) and returns fuzzy bibliographic matches.
- Name ambiguity: 'pi Men c' collides with medical/other papers in OpenAlex and Crossref, and '(433) Eros' or 'WASP-39 b' can appear in unrelated contexts. The matched_title / matched_abstract flags are lexical (name or alias as a whole word/phrase) and do not by themselves prove a paper is about the same physical object; unrelated retrieved records are kept in the table but excluded from prior work.
- Alias coverage is limited to spacing, Greek/LaTeX letter and parentheses variants; other catalogue designations (e.g. HD 39091 c for pi Men c) are not matched automatically.
- Rate limits: arXiv requests are spaced by 3 s; OpenAlex shares a free daily budget without an API key and may return HTTP 429 (retried after 5 s and 15 s); Crossref may return HTTP 429 (at most one retry). A persistent rate limit is recorded as a caveat and leaves that source's status as rate_limited, not zero results.
- Per-source result lists are capped at max_results, so counts are 'returned', not total matches; arXiv relevance ranking is used as returned and Crossref ranking is fuzzy.
- Catalogue checks are name-substring queries: NASA Exoplanet Archive pscomppars holds confirmed planets only; SBDB and MPC confirm prior identification of asteroids but say nothing about the literature; MPC observation lines are summarised (count and date span), not reproduced.
- A zero-result search is a documented non-detection at run time, not proof that no prior work exists; each source's index and coverage change over time.

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| arXiv (Cornell University) (2026). *arXiv API: search of preprint metadata (title, abstract, authors) and full-text PDFs*. Service: https://info.arxiv.org/help/api/index.html | archive | [link](https://export.arxiv.org/api/query) |
| OpenAlex (OurResearch) (2026). *OpenAlex API: scholarly works, authors, venues, DOIs and abstracts*. Service: https://docs.openalex.org/ | archive | [link](https://api.openalex.org/works) |
| Crossref (2026). *Crossref REST API: DOI metadata and bibliographic search*. Service: https://api.crossref.org/works | archive | [link](https://api.crossref.org/works) |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |
| JPL Solar System Dynamics (NASA/JPL-Caltech) (2026). *JPL Small-Body Database (SBDB) and API: orbits, physical parameters and close approaches*. Service: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html | archive | [link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html) |
| Minor Planet Center (IAU) (2026). *Minor Planet Center: astrometric observations, orbits and designations of Solar System objects (get-obs API)*. Service: https://www.minorplanetcenter.net/ | archive | [link](https://www.minorplanetcenter.net/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Literature-prior check: retrieval of prior work from arXiv, OpenAlex and Crossref with sentence-level grounding to retrieved titles/abstract snippets | arXiv API ([link](https://export.arxiv.org/api/query)); OpenAlex ([link](https://api.openalex.org/works)); Crossref REST API ([link](https://api.crossref.org/works)) |
| Catalogue prior check (NASA Exoplanet Archive, JPL SBDB, MPC) alongside the literature search | NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)); JPL Small-Body Database ([link](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)); Minor Planet Center ([link](https://www.minorplanetcenter.net/)) |
| Explicit 'not found' handling when a retrieval returns zero results (recorded as negative evidence) | arXiv API ([link](https://export.arxiv.org/api/query)); OpenAlex ([link](https://api.openalex.org/works)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Minor Planet Center (IAU)](https://www.minorplanetcenter.net/)** — Minor Planet Center (IAU), https://www.minorplanetcenter.net/ · API: `https://data.minorplanetcenter.net/api/get-obs`
  - *Note:* The get-obs endpoint takes a GET request with a JSON body and Content-Type: application/json: {'desigs': ['<name or number>'], 'output_format': ['OBS80']}. A plain POST returns 405.
- **[JPL Small-Body Database (SBDB) and API](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html)** — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API · API: `https://ssd-api.jpl.nasa.gov/sbdb.api`
- **[arXiv API](https://arxiv.org/)** — arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html · API: `https://export.arxiv.org/api/query`
  - *Note:* Queries are rate-limited; the pipeline waits between requests and stores the raw Atom XML as evidence.
- **[OpenAlex](https://openalex.org/)** — OpenAlex (OurResearch), https://openalex.org/ · API: `https://api.openalex.org/works`
  - *Note:* A free API key is recommended for higher daily budgets; without one the shared budget may rate-limit (HTTP 429).
- **[Crossref REST API](https://www.crossref.org/)** — Crossref, https://www.crossref.org/ · API: `https://api.crossref.org/works`
  - *Note:* Can rate-limit (HTTP 429) from shared IPs; the pipeline treats 429 as a recorded caveat.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/literature_prior/20261221T190315Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python -u projects/literature_prior/run.py` (add `--offline` to reuse cached HTTP responses; `--objects`, `--max-results` and `--control-name` override the defaults).
- `python -m pytest projects/literature_prior/tests -q` runs synthetic parser, dedupe, snippet, digest-grounding and export tests (plus an optional cached-real-data test).
- `python -u scripts/replay_run.py --project literature_prior` re-executes this run from `evidence_raw/` only and compares `results.json` field by field.
- `python scripts/verify_evidence.py --project literature_prior` re-hashes every stored raw evidence and negative-evidence file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-LIT-0001 — arXiv exact query all:"WASP-39 b" (max_results=10, sortBy=relevance) returned 10 entries; top titles: Inhomogeneous terminators on the exoplanet WASP-39 b; A new look into the atmospheric composition of WASP-39 b; Metallicity and Spectral Evolution of WASP-39 b: The Limited Role of Hydrodynamic Escape.

- **Source:** arXiv API — arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html
- **Citations for this data/source:** [arXiv API](https://export.arxiv.org/api/query)
- **Landing page:** <https://arxiv.org/>
- **Exact query / download URL:** <https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevance>
- **Query parameters:** `{"search_query": "all:\"WASP-39 b\"", "start": 0, "max_results": 10, "sortBy": "relevance"}`
- **Retrieved (UTC):** 2026-12-21T19:03:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0001_query.xml` · 32,322 bytes · `application/atom+xml; charset=utf-8`
- **SHA-256:** `f78f0190719246fcd9313da66f67627bffb77bb39fe9f62b6479ff5af4619243`
- **Excerpt from the raw response:** `<?xml version='1.0' encoding='UTF-8'?> <feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom"> <id>https://arxiv.org/api/dCvW4TgtJeEpC0kaWvys/ZWkzUw</id> <title>arXiv Query: search_query=all:"WASP-39 b"&amp;id_list=&amp;start=0&amp;max_results=10</title> <updated>2026-12-21T18:59:25Z</updated> <link href="https://arxiv.org/api/query?search_query=all:%22WASP-39+b%22&amp;start=0&amp;max_results=10&amp;id_list=" type="application/atom+xml"/> <opensearch:itemsPerPage>10</opensearch:itemsPerPage> <opensearch:tot…`
- **Interpretation (why this is evidence):** This raw Atom XML feed is the complete response to the arXiv query all:"WASP-39 b"; it is the sole basis for the arXiv counts, titles, abstracts/summaries, authors and identifiers attributed to arXiv for 'WASP-39 b'.
- **Caveats:** arXiv `all:` phrase search covers title, abstract, authors and comments metadata, not the full text of the PDFs, and arXiv is not the complete literature. Entries are relevance-sorted by arXiv, not by this pipeline.
- **Links:** <https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevance> · <https://arxiv.org/search/?query=WASP-39+b&searchtype=all>

### EV-LIT-0002 — OpenAlex search 'WASP-39 b' (per-page=10) attempt 1/3 returned 10 works; top titles: Inhomogeneous terminators on the exoplanet WASP-39 b; A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b; A New Look into the Atmospheric Composition of WASP-39 b.

- **Source:** OpenAlex — OpenAlex (OurResearch), https://openalex.org/
- **Citations for this data/source:** [OpenAlex](https://api.openalex.org/works)
- **Landing page:** <https://openalex.org/>
- **Exact query / download URL:** <https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index>
- **Query parameters:** `{"search": "WASP-39 b", "per-page": 10, "select": "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"}`
- **Retrieved (UTC):** 2026-12-21T19:03:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0002_works.bin` · 226,463 bytes · `unknown`
- **SHA-256:** `f645c73d360a3d501f554f8244a5b4b8c62edff08ed96a648376f15bd92f83cd`
- **Excerpt from the raw response:** `{"meta": {"notice": "No API key, so this request shares one free daily budget ($0.10) with everyone on your network's IP address. Get a free key with its own $1/day at https://openalex.org/settings/api and add api_key=YOUR_KEY to your requests. An AI agent can get one for its user in one call: POST https://api.openalex.org/api-keys with {\"email\": \"<your user's email>\"}; we email them a link, and the key works once they click it. Docs for agents: https://help.openalex.org/llms.txt", "count": 98816, "db_response_time_ms": 178, "page": 1, "per_page": 10, "groups_count": null, "x_query": {"oq…`
- **Interpretation (why this is evidence):** This raw OpenAlex JSON is the complete response to the works search for the exact string; it is the sole basis for the OpenAlex counts, titles, reconstructed abstracts, authors, years and DOIs attributed to OpenAlex for 'WASP-39 b'.
- **Caveats:** OpenAlex `search` covers title, abstract and full-text indices: a hit may mention the object only in the full text, which this check does not see, and ambiguous names can return unrelated works. Abstracts are reconstructed from abstract_inverted_index and are absent for some works. Without an API key the shared free daily budget can return HTTP 429 (waits of 5 s and 15 s are tried before giving up).
- **Links:** <https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index> · <https://openalex.org/works?search=WASP-39%20b>

### EV-LIT-0003 — Crossref query.bibliographic 'WASP-39 b' (rows=10) attempt 1/2 returned 10 items; top titles: Wasp Allegory; Characterising the Hot Jupiters WASP-127\,b, WASP-79\,b and WASP-62\,b with HST; Do You Believe a “Swimming Wasp” ?.

- **Source:** Crossref REST API — Crossref, https://www.crossref.org/
- **Citations for this data/source:** [Crossref REST API](https://api.crossref.org/works)
- **Landing page:** <https://www.crossref.org/>
- **Exact query / download URL:** <https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype>
- **Query parameters:** `{"query.bibliographic": "WASP-39 b", "rows": 10, "select": "DOI,title,author,issued,container-title,type"}`
- **Retrieved (UTC):** 2026-12-21T19:03:18Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0003_works.bin` · 10,638 bytes · `unknown`
- **SHA-256:** `8f7d83077ca11a958c0d8e4e1970e78194f457677628042f221dd7e5afb65fed`
- **Excerpt from the raw response:** `{"status":"ok","message-type":"work-list","message-version":"1.0.0","message":{"facets":{},"total-results":1796865,"items":[{"DOI":"10.1353\/plc.2019.0043","title":["Wasp Allegory"],"author":[{"given":"Doug","family":"Ramspeck","sequence":"first","affiliation":[],"role":[{"role":"author","vocabulary":"crossref"}]}],"issued":{"date-parts":[[2019]]},"container-title":["Pleiades: Literature in Context"],"type":"journal-article"},{"DOI":"10.5194\/epsc2020-834","title":["Characterising the Hot Jupiters WASP-127\\,b, WASP-79\\,b and WASP-62\\,b with HST"],"author":[{"ORCID":"https:\/\/orcid.org\/00…`
- **Interpretation (why this is evidence):** This raw Crossref JSON is the complete response to the bibliographic query; it is the sole basis for the Crossref counts, titles, authors, years, venues and DOIs attributed to Crossref for 'WASP-39 b'.
- **Caveats:** Crossref `query.bibliographic` is a fuzzy bibliographic search over DOI metadata, not an exact phrase search: it returns a ranked list even for strings that occur in no title, so hits must be filtered with the name/alias match flags. The selected fields exclude abstracts, so Crossref-only works have no abstract. Crossref can return HTTP 429 from shared IPs; at most one retry is attempted and a 429 is recorded as a caveat, never as zero results.
- **Links:** <https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype> · <https://api.crossref.org/works?query.bibliographic=WASP-39+b>

### EV-LIT-0004 — NASA Exoplanet Archive pscomppars returns 1 row(s) for the name/host substring query on 'WASP-39 b': WASP-39 b.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25wasp-39+b%25%27+or+lower%28hostname%29+like+%27%25wasp-39%25%27&format=json>
- **Query parameters:** `{"query": "select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod from pscomppars where lower(pl_name) like '%wasp-39 b%' or lower(hostname) like '%wasp-39%'", "format": "json"}`
- **Retrieved (UTC):** 2026-12-21T19:03:19Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0004_sync.bin` · 228 bytes · `unknown`
- **SHA-256:** `3cf0518ba0e16acb3023646e26af6b289e1fae78bd0302235cb50c844c0f41c1`
- **Excerpt from the raw response:** `[ {"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.05529410000, "pl_rade": 14.33631100, "pl_trandep": 2.34348052, "disc_facility": "SuperWASP", "discoverymethod": "Transit"} ]`
- **Interpretation (why this is evidence):** The NASA Exoplanet Archive `pscomppars` table is the composite catalogue of confirmed exoplanets. A matching row establishes that the name belongs to a known planet and supplies the host, sky position, period, radius, transit depth, discovery facility and discovery method; zero rows are recorded as negative evidence.
- **Caveats:** `pscomppars` holds one literature-composite row per confirmed planet and changes as new analyses are published. The query is a case-insensitive substring match on pl_name/hostname, so it can also return other planets in the same system or similarly named objects (returned names are listed verbatim, with an exact-name flag).
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25wasp-39+b%25%27+or+lower%28hostname%29+like+%27%25wasp-39%25%27&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b>

### EV-LIT-0005 — arXiv exact query all:"pi Men c" (max_results=10, sortBy=relevance) returned 7 entries; top titles: A 20-Second Cadence View of Solar-Type Stars and Their Planets with TESS: Asteroseismolog…; Is pi Men c's atmosphere hydrogen-dominated? Insights from a non-detecton of Hy Ly-alpha …; TESS's first planet: a super-Earth transiting the naked-eye star $π$ Mensae.

- **Source:** arXiv API — arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html
- **Citations for this data/source:** [arXiv API](https://export.arxiv.org/api/query)
- **Landing page:** <https://arxiv.org/>
- **Exact query / download URL:** <https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevance>
- **Query parameters:** `{"search_query": "all:\"pi Men c\"", "start": 0, "max_results": 10, "sortBy": "relevance"}`
- **Retrieved (UTC):** 2026-12-21T19:03:22Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0005_query.xml` · 26,880 bytes · `application/atom+xml; charset=utf-8`
- **SHA-256:** `cd756a1951c4be7f61ffd576c706414ea6084be886fc50475a58ff3a76cf9dd6`
- **Excerpt from the raw response:** `<?xml version='1.0' encoding='UTF-8'?> <feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom"> <id>https://arxiv.org/api/gEzmy2L2DkBNVk+p9ukoYlnzA8A</id> <title>arXiv Query: search_query=all:"pi Men c"&amp;id_list=&amp;start=0&amp;max_results=10</title> <updated>2026-12-21T18:49:15Z</updated> <link href="https://arxiv.org/api/query?search_query=all:%22pi+Men+c%22&amp;start=0&amp;max_results=10&amp;id_list=" type="application/atom+xml"/> <opensearch:itemsPerPage>10</opensearch:itemsPerPage> <opensearch:total…`
- **Interpretation (why this is evidence):** This raw Atom XML feed is the complete response to the arXiv query all:"pi Men c"; it is the sole basis for the arXiv counts, titles, abstracts/summaries, authors and identifiers attributed to arXiv for 'pi Men c'.
- **Caveats:** arXiv `all:` phrase search covers title, abstract, authors and comments metadata, not the full text of the PDFs, and arXiv is not the complete literature. Entries are relevance-sorted by arXiv, not by this pipeline.
- **Links:** <https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevance> · <https://arxiv.org/search/?query=pi+Men+c&searchtype=all>

### EV-LIT-0006 — OpenAlex search 'pi Men c' (per-page=10) attempt 1/3 returned 10 works; top titles: Pi Men c: TESS data; Pi Men c: The first confirmed water world?; Kinetic Modeling of Non-Thermal Processes in the Upper Atmosphere of Sub-Neptune $$\pi$$ ….

- **Source:** OpenAlex — OpenAlex (OurResearch), https://openalex.org/
- **Citations for this data/source:** [OpenAlex](https://api.openalex.org/works)
- **Landing page:** <https://openalex.org/>
- **Exact query / download URL:** <https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index>
- **Query parameters:** `{"search": "pi Men c", "per-page": 10, "select": "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"}`
- **Retrieved (UTC):** 2026-12-21T19:03:23Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0006_works.bin` · 83,298 bytes · `unknown`
- **SHA-256:** `f9d9583ecacce55a0c85e826bd7540d5990a2c00d62046f60cb2e138c1b92984`
- **Excerpt from the raw response:** `{"meta": {"notice": "No API key, so this request shares one free daily budget ($0.10) with everyone on your network's IP address. Get a free key with its own $1/day at https://openalex.org/settings/api and add api_key=YOUR_KEY to your requests. An AI agent can get one for its user in one call: POST https://api.openalex.org/api-keys with {\"email\": \"<your user's email>\"}; we email them a link, and the key works once they click it. Docs for agents: https://help.openalex.org/llms.txt", "count": 635184, "db_response_time_ms": 239, "page": 1, "per_page": 10, "groups_count": null, "x_query": {"o…`
- **Interpretation (why this is evidence):** This raw OpenAlex JSON is the complete response to the works search for the exact string; it is the sole basis for the OpenAlex counts, titles, reconstructed abstracts, authors, years and DOIs attributed to OpenAlex for 'pi Men c'.
- **Caveats:** OpenAlex `search` covers title, abstract and full-text indices: a hit may mention the object only in the full text, which this check does not see, and ambiguous names can return unrelated works. Abstracts are reconstructed from abstract_inverted_index and are absent for some works. Without an API key the shared free daily budget can return HTTP 429 (waits of 5 s and 15 s are tried before giving up).
- **Links:** <https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index> · <https://openalex.org/works?search=pi%20Men%20c>

### EV-LIT-0007 — Crossref query.bibliographic 'pi Men c' (rows=10) attempt 1/2 returned 10 items; top titles: What motivates stunt men?; FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNAÍBA - PI; Older men&rsquo;s satisfaction (or dissatisfaction) with health care delivery in St Cathe….

- **Source:** Crossref REST API — Crossref, https://www.crossref.org/
- **Citations for this data/source:** [Crossref REST API](https://api.crossref.org/works)
- **Landing page:** <https://www.crossref.org/>
- **Exact query / download URL:** <https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype>
- **Query parameters:** `{"query.bibliographic": "pi Men c", "rows": 10, "select": "DOI,title,author,issued,container-title,type"}`
- **Retrieved (UTC):** 2026-12-21T19:03:24Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0007_works.bin` · 6,891 bytes · `unknown`
- **SHA-256:** `188a75d60f997acfb381f4d60bea237395e09cbad88fe1eb6925847540a69f53`
- **Excerpt from the raw response:** `{"status":"ok","message-type":"work-list","message-version":"1.0.0","message":{"facets":{},"total-results":331579,"items":[{"DOI":"10.1007\/bf00992344","title":["What motivates stunt men?"],"author":[{"given":"Susanne","family":"Pi\ufffdt","sequence":"first","affiliation":[],"role":[{"role":"author","vocabulary":"crossref"}]}],"issued":{"date-parts":[[1987,6]]},"container-title":["Motivation and Emotion"],"type":"journal-article"},{"DOI":"10.52641\/cadcajv7i1.258","title":["FOTOETNOGRAFIA DOS HOMENS DA LAMA: OS CARANGUEJEIROS DO DELTA DO PARNA\u00cdBA - PI"],"author":[{"ORCID":"https:\/\/orci…`
- **Interpretation (why this is evidence):** This raw Crossref JSON is the complete response to the bibliographic query; it is the sole basis for the Crossref counts, titles, authors, years, venues and DOIs attributed to Crossref for 'pi Men c'.
- **Caveats:** Crossref `query.bibliographic` is a fuzzy bibliographic search over DOI metadata, not an exact phrase search: it returns a ranked list even for strings that occur in no title, so hits must be filtered with the name/alias match flags. The selected fields exclude abstracts, so Crossref-only works have no abstract. Crossref can return HTTP 429 from shared IPs; at most one retry is attempted and a 429 is recorded as a caveat, never as zero results.
- **Links:** <https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype> · <https://api.crossref.org/works?query.bibliographic=pi+Men+c>

### EV-LIT-0008 — NASA Exoplanet Archive pscomppars returns 1 row(s) for the name/host substring query on 'pi Men c': pi Men c.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25pi+men+c%25%27+or+lower%28hostname%29+like+%27%25pi+men%25%27&format=json>
- **Query parameters:** `{"query": "select pl_name,hostname,ra,dec,pl_orbper,pl_rade,pl_trandep,disc_facility,discoverymethod from pscomppars where lower(pl_name) like '%pi men c%' or lower(hostname) like '%pi men%'", "format": "json"}`
- **Retrieved (UTC):** 2026-12-21T19:03:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0008_sync.bin` · 262 bytes · `unknown`
- **SHA-256:** `a2bb07e9c4dd59e104109d1a0df13ea0524939954e7dfd4899b14e25a9a5e0ae`
- **Excerpt from the raw response:** `[ {"pl_name": "pi Men c", "hostname": "HD 39091", "ra": 84.2992798, "dec": -80.4646041, "pl_orbper": 6.26782300000, "pl_rade": 2.10728837, "pl_trandep": 0.02675900, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)", "discoverymethod": "Transit"} ]`
- **Interpretation (why this is evidence):** The NASA Exoplanet Archive `pscomppars` table is the composite catalogue of confirmed exoplanets. A matching row establishes that the name belongs to a known planet and supplies the host, sky position, period, radius, transit depth, discovery facility and discovery method; zero rows are recorded as negative evidence.
- **Caveats:** `pscomppars` holds one literature-composite row per confirmed planet and changes as new analyses are published. The query is a case-insensitive substring match on pl_name/hostname, so it can also return other planets in the same system or similarly named objects (returned names are listed verbatim, with an exact-name flag).
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_rade%2Cpl_trandep%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+lower%28pl_name%29+like+%27%25pi+men+c%25%27+or+lower%28hostname%29+like+%27%25pi+men%25%27&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c>

### EV-LIT-0009 — arXiv exact query all:"(433) Eros" (max_results=10, sortBy=relevance) returned 10 entries; top titles: The Surface Roughness of (433) Eros as Measured by Thermal-Infrared Beaming; 1620 Geographos and 433 Eros: Shaped by Planetary Tides?; Capillary Action in a Crack on the Surface of Asteroids with an Application to 433 Eros.

- **Source:** arXiv API — arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html
- **Citations for this data/source:** [arXiv API](https://export.arxiv.org/api/query)
- **Landing page:** <https://arxiv.org/>
- **Exact query / download URL:** <https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=relevance>
- **Query parameters:** `{"search_query": "all:\"(433) Eros\"", "start": 0, "max_results": 10, "sortBy": "relevance"}`
- **Retrieved (UTC):** 2026-12-21T19:03:33Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0009_query.xml` · 23,541 bytes · `application/atom+xml; charset=utf-8`
- **SHA-256:** `71ac2cad65b8c90f6c5beca7862f4510183b99c9fb14fe5262e428f408103373`
- **Excerpt from the raw response:** `<?xml version='1.0' encoding='UTF-8'?> <feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom"> <id>https://arxiv.org/api/P3wvQL3bMb+2D4O6gS412QkwRjU</id> <title>arXiv Query: search_query=all:"(433) Eros"&amp;id_list=&amp;start=0&amp;max_results=10</title> <updated>2026-12-21T18:49:19Z</updated> <link href="https://arxiv.org/api/query?search_query=all:%22(433)+Eros%22&amp;start=0&amp;max_results=10&amp;id_list=" type="application/atom+xml"/> <opensearch:itemsPerPage>10</opensearch:itemsPerPage> <opensearch:t…`
- **Interpretation (why this is evidence):** This raw Atom XML feed is the complete response to the arXiv query all:"(433) Eros"; it is the sole basis for the arXiv counts, titles, abstracts/summaries, authors and identifiers attributed to arXiv for '(433) Eros'.
- **Caveats:** arXiv `all:` phrase search covers title, abstract, authors and comments metadata, not the full text of the PDFs, and arXiv is not the complete literature. Entries are relevance-sorted by arXiv, not by this pipeline.
- **Links:** <https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=relevance> · <https://arxiv.org/search/?query=(433)+Eros&searchtype=all>

### EV-LIT-0010 — OpenAlex search '(433) Eros' (per-page=10) attempt 1/3 returned 10 works; top titles: The geology of 433 Eros; Thermal properties of 433 Eros; Evaluation of the Dynamic Environment of an Asteroid: Applications to 433 Eros.

- **Source:** OpenAlex — OpenAlex (OurResearch), https://openalex.org/
- **Citations for this data/source:** [OpenAlex](https://api.openalex.org/works)
- **Landing page:** <https://openalex.org/>
- **Exact query / download URL:** <https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index>
- **Query parameters:** `{"search": "(433) Eros", "per-page": 10, "select": "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"}`
- **Retrieved (UTC):** 2026-12-21T19:03:34Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0010_works.bin` · 134,420 bytes · `unknown`
- **SHA-256:** `3d7266844fda68ad8c8dab787560bbdb57c8b871c7a386c2a7d6335907c5d7ad`
- **Excerpt from the raw response:** `{"meta": {"notice": "No API key, so this request shares one free daily budget ($0.10) with everyone on your network's IP address. Get a free key with its own $1/day at https://openalex.org/settings/api and add api_key=YOUR_KEY to your requests. An AI agent can get one for its user in one call: POST https://api.openalex.org/api-keys with {\"email\": \"<your user's email>\"}; we email them a link, and the key works once they click it. Docs for agents: https://help.openalex.org/llms.txt", "count": 26796, "db_response_time_ms": 81, "page": 1, "per_page": 10, "groups_count": null, "x_query": {"oql…`
- **Interpretation (why this is evidence):** This raw OpenAlex JSON is the complete response to the works search for the exact string; it is the sole basis for the OpenAlex counts, titles, reconstructed abstracts, authors, years and DOIs attributed to OpenAlex for '(433) Eros'.
- **Caveats:** OpenAlex `search` covers title, abstract and full-text indices: a hit may mention the object only in the full text, which this check does not see, and ambiguous names can return unrelated works. Abstracts are reconstructed from abstract_inverted_index and are absent for some works. Without an API key the shared free daily budget can return HTTP 429 (waits of 5 s and 15 s are tried before giving up).
- **Links:** <https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index> · <https://openalex.org/works?search=(433)%20Eros>

### EV-LIT-0011 — Crossref query.bibliographic '(433) Eros' (rows=10) attempt 1/2 returned 10 items; top titles: Asteroid (433) Eros; Asteroid (433) Eros; (433) Eros.

- **Source:** Crossref REST API — Crossref, https://www.crossref.org/
- **Citations for this data/source:** [Crossref REST API](https://api.crossref.org/works)
- **Landing page:** <https://www.crossref.org/>
- **Exact query / download URL:** <https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype>
- **Query parameters:** `{"query.bibliographic": "(433) Eros", "rows": 10, "select": "DOI,title,author,issued,container-title,type"}`
- **Retrieved (UTC):** 2026-12-21T19:03:35Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0011_works.bin` · 2,890 bytes · `unknown`
- **SHA-256:** `27e741ddc9fe905a9f84a4ab08b8b658f1637120c6c7a98b88d932fd22ab39a2`
- **Excerpt from the raw response:** `{"status":"ok","message-type":"work-list","message-version":"1.0.0","message":{"facets":{},"total-results":185079,"items":[{"DOI":"10.1007\/978-3-662-65093-6_300108","title":["Asteroid (433) Eros"],"issued":{"date-parts":[[2023]]},"container-title":["Encyclopedia of Astrobiology"],"type":"book-chapter"},{"DOI":"10.1007\/978-3-662-44185-5_100074","title":["Asteroid (433) Eros"],"issued":{"date-parts":[[2015]]},"container-title":["Encyclopedia of Astrobiology"],"type":"book-chapter"},{"DOI":"10.1007\/978-3-540-29925-7_434","title":["(433) Eros"],"issued":{"date-parts":[[2003]]},"container-title…`
- **Interpretation (why this is evidence):** This raw Crossref JSON is the complete response to the bibliographic query; it is the sole basis for the Crossref counts, titles, authors, years, venues and DOIs attributed to Crossref for '(433) Eros'.
- **Caveats:** Crossref `query.bibliographic` is a fuzzy bibliographic search over DOI metadata, not an exact phrase search: it returns a ranked list even for strings that occur in no title, so hits must be filtered with the name/alias match flags. The selected fields exclude abstracts, so Crossref-only works have no abstract. Crossref can return HTTP 429 from shared IPs; at most one retry is attempted and a 429 is recorded as a caveat, never as zero results.
- **Links:** <https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype> · <https://api.crossref.org/works?query.bibliographic=(433)+Eros>

### EV-LIT-0012 — JPL SBDB lookup for designation '433' returns object '433 Eros (A898 PA)' (orbit class Amor [AMO], NEO=True, PHA=False, H = 10.40, diameter = 16.84 km).

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "433", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T19:03:35Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0012_sbdb.api` · 12,074 bytes · `unknown`
- **SHA-256:** `e91c7744662792f1d058f064eaa1dc620d22922076e88cbd1e9607ebb5e7716b`
- **Excerpt from the raw response:** `{"designation": "433", "fullname": "433 Eros (A898 PA)", "shortname": "433 Eros", "orbit_class": "Amor", "orbit_class_code": "AMO", "neo": true, "pha": false, "spkid": "20000433", "orbit_id": "659", "H": "10.40", "H_units": null, "H_sigma": null, "diameter": "16.84", "diameter_units": "km", "diameter_sigma": "0.06"}`
- **Interpretation (why this is evidence):** The JPL Small-Body Database is an authoritative catalogue of Solar System objects: a successful lookup confirms that the designation belongs to a known asteroid and supplies its orbit class, absolute magnitude H and diameter. This is a catalogue prior, not a literature prior.
- **Caveats:** SBDB physical parameters are compiled from the literature and may be absent or model-dependent (diameter, H); the lookup confirms prior identification of the object, not what has been published about it.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1> · <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433>

### EV-LIT-0013 — MPC get-obs returns 21303 OBS80 astrometric observations for designation '433', spanning 1893-10-29 to 2026-09-19 (375 observatory codes; observation lines not reproduced here).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["433"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T19:03:50Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0013_get-obs.bin` · 1,746,932 bytes · `unknown`
- **SHA-256:** `c688da69568413c541fb619e546009b92a98c7aca18578a399210db35a9599ac`
- **Excerpt from the raw response:** `{"n_observations": 21303, "n_dated": 21303, "n_unparsed_dates": 0, "earliest_date": "1893-10-29", "latest_date": "2026-09-19", "n_observatory_codes": 375}`
- **Interpretation (why this is evidence):** The Minor Planet Center's get-obs archive is the authoritative record of astrometric observations of Solar System objects. A non-empty record confirms the designation belongs to a known, observed object; only the count, date span and number of observatory codes are reported (never the full list of observation lines).
- **Caveats:** MPC observations come from many stations with heterogeneous astrometric quality; the count and date span confirm prior identification but say nothing about orbit quality or physical properties. The raw response (OBS80 lines for every observation) is large and is stored byte-exact as evidence.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs> · <https://www.minorplanetcenter.net/db_search/show_object?object_id=433>

### EV-LIT-0014 — arXiv exact query all:"AstroScout-99999 b" (max_results=10, sortBy=relevance) returned 0 entries (HTTP 200, status empty).

- **Source:** arXiv API — arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html
- **Citations for this data/source:** [arXiv API](https://export.arxiv.org/api/query)
- **Landing page:** <https://arxiv.org/>
- **Exact query / download URL:** <https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance>
- **Query parameters:** `{"search_query": "all:\"AstroScout-99999 b\"", "start": 0, "max_results": 10, "sortBy": "relevance"}`
- **Retrieved (UTC):** 2026-12-21T19:03:53Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0014_query.xml` · 726 bytes · `application/atom+xml; charset=utf-8`
- **SHA-256:** `c63627f0b9eaca3dbe6903c8458e43ddb815b7fcef5c499b3d3f71e7bdaef4ad`
- **Excerpt from the raw response:** `<?xml version='1.0' encoding='UTF-8'?> <feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom"> <id>https://arxiv.org/api/lqsmz2zvLXqiD4Y+uiIvAdZHjmY</id> <title>arXiv Query: search_query=all:"AstroScout-99999 b"&amp;id_list=&amp;start=0&amp;max_results=10</title> <updated>2026-12-21T18:49:26Z</updated> <link href="https://arxiv.org/api/query?search_query=all:%22AstroScout-99999+b%22&amp;start=0&amp;max_results=10&amp;id_list=" type="application/atom+xml"/> <opensearch:itemsPerPage>10</opensearch:itemsPerPag…`
- **Interpretation (why this is evidence):** This raw Atom XML feed is the complete response to the arXiv query all:"AstroScout-99999 b"; it is the sole basis for the arXiv counts, titles, abstracts/summaries, authors and identifiers attributed to arXiv for 'AstroScout-99999 b'.
- **Caveats:** arXiv `all:` phrase search covers title, abstract, authors and comments metadata, not the full text of the PDFs, and arXiv is not the complete literature. Entries are relevance-sorted by arXiv, not by this pipeline.
- **Links:** <https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance> · <https://arxiv.org/search/?query=AstroScout-99999+b&searchtype=all>

### EV-LIT-0015 — arXiv fallback query all:"AstroScout-99999" (max_results=10, sortBy=relevance) returned 0 entries (HTTP 200, status empty).

- **Source:** arXiv API — arXiv (Cornell University), API: https://info.arxiv.org/help/api/index.html
- **Citations for this data/source:** [arXiv API](https://export.arxiv.org/api/query)
- **Landing page:** <https://arxiv.org/>
- **Exact query / download URL:** <https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999%22&start=0&max_results=10&sortBy=relevance>
- **Query parameters:** `{"search_query": "all:\"AstroScout-99999\"", "start": 0, "max_results": 10, "sortBy": "relevance"}`
- **Retrieved (UTC):** 2026-12-21T19:03:57Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0015_query.xml` · 722 bytes · `application/atom+xml; charset=utf-8`
- **SHA-256:** `4e35a345d69d0b1bbf6bf1bce27caff27d3265b4bc17c2895db89003a5ee790c`
- **Excerpt from the raw response:** `<?xml version='1.0' encoding='UTF-8'?> <feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom"> <id>https://arxiv.org/api/UOyn87S/DuwMD42DhFnI+R9IgVA</id> <title>arXiv Query: search_query=all:"AstroScout-99999"&amp;id_list=&amp;start=0&amp;max_results=10</title> <updated>2026-12-21T18:59:48Z</updated> <link href="https://arxiv.org/api/query?search_query=all:%22AstroScout-99999%22&amp;start=0&amp;max_results=10&amp;id_list=" type="application/atom+xml"/> <opensearch:itemsPerPage>10</opensearch:itemsPerPage> <…`
- **Interpretation (why this is evidence):** This raw Atom XML feed is the complete response to the arXiv query all:"AstroScout-99999"; it is the sole basis for the arXiv counts, titles, abstracts/summaries, authors and identifiers attributed to arXiv for 'AstroScout-99999 b'.
- **Caveats:** arXiv `all:` phrase search covers title, abstract, authors and comments metadata, not the full text of the PDFs, and arXiv is not the complete literature. Entries are relevance-sorted by arXiv, not by this pipeline.
- **Links:** <https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999%22&start=0&max_results=10&sortBy=relevance> · <https://arxiv.org/search/?query=AstroScout-99999+b&searchtype=all>

### EV-LIT-0016 — OpenAlex search 'AstroScout-99999 b' (per-page=10) attempt 1/3 returned 0 works (zero results).

- **Source:** OpenAlex — OpenAlex (OurResearch), https://openalex.org/
- **Citations for this data/source:** [OpenAlex](https://api.openalex.org/works)
- **Landing page:** <https://openalex.org/>
- **Exact query / download URL:** <https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index>
- **Query parameters:** `{"search": "AstroScout-99999 b", "per-page": 10, "select": "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index"}`
- **Retrieved (UTC):** 2026-12-21T19:03:57Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0016_works.bin` · 1,070 bytes · `unknown`
- **SHA-256:** `4b070f62d41c9c27018f7796da9e40ddfd52361bf41296272a919519bef80723`
- **Excerpt from the raw response:** `{"meta": {"notice": "No API key, so this request shares one free daily budget ($0.10) with everyone on your network's IP address. Get a free key with its own $1/day at https://openalex.org/settings/api and add api_key=YOUR_KEY to your requests. An AI agent can get one for its user in one call: POST https://api.openalex.org/api-keys with {\"email\": \"<your user's email>\"}; we email them a link, and the key works once they click it. Docs for agents: https://help.openalex.org/llms.txt", "count": 0, "db_response_time_ms": 46, "page": 1, "per_page": 10, "groups_count": null, "x_query": {"oql": "…`
- **Interpretation (why this is evidence):** This raw OpenAlex JSON is the complete response to the works search for the exact string; it is the sole basis for the OpenAlex counts, titles, reconstructed abstracts, authors, years and DOIs attributed to OpenAlex for 'AstroScout-99999 b'.
- **Caveats:** OpenAlex `search` covers title, abstract and full-text indices: a hit may mention the object only in the full text, which this check does not see, and ambiguous names can return unrelated works. Abstracts are reconstructed from abstract_inverted_index and are absent for some works. Without an API key the shared free daily budget can return HTTP 429 (waits of 5 s and 15 s are tried before giving up).
- **Links:** <https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index> · <https://openalex.org/works?search=AstroScout-99999%20b>

### EV-LIT-0017 — Crossref query.bibliographic 'AstroScout-99999 b' (rows=10) attempt 1/2 returned 10 items; top titles: 10.14270/IJCE2013.2.4.c345; 10.1538/expanim.63.357; 10.2354/psj..

- **Source:** Crossref REST API — Crossref, https://www.crossref.org/
- **Citations for this data/source:** [Crossref REST API](https://api.crossref.org/works)
- **Landing page:** <https://www.crossref.org/>
- **Exact query / download URL:** <https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype>
- **Query parameters:** `{"query.bibliographic": "AstroScout-99999 b", "rows": 10, "select": "DOI,title,author,issued,container-title,type"}`
- **Retrieved (UTC):** 2026-12-21T19:03:58Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/literature_prior/20261221T190315Z/evidence_raw/EV-LIT-0017_works.bin` · 2,962 bytes · `unknown`
- **SHA-256:** `9f8c7f9a920f3379241d4bc0a2e5d19414940cec427eb96b22c578b261617bf0`
- **Excerpt from the raw response:** `{"status":"ok","message-type":"work-list","message-version":"1.0.0","message":{"facets":{},"total-results":70,"items":[{"DOI":"10.14270\/ijce2013.2.4.c345","title":["10.14270\/IJCE2013.2.4.c345"],"issued":{"date-parts":[[2013]]},"container-title":["International Journal of Comprehensive Engineering"],"type":"journal-article"},{"DOI":"10.1538\/expanim.63.357","title":["10.1538\/expanim.63.357"],"author":[{"given":"xxxxxxxxxx","family":"xxxxxxxxxx","sequence":"first","affiliation":[],"role":[{"role":"author","vocabulary":"crossref"}]}],"issued":{"date-parts":[[2014]]},"container-title":["Experi…`
- **Interpretation (why this is evidence):** This raw Crossref JSON is the complete response to the bibliographic query; it is the sole basis for the Crossref counts, titles, authors, years, venues and DOIs attributed to Crossref for 'AstroScout-99999 b'.
- **Caveats:** Crossref `query.bibliographic` is a fuzzy bibliographic search over DOI metadata, not an exact phrase search: it returns a ranked list even for strings that occur in no title, so hits must be filtered with the name/alias match flags. The selected fields exclude abstracts, so Crossref-only works have no abstract. Crossref can return HTTP 429 from shared IPs; at most one retry is attempted and a 429 is recorded as a caveat, never as zero results.
- **Links:** <https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b&rows=10&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ccontainer-title%2Ctype> · <https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b>
