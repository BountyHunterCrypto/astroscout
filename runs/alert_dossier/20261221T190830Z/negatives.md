# Negative-evidence registry — alert_dossier

Run directory: `runs/alert_dossier/20261221T190830Z` · 1 non-detection(s) · generated 2026-12-21T19:08:47Z

Each item records a search that returned **zero** results, with its exact query URL, search centre/radius, a byte-exact copy of the raw empty response (in `negatives_raw/`) and its SHA-256, plus a completeness note stating what the non-detection does and does not imply.

## Summary table

| ID | Catalogue | Search centre (RA, Dec) | Radius (arcsec) | Non-detection | Source / query link | Retrieved (UTC) |
| --- | --- | --- | --- | --- | --- | --- |
| NEG-ALERT-0001 | NASA Exoplanet Archive (pscomppars, confirmed planets) | 137.3145254741, 1.2995094105 | 15 | Is the search centre within 15 arcsec of a known confirmed exoplanet host star? | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T19:08:41Z |

## Full negative-evidence records

### NEG-ALERT-0001 — NASA Exoplanet Archive (pscomppars, confirmed planets): Is the search centre within 15 arcsec of a known confirmed exoplanet host star?

- **Catalogue / source:** NASA Exoplanet Archive (https://exoplanetarchive.ipac.caltech.edu/)
- **Citations:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Search centre:** RA 137.3145254741, Dec 1.2995094105 (ICRS) · radius 15 arcsec
- **Epoch / date of search:** 2026-12-21 08:36:39.205 UTC (alert midpointMjdTai; TAI - UTC = 37.000 s)
- **Results returned:** 0
- **Exact query URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))"}`
- **Retrieved (UTC):** 2026-12-21T19:08:41Z
- **Raw empty response:** `runs/alert_dossier/20261221T190830Z/negatives_raw/NEG-ALERT-0001_nea_pscomppars.json` · 4 bytes · SHA-256 `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt:** `[]`
- **Completeness note (what this non-detection implies):** pscomppars contains only confirmed planets with published composite parameters; unconfirmed candidates (TESS TOI, Kepler KOI) and hosts not yet in the archive are not included, and the stored coordinates are host-star positions. A non-detection means this position is not a known confirmed-planet system in the archive.
- **Interpretation:** No confirmed exoplanet host within the search radius: the alert position is not coincident with a known confirmed planet host in the NASA Exoplanet Archive (pscomppars).
- **Caveats:** The archive is updated as planets are confirmed; the cone is only a few arcseconds wide, so wide-separation companions and chance alignments are not probed.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/>
