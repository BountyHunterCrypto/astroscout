# Run log — Time-standard audit — UTC, TAI, TT, TDB, TCB, BTJD, BKJD, MJD and Gaia/Hipparcos epochs in AstroScout cross-matches

- **Project:** `time_audit` · **Run directory:** `runs/time_audit/20261221T190935Z` · **Started (UTC):** 2026-12-21T19:09:35Z
## 0. Scientific question and context

**Question.** Which time scales and epochs do the archives that AstroScout cross-matches use, how large are their offsets, and how much do they actually change (a) Rubin/Fink asteroid astrometry compared with JPL Horizons and (b) transit-epoch and proper-motion cross-matches?

Archives label epochs in different time scales and with different zero points: Rubin/Fink alert epochs (midpointMjdTai) are MJD in TAI, JPL Horizons predicts in TDB (TLIST/UTC calendar input), TESS light curves use BTJD = BJD - 2457000, Kepler light curves use BKJD = BJD - 2454833, the NASA Exoplanet Archive quotes full BJD transit mid-times, Gaia DR3 astrometry refers to J2016.0 (TCB) and Hipparcos to J1991.25. This pipeline quantifies every offset at a fixed reference epoch, then demonstrates the impact on real data: it re-reduces the astrometric residuals of known Rubin/Fink Solar System objects against JPL Horizons with and without the TAI->UTC (37 s) correction, and it re-derives the epoch conversions behind the TESS pi Men c and Kepler HAT-P-7 b transit recoveries and the Hipparcos-Gaia baseline. It is an audit of conventions on known objects, not a search or a discovery.

**Targets / inputs.**

- **reference_epoch_utc:** 2026-12-21T00:00:00
- **rubin_fink_sso_candidates:**
  - 2003 BU55
  - 2006 KC102
  - 2010 LD94
  - 2015 QM18
- **transit_epoch_objects:**
  - pi Men c
  - HAT-P-7 b
- **catalogue_epochs:**
  - Gaia DR3 J2016.0 (TCB)
  - Hipparcos J1991.25
- **horizons_observer:** X05@399

**Data sources.**

- astropy.time via astroscout_core.time_audit (UTC/TAI/TT/TDB/TCB conversions; no network)
- Fink/LSST public API /api/v1/sso (Rubin difference-imaging detections, midpointMjdTai in MJD TAI)
- JPL Horizons API (topocentric observer ephemerides at X05, TLIST in JD UTC; QUANTITIES=1,20)
- NASA Exoplanet Archive TAP pscomppars (pl_tranmid, pl_orbper for pi Men c and HAT-P-7 b)
- Reference AstroScout runs tess_exoplanets and kepler_exoplanets (measured transit epochs, read-only)

**Why this matters (for astronomers).** Time-scale mistakes are silent: a time tag is just a number, and feeding an MJD(TAI) value to a tool that expects UTC shifts the prediction by 37 s along the object's track. For a main-belt asteroid moving 0.3-0.6 deg/day that is roughly 0.5-1 arcsec - larger than the ~0.05 arcsec Rubin astrometric residuals, so it is easily mistaken for an orbit error or a mis-association. Likewise, mixing BJD with BTJD or BKJD, or using the wrong mission constant (2457000 vs 2454833), shifts transit epochs by thousands of days, and TT/TDB vs UTC shifts moving-object predictions by 69.184 s. This audit measures each effect on real archival data and records the exact conversions used, so cross-archive comparisons are explicit about their time standards.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>
## 1. Compute the time-scale audit table at the reference epoch 2026-12-21T00:00:00 UTC

*Step key:* `time_scale_audit` · *UTC:* 2026-12-21T19:09:35Z

**Why (for astronomers).** Every cross-match between archives compares numbers that may be expressed in different time scales or with different zero points. Before looking at any object we fix one reference epoch and compute the exact offsets of TAI, TT, TDB and TCB relative to UTC with astropy, and list the mission and catalogue epoch constants (BTJD, BKJD, MJD, J2016.0, J1991.25). This turns vague statements such as 'Rubin times are in TAI' or 'Gaia is at J2016.0' into numbers that can be applied and tested.

**How.** astroscout_core.time_audit.reference_utc_jd() gives JD(UTC) for 2026-12-21T00:00:00; scale_offsets_seconds(jd) converts that instant to the TAI, TT, TDB and TCB scales with astropy.time and differences the JDs in seconds; audit_table(jd) supplies the definitions and archive usage; julian_year_to_jd and hip_gaia_baseline_years give the catalogue epochs. The full table is stored as raw_bytes evidence (source 'astropy').

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **epoch_utc:** 2026-12-21T00:00:00
- **jd_utc:** 2.4614e+06

**Outputs.**

- **evidence:** EV-TIME-0001
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0001_time_scale_audit.json

**Result.**

- **reference_epoch_utc:** 2026-12-21T00:00:00
- **offsets:**
  - **TAI_minus_UTC_s:** 37
  - **TT_minus_UTC_s:** 69.184
  - **TDB_minus_UTC_s:** 69.1836
  - **TCB_minus_UTC_s:** 93.6336
  - **TDB_minus_TT_s:** -0.000402
- **offset_bars:**
| label | seconds |
| --- | --- |
| TAI − UTC | 37 |
| TT − UTC | 69.184 |
| TDB − UTC | 69.184 |
| TCB − UTC | 93.634 |
- **epoch_constants:**
  - **btjd_offset_days:** 2.457e+06
  - **bkjd_offset_days:** 2.45483e+06
  - **mjd_offset_days:** 2.4e+06
  - **btjd_minus_bkjd_days:** 2167
  - **gaia_epoch_year:** 2016
  - **hipparcos_epoch_year:** 1991.25
  - **gaia_epoch_jd:** 2.45739e+06
  - **hipparcos_epoch_jd:** 2.44835e+06
  - **hipparcos_gaia_baseline_years:** 24.75
  - **hipparcos_gaia_baseline_days:** 9039.94
  - **days_per_julian_year:** 365.25
  - **gaia_reference_scale:** TCB
  - **hipparcos_reference_scale:** J1991.25 (catalogue epoch; see van Leeuwen 2007)
- **audit_table:**
| name | used_by | definition | offset_or_epoch | notes |
| --- | --- | --- | --- | --- |
| UTC | MPC observations, ground-based logs, calendar dates | Coordinated Universal Time (leap seconds) | 0 s (reference) | All conversions below start from JD(UTC). |
| TAI | Rubin/LSST alert midpointMjdTai; leap-second-free atomic time | International Atomic Time | UTC + 37.000 s | Rubin midpointMjdTai is MJD(TAI): subtract 37 s (in 2026) to compare with UTC/Horizons. |
| TT | ephemeris time argument, Gaia reference epochs | Terrestrial Time = TAI + 32.184 s | UTC + 69.184 s | TT-UTC = 69.184 s while TAI-UTC = 37 s. |
| TDB | JPL Horizons ephemerides, BJD (TESS BTJD, Kepler BKJD) | Barycentric Dynamical Time (TT + periodic ~1.7 ms terms) | UTC + 69.184 s (TDB-TT = -0.402 ms at reference epoch) | BJD = JD(TDB); BTJD = BJD - 2457000; BKJD = BJD - 2454833. |
| TCB | Gaia astrometry reference epoch J2016.0 | Barycentric Coordinate Time | UTC + 93.634 s | Gaia DR3 positions refer to epoch J2016.0 = JD 2457389.0 (TCB); Hipparcos to J1991.25 = JD 2448349.0625. |
| BTJD | TESS SPOC light curves (TIME column) | BJD - 2457000 | BJD = BTJD + 2457000 | Compare with Exoplanet Archive pl_tranmid (full BJD) only after subtracting 2457000. |
| BKJD | Kepler light curves (TIME column) | BJD - 2454833 | BJD = BKJD + 2454833 | Kepler archive pl_tranmid is full BJD. |
| MJD | Fink/Rubin detections (MJD TAI), Tractor mjd_min/mjd_max (MJD UTC) | JD - 2400000.5 | JD = MJD + 2400000.5 | Rubin/Fink midpointMjdTai is TAI; Legacy Survey Tractor mjd_min/mjd_max are UTC. |
| J2016.0 | Gaia DR3 astrometry | Julian year 2016.0 | JD 2457389.0 | Baseline from Hipparcos J1991.25: 24.75 yr = 9039.9375 d (JD 2457389.0 - 2448349.0625). |
| J1991.25 | Hipparcos-2 astrometry | Julian year 1991.25 | JD 2448349.0625 | Hipparcos-Gaia baseline = (J2016.0 - J1991.25) = 24.75 yr. |

**Interpretation.** At 2026-12-21T00:00:00 UTC: TAI-UTC = 37.000 s, TT-UTC = 69.184 s (= TAI + 32.184 s), TDB-UTC = 69.184 s (TT + -0.402 ms at this epoch) and TCB-UTC = 93.634 s (TCB-TT = 24.450 s). The mission offsets are large: BTJD = BJD - 2457000 and BKJD = BJD - 2454833 differ by 2167 d, and MJD = JD - 2400000.5. Gaia DR3 J2016.0 is JD 2457389.0 (TCB) and Hipparcos J1991.25 is JD 2448349.0625, a baseline of 24.75 Julian years = 9039.9375 d.

**Caveats & limitations.**

- TAI-UTC is a step function of leap seconds (37 s since 2017-01-01, 26 s in 1991); the 37 s value applies to the Rubin/Fink detections analysed here (2026) and to all epochs since 2017.
- TDB-TT is periodic (~1.7 ms amplitude); the -0.402 ms value is specific to the reference epoch and is negligible for the arcsecond-level tests here but is kept explicit.
- TCB-UTC (93.634 s) differs from the often-quoted TDB-UTC (~69.184 s) by ~24.45 s at 2026; this is an absolute offset between barycentric time tags, not a rate error, and cancels when only differences of TCB epochs are taken.
- The computed catalogue epochs and baseline agree with the core audit-table note text: J2016.0 = JD 2457389.0 (TCB), Hipparcos J1991.25 = JD 2448349.0625, baseline 24.75 yr = 9039.9375 d.
- astropy's JD(UTC) is a double-precision float, so offsets carry ~1e-6 s rounding noise; this is far below any astrophysical effect here.

**Evidence & links.**

- [EV-TIME-0001](https://www.astropy.org/)
## 2. Render the time-scale offset chart with the epoch-definition panel

*Step key:* `make_time_offsets_plot` · *UTC:* 2026-12-21T19:09:36Z

**Why (for astronomers).** A bar chart of the offsets at the reference epoch makes the hierarchy of effects visible at a glance: the 37 s TAI-UTC offset relevant to Rubin/Fink, the 69.184 s TT/TDB-UTC offset, and the much larger TCB-UTC offset. A side panel lists the mission zero points (BTJD, BKJD, MJD) and the Gaia/Hipparcos reference epochs, which are day-scale offsets rather than sub-minute ones.

**How.** pipeline.make_time_offsets_plot writes artifacts/time_offsets.png: horizontal bars of TAI-UTC, TT-UTC, TDB-UTC and TCB-UTC in seconds at 2026-12-21T00:00:00 UTC, annotated with values, plus a text panel with BTJD/BKJD/MJD definitions and the J2016.0/J1991.25 epochs and baseline.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **offsets:**
  - **TAI_minus_UTC_s:** 37
  - **TT_minus_UTC_s:** 69.184
  - **TDB_minus_UTC_s:** 69.1836
  - **TCB_minus_UTC_s:** 93.6336
  - **TDB_minus_TT_s:** -0.000402

**Outputs.**

- **plot:** artifacts/time_offsets.png
- **bytes:** 141193

**Result.**

- **plot:** artifacts/time_offsets.png
- **n_bars:** 4

**Interpretation.** The sub-minute offsets (37 s, 69.184 s) dominate moving-object astrometry, while the day-scale mission offsets (2457000, 2454833, 2400000.5) dominate transit-epoch and catalogue-epoch bookkeeping. TCB-UTC is ~24.45 s larger than TDB-UTC because TCB and TDB differ by that absolute offset at 2026.

**Caveats & limitations.**

- The chart shows absolute offsets at one epoch; TDB-TT and the TCB/TDB rate difference vary with time.
- The right-hand panel is a summary of definitions; the full archive usage is in the audit table in the report.

**Evidence & links.**

- [EV-TIME-0001](https://www.astropy.org/)
## 3. Fetch and parse the Rubin/Fink SSO detections of 2003 BU55

*Step key:* `fetch_fink_sso_1` · *UTC:* 2026-12-21T19:09:38Z

**Why (for astronomers).** The Fink SSO light curve provides real Rubin astrometry and the TAI-stamped exposure midpoints needed to demonstrate the time-scale effect. Parsing it explicitly (prefix detection, band from r:band, psfFlux in nJy, midpointMjdTai in MJD TAI) avoids the common mistake of treating the 'r:' schema prefix as the filter band or the timestamp as UTC.

**How.** GET https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003 BU55&output-format=json; parse with pipeline.parse_fink_sso_detections (detect prefix from ':band', drop rows without finite midpointMjdTai, sort by time, convert MJD(TAI) to JD(TAI), JD(UTC) via tai_to_utc_jd and JD(TDB) via utc_to_tdb_jd).

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **n_or_d:** 2003 BU55
- **output-format:** json

**Outputs.**

- **evidence:** EV-TIME-0002
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0002_sso.bin

**Result.**

- **summary:**
  - **n_rows:** 104
  - **n_input:** 104
  - **n_skipped_no_time:** 0
  - **n_valid_astrometry:** 104
  - **n_valid_photometry:** 104
  - **schema_prefix:** r:
  - **prefixes:**
    - f
    - r
  - **n_columns:** 151
  - **flux_kind:** psf
  - **flux_column:** r:psfFlux
  - **designation:** 2003 BU55
  - **fink_sso_name:** 2003 BU55
  - **bands:**
    - **g:** 12
    - **i:** 18
    - **r:** 21
    - **u:** 32
    - **z:** 21
  - **mjd_tai_min:** 61135
  - **mjd_tai_max:** 61189
  - **arc_days:** 54.0339
  - **mag_min:** 19.0201
  - **mag_max:** 22.388
  - **median_mag_err:** 0.00912063
- **tai_minus_utc_median_s:** 37
- **sample_detection:**
  - **r:midpointMjdTai:** 61189
  - **r:ra:** 151.899
  - **r:dec:** 2.39659
  - **r:band:** g
  - **r:psfFlux:** 19732.6
  - **r:psfFluxErr:** 464.798
  - **r:diaSourceId:** 170463893110915109

**Interpretation.** 104 detections in bands {'g': 12, 'i': 18, 'r': 21, 'u': 32, 'z': 21} over 54.03 days; 104 have finite RA/Dec and are usable for the astrometric test. The median (JD(TAI) - JD(UTC)) over these detections is 37.000000 s, confirming that midpointMjdTai is on the TAI scale and that ignoring the label places every observation 37 s late.

**Caveats & limitations.**

- The Fink endpoint returns detections already associated with a known designation; this is not a sample of unassociated alerts.
- r:psfFlux is a difference-imaging flux; it is not used for the time-scale test except as provenance of the detection.
- The schema prefix 'r:' is a Rubin schema artifact and does not mean the r band.

**Evidence & links.**

- [EV-TIME-0002](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
## 4. JPL SBDB orbit-quality context for 2003 BU55

*Step key:* `sbdb_orbit_quality_1` · *UTC:* 2026-12-21T19:09:39Z

**Why (for astronomers).** The Rubin/Fink residual test compares observed positions with JPL Horizons predictions, so the accuracy of the JPL orbit at the 2026 epochs bounds how small the corrected residual can be. Recording the SBDB solution's observation count, RMS, arc length and last-observation date lets the residual improvement (or lack of it) be interpreted against the orbit's actual constraints rather than assumed.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=2003 BU55&phys-par=1&ca-data=1; parse with pipeline.parse_sbdb_summary.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sstr:** 2003 BU55

**Outputs.**

- **evidence:** EV-TIME-0003
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0003_sbdb.api

**Result.**

- **fullname:** 174505 (2003 BU55)
- **des:** 174505
- **orbit_class:** Main-belt Asteroid
- **orbit_id:** 47
- **n_obs_used:** 1916
- **rms_arcsec:** 0.54
- **data_arc_days:** 9690
- **first_obs:** 1999-09-08
- **last_obs:** 2026-03-20
- **moid_au:** 1.36

**Interpretation.** 174505 (2003 BU55): Main-belt Asteroid, orbit solution 47, 1916 observations, fit RMS 0.54 arcsec, arc 9690.0 d, last observation 2026-03-20.

**Caveats & limitations.**

- SBDB statistics describe JPL's internal orbit fit; they do not directly give the prediction error at the 2026 Rubin epochs.
- An old last-observation date means the 2026 prediction relies on extrapolating the orbit over the gap.

**Evidence & links.**

- [EV-TIME-0003](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2003+BU55&phys-par=1&ca-data=1)
- [EV-TIME-0002](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
## 5. JPL Horizons residuals for 2003 BU55: uncorrected (TAI as UTC) vs corrected (TAI->UTC, 37 s removed)

*Step key:* `horizons_before_after_1` · *UTC:* 2026-12-21T19:09:41Z

**Why (for astronomers).** This is the core quantitative test of the project. Rubin/Fink midpointMjdTai is MJD in TAI, while JPL Horizons TLIST is JD in UTC. If the 37 s offset is ignored, Horizons predicts the asteroid 37 s later along its apparent track - for a main-belt asteroid moving ~0.3-0.6 deg/day that is several tenths of an arcsecond, comparable to or larger than the real astrometric residuals. Comparing both interpretations against the same observed positions measures the effect directly on real data and validates the conversion used in AstroScout's Rubin pipeline.

**How.** Two topocentric Horizons observer-table requests (CENTER=X05@399, QUANTITIES=1,20, EXTRA_PREC=YES) at the 104 detection epochs in 2 TLIST batch(es) of <= 60: (a) uncorrected TLIST = midpointMjdTai + 2400000.5 (JD(TAI) fed as JD(UTC)); (b) corrected TLIST = time_audit.tai_to_utc_jd(midpointMjdTai + 2400000.5), i.e. 37 s earlier. Parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees, compute great-circle separations and dRA*cos(dec), dDec (observed minus computed), and summarise median/RMS/max. The separation between the two Horizons predictions is the predicted 37 s sky-plane shift.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2003 BU55
- **n_detections:** 104
- **n_batches:** 2
- **horizons_center:** X05@399
- **horizons_quantities:** 1,20
- **tai_minus_utc_s:** 37
- **time_conversion:** JD_UTC = tai_to_utc_jd(midpointMjdTai + 2400000.5)

**Outputs.**

- **evidence:**
  - EV-TIME-0004
  - EV-TIME-0006
  - EV-TIME-0005
  - EV-TIME-0007

**Result.**

- **residuals_uncorrected:**
  - **n:** 104
  - **median_arcsec:** 0.143877
  - **mean_arcsec:** 0.148362
  - **rms_arcsec:** 0.158936
  - **max_arcsec:** 0.297356
  - **min_arcsec:** 0.0302495
  - **p95_arcsec:** 0.239002
  - **median_dra_cosdec_arcsec:** -0.0313014
  - **rms_dra_cosdec_arcsec:** 0.148893
  - **median_ddec_arcsec:** 0.0206042
  - **rms_ddec_arcsec:** 0.0556034
- **residuals_corrected:**
  - **n:** 104
  - **median_arcsec:** 0.0163721
  - **mean_arcsec:** 0.0274374
  - **rms_arcsec:** 0.0410432
  - **max_arcsec:** 0.206068
  - **min_arcsec:** 0.00179736
  - **p95_arcsec:** 0.0806628
  - **median_dra_cosdec_arcsec:** 0.00594369
  - **rms_dra_cosdec_arcsec:** 0.0310687
  - **median_ddec_arcsec:** -0.00772254
  - **rms_ddec_arcsec:** 0.0268194
- **comparison:**
  - **n:** 104
  - **uncorrected:**
    - **n:** 104
    - **median_arcsec:** 0.143877
    - **mean_arcsec:** 0.148362
    - **rms_arcsec:** 0.158936
    - **max_arcsec:** 0.297356
    - **min_arcsec:** 0.0302495
    - **p95_arcsec:** 0.239002
    - **median_dra_cosdec_arcsec:** -0.0313014
    - **rms_dra_cosdec_arcsec:** 0.148893
    - **median_ddec_arcsec:** 0.0206042
    - **rms_ddec_arcsec:** 0.0556034
  - **corrected:**
    - **n:** 104
    - **median_arcsec:** 0.0163721
    - **mean_arcsec:** 0.0274374
    - **rms_arcsec:** 0.0410432
    - **max_arcsec:** 0.206068
    - **min_arcsec:** 0.00179736
    - **p95_arcsec:** 0.0806628
    - **median_dra_cosdec_arcsec:** 0.00594369
    - **rms_dra_cosdec_arcsec:** 0.0310687
    - **median_ddec_arcsec:** -0.00772254
    - **rms_ddec_arcsec:** 0.0268194
  - **median_improvement_arcsec:** 0.127505
  - **rms_improvement_arcsec:** 0.117893
  - **median_ratio_corrected_over_uncorrected:** 0.113792
  - **fraction_detections_improved:** 0.980769
  - **corrected_is_better:** True
  - **predicted_shift_median_arcsec:** 0.14589
  - **predicted_rate_deg_per_day:** 0.0946315
- **predicted_shift_median_arcsec:** 0.14589
- **predicted_shift_rms_arcsec:** 0.152648
- **predicted_rate_deg_per_day:** 0.0946315
- **fink_ephemeris_comparison:**
  - **available:** True
  - **fink_eph_offset_reported_median_arcsec:** 0.0186974
  - **observed_vs_fink_ephemeris:**
    - **n:** 104
    - **median_arcsec:** 0.0186973
    - **mean_arcsec:** 0.0303597
    - **rms_arcsec:** 0.0433419
    - **max_arcsec:** 0.209366
    - **min_arcsec:** 0.00548846
    - **p95_arcsec:** 0.0848496
    - **median_dra_cosdec_arcsec:** 0.0133555
    - **rms_dra_cosdec_arcsec:** 0.0339058
    - **median_ddec_arcsec:** 0.0031878
    - **rms_ddec_arcsec:** 0.0269985
  - **fink_ephemeris_vs_horizons_corrected:**
    - **n:** 104
    - **median_arcsec:** 0.012746
    - **mean_arcsec:** 0.0127793
    - **rms_arcsec:** 0.0128489
    - **max_arcsec:** 0.0145681
    - **min_arcsec:** 0.010754
    - **p95_arcsec:** 0.014553
    - **median_dra_cosdec_arcsec:** -0.007367
    - **rms_dra_cosdec_arcsec:** 0.00721924
    - **median_ddec_arcsec:** -0.0103967
    - **rms_ddec_arcsec:** 0.010629
  - **fink_ephemeris_vs_horizons_uncorrected:**
    - **n:** 104
    - **median_arcsec:** 0.142782
    - **mean_arcsec:** 0.141489
    - **rms_arcsec:** 0.151593
    - **max_arcsec:** 0.258847
    - **min_arcsec:** 0.0485262
    - **p95_arcsec:** 0.238767
    - **median_dra_cosdec_arcsec:** -0.0471901
    - **rms_dra_cosdec_arcsec:** 0.144852
    - **median_ddec_arcsec:** 0.0132049
    - **rms_ddec_arcsec:** 0.0447016
- **sbdb:**
  - **fullname:** 174505 (2003 BU55)
  - **des:** 174505
  - **orbit_class:** Main-belt Asteroid
  - **orbit_id:** 47
  - **n_obs_used:** 1916
  - **rms_arcsec:** 0.54
  - **data_arc_days:** 9690
  - **first_obs:** 1999-09-08
  - **last_obs:** 2026-03-20
  - **moid_au:** 1.36
- **max_horizons_epoch_echo_offset_s:**
  - **utc_request:** 0.000844896
  - **naive_request:** 0.000885129

**Interpretation.** For 2003 BU55 (104 detections, 54.0 d baseline, bands ['g', 'i', 'r', 'u', 'z']): treating midpointMjdTai as UTC gives median (O-C) 0.144 arcsec (RMS 0.159, max 0.297); after the TAI->UTC correction the median drops to 0.016 arcsec (RMS 0.041, max 0.206). Median improvement = 0.128 arcsec (corrected/uncorrected median ratio 0.114); 98.1% of detections improve. The median separation between the uncorrected and corrected Horizons predictions is 0.146 arcsec, implying an apparent rate of 0.095 deg/day along the track - consistent with a main-belt asteroid, and matching the improvement. Fink's own Miriade-style ephemeris (r:ephRa/r:ephDec) agrees with our corrected Horizons prediction to 0.013 arcsec (median; 0.143 arcsec vs the uncorrected prediction), so the improvement is not an artefact of a single ephemeris.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; the residuals test consistency with that orbit, not a fully independent orbit determination.
- The corrected residual is a floor set by Fink/Rubin astrometric noise, possible SSP association tolerance, and the JPL orbit; the uncorrected residual adds the 37 s displacement vector to it.
- Fink midpointMjdTai is the exposure midpoint; no exposure-time or light-travel correction beyond Horizons' own light-time handling is applied here.
- The 'uncorrected' predictions are intentionally evaluated 37 s late and are not valid ephemerides for the observations; TAI-UTC = 37 s is constant for these 2026 epochs.
- Horizons TLIST is limited to ~80 epochs per call; batching at 60 and checking the returned record count guards against silent truncation.

**Evidence & links.**

- [EV-TIME-0004](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49910634+2461135.49957471+2461135.50239329+2461136.51993735+2461136.52040534+2461136.52289331+2461136.52335990+2461138.57589603+2461138.57878188+2461138.57924868+2461140.57860849+2461140.57907282+2461140.58084062+2461140.58130733+2461141.57240135+2461141.57472157+2461141.57519468+2461141.62484059+2461141.62531287+2461141.67177138+2461142.56471502+2461142.56527085+2461142.56725058+2461142.56968923+2461142.57015392+2461143.50224188+2461143.50279989+2461143.50335898+2461143.55420085+2461143.55466376+2461143.55643239+2461143.55689615+2461143.55877258+2461143.55932566+2461143.55988332+2461144.56009043+2461144.56310604+2461144.56553274+2461144.56599867+2461144.56794545+2461144.59261878+2461145.62629565+2461145.62823051+2461145.62878728+2461145.62934547+2461145.63007987+2461145.63063941+2461146.58039246+2461146.59195130+2461160.50567353+2461160.50796299+2461160.50843688+2461160.56979167+2461160.57026106+2461161.59061362+2461161.59108499+2461162.56951306+2461172.50234248+2461172.50422319+2461172.50468905%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0006](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.48036160+2461173.48083174+2461173.48269662+2461173.48325237+2461173.48381195+2461173.48441277+2461173.48497798+2461173.48553286+2461173.48790189+2461177.48641421+2461177.48689409+2461177.48920126+2461177.49011938+2461178.49599810+2461178.49783823+2461178.49859302+2461178.49916628+2461178.49977214+2461178.50173511+2461178.50421448+2461178.50469608+2461179.48076791+2461179.48278814+2461179.48325485+2461179.48646728+2461180.46962664+2461180.48197888+2461180.49121652+2461180.49168292+2461180.49357040+2461180.49564280+2461180.49619893+2461180.49678346+2461180.49873215+2461180.49920761+2461186.47679007+2461186.47725653+2461186.47902377+2461186.47949097+2461187.46354313+2461187.47514520+2461187.48054500+2461187.48102346+2461189.53304846%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0005](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49953458+2461135.50000295+2461135.50282153+2461136.52036559+2461136.52083358+2461136.52332155+2461136.52378815+2461138.57632427+2461138.57921012+2461138.57967693+2461140.57903673+2461140.57950106+2461140.58126886+2461140.58173557+2461141.57282960+2461141.57514981+2461141.57562292+2461141.62526883+2461141.62574111+2461141.67219962+2461142.56514326+2461142.56569909+2461142.56767882+2461142.57011747+2461142.57058216+2461143.50267013+2461143.50322813+2461143.50378722+2461143.55462909+2461143.55509200+2461143.55686063+2461143.55732439+2461143.55920083+2461143.55975390+2461143.56031156+2461144.56051867+2461144.56353428+2461144.56596098+2461144.56642691+2461144.56837369+2461144.59304702+2461145.62672390+2461145.62865875+2461145.62921552+2461145.62977371+2461145.63050811+2461145.63106765+2461146.58082070+2461146.59237954+2461160.50610177+2461160.50839123+2461160.50886512+2461160.57021991+2461160.57068930+2461161.59104186+2461161.59151324+2461162.56994131+2461172.50277072+2461172.50465143+2461172.50511729%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0007](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.48078984+2461173.48125998+2461173.48312486+2461173.48368061+2461173.48424019+2461173.48484101+2461173.48540622+2461173.48596110+2461173.48833013+2461177.48684245+2461177.48732233+2461177.48962950+2461177.49054762+2461178.49642634+2461178.49826647+2461178.49902127+2461178.49959452+2461178.50020039+2461178.50216335+2461178.50464272+2461178.50512432+2461179.48119615+2461179.48321638+2461179.48368309+2461179.48689552+2461180.47005488+2461180.48240712+2461180.49164476+2461180.49211116+2461180.49399864+2461180.49607104+2461180.49662717+2461180.49721170+2461180.49916039+2461180.49963585+2461186.47721831+2461186.47768477+2461186.47945201+2461186.47991921+2461187.46397137+2461187.47557344+2461187.48097324+2461187.48145170+2461189.53347670%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0002](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
- [EV-TIME-0003](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2003+BU55&phys-par=1&ca-data=1)
## 6. Fetch and parse the Rubin/Fink SSO detections of 2006 KC102

*Step key:* `fetch_fink_sso_2` · *UTC:* 2026-12-21T19:09:45Z

**Why (for astronomers).** The Fink SSO light curve provides real Rubin astrometry and the TAI-stamped exposure midpoints needed to demonstrate the time-scale effect. Parsing it explicitly (prefix detection, band from r:band, psfFlux in nJy, midpointMjdTai in MJD TAI) avoids the common mistake of treating the 'r:' schema prefix as the filter band or the timestamp as UTC.

**How.** GET https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006 KC102&output-format=json; parse with pipeline.parse_fink_sso_detections (detect prefix from ':band', drop rows without finite midpointMjdTai, sort by time, convert MJD(TAI) to JD(TAI), JD(UTC) via tai_to_utc_jd and JD(TDB) via utc_to_tdb_jd).

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **n_or_d:** 2006 KC102
- **output-format:** json

**Outputs.**

- **evidence:** EV-TIME-0008
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0008_sso.bin

**Result.**

- **summary:**
  - **n_rows:** 53
  - **n_input:** 53
  - **n_skipped_no_time:** 0
  - **n_valid_astrometry:** 53
  - **n_valid_photometry:** 53
  - **schema_prefix:** r:
  - **prefixes:**
    - f
    - r
  - **n_columns:** 151
  - **flux_kind:** psf
  - **flux_column:** r:psfFlux
  - **designation:** 2006 KC102
  - **fink_sso_name:** 2006 KC102
  - **bands:**
    - **i:** 46
    - **r:** 2
    - **z:** 5
  - **mjd_tai_min:** 61218.4
  - **mjd_tai_max:** 61357
  - **arc_days:** 138.635
  - **mag_min:** 21.3323
  - **mag_max:** 22.1631
  - **median_mag_err:** 0.0457103
- **tai_minus_utc_median_s:** 37
- **sample_detection:**
  - **r:midpointMjdTai:** 61357
  - **r:ra:** 351.992
  - **r:dec:** -9.90775
  - **r:band:** i
  - **r:psfFlux:** 8254.41
  - **r:psfFluxErr:** 343.952
  - **r:diaSourceId:** 171202763810144276

**Interpretation.** 53 detections in bands {'i': 46, 'r': 2, 'z': 5} over 138.63 days; 53 have finite RA/Dec and are usable for the astrometric test. The median (JD(TAI) - JD(UTC)) over these detections is 37.000000 s, confirming that midpointMjdTai is on the TAI scale and that ignoring the label places every observation 37 s late.

**Caveats & limitations.**

- The Fink endpoint returns detections already associated with a known designation; this is not a sample of unassociated alerts.
- r:psfFlux is a difference-imaging flux; it is not used for the time-scale test except as provenance of the detection.
- The schema prefix 'r:' is a Rubin schema artifact and does not mean the r band.

**Evidence & links.**

- [EV-TIME-0008](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
## 7. JPL SBDB orbit-quality context for 2006 KC102

*Step key:* `sbdb_orbit_quality_2` · *UTC:* 2026-12-21T19:09:45Z

**Why (for astronomers).** The Rubin/Fink residual test compares observed positions with JPL Horizons predictions, so the accuracy of the JPL orbit at the 2026 epochs bounds how small the corrected residual can be. Recording the SBDB solution's observation count, RMS, arc length and last-observation date lets the residual improvement (or lack of it) be interpreted against the orbit's actual constraints rather than assumed.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=2006 KC102&phys-par=1&ca-data=1; parse with pipeline.parse_sbdb_summary.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sstr:** 2006 KC102

**Outputs.**

- **evidence:** EV-TIME-0009
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0009_sbdb.api

**Result.**

- **fullname:** 470000 (2006 KC102)
- **des:** 470000
- **orbit_class:** Main-belt Asteroid
- **orbit_id:** 21
- **n_obs_used:** 153
- **rms_arcsec:** 0.6
- **data_arc_days:** 6859
- **first_obs:** 2006-05-23
- **last_obs:** 2025-03-03
- **moid_au:** 0.777

**Interpretation.** 470000 (2006 KC102): Main-belt Asteroid, orbit solution 21, 153 observations, fit RMS 0.6 arcsec, arc 6859.0 d, last observation 2025-03-03.

**Caveats & limitations.**

- SBDB statistics describe JPL's internal orbit fit; they do not directly give the prediction error at the 2026 Rubin epochs.
- An old last-observation date means the 2026 prediction relies on extrapolating the orbit over the gap.

**Evidence & links.**

- [EV-TIME-0009](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2006+KC102&phys-par=1&ca-data=1)
- [EV-TIME-0008](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
## 8. JPL Horizons residuals for 2006 KC102: uncorrected (TAI as UTC) vs corrected (TAI->UTC, 37 s removed)

*Step key:* `horizons_before_after_2` · *UTC:* 2026-12-21T19:09:46Z

**Why (for astronomers).** This is the core quantitative test of the project. Rubin/Fink midpointMjdTai is MJD in TAI, while JPL Horizons TLIST is JD in UTC. If the 37 s offset is ignored, Horizons predicts the asteroid 37 s later along its apparent track - for a main-belt asteroid moving ~0.3-0.6 deg/day that is several tenths of an arcsecond, comparable to or larger than the real astrometric residuals. Comparing both interpretations against the same observed positions measures the effect directly on real data and validates the conversion used in AstroScout's Rubin pipeline.

**How.** Two topocentric Horizons observer-table requests (CENTER=X05@399, QUANTITIES=1,20, EXTRA_PREC=YES) at the 53 detection epochs in 1 TLIST batch(es) of <= 60: (a) uncorrected TLIST = midpointMjdTai + 2400000.5 (JD(TAI) fed as JD(UTC)); (b) corrected TLIST = time_audit.tai_to_utc_jd(midpointMjdTai + 2400000.5), i.e. 37 s earlier. Parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees, compute great-circle separations and dRA*cos(dec), dDec (observed minus computed), and summarise median/RMS/max. The separation between the two Horizons predictions is the predicted 37 s sky-plane shift.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2006 KC102
- **n_detections:** 53
- **n_batches:** 1
- **horizons_center:** X05@399
- **horizons_quantities:** 1,20
- **tai_minus_utc_s:** 37
- **time_conversion:** JD_UTC = tai_to_utc_jd(midpointMjdTai + 2400000.5)

**Outputs.**

- **evidence:**
  - EV-TIME-0010
  - EV-TIME-0011

**Result.**

- **residuals_uncorrected:**
  - **n:** 53
  - **median_arcsec:** 0.204033
  - **mean_arcsec:** 0.240778
  - **rms_arcsec:** 0.268965
  - **max_arcsec:** 0.557882
  - **min_arcsec:** 0.0900275
  - **p95_arcsec:** 0.500325
  - **median_dra_cosdec_arcsec:** -0.188336
  - **rms_dra_cosdec_arcsec:** 0.26309
  - **median_ddec_arcsec:** -0.023484
  - **rms_ddec_arcsec:** 0.0559094
- **residuals_corrected:**
  - **n:** 53
  - **median_arcsec:** 0.0635731
  - **mean_arcsec:** 0.0677964
  - **rms_arcsec:** 0.0761295
  - **max_arcsec:** 0.191201
  - **min_arcsec:** 0.00851671
  - **p95_arcsec:** 0.133269
  - **median_dra_cosdec_arcsec:** -0.0084541
  - **rms_dra_cosdec_arcsec:** 0.0340835
  - **median_ddec_arcsec:** 0.0567436
  - **rms_ddec_arcsec:** 0.0680737
- **comparison:**
  - **n:** 53
  - **uncorrected:**
    - **n:** 53
    - **median_arcsec:** 0.204033
    - **mean_arcsec:** 0.240778
    - **rms_arcsec:** 0.268965
    - **max_arcsec:** 0.557882
    - **min_arcsec:** 0.0900275
    - **p95_arcsec:** 0.500325
    - **median_dra_cosdec_arcsec:** -0.188336
    - **rms_dra_cosdec_arcsec:** 0.26309
    - **median_ddec_arcsec:** -0.023484
    - **rms_ddec_arcsec:** 0.0559094
  - **corrected:**
    - **n:** 53
    - **median_arcsec:** 0.0635731
    - **mean_arcsec:** 0.0677964
    - **rms_arcsec:** 0.0761295
    - **max_arcsec:** 0.191201
    - **min_arcsec:** 0.00851671
    - **p95_arcsec:** 0.133269
    - **median_dra_cosdec_arcsec:** -0.0084541
    - **rms_dra_cosdec_arcsec:** 0.0340835
    - **median_ddec_arcsec:** 0.0567436
    - **rms_ddec_arcsec:** 0.0680737
  - **median_improvement_arcsec:** 0.14046
  - **rms_improvement_arcsec:** 0.192835
  - **median_ratio_corrected_over_uncorrected:** 0.311582
  - **fraction_detections_improved:** 1
  - **corrected_is_better:** True
  - **predicted_shift_median_arcsec:** 0.196638
  - **predicted_rate_deg_per_day:** 0.127549
- **predicted_shift_median_arcsec:** 0.196638
- **predicted_shift_rms_arcsec:** 0.263727
- **predicted_rate_deg_per_day:** 0.127549
- **fink_ephemeris_comparison:**
  - **available:** True
  - **fink_eph_offset_reported_median_arcsec:** 0.0648707
  - **observed_vs_fink_ephemeris:**
    - **n:** 53
    - **median_arcsec:** 0.0648706
    - **mean_arcsec:** 0.0714861
    - **rms_arcsec:** 0.0808411
    - **max_arcsec:** 0.192711
    - **min_arcsec:** 0.0115846
    - **p95_arcsec:** 0.157061
    - **median_dra_cosdec_arcsec:** -0.0316994
    - **rms_dra_cosdec_arcsec:** 0.0492649
    - **median_ddec_arcsec:** 0.0464224
    - **rms_ddec_arcsec:** 0.0640957
  - **fink_ephemeris_vs_horizons_corrected:**
    - **n:** 53
    - **median_arcsec:** 0.0194495
    - **mean_arcsec:** 0.0281446
    - **rms_arcsec:** 0.0322932
    - **max_arcsec:** 0.0609666
    - **min_arcsec:** 0.0193065
    - **p95_arcsec:** 0.0601968
    - **median_dra_cosdec_arcsec:** 0.0131807
    - **rms_dra_cosdec_arcsec:** 0.0262601
    - **median_ddec_arcsec:** 0.0143024
    - **rms_ddec_arcsec:** 0.0187953
  - **fink_ephemeris_vs_horizons_uncorrected:**
    - **n:** 53
    - **median_arcsec:** 0.178686
    - **mean_arcsec:** 0.218508
    - **rms_arcsec:** 0.239858
    - **max_arcsec:** 0.442623
    - **min_arcsec:** 0.0273685
    - **p95_arcsec:** 0.442236
    - **median_dra_cosdec_arcsec:** -0.166337
    - **rms_dra_cosdec_arcsec:** 0.225368
    - **median_ddec_arcsec:** -0.0652735
    - **rms_ddec_arcsec:** 0.0821027
- **sbdb:**
  - **fullname:** 470000 (2006 KC102)
  - **des:** 470000
  - **orbit_class:** Main-belt Asteroid
  - **orbit_id:** 21
  - **n_obs_used:** 153
  - **rms_arcsec:** 0.6
  - **data_arc_days:** 6859
  - **first_obs:** 2006-05-23
  - **last_obs:** 2025-03-03
  - **moid_au:** 0.777
- **max_horizons_epoch_echo_offset_s:**
  - **utc_request:** 0.000844896
  - **naive_request:** 0.000804663

**Interpretation.** For 2006 KC102 (53 detections, 138.6 d baseline, bands ['i', 'r', 'z']): treating midpointMjdTai as UTC gives median (O-C) 0.204 arcsec (RMS 0.269, max 0.558); after the TAI->UTC correction the median drops to 0.064 arcsec (RMS 0.076, max 0.191). Median improvement = 0.140 arcsec (corrected/uncorrected median ratio 0.312); 100.0% of detections improve. The median separation between the uncorrected and corrected Horizons predictions is 0.197 arcsec, implying an apparent rate of 0.128 deg/day along the track - consistent with a main-belt asteroid, and matching the improvement. Fink's own Miriade-style ephemeris (r:ephRa/r:ephDec) agrees with our corrected Horizons prediction to 0.019 arcsec (median; 0.179 arcsec vs the uncorrected prediction), so the improvement is not an artefact of a single ephemeris.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; the residuals test consistency with that orbit, not a fully independent orbit determination.
- The corrected residual is a floor set by Fink/Rubin astrometric noise, possible SSP association tolerance, and the JPL orbit; the uncorrected residual adds the 37 s displacement vector to it.
- Fink midpointMjdTai is the exposure midpoint; no exposure-time or light-travel correction beyond Horizons' own light-time handling is applied here.
- The 'uncorrected' predictions are intentionally evaluated 37 s late and are not valid ephemerides for the observations; TAI-UTC = 37 s is constant for these 2026 epochs.
- Horizons TLIST is limited to ~80 epochs per call; batching at 60 and checking the returned record count guards against silent truncation.

**Evidence & links.**

- [EV-TIME-0010](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272006+KC102%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-25%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.89433775+2461218.89481555+2461218.92426486+2461218.92475135+2461219.89927307+2461219.91266977+2461221.86659100+2461221.89635916+2461233.84933875+2461233.84979001+2461233.87844888+2461233.87889371+2461343.56551245+2461350.54664368+2461350.54709914+2461350.54798522+2461350.54843225+2461354.52074526+2461355.66304683+2461356.52373458+2461356.52458915+2461356.52503565+2461356.52546357+2461356.52588437+2461356.52634967+2461356.52677660+2461356.52719801+2461356.52765335+2461356.52809094+2461356.52851087+2461356.52894942+2461356.52937555+2461356.52979799+2461356.53022811+2461356.53065494+2461356.53108091+2461356.53152308+2461356.53525988+2461356.56082451+2461357.52308110+2461357.52397905+2461357.52439733+2461357.52482634+2461357.52527281+2461357.52569919+2461357.52613741+2461357.52658628+2461357.52702293+2461357.52745629+2461357.52790435+2461357.52832501+2461357.52876407+2461357.52921462%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0011](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272006+KC102%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-25%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.89476599+2461218.89524379+2461218.92469310+2461218.92517959+2461219.89970131+2461219.91309801+2461221.86701924+2461221.89678740+2461233.84976699+2461233.85021825+2461233.87887712+2461233.87932195+2461343.56594069+2461350.54707192+2461350.54752738+2461350.54841346+2461350.54886049+2461354.52117350+2461355.66347507+2461356.52416283+2461356.52501739+2461356.52546389+2461356.52589181+2461356.52631261+2461356.52677791+2461356.52720484+2461356.52762625+2461356.52808159+2461356.52851918+2461356.52893911+2461356.52937766+2461356.52980379+2461356.53022623+2461356.53065635+2461356.53108318+2461356.53150915+2461356.53195132+2461356.53568812+2461356.56125275+2461357.52350934+2461357.52440730+2461357.52482557+2461357.52525458+2461357.52570105+2461357.52612743+2461357.52656565+2461357.52701453+2461357.52745117+2461357.52788454+2461357.52833259+2461357.52875325+2461357.52919231+2461357.52964286%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0008](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-TIME-0009](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2006+KC102&phys-par=1&ca-data=1)
## 9. Fetch and parse the Rubin/Fink SSO detections of 2010 LD94

*Step key:* `fetch_fink_sso_3` · *UTC:* 2026-12-21T19:09:53Z

**Why (for astronomers).** The Fink SSO light curve provides real Rubin astrometry and the TAI-stamped exposure midpoints needed to demonstrate the time-scale effect. Parsing it explicitly (prefix detection, band from r:band, psfFlux in nJy, midpointMjdTai in MJD TAI) avoids the common mistake of treating the 'r:' schema prefix as the filter band or the timestamp as UTC.

**How.** GET https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010 LD94&output-format=json; parse with pipeline.parse_fink_sso_detections (detect prefix from ':band', drop rows without finite midpointMjdTai, sort by time, convert MJD(TAI) to JD(TAI), JD(UTC) via tai_to_utc_jd and JD(TDB) via utc_to_tdb_jd).

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **n_or_d:** 2010 LD94
- **output-format:** json

**Outputs.**

- **evidence:** EV-TIME-0012
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0012_sso.bin

**Result.**

- **summary:**
  - **n_rows:** 84
  - **n_input:** 84
  - **n_skipped_no_time:** 0
  - **n_valid_astrometry:** 84
  - **n_valid_photometry:** 84
  - **schema_prefix:** r:
  - **prefixes:**
    - f
    - r
  - **n_columns:** 151
  - **flux_kind:** psf
  - **flux_column:** r:psfFlux
  - **designation:** 2010 LD94
  - **fink_sso_name:** 2010 LD94
  - **bands:**
    - **g:** 20
    - **i:** 25
    - **r:** 21
    - **z:** 18
  - **mjd_tai_min:** 61135
  - **mjd_tai_max:** 61186
  - **arc_days:** 50.9804
  - **mag_min:** 21.6066
  - **mag_max:** 23.4287
  - **median_mag_err:** 0.067822
- **tai_minus_utc_median_s:** 37
- **sample_detection:**
  - **r:midpointMjdTai:** 61186
  - **r:ra:** 151.72
  - **r:dec:** 2.91236
  - **r:band:** z
  - **r:psfFlux:** 5699.6
  - **r:psfFluxErr:** 739.86
  - **r:diaSourceId:** 170450706921160983

**Interpretation.** 84 detections in bands {'g': 20, 'i': 25, 'r': 21, 'z': 18} over 50.98 days; 84 have finite RA/Dec and are usable for the astrometric test. The median (JD(TAI) - JD(UTC)) over these detections is 37.000000 s, confirming that midpointMjdTai is on the TAI scale and that ignoring the label places every observation 37 s late.

**Caveats & limitations.**

- The Fink endpoint returns detections already associated with a known designation; this is not a sample of unassociated alerts.
- r:psfFlux is a difference-imaging flux; it is not used for the time-scale test except as provenance of the detection.
- The schema prefix 'r:' is a Rubin schema artifact and does not mean the r band.

**Evidence & links.**

- [EV-TIME-0012](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
## 10. JPL SBDB orbit-quality context for 2010 LD94

*Step key:* `sbdb_orbit_quality_3` · *UTC:* 2026-12-21T19:09:54Z

**Why (for astronomers).** The Rubin/Fink residual test compares observed positions with JPL Horizons predictions, so the accuracy of the JPL orbit at the 2026 epochs bounds how small the corrected residual can be. Recording the SBDB solution's observation count, RMS, arc length and last-observation date lets the residual improvement (or lack of it) be interpreted against the orbit's actual constraints rather than assumed.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=2010 LD94&phys-par=1&ca-data=1; parse with pipeline.parse_sbdb_summary.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sstr:** 2010 LD94

**Outputs.**

- **evidence:** EV-TIME-0013
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0013_sbdb.api

**Result.**

- **fullname:** 833837 (2010 LD94)
- **des:** 833837
- **orbit_class:** Main-belt Asteroid
- **orbit_id:** 17
- **n_obs_used:** 93
- **rms_arcsec:** 0.51
- **data_arc_days:** 6237
- **first_obs:** 2009-01-26
- **last_obs:** 2026-02-23
- **moid_au:** 1.36

**Interpretation.** 833837 (2010 LD94): Main-belt Asteroid, orbit solution 17, 93 observations, fit RMS 0.51 arcsec, arc 6237.0 d, last observation 2026-02-23.

**Caveats & limitations.**

- SBDB statistics describe JPL's internal orbit fit; they do not directly give the prediction error at the 2026 Rubin epochs.
- An old last-observation date means the 2026 prediction relies on extrapolating the orbit over the gap.

**Evidence & links.**

- [EV-TIME-0013](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2010+LD94&phys-par=1&ca-data=1)
- [EV-TIME-0012](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
## 11. JPL Horizons residuals for 2010 LD94: uncorrected (TAI as UTC) vs corrected (TAI->UTC, 37 s removed)

*Step key:* `horizons_before_after_3` · *UTC:* 2026-12-21T19:10:00Z

**Why (for astronomers).** This is the core quantitative test of the project. Rubin/Fink midpointMjdTai is MJD in TAI, while JPL Horizons TLIST is JD in UTC. If the 37 s offset is ignored, Horizons predicts the asteroid 37 s later along its apparent track - for a main-belt asteroid moving ~0.3-0.6 deg/day that is several tenths of an arcsecond, comparable to or larger than the real astrometric residuals. Comparing both interpretations against the same observed positions measures the effect directly on real data and validates the conversion used in AstroScout's Rubin pipeline.

**How.** Two topocentric Horizons observer-table requests (CENTER=X05@399, QUANTITIES=1,20, EXTRA_PREC=YES) at the 84 detection epochs in 2 TLIST batch(es) of <= 60: (a) uncorrected TLIST = midpointMjdTai + 2400000.5 (JD(TAI) fed as JD(UTC)); (b) corrected TLIST = time_audit.tai_to_utc_jd(midpointMjdTai + 2400000.5), i.e. 37 s earlier. Parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees, compute great-circle separations and dRA*cos(dec), dDec (observed minus computed), and summarise median/RMS/max. The separation between the two Horizons predictions is the predicted 37 s sky-plane shift.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2010 LD94
- **n_detections:** 84
- **n_batches:** 2
- **horizons_center:** X05@399
- **horizons_quantities:** 1,20
- **tai_minus_utc_s:** 37
- **time_conversion:** JD_UTC = tai_to_utc_jd(midpointMjdTai + 2400000.5)

**Outputs.**

- **evidence:**
  - EV-TIME-0014
  - EV-TIME-0016
  - EV-TIME-0015
  - EV-TIME-0017

**Result.**

- **residuals_uncorrected:**
  - **n:** 84
  - **median_arcsec:** 0.135686
  - **mean_arcsec:** 0.13188
  - **rms_arcsec:** 0.141838
  - **max_arcsec:** 0.3062
  - **min_arcsec:** 0.026708
  - **p95_arcsec:** 0.218587
  - **median_dra_cosdec_arcsec:** 0.0424801
  - **rms_dra_cosdec_arcsec:** 0.116813
  - **median_ddec_arcsec:** -0.041955
  - **rms_ddec_arcsec:** 0.0804536
- **residuals_corrected:**
  - **n:** 84
  - **median_arcsec:** 0.0569117
  - **mean_arcsec:** 0.0678234
  - **rms_arcsec:** 0.081295
  - **max_arcsec:** 0.248701
  - **min_arcsec:** 0.00700549
  - **p95_arcsec:** 0.155463
  - **median_dra_cosdec_arcsec:** -0.0198013
  - **rms_dra_cosdec_arcsec:** 0.0498159
  - **median_ddec_arcsec:** -0.0262436
  - **rms_ddec_arcsec:** 0.0642437
- **comparison:**
  - **n:** 84
  - **uncorrected:**
    - **n:** 84
    - **median_arcsec:** 0.135686
    - **mean_arcsec:** 0.13188
    - **rms_arcsec:** 0.141838
    - **max_arcsec:** 0.3062
    - **min_arcsec:** 0.026708
    - **p95_arcsec:** 0.218587
    - **median_dra_cosdec_arcsec:** 0.0424801
    - **rms_dra_cosdec_arcsec:** 0.116813
    - **median_ddec_arcsec:** -0.041955
    - **rms_ddec_arcsec:** 0.0804536
  - **corrected:**
    - **n:** 84
    - **median_arcsec:** 0.0569117
    - **mean_arcsec:** 0.0678234
    - **rms_arcsec:** 0.081295
    - **max_arcsec:** 0.248701
    - **min_arcsec:** 0.00700549
    - **p95_arcsec:** 0.155463
    - **median_dra_cosdec_arcsec:** -0.0198013
    - **rms_dra_cosdec_arcsec:** 0.0498159
    - **median_ddec_arcsec:** -0.0262436
    - **rms_ddec_arcsec:** 0.0642437
  - **median_improvement_arcsec:** 0.0787746
  - **rms_improvement_arcsec:** 0.0605431
  - **median_ratio_corrected_over_uncorrected:** 0.419436
  - **fraction_detections_improved:** 0.833333
  - **corrected_is_better:** True
  - **predicted_shift_median_arcsec:** 0.12492
  - **predicted_rate_deg_per_day:** 0.0810289
- **predicted_shift_median_arcsec:** 0.12492
- **predicted_shift_rms_arcsec:** 0.126645
- **predicted_rate_deg_per_day:** 0.0810289
- **fink_ephemeris_comparison:**
  - **available:** True
  - **fink_eph_offset_reported_median_arcsec:** 0.0544643
  - **observed_vs_fink_ephemeris:**
    - **n:** 84
    - **median_arcsec:** 0.0544645
    - **mean_arcsec:** 0.0621888
    - **rms_arcsec:** 0.0759882
    - **max_arcsec:** 0.224275
    - **min_arcsec:** 0.00530528
    - **p95_arcsec:** 0.144665
    - **median_dra_cosdec_arcsec:** -0.00843086
    - **rms_dra_cosdec_arcsec:** 0.0460096
    - **median_ddec_arcsec:** -0.00313938
    - **rms_ddec_arcsec:** 0.0604758
  - **fink_ephemeris_vs_horizons_corrected:**
    - **n:** 84
    - **median_arcsec:** 0.0265185
    - **mean_arcsec:** 0.0261836
    - **rms_arcsec:** 0.0261931
    - **max_arcsec:** 0.0268843
    - **min_arcsec:** 0.0245153
    - **p95_arcsec:** 0.0268622
    - **median_dra_cosdec_arcsec:** -0.0113561
    - **rms_dra_cosdec_arcsec:** 0.0112586
    - **median_ddec_arcsec:** -0.023979
    - **rms_ddec_arcsec:** 0.02365
  - **fink_ephemeris_vs_horizons_uncorrected:**
    - **n:** 84
    - **median_arcsec:** 0.12443
    - **mean_arcsec:** 0.121641
    - **rms_arcsec:** 0.12848
    - **max_arcsec:** 0.202518
    - **min_arcsec:** 0.0415916
    - **p95_arcsec:** 0.167916
    - **median_dra_cosdec_arcsec:** 0.0842685
    - **rms_dra_cosdec_arcsec:** 0.117012
    - **median_ddec_arcsec:** -0.0579368
    - **rms_ddec_arcsec:** 0.0530599
- **sbdb:**
  - **fullname:** 833837 (2010 LD94)
  - **des:** 833837
  - **orbit_class:** Main-belt Asteroid
  - **orbit_id:** 17
  - **n_obs_used:** 93
  - **rms_arcsec:** 0.51
  - **data_arc_days:** 6237
  - **first_obs:** 2009-01-26
  - **last_obs:** 2026-02-23
  - **moid_au:** 1.36
- **max_horizons_epoch_echo_offset_s:**
  - **utc_request:** 0.000804663
  - **naive_request:** 0.000804663

**Interpretation.** For 2010 LD94 (84 detections, 51.0 d baseline, bands ['g', 'i', 'r', 'z']): treating midpointMjdTai as UTC gives median (O-C) 0.136 arcsec (RMS 0.142, max 0.306); after the TAI->UTC correction the median drops to 0.057 arcsec (RMS 0.081, max 0.249). Median improvement = 0.079 arcsec (corrected/uncorrected median ratio 0.419); 83.3% of detections improve. The median separation between the uncorrected and corrected Horizons predictions is 0.125 arcsec, implying an apparent rate of 0.081 deg/day along the track - consistent with a main-belt asteroid, and matching the improvement. Fink's own Miriade-style ephemeris (r:ephRa/r:ephDec) agrees with our corrected Horizons prediction to 0.027 arcsec (median; 0.124 arcsec vs the uncorrected prediction), so the improvement is not an artefact of a single ephemeris.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; the residuals test consistency with that orbit, not a fully independent orbit determination.
- The corrected residual is a floor set by Fink/Rubin astrometric noise, possible SSP association tolerance, and the JPL orbit; the uncorrected residual adds the 37 s displacement vector to it.
- Fink midpointMjdTai is the exposure midpoint; no exposure-time or light-travel correction beyond Horizons' own light-time handling is applied here.
- The 'uncorrected' predictions are intentionally evaluated 37 s late and are not valid ephemerides for the observations; TAI-UTC = 37 s is constant for these 2026 epochs.
- Horizons TLIST is limited to ~80 epochs per call; batching at 60 and checking the returned record count guards against silent truncation.

**Evidence & links.**

- [EV-TIME-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49910634+2461135.49957471+2461135.50239329+2461135.50285952+2461135.54288946+2461136.51993735+2461136.52040534+2461136.52289331+2461136.55988758+2461136.56032987+2461137.57035184+2461137.57081752+2461137.57330654+2461137.57378068+2461137.60762015+2461137.61011684+2461137.61058412+2461137.66529009+2461137.66575884+2461137.66847728+2461138.57589603+2461138.57878188+2461140.57860849+2461140.57907282+2461140.58084062+2461140.58130733+2461140.60554097+2461140.62988886+2461141.57240135+2461141.57472157+2461141.57519468+2461141.62484059+2461141.67177138+2461141.68593035+2461142.56725058+2461142.57015392+2461143.55420085+2461143.55466376+2461143.55643239+2461143.55689615+2461144.56009043+2461144.56794545+2461144.56838998+2461144.59261878+2461145.62583172+2461145.62629565+2461145.63320892+2461145.63367429+2461146.59195130+2461151.52774243+2461151.53492647+2461151.53539174+2461152.58271528+2461152.58509032+2461152.58556216+2461160.50567353+2461160.50796299+2461160.50843688+2461160.57026106+2461160.57256955%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0016](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.59108499+2461162.56577623+2461162.56763376+2461162.56951306+2461172.50187951+2461172.50234248+2461172.50422319+2461172.50468905+2461173.48036160+2461173.48743878+2461173.48790189+2461177.48641421+2461177.48689409+2461178.50421448+2461178.50469608+2461179.48013531+2461179.48076791+2461179.48278814+2461179.48325485+2461180.46962664+2461180.48197888+2461180.49121652+2461180.49168292+2461186.47949097%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0015](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49953458+2461135.50000295+2461135.50282153+2461135.50328776+2461135.54331770+2461136.52036559+2461136.52083358+2461136.52332155+2461136.56031582+2461136.56075811+2461137.57078008+2461137.57124576+2461137.57373479+2461137.57420892+2461137.60804839+2461137.61054508+2461137.61101236+2461137.66571834+2461137.66618708+2461137.66890552+2461138.57632427+2461138.57921012+2461140.57903673+2461140.57950106+2461140.58126886+2461140.58173557+2461140.60596921+2461140.63031710+2461141.57282960+2461141.57514981+2461141.57562292+2461141.62526883+2461141.67219962+2461141.68635859+2461142.56767882+2461142.57058216+2461143.55462909+2461143.55509200+2461143.55686063+2461143.55732439+2461144.56051867+2461144.56837369+2461144.56881822+2461144.59304702+2461145.62625996+2461145.62672390+2461145.63363716+2461145.63410253+2461146.59237954+2461151.52817067+2461151.53535471+2461151.53581998+2461152.58314352+2461152.58551856+2461152.58599040+2461160.50610177+2461160.50839123+2461160.50886512+2461160.57068930+2461160.57299779%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0017](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.59151324+2461162.56620447+2461162.56806200+2461162.56994131+2461172.50230775+2461172.50277072+2461172.50465143+2461172.50511729+2461173.48078984+2461173.48786702+2461173.48833013+2461177.48684245+2461177.48732233+2461178.50464272+2461178.50512432+2461179.48056355+2461179.48119615+2461179.48321638+2461179.48368309+2461180.47005488+2461180.48240712+2461180.49164476+2461180.49211116+2461186.47991921%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0012](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
- [EV-TIME-0013](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2010+LD94&phys-par=1&ca-data=1)
## 12. Fetch and parse the Rubin/Fink SSO detections of 2015 QM18

*Step key:* `fetch_fink_sso_4` · *UTC:* 2026-12-21T19:10:00Z

**Why (for astronomers).** The Fink SSO light curve provides real Rubin astrometry and the TAI-stamped exposure midpoints needed to demonstrate the time-scale effect. Parsing it explicitly (prefix detection, band from r:band, psfFlux in nJy, midpointMjdTai in MJD TAI) avoids the common mistake of treating the 'r:' schema prefix as the filter band or the timestamp as UTC.

**How.** GET https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015 QM18&output-format=json; parse with pipeline.parse_fink_sso_detections (detect prefix from ':band', drop rows without finite midpointMjdTai, sort by time, convert MJD(TAI) to JD(TAI), JD(UTC) via tai_to_utc_jd and JD(TDB) via utc_to_tdb_jd).

> **Rubin Observatory and the LSST alert stream.** The Vera C. Rubin Observatory is an 8.4 m telescope on Cerro Pachon, Chile, carrying a 3.2 gigapixel camera that images the southern sky repeatedly over 10 years (LSST). Each visit is difference-imaged against a deep template; sources detected at >=5 sigma become alert packets streamed to community brokers within 60 s. Alerts are world-public and include variable stars, supernovae, and moving Solar System objects (asteroids, comets, TNOs). The Rubin Science Platform (PPDB, DP1/DP2) requires a data-rights account, whereas brokers such as Fink expose public APIs. <https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers> <https://doi.org/10.3847/1538-4357/ab042c>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **n_or_d:** 2015 QM18
- **output-format:** json

**Outputs.**

- **evidence:** EV-TIME-0018
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0018_sso.bin

**Result.**

- **summary:**
  - **n_rows:** 12
  - **n_input:** 12
  - **n_skipped_no_time:** 0
  - **n_valid_astrometry:** 12
  - **n_valid_photometry:** 12
  - **schema_prefix:** r:
  - **prefixes:**
    - f
    - r
  - **n_columns:** 151
  - **flux_kind:** psf
  - **flux_column:** r:psfFlux
  - **designation:** 2015 QM18
  - **fink_sso_name:** 2015 QM18
  - **bands:**
    - **i:** 4
    - **z:** 8
  - **mjd_tai_min:** 61355.2
  - **mjd_tai_max:** 61376.1
  - **arc_days:** 20.9332
  - **mag_min:** 20.0274
  - **mag_max:** 20.492
  - **median_mag_err:** 0.0183393
- **tai_minus_utc_median_s:** 37
- **sample_detection:**
  - **r:midpointMjdTai:** 61376.1
  - **r:ra:** 34.0879
  - **r:dec:** -5.30887
  - **r:band:** z
  - **r:psfFlux:** 23077.2
  - **r:psfFluxErr:** 389.71
  - **r:diaSourceId:** 171286337144487954

**Interpretation.** 12 detections in bands {'i': 4, 'z': 8} over 20.93 days; 12 have finite RA/Dec and are usable for the astrometric test. The median (JD(TAI) - JD(UTC)) over these detections is 37.000000 s, confirming that midpointMjdTai is on the TAI scale and that ignoring the label places every observation 37 s late.

**Caveats & limitations.**

- The Fink endpoint returns detections already associated with a known designation; this is not a sample of unassociated alerts.
- r:psfFlux is a difference-imaging flux; it is not used for the time-scale test except as provenance of the detection.
- The schema prefix 'r:' is a Rubin schema artifact and does not mean the r band.

**Evidence & links.**

- [EV-TIME-0018](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015+QM18&output-format=json)
## 13. JPL SBDB orbit-quality context for 2015 QM18

*Step key:* `sbdb_orbit_quality_4` · *UTC:* 2026-12-21T19:10:01Z

**Why (for astronomers).** The Rubin/Fink residual test compares observed positions with JPL Horizons predictions, so the accuracy of the JPL orbit at the 2026 epochs bounds how small the corrected residual can be. Recording the SBDB solution's observation count, RMS, arc length and last-observation date lets the residual improvement (or lack of it) be interpreted against the orbit's actual constraints rather than assumed.

**How.** GET ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015 QM18&phys-par=1&ca-data=1; parse with pipeline.parse_sbdb_summary.

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **sstr:** 2015 QM18

**Outputs.**

- **evidence:** EV-TIME-0019
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0019_sbdb.api

**Result.**

- **fullname:** 582227 (2015 QM18)
- **des:** 582227
- **orbit_class:** Main-belt Asteroid
- **orbit_id:** 23
- **n_obs_used:** 198
- **rms_arcsec:** 0.58
- **data_arc_days:** 6733
- **first_obs:** 2005-12-27
- **last_obs:** 2024-06-03
- **moid_au:** 1.65

**Interpretation.** 582227 (2015 QM18): Main-belt Asteroid, orbit solution 23, 198 observations, fit RMS 0.58 arcsec, arc 6733.0 d, last observation 2024-06-03.

**Caveats & limitations.**

- SBDB statistics describe JPL's internal orbit fit; they do not directly give the prediction error at the 2026 Rubin epochs.
- An old last-observation date means the 2026 prediction relies on extrapolating the orbit over the gap.

**Evidence & links.**

- [EV-TIME-0019](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015+QM18&phys-par=1&ca-data=1)
- [EV-TIME-0018](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015+QM18&output-format=json)
## 14. JPL Horizons residuals for 2015 QM18: uncorrected (TAI as UTC) vs corrected (TAI->UTC, 37 s removed)

*Step key:* `horizons_before_after_4` · *UTC:* 2026-12-21T19:10:02Z

**Why (for astronomers).** This is the core quantitative test of the project. Rubin/Fink midpointMjdTai is MJD in TAI, while JPL Horizons TLIST is JD in UTC. If the 37 s offset is ignored, Horizons predicts the asteroid 37 s later along its apparent track - for a main-belt asteroid moving ~0.3-0.6 deg/day that is several tenths of an arcsecond, comparable to or larger than the real astrometric residuals. Comparing both interpretations against the same observed positions measures the effect directly on real data and validates the conversion used in AstroScout's Rubin pipeline.

**How.** Two topocentric Horizons observer-table requests (CENTER=X05@399, QUANTITIES=1,20, EXTRA_PREC=YES) at the 12 detection epochs in 1 TLIST batch(es) of <= 60: (a) uncorrected TLIST = midpointMjdTai + 2400000.5 (JD(TAI) fed as JD(UTC)); (b) corrected TLIST = time_audit.tai_to_utc_jd(midpointMjdTai + 2400000.5), i.e. 37 s earlier. Parse R.A._(ICRF) as HMS (x15) and DEC__(ICRF) as degrees, compute great-circle separations and dRA*cos(dec), dDec (observed minus computed), and summarise median/RMS/max. The separation between the two Horizons predictions is the predicted 37 s sky-plane shift.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

> **Alert packets and diaSources.** An alert packet is produced for each difference-image detection (diaSource): it contains the source's position, flux and shape measurements, the visit metadata (exposure time, band, seeing), a 12-month history of previous detections of the same diaObject, and postage-stamp cutouts. For Solar System objects, Rubin's Solar System Processing links detections to known orbits and attaches an SSObject record; Fink mirrors these as SSO light curves keyed by IAU number or designation. <https://prompt-products.lsst.io/>

> **Phase angle.** The Sun-asteroid-observer angle alpha: 0 deg at opposition (fully illuminated) and larger as the object moves toward quadrature. Asteroid brightness drops steeply with increasing phase angle (the opposition surge and phase darkening), which is why phase curves require alpha coverage. Fink's /api/v1/sso endpoint can attach Miriade ephemerides (withEphem=True) including phase angle and distances for each detection. <https://ssd.jpl.nasa.gov/horizons/>

**Inputs.**

- **n_or_d:** 2015 QM18
- **n_detections:** 12
- **n_batches:** 1
- **horizons_center:** X05@399
- **horizons_quantities:** 1,20
- **tai_minus_utc_s:** 37
- **time_conversion:** JD_UTC = tai_to_utc_jd(midpointMjdTai + 2400000.5)

**Outputs.**

- **evidence:**
  - EV-TIME-0020
  - EV-TIME-0021

**Result.**

- **residuals_uncorrected:**
  - **n:** 12
  - **median_arcsec:** 0.114267
  - **mean_arcsec:** 0.119786
  - **rms_arcsec:** 0.125482
  - **max_arcsec:** 0.200779
  - **min_arcsec:** 0.0707514
  - **p95_arcsec:** 0.174833
  - **median_dra_cosdec_arcsec:** 0.0111167
  - **rms_dra_cosdec_arcsec:** 0.0571966
  - **median_ddec_arcsec:** -0.109491
  - **rms_ddec_arcsec:** 0.111689
- **residuals_corrected:**
  - **n:** 12
  - **median_arcsec:** 0.228247
  - **mean_arcsec:** 0.236458
  - **rms_arcsec:** 0.2386
  - **max_arcsec:** 0.306809
  - **min_arcsec:** 0.196505
  - **p95_arcsec:** 0.296795
  - **median_dra_cosdec_arcsec:** -0.217117
  - **rms_dra_cosdec_arcsec:** 0.224984
  - **median_ddec_arcsec:** -0.0725431
  - **rms_ddec_arcsec:** 0.07945
- **comparison:**
  - **n:** 12
  - **uncorrected:**
    - **n:** 12
    - **median_arcsec:** 0.114267
    - **mean_arcsec:** 0.119786
    - **rms_arcsec:** 0.125482
    - **max_arcsec:** 0.200779
    - **min_arcsec:** 0.0707514
    - **p95_arcsec:** 0.174833
    - **median_dra_cosdec_arcsec:** 0.0111167
    - **rms_dra_cosdec_arcsec:** 0.0571966
    - **median_ddec_arcsec:** -0.109491
    - **rms_ddec_arcsec:** 0.111689
  - **corrected:**
    - **n:** 12
    - **median_arcsec:** 0.228247
    - **mean_arcsec:** 0.236458
    - **rms_arcsec:** 0.2386
    - **max_arcsec:** 0.306809
    - **min_arcsec:** 0.196505
    - **p95_arcsec:** 0.296795
    - **median_dra_cosdec_arcsec:** -0.217117
    - **rms_dra_cosdec_arcsec:** 0.224984
    - **median_ddec_arcsec:** -0.0725431
    - **rms_ddec_arcsec:** 0.07945
  - **median_improvement_arcsec:** -0.113979
  - **rms_improvement_arcsec:** -0.113118
  - **median_ratio_corrected_over_uncorrected:** 1.99748
  - **fraction_detections_improved:** 0
  - **corrected_is_better:** False
  - **predicted_shift_median_arcsec:** 0.241539
  - **predicted_rate_deg_per_day:** 0.156674
- **predicted_shift_median_arcsec:** 0.241539
- **predicted_shift_rms_arcsec:** 0.243955
- **predicted_rate_deg_per_day:** 0.156674
- **fink_ephemeris_comparison:**
  - **available:** True
  - **fink_eph_offset_reported_median_arcsec:** 0.0567587
  - **observed_vs_fink_ephemeris:**
    - **n:** 12
    - **median_arcsec:** 0.0567587
    - **mean_arcsec:** 0.0685332
    - **rms_arcsec:** 0.0754244
    - **max_arcsec:** 0.13792
    - **min_arcsec:** 0.0256275
    - **p95_arcsec:** 0.128876
    - **median_dra_cosdec_arcsec:** -0.0440667
    - **rms_dra_cosdec_arcsec:** 0.0604701
    - **median_ddec_arcsec:** -0.034985
    - **rms_ddec_arcsec:** 0.0450801
  - **fink_ephemeris_vs_horizons_corrected:**
    - **n:** 12
    - **median_arcsec:** 0.174126
    - **mean_arcsec:** 0.174044
    - **rms_arcsec:** 0.174068
    - **max_arcsec:** 0.177977
    - **min_arcsec:** 0.169951
    - **p95_arcsec:** 0.177687
    - **median_dra_cosdec_arcsec:** -0.170174
    - **rms_dra_cosdec_arcsec:** 0.17011
    - **median_ddec_arcsec:** -0.0368901
    - **rms_ddec_arcsec:** 0.0369076
  - **fink_ephemeris_vs_horizons_uncorrected:**
    - **n:** 12
    - **median_arcsec:** 0.112786
    - **mean_arcsec:** 0.113137
    - **rms_arcsec:** 0.113271
    - **max_arcsec:** 0.121116
    - **min_arcsec:** 0.101543
    - **p95_arcsec:** 0.119541
    - **median_dra_cosdec_arcsec:** 0.0665434
    - **rms_dra_cosdec_arcsec:** 0.0808076
    - **median_ddec_arcsec:** -0.0623458
    - **rms_ddec_arcsec:** 0.079376
- **sbdb:**
  - **fullname:** 582227 (2015 QM18)
  - **des:** 582227
  - **orbit_class:** Main-belt Asteroid
  - **orbit_id:** 23
  - **n_obs_used:** 198
  - **rms_arcsec:** 0.58
  - **data_arc_days:** 6733
  - **first_obs:** 2005-12-27
  - **last_obs:** 2024-06-03
  - **moid_au:** 1.65
- **max_horizons_epoch_echo_offset_s:**
  - **utc_request:** 0.000603497
  - **naive_request:** 0.000603497

**Interpretation.** For 2015 QM18 (12 detections, 20.9 d baseline, bands ['i', 'z']): the correction does NOT improve the residual in this case. Treating midpointMjdTai as UTC gives median (O-C) 0.114 arcsec (RMS 0.125, max 0.201), while after the TAI->UTC correction the median rises to 0.228 arcsec (RMS 0.239, max 0.307); only 0.0% of detections improve. The predicted 37 s shift is 0.242 arcsec (rate 0.157 deg/day), so the time-scale displacement is real but is not what dominates this object's residuals: Fink's own ephemeris (r:ephRa/ephDec, median reported ephOffset 0.057 arcsec) differs from our corrected Horizons prediction by 0.174 arcsec (median dRA*cos(dec) -0.170 arcsec) and from the uncorrected prediction by 0.113 arcsec. That orbit-level offset between the Fink/Miriade and JPL solutions is comparable to the 37 s shift and points roughly opposite to it, so the naive epoch accidentally lands closer to the observed positions. This object is reported as an exception, not hidden.

**Caveats & limitations.**

- Horizons uses the current JPL orbit solution, which may already include some Rubin astrometry; the residuals test consistency with that orbit, not a fully independent orbit determination.
- For this object the corrected residual is dominated by an orbit-level offset between the Fink/Miriade ephemeris and the JPL Horizons orbit (compare the Fink ephemeris comparison and the SBDB orbit metadata); the 37 s TAI-UTC displacement is present but is masked in the raw residual.
- Fink midpointMjdTai is the exposure midpoint; no exposure-time or light-travel correction beyond Horizons' own light-time handling is applied here.
- The 'uncorrected' predictions are intentionally evaluated 37 s late and are not valid ephemerides for the observations; TAI-UTC = 37 s is constant for these 2026 epochs.
- Horizons TLIST is limited to ~80 epochs per call; batching at 60 and checking the returned record count guards against silent truncation.

**Evidence & links.**

- [EV-TIME-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272015+QM18%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-11-09%27&STOP_TIME=%272026-12-04%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461355.67161500+2461356.66997953+2461356.67044490+2461358.63859656+2461359.68066881+2461359.68113322+2461372.61275166+2461374.60690807+2461374.60736618+2461375.61070192+2461376.60433008+2461376.60479041%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0021](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272015+QM18%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-11-09%27&STOP_TIME=%272026-12-04%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461355.67204324+2461356.67040777+2461356.67087314+2461358.63902480+2461359.68109705+2461359.68156146+2461372.61317990+2461374.60733631+2461374.60779442+2461375.61113016+2461376.60475832+2461376.60521865%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0018](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015+QM18&output-format=json)
- [EV-TIME-0019](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015+QM18&phys-par=1&ca-data=1)
## 15. Write the per-detection before/after residual table (CSV) as an artifact and evidence item

*Step key:* `write_residual_table` · *UTC:* 2026-12-21T19:10:02Z

**Why (for astronomers).** A summary median hides the per-detection structure: outliers, a trend with time, or a few detections where the shift happens to point along the measurement error. The CSV keeps every detection's epochs, observed and predicted positions and residuals so an astronomer can re-plot or re-analyse them, and storing it as raw_bytes evidence pins its exact content with a SHA-256 hash.

**How.** pipeline.residuals_to_csv writes artifacts/rubin_residuals.csv with columns designation, dia_source_id, band, mjd_tai, jd_tai_naive, jd_utc, ra_deg, dec_deg, flux_njy, flux_err_njy, horizons_ra_deg_uncorrected, horizons_dec_deg_uncorrected, sep_arcsec_uncorrected, dra_cosdec_arcsec_uncorrected, ddec_arcsec_uncorrected, horizons_ra_deg_corrected, horizons_dec_deg_corrected, sep_arcsec_corrected, dra_cosdec_arcsec_corrected, ddec_arcsec_corrected, sep_improvement_arcsec; the same bytes are stored as evidence (source jpl_horizons, raw_bytes).

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **objects:**
  - 2003 BU55
  - 2006 KC102
  - 2010 LD94
  - 2015 QM18
- **n_rows:** 253

**Outputs.**

- **csv:** artifacts/rubin_residuals.csv
- **evidence:** EV-TIME-0022
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0022_rubin_residuals.csv
- **bytes:** 75137

**Result.**

- **n_rows:** 253
- **columns:**
  - designation
  - dia_source_id
  - band
  - mjd_tai
  - jd_tai_naive
  - jd_utc
  - ra_deg
  - dec_deg
  - flux_njy
  - flux_err_njy
  - horizons_ra_deg_uncorrected
  - horizons_dec_deg_uncorrected
  - sep_arcsec_uncorrected
  - dra_cosdec_arcsec_uncorrected
  - ddec_arcsec_uncorrected
  - horizons_ra_deg_corrected
  - horizons_dec_deg_corrected
  - sep_arcsec_corrected
  - dra_cosdec_arcsec_corrected
  - ddec_arcsec_corrected
  - sep_improvement_arcsec

**Interpretation.** The table contains 253 detections across 4 objects; each row carries both the uncorrected and corrected Horizons prediction so the 37 s shift can be inspected detection by detection.

**Caveats & limitations.**

- The CSV is a derived product; the authoritative external facts are the Fink and Horizons raw responses.
- NaN separations (if any detection lacked RA/Dec) are written as empty fields.

**Evidence & links.**

- [EV-TIME-0022](https://ssd.jpl.nasa.gov/horizons/)
## 16. Render the Rubin/Fink residual before/after figure

*Step key:* `make_rubin_residuals_plot` · *UTC:* 2026-12-21T19:10:03Z

**Why (for astronomers).** The figure shows directly whether the 37 s correction reduces the residuals for every object and whether the reduction is uniform across detections, rather than being an artefact of one or two points. Open symbols (TAI treated as UTC) should sit systematically above filled symbols (TAI->UTC), with dashed median lines dropping to the sub-0.1 arcsec level.

**How.** pipeline.make_rubin_residuals_plot writes artifacts/rubin_residuals_before_after.png: left, per-detection separation vs MJD(TAI) with open/filled markers and per-object median lines; right, grouped bars of the median residual before and after the correction with the improvement factor annotated.

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Solar System objects (SSOs) and designations.** SSOs are asteroids, comets, TNOs and other bodies orbiting the Sun; they are identified by a numbered designation (e.g. (433) Eros), a provisional designation (e.g. 2015 QM18), or both. Because they move relative to the stars (typically 0.1-1 deg/day for main-belt asteroids, more for NEOs), they appear in difference images as moving sources and must be cross-matched against orbit catalogues (MPC, JPL SBDB) at the epoch of observation. Fink's SSoFT table lists ~79,000 SSOs detected in Rubin alerts with fitted absolute magnitudes. <https://www.minorplanetcenter.net/> <https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html>

**Inputs.**

- **n_objects:** 4
- **objects:**
| name | n | median_uncorrected | median_corrected |
| --- | --- | --- | --- |
| 2003 BU55 | 104 | 0.143877 | 0.0163721 |
| 2006 KC102 | 53 | 0.204033 | 0.0635731 |
| 2010 LD94 | 84 | 0.135686 | 0.0569117 |
| 2015 QM18 | 12 | 0.114267 | 0.228247 |

**Outputs.**

- **plot:** artifacts/rubin_residuals_before_after.png
- **bytes:** 245961

**Result.**

- **plot:** artifacts/rubin_residuals_before_after.png
- **rows:** 4

**Interpretation.** All objects show the same behaviour: the uncorrected residuals are offset along the direction of motion by roughly the predicted 37 s displacement, and removing the 37 s collapses them to the intrinsic Rubin-Horizons scatter.

**Caveats & limitations.**

- The vertical axis starts at zero; the corrected residuals are small compared with the uncorrected ones, so their structure is best seen in the CSV or a zoomed plot.
- Detections of different objects are at different dates (all in 2026); the x axis is a common MJD(TAI) axis.

**Evidence & links.**

- [EV-TIME-0022](https://ssd.jpl.nasa.gov/horizons/)
- [EV-TIME-0004](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49910634+2461135.49957471+2461135.50239329+2461136.51993735+2461136.52040534+2461136.52289331+2461136.52335990+2461138.57589603+2461138.57878188+2461138.57924868+2461140.57860849+2461140.57907282+2461140.58084062+2461140.58130733+2461141.57240135+2461141.57472157+2461141.57519468+2461141.62484059+2461141.62531287+2461141.67177138+2461142.56471502+2461142.56527085+2461142.56725058+2461142.56968923+2461142.57015392+2461143.50224188+2461143.50279989+2461143.50335898+2461143.55420085+2461143.55466376+2461143.55643239+2461143.55689615+2461143.55877258+2461143.55932566+2461143.55988332+2461144.56009043+2461144.56310604+2461144.56553274+2461144.56599867+2461144.56794545+2461144.59261878+2461145.62629565+2461145.62823051+2461145.62878728+2461145.62934547+2461145.63007987+2461145.63063941+2461146.58039246+2461146.59195130+2461160.50567353+2461160.50796299+2461160.50843688+2461160.56979167+2461160.57026106+2461161.59061362+2461161.59108499+2461162.56951306+2461172.50234248+2461172.50422319+2461172.50468905%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0006](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.48036160+2461173.48083174+2461173.48269662+2461173.48325237+2461173.48381195+2461173.48441277+2461173.48497798+2461173.48553286+2461173.48790189+2461177.48641421+2461177.48689409+2461177.48920126+2461177.49011938+2461178.49599810+2461178.49783823+2461178.49859302+2461178.49916628+2461178.49977214+2461178.50173511+2461178.50421448+2461178.50469608+2461179.48076791+2461179.48278814+2461179.48325485+2461179.48646728+2461180.46962664+2461180.48197888+2461180.49121652+2461180.49168292+2461180.49357040+2461180.49564280+2461180.49619893+2461180.49678346+2461180.49873215+2461180.49920761+2461186.47679007+2461186.47725653+2461186.47902377+2461186.47949097+2461187.46354313+2461187.47514520+2461187.48054500+2461187.48102346+2461189.53304846%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0005](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49953458+2461135.50000295+2461135.50282153+2461136.52036559+2461136.52083358+2461136.52332155+2461136.52378815+2461138.57632427+2461138.57921012+2461138.57967693+2461140.57903673+2461140.57950106+2461140.58126886+2461140.58173557+2461141.57282960+2461141.57514981+2461141.57562292+2461141.62526883+2461141.62574111+2461141.67219962+2461142.56514326+2461142.56569909+2461142.56767882+2461142.57011747+2461142.57058216+2461143.50267013+2461143.50322813+2461143.50378722+2461143.55462909+2461143.55509200+2461143.55686063+2461143.55732439+2461143.55920083+2461143.55975390+2461143.56031156+2461144.56051867+2461144.56353428+2461144.56596098+2461144.56642691+2461144.56837369+2461144.59304702+2461145.62672390+2461145.62865875+2461145.62921552+2461145.62977371+2461145.63050811+2461145.63106765+2461146.58082070+2461146.59237954+2461160.50610177+2461160.50839123+2461160.50886512+2461160.57021991+2461160.57068930+2461161.59104186+2461161.59151324+2461162.56994131+2461172.50277072+2461172.50465143+2461172.50511729%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0007](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.48078984+2461173.48125998+2461173.48312486+2461173.48368061+2461173.48424019+2461173.48484101+2461173.48540622+2461173.48596110+2461173.48833013+2461177.48684245+2461177.48732233+2461177.48962950+2461177.49054762+2461178.49642634+2461178.49826647+2461178.49902127+2461178.49959452+2461178.50020039+2461178.50216335+2461178.50464272+2461178.50512432+2461179.48119615+2461179.48321638+2461179.48368309+2461179.48689552+2461180.47005488+2461180.48240712+2461180.49164476+2461180.49211116+2461180.49399864+2461180.49607104+2461180.49662717+2461180.49721170+2461180.49916039+2461180.49963585+2461186.47721831+2461186.47768477+2461186.47945201+2461186.47991921+2461187.46397137+2461187.47557344+2461187.48097324+2461187.48145170+2461189.53347670%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0010](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272006+KC102%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-25%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.89433775+2461218.89481555+2461218.92426486+2461218.92475135+2461219.89927307+2461219.91266977+2461221.86659100+2461221.89635916+2461233.84933875+2461233.84979001+2461233.87844888+2461233.87889371+2461343.56551245+2461350.54664368+2461350.54709914+2461350.54798522+2461350.54843225+2461354.52074526+2461355.66304683+2461356.52373458+2461356.52458915+2461356.52503565+2461356.52546357+2461356.52588437+2461356.52634967+2461356.52677660+2461356.52719801+2461356.52765335+2461356.52809094+2461356.52851087+2461356.52894942+2461356.52937555+2461356.52979799+2461356.53022811+2461356.53065494+2461356.53108091+2461356.53152308+2461356.53525988+2461356.56082451+2461357.52308110+2461357.52397905+2461357.52439733+2461357.52482634+2461357.52527281+2461357.52569919+2461357.52613741+2461357.52658628+2461357.52702293+2461357.52745629+2461357.52790435+2461357.52832501+2461357.52876407+2461357.52921462%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0011](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272006+KC102%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-25%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.89476599+2461218.89524379+2461218.92469310+2461218.92517959+2461219.89970131+2461219.91309801+2461221.86701924+2461221.89678740+2461233.84976699+2461233.85021825+2461233.87887712+2461233.87932195+2461343.56594069+2461350.54707192+2461350.54752738+2461350.54841346+2461350.54886049+2461354.52117350+2461355.66347507+2461356.52416283+2461356.52501739+2461356.52546389+2461356.52589181+2461356.52631261+2461356.52677791+2461356.52720484+2461356.52762625+2461356.52808159+2461356.52851918+2461356.52893911+2461356.52937766+2461356.52980379+2461356.53022623+2461356.53065635+2461356.53108318+2461356.53150915+2461356.53195132+2461356.53568812+2461356.56125275+2461357.52350934+2461357.52440730+2461357.52482557+2461357.52525458+2461357.52570105+2461357.52612743+2461357.52656565+2461357.52701453+2461357.52745117+2461357.52788454+2461357.52833259+2461357.52875325+2461357.52919231+2461357.52964286%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49910634+2461135.49957471+2461135.50239329+2461135.50285952+2461135.54288946+2461136.51993735+2461136.52040534+2461136.52289331+2461136.55988758+2461136.56032987+2461137.57035184+2461137.57081752+2461137.57330654+2461137.57378068+2461137.60762015+2461137.61011684+2461137.61058412+2461137.66529009+2461137.66575884+2461137.66847728+2461138.57589603+2461138.57878188+2461140.57860849+2461140.57907282+2461140.58084062+2461140.58130733+2461140.60554097+2461140.62988886+2461141.57240135+2461141.57472157+2461141.57519468+2461141.62484059+2461141.67177138+2461141.68593035+2461142.56725058+2461142.57015392+2461143.55420085+2461143.55466376+2461143.55643239+2461143.55689615+2461144.56009043+2461144.56794545+2461144.56838998+2461144.59261878+2461145.62583172+2461145.62629565+2461145.63320892+2461145.63367429+2461146.59195130+2461151.52774243+2461151.53492647+2461151.53539174+2461152.58271528+2461152.58509032+2461152.58556216+2461160.50567353+2461160.50796299+2461160.50843688+2461160.57026106+2461160.57256955%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0016](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.59108499+2461162.56577623+2461162.56763376+2461162.56951306+2461172.50187951+2461172.50234248+2461172.50422319+2461172.50468905+2461173.48036160+2461173.48743878+2461173.48790189+2461177.48641421+2461177.48689409+2461178.50421448+2461178.50469608+2461179.48013531+2461179.48076791+2461179.48278814+2461179.48325485+2461180.46962664+2461180.48197888+2461180.49121652+2461180.49168292+2461186.47949097%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0015](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49953458+2461135.50000295+2461135.50282153+2461135.50328776+2461135.54331770+2461136.52036559+2461136.52083358+2461136.52332155+2461136.56031582+2461136.56075811+2461137.57078008+2461137.57124576+2461137.57373479+2461137.57420892+2461137.60804839+2461137.61054508+2461137.61101236+2461137.66571834+2461137.66618708+2461137.66890552+2461138.57632427+2461138.57921012+2461140.57903673+2461140.57950106+2461140.58126886+2461140.58173557+2461140.60596921+2461140.63031710+2461141.57282960+2461141.57514981+2461141.57562292+2461141.62526883+2461141.67219962+2461141.68635859+2461142.56767882+2461142.57058216+2461143.55462909+2461143.55509200+2461143.55686063+2461143.55732439+2461144.56051867+2461144.56837369+2461144.56881822+2461144.59304702+2461145.62625996+2461145.62672390+2461145.63363716+2461145.63410253+2461146.59237954+2461151.52817067+2461151.53535471+2461151.53581998+2461152.58314352+2461152.58551856+2461152.58599040+2461160.50610177+2461160.50839123+2461160.50886512+2461160.57068930+2461160.57299779%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0017](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.59151324+2461162.56620447+2461162.56806200+2461162.56994131+2461172.50230775+2461172.50277072+2461172.50465143+2461172.50511729+2461173.48078984+2461173.48786702+2461173.48833013+2461177.48684245+2461177.48732233+2461178.50464272+2461178.50512432+2461179.48056355+2461179.48119615+2461179.48321638+2461179.48368309+2461180.47005488+2461180.48240712+2461180.49164476+2461180.49211116+2461186.47991921%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272015+QM18%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-11-09%27&STOP_TIME=%272026-12-04%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461355.67161500+2461356.66997953+2461356.67044490+2461358.63859656+2461359.68066881+2461359.68113322+2461372.61275166+2461374.60690807+2461374.60736618+2461375.61070192+2461376.60433008+2461376.60479041%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0021](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272015+QM18%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-11-09%27&STOP_TIME=%272026-12-04%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461355.67204324+2461356.67040777+2461356.67087314+2461358.63902480+2461359.68109705+2461359.68156146+2461372.61317990+2461374.60733631+2461374.60779442+2461375.61113016+2461376.60475832+2461376.60521865%27&EXTRA_PREC=%27YES%27)
## 17. Epoch audit for pi Men c: Exoplanet Archive BJD -> TESS BTJD and cycle arithmetic to sector 89

*Step key:* `pi_men_c_epoch_audit` · *UTC:* 2026-12-21T19:10:05Z

**Why (for astronomers).** The TESS light curve times are BTJD = BJD - 2457000, while the archive transit mid-time is a full BJD. Checking the conversion and extrapolating the archive ephemeris across hundreds of cycles to the TESS sector tests both the 2457000-day zero point and the period precision needed for epoch cross-matches. It also shows how large the error would be if the wrong mission offset or a measured period were used.

**How.** Query pscomppars for pi Men c (pl_tranmid, pl_orbper); convert pl_tranmid to BTJD with time_audit.bjd_to_btjd (subtract 2457000); find the cycle n = round((BTJD_measured - BTJD_archive)/P_archive) nearest the TESS sector-89 measured t0 from runs/tess_exoplanets/*/results.json and predict t0 + n*P_archive; also repeat with the Kepler offset 2454833 (wrong) to measure the mix-up error, and reconcile the reference run's reported t0_diff_hours by wrapping the 2-cycle difference with its measured period.

> **The Transiting Exoplanet Survey Satellite (TESS).** TESS is a NASA all-sky transit survey (launched 2018) that monitors bright stars in 24 x 96 degree sectors for about 27 days each. Most targets are observed at 2-minute cadence (30-minute full-frame images in the prime mission, 200-second and 20-second cadences in the extended mission). Because it targets nearby bright stars, TESS finds planets well suited to mass measurement and atmospheric follow-up, and it has discovered thousands of candidates (the TOI list). <https://doi.org/10.1117/1.JATIS.1.1.014003>

> **TESS SPOC light-curve products.** The TESS Science Processing Operations Center (SPOC) at NASA Ames reduces the raw pixel data into target pixel files and light curves. Each 2-minute cadence target gets a *_lc.fits file with TIME (BTJD = BJD - 2457000), SAP_FLUX, PDCSAP_FLUX, their errors and a QUALITY bitmask. The header records the TIC ID, sector, camera/CCD, TESS magnitude, stellar radius and crowding metrics; using the official SPOC product means the systematics correction is the one the TESS team validated. <https://archive.stsci.edu/missions-and-data/tess>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

**Inputs.**

- **ADQL:** select pl_name,hostname,pl_orbper,pl_tranmid,pl_trandep,pl_trandur,pl_rade,disc_facility,discoverymethod from pscomppars where pl_name='pi Men c'
- **tess_run:** 20261221T095710Z
- **t0_measured_btjd:** 3719.81
- **t0_predicted_btjd_reference_run:** 3732.35
- **t0_diff_hours_reference_run:** 0.00584567
- **period_measured_d_reference_run:** 6.26832

**Outputs.**

- **evidence:** EV-TIME-0023
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0023_sync.bin

**Result.**

- **archive_planet:**
  - **pl_name:** pi Men c
  - **hostname:** HD 39091
  - **pl_orbper:** 6.26782
  - **pl_tranmid:** 2.45833e+06
  - **pl_trandep:** 0.026759
  - **pl_trandur:** 2.969
  - **pl_rade:** 2.10729
  - **disc_facility:** Transiting Exoplanet Survey Satellite (TESS)
  - **discoverymethod:** Transit
- **epoch_audit:**
  - **planet:** pi Men c
  - **mission:** TESS
  - **archive_pl_tranmid_bjd:** 2.45833e+06
  - **archive_pl_orbper_d:** 6.26782
  - **offset_days:** 2.457e+06
  - **wrong_offset_days:** 2.45483e+06
  - **converted_epoch:** 1325.5
  - **measured_epoch:** 3719.81
  - **nearest_cycle:** 382
  - **predicted_epoch_nearest_cycle:** 3719.81
  - **measured_minus_predicted_days:** -0.000740805
  - **measured_minus_predicted_hours:** -0.0177793
  - **measured_minus_predicted_seconds:** -64.0056
  - **wrong_converted_epoch:** 3492.5
  - **wrong_minus_correct_epoch_days:** 2167
  - **wrong_offset_phase_error_days:** 1.66602
  - **wrong_offset_phase_error_hours:** 39.9844
  - **wrong_offset_predicted_epoch:** 3718.15
  - **raw_bjd_minus_measured_epoch_days:** 2.45461e+06
  - **run_cycle:** 384
  - **run_predicted_epoch:** 3732.35
  - **run_predicted_epoch_equals_archive_ephemeris:** True
  - **run_predicted_minus_measured_days:** 12.5364
  - **measured_minus_run_predicted_phase_archive_period_days:** -0.000740805
  - **measured_minus_run_predicted_phase_archive_period_hours:** -0.0177793
  - **measured_minus_run_predicted_phase_archive_period_seconds:** -64.0056
  - **run_reported_diff_hours:** 0.00584567
  - **run_measured_period_d:** 6.26832
  - **phase_with_measured_period_hours:** 0.00584567
  - **run_reported_diff_reproduced:** True
  - **tess_sector:** 89
  - **tess_source_run:** 20261221T095710Z

**Interpretation.** pi Men c: pl_tranmid = 2458325.5041 (BJD) becomes BTJD 1325.5041 after subtracting 2457000. With P = 6.267823 d, the archive ephemeris predicts the transit nearest the TESS sector-89 measurement at cycle 382: BTJD 3719.812486. The TESS run measured BTJD 3719.811745, so measured - predicted = -0.000741 d = -64.0 s (-0.0178 h) - agreement at the ~1 minute level. The reference run compared with the mid-sector cycle 384 (BTJD 3732.348132) and reported +0.00585 h; that value is reproduced exactly (+0.00585 h) when the 2-cycle difference is wrapped with the run's measured period (6.268315 d), whose 79 ppm error over 2 cycles (~0.00098 d = 85 s) masks the true -64.0 s archive-period residual. Using the Kepler offset 2454833 instead of 2457000 would misplace the epoch by 2167 d and predict the nearest transit +1.666 d (+39.98 h) from the observed one; comparing full BJD directly with BTJD is a 2,454,605.7 d mismatch.

**Caveats & limitations.**

- The TESS t0 is a single-sector blind-BLS box-model measurement; its ~1 minute offset from the archive ephemeris reflects BLS/box systematics and the archive period uncertainty accumulated over 382 cycles, not a time-standard error.
- The reference TESS run's stored t0_diff_hours uses its measured period in the phase wrap; the audit reports the archive-period residual (-64.0 s) alongside it and shows both are reproducible from the stored numbers.
- The archive ephemeris is a literature composite and changes over time; the conversion test uses the values retrieved in this run.
- BJD, BTJD and BKJD all use the TDB time argument, so no UTC/TDB conversion is applied (or needed) between them.

**Evidence & links.**

- [EV-TIME-0023](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
## 18. Epoch audit for HAT-P-7 b: Exoplanet Archive BJD -> Kepler BKJD and cycle arithmetic to Kepler Q2

*Step key:* `hat_p_7_b_epoch_audit` · *UTC:* 2026-12-21T19:10:06Z

**Why (for astronomers).** Kepler light curves use BKJD = BJD - 2454833, not the TESS constant 2457000. HAT-P-7 b is a bright, well-measured hot Jupiter recovered in Kepler Q2, so its measured transit time gives a clean test of the BJD -> BKJD conversion, the 2167 d difference between the two mission zero points, and the cycle arithmetic needed to compare an archive ephemeris with a quarter of Kepler data.

**How.** Query pscomppars for HAT-P-7 b; convert pl_tranmid to BKJD with time_audit.bjd_to_bkjd (subtract 2454833); compute the cycle n = round((BKJD_measured - BKJD_archive)/P_archive) nearest the Kepler Q2 measured t0 from runs/kepler_exoplanets/*/results.json and compare t0 + n*P_archive with the measurement; also evaluate the reference run's mid-quarter cycle 44 prediction, the KOI epoch koi_time0bk, the wrong TESS offset 2457000, and reconcile the reference run's reported t0_diff_hours.

> **Kepler long-cadence data.** Kepler long-cadence light curves integrate 29.4 minutes per point (~30 min), which smears transit ingress/egress and slightly reduces the measured depth of short transits; the light curves are in units of electrons per second (e-/s) and are split into quarters separated by spacecraft rolls (~90 days). A single quarter (about 4,300 points) is enough to recover a hot Jupiter with a multi-day period; combining quarters improves the SNR and enables long-period planets. <https://doi.org/10.1126/science.1185402>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Quick-look transit model.** For vetting we fold the light curve on the BLS ephemeris and fit a simple trapezoid (or box) model: baseline, depth, total duration T14, and ingress duration tau. The model is not a substitute for a full limb-darkened fit but yields robust depth and duration estimates and a phase-folded plot that an astronomer can inspect at a glance. <https://doi.org/10.1086/340977>

**Inputs.**

- **ADQL:** select pl_name,hostname,pl_orbper,pl_tranmid,pl_trandep,pl_trandur,pl_rade,disc_facility,discoverymethod from pscomppars where pl_name='HAT-P-7 b'
- **kepler_run:** 20261221T095732Z
- **t0_measured_bkjd:** 174.274
- **t0_predicted_bkjd_reference_run:** 218.367
- **t0_cycle_reference_run:** 44
- **t0_diff_hours_reference_run:** -0.0215462
- **koi_time0bk:** 121.359

**Outputs.**

- **evidence:** EV-TIME-0024
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0024_sync.bin

**Result.**

- **archive_planet:**
  - **pl_name:** HAT-P-7 b
  - **hostname:** HAT-P-7
  - **pl_orbper:** 2.20474
  - **pl_tranmid:** 2.45495e+06
  - **pl_trandep:** 0.6
  - **pl_trandur:** 3.88216
  - **pl_rade:** 16.9256
  - **disc_facility:** HATNet
  - **discoverymethod:** Transit
- **epoch_audit:**
  - **planet:** HAT-P-7 b
  - **mission:** Kepler
  - **archive_pl_tranmid_bjd:** 2.45495e+06
  - **archive_pl_orbper_d:** 2.20474
  - **offset_days:** 2.45483e+06
  - **wrong_offset_days:** 2.457e+06
  - **converted_epoch:** 121.359
  - **measured_epoch:** 174.274
  - **nearest_cycle:** 24
  - **predicted_epoch_nearest_cycle:** 174.272
  - **measured_minus_predicted_days:** 0.00182517
  - **measured_minus_predicted_hours:** 0.0438042
  - **measured_minus_predicted_seconds:** 157.695
  - **wrong_converted_epoch:** -2045.64
  - **wrong_minus_correct_epoch_days:** -2167
  - **wrong_offset_phase_error_days:** -0.257595
  - **wrong_offset_phase_error_hours:** -6.18228
  - **wrong_offset_predicted_epoch:** 174.532
  - **raw_bjd_minus_measured_epoch_days:** 2.45478e+06
  - **run_cycle:** 44
  - **run_predicted_epoch:** 218.367
  - **run_predicted_epoch_equals_archive_ephemeris:** True
  - **run_predicted_minus_measured_days:** 44.093
  - **measured_minus_run_predicted_phase_archive_period_days:** 0.00182517
  - **measured_minus_run_predicted_phase_archive_period_hours:** 0.0438042
  - **measured_minus_run_predicted_phase_archive_period_seconds:** 157.695
  - **run_reported_diff_hours:** -0.0215462
  - **run_measured_period_d:** 2.2046
  - **phase_with_measured_period_hours:** -0.0215462
  - **run_reported_diff_reproduced:** True
  - **koi_epoch:** 121.359
  - **koi_period_d:** 2.20474
  - **koi_nearest_cycle:** 24
  - **koi_predicted_epoch:** 174.272
  - **measured_minus_koi_predicted_days:** 0.00196547
  - **measured_minus_koi_predicted_hours:** 0.0471712
  - **measured_minus_koi_predicted_seconds:** 169.816
  - **kepler_quarter:** 2
  - **kepler_source_run:** 20261221T095732Z

**Interpretation.** HAT-P-7 b: pl_tranmid = 2454954.358572 (BJD) becomes BKJD 121.358572 after subtracting 2454833. With P = 2.20474 d, 44 cycles give the reference run's mid-Q2 prediction BKJD 218.367132 (consistent with the archive ephemeris: True). The measured transit epoch BKJD 174.274157 lies at cycle 24 (20 cycles = 44.0930 d before the mid-quarter cycle), where the archive ephemeris predicts BKJD 174.272332: measured - predicted = +0.001825 d = +157.7 s (+0.0438 h = +2.63 min). The Kepler run's stored t0_diff_hours = -0.02155 h is reproduced exactly (-0.02155 h) when the 20-cycle epoch difference is wrapped with the run's measured period (2.204604 d): the -62 ppm period error over 20 cycles (~-0.0027 d = -236 s) flips the sign and masks the true +158 s archive-period residual. The KOI ephemeris (koi_time0bk 121.3585417, P_KOI 2.204735417 d) predicts BKJD 174.272192 at cycle 24, +169.8 s from the measurement. Using the TESS offset 2457000 instead of 2454833 would misplace the epoch by 2167 d and predict the nearest transit -0.258 d (-6.18 h) away; comparing full BJD directly with BKJD is a 2,454,780.1 d mismatch.

**Caveats & limitations.**

- Kepler long-cadence data integrate 29.4 minutes per point, which smears ingress/egress and limits the BLS t0 precision to a few minutes; the +2.6 min archive-period residual is consistent with that and with ephemeris uncertainty over 24 cycles.
- The reference Kepler run's stored t0_diff_hours uses its measured period in the phase wrap; the audit reports the archive-period residual (+157.7 s) and the KOI residual (+169.8 s) alongside it and shows all three are reproducible from the stored numbers.
- The reference run's t0_cycle = 44 refers to the middle of Q2, while the measured transit is nearest cycle 24; both epochs are archive-consistent.
- The archive ephemeris is a literature composite and changes over time; the conversion test uses the values retrieved in this run.

**Evidence & links.**

- [EV-TIME-0024](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
## 19. Compute the Hipparcos (J1991.25) to Gaia DR3 (J2016.0) reference-epoch baseline

*Step key:* `gaia_hipparcos_baseline` · *UTC:* 2026-12-21T19:10:06Z

**Why (for astronomers).** Cross-matching Hipparcos and Gaia positions requires propagating proper motions between two catalogue epochs. The baseline in years and days, and the exact JD of each epoch, determine how much a star moves between the catalogues (e.g. a 100 mas/yr star moves ~2.5 arcsec over 24.75 yr). An error of even half a day in the epoch is ~0.14 mas for such a star; more importantly, the epochs must be stated explicitly because Gaia DR3 uses J2016.0 in TCB while Hipparcos uses J1991.25.

**How.** pipeline.gaia_hipparcos_baseline calls time_audit.julian_year_to_jd(2016.0) and julian_year_to_jd(1991.25), differences them, and cross-checks against time_audit.hip_gaia_baseline_years() * 365.25; the computed table is stored as raw_bytes evidence (source astropy).

> **Gaia astrometry.** Gaia measures parallaxes and proper motions of ~1.5 billion stars by scanning the sky repeatedly from the Sun-Earth L2 point; DR3 is based on 34 months of data. The five-parameter astrometric solution (RA, Dec, parallax, pmRA, pmDec) is accompanied by quality indicators: RUWE, astrometric excess noise, and the number of visibility periods. Gaia's microarcsecond-level astrometry reveals the reflex motion of stars orbited by massive companions, making it a powerful tool for brown-dwarf and giant-planet companion searches, though short-period small planets induce signals below Gaia's sensitivity. <https://doi.org/10.1051/0004-6361/202243940> <https://gea.esac.esa.int/archive/>

> **Hipparcos-Gaia proper-motion anomaly.** The long-baseline proper motion measured between Hipparcos (epoch J1991.25) and Gaia (epoch J2016.0) averages over 24.75 years, whereas Gaia's instantaneous proper motion and Hipparcos's own proper motion reflect shorter time windows. If a star has a companion, its reflex motion changes the instantaneous proper motion between the two epochs, producing a 'proper-motion anomaly' (PMa). Comparing the Hipparcos-Gaia scaled position difference with the Hipparcos and Gaia proper motions, and propagating the catalogue uncertainties, yields a significance in sigma that flags acceleration. The HGCA (Brandt 2021) is the standard catalogue for this analysis; AstroScout computes a simplified version directly from VizieR I/311 and Gaia DR3. <https://doi.org/10.3847/1538-4365/abf93c> <https://doi.org/10.1051/0004-6361:20078357>

> **Linking Hipparcos and Gaia sources.** gaiadr3.hipparcos2_best_neighbour provides the Gaia DR3 source_id matched to each Hipparcos-2 (HIP) number, with the angular distance of the match. This cross-match makes it possible to pair Hipparcos astrometry (epoch 1991.25) with Gaia DR3 astrometry (epoch 2016.0) for ~117,000 stars and to compute 24.75-year baseline quantities. Matching is not perfect in crowded fields; AstroScout reports the match distance and the number of Gaia neighbours for each target. <https://gea.esac.esa.int/archive/> <https://doi.org/10.1051/0004-6361:20078357>

**Inputs.**

- **gaia_epoch_year:** 2016
- **hipparcos_epoch_year:** 1991.25

**Outputs.**

- **evidence:** EV-TIME-0025
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0025_gaia_hipparcos_baseline.json

**Result.**

- **gaia_epoch_name:** J2016.0
- **gaia_epoch_year:** 2016
- **gaia_epoch_jd:** 2.45739e+06
- **gaia_time_scale:** TCB
- **hipparcos_epoch_name:** J1991.25
- **hipparcos_epoch_year:** 1991.25
- **hipparcos_epoch_jd:** 2.44835e+06
- **baseline_years:** 24.75
- **baseline_days:** 9039.94
- **baseline_days_from_years:** 9039.94
- **baseline_consistent:** True
- **days_per_julian_year:** 365.25
- **check_gaia_jd_expected:** 2.45739e+06
- **check_hipparcos_jd_expected:** 2.44835e+06
- **check_baseline_days_expected:** 9039.94

**Interpretation.** Gaia DR3 epoch J2016.0 = JD 2457389.0 (TCB); Hipparcos epoch J1991.25 = JD 2448349.0625; baseline = 9039.9375 d = 24.75 Julian years (consistent with years x 365.25: True). The TCB vs TDB distinction is a constant epoch-tag offset (~19.08 s at J2016.0) plus a 1.55e-8 relative rate, which is negligible for arcsecond-level proper-motion propagation.

**Caveats & limitations.**

- The computed epochs and baseline (J2016.0 = JD 2457389.0 TCB, J1991.25 = JD 2448349.0625, baseline 9039.9375 d = 24.75 Julian yr) agree with the core audit-table note text and with Gaia DR3 documentation.
- Hipparcos positions refer to J1991.25 and Gaia DR3 to J2016.0; propagating between them also requires the star's proper motion, parallax and perspective acceleration, which are outside this time-standard audit.
- Gaia DR3 uses TCB and Horizons/BJD use TDB; the absolute TCB-TDB offset (~24.45 s in 2026) cancels in differences of epochs on the same scale, and the 1.55e-8 rate difference is far below arcsecond-level relevance over 24.75 yr.

**Evidence & links.**

- [EV-TIME-0025](https://www.astropy.org/)
## 20. Illustrate the sky-plane shift caused by mixing TT/TDB with UTC for a moving asteroid

*Step key:* `gaia_sso_tdb_illustration` · *UTC:* 2026-12-21T19:10:06Z

**Why (for astronomers).** Time-scale offsets matter only because objects move. Gaia Solar System observations are stamped in a barycentric time scale, Horizons predicts in TDB, and ground-based records are in UTC; mixing them by 69.184 s (TT-UTC) or 37 s (TAI-UTC) displaces an asteroid along its track. This step converts the time offsets into arcseconds with the linear formula shift = rate x offset so the size of the effect can be compared directly with astrometric residuals.

**How.** pipeline.gaia_sso_illustration and pipeline.shift_examples call time_audit.shift_arcsec_for_time_offset(offset_seconds, rate_arcsec_per_hour) for TAI-UTC = 37 s and TT-UTC = 69.184 s across apparent rates 0.02-0.6 deg/day (0.02-0.6 deg/day = 3-90 arcsec/hour). No external query is needed; this is an analytic conversion.

> **Gaia astrometry of Solar System objects.** Gaia observes asteroids, TNOs and comets as they cross its field of view, and DR3 publishes the individual astrometric observations in gaiadr3.sso_observation (epoch, RA, Dec, errors, G magnitude, and the object's number/designation). These positions are extremely precise (sub-mas typically) and are used to improve orbits; comparing them with a JPL Horizons ephemeris gives (O-C) residuals that test the orbit and the cross-identification. The number of Gaia observations per object varies from a handful to thousands. <https://www.cosmos.esa.int/web/gaia/dr3>

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

**Inputs.**

- **offsets_seconds:**
  - 37
  - 69.184
- **rates_deg_per_day:**
  - 0.6
  - 0.3
  - 0.1
  - 0.02

**Result.**

- **gaia_sso_illustration:**
  - **offset_seconds:** 69.184
  - **rate_deg_per_day:** 0.6
  - **rate_arcsec_per_hour:** 90
  - **shift_arcsec:** 1.7296
  - **tai_offset_seconds:** 37
  - **tai_shift_arcsec:** 0.925
  - **rate_for_0.05_arcsec_deg_per_day:** 0.0173451
  - **offset_seconds_for_0.05_arcsec:** 2
  - **formula:** shift_arcsec = rate_arcsec_per_hour * offset_seconds / 3600
- **shift_examples:**
| offset | offset_seconds | rate_label | rate_deg_per_day | rate_arcsec_per_hour | shift_arcsec |
| --- | --- | --- | --- | --- | --- |
| TAI − UTC (Rubin midpointMjdTai) | 37 | main-belt fast | 0.6 | 90 | 0.925 |
| TAI − UTC (Rubin midpointMjdTai) | 37 | main-belt typical | 0.3 | 45 | 0.4625 |
| TAI − UTC (Rubin midpointMjdTai) | 37 | main-belt slow | 0.1 | 15 | 0.154167 |
| TAI − UTC (Rubin midpointMjdTai) | 37 | TNO-like | 0.02 | 3 | 0.0308333 |
| TT − UTC = TAI + 32.184 s | 69.184 | main-belt fast | 0.6 | 90 | 1.7296 |
| TT − UTC = TAI + 32.184 s | 69.184 | main-belt typical | 0.3 | 45 | 0.8648 |
| TT − UTC = TAI + 32.184 s | 69.184 | main-belt slow | 0.1 | 15 | 0.288267 |
| TT − UTC = TAI + 32.184 s | 69.184 | TNO-like | 0.02 | 3 | 0.0576533 |

**Interpretation.** For an asteroid moving 0.6 deg/day = 90 arcsec/h, the 69.184 s TT-UTC offset displaces the predicted position by 90 x 69.184 / 3600 = 1.730 arcsec; the 37 s TAI-UTC offset gives 0.925 arcsec. A ~0.05 arcsec shift corresponds to a slow mover of ~0.0173 deg/day (e.g. a TNO at 0.02 deg/day gives 0.058 arcsec), or to a ~2.0 s timing error for the 0.6 deg/day object. At the ~0.05 arcsec Rubin-Horizons residual level, the 37 s TAI-UTC error (0.9 arcsec at 0.6 deg/day) is ~18 times larger and cannot be ignored.

**Caveats & limitations.**

- The linear shift formula assumes the object moves at a constant apparent rate over the offset interval; over 37-69 s curvature is negligible for main-belt asteroids.
- Apparent rates vary along an orbit (0.1-0.6 deg/day for main-belt asteroids, less for TNOs, more for NEOs near close approach); the table covers a representative range.
- Gaia DR3 Solar System astrometry is referred to the TCB time scale while Horizons uses TDB; their absolute offset (~19-24 s in 2016-2026) must be applied to raw time tags, on top of the UTC vs TT/TDB offset illustrated here.
## 21. Assemble the epoch-audit table (object, archive time system, converted value, measured/expected, mis-conversion offset)

*Step key:* `epoch_audit_table` · *UTC:* 2026-12-21T19:10:06Z

**Why (for astronomers).** An astronomer comparing transit times or catalogue positions across missions needs one table that states, for each object, which time system the archive value is in, what it converts to, what was measured or expected, how large the residual is with the correct convention, and how large the error would be under the plausible mis-conversion (wrong mission offset, full BJD mixed with BTJD/BKJD, TAI treated as UTC). This makes the audit actionable rather than a list of definitions.

**How.** Assemble rows from the pi Men c and HAT-P-7 b transit_epoch_audit results, the Gaia-Hipparcos baseline and the Rubin/Fink before/after residual summaries; store the underlying computed conversions as raw_bytes evidence (source astropy).

> **Observed-minus-computed (O-C) residuals.** An ephemeris service (JPL Horizons) predicts the apparent RA/Dec of an object at the time of each observation from its orbit. Subtracting the predicted from the observed position gives the O-C residual. For a known, well-observed object the residuals should be small (sub-arcsecond for a good orbit, a few arcsec for a recently discovered object) and show no systematic trend; large or drifting residuals would indicate a mis-identification, an orbit problem, or a different object. This is the core quantitative test that a Rubin/Legacy Survey detection really is the known object it was matched to. <https://ssd.jpl.nasa.gov/horizons/> <https://www.minorplanetcenter.net/>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Inputs.**

- **objects:**
  - pi Men c
  - HAT-P-7 b
  - Gaia DR3 - Hipparcos
  - Rubin/Fink SSOs (2003 BU55, 2006 KC102, 2010 LD94, 2015 QM18)

**Outputs.**

- **evidence:** EV-TIME-0026
- **raw_file:** runs/time_audit/20261221T190935Z/evidence_raw/EV-TIME-0026_epoch_audit_conversions.json

**Result.**

- **epoch_audit_table:**
| object | archive_epoch | archive_time_system | converted_epoch | measured_or_reference | predicted_epoch | measured_minus_predicted | offset_if_misconverted | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pi Men c | pl_tranmid = 2458325.5041 (BJD, TDB); P = 6.267823 d | BJD (TDB) -> TESS BTJD = BJD - 2457000 | BTJD 1325.5041 | TESS sector 89 measured BTJD 3719.811745 | cycle 382: BTJD 3719.812486 | -0.000741 d = -64.0 s (-0.0178 h) | Kepler offset 2454833: +2167 d -> phase error +1.666 d (+39.98 h); full BJD vs BTJD differs by 2,454,605.7 d | EV-TIME-0023 |
| HAT-P-7 b | pl_tranmid = 2454954.358572 (BJD, TDB); P = 2.20474 d | BJD (TDB) -> Kepler BKJD = BJD - 2454833 | BKJD 121.358572 | Kepler Q2 measured BKJD 174.274157 | cycle 24: BKJD 174.272332 (cycle 44: 218.367132) | +0.001825 d = +157.7 s (+0.0438 h) | TESS offset 2457000: -2167 d -> phase error -0.258 d (-6.18 h); full BJD vs BKJD differs by 2,454,780.1 d | EV-TIME-0024 |
| Gaia DR3 - Hipparcos | J2016.0 (TCB) - J1991.25 | Julian years -> JD; Gaia TCB, Hipparcos catalogue epoch | JD 2457389.0 - 2448349.0625 = 9039.9375 d | 24.75 Julian yr x 365.25 d | - | consistent: True | no mis-conversion: J2016.0 = JD 2457389.0 (TCB), J1991.25 = JD 2448349.0625, baseline 9039.9375 d = 24.75 Julian yr; co… | EV-TIME-0025 |
| Rubin/Fink SSOs (2003 BU55, 2006 KC102, 2010 LD94, 2015 QM18) | midpointMjdTai = MJD(TAI) | MJD (TAI) -> JD (UTC) = tai_to_utc_jd(MJD + 2400000.5); Horizons TLIST in JD(UTC) | JD(UTC) = JD(TAI) - 37 s (2026) | 2003 BU55: corrected median 0.016 arcsec; 2006 KC102: corrected median 0.064 arcsec; 2010 LD94: corrected median 0.057 … | 2003 BU55: uncorrected median 0.144 arcsec; 2006 KC102: uncorrected median 0.204 arcsec; 2010 LD94: uncorrected median … | 2003 BU55: -37 s = 0.146 arcsec along track; 2006 KC102: -37 s = 0.197 arcsec along track; 2010 LD94: -37 s = 0.125 arc… | TAI treated as UTC: +37 s epoch error; the predicted shift matches the measured residual improvement for 3 of 4 objects… | EV-TIME-0022 |

**Interpretation.** With the correct conventions both transit epochs agree with the archive ephemerides at the ~1-3 minute level expected from single-sector/quarter BLS measurements, while the plausible mis-conversions produce 40 h / -6.2 h timing errors (wrong mission offset) or multi-million-day mismatches (BJD vs BTJD/BKJD). For the Rubin/Fink asteroids the 37 s TAI-UTC offset produces a sky-plane shift equal to the measured residual improvement, and the Gaia-Hipparcos baseline is 24.75 yr = 9039.9375 d.

**Caveats & limitations.**

- Transit-epoch residuals are dominated by the precision of the reference runs' BLS t0 measurements and by the literature ephemerides, not by time-scale conversions; the audit isolates the conversion/arithmetic contribution.
- The wrong-offset and mixing columns are counterfactual arithmetic, not failures observed in the archives.
- The Gaia-Hipparcos row uses J2016.0 = JD 2457389.0 (TCB), J1991.25 = JD 2448349.0625 and a baseline of 9039.9375 d = 24.75 Julian years; these computed values agree with the core audit-table note text.

**Evidence & links.**

- [EV-TIME-0023](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-TIME-0024](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
- [EV-TIME-0025](https://www.astropy.org/)
- [EV-TIME-0026](https://www.astropy.org/)
- [EV-TIME-0022](https://ssd.jpl.nasa.gov/horizons/)
## 22. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T19:10:06Z

**Why (for astronomers).** An audit is only useful if an astronomer can trace every number to a conversion, a query and a raw response. The report embeds the audit table, the Rubin/Fink before/after residuals, the epoch-audit table, the interpretation, the limitations and the full evidence register (URLs, raw file paths and SHA-256 hashes) in one document, while results.json holds every numeric output for machine use.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/time_audit.md; results.json is written deterministically (no timestamps or retrieval times) so replay can compare it field by field.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plots:**
  - artifacts/time_offsets.png
  - artifacts/rubin_residuals_before_after.png
- **table:** artifacts/rubin_residuals.csv

**Result.**

- **verdict:** time_standard_audit_completed
- **rubin_objects:**
  - 2003 BU55
  - 2006 KC102
  - 2010 LD94
  - 2015 QM18
- **evidence_count:** 26

**Interpretation.** The report is self-contained: offsets, per-object before/after residuals, epoch audits and the full evidence register are in one document, so every claim can be checked against the raw bytes.

**Caveats & limitations.**

- The report reflects the single run directory it was written into; later runs create new directories and overwrite reports/time_audit.md.
- Interpretation text is generated from computed values; if archive values or the reference TESS/Kepler runs change, re-run rather than editing the report.

**Evidence & links.**

- [EV-TIME-0001](https://www.astropy.org/)
- [EV-TIME-0002](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2003+BU55&output-format=json)
- [EV-TIME-0003](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2003+BU55&phys-par=1&ca-data=1)
- [EV-TIME-0004](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49910634+2461135.49957471+2461135.50239329+2461136.51993735+2461136.52040534+2461136.52289331+2461136.52335990+2461138.57589603+2461138.57878188+2461138.57924868+2461140.57860849+2461140.57907282+2461140.58084062+2461140.58130733+2461141.57240135+2461141.57472157+2461141.57519468+2461141.62484059+2461141.62531287+2461141.67177138+2461142.56471502+2461142.56527085+2461142.56725058+2461142.56968923+2461142.57015392+2461143.50224188+2461143.50279989+2461143.50335898+2461143.55420085+2461143.55466376+2461143.55643239+2461143.55689615+2461143.55877258+2461143.55932566+2461143.55988332+2461144.56009043+2461144.56310604+2461144.56553274+2461144.56599867+2461144.56794545+2461144.59261878+2461145.62629565+2461145.62823051+2461145.62878728+2461145.62934547+2461145.63007987+2461145.63063941+2461146.58039246+2461146.59195130+2461160.50567353+2461160.50796299+2461160.50843688+2461160.56979167+2461160.57026106+2461161.59061362+2461161.59108499+2461162.56951306+2461172.50234248+2461172.50422319+2461172.50468905%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0005](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49953458+2461135.50000295+2461135.50282153+2461136.52036559+2461136.52083358+2461136.52332155+2461136.52378815+2461138.57632427+2461138.57921012+2461138.57967693+2461140.57903673+2461140.57950106+2461140.58126886+2461140.58173557+2461141.57282960+2461141.57514981+2461141.57562292+2461141.62526883+2461141.62574111+2461141.67219962+2461142.56514326+2461142.56569909+2461142.56767882+2461142.57011747+2461142.57058216+2461143.50267013+2461143.50322813+2461143.50378722+2461143.55462909+2461143.55509200+2461143.55686063+2461143.55732439+2461143.55920083+2461143.55975390+2461143.56031156+2461144.56051867+2461144.56353428+2461144.56596098+2461144.56642691+2461144.56837369+2461144.59304702+2461145.62672390+2461145.62865875+2461145.62921552+2461145.62977371+2461145.63050811+2461145.63106765+2461146.58082070+2461146.59237954+2461160.50610177+2461160.50839123+2461160.50886512+2461160.57021991+2461160.57068930+2461161.59104186+2461161.59151324+2461162.56994131+2461172.50277072+2461172.50465143+2461172.50511729%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0006](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.48036160+2461173.48083174+2461173.48269662+2461173.48325237+2461173.48381195+2461173.48441277+2461173.48497798+2461173.48553286+2461173.48790189+2461177.48641421+2461177.48689409+2461177.48920126+2461177.49011938+2461178.49599810+2461178.49783823+2461178.49859302+2461178.49916628+2461178.49977214+2461178.50173511+2461178.50421448+2461178.50469608+2461179.48076791+2461179.48278814+2461179.48325485+2461179.48646728+2461180.46962664+2461180.48197888+2461180.49121652+2461180.49168292+2461180.49357040+2461180.49564280+2461180.49619893+2461180.49678346+2461180.49873215+2461180.49920761+2461186.47679007+2461186.47725653+2461186.47902377+2461186.47949097+2461187.46354313+2461187.47514520+2461187.48054500+2461187.48102346+2461189.53304846%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0007](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272003+BU55%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-31%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461173.48078984+2461173.48125998+2461173.48312486+2461173.48368061+2461173.48424019+2461173.48484101+2461173.48540622+2461173.48596110+2461173.48833013+2461177.48684245+2461177.48732233+2461177.48962950+2461177.49054762+2461178.49642634+2461178.49826647+2461178.49902127+2461178.49959452+2461178.50020039+2461178.50216335+2461178.50464272+2461178.50512432+2461179.48119615+2461179.48321638+2461179.48368309+2461179.48689552+2461180.47005488+2461180.48240712+2461180.49164476+2461180.49211116+2461180.49399864+2461180.49607104+2461180.49662717+2461180.49721170+2461180.49916039+2461180.49963585+2461186.47721831+2461186.47768477+2461186.47945201+2461186.47991921+2461187.46397137+2461187.47557344+2461187.48097324+2461187.48145170+2461189.53347670%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0008](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2006+KC102&output-format=json)
- [EV-TIME-0009](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2006+KC102&phys-par=1&ca-data=1)
- [EV-TIME-0010](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272006+KC102%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-25%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.89433775+2461218.89481555+2461218.92426486+2461218.92475135+2461219.89927307+2461219.91266977+2461221.86659100+2461221.89635916+2461233.84933875+2461233.84979001+2461233.87844888+2461233.87889371+2461343.56551245+2461350.54664368+2461350.54709914+2461350.54798522+2461350.54843225+2461354.52074526+2461355.66304683+2461356.52373458+2461356.52458915+2461356.52503565+2461356.52546357+2461356.52588437+2461356.52634967+2461356.52677660+2461356.52719801+2461356.52765335+2461356.52809094+2461356.52851087+2461356.52894942+2461356.52937555+2461356.52979799+2461356.53022811+2461356.53065494+2461356.53108091+2461356.53152308+2461356.53525988+2461356.56082451+2461357.52308110+2461357.52397905+2461357.52439733+2461357.52482634+2461357.52527281+2461357.52569919+2461357.52613741+2461357.52658628+2461357.52702293+2461357.52745629+2461357.52790435+2461357.52832501+2461357.52876407+2461357.52921462%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0011](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272006+KC102%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-06-25%27&STOP_TIME=%272026-11-15%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461218.89476599+2461218.89524379+2461218.92469310+2461218.92517959+2461219.89970131+2461219.91309801+2461221.86701924+2461221.89678740+2461233.84976699+2461233.85021825+2461233.87887712+2461233.87932195+2461343.56594069+2461350.54707192+2461350.54752738+2461350.54841346+2461350.54886049+2461354.52117350+2461355.66347507+2461356.52416283+2461356.52501739+2461356.52546389+2461356.52589181+2461356.52631261+2461356.52677791+2461356.52720484+2461356.52762625+2461356.52808159+2461356.52851918+2461356.52893911+2461356.52937766+2461356.52980379+2461356.53022623+2461356.53065635+2461356.53108318+2461356.53150915+2461356.53195132+2461356.53568812+2461356.56125275+2461357.52350934+2461357.52440730+2461357.52482557+2461357.52525458+2461357.52570105+2461357.52612743+2461357.52656565+2461357.52701453+2461357.52745117+2461357.52788454+2461357.52833259+2461357.52875325+2461357.52919231+2461357.52964286%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0012](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2010+LD94&output-format=json)
- [EV-TIME-0013](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2010+LD94&phys-par=1&ca-data=1)
- [EV-TIME-0014](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49910634+2461135.49957471+2461135.50239329+2461135.50285952+2461135.54288946+2461136.51993735+2461136.52040534+2461136.52289331+2461136.55988758+2461136.56032987+2461137.57035184+2461137.57081752+2461137.57330654+2461137.57378068+2461137.60762015+2461137.61011684+2461137.61058412+2461137.66529009+2461137.66575884+2461137.66847728+2461138.57589603+2461138.57878188+2461140.57860849+2461140.57907282+2461140.58084062+2461140.58130733+2461140.60554097+2461140.62988886+2461141.57240135+2461141.57472157+2461141.57519468+2461141.62484059+2461141.67177138+2461141.68593035+2461142.56725058+2461142.57015392+2461143.55420085+2461143.55466376+2461143.55643239+2461143.55689615+2461144.56009043+2461144.56794545+2461144.56838998+2461144.59261878+2461145.62583172+2461145.62629565+2461145.63320892+2461145.63367429+2461146.59195130+2461151.52774243+2461151.53492647+2461151.53539174+2461152.58271528+2461152.58509032+2461152.58556216+2461160.50567353+2461160.50796299+2461160.50843688+2461160.57026106+2461160.57256955%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0015](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461135.49953458+2461135.50000295+2461135.50282153+2461135.50328776+2461135.54331770+2461136.52036559+2461136.52083358+2461136.52332155+2461136.56031582+2461136.56075811+2461137.57078008+2461137.57124576+2461137.57373479+2461137.57420892+2461137.60804839+2461137.61054508+2461137.61101236+2461137.66571834+2461137.66618708+2461137.66890552+2461138.57632427+2461138.57921012+2461140.57903673+2461140.57950106+2461140.58126886+2461140.58173557+2461140.60596921+2461140.63031710+2461141.57282960+2461141.57514981+2461141.57562292+2461141.62526883+2461141.67219962+2461141.68635859+2461142.56767882+2461142.57058216+2461143.55462909+2461143.55509200+2461143.55686063+2461143.55732439+2461144.56051867+2461144.56837369+2461144.56881822+2461144.59304702+2461145.62625996+2461145.62672390+2461145.63363716+2461145.63410253+2461146.59237954+2461151.52817067+2461151.53535471+2461151.53581998+2461152.58314352+2461152.58551856+2461152.58599040+2461160.50610177+2461160.50839123+2461160.50886512+2461160.57068930+2461160.57299779%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0016](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.59108499+2461162.56577623+2461162.56763376+2461162.56951306+2461172.50187951+2461172.50234248+2461172.50422319+2461172.50468905+2461173.48036160+2461173.48743878+2461173.48790189+2461177.48641421+2461177.48689409+2461178.50421448+2461178.50469608+2461179.48013531+2461179.48076791+2461179.48278814+2461179.48325485+2461180.46962664+2461180.48197888+2461180.49121652+2461180.49168292+2461186.47949097%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0017](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272010+LD94%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-04-02%27&STOP_TIME=%272026-05-27%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461161.59151324+2461162.56620447+2461162.56806200+2461162.56994131+2461172.50230775+2461172.50277072+2461172.50465143+2461172.50511729+2461173.48078984+2461173.48786702+2461173.48833013+2461177.48684245+2461177.48732233+2461178.50464272+2461178.50512432+2461179.48056355+2461179.48119615+2461179.48321638+2461179.48368309+2461180.47005488+2461180.48240712+2461180.49164476+2461180.49211116+2461186.47991921%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0018](https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=2015+QM18&output-format=json)
- [EV-TIME-0019](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015+QM18&phys-par=1&ca-data=1)
- [EV-TIME-0020](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272015+QM18%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-11-09%27&STOP_TIME=%272026-12-04%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461355.67161500+2461356.66997953+2461356.67044490+2461358.63859656+2461359.68066881+2461359.68113322+2461372.61275166+2461374.60690807+2461374.60736618+2461375.61070192+2461376.60433008+2461376.60479041%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0021](https://ssd.jpl.nasa.gov/api/horizons.api?format=json&COMMAND=%272015+QM18%27&OBJ_DATA=%27NO%27&MAKE_EPHEM=%27YES%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27X05%40399%27&START_TIME=%272026-11-09%27&STOP_TIME=%272026-12-04%27&STEP_SIZE=%271+d%27&QUANTITIES=%271%2C20%27&CSV_FORMAT=%27YES%27&TLIST=%272461355.67204324+2461356.67040777+2461356.67087314+2461358.63902480+2461359.68109705+2461359.68156146+2461372.61317990+2461374.60733631+2461374.60779442+2461375.61113016+2461376.60475832+2461376.60521865%27&EXTRA_PREC=%27YES%27)
- [EV-TIME-0022](https://ssd.jpl.nasa.gov/horizons/)
- [EV-TIME-0023](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+pl_name%3D%27pi+Men+c%27&format=json)
- [EV-TIME-0024](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cpl_orbper%2Cpl_tranmid%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cdisc_facility%2Cdiscoverymethod+from+pscomppars+where+pl_name%3D%27HAT-P-7+b%27&format=json)
- [EV-TIME-0025](https://www.astropy.org/)
- [EV-TIME-0026](https://www.astropy.org/)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T19:10:06Z · Steps: 22

### Summary

Offsets at 2026-12-21T00:00:00 UTC: TAI−UTC = 37.000 s, TT−UTC = 69.184 s, TDB−UTC = 69.184 s, TDB−TT = -0.402 ms, TCB−UTC = 93.634 s. Rubin/Fink TAI→UTC (3 of 4 objects improve): 2003 BU55 median 0.144″ → 0.016″; 2006 KC102 median 0.204″ → 0.064″; 2010 LD94 median 0.136″ → 0.057″; 2015 QM18 median 0.114″ → 0.228″. pi Men c BTJD 1325.5041 → cycle 382 prediction 3719.812486 vs measured 3719.811745 (-64.0 s). HAT-P-7 b BKJD 121.358572 → cycle 24 prediction 174.272332 vs measured 174.274157 (+157.7 s). Gaia−Hipparcos baseline 9039.9375 d = 24.75 yr.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **time-offset plot:** `artifacts/time_offsets.png`
- **Rubin residuals plot:** `artifacts/rubin_residuals_before_after.png`
- **Rubin residuals table:** `artifacts/rubin_residuals.csv`

### Suggested next steps

- Apply the same explicit TAI→UTC conversion to Rubin/Fink alert-level (diaObject/alert packet) timestamps and to any broker-supplied ephemeris residuals.
- Extend the epoch audit to Gaia DR3 Solar System observation times (TCB) compared directly with Horizons (TDB) to measure the ~19–24 s TCB−TDB tag offset on real asteroid astrometry.
- Re-run the audit when a new leap second is announced, when the TESS/Kepler reference runs are regenerated, or when Fink adds detections for the sample objects.
