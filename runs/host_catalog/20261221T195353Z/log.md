# Run log — Cross-facility exoplanet-host dossier catalog and negative-evidence registry

- **Project:** `host_catalog` · **Run directory:** `runs/host_catalog/20261221T195353Z` · **Started (UTC):** 2026-12-21T19:53:53Z
## 0. Scientific question and context

**Question.** What do independent astronomical archives tell us about a defined sample of bright confirmed transiting exoplanet hosts -- and what do they not tell us?

This pipeline builds one evidence-backed dossier row per host from the NASA Exoplanet Archive (confirmed planet and host parameters), Gaia DR3 (astrometry, RUWE, excess noise, non-single-star solutions), Hipparcos-2 via VizieR (historical astrometry), the Legacy Survey DR10 Tractor catalogue via NOIRLab Astro Data Lab (r-band photometry of the host and its neighbours, blend fraction and transit-depth dilution), and MAST CAOM (archival observation coverage by mission). Every empty cross-match is recorded in a negative-evidence registry with its search centre, radius, epoch and a completeness note saying what the non-detection does and does not imply. Fink/LSST alert cross-matching is optional (--include-fink).

**Targets / inputs.**

- **sample:** first 10 distinct hostnames of confirmed transiting planets with V < 11.5 (NASA Exoplanet Archive pscomppars), ordered by V magnitude
- **hosts_queried:**
  - Gaia DR3 (gaiadr3.gaia_source, gaiadr3.nss_two_body_orbit)
  - Hipparcos-2 (VizieR I/311/hip2)
  - Legacy Survey DR10 (ls_dr10.tractor)
  - MAST CAOM (Mast.Caom.Cone / Mast.Caom.Filtered)

**Data sources.**

- NASA Exoplanet Archive TAP: pscomppars (confirmed planets, host coordinates and stellar parameters)
- ESA Gaia Archive TAP: gaiadr3.gaia_source, gaiadr3.nss_two_body_orbit
- VizieR ASU (Harvard mirror): Hipparcos-2, I/311/hip2
- NOIRLab Astro Data Lab TAP: Legacy Survey DR10 Tractor, ls_dr10.tractor
- MAST CAOM API: Mast.Caom.Cone with Mast.Caom.Filtered fallback
- Fink/LSST conesearch (optional, --include-fink; off by default)

**Why this matters (for astronomers).** Bright transiting-planet hosts are the benchmark sample for atmospheric follow-up, so it matters what independent catalogues actually say about them. A good dossier separates detections from non-detections: Gaia gives the precise position, parallax and an astrometric-quality screen (RUWE, excess noise, NSS solutions) for unresolved companions; Hipparcos-2 extends the astrometric baseline to 1991.25 for stars bright enough to be in it; the Legacy Survey DR10 Tractor catalogue shows the r-band field around the host, so light from neighbours inside a transit aperture can be quantified as a blend fraction and a dilution correction to the measured transit depth; MAST CAOM lists which missions have observations of the field. An empty result from any of these is only meaningful together with the footprint, magnitude limit and selection function of the catalogue searched -- which is exactly what the negative-evidence registry records.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>
## 1. Select the deterministic sample of bright confirmed transiting exoplanet hosts

*Step key:* `select_sample` · *UTC:* 2026-12-21T19:53:54Z

**Why (for astronomers).** A dossier catalog is only interpretable if the sample is defined before any cross-match is run. The NASA Exoplanet Archive pscomppars table is the authoritative list of confirmed planets and supplies the host position, the planet's transit depth and duration (needed for the dilution calculation) and the stellar radius and effective temperature (needed to read the planet radius in context). Fixing the selection rule here -- brightest transiting hosts, one representative planet per host -- makes the catalog reproducible and keeps every later non-detection tied to a known, well-defined object.

**How.** One TAP/ADQL query to pscomppars (non-null pl_trandep, non-null sy_vmag, sy_vmag < 11.5, ordered by sy_vmag ascending). In Python: keep discoverymethod='Transit'; de-duplicate by hostname, keeping the deepest transit (largest pl_trandep, tie-break pl_name ascending); sort hosts by (sy_vmag, hostname); take the first 10.

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

**Inputs.**

- **ADQL:** select hostname, pl_name, ra, dec, pl_orbper, pl_trandep, pl_trandur, pl_rade, st_rad, st_teff, sy_vmag, discoverymethod, disc_facility from pscomppars where pl_trandep is not null and sy_vmag is not null and sy_vmag < 11.5 order by sy_vmag asc
- **limit:** 10
- **discovery_method_filter:** Transit

**Result.**

- **n_rows_query:** 756
- **n_distinct_hosts_query:** 628
- **n_transiting_rows:** 736
- **n_distinct_transiting_hosts:** 614
- **n_hosts_selected:** 10
- **v_mag_range:**
  - 5.65
  - 7.28901
- **hosts:**
| hostname | planet | sy_vmag | pl_trandep | host_planets |
| --- | --- | --- | --- | --- |
| HD 39091 | pi Men c | 5.65 | 0.026759 | ["pi Men c"] |
| HR 858 | HR 858 b | 6.38 | 0.02137 | ["HR 858 b", "HR 858 c", "HR 858 d"] |
| HD 50554 | HD 50554 d | 6.8561 | 0.0154301 | ["HD 50554 c", "HD 50554 d"] |
| HD 73344 | HD 73344 b | 6.89351 | 0.052049 | ["HD 73344 b"] |
| HD 25463 | HD 25463 b | 6.91134 | 0.0300523 | ["HD 25463 b", "HD 25463 c"] |
| HD 63433 | HD 63433 c | 6.92035 | 0.0799382 | ["HD 63433 b", "HD 63433 c"] |
| TOI-4307 | TOI-4307 b | 7.17 | 0.0108517 | ["TOI-4307 b"] |
| TOI-2128 | TOI-2128 b | 7.22142 | 0.0372097 | ["TOI-2128 b"] |
| TOI-480 | TOI-480 b | 7.28 | 0.0334015 | ["TOI-480 b"] |
| TOI-5807 | TOI-5807 b | 7.28901 | 0.0225 | ["TOI-5807 b"] |

**Interpretation.** The query returns 756 confirmed-planet rows for 628 distinct hosts; 736 rows (614 hosts) are Transit discoveries. The sample is the 10 brightest transiting hosts, V = 5.65-7.29: HD 39091 (pi Men c, V=5.65, depth=268 ppm); HR 858 (HR 858 b, V=6.38, depth=214 ppm); HD 50554 (HD 50554 d, V=6.86, depth=154 ppm); HD 73344 (HD 73344 b, V=6.89, depth=520 ppm); HD 25463 (HD 25463 b, V=6.91, depth=301 ppm); HD 63433 (HD 63433 c, V=6.92, depth=799 ppm); TOI-4307 (TOI-4307 b, V=7.17, depth=109 ppm); TOI-2128 (TOI-2128 b, V=7.22, depth=372 ppm); TOI-480 (TOI-480 b, V=7.28, depth=334 ppm); TOI-5807 (TOI-5807 b, V=7.29, depth=225 ppm).

**Caveats & limitations.**

- The sample is small (10 hosts) and strongly bright-biased: it is the top of the V-magnitude list, not a statistical sample of planet hosts.
- RV-discovered hosts with a non-null pl_trandep are excluded because the project targets transiting-planet hosts; 4 of the 10 brightest hosts in the raw query (HD 219134, HD 136352, 55 Cnc, HD 158259) are RV discoveries.
- Multi-planet hosts contribute one representative planet (the deepest transit); HR 858, HD 50554, HD 25463 and HD 63433 each have several transiting planets in the query result.
- pscomppars values are literature composites and change over time; the retrieval timestamp is recorded with the evidence.

**Evidence & links.**

- [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c>
- <https://exoplanetarchive.ipac.caltech.edu/overview/HR%20858%20b>
- <https://exoplanetarchive.ipac.caltech.edu/overview/HD%2050554%20d>
- <https://exoplanetarchive.ipac.caltech.edu/overview/HD%2073344%20b>
- <https://exoplanetarchive.ipac.caltech.edu/overview/HD%2025463%20b>
- <https://exoplanetarchive.ipac.caltech.edu/overview/HD%2063433%20c>
- <https://exoplanetarchive.ipac.caltech.edu/overview/TOI-4307%20b>
- <https://exoplanetarchive.ipac.caltech.edu/overview/TOI-2128%20b>
- <https://exoplanetarchive.ipac.caltech.edu/overview/TOI-480%20b>
- <https://exoplanetarchive.ipac.caltech.edu/overview/TOI-5807%20b>
## 2. Cross-match every host with Gaia DR3 (3 arcsec cone) and extract astrometric quality indicators

*Step key:* `gaia_cones` · *UTC:* 2026-12-21T19:55:16Z

**Why (for astronomers).** Gaia DR3 is the most precise optical astrometry available for these bright stars. The nearest Gaia source confirms the host's position and supplies parallax, proper motion, colour and the quality indicators RUWE and astrometric excess noise. A poor single-star fit (RUWE > 1.4) or significant excess noise can reveal an unresolved companion or a blended centroid, which matters when the star is used as a transit host.

**How.** For each host, one TAP/ADQL query on gaiadr3.gaia_source with 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', <ra>, <dec>, 0.001)). Rows are filtered to angular separation <= 3.0 arcsec with the haversine formula and the nearest source is kept. Queries are spaced by 1 s because Gaia TAP returns transient HTTP 503 responses under bursts; the HTTP client retries with backoff.

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Astrometric excess noise.** The excess noise (in mas) is the additional error term needed to make the astrometric residuals consistent with a single-star model; its significance (astrometric_excess_noise_sig) tells whether the excess is statistically real. A significant excess noise together with high RUWE is a classic signature of an unresolved companion or a source with a perturbed centroid. For exoplanet hosts, it motivates radial-velocity or direct-imaging follow-up. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **hosts:**
  - HD 39091
  - HR 858
  - HD 50554
  - HD 73344
  - HD 25463
  - HD 63433
  - TOI-4307
  - TOI-2128
  - TOI-480
  - TOI-5807
- **radius_arcsec:** 3
- **columns:** source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity

**Result.**

- **n_matched:** 10
- **n_failed:** 0
- **failed_hosts:** []
- **separation_arcsec_range:**
  - 0.00753345
  - 0.547369
- **ruwe_range:**
  - 0.814133
  - 1.06983
- **n_ruwe_gt_1p4:** 0
- **n_excess_noise_sig_gt_5:** 10
- **hosts:**
| hostname | source_id | separation_arcsec | phot_g_mean_mag | parallax_mas | ruwe | excess_noise_mas | excess_noise_sig |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | 4623036865373793408 | 0.547369 | 5.51158 | 54.6825 | 0.814133 | 0.289663 | 77.1327 |
| HR 858 | 5064574724769475968 | 0.0813197 | 6.26498 | 31.5418 | 0.888722 | 0.224205 | 90.7903 |
| HD 50554 | 3380479015342121600 | 0.0513989 | 6.71518 | 32.1855 | 1.00201 | 0.131399 | 13.2823 |
| HD 73344 | 666427539629086976 | 0.077983 | 6.7626 | 28.3757 | 0.975994 | 0.122756 | 17.8676 |
| HD 25463 | 3301771025223950336 | 0.0941437 | 6.79221 | 22.1315 | 1.02733 | 0.137339 | 20.902 |
| HD 63433 | 875071278432954240 | 0.00753345 | 6.73718 | 44.6848 | 0.990818 | 0.130608 | 22.6067 |
| TOI-4307 | 4648266774581927296 | 0.163052 | 7.03506 | 27.6851 | 0.939168 | 0.118832 | 13.7898 |
| TOI-2128 | 1334288219648212352 | 0.0835183 | 7.08103 | 27.2686 | 1.06983 | 0.140398 | 23.4967 |
| TOI-480 | 2992025233741516928 | 0.0499276 | 7.15905 | 18.423 | 0.985743 | 0.11476 | 13.1798 |
| TOI-5807 | 2069743094972936832 | 0.0396492 | 7.18363 | 13.687 | 0.961673 | 0.131834 | 17.1951 |

**Interpretation.** 10 of 10 hosts have a Gaia DR3 counterpart within 3 arcsec (separations 0.008-0.547 arcsec, i.e. the nearest source is the host itself). RUWE spans 0.814-1.070; 0 host(s) exceed the 1.4 screening threshold and 10 host(s) have astrometric excess noise significant at > 5 sigma. For these bright stars the formal astrometric errors are tiny, so excess-noise significance is high even when RUWE is normal; RUWE and the size of the excess noise are the discriminating quantities.

**Caveats & limitations.**

- RUWE > 1.4 and significant excess noise are screening flags for a poor single-star fit (unresolved companion, crowding or bright-star systematics), not companion detections; RUWE <= 1.4 does not exclude companions.
- Gaia DR3 positions are at epoch J2016.0; the NASA Exoplanet Archive coordinates are not propagated, so a high-proper-motion star could show an offset of a fraction of an arcsec. All separations here are reported so this can be checked.
- Transient Gaia TAP HTTP 503 responses are retried by the HTTP client; a host whose query still fails is logged as a caveat and receives no NSS negative record (a failure is not a non-detection).

**Evidence & links.**

- [EV-HOST-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.001%29%29)
- [EV-HOST-0003](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+42.9849779%2C+-30.8140609%2C+0.001%29%29)
- [EV-HOST-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+103.678273%2C+24.2451409%2C+0.001%29%29)
- [EV-HOST-0005](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+129.6894456%2C+23.6852651%2C+0.001%29%29)
- [EV-HOST-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+60.7483361%2C+9.2077676%2C+0.001%29%29)
- [EV-HOST-0007](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+117.4793699%2C+27.3631342%2C+0.001%29%29)
- [EV-HOST-0008](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+81.3274982%2C+-75.6937336%2C+0.001%29%29)
- [EV-HOST-0009](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+256.9817998%2C+32.1053027%2C+0.001%29%29)
- [EV-HOST-0010](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+88.3784618%2C+-16.2653974%2C+0.001%29%29)
- [EV-HOST-0011](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+308.5672242%2C+43.3606897%2C+0.001%29%29)
- <https://gea.esac.esa.int/archive/>
- <https://www.cosmos.esa.int/web/gaia/dr3>
## 3. Query Gaia DR3 non-single-star two-body solutions for all matched hosts in one TAP request

*Step key:* `gaia_nss` · *UTC:* 2026-12-21T19:55:28Z

**Why (for astronomers).** A Gaia NSS two-body solution is direct evidence that the host's astrometry or radial velocity is orbited by a companion massive enough to produce a non-single-star signature. Checking the whole sample in one query shows which hosts have such solutions and, equally important, which hosts are absent from the table. Absence is recorded as negative evidence with the table's selection function so that it is not misread as proof that no companion (or planet) exists.

**How.** One TAP/ADQL query: source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976, 875071278432954240, 1334288219648212352, 2069743094972936832, 2992025233741516928, 3301771025223950336, 3380479015342121600, 4623036865373793408, 4648266774581927296, 5064574724769475968). Rows are grouped by source_id; every matched host with no row receives a NegativeStore record whose raw response is the shared query response, with search centre, 3 arcsec footprint, Gaia DR3 epoch and a completeness note.

> **Gaia non-single-star two-body orbital solutions.** The Gaia DR3 nss_two_body_orbit table contains astrometric and spectroscopic orbital solutions for stars whose motion is not a straight line, including astrometric orbits where the photocentre wobbles. Columns include period, eccentricity, semi-major axis, inclination, mass ratio, and Thiele-Innes constants. Such solutions are sensitive to companions with masses down to a few tens of Jupiter masses at separations of a few au, so they complement transits and radial velocities. Not every solution is a planet: most are stellar binaries, and the table should be filtered by solution type and quality. <https://doi.org/10.1051/0004-6361/202243934>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **source_ids:**
  - 666427539629086976
  - 875071278432954240
  - 1334288219648212352
  - 2069743094972936832
  - 2992025233741516928
  - 3301771025223950336
  - 3380479015342121600
  - 4623036865373793408
  - 4648266774581927296
  - 5064574724769475968
- **ADQL:** SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)
- **cache_key:** host_catalog_nss_two_body_all

**Result.**

- **status:** ok
- **n_rows_returned:** 0
- **n_ids_queried:** 10
- **hosts_with_solution:** []
- **n_negatives_added:** 10
- **negative_ids:**
  - NEG-HOST-0001
  - NEG-HOST-0002
  - NEG-HOST-0003
  - NEG-HOST-0004
  - NEG-HOST-0005
  - NEG-HOST-0006
  - NEG-HOST-0007
  - NEG-HOST-0008
  - NEG-HOST-0009
  - NEG-HOST-0010
- **error:** n/a

**Interpretation.** None of the 10 matched hosts appears in gaiadr3.nss_two_body_orbit: 10 negative-evidence records document the empty cross-match. The hosts therefore have no Gaia DR3 two-body orbital solution; this is expected for hot/warm giant planets whose reflex motion is far below Gaia's sensitivity, and does not exclude stellar or substellar companions outside the DR3 NSS selection function.

**Caveats & limitations.**

- Gaia DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures over the 34-month DR3 baseline; most published solutions are stellar binaries, not planets.
- Only sources with a published solution appear in the table; a missing row is a non-detection in this specific catalogue, not evidence that the host has no companion.
- The negative records share one raw query response (the IN-list query for all hosts); each record carries its own search centre, source_id filter and completeness note.

**Evidence & links.**

- [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29)
- <https://doi.org/10.1051/0004-6361/202243934>
- <https://gea.esac.esa.int/archive/>
## 4. Cross-match every host with Hipparcos-2 (VizieR I/311/hip2, 30 arcsec cone)

*Step key:* `hipparcos` · *UTC:* 2026-12-21T19:55:31Z

**Why (for astronomers).** Hipparcos-2 is the historical space-astrometry catalogue at epoch J1991.25 and the earlier anchor of the Hipparcos-Gaia baseline used to search for long-period companions through proper-motion anomalies. Knowing whether each host has a Hipparcos-2 entry (and how far the J1991.25 position lies from the archive position) tells an astronomer whether that baseline is available for this star.

**How.** For each host, one VizieR ASU TSV query on the Harvard mirror: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=30, -out=HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag, -out.max=5. VizieR's units and dashed separator lines are removed by clean_hip2_rows; the nearest valid HIP entry within 30 arcsec is kept. Empty tables become NegativeStore records.

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **hosts:**
  - HD 39091
  - HR 858
  - HD 50554
  - HD 73344
  - HD 25463
  - HD 63433
  - TOI-4307
  - TOI-2128
  - TOI-480
  - TOI-5807
- **radius_arcsec:** 30
- **columns:** HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag
- **vizier_endpoint:** https://vizier.cfa.harvard.edu/viz-bin/asu-tsv

**Result.**

- **n_matched:** 10
- **n_failed:** 0
- **failed_hosts:** []
- **n_negatives_added:** 0
- **negative_ids:** []
- **separation_arcsec_range:**
  - 0.367139
  - 26.5457
- **hosts:**
| hostname | hip_id | separation_arcsec | hpmag | plx_mas |
| --- | --- | --- | --- | --- |
| HD 39091 | 26394 | 26.5457 | 5.7855 | 54.6 |
| HR 858 | 13363 | 3.9453 | 6.4938 | 30.73 |
| HD 50554 | 33212 | 2.50332 | 6.9706 | 33.43 |
| HD 73344 | 42403 | 3.78197 | 7.0097 | 28.9 |
| HD 25463 | 18893 | 4.57328 | 7.0116 | 22.03 |
| HD 63433 | 38228 | 0.367139 | 7.0429 | 45.45 |
| TOI-4307 | 25351 | 7.91089 | 7.2845 | 27.88 |
| TOI-2128 | 83827 | 4.05597 | 7.333 | 27.36 |
| TOI-480 | 27849 | 2.41741 | 7.3959 | 17.84 |
| TOI-5807 | 101511 | 1.90899 | 7.3704 | 12.98 |

**Interpretation.** 10 of 10 hosts have a Hipparcos-2 counterpart within 30 arcsec (separations 0.367-26.546 arcsec); 0 host(s) have none and are recorded as negative evidence. All hosts here are brighter than V = 7.3, inside the magnitude range where Hipparcos is complete, so the high hit rate is expected; the separations are dominated by the 24.75-year proper-motion difference between J1991.25 and the archive epoch.

**Caveats & limitations.**

- Hipparcos-2 is magnitude-limited (complete to about V~7.3-9); bright hosts are expected to have entries and faint hosts are expected to be absent.
- Hipparcos-2 positions refer to epoch J1991.25; no proper-motion propagation is applied, so separations of a few arcsec for high-proper-motion stars are expected and are not astrometric residuals.
- VizieR ASU TSV responses contain a units line and a dashed separator line; these are stripped before matching so an empty table is never mistaken for a detection.

**Evidence & links.**

- [EV-HOST-0013](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.2992798+-80.4646041&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=42.9849779+-30.8140609&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0015](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=103.678273+24.2451409&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0016](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=129.6894456+23.6852651&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0017](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=60.7483361+9.2077676&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0018](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=117.4793699+27.3631342&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0019](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=81.3274982+-75.6937336&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0020](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=256.9817998+32.1053027&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0021](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=88.3784618+-16.2653974&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HOST-0022](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=308.5672242+43.3606897&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
## 5. Cross-match every host with the Legacy Survey DR10 Tractor catalogue and compute blend/dilution

*Step key:* `legacy_dr10` · *UTC:* 2026-12-21T19:55:31Z

**Why (for astronomers).** Transit depths are diluted when light from nearby stars falls inside the photometric aperture, so the depth must be corrected by the fraction of aperture light that belongs to the host before converting it to a planet radius. The Legacy Survey DR10 Tractor catalogue models all sources in a brick simultaneously and gives r-band fluxes for the host and its neighbours, so it provides an archival estimate of the blend fraction inside 15 arcsec. Bright hosts are saturated in these coadds, which is itself an important caveat.

**How.** For each host, one Data Lab TAP ADQL query on ls_dr10.tractor in a +/-0.006 deg (21.6 arcsec) RA/Dec box (with RA wrap handling and TOP 500 rows), then filtering in Python to angular separation <= 15 arcsec. The nearest source is the counterpart; blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) with negative fluxes clipped to zero; dilution_factor_r = 1/(1 - blend_fraction_r); dilution_correction_ppm = archive depth (ppm) * (dilution_factor_r - 1); corrected_depth_ppm = archive depth * dilution_factor_r. Data Lab queries are slow, so the 10 host queries run in a thread pool of 5 workers while the Gaia, NSS and Hipparcos steps execute (each host is attempted up to 3 times at a 75 s timeout, in addition to datalab_tap's own JDBC pool-error retries); evidence is recorded in host order. Hosts with no Tractor source within 15 arcsec get NegativeStore records; hosts whose query still fails are marked failed and are not recorded as non-detections.

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Transit depth and planet radius.** For a planet of radius Rp crossing a star of radius R*, the fractional flux drop is approximately (Rp/R*)^2 (ignoring limb darkening and dilution). A 1000 ppm (0.1%) dip therefore corresponds to Rp/R* ~ 0.0316, i.e. a Jupiter-sized planet around a Sun-like star. Converting a measured dip depth into Rp requires the stellar radius and a dilution correction for blended light; AstroScout reports the raw depth and the radius-ratio estimate separately. <https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **hosts:**
  - HD 39091
  - HR 858
  - HD 50554
  - HD 73344
  - HD 25463
  - HD 63433
  - TOI-4307
  - TOI-2128
  - TOI-480
  - TOI-5807
- **radius_arcsec:** 15
- **box_half_deg:** 0.006
- **columns:** brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max

**Result.**

- **n_counterparts:** 8
- **n_empty:** 2
- **empty_hosts:**
  - HD 50554
  - TOI-5807
- **n_failed:** 0
- **failed_hosts:** []
- **n_saturated_counterparts:** 8
- **saturated_hosts:**
  - HD 39091
  - HR 858
  - HD 73344
  - HD 25463
  - HD 63433
  - TOI-4307
  - TOI-2128
  - TOI-480
- **n_blend_reliable:** 0
- **n_negatives_added:** 2
- **negative_ids:**
  - NEG-HOST-0011
  - NEG-HOST-0012
- **hosts:**
| hostname | status | ls_id | separation_arcsec | mag_r | blend_fraction_r | dilution_factor_r | dilution_correction_ppm | saturated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | ok | 10995121117993653 | 0.547369 | 5.46058 | 8.75762e-06 | 1.00001 | 0.00234347 | True |
| HR 858 | ok | 10995285792654038 | 0.0813197 | 11.0724 | 0.480599 | 1.92529 | 197.735 | True |
| HD 50554 | empty | n/a | n/a | n/a | n/a | n/a | n/a | False |
| HD 73344 | ok | 10995602784521210 | 0.077983 | 8.29475 | 9.49211e-06 | 1.00001 | 0.00494059 | True |
| HD 25463 | ok | 10995518621616691 | 0.0941437 | 8.28907 | 0.00193356 | 1.00194 | 0.582205 | True |
| HD 63433 | ok | 10995621857069264 | 0.00753345 | 7.90814 | 0.00191752 | 1.00192 | 1.53578 | True |
| TOI-4307 | ok | 10995127065537601 | 0.163052 | 9.82615 | 0.0132767 | 1.01346 | 1.46013 | True |
| TOI-2128 | ok | 10995647342710731 | 0.0835183 | 8.87034 | 0.0180473 | 1.01838 | 6.83878 | True |
| TOI-480 | ok | 10995366152376685 | 0.0499276 | n/a | n/a | n/a | n/a | True |
| TOI-5807 | empty | n/a | n/a | n/a | n/a | n/a | n/a | False |

**Interpretation.** 8 of 10 hosts have a DR10 Tractor counterpart within 15 arcsec; 2 (HD 50554, TOI-5807) have none and are recorded as negative evidence. Blend fractions (r band, within 15 arcsec) are HD 39091 0.00001, HR 858 0.48060, HD 73344 0.00001, HD 25463 0.00193, HD 63433 0.00192, TOI-4307 0.01328, TOI-2128 0.01805. 8 of 8 counterparts are saturated in DR10 (fracmasked_r > 0.5 or psfdepth_r = 0), so only 0 blend estimate(s) are flagged reliable: the Tractor fluxes of these bright stars are affected by saturation and bleed, and a bright masked 'neighbour' (e.g. HR 858) is more likely a saturation artefact than a physical blend.

**Caveats & limitations.**

- All counterparts in this bright sample have fracmasked_r near 1 and psfdepth_r = 0: Tractor flux_r for saturated bright stars is unreliable, so the blend fractions and dilution corrections are indicative only.
- A second heavily masked source close to a saturated star (HR 858 at 4.3 arcsec) inflates the naive blend fraction; it may be bleed from the host rather than a physical neighbour.
- Blend fractions use r-band flux only; the transit depth is measured in a different (usually redder) band, so a colour-dependent correction is not applied.
- A source with zero or negative r-band flux (TOI-480) gives an undefined blend fraction rather than a number.
- Hosts without a DR10 source within 15 arcsec are negative-evidence records about footprint coverage, not about the host.

**Evidence & links.**

- [EV-HOST-0023](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+84.293280+and+84.305280%29+and+dec+between+-80.470604+and+-80.458604)
- [EV-HOST-0024](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+42.978978+and+42.990978%29+and+dec+between+-30.820061+and+-30.808061)
- [EV-HOST-0025](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+103.672273+and+103.684273%29+and+dec+between+24.239141+and+24.251141)
- [EV-HOST-0026](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+129.683446+and+129.695446%29+and+dec+between+23.679265+and+23.691265)
- [EV-HOST-0027](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+60.742336+and+60.754336%29+and+dec+between+9.201768+and+9.213768)
- [EV-HOST-0028](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+117.473370+and+117.485370%29+and+dec+between+27.357134+and+27.369134)
- [EV-HOST-0029](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+81.321498+and+81.333498%29+and+dec+between+-75.699734+and+-75.687734)
- [EV-HOST-0030](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+256.975800+and+256.987800%29+and+dec+between+32.099303+and+32.111303)
- [EV-HOST-0031](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+88.372462+and+88.384462%29+and+dec+between+-16.271397+and+-16.259397)
- [EV-HOST-0032](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+308.561224+and+308.573224%29+and+dec+between+43.354690+and+43.366690)
- <https://www.legacysurvey.org/dr10/description/>
- <https://datalab.noirlab.edu/>
## 6. Count archival MAST observations at each host position (CAOM cone, with filtered fallback)

*Step key:* `mast_caom` · *UTC:* 2026-12-21T19:57:12Z

**Why (for astronomers).** MAST is the archive of TESS, Kepler/K2, HST, JWST and HLSP data products. Knowing which missions have observations associated with a host tells an astronomer what archival data already exist before proposing new follow-up, and the collection counts separate targeted observations from survey/HLSP products.

**How.** First POST Mast.Caom.Cone (ra, dec, radius 0.003 deg = 10.8 arcsec) once for the first host with a single short attempt (10 s timeout). If it fails, run Mast.Caom.Filtered (s_ra/s_dec box filters: +/-0.003 deg in Dec, +/-0.003/cos(dec) in RA) concurrently for all hosts in a small thread pool and use it for the whole run (up to 3 attempts per host at a 45 s timeout, because MAST intermittently answers slowly or with an HTTP 200 status=ERROR payload); if the cone probe succeeds, try the cone for each remaining host and fall back to the filtered query only for hosts whose cone request fails. Rows are counted by obs_collection; zero-row results become NegativeStore records and failures become caveats.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **hosts:**
  - HD 39091
  - HR 858
  - HD 50554
  - HD 73344
  - HD 25463
  - HD 63433
  - TOI-4307
  - TOI-2128
  - TOI-480
  - TOI-5807
- **radius_arcsec:** 10.8
- **radius_deg:** 0.003
- **endpoint:** https://mast.stsci.edu/api/v0/invoke

**Result.**

- **n_hosts_with_observations:** 10
- **n_failed:** 0
- **failed_hosts:** []
- **n_hosts_using_cone:** 0
- **n_negatives_added:** 0
- **negative_ids:** []
- **cone_errors:**
  - HttpError: Request failed after 1 attempt(s): POST https://mast.stsci.edu/api/v0/invoke: HTTPSConnectionPool(host='mast.stsci.edu', port=443): Read timed out. (read timeout=10.0)
- **collections_total:**
  - **SPITZER_SHA:** 14449
  - **HLSP:** 349
  - **TESS:** 166
  - **HST:** 138
  - **K2:** 5
  - **GALEX:** 2
- **hosts:**
| hostname | service | n_observations | counts_by_collection |
| --- | --- | --- | --- |
| HD 39091 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 64 | {"HST": 36, "HLSP": 28} |
| HR 858 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 7973 | {"SPITZER_SHA": 7923, "HLSP": 28, "TESS": 16, "HST": 6} |
| HD 50554 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 2752 | {"SPITZER_SHA": 2719, "HLSP": 16, "TESS": 9, "HST": 6, "K2": 2} |
| HD 73344 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 3636 | {"SPITZER_SHA": 3600, "HLSP": 17, "TESS": 10, "HST": 6, "K2": 3} |
| HD 25463 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 37 | {"HLSP": 24, "TESS": 13} |
| HD 63433 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 314 | {"SPITZER_SHA": 207, "HST": 71, "HLSP": 19, "TESS": 15, "GALEX": 2} |
| TOI-4307 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 229 | {"HLSP": 153, "TESS": 71, "HST": 5} |
| TOI-2128 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 37 | {"HLSP": 26, "TESS": 9, "HST": 2} |
| TOI-480 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 33 | {"TESS": 14, "HLSP": 13, "HST": 6} |
| TOI-5807 | Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable) | 34 | {"HLSP": 25, "TESS": 9} |

**Interpretation.** MAST returns observations for 10 of 10 hosts. Mast.Caom.Cone did not return a usable response (it hangs or times out on these positions); the Mast.Caom.Filtered fallback was therefore used and counts observations whose field centre lies inside the small box around the host. Across the sample the collections are: SPITZER_SHA 14449, HLSP 349, TESS 166, HST 138, K2 5, GALEX 2. TESS appears for 9 of the 10 hosts with observations (absent for HD 39091 in this search), and the counts are dominated for some hosts by large HLSP and Spitzer Heritage Archive row sets rather than by targeted observations.

**Caveats & limitations.**

- Mast.Caom.Cone (footprint overlap) and Mast.Caom.Filtered (field-centre box) are different searches: the fallback misses wide-field observations (e.g. TESS full-frame images, PS1 skycells) whose field centre is not within 10.8 arcsec of the host, and it includes field-centre matches whose footprint may not cover the host.
- Counts are observation-level CAOM rows, not unique targets, datasets or instruments; no data products are downloaded or analysed.
- The Mast.Caom.Cone probe uses a single 10 s attempt and retries are disabled for it; a timeout is recorded as a failure caveat, not as a non-detection.

**Evidence & links.**

- [EV-HOST-0034](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0035](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0036](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0037](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0038](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0039](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0040](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0041](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0042](https://mast.stsci.edu/api/v0/invoke)
- [EV-HOST-0043](https://mast.stsci.edu/api/v0/invoke)
- <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

> **Note:** Fink/LSST alert cross-match (conesearch within 60 arcsec, n=20) is skipped in this run because --include-fink is off by default (the endpoint is slow and its coverage is still growing). No alert-based match or non-detection is claimed for any host; enable with --include-fink.
## 7. Assemble one dossier row per host and export the catalog as CSV and JSON

*Step key:* `assemble_catalog` · *UTC:* 2026-12-21T19:57:12Z

**Why (for astronomers).** The value of a multi-facility catalog is that every host can be compared column by column and every cell can be traced back to its raw archive response. Exporting a deterministic CSV (one row per host, fixed column order) and a JSON version (with nested neighbour and NSS detail) makes the catalog reusable, while storing the CSV bytes as evidence makes the exact table auditable.

**How.** pipeline.assemble_dossier_row merges the representative NASA Exoplanet Archive row with the per-service result dicts, negative-record ids and evidence ids; pipeline.dossier_to_csv / dossier_to_json render artifacts/host_catalog.csv and artifacts/host_catalog.json; the CSV bytes are added to the evidence store.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **csv:** artifacts/host_catalog.csv
- **json:** artifacts/host_catalog.json
- **columns:** 74
- **rows:** 10

**Result.**

- **n_hosts:** 10
- **n_negatives:** 12
- **n_evidence_before_report:** 44
- **hosts:**
| hostname | planet | gaia_source_id | ruwe | nss_solution | hip_id | legacy_ls_id | legacy_blend_fraction_r | mast_n_observations | n_negatives |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | pi Men c | 4623036865373793408 | 0.814133 | False | 26394 | 10995121117993653 | 8.75762e-06 | 64 | 1 |
| HR 858 | HR 858 b | 5064574724769475968 | 0.888722 | False | 13363 | 10995285792654038 | 0.480599 | 7973 | 1 |
| HD 50554 | HD 50554 d | 3380479015342121600 | 1.00201 | False | 33212 | n/a | n/a | 2752 | 2 |
| HD 73344 | HD 73344 b | 666427539629086976 | 0.975994 | False | 42403 | 10995602784521210 | 9.49211e-06 | 3636 | 1 |
| HD 25463 | HD 25463 b | 3301771025223950336 | 1.02733 | False | 18893 | 10995518621616691 | 0.00193356 | 37 | 1 |
| HD 63433 | HD 63433 c | 875071278432954240 | 0.990818 | False | 38228 | 10995621857069264 | 0.00191752 | 314 | 1 |
| TOI-4307 | TOI-4307 b | 4648266774581927296 | 0.939168 | False | 25351 | 10995127065537601 | 0.0132767 | 229 | 1 |
| TOI-2128 | TOI-2128 b | 1334288219648212352 | 1.06983 | False | 83827 | 10995647342710731 | 0.0180473 | 37 | 1 |
| TOI-480 | TOI-480 b | 2992025233741516928 | 0.985743 | False | 27849 | 10995366152376685 | n/a | 33 | 1 |
| TOI-5807 | TOI-5807 b | 2069743094972936832 | 0.961673 | False | 101511 | n/a | n/a | 34 | 2 |

**Interpretation.** The catalog has 10 host rows and 74 CSV columns; 12 negative-evidence records are attached across the sample. Every row carries its evidence_ids and negative_ids so each cell can be audited against evidence_raw/ and negatives_raw/.

**Caveats & limitations.**

- The CSV is a derived product: if an archive revises its values, re-run the pipeline rather than editing the CSV.
- Nested fields are JSON-encoded inside CSV cells; use artifacts/host_catalog.json for programmatic access to nested detail.

**Evidence & links.**

- [EV-HOST-0044](https://exoplanetarchive.ipac.caltech.edu/)
## 8. Write the evidence-backed report, negative-evidence registry and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T19:57:12Z

**Why (for astronomers).** A dossier is only useful if an astronomer can audit how each cell was produced. The report embeds the findings table, per-host dossier tables, the blend/dilution table with its formulas, the full negative-evidence registry with completeness notes, the interpretation and limitations, and the complete evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes).

**How.** NegativeStore.save() writes negatives.json/.jsonl/.md and negatives_raw/; ReportBuilder writes report.md, report.json and copies the report to reports/host_catalog.md; results.json holds the deterministic sample, hosts, negatives, summary statistics and artifact paths.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **negatives:** negatives.md
- **log:** log.md
- **results:** results.json
- **csv:** artifacts/host_catalog.csv
- **json:** artifacts/host_catalog.json

**Result.**

- **verdict:** host_catalog_built_with_negative_evidence
- **n_hosts:** 10
- **n_negatives:** 12
- **n_evidence:** 44

**Interpretation.** The report and registry are self-contained: 44 evidence items and 12 negative-evidence records back the catalog, and every number in the findings table can be traced to a raw response in evidence_raw/ or negatives_raw/.

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.
- Interpretation text is generated from the computed values; if the archives revise their values, re-run rather than editing the report.

**Evidence & links.**

- [EV-HOST-0044](https://exoplanetarchive.ipac.caltech.edu/)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T19:57:12Z · Steps: 8

### Summary

Built dossiers for 10 bright transiting hosts (V = 5.65-7.29): Gaia DR3 10/10 matched, 0 RUWE > 1.4, 0 NSS solutions; Hipparcos-2 10/10; Legacy Survey DR10 8/10 counterparts (all saturated); MAST 10/10; 12 negative-evidence records; 44 evidence items.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **negative registry:** `negatives.md`
- **run log:** `log.md`
- **results:** `results.json`
- **catalog CSV:** `artifacts/host_catalog.csv`
- **catalog JSON:** `artifacts/host_catalog.json`

### Suggested next steps

- Repeat the catalog for a fainter, statistically defined sample (e.g. all transiting hosts with V < 12) so non-detections in Hipparcos-2 and the Legacy Survey footprint become measurable selection functions.
- Replace the saturated Tractor r-band fluxes with unsaturated photometry (e.g. TESS/ Gaia / literature magnitudes) or a PSF-fitting cutout analysis before using the blend corrections quantitatively.
- Enable --include-fink for the time-domain alert cross-match and propagate proper motions to a common epoch for the Hipparcos-Gaia baseline.
