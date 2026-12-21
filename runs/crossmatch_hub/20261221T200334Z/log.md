# Run log — Crossmatch hub — object dossiers for WASP-39 b and (433) Eros, and the master candidate ledger

- **Project:** `crossmatch_hub` · **Run directory:** `runs/crossmatch_hub/20261221T200334Z` · **Started (UTC):** 2026-12-21T20:03:34Z
## 0. Scientific question and context

**Question.** What do all the major archives know about WASP-39 b / WASP-39 and the asteroid (433) Eros, and what candidates and verdicts have the other AstroScout pipelines produced so far?

The crossmatch hub is the unified cross-matching and object-dossier layer of AstroScout. In one pass it queries every archive used by the other projects (NASA Exoplanet Archive, Gaia DR3, Hipparcos-2, Legacy Survey DR10, Fink/LSST alerts, MAST, and for asteroids JPL SBDB, JPL Horizons, MPC and Fink SSO) at a sky position, reports each counterpart with its angular separation and a link, and evidences every query. It then builds a master candidate ledger from the latest results.json of every other project. The hub is a cross-reference and triage tool: matches are positional candidates, not discoveries.

**Targets / inputs.**

| dossier 1 | ra | dec | radius_arcsec | dossier 2 |
| --- | --- | --- | --- | --- |
| WASP-39 b / WASP-39 (exoplanet host) | 217.327 | -3.4445 | 20 | n/a |
| n/a | n/a | n/a | 20 | (433) Eros (asteroid, resolved via JPL SBDB + Horizons at 2026-12-01T00:00 UTC) |

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars)
- Gaia DR3 TAP (gaiadr3.gaia_source)
- VizieR ASU (I/311/hip2, Harvard mirror)
- NOIRLab Astro Data Lab TAP (ls_dr10.tractor)
- Fink/LSST API (/api/v1/conesearch, /api/v1/sso)
- MAST CAOM (Mast.Caom.Cone)
- JPL SBDB API
- JPL Horizons API
- Minor Planet Center get-obs API
- Other AstroScout projects' runs/*/*/results.json (ledger)

**Why this matters (for astronomers).** A single position carries information in many independent catalogues: which confirmed planets orbit there, which Gaia star sits at that astrometric position and whether its RUWE is normal, whether the star is bright enough for Hipparcos, what the Legacy Survey sees in deep imaging, whether Rubin alerts have been reported there, and which space telescopes have observed the field. For a Solar System object the sky position is epoch-dependent, so the dossier starts from the orbit (SBDB), the predicted position (Horizons), the observational record (MPC) and any Rubin detections (Fink SSO).

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>
## 1. Start the two demo dossiers: WASP-39 b / WASP-39 and (433) Eros

*Step key:* `begin_dossiers` · *UTC:* 2026-12-21T20:03:34Z

**Why (for astronomers).** The demo exercises both halves of the hub. WASP-39 b is a bright, well-studied transiting hot Saturn around WASP-39 (V ~ 12.1): it should be recovered as a confirmed planet by the Exoplanet Archive, matched by Gaia DR3 and Legacy Survey, and be absent from Hipparcos (too faint). (433) Eros is a well-observed Amor-class near-Earth asteroid: SBDB, Horizons, MPC and (possibly) Fink SSO describe it, while the generic cone archives sample the sky at its predicted epoch position.

**How.** Dossier 1: cone at RA 217.3266477, Dec -3.4444994 with radius 20 arcsec. Dossier 2: SBDB lookup '433' -> Horizons position at 2026-12-01 -> cone at that position with radius 20 arcsec + MPC + Fink SSO. Every service is attempted even if earlier ones fail.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Result.**

- **dossier_1:**
  - **object:** WASP-39 b / WASP-39
  - **ra:** 217.327
  - **dec:** -3.4445
  - **radius_arcsec:** 20
- **dossier_2:**
  - **object:** (433) Eros
  - **resolved_via:** JPL SBDB
  - **epoch:** 2026-12-01T00:00 UTC
  - **radius_arcsec:** 20

**Interpretation.** Both dossiers use the same per-service query functions and the same evidence/logging machinery; only the target definition and the Solar System services differ.

**Caveats & limitations.**

- Each service is wrapped in its own try/except so a slow or failing archive cannot abort the demo; failures are logged and evidenced.
## 2. Target definition: WASP-39 b around WASP-39

*Step key:* `target_wasp39` · *UTC:* 2026-12-21T20:03:34Z

**Why (for astronomers).** Before querying archives we fix the sky position and search radius. For a transiting planet the only observable position is the host star, so the planet's own name and the host's coordinates are used together; the radius sets how far a catalogue row may lie from the host and still be listed as a counterpart.

**How.** Use RA = 217.3266477, Dec = -3.4444994 (ICRS, degrees) from demo target coordinates (NASA Exoplanet Archive pscomppars values) with a 20 arcsec cone; Gaia is capped to 30 arcsec and Fink is searched to 60 arcsec.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **name:** WASP-39 b
- **host:** WASP-39
- **ra:** 217.327
- **dec:** -3.4445
- **radius_arcsec:** 20

**Result.**

- **name:** WASP-39 b
- **host:** WASP-39
- **ra:** 217.327
- **dec:** -3.4445
- **ra_hms:** 14h29m18.40s
- **dec_dms:** -03d26m40.2s
- **radius_arcsec:** 20

**Interpretation.** WASP-39 b is a confirmed planet hosted by WASP-39 at 14:29:18.40 -03:26:40.2 (217.326648, -3.444499 deg); the hub will now ask every archive what it has at this position within 20 arcsec.

**Caveats & limitations.**

- The planet itself is not at the host's position on the sky; matches are to the host star and to unrelated field objects.
- A 20 arcsec cone is wide enough to include nearby field stars as well as the host; separations are always reported so the reader can judge.
## 3. NASA Exoplanet Archive (pscomppars): cone search for confirmed planets and their host stars

*Step key:* `nea_wasp39` · *UTC:* 2026-12-21T20:03:35Z

**Why (for astronomers).** The NASA Exoplanet Archive's pscomppars table is the authoritative list of confirmed exoplanets and their host-star positions. A cone query tells us whether this sky position is a known planetary system and supplies the planet's period, transit depth, duration and radius, anchoring the dossier to a vetted reference rather than to a bare coordinate.

**How.** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** 20
- **query:** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))

**Outputs.**

- **evidence:**
  - EV-HUB-0001
- **link:** https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b

**Result.**

- **status:** ok
- **n_results:** 1
- **n_matches:** 1
- **radius_arcsec:** 20
- **error:** n/a
- **nearest:**
  - **id:** WASP-39 b
  - **name:** WASP-39 b
  - **ra:** 217.327
  - **dec:** -3.4445
  - **separation_arcsec:** 0
  - **properties:**
    - **hostname:** WASP-39
    - **pl_orbper:** 4.05529
    - **pl_trandep:** 2.34348
    - **pl_trandur:** 2.8032
    - **pl_rade:** 14.3363
    - **discoverymethod:** Transit
    - **sy_vmag:** 12.095

**Interpretation.** 1 confirmed-planet row(s) within 20 arcsec; nearest WASP-39 b around WASP-39 at 0.000 arcsec. This position is a known exoplanet system in the archive (P = 4.055 d, depth = 2.343 %, Rp = 14.34 R_earth, discovery method Transit).

**Caveats & limitations.**

- pscomppars stores host-star coordinates, not planet positions.
- Parameters are literature composites that change over time; the retrieval timestamp is in the evidence record.
- No match means no confirmed planet in this cone, not that the star has no planets.

**Evidence & links.**

- EV-HUB-0001
- <https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b>
## 4. Gaia DR3 (gaiadr3.gaia_source): cone search for the nearest Gaia DR3 source(s)

*Step key:* `gaia_wasp39` · *UTC:* 2026-12-21T20:03:39Z

**Why (for astronomers).** Gaia DR3 provides the most precise optical positions, parallaxes, proper motions and astrometric-quality indicators (RUWE) available for stars at this position. Matching the cone centre to the nearest Gaia source identifies the stellar counterpart and tests whether its astrometry is consistent with a single star (RUWE <= 1.4) or hints at an unresolved companion.

**How.** SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556)) — TOP 10 rows returned by the TAP cone query, filtered to the cone radius in Python and sorted by separation.

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** 20
- **query:** SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 217.3266477, -3.4444994, 0.0055556))

**Outputs.**

- **evidence:**
  - EV-HUB-0002
- **link:** https://gea.esac.esa.int/archive/

**Result.**

- **status:** ok
- **n_results:** 1
- **n_matches:** 1
- **radius_arcsec:** 20
- **error:** n/a
- **nearest:**
  - **id:** 3643098875168270592
  - **name:** 3643098875168270592
  - **ra:** 217.327
  - **dec:** -3.4445
  - **separation_arcsec:** 0.0094
  - **properties:**
    - **parallax:** 4.64347
    - **parallax_error:** 0.0143529
    - **pmra:** -19.0409
    - **pmdec:** 0.437254
    - **ruwe:** 1.05946
    - **phot_g_mean_mag:** 11.8808
    - **bp_rp:** 0.964246

**Interpretation.** 1 Gaia DR3 source(s) within 20 arcsec; nearest source_id 3643098875168270592 at 0.009 arcsec (G = 11.88 mag, parallax = 4.643 +/- 0.01435 mas, pmRA = -19.04, pmDec = 0.4373 mas/yr, RUWE = 1.059). RUWE <= 1.4 is consistent with a good single-star astrometric solution.

**Caveats & limitations.**

- Gaia DR3 positions refer to epoch J2016.0; no proper-motion propagation to another epoch is applied here.
- The TAP query is capped at TOP 10 rows and does not order them by distance; in crowded fields (e.g. the Eros field) the returned rows are an arbitrary subset, so the count is a lower limit and the 'nearest' is the nearest among the rows returned, not necessarily the closest Gaia source in the cone.
- RUWE > 1.4 is a screening flag for a poor single-star fit, not proof of a companion (some faint sources have no RUWE at all).

**Evidence & links.**

- EV-HUB-0002
- <https://gea.esac.esa.int/archive/>
## 5. Hipparcos-2 (VizieR I/311/hip2): cone search for a Hipparcos-2 counterpart

*Step key:* `hip2_wasp39` · *UTC:* 2026-12-21T20:03:39Z

**Why (for astronomers).** Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25) used by the hipparcos_astrometry project for long-baseline proper-motion anomalies. Checking it here tells us whether a Hipparcos counterpart exists; most faint planet hosts (V > 9) are absent, which is itself useful to record honestly.

**How.** {"-source": "I/311/hip2", "-c": "217.326648 -3.444499", "-c.rs": "20", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"} — VizieR ASU TSV query on the Harvard mirror (I/311/hip2), position at epoch J1991.25; at most 5 rows.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** 20
- **query:**
  - **-source:** I/311/hip2
  - **-c:** 217.326648 -3.444499
  - **-c.rs:** 20
  - **-out:** HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag
  - **-out.max:** 5

**Outputs.**

- **evidence:**
  - EV-HUB-0003
- **link:** https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 20
- **error:** n/a

**Interpretation.** No Hipparcos-2 star within 20 arcsec of WASP-39 b (RA 217.326648, Dec -3.444499). Hipparcos is complete only to about V ~ 7-9, so a faint (V ~ 12) exoplanet host is expected to be absent; this is an honest non-match, not a failure.

**Caveats & limitations.**

- Hipparcos is magnitude-limited (complete to about V ~ 7-9); an empty result for a V ~ 12 host is expected.
- Hipparcos-2 positions are at epoch J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.
- The VizieR ASU query returns at most 5 rows (-out.max=5).

**Evidence & links.**

- EV-HUB-0003
- <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2>
## 6. Legacy Survey DR10 (Data Lab Tractor): box + angular-separation search for Legacy Survey DR10 Tractor sources

*Step key:* `datalab_wasp39` · *UTC:* 2026-12-21T20:03:43Z

**Why (for astronomers).** The Legacy Survey DR10 Tractor catalogue is the ground-based optical imaging counterpart used by the legacysurvey_asteroids project. A small positional search gives the nearest optical sources and their griz photometry, showing what the field looks like in deep imaging and providing an independent cross-check on the Gaia position.

**How.** select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 217.321082 and 217.332213)) and dec between -3.450055 and -3.438944 — RA/Dec box with 1/cos(dec) margin, filtered by angular separation in Python; capped at TOP 200 rows (n_results = rows returned in the box, n_matches = rows within 20 arcsec).

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** 20
- **query:** select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 217.321082 and 217.332213)) and dec between -3.450055 and -3.438944

**Outputs.**

- **evidence:**
  - EV-HUB-0004
- **link:** https://www.legacysurvey.org/viewer?ra=217.3266451&dec=-3.4444993&layer=ls-dr10&zoom=15

**Result.**

- **status:** ok
- **n_results:** 18
- **n_matches:** 15
- **radius_arcsec:** 20
- **error:** n/a
- **nearest:**
  - **id:** 10995442468783549
  - **name:** 10995442468783549
  - **ra:** 217.327
  - **dec:** -3.4445
  - **separation_arcsec:** 0.0094
  - **properties:**
    - **brickname:** 2174m035
    - **objid:** 1469
    - **type:** PSF
    - **mag_g:** 12.4892
    - **mag_r:** 12.0099
    - **mag_i:** 11.8894
    - **mag_z:** 11.8874
    - **ref_cat:** GE
    - **mjd_min:** 57123.2
    - **mjd_max:** 59352.3

**Interpretation.** 18 Tractor source(s) in the RA/Dec box and 15 within 20 arcsec; nearest ls_id 10995442468783549 at 0.01 arcsec (type PSF, g = 12.49, r = 12.01, i = 11.89, z = 11.89, ref_cat = GE).

**Caveats & limitations.**

- Data Lab TAP is slow and occasionally returns JDBC pool errors; the helper retries, and a failure is recorded rather than hidden.
- The query is an RA/Dec box with a 1/cos(dec) margin capped at TOP 200 rows, then filtered by angular separation in Python; in very crowded fields the cap could omit sources.
- Tractor photometry is forward-modelled and handles blending, but bright-star artefacts and low-S/N faint sources remain.
- Legacy Survey is static imaging over ~20,000 deg^2; no match may simply mean the field is outside the footprint.

**Evidence & links.**

- EV-HUB-0004
- <https://www.legacysurvey.org/viewer?ra=217.3266451&dec=-3.4444993&layer=ls-dr10&zoom=15>
## 7. Fink/LSST alert conesearch: conesearch for Rubin/LSST alerts

*Step key:* `fink_cone_wasp39` · *UTC:* 2026-12-21T20:03:44Z

**Why (for astronomers).** Fink is the public broker for Rubin/LSST difference-imaging alerts (the rubin_asteroids project's data source). A conesearch at the position checks whether any alert (transient, variable or moving object) has been reported there; alerts are time-domain events, so an empty result is common and must be reported as such.

**How.** {"ra": 217.3266477, "dec": -3.4444994, "radius": 60.0, "n": 20, "output-format": "json"} — Fink /api/v1/conesearch (radius 60 arcsec, n=20); rows are Rubin/LSST alert diaSources/diaObjects at their own epochs.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** 60
- **query:**
  - **ra:** 217.327
  - **dec:** -3.4445
  - **radius:** 60
  - **n:** 20
  - **output-format:** json

**Outputs.**

- **evidence:**
  - EV-HUB-0005
- **link:** https://lsst.fink-portal.org/

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 60
- **error:** n/a

**Interpretation.** Fink returned no Rubin/LSST alert rows within 60 arcsec at query time. Most positions have no alert; this does not mean the position has never been observed by Rubin.

**Caveats & limitations.**

- Fink/LSST alerts are difference-image detections at their own epochs; a positional coincidence is a lead, not an identification.
- The Fink conesearch radius is fixed at ~60 arcsec, larger than the dossier cone, so reported separations can exceed the cone radius.
- An empty list means no matching alerts are currently served; it does not mean Rubin never observed the field.

**Evidence & links.**

- EV-HUB-0005
- <https://lsst.fink-portal.org/>
## 8. MAST observations (CAOM cone): CAOM cone search for observations

*Step key:* `mast_wasp39` · *UTC:* 2026-12-21T20:08:50Z

**Why (for astronomers).** MAST is the archive of TESS, Kepler, JWST and Hubble observations used across AstroScout. A CAOM cone query lists every observation whose footprint overlaps this position and summarises which missions have looked there, which is the starting point for any follow-up data search.

**How.** {"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 217.3266477, "dec": -3.4444994, "radius": 0.005555555555555556}} — Service used: Mast.Caom.Cone. Rows are CAOM observations whose footprint overlaps the cone; 'n_results'/'n_matches' count every row returned. 'nearest' is the observation whose field centre (s_ra/s_dec) lies closest to the cone centre; wide-field images can have centres far away. 'examples' lists the nearest distinct observations.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** 20
- **query:**
  - **service:** Mast.Caom.Cone
  - **format:** json
  - **params:**
    - **ra:** 217.327
    - **dec:** -3.4445
    - **radius:** 0.00555556

**Outputs.**

- **evidence:**
  - EV-HUB-0006
- **link:** https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html

**Result.**

- **status:** ok
- **n_results:** 777
- **n_matches:** 777
- **radius_arcsec:** 20
- **error:** n/a
- **nearest:**
  - **id:** hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc
  - **name:** hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc
  - **ra:** 217.327
  - **dec:** -3.4445
  - **separation_arcsec:** 0.0002
  - **properties:**
    - **obs_collection:** HLSP
    - **instrument_name:** Photometer
    - **target_name:** 181949561
    - **t_exptime:** 1800
    - **proposal_id:** N/A
    - **dataproduct_type:** timeseries
- **by_collection:**
  - ["HST", 501]
  - ["HLA", 228]
  - ["JWST", 24]
  - ["HLSP", 8]
  - ["TESS", 6]
  - ["PS1", 5]
  - ["GALEX", 2]
  - ["SDSS", 2]
  - ["OPO", 1]

**Interpretation.** 777 MAST CAOM observation(s) have footprints overlapping the 20 arcsec cone; counts by collection: HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2, SDSS 2. The nearest field centre is hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc (HLSP, Photometer) with s_ra/s_dec 0.00 arcsec from the cone centre. These are archival observations of the field/target (wide-field images such as TESS FFIs or PS1 skycells often have centres far from the cone), not detections of a new source.

**Caveats & limitations.**

- Mast.Caom.Cone returns every observation whose footprint overlaps the cone, including wide-field TESS FFIs and archival HST/JWST pointings that are not targeted at this exact position.
- Counts are observation-level rows, not unique targets, and no data products are downloaded or analysed here.
- Proprietary or pending observations may be listed but not yet available for download.

**Evidence & links.**

- EV-HUB-0006
- <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
## 9. DESI DR1: record that DESI DR1 is not queried

*Step key:* `desi_wasp39` · *UTC:* 2026-12-21T20:08:50Z

**Why (for astronomers).** DESI DR1 is a spectroscopic survey; the hub does not use a public positional TAP cone service for it, so no DESI query is made and no DESI result is claimed. Recording this explicitly prevents an empty entry from being mistaken for a non-detection.

**How.**  — not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **cone_centre:** WASP-39 b (RA 217.326648, Dec -3.444499)
- **radius_arcsec:** n/a
- **query:** 

**Outputs.**

- **evidence:** []
- **link:** https://data.desi.lbl.gov/public/dr1/

**Result.**

- **status:** not_queried
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** n/a
- **error:** n/a

**Interpretation.** DESI DR1 was not queried: it is a spectroscopic survey and the hub does not use a public positional TAP cone service for it. No DESI match or non-detection is claimed.

**Caveats & limitations.**

- DESI DR1 is spectroscopic and has no public positional TAP cone service used here; no DESI data were queried.
- No DESI non-detection or match should be inferred from this dossier.

**Evidence & links.**

- <https://data.desi.lbl.gov/public/dr1/>
## 10. Assemble the dossier for WASP-39 b

*Step key:* `dossier_wasp39` · *UTC:* 2026-12-21T20:08:50Z

**Why (for astronomers).** A dossier gathers every archive's answer for one sky position into a single, auditable record: per service the status (ok / empty / failed / not queried), how many rows came back, the nearest counterpart with its angular separation, key properties and a clickable link. Presenting all archives together makes it possible to see which counterparts agree and which archives simply do not cover this kind of object.

**How.** Collect the per-service records produced by the logged queries, sort them into the standard service order and summarise counts.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **target:**
  - **name:** WASP-39 b
  - **host:** WASP-39
  - **kind:** exoplanet_host
  - **ra:** 217.327
  - **dec:** -3.4445
  - **ra_hms:** 14h29m18.40s
  - **dec_dms:** -03d26m40.2s
  - **ra_hms_colon:** 14:29:18.40
  - **radius_arcsec:** 20
  - **resolved_by:** demo target coordinates (NASA Exoplanet Archive pscomppars values)
  - **position_note:** Cone centre is the host-star position reported by the NASA Exoplanet Archive (pscomppars).

**Result.**

- **counts:**
  - **ok:** 4
  - **empty:** 2
  - **failed:** 0
  - **not_queried:** 1
  - **total:** 7
- **nearest_matches:**
| service | id | name | separation_arcsec |
| --- | --- | --- | --- |
| exoplanet_archive | WASP-39 b | WASP-39 b | 0 |
| gaia_archive | 3643098875168270592 | 3643098875168270592 | 0.0094 |
| datalab | 10995442468783549 | 10995442468783549 | 0.0094 |
| mast | hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc | hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc | 0.0002 |
- **dossier_table:** \| Service \| Status \| Matches / rows \| Nearest match (RA, Dec deg) \| Sep (arcsec) \| Key properties \| Link \|
\| --- \| --- \| --- \| --- \| --- \| --- \| --- \|
\| NASA Exoplanet Archive (pscomppars) \| ok \| 1 / 1 \| WASP-39 b (217.326648, -3.444499) \| 0.00 \| hostname=WASP-39; pl_orbper=4.055; pl_trandep=2.343; pl_trandur=2.803; pl_rade=14.34 \| [open](https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b) \|
\| Gaia DR3 (gaiadr3.gaia_source) \| ok \| 1 / 1 \| 3643098875168270592 (217.326645, -3.444499) \| 0.01 \| parallax=4.643; parallax_error=0.01435; pmra=-19.04; pmdec=0.4373; ruwe=1.059 \| [open](https://gea.esac.esa.int/archive/) \|
\| Hipparcos-2 (VizieR I/311/hip2) \| empty \| 0 / 0 \| — \| — \|  \| [open](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2) \|
\| Legacy Survey DR10 (Data Lab Tractor) \| ok \| 15 / 18 \| 10995442468783549 (217.326645, -3.444499) \| 0.01 \| brickname=2174m035; objid=1469; type=PSF; mag_g=12.49; mag_r=12.01 \| [open](https://www.legacysurvey.org/viewer?ra=217.3266451&dec=-3.4444993&layer=ls-dr10&zoom=15) \|
\| Fink/LSST alert conesearch \| empty \| 0 / 0 \| — \| — \|  \| [open](https://lsst.fink-portal.org/) \|
\| MAST observations (CAOM cone) \| ok \| 777 / 777 \| hlsp_cdips_tess_ffi_gaiatwo0003643098875168270592-s0051-cam1-ccd3_tess_v01_llc (217.326648, -3.444499) \| 0.00 \| collections: HST 501, HLA 228, JWST 24, HLSP 8, TESS 6, PS1 5, GALEX 2 \| [open](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) \|
\| DESI DR1 \| not_queried \| 0 / 0 \| — \| — \| not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here \| [open](https://data.desi.lbl.gov/public/dr1/) \|

**Interpretation.** For WASP-39 b the hub attempted 7 services: 4 returned at least one positional/object match, 2 responded with zero rows, 0 failed and 1 was deliberately not queried (DESI). The nearest counterparts and their separations are listed in the dossier table; matches are positional candidates, not discovery claims.

**Caveats & limitations.**

- Different archives have different epochs, resolutions and passbands; a separation in arcseconds alone does not prove physical association.
- An empty result is not a failure and not evidence of absence: it can reflect magnitude limits (Hipparcos), footprint (Legacy Survey), or alert coverage (Fink).
- Failed services are recorded with their error and evidence; the dossier remains usable without them.

**Evidence & links.**

- EV-HUB-0001
- EV-HUB-0002
- EV-HUB-0003
- EV-HUB-0004
- EV-HUB-0005
- EV-HUB-0006
- <https://www.legacysurvey.org/viewer?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&zoom=15>
## 11. JPL Small-Body Database: resolve the asteroid designation, orbit and physical parameters

*Step key:* `sbdb_eros` · *UTC:* 2026-12-21T20:08:50Z

**Why (for astronomers).** JPL's Small-Body Database is the authoritative source of orbital elements and physical parameters (H magnitude, diameter, albedo, rotation period) for asteroids and comets. Resolving the designation establishes which object the dossier is about and supplies its physical context.

**How.** {"sstr": "433", "phys-par": 1, "ca-data": 1} — Physical and orbital parameters from JPL SBDB; no sky position (SBDB is not a cone-search service).

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Absolute magnitude H and the HG phase curve.** An asteroid's absolute magnitude H is the brightness it would have at zero phase angle at 1 au from both the Sun and the observer; the HG system (Bowell et al. 1989) models the observed reduced magnitude as V(alpha) = H + 5 log10(r * Delta) - 2.5 log10((1-G) Phi1(alpha) + G Phi2(alpha)), where alpha is the phase angle, r the heliocentric distance and Delta the geocentric distance. Fitting H and G to Rubin photometry folded with the phase angle tests whether the object's brightness follows a normal asteroid phase curve and gives an H comparable to the SSoFT/JPL values. <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **cone_centre:** 433
- **radius_arcsec:** n/a
- **query:**
  - **sstr:** 433
  - **phys-par:** 1
  - **ca-data:** 1

**Outputs.**

- **evidence:**
  - EV-HUB-0007
- **link:** https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433

**Result.**

- **status:** ok
- **n_results:** 1
- **n_matches:** 1
- **radius_arcsec:** n/a
- **error:** n/a
- **nearest:**
  - **id:** 433
  - **name:** 433 Eros
  - **ra:** n/a
  - **dec:** n/a
  - **separation_arcsec:** n/a
  - **properties:**
    - **fullname:** 433 Eros (A898 PA)
    - **orbit_class:** Amor
    - **neo:** True
    - **pha:** False
    - **H:** 10.40
    - **diameter_km:** 16.84
    - **albedo:** 0.25
    - **rot_per_h:** 5.27
    - **spec_B:** S
    - **a_au:** 1.46
    - **e:** 0.223
    - **i_deg:** 10.8
    - **q_au:** 1.13
    - **period_d:** 643
- **sbdb:**
  - **shortname:** 433 Eros
  - **fullname:** 433 Eros (A898 PA)
  - **orbit_class:** Amor
  - **neo:** True
  - **pha:** False
  - **elements:**
    - **e:** 0.223
    - **a:** 1.46
    - **q:** 1.13
    - **i:** 10.8
    - **om:** 304
    - **w:** 179
    - **ma:** 62.5
    - **tp:** 2461088.813
    - **per:** 643
    - **n:** 0.56
    - **ad:** 1.78
  - **physical:**
    - **H:** 10.40
    - **diameter:** 16.84
    - **albedo:** 0.25
    - **rot_per:** 5.27
    - **spec_B:** S

**Interpretation.** SBDB resolves the designation to 433 Eros (433 Eros (A898 PA)), Amor-class (NEO = True, PHA = False): H = 10.40, diameter = 16.84 km, albedo = 0.25, rotation period = 5.27 h, spectral type S; orbit a = 1.46 au, e = 0.223, i = 10.8 deg, period = 643 d. SBDB gives physical/orbital parameters, not a sky position.

**Caveats & limitations.**

- SBDB provides orbital/physical parameters, not a sky position at a given epoch (Horizons is used for that).
- Diameter and albedo values are model-dependent and carry the references stored in SBDB.

**Evidence & links.**

- EV-HUB-0007
- <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433>
## 12. JPL Horizons ephemeris: predict the geocentric astrometric position for 2026-12-01T00:00 UTC

*Step key:* `horizons_eros` · *UTC:* 2026-12-21T20:08:51Z

**Why (for astronomers).** An asteroid has no fixed sky position. JPL Horizons computes its predicted astrometric RA/Dec at a chosen epoch from the orbit, giving the position at which the other archives should be queried and a reference ephemeris against which actual detections (e.g. Fink SSO or MPC) can later be compared via O-C residuals.

**How.** {"COMMAND": "433", "START_TIME": "2026-12-01", "STOP_TIME": "2026-12-02", "STEP_SIZE": "1d", "QUANTITIES": "1,20,24", "CENTER": "500@399"} — Geocentric (500@399) observer ephemeris, 2026-12-01 to 2026-12-02, step 1d, quantities 1,20,24 (astrometric ICRF RA/Dec, range and range-rate, S-T-O angle). Separations are measured from the first ephemeris position (or the supplied cone centre).

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **cone_centre:** 433
- **radius_arcsec:** n/a
- **query:**
  - **COMMAND:** 433
  - **START_TIME:** 2026-12-01
  - **STOP_TIME:** 2026-12-02
  - **STEP_SIZE:** 1d
  - **QUANTITIES:** 1,20,24
  - **CENTER:** 500@399

**Outputs.**

- **evidence:**
  - EV-HUB-0008
- **link:** https://ssd.jpl.nasa.gov/horizons/

**Result.**

- **status:** ok
- **n_results:** 2
- **n_matches:** 2
- **radius_arcsec:** n/a
- **error:** n/a
- **nearest:**
  - **id:** 2026-Dec-01 00:00
  - **name:** 2026-Dec-01 00:00
  - **ra:** 276.377
  - **dec:** -25.0784
  - **separation_arcsec:** 0
  - **properties:**
    - **date_ut:** 2026-Dec-01 00:00
    - **delta_au:** 2.58689
    - **deldot_km_s:** 9.8974
    - **sto_angle_deg:** 14.8585
    - **ra_hms:** 18 25 30.51
    - **dec_dms:** -25 04 42.1

**Interpretation.** Horizons predicts the geocentric astrometric position on 2026-Dec-01 00:00 UT as RA 18 25 30.51, Dec -25 04 42.1 (delta = 2.587 au, range-rate = 9.897 km/s, S-T-O angle = 14.86 deg). 2 daily row(s) span 2026-12-01 to 2026-12-02; the object moves between them, so this position defines the cone centre only for the stated epoch.

**Caveats & limitations.**

- The ephemeris is evaluated for a fixed date range (2026-12-01 to 2026-12-02, step 1 day, geocentric) for reproducibility, not for today's date.
- An asteroid moves: positions at other epochs differ substantially, so the cone centre is valid only for the stated epoch.
- Quantity 1 is astrometric ICRF RA/Dec (light-time corrected, geocentric); a topocentric observer would see small parallax differences.

**Evidence & links.**

- EV-HUB-0008
- <https://ssd.jpl.nasa.gov/horizons/>
## 13. Minor Planet Center observations: count archived OBS80 astrometric observations

*Step key:* `mpc_eros` · *UTC:* 2026-12-21T20:08:55Z

**Why (for astronomers).** The Minor Planet Center archives every reported astrometric observation of Solar System objects. Counting the OBS80 observation lines and their date range shows how well observed the object is and how long its observational arc is, which sets the reliability of its orbit.

**How.** {"desigs": ["433"], "output_format": ["OBS80"]} — MPC get-obs API (GET with JSON body, OBS80 output). Only the count and date range are summarised; observations span the sky and are not positional matches to the cone.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **cone_centre:** 433
- **radius_arcsec:** n/a
- **query:**
  - **desigs:**
    - 433
  - **output_format:**
    - OBS80

**Outputs.**

- **evidence:**
  - EV-HUB-0009
- **link:** https://www.minorplanetcenter.net/db_search/show_object?object_id=433

**Result.**

- **status:** ok
- **n_results:** 21303
- **n_matches:** 0
- **radius_arcsec:** n/a
- **error:** n/a
- **mpc:**
  - **n_observations:** 21303
  - **first_date:** 1893 10 29.4132
  - **last_date:** 2026 09 19.038792
  - **first_observatory:** 802
  - **last_observatory:** W68

**Interpretation.** MPC returns 21,303 OBS80 observation lines; the observational arc runs from 1893 10 29.4132 to 2026 09 19.038792. The dossier records only the count and date range, not the individual observations.

**Caveats & limitations.**

- MPC observations span the whole sky over decades and are not positional matches to the cone centre.
- OBS80 lines mix historical photographic, amateur and modern CCD astrometry of very different precision; the count is not a quality measure.
- Only the count and date range are summarised; no orbit fit or residual analysis is performed here.

**Evidence & links.**

- EV-HUB-0009
- <https://www.minorplanetcenter.net/db_search/show_object?object_id=433>
## 14. Fink/LSST Solar System detections: query Rubin/LSST Solar System detections for the designation

*Step key:* `fink_sso_eros` · *UTC:* 2026-12-21T20:08:56Z

**Why (for astronomers).** Fink's Solar System Object endpoint returns Rubin/LSST difference-imaging detections linked by Solar System Processing to a known asteroid designation. These would be direct Rubin detections of the object; an empty or rejected query is recorded honestly because Rubin's SSO coverage is still growing.

**How.** {"n_or_d": "Eros", "output-format": "json"} — Fink /api/v1/sso with n_or_d='Eros'; detections are individual Rubin diaSources at their own epochs (no cone filter). Attempts: '433' -> failed (RuntimeError: Fink sso HTTP 400: {'status': 'error', 'text': 'We have found 0 packed desig); 'Eros' -> empty (0 detections)

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

**Inputs.**

- **cone_centre:** 433
- **radius_arcsec:** n/a
- **query:**
  - **n_or_d:** Eros
  - **output-format:** json

**Outputs.**

- **evidence:**
  - EV-HUB-0010
  - EV-HUB-0011
- **link:** https://lsst.fink-portal.org/

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** n/a
- **error:** n/a
- **attempts:**
| designation | status | n_detections | error | evidence |
| --- | --- | --- | --- | --- |
| 433 | failed | 0 | RuntimeError: Fink sso HTTP 400: {'status': 'error', 'text': 'We have found 0 packed designation in the aliases for the… | EV-HUB-0010 |
| Eros | empty | 0 | n/a | EV-HUB-0011 |

**Interpretation.** Fink /api/v1/sso returned no Rubin/LSST Solar System detections for this object (attempts: n_or_d='433': failed (RuntimeError: Fink sso HTTP 400: {'status': 'error', 'text': 'We have ); n_or_d='Eros': empty (0 detections)). This is an honest non-detection in Fink's current SSO database, not evidence that the object does not exist or was never observed by Rubin.

**Caveats & limitations.**

- Fink SSO coverage depends on Rubin's footprint and Fink's Solar System Processing; an empty result is not evidence of absence.
- Fink's quaero alias resolver may reject bare numbers such as '433' (HTTP 400); a name fallback is attempted and both outcomes are evidenced.
- Rows returned by /api/v1/sso are individual Rubin diaSources, not a complete light curve.

**Evidence & links.**

- EV-HUB-0010
- EV-HUB-0011
- <https://lsst.fink-portal.org/>
## 15. Target definition: 433 Eros at its 2026-12-01T00:00 UTC Horizons position

*Step key:* `target_eros` · *UTC:* 2026-12-21T20:08:56Z

**Why (for astronomers).** An asteroid has no fixed sky position, so a cone search needs an epoch. We adopt the Horizons-predicted geocentric astrometric position for a fixed reproducible date (2026-12-01 00:00 UTC) as the cone centre. The generic archives (Exoplanet Archive, Gaia, Hipparcos, Legacy Survey, Fink conesearch, MAST) are then queried there as field context: they show which stars and observations occupy that line of sight, but they cannot identify the moving object.

**How.** Horizons row 0 gives RA = 276.377125, Dec = -25.078361 deg; use it with a 20 arcsec cone for the generic archives.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **designation:** 433
- **epoch:** 2026-12-01T00:00 UTC
- **ra:** 276.377
- **dec:** -25.0784
- **radius_arcsec:** 20

**Result.**

- **name:** 433 Eros
- **ra:** 276.377
- **dec:** -25.0784
- **ra_hms:** 18h25m30.51s
- **dec_dms:** -25d04m42.1s
- **horizons_date_ut:** 2026-Dec-01 00:00
- **delta_au:** 2.58689
- **sto_angle_deg:** 14.8585

**Interpretation.** At 2026-12-01T00:00 UTC Horizons places 433 Eros at RA 18h25m30.51s, Dec -25d04m42.1s (delta = 2.587 au). The generic cone queries below are therefore a snapshot of the field at that epoch; only the SBDB, Horizons, MPC and Fink SSO results describe the asteroid itself.

**Caveats & limitations.**

- The position is valid only for the stated epoch; the asteroid moves (Eros ~0.6 deg/day, Ceres ~0.5 deg/day near this date).
- Stars, galaxies and archival observations found in the cone are not counterparts of the asteroid.
- The fixed epoch (not today's date) is chosen so the dossier is reproducible from the cache.

**Evidence & links.**

- EV-HUB-0008
## 16. NASA Exoplanet Archive (pscomppars): cone search for confirmed planets and their host stars

*Step key:* `nea_eros` · *UTC:* 2026-12-21T20:08:58Z

**Why (for astronomers).** The NASA Exoplanet Archive's pscomppars table is the authoritative list of confirmed exoplanets and their host-star positions. A cone query tells us whether this sky position is a known planetary system and supplies the planet's period, transit depth, duration and radius, anchoring the dossier to a vetted reference rather than to a bare coordinate. For this asteroid dossier the cone is centred on the object's Horizons-predicted position at 2026-12-01T00:00 UTC: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.

**How.** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** 20
- **query:** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,discoverymethod,sy_vmag from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))

**Outputs.**

- **evidence:**
  - EV-HUB-0012
- **link:** https://exoplanetarchive.ipac.caltech.edu/

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 20
- **error:** n/a

**Interpretation.** No confirmed planet in pscomppars within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361): the position is not a known confirmed-planet system in the archive (which does not rule out unconfirmed candidates or planets outside the cone).

**Caveats & limitations.**

- pscomppars stores host-star coordinates, not planet positions.
- Parameters are literature composites that change over time; the retrieval timestamp is in the evidence record.
- No match means no confirmed planet in this cone, not that the star has no planets.
- Cone centred on the Horizons-predicted position at 2026-12-01T00:00 UTC; the asteroid moves, so positional matches are field context at that epoch, not the asteroid.

**Evidence & links.**

- EV-HUB-0012
- <https://exoplanetarchive.ipac.caltech.edu/>
## 17. Gaia DR3 (gaiadr3.gaia_source): cone search for the nearest Gaia DR3 source(s)

*Step key:* `gaia_eros` · *UTC:* 2026-12-21T20:09:05Z

**Why (for astronomers).** Gaia DR3 provides the most precise optical positions, parallaxes, proper motions and astrometric-quality indicators (RUWE) available for stars at this position. Matching the cone centre to the nearest Gaia source identifies the stellar counterpart and tests whether its astrometry is consistent with a single star (RUWE <= 1.4) or hints at an unresolved companion. For this asteroid dossier the cone is centred on the object's Horizons-predicted position at 2026-12-01T00:00 UTC: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.

**How.** SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556)) — TOP 10 rows returned by the TAP cone query, filtered to the cone radius in Python and sorted by separation.

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **RUWE (renormalised unit-weight error).** RUWE is the square root of the reduced chi-square of the astrometric fit, renormalised so that a typical single star has RUWE ~ 1.0. Values above ~1.4 indicate that the five-parameter single-star model fits poorly, which is commonly caused by an unresolved binary companion (or occasionally by a crowded/blended source or poor astrometry). RUWE > 1.4 is a useful screening flag, not proof of a companion: follow-up with radial velocities, imaging or Hipparcos-Gaia acceleration analysis is needed to confirm one. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** 20
- **query:** SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 276.3771250, -25.0783611, 0.0055556))

**Outputs.**

- **evidence:**
  - EV-HUB-0013
- **link:** https://gea.esac.esa.int/archive/

**Result.**

- **status:** ok
- **n_results:** 10
- **n_matches:** 10
- **radius_arcsec:** 20
- **error:** n/a
- **nearest:**
  - **id:** 4077169233930859008
  - **name:** 4077169233930859008
  - **ra:** 276.378
  - **dec:** -25.0774
  - **separation_arcsec:** 3.833
  - **properties:**
    - **parallax:** 0.272842
    - **parallax_error:** 0.637092
    - **pmra:** 4.03046
    - **pmdec:** -4.0081
    - **ruwe:** 0.939109
    - **phot_g_mean_mag:** 19.7884
    - **bp_rp:** 1.75662

**Interpretation.** 10 Gaia DR3 source(s) within 20 arcsec; nearest source_id 4077169233930859008 at 3.833 arcsec (G = 19.79 mag, parallax = 0.2728 +/- 0.6371 mas, pmRA = 4.03, pmDec = -4.008 mas/yr, RUWE = 0.9391). RUWE <= 1.4 is consistent with a good single-star astrometric solution. The query hit its TOP-10 cap without an ORDER BY distance, so the count is a lower limit and the nearest reported is the nearest among the returned rows, not necessarily the closest Gaia source in the cone.

**Caveats & limitations.**

- Gaia DR3 positions refer to epoch J2016.0; no proper-motion propagation to another epoch is applied here.
- The TAP query is capped at TOP 10 rows and does not order them by distance; in crowded fields (e.g. the Eros field) the returned rows are an arbitrary subset, so the count is a lower limit and the 'nearest' is the nearest among the rows returned, not necessarily the closest Gaia source in the cone.
- RUWE > 1.4 is a screening flag for a poor single-star fit, not proof of a companion (some faint sources have no RUWE at all).
- Cone centred on the Horizons-predicted position at 2026-12-01T00:00 UTC; the asteroid moves, so positional matches are field context at that epoch, not the asteroid.

**Evidence & links.**

- EV-HUB-0013
- <https://gea.esac.esa.int/archive/>
## 18. Hipparcos-2 (VizieR I/311/hip2): cone search for a Hipparcos-2 counterpart

*Step key:* `hip2_eros` · *UTC:* 2026-12-21T20:09:05Z

**Why (for astronomers).** Hipparcos-2 is the historical space-astrometry catalogue (epoch J1991.25) used by the hipparcos_astrometry project for long-baseline proper-motion anomalies. Checking it here tells us whether a Hipparcos counterpart exists; most faint planet hosts (V > 9) are absent, which is itself useful to record honestly. For this asteroid dossier the cone is centred on the object's Horizons-predicted position at 2026-12-01T00:00 UTC: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.

**How.** {"-source": "I/311/hip2", "-c": "276.377125 -25.078361", "-c.rs": "20", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"} — VizieR ASU TSV query on the Harvard mirror (I/311/hip2), position at epoch J1991.25; at most 5 rows.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** 20
- **query:**
  - **-source:** I/311/hip2
  - **-c:** 276.377125 -25.078361
  - **-c.rs:** 20
  - **-out:** HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag
  - **-out.max:** 5

**Outputs.**

- **evidence:**
  - EV-HUB-0014
- **link:** https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 20
- **error:** n/a

**Interpretation.** No Hipparcos-2 star within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361). Hipparcos is complete only to about V ~ 7-9, so a faint (V ~ 12) exoplanet host is expected to be absent; this is an honest non-match, not a failure.

**Caveats & limitations.**

- Hipparcos is magnitude-limited (complete to about V ~ 7-9); an empty result for a V ~ 12 host is expected.
- Hipparcos-2 positions are at epoch J1991.25; without proper-motion propagation the separation from a J2000 position grows with the star's motion.
- The VizieR ASU query returns at most 5 rows (-out.max=5).
- Cone centred on the Horizons-predicted position at 2026-12-01T00:00 UTC; the asteroid moves, so positional matches are field context at that epoch, not the asteroid.

**Evidence & links.**

- EV-HUB-0014
- <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2>
## 19. Legacy Survey DR10 (Data Lab Tractor): box + angular-separation search for Legacy Survey DR10 Tractor sources

*Step key:* `datalab_eros` · *UTC:* 2026-12-21T20:09:08Z

**Why (for astronomers).** The Legacy Survey DR10 Tractor catalogue is the ground-based optical imaging counterpart used by the legacysurvey_asteroids project. A small positional search gives the nearest optical sources and their griz photometry, showing what the field looks like in deep imaging and providing an independent cross-check on the Gaia position. For this asteroid dossier the cone is centred on the object's Horizons-predicted position at 2026-12-01T00:00 UTC: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.

**How.** select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 276.370991 and 276.383259)) and dec between -25.083917 and -25.072806 — RA/Dec box with 1/cos(dec) margin, filtered by angular separation in Python; capped at TOP 200 rows (n_results = rows returned in the box, n_matches = rows within 20 arcsec).

> **Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. <https://www.legacysurvey.org/dr10/description/> <https://doi.org/10.3847/1538-3881/ab089d>

> **The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. <https://www.legacysurvey.org/dr10/description/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** 20
- **query:** select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,ref_cat,ref_id,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 276.370991 and 276.383259)) and dec between -25.083917 and -25.072806

**Outputs.**

- **evidence:**
  - EV-HUB-0015
- **link:** https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 20
- **error:** n/a

**Interpretation.** Legacy Survey DR10 Tractor returned 0 source(s) in the box but none within 20 arcsec of 433 Eros (RA 276.377125, Dec -25.078361); the position may be outside the ~20,000 deg^2 DR10 footprint or the sources may be below the Tractor detection limit.

**Caveats & limitations.**

- Data Lab TAP is slow and occasionally returns JDBC pool errors; the helper retries, and a failure is recorded rather than hidden.
- The query is an RA/Dec box with a 1/cos(dec) margin capped at TOP 200 rows, then filtered by angular separation in Python; in very crowded fields the cap could omit sources.
- Tractor photometry is forward-modelled and handles blending, but bright-star artefacts and low-S/N faint sources remain.
- Legacy Survey is static imaging over ~20,000 deg^2; no match may simply mean the field is outside the footprint.
- Cone centred on the Horizons-predicted position at 2026-12-01T00:00 UTC; the asteroid moves, so positional matches are field context at that epoch, not the asteroid.

**Evidence & links.**

- EV-HUB-0015
- <https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15>
## 20. Fink/LSST alert conesearch: conesearch for Rubin/LSST alerts

*Step key:* `fink_cone_eros` · *UTC:* 2026-12-21T20:09:08Z

**Why (for astronomers).** Fink is the public broker for Rubin/LSST difference-imaging alerts (the rubin_asteroids project's data source). A conesearch at the position checks whether any alert (transient, variable or moving object) has been reported there; alerts are time-domain events, so an empty result is common and must be reported as such. For this asteroid dossier the cone is centred on the object's Horizons-predicted position at 2026-12-01T00:00 UTC: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.

**How.** {"ra": 276.37712500000004, "dec": -25.07836111111111, "radius": 60.0, "n": 20, "output-format": "json"} — Fink /api/v1/conesearch (radius 60 arcsec, n=20); rows are Rubin/LSST alert diaSources/diaObjects at their own epochs.

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** 60
- **query:**
  - **ra:** 276.377
  - **dec:** -25.0784
  - **radius:** 60
  - **n:** 20
  - **output-format:** json

**Outputs.**

- **evidence:**
  - EV-HUB-0016
- **link:** https://lsst.fink-portal.org/

**Result.**

- **status:** empty
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** 60
- **error:** n/a

**Interpretation.** Fink returned no Rubin/LSST alert rows within 60 arcsec at query time. Most positions have no alert; this does not mean the position has never been observed by Rubin.

**Caveats & limitations.**

- Fink/LSST alerts are difference-image detections at their own epochs; a positional coincidence is a lead, not an identification.
- The Fink conesearch radius is fixed at ~60 arcsec, larger than the dossier cone, so reported separations can exceed the cone radius.
- An empty list means no matching alerts are currently served; it does not mean Rubin never observed the field.
- Cone centred on the Horizons-predicted position at 2026-12-01T00:00 UTC; the asteroid moves, so positional matches are field context at that epoch, not the asteroid.

**Evidence & links.**

- EV-HUB-0016
- <https://lsst.fink-portal.org/>
## 21. MAST observations (CAOM cone): CAOM cone search for observations

*Step key:* `mast_eros` · *UTC:* 2026-12-21T20:13:29Z

**Why (for astronomers).** MAST is the archive of TESS, Kepler, JWST and Hubble observations used across AstroScout. A CAOM cone query lists every observation whose footprint overlaps this position and summarises which missions have looked there, which is the starting point for any follow-up data search. For this asteroid dossier the cone is centred on the object's Horizons-predicted position at 2026-12-01T00:00 UTC: any match is field context at that epoch (stars, galaxies, archival observations), not an identification of the moving object.

**How.** {"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 276.37712500000004, "dec": -25.07836111111111, "radius": 0.005555555555555556}} — Service used: Mast.Caom.Cone. Rows are CAOM observations whose footprint overlaps the cone; 'n_results'/'n_matches' count every row returned. 'nearest' is the observation whose field centre (s_ra/s_dec) lies closest to the cone centre; wide-field images can have centres far away. 'examples' lists the nearest distinct observations.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** 20
- **query:**
  - **service:** Mast.Caom.Cone
  - **format:** json
  - **params:**
    - **ra:** 276.377
    - **dec:** -25.0784
    - **radius:** 0.00555556

**Outputs.**

- **evidence:**
  - EV-HUB-0017
- **link:** https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html

**Result.**

- **status:** ok
- **n_results:** 9
- **n_matches:** 9
- **radius_arcsec:** 20
- **error:** n/a
- **nearest:**
  - **id:** rings.v3.skycell.0777.075.stk.g
  - **name:** rings.v3.skycell.0777.075.stk.g
  - **ra:** 276.364
  - **dec:** -24.9956
  - **separation_arcsec:** 300.984
  - **properties:**
    - **obs_collection:** PS1
    - **instrument_name:** GPC1
    - **target_name:** 0777.075
    - **t_exptime:** 1100
    - **proposal_id:** n/a
    - **dataproduct_type:** image
- **by_collection:**
  - ["PS1", 5]
  - ["HLSP", 2]
  - ["TESS", 2]

**Interpretation.** 9 MAST CAOM observation(s) have footprints overlapping the 20 arcsec cone; counts by collection: PS1 5, HLSP 2, TESS 2. The nearest field centre is rings.v3.skycell.0777.075.stk.g (PS1, GPC1) with s_ra/s_dec 300.98 arcsec from the cone centre. These are archival observations of the field/target (wide-field images such as TESS FFIs or PS1 skycells often have centres far from the cone), not detections of a new source.

**Caveats & limitations.**

- Mast.Caom.Cone returns every observation whose footprint overlaps the cone, including wide-field TESS FFIs and archival HST/JWST pointings that are not targeted at this exact position.
- Counts are observation-level rows, not unique targets, and no data products are downloaded or analysed here.
- Proprietary or pending observations may be listed but not yet available for download.
- Cone centred on the Horizons-predicted position at 2026-12-01T00:00 UTC; the asteroid moves, so positional matches are field context at that epoch, not the asteroid.

**Evidence & links.**

- EV-HUB-0017
- <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
## 22. DESI DR1: record that DESI DR1 is not queried

*Step key:* `desi_eros` · *UTC:* 2026-12-21T20:13:30Z

**Why (for astronomers).** DESI DR1 is a spectroscopic survey; the hub does not use a public positional TAP cone service for it, so no DESI query is made and no DESI result is claimed. Recording this explicitly prevents an empty entry from being mistaken for a non-detection.

**How.**  — not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here

> **DESI spectra.** DESI uses 5,000 robotically positioned optical fibres to obtain simultaneous spectra (0.36-1.8 micron, resolving power ~2000-5000) of galaxies, quasars and stars over 14,000 deg^2. Each spectrum is wavelength-calibrated, sky-subtracted and flux-calibrated; the Redrock pipeline fits a redshift and spectral type (GALAXY, QSO, STAR), and the emission-line pipeline measures line fluxes. DESI's primary science is cosmology (baryon acoustic oscillations, dark energy), but its spectra also provide stellar parameters and redshifts for millions of stars, including exoplanet hosts that happen to fall in the footprint. <https://data.desi.lbl.gov/doc/releases/dr1/>

**Inputs.**

- **cone_centre:** 433 Eros (RA 276.377125, Dec -25.078361)
- **radius_arcsec:** n/a
- **query:** 

**Outputs.**

- **evidence:** []
- **link:** https://data.desi.lbl.gov/public/dr1/

**Result.**

- **status:** not_queried
- **n_results:** 0
- **n_matches:** 0
- **radius_arcsec:** n/a
- **error:** n/a

**Interpretation.** DESI DR1 was not queried: it is a spectroscopic survey and the hub does not use a public positional TAP cone service for it. No DESI match or non-detection is claimed.

**Caveats & limitations.**

- DESI DR1 is spectroscopic and has no public positional TAP cone service used here; no DESI data were queried.
- No DESI non-detection or match should be inferred from this dossier.

**Evidence & links.**

- <https://data.desi.lbl.gov/public/dr1/>
## 23. Assemble the dossier for 433 Eros

*Step key:* `dossier_eros` · *UTC:* 2026-12-21T20:13:30Z

**Why (for astronomers).** A dossier gathers every archive's answer for one sky position into a single, auditable record: per service the status (ok / empty / failed / not queried), how many rows came back, the nearest counterpart with its angular separation, key properties and a clickable link. Presenting all archives together makes it possible to see which counterparts agree and which archives simply do not cover this kind of object.

**How.** Collect the per-service records produced by the logged queries, sort them into the standard service order and summarise counts.

> **Cross-matching across archives.** Cross-matching means finding the same physical object in independent catalogues using sky position (and optionally proper motion or colour). Because catalogues have different epochs, resolutions and uncertainties, a match is only as trustworthy as its separation relative to the combined astrometric errors and the local source density. AstroScout always reports the separation and the number of candidate counterparts so that chance alignments can be judged rather than assumed away. <https://www.ivoa.net/documents/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **target:**
  - **name:** 433 Eros
  - **designation:** 433
  - **kind:** asteroid
  - **ra:** 276.377
  - **dec:** -25.0784
  - **ra_hms:** 18h25m30.51s
  - **dec_dms:** -25d04m42.1s
  - **ra_hms_colon:** 18:25:30.51
  - **radius_arcsec:** 20
  - **epoch:** 2026-12-01T00:00 UTC
  - **resolved_by:** JPL SBDB + JPL Horizons position
  - **position_note:** Cone centre is the JPL Horizons geocentric astrometric position at 2026-12-01T00:00 UTC (RA 18 25 30.51, Dec -25 04 42.1); the asteroid moves, so generic-archive matches are field context at that epoch, not identifications of the asteroid.

**Result.**

- **counts:**
  - **ok:** 5
  - **empty:** 5
  - **failed:** 0
  - **not_queried:** 1
  - **total:** 11
- **nearest_matches:**
| service | id | name | separation_arcsec |
| --- | --- | --- | --- |
| gaia_archive | 4077169233930859008 | 4077169233930859008 | 3.833 |
| mast | rings.v3.skycell.0777.075.stk.g | rings.v3.skycell.0777.075.stk.g | 300.984 |
| jpl_sbdb | 433 | 433 Eros | n/a |
| jpl_horizons | 2026-Dec-01 00:00 | 2026-Dec-01 00:00 | 0 |
- **dossier_table:** \| Service \| Status \| Matches / rows \| Nearest match (RA, Dec deg) \| Sep (arcsec) \| Key properties \| Link \|
\| --- \| --- \| --- \| --- \| --- \| --- \| --- \|
\| NASA Exoplanet Archive (pscomppars) \| empty \| 0 / 0 \| — \| — \|  \| [open](https://exoplanetarchive.ipac.caltech.edu/) \|
\| Gaia DR3 (gaiadr3.gaia_source) \| ok \| 10 / 10 \| 4077169233930859008 (276.377504, -25.077353) \| 3.83 \| parallax=0.2728; parallax_error=0.6371; pmra=4.03; pmdec=-4.008; ruwe=0.9391 \| [open](https://gea.esac.esa.int/archive/) \|
\| Hipparcos-2 (VizieR I/311/hip2) \| empty \| 0 / 0 \| — \| — \|  \| [open](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2) \|
\| Legacy Survey DR10 (Data Lab Tractor) \| empty \| 0 / 0 \| — \| — \|  \| [open](https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15) \|
\| Fink/LSST alert conesearch \| empty \| 0 / 0 \| — \| — \|  \| [open](https://lsst.fink-portal.org/) \|
\| MAST observations (CAOM cone) \| ok \| 9 / 9 \| rings.v3.skycell.0777.075.stk.g (276.364192, -24.995580) \| 300.98 \| collections: PS1 5, HLSP 2, TESS 2 \| [open](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) \|
\| JPL Small-Body Database \| ok \| 1 / 1 \| 433 Eros \| n/a \| 433 Eros (Amor); H=10.40, D=16.84 km, a=1.46 au, e=0.223, i=10.8 deg, P=643 d \| [open](https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433) \|
\| JPL Horizons ephemeris \| ok \| 2 / 2 \| 2026-Dec-01 00:00 (276.377125, -25.078361) \| 0.00 \| date_ut=2026-Dec-01 00:00; delta_au=2.587; deldot_km_s=9.897; sto_angle_deg=14.86; ra_hms=18 25 30.51 \| [open](https://ssd.jpl.nasa.gov/horizons/) \|
\| Minor Planet Center observations \| ok \| 0 / 21303 \| — \| — \| 21,303 OBS80 lines; 1893 10 29.4132 -> 2026 09 19.038792 \| [open](https://www.minorplanetcenter.net/db_search/show_object?object_id=433) \|
\| Fink/LSST Solar System detections \| empty \| 0 / 0 \| — \| — \|  \| [open](https://lsst.fink-portal.org/) \|
\| DESI DR1 \| not_queried \| 0 / 0 \| — \| — \| not queried: DESI DR1 is a spectroscopic survey with no public positional TAP cone service used here \| [open](https://data.desi.lbl.gov/public/dr1/) \|

**Interpretation.** For 433 Eros the hub attempted 11 services: 5 returned at least one positional/object match, 5 responded with zero rows, 0 failed and 1 was deliberately not queried (DESI). The nearest counterparts and their separations are listed in the dossier table; matches are positional candidates, not discovery claims.

**Caveats & limitations.**

- Different archives have different epochs, resolutions and passbands; a separation in arcseconds alone does not prove physical association.
- An empty result is not a failure and not evidence of absence: it can reflect magnitude limits (Hipparcos), footprint (Legacy Survey), or alert coverage (Fink).
- Failed services are recorded with their error and evidence; the dossier remains usable without them.

**Evidence & links.**

- EV-HUB-0012
- EV-HUB-0013
- EV-HUB-0014
- EV-HUB-0015
- EV-HUB-0016
- EV-HUB-0017
- EV-HUB-0007
- EV-HUB-0008
- EV-HUB-0009
- EV-HUB-0010
- EV-HUB-0011
- <https://www.legacysurvey.org/viewer?ra=276.3771250&dec=-25.0783611&layer=ls-dr10&zoom=15>
## 24. Scan the workspace for every project's latest results.json

*Step key:* `ledger_scan` · *UTC:* 2026-12-21T20:13:30Z

**Why (for astronomers).** AstroScout is a workspace of independent pipelines, each writing its own run directory with a machine-readable results.json. A single master ledger that points at the latest run of every project lets a reader see all candidates and verdicts in one place and jump straight to the underlying report, evidence register and log for each one.

**How.** Walk runs/<project>/<run_id>/results.json, exclude the crossmatch_hub's own runs and non-project directories (e.g. smoke), order run directories by name (UTC timestamps), and keep the newest readable results.json per project. Projects with no results are listed separately.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **runs_dir:** runs
- **excluded:**
  - crossmatch_hub

**Outputs.**

- **reports/candidate_ledger.md:** written
- **run copy:** candidate_ledger.md

**Result.**

- **projects_with_results:**
  - alert_dossier
  - desi_spectra
  - gaia_astrometry
  - hipparcos_astrometry
  - host_catalog
  - injection_recovery
  - jwst_followup
  - kepler_exoplanets
  - legacysurvey_asteroids
  - literature_prior
  - rubin_asteroids
  - tess_exoplanets
  - time_audit
- **projects_without_results:** []
- **skipped_runs:** {}

**Interpretation.** 13 project(s) have results at ledger build time (alert_dossier, desi_spectra, gaia_astrometry, hipparcos_astrometry, host_catalog, injection_recovery, jwst_followup, kepler_exoplanets, legacysurvey_asteroids, literature_prior, rubin_asteroids, tess_exoplanets, time_audit); 0 known project(s) have no results yet (none). The ledger is rebuilt from scratch on every hub run, so projects that finish later are picked up automatically the next time the hub (or the top-level run_all) runs.

**Caveats & limitations.**

- Only the latest run per project is included; earlier runs are not deleted and remain accessible in runs/<project>/.
- Verdict strings and metrics are copied verbatim from each project's results.json; the hub does not re-run or re-validate the analyses.
- Different projects store different fields; the generic extractor omits fields it cannot find rather than guessing.
## 25. Aggregate verdicts, candidate names, key metrics and evidence counts into the ledger

*Step key:* `ledger_aggregate` · *UTC:* 2026-12-21T20:13:30Z

**Why (for astronomers).** The summary table is the workspace-level view: project, latest run, verdict, object/candidate names, selected numeric metrics, evidence count and links to the run's report, evidence register, log and results. The per-project detail sections carry the normalised vetting checks so a reader can compare how each pipeline justified its verdict.

**How.** Generic extraction: verdict/status, object names from target/targets/object/candidate fields, up to 10 selected numeric metrics found breadth-first in nested dicts, checks normalised to check/value/verdict, evidence count from evidence_ids / evidence_count / evidence.json.

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **projects:**
  - alert_dossier
  - desi_spectra
  - gaia_astrometry
  - hipparcos_astrometry
  - host_catalog
  - injection_recovery
  - jwst_followup
  - kepler_exoplanets
  - legacysurvey_asteroids
  - literature_prior
  - rubin_asteroids
  - tess_exoplanets
  - time_audit

**Result.**

- **table:** \| Project \| Latest run \| Verdict \| Object(s) \| Key metrics \| Evidence \|
\| --- \| --- \| --- \| --- \| --- \| --- \|
\| `alert_dossier` \| 20261221T190830Z \| alert_dossier_built \| — \| snr=7.184; ruwe=0.9807; parallax_mas=1.088; radius=15 \| 7 \|
\| `desi_spectra` \| 20261221T100714Z \| no_known_exoplanet_host_in_tile (exoplanet_hosts.verdict); consistent (targets.qso.verdict) \| qso, galaxy, star \| chi2=3.118e+04; redshift=2.252 \| 21 \|
\| `gaia_astrometry` \| 20261221T100743Z \| n/a \| 51 Peg, 55 Cnc, HD 142, HD 162020, HD 189733, HD 206893, HD 209458, HD 39091 \| residuals=0.3487; n_flagged=7; n_hosts=16 \| 22 \|
\| `hipparcos_astrometry` \| 20261221T100903Z \| screening_of_known_hosts_acceleration_candidates_no_new_discoveries \| gam Cep, tau Boo, HD 206893, HD 39091, eps Eri, HR 8799, bet Pic, ups And \| n_flagged=8; n_hosts=15 \| 22 \|
\| `host_catalog` \| 20261221T195353Z \| host_catalog_built_with_negative_evidence \| pi Men c, HD 39091, HR 858 b, HR 858, HD 50554 d, HD 50554, HD 73344 b, HD 73344 \| n_flagged=0; n_hosts=10 \| 44 \|
\| `injection_recovery` \| 20261221T190251Z \| n/a \| pi Men c, HD 39091 \| period=6.268; depth=269.4; snr=62.09; duration=0.12; radius=2.107 \| 8 \|
\| `jwst_followup` \| 20261221T095750Z \| co2_band_detected_characterisation_of_known_planet \| WASP-39 b, WASP-39 \| period=4.055; depth=2.343; duration=2.803; radius=14.34 \| 24 \|
\| `kepler_exoplanets` \| 20261221T095732Z \| recovered_known_planet \| Kepler-2 b, HAT-P-7 b, HAT-P-7 \| period=2.205; depth=5903; snr=2729; residuals=1529; duration=0.15; radius=16.93 \| 6 \|
\| `legacysurvey_asteroids` \| 20261221T095826Z \| host_identified_in_dr10_saturated_photometry_approximate_dilution_neg… (wasp39.verdict); non_detection_expected_no_cont… \| — \| period=4.055; depth=2.343; ruwe=1.059; redshift=21; parallax_mas=4.643; duration=2.803; radius=14.34 \| 36 \|
\| `literature_prior` \| 20261221T190315Z \| literature_prior_check_completed \| WASP-39 b, pi Men c, (433) Eros \| — \| 17 \|
\| `rubin_asteroids` \| 20261221T095757Z \| verified_known_solar_system_objects \| 2006 KC102, 2003 BU55, 2010 LD94, 2001 ON57, 2001 TB192 \| residuals=0.2694; n_targets=5; n_detections=437 \| 32 \|
\| `tess_exoplanets` \| 20261221T095710Z \| recovered_known_planet \| pi Men c, HD 39091 \| period=6.268; depth=270.3; snr=62.22; duration=0.12; radius=2.107 \| 4 \|
\| `time_audit` \| 20261221T190935Z \| time_standard_audit_completed \| — \| n_targets=4; n_detections=253 \| 26 \|

**Interpretation.** Each row links back to the run directory that produced it. The ledger reports what the projects claim, with their evidence counts, as a triage index; it is not an independent verification of any candidate.

**Caveats & limitations.**

- Metric names are canonicalised by the extractor (e.g. period, depth_ppm, snr, chi2, residuals, ruwe, n_targets); the original JSON path is preserved in reports/candidate_ledger.md.
- A project whose results.json uses an unexpected schema still appears in the ledger with whatever fields could be extracted.
## 26. Write the evidence-backed report, dossier tables, master ledger and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T20:13:30Z

**Why (for astronomers).** A cross-match is only useful if an astronomer can audit where every counterpart came from. The report embeds the per-service dossier tables, cross-archive agreement notes, the master ledger, limitations, reproduction steps and the full evidence register (exact query URLs, retrieval times, raw response copies and SHA-256 hashes).

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/crossmatch_hub.md; results.json holds both dossiers and the ledger; candidate_ledger.md is written to reports/ and to the run directory.

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **candidate_ledger:** candidate_ledger.md
- **reports_candidate_ledger:** reports/candidate_ledger.md

**Result.**

- **verdict:** dossiers_built_and_ledger_aggregated
- **n_dossiers:** 2
- **evidence_count:** 17
- **ledger_projects:**
  - alert_dossier
  - desi_spectra
  - gaia_astrometry
  - hipparcos_astrometry
  - host_catalog
  - injection_recovery
  - jwst_followup
  - kepler_exoplanets
  - legacysurvey_asteroids
  - literature_prior
  - rubin_asteroids
  - tess_exoplanets
  - time_audit

**Interpretation.** The run directory is now self-contained: 2 dossier tables, cross-archive agreement notes, the master ledger covering 13 project(s) and 17 evidence items let a reader trace every row back to the exact query URL, raw response bytes and SHA-256 hash. The report states explicitly that matches are positional candidates and that DESI DR1 was not queried.

**Caveats & limitations.**

- Archive values change over time; each evidence record preserves the retrieval timestamp and raw bytes for this run.
- The report and ledger are a snapshot: re-running the hub refreshes cached values and picks up other projects' newest results.json.

**Evidence & links.**

- [EV-HUB-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29&format=json)
- [EV-HUB-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+217.3266477%2C+-3.4444994%2C+0.0055556%29%29)
- [EV-HUB-0003](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=217.326648+-3.444499&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HUB-0004](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+217.321082+and+217.332213%29%29+and+dec+between+-3.450055+and+-3.438944)
- [EV-HUB-0005](https://api.lsst.fink-portal.org/api/v1/conesearch?ra=217.3266477&dec=-3.4444994&radius=60.0&n=20&output-format=json)
- [EV-HUB-0006](https://mast.stsci.edu/api/v0/invoke)
- [EV-HUB-0007](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=433&phys-par=1&ca-data=1)
- [EV-HUB-0008](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%27433%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272026-12-01%27&STOP_TIME=%272026-12-02%27&STEP_SIZE=%271d%27&QUANTITIES=%271%2C20%2C24%27&CSV_FORMAT=%27YES%27)
- [EV-HUB-0009](https://data.minorplanetcenter.net/api/get-obs)
- [EV-HUB-0010](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json)
- [EV-HUB-0011](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=Eros&output-format=json)
- [EV-HUB-0012](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29&format=json)
- [EV-HUB-0013](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+276.3771250%2C+-25.0783611%2C+0.0055556%29%29)
- [EV-HUB-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=276.377125+-25.078361&-c.rs=20&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5)
- [EV-HUB-0015](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cref_cat%2Cref_id%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+276.370991+and+276.383259%29%29+and+dec+between+-25.083917+and+-25.072806)
- [EV-HUB-0016](https://api.lsst.fink-portal.org/api/v1/conesearch?ra=276.37712500000004&dec=-25.07836111111111&radius=60.0&n=20&output-format=json)
- [EV-HUB-0017](https://mast.stsci.edu/api/v0/invoke)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T20:13:30Z · Steps: 26

### Summary

Built 2 dossiers (WASP-39 b / WASP-39; 433 Eros) with 17 evidence items; dossier 1 services ok/empty/failed: 4/2/0; dossier 2: 5/5/0; ledger covers 13 project(s).

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **candidate ledger:** `candidate_ledger.md`
- **reports/candidate_ledger.md:** `../reports/candidate_ledger.md`

### Suggested next steps

- Re-run the hub (or the top-level run_all) after other projects finish so the master ledger picks up their latest results.json.
- For a specific candidate, open its linked run report and evidence register from the ledger and check the separations and caveats quoted here.
- For an arbitrary position use `cone --ra ... --dec ... --radius ...`; for a named planet or asteroid use `dossier --name "..."`.
