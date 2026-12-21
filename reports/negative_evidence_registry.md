# AstroScout negative-evidence registry

Generated (UTC): 2026-12-21T20:22:09Z · 3 run(s) with a negatives registry · 15 non-detection(s) across 5 catalogue(s)

This registry collects searches that returned **zero** results. Each record keeps its exact query URL, search centre and radius (or search description), the epoch/date, a byte-exact copy of the raw empty response (in the run's `negatives_raw/` directory) and its SHA-256, plus a **completeness note** stating what the non-detection does and does not imply. Absence of a detection in a catalogue is not proof of absence of the object: the catalogue's sky footprint, depth, resolution and selection function always limit the inference.

## Runs contributing negatives

| Project | Run | Non-detections | Negatives register | Run report |
| --- | --- | --- | --- | --- |
| `alert_dossier` | 20261221T190830Z | 1 | [negatives.md](../runs/alert_dossier/20261221T190830Z/negatives.md) | [report](../runs/alert_dossier/20261221T190830Z/report.md) |
| `host_catalog` | 20261221T195353Z | 12 | [negatives.md](../runs/host_catalog/20261221T195353Z/negatives.md) | [report](../runs/host_catalog/20261221T195353Z/report.md) |
| `literature_prior` | 20261221T190315Z | 2 | [negatives.md](../runs/literature_prior/20261221T190315Z/negatives.md) | [report](../runs/literature_prior/20261221T190315Z/report.md) |

## Non-detections by catalogue

| Catalogue / service | Non-detections | Projects |
| --- | --- | --- |
| Gaia DR3 non-single-star (nss_two_body_orbit) | 10 | `host_catalog` |
| Legacy Survey DR10 Tractor (ls_dr10.tractor) | 2 | `host_catalog` |
| NASA Exoplanet Archive (pscomppars, confirmed planets) | 1 | `alert_dossier` |
| OpenAlex (works search) | 1 | `literature_prior` |
| arXiv (metadata search) | 1 | `literature_prior` |

## All negative-evidence records

| ID | Project | Catalogue | Search centre | Radius (arcsec) | Question / non-detection | Completeness note (what it implies) | Query | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NEG-ALERT-0001 | alert_dossier | NASA Exoplanet Archive (pscomppars, confirmed planets) | 137.3145254741, 1.2995094105 | 15 | Is the search centre within 15 arcsec of a known confirmed exoplanet host star? | pscomppars contains only confirmed planets with published composite parameters; unconfirmed candidates (TESS TOI, Kepler KOI) and hosts not yet in the archive a | [query](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE… | `3fbbd4c6d761` |
| NEG-HOST-0001 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 84.2992798, -80.4646041 | 3 | Gaia DR3 NSS two-body/acceleration solution for HD 39091 (source_id 4623036865373793408) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0002 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 42.9849779, -30.8140609 | 3 | Gaia DR3 NSS two-body/acceleration solution for HR 858 (source_id 5064574724769475968) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0003 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 103.678273, 24.2451409 | 3 | Gaia DR3 NSS two-body/acceleration solution for HD 50554 (source_id 3380479015342121600) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0004 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 129.6894456, 23.6852651 | 3 | Gaia DR3 NSS two-body/acceleration solution for HD 73344 (source_id 666427539629086976) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0005 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 60.7483361, 9.2077676 | 3 | Gaia DR3 NSS two-body/acceleration solution for HD 25463 (source_id 3301771025223950336) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0006 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 117.4793699, 27.3631342 | 3 | Gaia DR3 NSS two-body/acceleration solution for HD 63433 (source_id 875071278432954240) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0007 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 81.3274982, -75.6937336 | 3 | Gaia DR3 NSS two-body/acceleration solution for TOI-4307 (source_id 4648266774581927296) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0008 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 256.9817998, 32.1053027 | 3 | Gaia DR3 NSS two-body/acceleration solution for TOI-2128 (source_id 1334288219648212352) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0009 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 88.3784618, -16.2653974 | 3 | Gaia DR3 NSS two-body/acceleration solution for TOI-480 (source_id 2992025233741516928) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0010 | host_catalog | Gaia DR3 non-single-star (nss_two_body_orbit) | 308.5672242, 43.3606897 | 3 | Gaia DR3 NSS two-body/acceleration solution for TOI-5807 (source_id 2069743094972936832) | No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-s | [query](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%2866642753962908… | `3098124df2a7` |
| NEG-HOST-0011 | host_catalog | Legacy Survey DR10 Tractor (ls_dr10.tractor) | 103.678273, 24.2451409 | 15 | Legacy Survey DR10 Tractor counterpart within 15 arcsec of HD 50554 | No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint (~20,000 deg^2, mostly northern sky) or no source was c | [query](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%… | `7a625a79826a` |
| NEG-HOST-0012 | host_catalog | Legacy Survey DR10 Tractor (ls_dr10.tractor) | 308.5672242, 43.3606897 | 15 | Legacy Survey DR10 Tractor counterpart within 15 arcsec of TOI-5807 | No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint (~20,000 deg^2, mostly northern sky) or no source was c | [query](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%… | `bb8f454769e2` |
| NEG-LIT-0001 | literature_prior | arXiv (metadata search) | — | — | No prior work retrieved from arXiv for 'AstroScout-99999 b' (negative control) | Phrase/metadata search of arXiv titles+abstracts for the exact string 'AstroScout-99999 b' returned zero entries, and the broader fallback query 'all:"AstroScou | [query](https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance) | `c63627f0b9ea` |
| NEG-LIT-0002 | literature_prior | OpenAlex (works search) | — | — | No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (negative control) | OpenAlex works search for the exact string 'AstroScout-99999 b' returned zero works; OpenAlex is broad but not complete, and a zero here does not prove absence  | [query](https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index) | `4b070f62d41c` |

## Details per project

### `alert_dossier` — run `20261221T190830Z` (1 non-detections)

- **NEG-ALERT-0001 — NASA Exoplanet Archive (pscomppars, confirmed planets):** Is the search centre within 15 arcsec of a known confirmed exoplanet host star?
  - Search: RA 137.3145254741, Dec 1.2995094105, radius 15 arcsec
  - Epoch/date: 2026-12-21 08:36:39.205 UTC (alert midpointMjdTai; TAI - UTC = 37.000 s)
  - Completeness: pscomppars contains only confirmed planets with published composite parameters; unconfirmed candidates (TESS TOI, Kepler KOI) and hosts not yet in the archive are not included, and the stored coordinates are host-star positions. A non-detection means this position is not a known confirmed-planet system in the archive.
  - Caveats: The archive is updated as planets are confirmed; the cone is only a few arcseconds wide, so wide-separation companions and chance alignments are not probed.
  - Query: <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json>
  - Raw empty response: `runs/alert_dossier/20261221T190830Z/negatives_raw/NEG-ALERT-0001_nea_pscomppars.json` · SHA-256 `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`

### `host_catalog` — run `20261221T195353Z` (12 non-detections)

- **NEG-HOST-0001 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for HD 39091 (source_id 4623036865373793408)
  - Search: RA 84.2992798, Dec -80.4646041, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0001_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0002 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for HR 858 (source_id 5064574724769475968)
  - Search: RA 42.9849779, Dec -30.8140609, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0002_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0003 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for HD 50554 (source_id 3380479015342121600)
  - Search: RA 103.678273, Dec 24.2451409, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0003_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0004 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for HD 73344 (source_id 666427539629086976)
  - Search: RA 129.6894456, Dec 23.6852651, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0004_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0005 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for HD 25463 (source_id 3301771025223950336)
  - Search: RA 60.7483361, Dec 9.2077676, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0005_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0006 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for HD 63433 (source_id 875071278432954240)
  - Search: RA 117.4793699, Dec 27.3631342, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0006_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0007 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for TOI-4307 (source_id 4648266774581927296)
  - Search: RA 81.3274982, Dec -75.6937336, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0007_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0008 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for TOI-2128 (source_id 1334288219648212352)
  - Search: RA 256.9817998, Dec 32.1053027, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0008_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0009 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for TOI-480 (source_id 2992025233741516928)
  - Search: RA 88.3784618, Dec -16.2653974, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0009_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0010 — Gaia DR3 non-single-star (nss_two_body_orbit):** Gaia DR3 NSS two-body/acceleration solution for TOI-5807 (source_id 2069743094972936832)
  - Search: RA 308.5672242, Dec 43.3606897, radius 3 arcsec
  - Epoch/date: Gaia DR3 (epoch J2016.0)
  - Completeness: No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
  - Caveats: NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
  - Query: <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0010_sync.bin` · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **NEG-HOST-0011 — Legacy Survey DR10 Tractor (ls_dr10.tractor):** Legacy Survey DR10 Tractor counterpart within 15 arcsec of HD 50554
  - Search: RA 103.678273, Dec 24.2451409, radius 15 arcsec
  - Epoch/date: Legacy Survey DR10 coadds (static imaging; mjd_min/mjd_max per source)
  - Completeness: No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint (~20,000 deg^2, mostly northern sky) or no source was catalogued there; absence is not evidence about the host's nature.
  - Caveats: Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated.
  - Query: <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+103.672273+and+103.684273%29+and+dec+between+24.239141+and+24.251141>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0011_sync.bin` · SHA-256 `7a625a79826a1b1ebb62d9aa3fdfbc09c09a57ef7b207e0fa8d44249b2daf152`
- **NEG-HOST-0012 — Legacy Survey DR10 Tractor (ls_dr10.tractor):** Legacy Survey DR10 Tractor counterpart within 15 arcsec of TOI-5807
  - Search: RA 308.5672242, Dec 43.3606897, radius 15 arcsec
  - Epoch/date: Legacy Survey DR10 coadds (static imaging; mjd_min/mjd_max per source)
  - Completeness: No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint (~20,000 deg^2, mostly northern sky) or no source was catalogued there; absence is not evidence about the host's nature.
  - Caveats: Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated.
  - Query: <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+308.561224+and+308.573224%29+and+dec+between+43.354690+and+43.366690>
  - Raw empty response: `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0012_sync.bin` · SHA-256 `bb8f454769e2e36694d04a843c6d41d199a59eefcf64b0e8604166036580a9f3`

### `literature_prior` — run `20261221T190315Z` (2 non-detections)

- **NEG-LIT-0001 — arXiv (metadata search):** No prior work retrieved from arXiv for 'AstroScout-99999 b' (negative control)
  - Epoch/date: 2026-12-21
  - Completeness: Phrase/metadata search of arXiv titles+abstracts for the exact string 'AstroScout-99999 b' returned zero entries, and the broader fallback query 'all:"AstroScout-99999"' also returned zero entries; this validates the not-found path but does not prove absence from the full literature (full-text search/ADS not queried).
  - Caveats: arXiv metadata search is not exhaustive: name variants, Unicode/LaTeX forms and papers that mention the object only in the body text are not covered, and the arXiv index changes over time.
  - Query: <https://export.arxiv.org/api/query?search_query=all%3A%22AstroScout-99999+b%22&start=0&max_results=10&sortBy=relevance>
  - Raw empty response: `runs/literature_prior/20261221T190315Z/negatives_raw/NEG-LIT-0001_query.bin` · SHA-256 `c63627f0b9eaca3dbe6903c8458e43ddb815b7fcef5c499b3d3f71e7bdaef4ad`
- **NEG-LIT-0002 — OpenAlex (works search):** No prior work retrieved from OpenAlex for 'AstroScout-99999 b' (negative control)
  - Epoch/date: 2026-12-21
  - Completeness: OpenAlex works search for the exact string 'AstroScout-99999 b' returned zero works; OpenAlex is broad but not complete, and a zero here does not prove absence from the full literature (ADS/full-text search not queried).
  - Caveats: OpenAlex coverage and indexing change over time; the shared free daily budget can limit access (HTTP 429 is recorded as a caveat, not as a negative).
  - Query: <https://api.openalex.org/works?search=AstroScout-99999+b&per-page=10&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Cauthorships%2Cprimary_location%2Cabstract_inverted_index>
  - Raw empty response: `runs/literature_prior/20261221T190315Z/negatives_raw/NEG-LIT-0002_works.bin` · SHA-256 `4b070f62d41c9c27018f7796da9e40ddfd52361bf41296272a919519bef80723`

## How to regenerate

```bash
python scripts/build_negative_registry.py
python scripts/verify_evidence.py   # also verifies negatives_raw hashes
```
