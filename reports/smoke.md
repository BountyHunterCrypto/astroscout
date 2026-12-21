# Smoke test

**Project:** `smoke` · **Run:** `runs/smoke/test` · **Generated (UTC):** 2026-12-21T08:02:47Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

Everything worked.

## Findings at a glance

| A | B |
| --- | --- |
| 1 | 2 |

## Limitations and caveats

- just a test

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Fink/LSST Solar System Object light curves](https://api.lsst.fink-portal.org/api/v1/sso)** — Fink/LSST SSO endpoint; Rubin Solar System Processing · API: `https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=<designation>&output-format=json`
- **[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)** — NOIRLab Astro Data Lab (Legacy Survey DR10 tables) · API: `https://datalab.noirlab.edu/tap/sync`
  - *Note:* TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.
- **[Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2)** — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction' · DOI: [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) · API: `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2`
  - *Note:* VizieR ASU query parameters: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=<arcsec>, -out=<columns>, -out.max=<n>; response is TSV with '#' comment headers.
- **[Minor Planet Center (IAU)](https://www.minorplanetcenter.net/)** — Minor Planet Center (IAU), https://www.minorplanetcenter.net/ · API: `https://data.minorplanetcenter.net/api/get-obs`
  - *Note:* The get-obs endpoint takes a GET request with a JSON body and Content-Type: application/json: {'desigs': ['<name or number>'], 'output_format': ['OBS80']}. A plain POST returns 405.
- **[JPL Horizons ephemeris system and API](https://ssd.jpl.nasa.gov/horizons/)** — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API · API: `https://ssd.jpl.nasa.gov/api/horizons.api`
  - *Note:* Use format=json; the ephemeris table sits between $$SOE and $$EOE in result. COMMAND='433' for asteroid 433; CENTER='500@399' for geocentric.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/smoke/test/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.


## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-SMOKE-0001 — Exoplanet Archive ps rows for WASP-39 b and Pi Men b

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep+from+pscomppars+where+pl_name+in+%28%27WASP-39+b%27%2C%27HAT-P-7+b%27%29&format=json>
- **Retrieved (UTC):** 2026-12-21T07:59:47Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0001_sync.bin` · 285 bytes · `unknown`
- **SHA-256:** `cf9b1275f8ff954ecc33f14508a5e28e5994a908acedbd568675361f268e3d87`
- **Excerpt from the raw response:** `[{"pl_name": "HAT-P-7 b", "hostname": "HAT-P-7", "ra": 292.24719, "dec": 47.9695429, "pl_orbper": 2.20474, "pl_trandep": 0.6}, {"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.0552941, "pl_trandep": 2.34348052}]`
- **Interpretation (why this is evidence):** test
- **Caveats:** test
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep+from+pscomppars+where+pl_name+in+%28%27WASP-39+b%27%2C%27HAT-P-7+b%27%29&format=json>

### EV-SMOKE-0002 — Gaia DR3 row

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+1+source_id%2C+ra%2C+dec%2C+parallax%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+source_id%3D5853498713190525696>
- **Retrieved (UTC):** 2026-12-21T07:59:59Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0002_sync.bin` · 1,062 bytes · `unknown`
- **SHA-256:** `6f9ec5e24a611a30a5f9c27ca0d5cd8de264c2147c694bbb12d51a6958e190c7`
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+1+source_id%2C+ra%2C+dec%2C+parallax%2C+ruwe+FROM+gaiadr3.gaia_source+WHERE+source_id%3D5853498713190525696>

### EV-SMOKE-0003 — Legacy tractor row

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+1+ra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_z+from+ls_dr10.tractor+where+ra+between+180.0+and+180.05+and+dec+between+0.0+and+0.05>
- **Retrieved (UTC):** 2026-12-21T08:02:15Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0003_sync.bin` · 1,602 bytes · `unknown`
- **SHA-256:** `810f35c7758c0b4d2b79b10031dc5e7453562f6891fe9bbf41636394f5783b78`
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+1+ra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_z+from+ls_dr10.tractor+where+ra+between+180.0+and+180.05+and+dec+between+0.0+and+0.05>

### EV-SMOKE-0004 — Hipparcos cone

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.3266+-3.4445&-c.rs=60&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Retrieved (UTC):** 2026-12-21T08:02:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0004_asu-tsv.bin` · 2,127 bytes · `unknown`
- **SHA-256:** `c75f5fb3142ccb976bf4191490b23764caee87b837f21aea239c2052a3264bb9`
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.3266+-3.4445&-c.rs=60&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>

### EV-SMOKE-0005 — Horizons 433

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272024-01-01%27&STOP_TIME=%272024-01-03%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27>
- **Retrieved (UTC):** 2026-12-21T08:02:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0005_horizons.api` · 7,061 bytes · `unknown`
- **SHA-256:** `4eedb2ddd1dcfe26f8deb6cc80d004a89d25a39259a6655c8c49e5a4526241ca`
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272024-01-01%27&STOP_TIME=%272024-01-03%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27>

### EV-SMOKE-0006 — MPC obs

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Retrieved (UTC):** 2026-12-21T08:02:21Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0006_get-obs.bin` · 679,387 bytes · `unknown`
- **SHA-256:** `2ba7528e7aee4a5be8145872dbfcbfdcef0c3281573cc5cf04568a40c7a5506b`
- **Links:** <https://data.minorplanetcenter.net/api/get-obs>

### EV-SMOKE-0007 — Fink SSO lightcurve

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015+QM18&output-format=json>
- **Retrieved (UTC):** 2026-12-21T08:02:46Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/smoke/test/evidence_raw/EV-SMOKE-0007_sso.bin` · 47,121 bytes · `unknown`
- **SHA-256:** `568350242406f9137715dc09d7e58582aef95c412274a2572927e33e1b84b760`
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015+QM18&output-format=json>
