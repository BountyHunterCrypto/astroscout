# Negative-evidence registry — literature_prior

Run directory: `runs/literature_prior/20261221T190315Z` · 2 non-detection(s) · generated 2026-12-21T19:03:58Z

Each item records a search that returned **zero** results, with its exact query URL, search centre/radius, a byte-exact copy of the raw empty response (in `negatives_raw/`) and its SHA-256, plus a completeness note stating what the non-detection does and does not imply.

## Summary table

| ID | Catalogue | Search centre (RA, Dec) | Radius (arcsec) | Non-detection | Source / query link | Retrieved (UTC) |
| --- | --- | --- | --- | --- | --- | --- |
| NEG-LIT-0001 | arXiv (metadata search) | — | — | No prior work retrieved from arXiv for 'AstroScout-99999 b' (negative control) | [arXiv API](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortB… | 2026-12-21T19:03:53Z |
| NEG-LIT-0002 | OpenAlex (works search) | — | — | No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (negative control) | [OpenAlex](https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_y… | 2026-12-21T19:03:57Z |

## Full negative-evidence records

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
