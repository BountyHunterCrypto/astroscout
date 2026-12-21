# Evidence register — literature_prior

Run directory: `runs/literature_prior/20261221T190315Z` · 17 evidence items · generated 2026-12-21T19:03:59Z

Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.

## Summary table

| ID | Claim | Source / query link | Retrieved (UTC) | SHA-256 (short) |
| --- | --- | --- | --- | --- |
| EV-LIT-0001 | arXiv exact query all:"WASP-39 b" (max_results=10, sortBy=relevance) returned 10 entries; top titles: Inhomogeneous ter… | [arXiv API](https://export.arxiv.org/api/query?search_query=all%3A%22WASP-39+b%22&start=0&max_results=10&sortBy=relevan… | 2026-12-21T19:03:16Z | f78f01907192 |
| EV-LIT-0002 | OpenAlex search 'WASP-39 b' (per-page=10) attempt 1/3 returned 10 works; top titles: Inhomogeneous terminators on the e… | [OpenAlex](https://api.openalex.org/works?search=WASP-39+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Caut… | 2026-12-21T19:03:16Z | f645c73d360a |
| EV-LIT-0003 | Crossref query.bibliographic 'WASP-39 b' (rows=10) attempt 1/2 returned 10 items; top titles: Wasp Allegory; Characteri… | [Crossref REST API](https://api.crossref.org/works?query.bibliographic=WASP-39+b&rows=10&select=DOI%2Ctitle%2Cauthor%2C… | 2026-12-21T19:03:18Z | 8f7d83077ca1 |
| EV-LIT-0004 | NASA Exoplanet Archive pscomppars returns 1 row(s) for the name/host substring query on 'WASP-39 b': WASP-39 b. | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T19:03:19Z | 3cf0518ba0e1 |
| EV-LIT-0005 | arXiv exact query all:"pi Men c" (max_results=10, sortBy=relevance) returned 7 entries; top titles: A 20-Second Cadence… | [arXiv API](https://export.arxiv.org/api/query?search_query=all%3A%22pi+Men+c%22&start=0&max_results=10&sortBy=relevanc… | 2026-12-21T19:03:22Z | cd756a1951c4 |
| EV-LIT-0006 | OpenAlex search 'pi Men c' (per-page=10) attempt 1/3 returned 10 works; top titles: Pi Men c: TESS data; Pi Men c: The … | [OpenAlex](https://api.openalex.org/works?search=pi+Men+c&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauth… | 2026-12-21T19:03:23Z | f9d9583ecacc |
| EV-LIT-0007 | Crossref query.bibliographic 'pi Men c' (rows=10) attempt 1/2 returned 10 items; top titles: What motivates stunt men?;… | [Crossref REST API](https://api.crossref.org/works?query.bibliographic=pi+Men+c&rows=10&select=DOI%2Ctitle%2Cauthor%2Ci… | 2026-12-21T19:03:24Z | 188a75d60f99 |
| EV-LIT-0008 | NASA Exoplanet Archive pscomppars returns 1 row(s) for the name/host substring query on 'pi Men c': pi Men c. | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T19:03:30Z | a2bb07e9c4dd |
| EV-LIT-0009 | arXiv exact query all:"(433) Eros" (max_results=10, sortBy=relevance) returned 10 entries; top titles: The Surface Roug… | [arXiv API](https://export.arxiv.org/api/query?search_query=all%3A%22%28433%29+Eros%22&start=0&max_results=10&sortBy=re… | 2026-12-21T19:03:33Z | 71ac2cad65b8 |
| EV-LIT-0010 | OpenAlex search '(433) Eros' (per-page=10) attempt 1/3 returned 10 works; top titles: The geology of 433 Eros; Thermal … | [OpenAlex](https://api.openalex.org/works?search=%28433%29+Eros&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%… | 2026-12-21T19:03:34Z | 3d7266844fda |
| EV-LIT-0011 | Crossref query.bibliographic '(433) Eros' (rows=10) attempt 1/2 returned 10 items; top titles: Asteroid (433) Eros; Ast… | [Crossref REST API](https://api.crossref.org/works?query.bibliographic=%28433%29+Eros&rows=10&select=DOI%2Ctitle%2Cauth… | 2026-12-21T19:03:35Z | 27e741ddc9fe |
| EV-LIT-0012 | JPL SBDB lookup for designation '433' returns object '433 Eros (A898 PA)' (orbit class Amor [AMO], NEO=True, PHA=False,… | [JPL Small-Body Database (SBDB) and API](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1) | 2026-12-21T19:03:35Z | e91c77446627 |
| EV-LIT-0013 | MPC get-obs returns 21303 OBS80 astrometric observations for designation '433', spanning 1893-10-29 to 2026-09-19 (375 … | [Minor Planet Center (IAU)](https://data.minorplanetcenter.net/api/get-obs) | 2026-12-21T19:03:50Z | c688da695684 |
| EV-LIT-0014 | arXiv exact query all:"AstroScout-99999 b" (max_results=10, sortBy=relevance) returned 0 entries (HTTP 200, status empt… | [arXiv API](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortB… | 2026-12-21T19:03:53Z | c63627f0b9ea |
| EV-LIT-0015 | arXiv fallback query all:"AstroScout-99999" (max_results=10, sortBy=relevance) returned 0 entries (HTTP 200, status emp… | [arXiv API](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999%22&start=0&max_results=10&sortBy=… | 2026-12-21T19:03:57Z | 4e35a345d69d |
| EV-LIT-0016 | OpenAlex search 'AstroScout-99999 b' (per-page=10) attempt 1/3 returned 0 works (zero results). | [OpenAlex](https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_y… | 2026-12-21T19:03:57Z | 4b070f62d41c |
| EV-LIT-0017 | Crossref query.bibliographic 'AstroScout-99999 b' (rows=10) attempt 1/2 returned 10 items; top titles: 10.14270/IJCE201… | [Crossref REST API](https://api.crossref.org/works?query.bibliographic=AstroScout-99999+b&rows=10&select=DOI%2Ctitle%2C… | 2026-12-21T19:03:58Z | 9f8c7f9a920f |

## Full evidence records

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
