# Evidence register — alert_dossier

Run directory: `runs/alert_dossier/20261221T190830Z` · 7 evidence items · generated 2026-12-21T19:08:47Z

Every item below points to a byte-exact copy of the raw response stored in `evidence_raw/`. The SHA-256 hash can be re-verified at any time with `python scripts/verify_evidence.py`.

## Summary table

| ID | Claim | Source / query link | Retrieved (UTC) | SHA-256 (short) |
| --- | --- | --- | --- | --- |
| EV-ALERT-0001 | Fink/LSST lists 17 alert tags, 10 of them API-supported; tag 'extragalactic_new_candidate' is API-supported: Select LSS… | [Fink/LSST public API](https://api.lsst.fink-portal.org/api/v1/tags) | 2026-12-21T19:08:30Z | ebdea57800c1 |
| EV-ALERT-0002 | Fink tag 'extragalactic_new_candidate' returns 1 alert(s); selected diaObjectId 171369954607628332, diaSourceId 1713699… | [Fink/LSST public API](https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=j… | 2026-12-21T19:08:31Z | 55e89f851292 |
| EV-ALERT-0003 | Alert time normalisation: midpointMjdTai 61395.359215336 (MJD TAI) = JD 2461395.859215336 (TAI) = JD 2461395.858787095 … | [Astropy (time scales, units, FITS, tables)](https://www.astropy.org/) | 2026-12-21T19:08:31Z | 1441095f5ee0 |
| EV-ALERT-0004 | Gaia DR3 returns 2 source(s) within 15 arcsec of RA 137.314525, Dec +1.299509 (ICRS); nearest source_id 384360200167867… | [Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELE… | 2026-12-21T19:08:33Z | 051e504b5616 |
| EV-ALERT-0005 | Legacy Survey DR10 Tractor (Data Lab TAP) returns 6 source(s) in the box around RA 137.314525, Dec +1.299509 (ICRS); ne… | [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top… | 2026-12-21T19:08:39Z | 2490be8ed445 |
| EV-ALERT-0006 | NASA Exoplanet Archive pscomppars returns no confirmed-planet row within 15 arcsec of RA 137.314525, Dec +1.299509 (ICR… | [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%… | 2026-12-21T19:08:41Z | 3fbbd4c6d761 |
| EV-ALERT-0007 | MAST CAOM (Mast.Caom.Cone, radius 15 arcsec) returns 72 observation(s) whose footprint overlaps RA 137.314525, Dec +1.2… | [Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/api/v0/invoke) | 2026-12-21T19:08:47Z | 5b3a88f3861f |

## Full evidence records

### EV-ALERT-0001 — Fink/LSST lists 17 alert tags, 10 of them API-supported; tag 'extragalactic_new_candidate' is API-supported: Select LSST alerts new (< 5days first apparition), bright (mag < 24), potentially extragalactic with a fading or rising rate passing the cuts

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/tags>
- **Query parameters:** `{"endpoint": "/api/v1/tags"}`
- **Retrieved (UTC):** 2026-12-21T19:08:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0001_fink_tags.json` · 2,755 bytes · `unknown`
- **SHA-256:** `ebdea57800c10f1d99f63dc9f54a1b1b48c9a56f61bb5670696a56f6162eaeb3`
- **Excerpt from the raw response:** `{"n_tags": 17, "n_api_supported": 10, "selected_tag": {"API support": true, "description": "Select LSST alerts new (< 5days first apparition), bright (mag < 24), potentially extragalactic with a fading or rising rate passing the cuts"}}`
- **Interpretation (why this is evidence):** The tags endpoint is the broker's own registry of curated alert selections. Confirming that the demo tag is marked 'API support': true shows that /api/v1/tags?tag=<tag> is a documented public query rather than a guessed endpoint, and records the broker's definition of what the tag selects.
- **Caveats:** Tag definitions are maintained by Fink and can change; a tag selects alerts by broker-side cuts and is a selection function, not a physical classification.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/tags> · <https://lsst.fink-portal.org/>

### EV-ALERT-0002 — Fink tag 'extragalactic_new_candidate' returns 1 alert(s); selected diaObjectId 171369954607628332, diaSourceId 171369954921152518, RA 137.314525, Dec +1.299509, band i, midpointMjdTai 61395.359215 (MJD TAI), psfFlux 30216.5 nJy (SNR 7.184), classifier scores: cats=0.7856, earlySNIa=-1, snnSnVsOthers=0.7659.

- **Source:** Fink/LSST public API — Fink broker (Moller et al. 2021, MNRAS 501, 3272) -- Fink/LSST API
- **DOI:** [10.1093/mnras/staa3385](https://doi.org/10.1093/mnras/staa3385)
- **Citations for this data/source:** [Moller et al. 2021](https://doi.org/10.1093/mnras/staa3602); [Fink/LSST API](https://api.lsst.fink-portal.org/)
- **Landing page:** <https://api.lsst.fink-portal.org/>
- **Exact query / download URL:** <https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json>
- **Query parameters:** `{"tag": "extragalactic_new_candidate", "n": 1, "output-format": "json"}`
- **Retrieved (UTC):** 2026-12-21T19:08:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0002_fink_alert_extragalactic_new_candidate.json` · 3,815 bytes · `unknown`
- **SHA-256:** `55e89f8512928c0e141a9b09b97017a0e386c1df2a6d28c6ae08c5fcad505543`
- **Excerpt from the raw response:** `{"f:clf_cats_class": 11, "f:clf_cats_score": 0.7855969, "f:clf_earlySNIa_score": -1.0, "f:clf_elephant_kstest_science": null, "f:clf_elephant_kstest_template": null, "f:clf_snnSnVsOthers_score": 0.76589745, "f:fink_broker_version": "5.0rc0", "f:fink_science_version": "9.7.0", "f:lsst_schema_version": "lsst.v11_2", "f:xm_gaiadr3_DR3Name": "Fail", "f:xm_gaiadr3_Plx": null, "f:xm_gaiadr3_VarFlag": "0", "f:xm_gaiadr3_e_Plx": null, "f:xm_gcvs_type": null, "f:xm_legacydr8_e_zphot": null, "f:xm_legacydr8_fqual": null, "f:xm_legacydr8_pstar": null, "f:xm_legacydr8_zphot": null, "f:xm_mangrove_2MASS_name": null, "f:xm_mangrove_HyperLEDA_name": null, "f:xm_mangrove_ang_dist": null, "f:xm_mangrove_lum_dist": null, "f:xm_milliquas_redshift": null, "f:xm_milliquas_type": null, "f:xm_simbad_otype": "Fail", "f:xm_spicy_class": null, "f:xm_tns_fullname": null, "f:xm_tns_redshift": null, "f:xm_tns_type": null, "f:xm_vsx_Type": null, "f:xm_x3hsp_type": null, "f:xm_x4lac_type": null, "r:apFlux": 11926.153, "r:apFluxErr": 9327.586, "r:apFlux_flag": false, "r:apFlux_flag_apertureTruncated": false, "r:band": "i", "r:bboxSize": 15, "r:centroid_flag": false, "r:dec": 1.2995094105, "r:decErr": 1.73598e-05, "r:detector": 8, "r:diaObjectId": 171369954607628332, "r:diaSourceId": 171369954921152518, "r:dipoleAngle": null, "r:dipoleChi2": null, "r:dipoleFitAttempted": false, "r:dipoleFluxDiff": null, "r:dipoleFluxDiffErr": null, "r:dipoleLength": null, "r:dipoleMeanFlux": null, "r:dipoleMeanFluxErr": nul…`
- **Interpretation (why this is evidence):** This is the alert packet itself: a Rubin/LSST difference-imaging detection of one diaSource. Its position (ra, dec), epoch (midpointMjdTai, MJD TAI), band, PSF flux and SNR define the cone centre and the metadata of the dossier; the f:-prefixed keys are values added by the Fink broker (classifier scores and its own cross-match annotations), recorded as metadata rather than as facts about the source's nature.
- **Caveats:** Broker classifier scores are probabilistic and may be -1.0 when a classifier did not run; the alert is a single-epoch difference-image detection whose reality and nature need independent vetting. Alert content is a snapshot at emission time and can be revised by the broker later.
- **Links:** <https://api.lsst.fink-portal.org/api/v1/tags?tag=extragalactic_new_candidate&n=1&output-format=json> · <https://lsst.fink-portal.org/>

### EV-ALERT-0003 — Alert time normalisation: midpointMjdTai 61395.359215336 (MJD TAI) = JD 2461395.859215336 (TAI) = JD 2461395.858787095 (UTC) = 2026-12-21 08:36:39.205 UTC = JD 2461395.859587831 (TDB) = 2026-12-21 08:37:48.389 TDB; TAI - UTC = 37.000 s, TT - UTC = 69.184014 s, TDB - UTC = 69.183612 s.

- **Source:** Astropy (time scales, units, FITS, tables) — Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. 2022, ApJ 935, 167
- **DOI:** [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- **Citations for this data/source:** [Astropy Collaboration 2022](https://doi.org/10.3847/1538-4357/ac7c74)
- **Landing page:** <https://www.astropy.org/>
- **Query parameters:** `{"mjd_tai": 61395.3592153359, "conversion": "JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = tai_to_utc_jd(JD TAI); JD(TDB) = utc_to_tdb_jd(JD UTC)  [astroscout_core.time_audit / astropy.time]"}`
- **Retrieved (UTC):** 2026-12-21T19:08:31Z
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0003_time_normalisation.json` · 663 bytes · `unknown`
- **SHA-256:** `1441095f5ee0b45f3ab6b60452641ec44a86116d69ed97d906ba38929ed26c40`
- **Excerpt from the raw response:** `{"input_scale": "MJD(TAI)", "mjd_tai": 61395.3592153359, "tai_jd": 2461395.859215336, "utc_jd": 2461395.858787095, "tdb_jd": 2461395.8595878314, "utc_mjd": 61395.358787095174, "tdb_mjd": 61395.35958783142, "utc_iso": "2026-12-21 08:36:39.205", "tdb_iso": "2026-12-21 08:37:48.389", "tai_minus_utc_s": 37.0, "tt_minus_utc_s": 69.184014, "tdb_minus_utc_s": 69.183612, "tdb_minus_tt_ms": -0.402331, "utc_minus_tai_s": -37.0, "mjd_tai_minus_mjd_utc": 0.00042824074625968933, "conversion": "JD(TAI) = MJD(TAI) + 2400000.5; JD(UTC) = tai_to_utc_jd(JD TAI); JD(TDB) = utc_to_tdb_jd(JD UTC)  [astroscout_core.time_audit / astropy.time]"}`
- **Interpretation (why this is evidence):** Rubin/Fink alert times are MJD on the TAI scale, which has no leap seconds; most other archives use UTC or TDB. Converting explicitly gives the alert epoch in each scale and records the offsets at this epoch, so the alert can be compared with UTC-tagged observations (MAST, MPC, Legacy Survey mjd_min/mjd_max) and TDB ephemerides (JPL Horizons, BJD) without a silent 37 s error.
- **Caveats:** Conversions use astropy.time via astroscout_core.time_audit with built-in leap-second and TDB models; the TDB-TT term is periodic (about 1.7 ms amplitude) and is evaluated at this epoch. Future leap seconds would change TAI-UTC for later epochs.
- **Links:** <https://docs.astropy.org/en/stable/time/>

### EV-ALERT-0004 — Gaia DR3 returns 2 source(s) within 15 arcsec of RA 137.314525, Dec +1.299509 (ICRS); nearest source_id 3843602001678679936 at 0.157 arcsec (G = 18.2 mag, RUWE = 0.9807, parallax = 1.088 +/- 0.1566 mas, pmRA = -2.637, pmDec = 7.99 mas/yr, BP-RP = 2).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29>
- **Query parameters:** `{"ADQL": "SELECT TOP 10 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))"}`
- **Retrieved (UTC):** 2026-12-21T19:08:33Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0004_gaia_dr3_cone.json` · 2,306 bytes · `unknown`
- **SHA-256:** `051e504b5616d126cad714e0302da4b8d032e7e3f1f4809e0913a8452c9f0c12`
- **Excerpt from the raw response:** `[{"source_id": 3843602001678679936, "ra": 137.3145070573506, "dec": 1.2994699279378186, "parallax": 1.0884995189668178, "parallax_error": 0.15655078, "pmra": -2.6366282866285866, "pmdec": 7.990183682220886, "ruwe": 0.9806689, "phot_g_mean_mag": 18.200684, "bp_rp": 1.9997978}, {"source_id": 3843601967318940288, "ra": 137.31198485219508, "dec": 1.2975770926301897, "parallax": -0.7994510702452339, "parallax_error": 1.1026701, "pmra": 3.1371994164712538, "pmdec": -3.3443326415976937, "ruwe": 1.0765146, "phot_g_mean_mag": 20.53665, "bp_rp": 1.2536812}]`
- **Interpretation (why this is evidence):** Gaia DR3 supplies milliarcsecond-level optical astrometry and quality indicators (RUWE, parallax, proper motion) for the nearest star(s). For an alert, the nearest Gaia source is the first candidate optical counterpart/host; RUWE > 1.4 would flag a poor single-star astrometric fit worth follow-up. An empty result is an honest non-detection (the counterpart may be fainter than the Gaia limit or the alert offset from its host).
- **Caveats:** Gaia positions are at epoch J2016.0 and are not propagated inside the query (propagation to the alert epoch is a separate diagnostic). The query is capped at TOP 10 rows without ORDER BY distance, so in crowded fields the count is a lower limit and 'nearest' is the nearest among the returned rows.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+10+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmdec%2C+ruwe%2C+phot_g_mean_mag%2C+bp_rp+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29> · <https://gea.esac.esa.int/archive/>

### EV-ALERT-0005 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 6 source(s) in the box around RA 137.314525, Dec +1.299509 (ICRS); nearest within 15 arcsec is ls_id 10995470819133901 at 0.16 arcsec (type PSF, r = 18.24 mag, g = 19.67, i = 17.44, z = 17.1, brick 1373p012, coadd MJD 58146.2-58923.2 UTC).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+137.310358+and+137.318693%29%29+and+dec+between+1.295343+and+1.303676>
- **Query parameters:** `{"ADQL": "select top 200 brickid,brickname,objid,ls_id,ra,dec,type,mag_g,mag_r,mag_i,mag_z,flux_r,mjd_min,mjd_max from ls_dr10.tractor where ((ra between 137.310358 and 137.318693)) and dec between 1.295343 and 1.303676"}`
- **Retrieved (UTC):** 2026-12-21T19:08:39Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0005_ls_dr10_tractor.xml` · 4,549 bytes · `unknown`
- **SHA-256:** `2490be8ed44578196ce0c0189c6f3756220cda61e597243a0b441167dbda7fe3`
- **Excerpt from the raw response:** `[{"brickid": 338117, "brickname": "1373p012", "objid": 2406, "ls_id": 10995470819133798, "ra": 137.3105182655057, "dec": 1.295478599249579, "type": "EXP", "mag_g": 22.488290786743164, "mag_r": 21.539531707763672, "mag_i": 21.043724060058594, "mag_z": 20.78668785095215, "flux_r": 2.422074794769287, "mjd_min": 58146.23270997074, "mjd_max": 59310.05847307074}, {"brickid": 338117, "brickname": "1373p012", "objid": 2408, "ls_id": 10995470819133800, "ra": 137.3105867552559, "dec": 1.296454395175536, "type": "PSF", "mag_g": 21.788604736328125, "mag_r": 20.272523880004883, "mag_i": 19.490127563476562, "mag_z": 19.14702033996582, "flux_r": 7.7801971435546875, "mjd_min": 58146.23270997074, "mjd_max": 59310.05847307074}, {"brickid": 338117, "brickname": "1373p012", "objid": 2453, "ls_id": 10995470819133845, "ra": 137.3119848521951, "dec": 1.29757709263019, "type": "PSF", "mag_g": 22.00598907470703, "mag_r": 20.623647689819336, "mag_i": 19.752668380737305, "mag_z": 19.37486457824707, "flux_r": 5.630421161651611, "mjd_min": 58146.23270997074, "mjd_max": 58923.18781646074}]`
- **Interpretation (why this is evidence):** The Legacy Survey DR10 Tractor catalogue gives deep griz optical sources near the alert position. The nearest Tractor source is a candidate quiescent counterpart/host in archival imaging (its type and magnitudes describe the static light); the coadds predate a 2026 Rubin alert and are not detections of the alert source.
- **Caveats:** Data Lab TAP is slow and can return transient JDBC pool errors (the helper retries); the box is capped at TOP 200 rows; Tractor photometry is forward-modelled and faint sources near the detection limit are uncertain; DR10 has no Galactic-plane coverage.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+200+brickid%2Cbrickname%2Cobjid%2Cls_id%2Cra%2Cdec%2Ctype%2Cmag_g%2Cmag_r%2Cmag_i%2Cmag_z%2Cflux_r%2Cmjd_min%2Cmjd_max+from+ls_dr10.tractor+where+%28%28ra+between+137.310358+and+137.318693%29%29+and+dec+between+1.295343+and+1.303676> · <https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10>

### EV-ALERT-0006 — NASA Exoplanet Archive pscomppars returns no confirmed-planet row within 15 arcsec of RA 137.314525, Dec +1.299509 (ICRS) (HTTP 200, empty table).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,sy_vmag,discoverymethod from pscomppars where 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 137.3145255, 1.2995094, 0.0041667))"}`
- **Retrieved (UTC):** 2026-12-21T19:08:41Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0006_nea_pscomppars.json` · 4 bytes · `unknown`
- **SHA-256:** `3fbbd4c6d76130399b0c79cdf41758669224a91e05b7b216953f0c9728750865`
- **Excerpt from the raw response:** `[]`
- **Interpretation (why this is evidence):** pscomppars holds one composite row per confirmed planet with host-star coordinates and literature-composite parameters. A positional match identifies a known planetary system and supplies planet parameters; it is a cross-reference, not a new detection. An empty result is an honest non-detection (confirmed planets only).
- **Caveats:** pscomppars stores host-star coordinates, not planet positions; parameters are literature composites that change over time. An empty result means no confirmed planet in this cone, not that the star has no planets.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Csy_vmag%2Cdiscoverymethod+from+pscomppars+where+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+137.3145255%2C+1.2995094%2C+0.0041667%29%29&format=json> · <https://exoplanetarchive.ipac.caltech.edu/>

### EV-ALERT-0007 — MAST CAOM (Mast.Caom.Cone, radius 15 arcsec) returns 72 observation(s) whose footprint overlaps RA 137.314525, Dec +1.299509 (ICRS); collections: SWIFT 47, GALEX 6, HLSP 6, PS1 5, TESS 5, SDSS 3. Nearest field centre: sdss_image_000308-6-0207 (SDSS, SDSS Camera) with s_ra/s_dec 76.3825 arcsec from the cone centre.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 137.3145254741, "dec": 1.2995094105, "radius": 0.004166666666666667}}`
- **Retrieved (UTC):** 2026-12-21T19:08:47Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/alert_dossier/20261221T190830Z/evidence_raw/EV-ALERT-0007_mast_caom_cone.json` · 88,318 bytes · `unknown`
- **SHA-256:** `5b3a88f3861f2f47d22142467f64dcd2fe44759b55767c6045dcadf91f6c1c11`
- **Excerpt from the raw response:** `{"n_observations": 72, "by_collection": [["SWIFT", 47], ["GALEX", 6], ["HLSP", 6], ["PS1", 5], ["TESS", 5], ["SDSS", 3]], "examples": [{"obs_id": "sdss_image_000308-6-0207", "obs_collection": "SDSS", "target_name": "000308-6-0207", "instrument_name": "SDSS Camera", "proposal_id": "N/A", "t_exptime": 53.907456, "dataproduct_type": "image", "t_min": 51140.50120601852, "t_max": 51140.505147077034, "s_ra": 137.310074218, "s_dec": 1.32025484925, "separation_arcsec": 76.383}, {"obs_id": "00036200007", "obs_collection": "SWIFT", "target_name": "MOJB0906+015", "instrument_name": "UVOT", "proposal_id": null, "t_exptime": 203.257035706923, "dataproduct_type": "cube", "t_min": 55265.5128819, "t_max": 55265.5152662, "s_ra": 137.285478364214, "s_dec": 1.34310491147967, "separation_arcsec": 188.575}, {"obs_id": "00091939006", "obs_collection": "SWIFT", "target_name": "SDSS090910.09+012135", "instrument_name": "UVOT", "proposal_id": null, "t_exptime": 163.9260451921458, "dataproduct_type": "cube", "t_min": 56931.056794, "t_max": 56931.8010069, "s_ra": 137.29890057485102, "s_dec": 1.35163832688313, "separation_arcsec": 195.909}]}`
- **Interpretation (why this is evidence):** The MAST CAOM cone query lists every archival observation whose sky footprint overlaps this position, grouped by mission (TESS, Kepler, JWST, HST, SWIFT, GALEX, ...). It tells an astronomer which facilities have data on this field or target; it is a data-availability summary, not a detection of the alert source.
- **Caveats:** Wide-field observations (e.g. TESS full-frame images, PS1 skycells) overlap the cone without being targeted at the position; counts are observation-level rows, not unique targets, and no products are downloaded here.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>
