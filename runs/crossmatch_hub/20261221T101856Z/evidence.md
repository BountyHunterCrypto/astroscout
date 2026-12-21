# Evidence register — crossmatch_hub

Run directory: `runs/crossmatch_hub/20261221T101856Z` · 17 evidence items · generated 2026-12-21T14:53:25Z

Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.

## Summary table

| ID | Claim | Source / query link | Retrieved (UTC) | SHA-256 (short) |
| --- | --- | --- | --- | --- |
| EV-HUB-0001 | NASA Exoplanet Archive pscomppars returns 1 confirmed-planet row(s) within 20 arcsec of WASP-39 b (RA 217.326648, Dec -… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T10:09:50Z | 1eaf2a5d0ec8 |
| EV-HUB-0002 | Gaia DR3 returns 1 source(s) within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499); nearest source_id 3643098875… | [Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELE… | 2026-12-21T10:09:53Z | 44f5ab7a2f55 |
| EV-HUB-0003 | Hipparcos-2 (VizieR I/311/hip2) returns no star within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499) (HTTP 200,… | [Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%… | 2026-12-21T10:09:54Z | 1e5afadffd85 |
| EV-HUB-0004 | Legacy Survey DR10 Tractor (Data Lab TAP) returns 18 source(s) in the box around WASP-39 b (RA 217.326648, Dec -3.44449… | [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top… | 2026-12-21T10:11:01Z | 47f48b326712 |
| EV-HUB-0005 | Fink/LSST conesearch returns no alert rows within 60 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499) (HTTP 200, empt… | [Fink/LSST public API](https://api.lsst.fink-portal.org/api/v1/conesearch?ra=217.3266477&dec=-3.4444994&radius=60.0&n=2… | 2026-12-21T10:11:02Z | 4f53cda18c2b |
| EV-HUB-0006 | MAST CAOM (Mast.Caom.Cone, radius 20 arcsec) returns 777 observation(s) whose footprint overlaps WASP-39 b (RA 217.3266… | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0/invoke) | 2026-12-21T10:12:54Z | bef73ebe2b15 |
| EV-HUB-0007 | JPL SBDB resolves '433' to 433 Eros (A898 PA) (Amor-class, NEO=True, PHA=False): H = 10.40, diameter = 16.84 km, albedo… | [JPL Small-Body Database (SBDB) and API](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1) | 2026-12-21T10:12:55Z | 5766bb53fb3c |
| EV-HUB-0008 | JPL Horizons predicts 433 Eros at RA 18 25 30.51, Dec -25 04 42.1 (ICRF, geocentric) on 2026-Dec-01 00:00 UT: delta = 2… | [JPL Horizons ephemeris system and API](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DAT… | 2026-12-21T10:12:55Z | de96258475b3 |
| EV-HUB-0009 | MPC get-obs returns 21,303 OBS80 observation line(s) for 433 (433 Eros), spanning 1893 10 29.4132 to 2026 09 19.038792 … | [Minor Planet Center (IAU)](https://data.minorplanetcenter.net/api/get-obs) | 2026-12-21T10:13:00Z | c688da695684 |
| EV-HUB-0010 | Fink /api/v1/sso query for n_or_d='433' failed | [Fink/LSST Solar System Object light curves](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json) | 2026-12-21T10:13:01Z | e40e926f0dd9 |
| EV-HUB-0011 | Fink /api/v1/sso for n_or_d='Eros' returns an empty list (0 Rubin SSO detections) for 433 Eros. | [Fink/LSST Solar System Object light curves](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=Eros&output-format=json) | 2026-12-21T10:13:02Z | 4f53cda18c2b |
| EV-HUB-0012 | NASA Exoplanet Archive pscomppars returns no confirmed-planet row within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T10:13:03Z | 3fbbd4c6d761 |
| EV-HUB-0013 | Gaia DR3 returns 10 source(s) within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361); nearest source_id 407716923… | [Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELE… | 2026-12-21T10:13:06Z | 139b7882bd76 |
| EV-HUB-0014 | Hipparcos-2 (VizieR I/311/hip2) returns no star within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361) (HTTP 200,… | [Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%… | 2026-12-21T10:13:07Z | dd9e8c1efc84 |
| EV-HUB-0015 | Legacy Survey DR10 Tractor (Data Lab TAP) returns 0 source(s) in the box around 433 Eros (RA 276.377125, Dec -25.078361… | [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top… | 2026-12-21T10:14:03Z | 45908416c88e |
| EV-HUB-0016 | Fink/LSST conesearch returns no alert rows within 60 arcsec of 433 Eros (RA 276.377125, Dec -25.078361) (HTTP 200, empt… | [Fink/LSST public API](https://api.lsst.fink-portal.org/api/v1/conesearch?ra=276.37712500000004&dec=-25.07836111111111&… | 2026-12-21T10:14:04Z | 4f53cda18c2b |
| EV-HUB-0017 | MAST CAOM (Mast.Caom.Cone, radius 20 arcsec) returns 9 observation(s) whose footprint overlaps 433 Eros (RA 276.377125,… | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0/invoke) | 2026-12-21T10:16:46Z | 3fbd68490e29 |

## Full evidence records

### EV-HUB-0001 — NASA Exoplanet Archive pscomppars returns 1 confirmed-planet row(s) within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499); nearest WASP-39 b (host WASP-39) at 0.000 arcsec.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T10:09:50Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0001_sync.bin` · 246 bytes · `unknown`
- **SHA-256:** `1eaf2a5d0ec862c7c01cf0960e555bee7e246c73030100038fb071b94e888cc2`
- **Excerpt from the raw response:** `[{"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": 217.3266477, "dec": -3.4444994, "pl_orbper": 4.0552941, "pl_trandep": 2.34348052, "pl_trandur": 2.8032, "pl_rade": 14.336311, "discoverymethod": "Transit", "sy_vmag": 12.095}]`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite parameters. A positional match identifies the system and supplies planet parameters for the dossier; it is a cross-reference, not a new detection.
- **Caveats:** Coordinates in pscomppars are the host star's position, not the planet's; parameters are literature composites and change as new analyses appear.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b>

### EV-HUB-0002 — Gaia DR3 returns 1 source(s) within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499); nearest source_id 3643098875168270592 at 0.009 arcsec (G = 11.88, RUWE = 1.059, parallax = 4.643 mas).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29>
- **Query parameters:** `{"ADQL": "SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T10:09:53Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0002_sync.bin` · 2,150 bytes · `unknown`
- **SHA-256:** `44f5ab7a2f5597578d222f5394717fa9d2382a5a37a420cd55c990225da407fa`
- **Excerpt from the raw response:** `[{"source_id": 3643098875168270592, "ra": 217.32664509187305, "dec": -3.4444993012145813, "parallax": 4.643469078192418, "parallax_error": 0.014352859, "pmra": -19.040859819447252, "pmdec": 0.4372539555508002, "ruwe": 1.0594568, "phot_g_mean_mag": 11.880778, "bp_rp": 0.9642458}]`
- **Interpretation (why this is evidence):** Gaia DR3 supplies sub-milliarcsecond optical astrometry and quality indicators (RUWE, parallax, proper motion) for the nearest star(s). For an exoplanet host the nearest Gaia source should be the host star itself; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. For an asteroid cone the Gaia stars are line-of-sight field stars.
- **Caveats:** Gaia positions are at epoch J2016.0 and are not propagated to other epochs here. The query is capped at TOP 10 rows and is not ordered by distance, so in crowded fields the returned rows are an arbitrary subset: the count is a lower limit and the 'nearest' is the nearest among the returned rows.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HUB-0003 — Hipparcos-2 (VizieR I/311/hip2) returns no star within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499) (HTTP 200, empty table).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.326648+-3.444499&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "217.326648 -3.444499", "-c.rs": "20", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}`
- **Retrieved (UTC):** 2026-12-21T10:09:54Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0003_asu-tsv.bin` · 2,131 bytes · `unknown`
- **SHA-256:** `1e5afadffd85cf8cbe95e9d527712d7863fd89d3844817357eca6d153ed02596`
- **Excerpt from the raw response:** `VizieR ASU response with header comments only: zero data rows.`
- **Interpretation (why this is evidence):** Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25, 117,955 stars, complete to about V ~ 7-9). An empty result for a V ~ 12 exoplanet host is expected and is recorded as an honest non-match; it means the star is too faint for Hipparcos, not that the query failed.
- **Caveats:** Hipparcos is magnitude-limited and its positions refer to J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.326648+-3.444499&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2>

### EV-HUB-0004 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 18 source(s) in the box around WASP-39 b (RA 217.326648, Dec -3.444499); nearest within 20 arcsec is ls_id 10995442468783549 at 0.01 arcsec (type PSF, r = 12.01 mag, g = 12.49, ref_cat = GE).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+217.321082+and+217.332213%29%29+and+dec+between+-3.450055+and+-3.438944>
- **Query parameters:** `{"ADQL": "select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 217.321082 and 217.332213)) and dec between -3.450055 and -3.438944"}`
- **Retrieved (UTC):** 2026-12-21T10:11:01Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0004_sync.bin` · 8,804 bytes · `unknown`
- **SHA-256:** `47f48b326712b6b8edf7ca21c0bdce883673ebe624542de35e1f90b322fb648e`
- **Excerpt from the raw response:** `[{"brickid": 311080, "brickname": "2174m035", "objid": 1199, "ls_id": 10995442468783279, "ra": 217.3214146502476, "dec": -3.448452923291746, "type": "REX", "mag_g": 24.500364303588867, "mag_r": 23.99522590637207, "mag_i": 23.094892501831055, "mag_z": 23.198871612548828, "flux_r": 0.2522956430912018, "ref_cat": "", "ref_id": 0, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074}, {"brickid": 311080, "brickname": "2174m035", "objid": 1250, "ls_id": 10995442468783330, "ra": 217.3224662021577, "dec": -3.449483095988331, "type": "REX", "mag_g": 24.47218894958496, "mag_r": 23.971847534179688, "mag_i": 24.135910034179688, "mag_z": 24.38189125061035, "flux_r": 0.25778713822364807, "ref_cat": "", "ref_id": 0, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074}, {"brickid": 311080, "brickname": "2174m035", "objid": 1253, "ls_id": 10995442468783333, "ra": 217.3224728402546, "dec": -3.448707414010528, "type": "REX", "mag_g": 24.481201171875, "mag_r": 24.074119567871094, "mag_i": 23.98469352722168, "mag_z": 23.464799880981445, "flux_r": 0.2346128523349762, "ref_cat": "", "ref_id": 0, "mjd_min": 57123.24507838259, "mjd_max": 59352.28944749074}]`
- **Interpretation (why this is evidence):** The Legacy Survey DR10 Tractor catalogue gives deep griz optical imaging sources near the position. For a stellar target the nearest Tractor source is the optical counterpart of the star and its magnitudes and type (PSF/REX/DEV/EXP) describe the light; for an asteroid cone the Tractor sources are static field stars/galaxies at that epoch, not the moving object.
- **Caveats:** Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at TOP 200 rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+217.321082+and+217.332213%29%29+and+dec+between+-3.450055+and+-3.438944> · <https://www.legacysurvey.org/viewer?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&zoom=15>

### EV-HUB-0005 — Fink/LSST conesearch returns no alert rows within 60 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499) (HTTP 200, empty list).

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=217.3266477&dec=-3.4444994&radius=60.0&n=20&output-format=json>
- **Query parameters:** `{"ra": 217.3266477, "dec": -3.4444994, "radius": 60.0, "n": 20, "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:11:02Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0005_conesearch.bin` · 2 bytes · `unknown`
- **SHA-256:** `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Fink serves Rubin/LSST difference-imaging alerts (transients, variables and moving objects). A cone match would be a time-domain lead worth following up with light-curve and image inspection; an empty list means Fink currently has no alert at this position and is a common, honest outcome.
- **Caveats:** Alerts are detected at their own epochs and are not counterparts at the catalogue epoch; the 60 arcsec Fink radius is wider than the dossier cone.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=217.3266477&dec=-3.4444994&radius=60.0&n=20&output-format=json> · <https://lsst.fink-portal.org/>

### EV-HUB-0006 — MAST CAOM (Mast.Caom.Cone, radius 20 arcsec) returns 777 observation(s) whose footprint overlaps WASP-39 b (RA 217.326648, Dec -3.444499); collections: HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2, SDSS 2. Nearest field centre: hlsp_tars_tess_ffi_s0051-0000000181949561_tess (HLSP, Photometer) with s_ra/s_dec 0.009 arcsec from the cone centre.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 217.3266477, "dec": -3.4444994, "radius": 0.005555555555555556}}`
- **Retrieved (UTC):** 2026-12-21T10:12:54Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0006_invoke.bin` · 830,173 bytes · `unknown`
- **SHA-256:** `bef73ebe2b151ff03ec0b12a9317751aca630431ee50fa7a293dda77cb6a5dbf`
- **Excerpt from the raw response:** `{"n_observations": 777, "by_collection": [["HST", 501], ["HLA", 228], ["JWST", 24], ["HLSP", 8], ["TESS", 6], ["PS1", 5], ["GALEX", 2], ["SDSS", 2], ["OPO", 1]], "examples": [{"obs_id": "hlsp_tars_tess_ffi_s0051-0000000181949561_tess", "obs_collection": "HLSP", "target_name": "181949561", "instrument_name": "Photometer", "proposal_id": "N/A", "t_exptime": 600, "dataproduct_type": "timeseries", "t_min": 59692.46053295139, "t_max": 59717.036694027775, "dataURL": "mast:HLSP/tars/sec_51_cam_1_ccd_3/hlsp_tars_tess_ffi_s0051-0000000181949561_tess_v01_lc.fits", "s_ra": 217.32664509187305, "s_dec": -3.4444993012145813, "separation_arcsec": 0.009}, {"obs_id": "hlsp_tars_tess_ffi_s0091-0000000181949561_tess", "obs_collection": "HLSP", "target_name": "181949561", "instrument_name": "Photometer", "proposal_id": "N/A", "t_exptime": 200, "dataproduct_type": "timeseries", "t_min": 60774.79893443287, "t_max": 60802.261818680556, "dataURL": "mast:HLSP/tars/sec_91_cam_2_ccd_3/hlsp_tars_tess_ffi_s0091-0000000181949561_tess_v01_lc.fits", "s_ra": 217.32664509187305, "s_dec": -3.4444993012145813, "separation_arcsec": 0.009}, {"obs_id": "hst_14169_01_wfc3_ir_f139m_icyd01", "obs_collection": "HST", "target_name": "GSC-04980-00761", "instrument_name": "WFC3/IR", "proposal_id": "14169", "t_exptime": 0.833445, "dataproduct_type": "image", "t_min": 57576.73573046, "t_max": 57576.73574009, "dataURL": "mast:HST/product/hst_14169_01_wfc3_ir_f139m_icyd01_drz.fits", "s_ra": 217.3266411676, "s_dec": -3.444481`
- **Interpretation (why this is evidence):** The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission (TESS, Kepler, JWST, HST, GALEX, SDSS, Pan-STARRS, ...). It tells an astronomer which facilities have data on this field or target; it is a data-availability summary, not a detection.
- **Caveats:** Wide-field observations (e.g. TESS full-frame images) overlap the cone without being targeted at the position; counts are observation-level rows, not unique targets, and no products are downloaded here.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HUB-0007 — JPL SBDB resolves '433' to 433 Eros (A898 PA) (Amor-class, NEO=True, PHA=False): H = 10.40, diameter = 16.84 km, albedo = 0.25, rotation period = 5.27 h, a = 1.46 au, e = 0.223, i = 10.8 deg, orbital period = 643 d.

- **Source:** JPL Small-Body Database (SBDB) and API — JPL Solar System Dynamics, NASA/JPL-Caltech, SBDB API
- **Citations for this data/source:** [JPL Small-Body Database](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html); [Bowell et al. 1989](https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B)
- **Landing page:** <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
- **Exact query / download URL:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1>
- **Query parameters:** `{"sstr": "433", "phys-par": 1, "ca-data": 1}`
- **Retrieved (UTC):** 2026-12-21T10:12:55Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0007_sbdb.api` · 12,074 bytes · `unknown`
- **SHA-256:** `5766bb53fb3c55e2110a6742a00dfaa406c278e675713e2f0c54d10a6ffd0689`
- **Excerpt from the raw response:** `{"object": {"prefix": null, "pha": false, "des": "433", "orbit_id": "659", "kind": "an", "neo": true, "spkid": "20000433", "fullname": "433 Eros (A898 PA)", "orbit_class": {"code": "AMO", "name": "Amor"}, "shortname": "433 Eros"}, "orbit": {"epoch": "2461200.5", "elements": [{"label": "e", "title": "eccentricity", "value": "0.223", "units": null, "name": "e", "sigma": "9.4e-09"}, {"title": "semi-major axis", "label": "a", "sigma": "1.5e-10", "name": "a", "units": "au", "value": "1.46"}, {"label": "q", "title": "perihelion distance", "name": "q", "value": "1.13", "units": "au", "sigma": "1.4e-08"}, {"name": "i", "units": "deg", "value": "10.8", "sigma": "1.2e-06", "label": "i", "title": "inclination; angle with respect to x-y ecliptic plane"}, {"units": "deg", "value": "304", "name": "om", "sigma": "3.6e-06", "label": "node", "title": "longitude of the ascending node"}, {"name": "w", "value": "179", "units": "deg", "sigma": "4e-06", "label": "peri", "title": "argument of perihelion"}, {"title": "mean anomaly", "label": "M", "sigma": "1.5e-06", "units": "deg", "value": "62.5", "name": "ma"}, {"sigma": "2.6e-06", "units": "TDB", "value": "2461088.813", "name": "tp", "title": "time of perihelion passage", "label": "tp"}, {"units": "d", "value": "643", "name": "per", "sigma": "1e-07", "label": "period", "title": "sidereal orbital period"}, {"label": "n", "title": "mean motion", "na…`
- **Interpretation (why this is evidence):** JPL SBDB is the authoritative reference for the object's identity, orbit class and physical parameters. It confirms what the designation refers to (e.g. 433 Eros, an Amor-class near-Earth asteroid) and gives H, diameter and rotation period for the dossier; it does not give a sky position, which is obtained from Horizons.
- **Caveats:** Physical parameters (diameter, albedo) are model-dependent and carry the references stored in SBDB; orbital elements refer to the epoch recorded in the response.
- **Links:** <https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1> · <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433>

### EV-HUB-0008 — JPL Horizons predicts 433 Eros at RA 18 25 30.51, Dec -25 04 42.1 (ICRF, geocentric) on 2026-Dec-01 00:00 UT: delta = 2.587 au, deldot = 9.897 km/s, S-T-O angle = 14.86 deg; 2 ephemeris row(s) returned.

- **Source:** JPL Horizons ephemeris system and API — JPL Solar System Dynamics, NASA/JPL-Caltech, Horizons API
- **Citations for this data/source:** [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/)
- **Landing page:** <https://ssd.jpl.nasa.gov/horizons/>
- **Exact query / download URL:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272026-12-01%27&STOP_TIME=%272026-12-02%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27>
- **Query parameters:** `{"COMMAND": "433", "START_TIME": "2026-12-01", "STOP_TIME": "2026-12-02", "STEP_SIZE": "1d", "QUANTITIES": "1,20,24", "CENTER": "500@399"}`
- **Retrieved (UTC):** 2026-12-21T10:12:55Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0008_horizons.api` · 7,515 bytes · `unknown`
- **SHA-256:** `de96258475b3b4b893e09615f6b70350f4fbe49d31453927ee37c9ea84e4ef33`
- **Excerpt from the raw response:** `[{"Date__(UT)__HR:MN": "2026-Dec-01 00:00", "col1": "", "col2": "", "R.A._(ICRF)": "18 25 30.51", "DEC__(ICRF)": "-25 04 42.1", "delta": "2.58689075145468", "deldot": "9.8973961", "S-T-O": "14.8585", "col8": ""}, {"Date__(UT)__HR:MN": "2026-Dec-02 00:00", "col1": "", "col2": "", "R.A._(ICRF)": "18 28 06.03", "DEC__(ICRF)": "-25 00 06.2", "delta": "2.59256479088301", "deldot": "9.7507988", "S-T-O": "14.6324", "col8": ""}]`
- **Interpretation (why this is evidence):** Horizons integrates the asteroid's orbit to the stated epoch and gives the predicted astrometric RA/Dec, geocentric distance and Sun-target-observer phase angle. This fixes the sky position at which the generic archives are queried for an asteroid dossier, and provides the reference ephemeris needed to interpret any actual detection as an O-C residual.
- **Caveats:** The ephemeris is for a fixed reproducible epoch (2026-12-01 to 2026-12-02, geocentric), not for today; the asteroid moves quickly, so the position is not valid at other epochs.
- **Links:** <https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272026-12-01%27&STOP_TIME=%272026-12-02%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27> · <https://ssd.jpl.nasa.gov/horizons/>

### EV-HUB-0009 — MPC get-obs returns 21,303 OBS80 observation line(s) for 433 (433 Eros), spanning 1893 10 29.4132 to 2026 09 19.038792 (first observatory code 802, last W68).

- **Source:** Minor Planet Center (IAU) — Minor Planet Center (IAU), https://www.minorplanetcenter.net/
- **Citations for this data/source:** [Minor Planet Center](https://www.minorplanetcenter.net/)
- **Landing page:** <https://www.minorplanetcenter.net/>
- **Exact query / download URL:** <https://data.minorplanetcenter.net/api/get-obs>
- **Query parameters:** `{"desigs": ["433"], "output_format": ["OBS80"]}`
- **Retrieved (UTC):** 2026-12-21T10:13:00Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0009_get-obs.bin` · 1,746,932 bytes · `unknown`
- **SHA-256:** `c688da69568413c541fb619e546009b92a98c7aca18578a399210db35a9599ac`
- **Excerpt from the raw response:** `{"n_observations": 21303, "first_date": "1893 10 29.4132", "last_date": "2026 09 19.038792", "first_line": "00433         A1893 10 29.4132  06 08 59.32 +53 39 04.2                 HA053802", "last_line": "00433        0C2026 09 19.03879215 11 44.232-24 08 04.16         13.74oVES080W68"}`
- **Interpretation (why this is evidence):** The Minor Planet Center archive holds the astrometric observations from which asteroid orbits are determined. A large number of OBS80 lines spanning more than a century shows that the object is very well observed and its orbit is secure; the count and date range are recorded without echoing the full observation list.
- **Caveats:** OBS80 lines mix photographic, amateur and CCD astrometry of very different precision; the count measures observational history, not data quality.
- **Links:** <https://data.minorplanetcenter.net/api/get-obs> · <https://www.minorplanetcenter.net/db_search/show_object?object_id=433>

### EV-HUB-0010 — Fink /api/v1/sso query for n_or_d='433' failed

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json>
- **Query parameters:** `{"n_or_d": "433", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:13:01Z
- **HTTP status:** 400
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0010_sso.bin` · 122 bytes · `unknown`
- **SHA-256:** `e40e926f0dd98c5a9f61047bc731f52ddf349fc270059ad5fab3bf5c68ffdae5`
- **Excerpt from the raw response:** `{'status': 'error', 'text': 'We have found 0 packed designation in the aliases for the object 433 according to quaero.\n'}`
- **Interpretation (why this is evidence):** Fink's quaero resolver rejected or failed to answer this designation; the raw HTTP error response is preserved and a fallback designation is tried if one is available.
- **Caveats:** Query failed: RuntimeError: Fink sso HTTP 400: {'status': 'error', 'text': 'We have found 0 packed designation in the aliases for the object 433 according to quaero.\n'}
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json>

### EV-HUB-0011 — Fink /api/v1/sso for n_or_d='Eros' returns an empty list (0 Rubin SSO detections) for 433 Eros.

- **Source:** Fink/LSST Solar System Object light curves — Fink/LSST SSO endpoint; Rubin Solar System Processing
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Rubin Observatory 2026 (alert packets)](https://doi.org/10.71929/rubin/3020139); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/api/v1/sso>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=Eros&output-format=json>
- **Query parameters:** `{"n_or_d": "Eros", "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:13:02Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0011_sso.bin` · 2 bytes · `unknown`
- **SHA-256:** `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Fink's /api/v1/sso endpoint returns Rubin difference-imaging detections linked by Solar System Processing to a known designation. Detections would be direct Rubin observations of the asteroid that could be compared with the Horizons ephemeris as O-C residuals; an empty list means Fink currently holds no Rubin SSO detections for this designation.
- **Caveats:** Coverage depends on Rubin's footprint and Fink's SSO processing; an empty result is not evidence of absence. Designations are resolved by Fink's quaero alias service.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=Eros&output-format=json> · <https://lsst.fink-portal.org/>

### EV-HUB-0012 — NASA Exoplanet Archive pscomppars returns no confirmed-planet row within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T10:13:03Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0012_sync.bin` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite parameters. A positional match identifies the system and supplies planet parameters for the dossier; it is a cross-reference, not a new detection. Because this dossier is centred on an asteroid's predicted epoch position, any planet row found here would be a chance line-of-sight coincidence rather than a property of the asteroid.
- **Caveats:** Coordinates in pscomppars are the host star's position, not the planet's; parameters are literature composites and change as new analyses appear.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29&format=json> · <https://exoplanetarchive.ipac.caltech.edu/>

### EV-HUB-0013 — Gaia DR3 returns 10 source(s) within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361); nearest source_id 4077169233883044864 at 1.746 arcsec (G = 20.32, RUWE = n/a, parallax = n/a mas).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29>
- **Query parameters:** `{"ADQL": "SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))"}`
- **Retrieved (UTC):** 2026-12-21T10:13:06Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0013_sync.bin` · 3,403 bytes · `unknown`
- **SHA-256:** `139b7882bd7641cf85c2ec5b794645c266ccc0c831d0ea050fbe0170a2900d7f`
- **Excerpt from the raw response:** `[{"source_id": 4077168855924124544, "ra": 276.37740113180075, "dec": -25.083655081666368, "parallax": 0.6183546729721725, "parallax_error": 0.6240049, "pmra": -2.144527128208286, "pmdec": -2.9903770455479215, "ruwe": 2.1576838, "phot_g_mean_mag": 18.980078, "bp_rp": 2.271284}, {"source_id": 4077169229589136512, "ra": 276.3791901931034, "dec": -25.079042360562845, "parallax": 0.24907233212658006, "parallax_error": 0.562051, "pmra": -1.5033591026600759, "pmdec": -7.3695640847734, "ruwe": 1.0551099, "phot_g_mean_mag": 19.843035, "bp_rp": 2.212469}, {"source_id": 4077169229589137920, "ra": 276.3802511687174, "dec": -25.08289282161829, "parallax": null, "parallax_error": null, "pmra": null, "pmdec": null, "ruwe": null, "phot_g_mean_mag": 19.97065, "bp_rp": null}]`
- **Interpretation (why this is evidence):** Gaia DR3 supplies sub-milliarcsecond optical astrometry and quality indicators (RUWE, parallax, proper motion) for the nearest star(s). For an exoplanet host the nearest Gaia source should be the host star itself; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. For an asteroid cone the Gaia stars are line-of-sight field stars.
- **Caveats:** Gaia positions are at epoch J2016.0 and are not propagated to other epochs here. The query is capped at TOP 10 rows and is not ordered by distance, so in crowded fields the returned rows are an arbitrary subset: the count is a lower limit and the 'nearest' is the nearest among the returned rows.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HUB-0014 — Hipparcos-2 (VizieR I/311/hip2) returns no star within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361) (HTTP 200, empty table).

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=276.377125+-25.078361&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"-source": "I/311/hip2", "-c": "276.377125 -25.078361", "-c.rs": "20", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}`
- **Retrieved (UTC):** 2026-12-21T10:13:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0014_asu-tsv.bin` · 2,132 bytes · `unknown`
- **SHA-256:** `dd9e8c1efc84b75ceb025a97e1113916b481c07e511a00f60215cc2b374eac9c`
- **Excerpt from the raw response:** `VizieR ASU response with header comments only: zero data rows.`
- **Interpretation (why this is evidence):** Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25, 117,955 stars, complete to about V ~ 7-9). An empty result for a V ~ 12 exoplanet host is expected and is recorded as an honest non-match; it means the star is too faint for Hipparcos, not that the query failed.
- **Caveats:** Hipparcos is magnitude-limited and its positions refer to J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=276.377125+-25.078361&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2>

### EV-HUB-0015 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 0 source(s) in the box around 433 Eros (RA 276.377125, Dec -25.078361) and none within 20 arcsec (field may be outside the DR10 footprint or sources too faint).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+276.370991+and+276.383259%29%29+and+dec+between+-25.083917+and+-25.072806>
- **Query parameters:** `{"ADQL": "select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 276.370991 and 276.383259)) and dec between -25.083917 and -25.072806"}`
- **Retrieved (UTC):** 2026-12-21T10:14:03Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0015_sync.bin` · 3,266 bytes · `unknown`
- **SHA-256:** `45908416c88e2e7d714fc8586df121e104861f7a71776a75a40ce396f1282e33`
- **Excerpt from the raw response:** `VOTable with zero rows.`
- **Interpretation (why this is evidence):** The Legacy Survey DR10 Tractor catalogue gives deep griz optical imaging sources near the position. For a stellar target the nearest Tractor source is the optical counterpart of the star and its magnitudes and type (PSF/REX/DEV/EXP) describe the light; for an asteroid cone the Tractor sources are static field stars/galaxies at that epoch, not the moving object.
- **Caveats:** Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at TOP 200 rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+276.370991+and+276.383259%29%29+and+dec+between+-25.083917+and+-25.072806> · <https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15>

### EV-HUB-0016 — Fink/LSST conesearch returns no alert rows within 60 arcsec of 433 Eros (RA 276.377125, Dec -25.078361) (HTTP 200, empty list).

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=276.37712500000004&dec=-25.07836111111111&radius=60.0&n=20&output-format=json>
- **Query parameters:** `{"ra": 276.37712500000004, "dec": -25.07836111111111, "radius": 60.0, "n": 20, "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T10:14:04Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0016_conesearch.bin` · 2 bytes · `unknown`
- **SHA-256:** `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** Fink serves Rubin/LSST difference-imaging alerts (transients, variables and moving objects). A cone match would be a time-domain lead worth following up with light-curve and image inspection; an empty list means Fink currently has no alert at this position and is a common, honest outcome.
- **Caveats:** Alerts are detected at their own epochs and are not counterparts at the catalogue epoch; the 60 arcsec Fink radius is wider than the dossier cone.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/conesearch?ra=276.37712500000004&dec=-25.07836111111111&radius=60.0&n=20&output-format=json> · <https://lsst.fink-portal.org/>

### EV-HUB-0017 — MAST CAOM (Mast.Caom.Cone, radius 20 arcsec) returns 9 observation(s) whose footprint overlaps 433 Eros (RA 276.377125, Dec -25.078361); collections: PS1 5, HLSP 2, TESS 2. Nearest field centre: rings.v3.skycell.0777.075.stk.g (PS1, GPC1) with s_ra/s_dec 300.984 arcsec from the cone centre.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 276.37712500000004, "dec": -25.07836111111111, "radius": 0.005555555555555556}}`
- **Retrieved (UTC):** 2026-12-21T10:16:46Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/crossmatch_hub/20261221T101856Z/evidence_raw/EV-HUB-0017_invoke.bin` · 10,724 bytes · `unknown`
- **SHA-256:** `3fbd68490e2965ac26f41fdedfd07655652b61fe6126abc5117c0f5d1803b89c`
- **Excerpt from the raw response:** `{"n_observations": 9, "by_collection": [["PS1", 5], ["HLSP", 2], ["TESS", 2]], "examples": [{"obs_id": "rings.v3.skycell.0777.075.stk.g", "obs_collection": "PS1", "target_name": "0777.075", "instrument_name": "GPC1", "proposal_id": null, "t_exptime": 1100, "dataproduct_type": "image", "t_min": 55007.4837057, "t_max": 56479.403628085165, "dataURL": "http://ps1images.stsci.edu/rings.v3.skycell/0777/075/rings.v3.skycell.0777.075.stk.g.unconv.fits", "s_ra": 276.3641915277178, "s_dec": -24.995579596652668, "separation_arcsec": 300.984}, {"obs_id": "rings.v3.skycell.0777.075.stk.i", "obs_collection": "PS1", "target_name": "0777.075", "instrument_name": "GPC1", "proposal_id": null, "t_exptime": 855, "dataproduct_type": "image", "t_min": 55367.4790319, "t_max": 56528.29332213336, "dataURL": "http://ps1images.stsci.edu/rings.v3.skycell/0777/075/rings.v3.skycell.0777.075.stk.i.unconv.fits", "s_ra": 276.3641915277178, "s_dec": -24.995579596652668, "separation_arcsec": 300.984}, {"obs_id": "rings.v3.skycell.0777.075.stk.r", "obs_collection": "PS1", "target_name": "0777.075", "instrument_name": "GPC1", "proposal_id": null, "t_exptime": 672, "dataproduct_type": "image", "t_min": 54998.5470015, "t_max": 56488.40399756296, "dataURL": "http://ps1images.stsci.edu/rings.v3.skycell/0777/075/rings.v3.skycell.0777.075.stk.r.unconv.fits", "s_ra": 276.3641915277178, "s_dec": -24.995579596652668, "separation_arcsec": 300.984}]}`
- **Interpretation (why this is evidence):** The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission (TESS, Kepler, JWST, HST, GALEX, SDSS, Pan-STARRS, ...). It tells an astronomer which facilities have data on this field or target; it is a data-availability summary, not a detection.
- **Caveats:** Wide-field observations (e.g. TESS full-frame images) overlap the cone without being targeted at the position; counts are observation-level rows, not unique targets, and no products are downloaded here.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
