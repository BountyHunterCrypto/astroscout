# Cross-facility exoplanet-host dossier catalog and negative-evidence registry

**Project:** `host_catalog` · **Run:** `runs/host_catalog/20261221T195353Z` · **Generated (UTC):** 2026-12-21T19:57:12Z

**Companion files:** [run log](log.md) · [full evidence register](evidence.md) · [machine-readable results](results.json)

## Summary

This run builds a cross-facility dossier catalog for **10 bright confirmed transiting exoplanet hosts** (V = 5.65-7.29; NASA Exoplanet Archive pscomppars, deterministic selection) and records every empty cross-match in a negative-evidence registry. **10/10** hosts have a Gaia DR3 counterpart within 3 arcsec (max separation 0.547 arcsec); **0** exceed RUWE 1.4 (RUWE range 0.814-1.070); **0** have a Gaia DR3 NSS two-body solution; **10/10** have a Hipparcos-2 entry within 30 arcsec; **8/10** have a Legacy Survey DR10 Tractor counterpart within 15 arcsec (8 saturated, so the blend fractions are unreliable); and MAST CAOM lists observations for **10/10** hosts. The run records **12 negative-evidence items** (Gaia DR3 non-single-star (nss_two_body_orbit): 10, Legacy Survey DR10 Tractor (ls_dr10.tractor): 2) and **44 evidence items**, each with the exact query URL, raw response and SHA-256. Verdict: `host_catalog_built_with_negative_evidence`.

## Findings at a glance

| Host | Planet | V | Gaia DR3 source_id | Gaia sep (arcsec) | RUWE | Excess noise (mas / sigma) | NSS | HIP (sep arcsec) | LS DR10 ls_id (sep arcsec) | LS r mag | LS blend frac / dil. corr (ppm) | MAST obs (top collections) | Neg. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | pi Men c | 5.65 | 4623036865373793408 | 0.547 | 0.814 | 0.290 / 77.1 | none | HIP 26394 (26.55") | 10995121117993653 (0.55") | 5.46 | 0.00001 / 0.00 (sat.) | 64 (HST 36, HLSP 28) | 1 |
| HR 858 | HR 858 b | 6.38 | 5064574724769475968 | 0.081 | 0.889 | 0.224 / 90.8 | none | HIP 13363 (3.95") | 10995285792654038 (0.08") | 11.07 | 0.48060 / 197.74 (sat.) | 7973 (SPITZER_SHA 7923, HLSP 28, TESS 16, HST 6) | 1 |
| HD 50554 | HD 50554 d | 6.86 | 3380479015342121600 | 0.051 | 1.002 | 0.131 / 13.3 | none | HIP 33212 (2.50") | empty | n/a | — | 2752 (SPITZER_SHA 2719, HLSP 16, TESS 9, HST 6, K2 2) | 2 |
| HD 73344 | HD 73344 b | 6.89 | 666427539629086976 | 0.078 | 0.976 | 0.123 / 17.9 | none | HIP 42403 (3.78") | 10995602784521210 (0.08") | 8.29 | 0.00001 / 0.00 (sat.) | 3636 (SPITZER_SHA 3600, HLSP 17, TESS 10, HST 6, K2 3) | 1 |
| HD 25463 | HD 25463 b | 6.91 | 3301771025223950336 | 0.094 | 1.027 | 0.137 / 20.9 | none | HIP 18893 (4.57") | 10995518621616691 (0.09") | 8.29 | 0.00193 / 0.58 (sat.) | 37 (HLSP 24, TESS 13) | 1 |
| HD 63433 | HD 63433 c | 6.92 | 875071278432954240 | 0.007 | 0.991 | 0.131 / 22.6 | none | HIP 38228 (0.37") | 10995621857069264 (0.01") | 7.91 | 0.00192 / 1.54 (sat.) | 314 (SPITZER_SHA 207, HST 71, HLSP 19, TESS 15, GALEX 2) | 1 |
| TOI-4307 | TOI-4307 b | 7.17 | 4648266774581927296 | 0.163 | 0.939 | 0.119 / 13.8 | none | HIP 25351 (7.91") | 10995127065537601 (0.16") | 9.83 | 0.01328 / 1.46 (sat.) | 229 (HLSP 153, TESS 71, HST 5) | 1 |
| TOI-2128 | TOI-2128 b | 7.22 | 1334288219648212352 | 0.084 | 1.070 | 0.140 / 23.5 | none | HIP 83827 (4.06") | 10995647342710731 (0.08") | 8.87 | 0.01805 / 6.84 (sat.) | 37 (HLSP 26, TESS 9, HST 2) | 1 |
| TOI-480 | TOI-480 b | 7.28 | 2992025233741516928 | 0.050 | 0.986 | 0.115 / 13.2 | none | HIP 27849 (2.42") | 10995366152376685 (0.05") | n/a | undefined | 33 (TESS 14, HLSP 13, HST 6) | 1 |
| TOI-5807 | TOI-5807 b | 7.29 | 2069743094972936832 | 0.040 | 0.962 | 0.132 / 17.2 | none | HIP 101511 (1.91") | empty | n/a | — | 34 (HLSP 25, TESS 9) | 2 |

## Sample selection (NASA Exoplanet Archive pscomppars)

| Host | Representative planet | V (mag) | RA, Dec (deg, ICRS) | P (d) | Depth (ppm) | Duration (h) | Rp (R_earth) | R* (R_sun) | Teff (K) | Transiting planets in query | Method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | pi Men c | 5.650 | 84.299280, -80.464604 | 6.26782 | 267.6 | 2.969 | 2.11 | 1.190 | 5998 | pi Men c | Transit |
| HR 858 | HR 858 b | 6.380 | 42.984978, -30.814061 | 3.58529 | 213.7 | 2.705 | 2.00 | 1.258 | 6354 | HR 858 b, HR 858 c, HR 858 d | Transit |
| HD 50554 | HD 50554 d | 6.856 | 103.678273, +24.245141 | 28.06940 | 154.3 | 6.210 | 1.41 | 1.146 | 5968 | HD 50554 c, HD 50554 d | Transit |
| HD 73344 | HD 73344 b | 6.894 | 129.689446, +23.685265 | 15.61100 | 520.5 | 3.304 | 2.88 | 1.220 | 6253 | HD 73344 b | Transit |
| HD 25463 | HD 25463 b | 6.911 | 60.748336, +9.207768 | 7.04914 | 300.5 | 3.349 | 2.55 | 1.418 | 6353 | HD 25463 b, HD 25463 c | Transit |
| HD 63433 | HD 63433 c | 6.920 | 117.479370, +27.363134 | 20.54383 | 799.4 | 4.068 | 2.69 | 0.934 | 5553 | HD 63433 b, HD 63433 c | Transit |
| TOI-4307 | TOI-4307 b | 7.170 | 81.327498, -75.693734 | 32.69684 | 108.5 | 4.428 | 1.39 | 1.098 | 6079 | TOI-4307 b | Transit |
| TOI-2128 | TOI-2128 b | 7.221 | 256.981800, +32.105303 | 16.34136 | 372.1 | 4.698 | 2.09 | 1.117 | 5968 | TOI-2128 b | Transit |
| TOI-480 | TOI-480 b | 7.280 | 88.378462, -16.265397 | 6.86620 | 334.0 | 3.571 | 2.85 | 1.488 | 6174 | TOI-480 b | Transit |
| TOI-5807 | TOI-5807 b | 7.289 | 308.567224, +43.360690 | 14.24184 | 225.0 | 4.046 | 2.78 | 1.647 | 6816 | TOI-5807 b | Transit |

Evidence: [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) (NASA Exoplanet Archive pscomppars, 756 rows). The raw query returns 756 rows for 628 hosts with a non-null transit depth and V < 11.5; keeping `discoverymethod='Transit'` leaves 736 rows for 614 hosts. The four RV-discovered hosts among the ten brightest raw rows (HD 219134, HD 136352, 55 Cnc, HD 158259) are excluded because their non-null `pl_trandep` is not a transit detection; the sample is the ten brightest confirmed transiting hosts.

## Per-host dossiers

### HD 39091 — pi Men c

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | pi Men c; V 5.650; P 6.26782 d; depth 267.6 ppm (0.026759 %); duration 2.969 h; Rp 2.11 R_earth; R* 1.190 R_sun; Teff 5998 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 4623036865373793408; sep 0.547"; G 5.512; plx 54.683 +/- 0.035 mas; pmRA 310.91, pmDec 1049.06 mas/yr; BP-RP 0.761; RUWE 0.814; excess noise 0.290 mas (77.1 sigma); RUWE flag: no | [EV-HOST-0002](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 26394; sep 26.546"; Hpmag 5.785; Plx 54.60 mas; pmRA 312.01, pmDE 1050.38 mas/yr | [EV-HOST-0013](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.2992798+-80.4646041&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995121117993653 (PSF); sep 0.547"; r = 5.461; 4 source(s) within 15" (3 neighbours); blend fraction 0.00001; dilution factor 1.00001; depth correction 0.00 ppm (corrected depth 267.6 ppm); fracmasked_r 1.0011; rchisq_r 1.2; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0023](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+84.293280+and+84.305280%29+and+dec+between+-80.470604+and+-80.458604) |
| MAST CAOM (10.8") | ok | 64 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); HST 36, HLSP 28 | [EV-HOST-0034](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=26394) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=84.2992798&dec=-80.4646041&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0001.

### HR 858 — HR 858 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | HR 858 b; V 6.380; P 3.58529 d; depth 213.7 ppm (0.021370 %); duration 2.705 h; Rp 2.00 R_earth; R* 1.258 R_sun; Teff 6354 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 5064574724769475968; sep 0.081"; G 6.265; plx 31.542 +/- 0.035 mas; pmRA 123.44, pmDec 106.00 mas/yr; BP-RP 0.654; RUWE 0.889; excess noise 0.224 mas (90.8 sigma); RUWE flag: no | [EV-HOST-0003](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+42.9849779%2C+-30.8140609%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 13363; sep 3.945"; Hpmag 6.494; Plx 30.73 mas; pmRA 124.42, pmDE 105.51 mas/yr | [EV-HOST-0014](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=42.9849779+-30.8140609&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995285792654038 (PSF); sep 0.081"; r = 11.072; 10 source(s) within 15" (9 neighbours); blend fraction 0.48060; dilution factor 1.92529; depth correction 197.74 ppm (corrected depth 411.4 ppm); fracmasked_r 1.0053; rchisq_r 44.0; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0024](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+42.978978+and+42.990978%29+and+dec+between+-30.820061+and+-30.808061) |
| MAST CAOM (10.8") | ok | 7973 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); SPITZER_SHA 7923, HLSP 28, TESS 16, HST 6 | [EV-HOST-0035](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/HR%20858%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=13363) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=42.9849779&dec=-30.8140609&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0002.

### HD 50554 — HD 50554 d

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | HD 50554 d; V 6.856; P 28.06940 d; depth 154.3 ppm (0.015430 %); duration 6.210 h; Rp 1.41 R_earth; R* 1.146 R_sun; Teff 5968 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 3380479015342121600; sep 0.051"; G 6.715; plx 32.185 +/- 0.024 mas; pmRA -35.84, pmDec -96.67 mas/yr; BP-RP 0.729; RUWE 1.002; excess noise 0.131 mas (13.3 sigma); RUWE flag: no | [EV-HOST-0004](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+103.678273%2C+24.2451409%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 33212; sep 2.503"; Hpmag 6.971; Plx 33.43 mas; pmRA -37.58, pmDE -95.54 mas/yr | [EV-HOST-0015](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=103.678273+24.2451409&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | empty | no Tractor source within 15 arcsec (box rows: 0; negative evidence recorded) | [EV-HOST-0025](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+103.672273+and+103.684273%29+and+dec+between+24.239141+and+24.251141) |
| MAST CAOM (10.8") | ok | 2752 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); SPITZER_SHA 2719, HLSP 16, TESS 9, HST 6, K2 2 | [EV-HOST-0036](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2050554%20d) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=33212) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=103.6782730&dec=24.2451409&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0003, NEG-HOST-0011.

### HD 73344 — HD 73344 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | HD 73344 b; V 6.894; P 15.61100 d; depth 520.5 ppm (0.052049 %); duration 3.304 h; Rp 2.88 R_earth; R* 1.220 R_sun; Teff 6253 K; K2 | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 666427539629086976; sep 0.078"; G 6.763; plx 28.376 +/- 0.021 mas; pmRA -47.50, pmDec -148.50 mas/yr; BP-RP 0.708; RUWE 0.976; excess noise 0.123 mas (17.9 sigma); RUWE flag: no | [EV-HOST-0005](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+129.6894456%2C+23.6852651%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 42403; sep 3.782"; Hpmag 7.010; Plx 28.90 mas; pmRA -46.32, pmDE -148.74 mas/yr | [EV-HOST-0016](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=129.6894456+23.6852651&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995602784521210 (PSF); sep 0.078"; r = 8.295; 2 source(s) within 15" (1 neighbours); blend fraction 0.00001; dilution factor 1.00001; depth correction 0.00 ppm (corrected depth 520.5 ppm); fracmasked_r 0.9987; rchisq_r 60.7; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0026](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+129.683446+and+129.695446%29+and+dec+between+23.679265+and+23.691265) |
| MAST CAOM (10.8") | ok | 3636 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); SPITZER_SHA 3600, HLSP 17, TESS 10, HST 6, K2 3 | [EV-HOST-0037](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2073344%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=42403) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=129.6894456&dec=23.6852651&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0004.

### HD 25463 — HD 25463 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | HD 25463 b; V 6.911; P 7.04914 d; depth 300.5 ppm (0.030052 %); duration 3.349 h; Rp 2.55 R_earth; R* 1.418 R_sun; Teff 6353 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 3301771025223950336; sep 0.094"; G 6.792; plx 22.131 +/- 0.025 mas; pmRA 89.84, pmDec -165.82 mas/yr; BP-RP 0.631; RUWE 1.027; excess noise 0.137 mas (20.9 sigma); RUWE flag: no | [EV-HOST-0006](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+60.7483361%2C+9.2077676%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 18893; sep 4.573"; Hpmag 7.012; Plx 22.03 mas; pmRA 91.58, pmDE -165.60 mas/yr | [EV-HOST-0017](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=60.7483361+9.2077676&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995518621616691 (PSF); sep 0.094"; r = 8.289; 10 source(s) within 15" (9 neighbours); blend fraction 0.00193; dilution factor 1.00194; depth correction 0.58 ppm (corrected depth 301.1 ppm); fracmasked_r 0.9978; rchisq_r 16.8; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0027](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+60.742336+and+60.754336%29+and+dec+between+9.201768+and+9.213768) |
| MAST CAOM (10.8") | ok | 37 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); HLSP 24, TESS 13 | [EV-HOST-0038](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2025463%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=18893) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=60.7483361&dec=9.2077676&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0005.

### HD 63433 — HD 63433 c

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | HD 63433 c; V 6.920; P 20.54383 d; depth 799.4 ppm (0.079938 %); duration 4.068 h; Rp 2.69 R_earth; R* 0.934 R_sun; Teff 5553 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 875071278432954240; sep 0.007"; G 6.737; plx 44.685 +/- 0.023 mas; pmRA -10.22, pmDec -11.24 mas/yr; BP-RP 0.854; RUWE 0.991; excess noise 0.131 mas (22.6 sigma); RUWE flag: no | [EV-HOST-0007](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+117.4793699%2C+27.3631342%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 38228; sep 0.367"; Hpmag 7.043; Plx 45.45 mas; pmRA -8.31, pmDE -10.48 mas/yr | [EV-HOST-0018](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=117.4793699+27.3631342&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995621857069264 (PSF); sep 0.007"; r = 7.908; 10 source(s) within 15" (9 neighbours); blend fraction 0.00192; dilution factor 1.00192; depth correction 1.54 ppm (corrected depth 800.9 ppm); fracmasked_r 0.9981; rchisq_r 31.3; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0028](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+117.473370+and+117.485370%29+and+dec+between+27.357134+and+27.369134) |
| MAST CAOM (10.8") | ok | 314 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); SPITZER_SHA 207, HST 71, HLSP 19, TESS 15, GALEX 2 | [EV-HOST-0039](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2063433%20c) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=38228) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=117.4793699&dec=27.3631342&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0006.

### TOI-4307 — TOI-4307 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | TOI-4307 b; V 7.170; P 32.69684 d; depth 108.5 ppm (0.010852 %); duration 4.428 h; Rp 1.39 R_earth; R* 1.098 R_sun; Teff 6079 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 4648266774581927296; sep 0.163"; G 7.035; plx 27.685 +/- 0.013 mas; pmRA -103.76, pmDec -309.26 mas/yr; BP-RP 0.711; RUWE 0.939; excess noise 0.119 mas (13.8 sigma); RUWE flag: no | [EV-HOST-0008](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+81.3274982%2C+-75.6937336%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 25351; sep 7.911"; Hpmag 7.285; Plx 27.88 mas; pmRA -103.61, pmDE -309.98 mas/yr | [EV-HOST-0019](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=81.3274982+-75.6937336&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995127065537601 (PSF); sep 0.163"; r = 9.826; 6 source(s) within 15" (5 neighbours); blend fraction 0.01328; dilution factor 1.01346; depth correction 1.46 ppm (corrected depth 110.0 ppm); fracmasked_r 1.0055; rchisq_r 18.9; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0029](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+81.321498+and+81.333498%29+and+dec+between+-75.699734+and+-75.687734) |
| MAST CAOM (10.8") | ok | 229 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); HLSP 153, TESS 71, HST 5 | [EV-HOST-0040](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-4307%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=25351) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=81.3274982&dec=-75.6937336&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0007.

### TOI-2128 — TOI-2128 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | TOI-2128 b; V 7.221; P 16.34136 d; depth 372.1 ppm (0.037210 %); duration 4.698 h; Rp 2.09 R_earth; R* 1.117 R_sun; Teff 5968 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 1334288219648212352; sep 0.084"; G 7.081; plx 27.269 +/- 0.015 mas; pmRA -161.88, pmDec -42.11 mas/yr; BP-RP 0.723; RUWE 1.070; excess noise 0.140 mas (23.5 sigma); RUWE flag: no | [EV-HOST-0009](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+256.9817998%2C+32.1053027%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 83827; sep 4.056"; Hpmag 7.333; Plx 27.36 mas; pmRA -161.87, pmDE -41.46 mas/yr | [EV-HOST-0020](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=256.9817998+32.1053027&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995647342710731 (PSF); sep 0.084"; r = 8.870; 2 source(s) within 15" (1 neighbours); blend fraction 0.01805; dilution factor 1.01838; depth correction 6.84 ppm (corrected depth 378.9 ppm); fracmasked_r 0.9987; rchisq_r 39.0; psfdepth_r 0.0; saturated: YES; blend reliable: NO | [EV-HOST-0030](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+256.975800+and+256.987800%29+and+dec+between+32.099303+and+32.111303) |
| MAST CAOM (10.8") | ok | 37 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); HLSP 26, TESS 9, HST 2 | [EV-HOST-0041](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-2128%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=83827) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=256.9817998&dec=32.1053027&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0008.

### TOI-480 — TOI-480 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | TOI-480 b; V 7.280; P 6.86620 d; depth 334.0 ppm (0.033401 %); duration 3.571 h; Rp 2.85 R_earth; R* 1.488 R_sun; Teff 6174 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 2992025233741516928; sep 0.050"; G 7.159; plx 18.423 +/- 0.019 mas; pmRA -43.18, pmDec -89.89 mas/yr; BP-RP 0.680; RUWE 0.986; excess noise 0.115 mas (13.2 sigma); RUWE flag: no | [EV-HOST-0010](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+88.3784618%2C+-16.2653974%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 27849; sep 2.417"; Hpmag 7.396; Plx 17.84 mas; pmRA -43.12, pmDE -88.96 mas/yr | [EV-HOST-0021](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=88.3784618+-16.2653974&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | ok | ls_id 10995366152376685 (PSF); sep 0.050"; r = n/a; 14 source(s) within 15"; blend fraction undefined (counterpart flux_r <= 0; fracmasked_r 0.0000, psfdepth_r 0.0) | [EV-HOST-0031](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+88.372462+and+88.384462%29+and+dec+between+-16.271397+and+-16.259397) |
| MAST CAOM (10.8") | ok | 33 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); TESS 14, HLSP 13, HST 6 | [EV-HOST-0042](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-480%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=27849) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=88.3784618&dec=-16.2653974&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0009.

### TOI-5807 — TOI-5807 b

| Facility / catalogue | Status | Key values | Evidence / negative record |
| --- | --- | --- | --- |
| NASA Exoplanet Archive (pscomppars) | ok | TOI-5807 b; V 7.289; P 14.24184 d; depth 225.0 ppm (0.022500 %); duration 4.046 h; Rp 2.78 R_earth; R* 1.647 R_sun; Teff 6816 K; Transiting Exoplanet Survey Satellite (TESS) | [EV-HOST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json) |
| Gaia DR3 (gaiadr3.gaia_source, 3") | ok | source_id 2069743094972936832; sep 0.040"; G 7.184; plx 13.687 +/- 0.015 mas; pmRA 14.88, pmDec -77.33 mas/yr; BP-RP 0.538; RUWE 0.962; excess noise 0.132 mas (17.2 sigma); RUWE flag: no | [EV-HOST-0011](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+308.5672242%2C+43.3606897%2C+0.001%29%29) |
| Gaia DR3 NSS (gaiadr3.nss_two_body_orbit) | empty | no two-body solution in nss_two_body_orbit (negative evidence recorded) | [EV-HOST-0012](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29) |
| Hipparcos-2 (VizieR I/311/hip2, 30") | ok | HIP 101511; sep 1.909"; Hpmag 7.370; Plx 12.98 mas; pmRA 15.67, pmDE -77.30 mas/yr | [EV-HOST-0022](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=308.5672242+43.3606897&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5) |
| Legacy Survey DR10 Tractor (15") | empty | no Tractor source within 15 arcsec (box rows: 0; negative evidence recorded) | [EV-HOST-0032](https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+308.561224+and+308.573224%29+and+dec+between+43.354690+and+43.366690) |
| MAST CAOM (10.8") | ok | 34 observation(s) via Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable); HLSP 25, TESS 9 | [EV-HOST-0043](https://mast.stsci.edu/api/v0/invoke) |
| Fink/LSST alerts (60") | not_queried | skipped in this run (--include-fink off by default) | — |

**Links:** [exoplanet_archive](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-5807%20b) · [gaia_archive](https://gea.esac.esa.int/archive/) · [hip2_vizier](https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=101511) · [legacy_viewer](https://www.legacysurvey.org/viewer?ra=308.5672242&dec=43.3606897&layer=ls-dr10&zoom=15) · [mast_portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html). Negative records: NEG-HOST-0010, NEG-HOST-0012.

## Blend and dilution analysis (Legacy Survey DR10)

| Host | ls_id | Sep (arcsec) | r mag | fracmasked_r | psfdepth_r | N within 15" (neighb.) | Sum flux_r (nMgy) | Host flux_r (nMgy) | Blend fraction r | Dilution factor | Archive depth (ppm) | Dilution corr. (ppm) | Corrected depth (ppm) | Saturated | Blend reliable |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HD 39091 | 10995121117993653 | 0.547 | 5.461 | 1.0011 | 0.0 | 4 (3) | 6542914.3 | 6542857.0 | 0.000009 | 1.000009 | 267.6 | 0.00 | 267.6 | YES | NO |
| HR 858 | 10995285792654038 | 0.081 | 11.072 | 1.0053 | 0.0 | 10 (9) | 71702.9 | 37242.6 | 0.480599 | 1.925295 | 213.7 | 197.74 | 411.4 | YES | NO |
| HD 50554 | — | — | — | — | — | — | — | — | — | — | 154.3 | — | — | — | NO |
| HD 73344 | 10995602784521210 | 0.078 | 8.295 | 0.9987 | 0.0 | 2 (1) | 480955.8 | 480951.3 | 0.000009 | 1.000009 | 520.5 | 0.00 | 520.5 | YES | NO |
| HD 25463 | 10995518621616691 | 0.094 | 8.289 | 0.9978 | 0.0 | 10 (9) | 484408.4 | 483471.7 | 0.001934 | 1.001937 | 300.5 | 0.58 | 301.1 | YES | NO |
| HD 63433 | 10995621857069264 | 0.007 | 7.908 | 0.9981 | 0.0 | 10 (9) | 687984.9 | 686665.6 | 0.001918 | 1.001921 | 799.4 | 1.54 | 800.9 | YES | NO |
| TOI-4307 | 10995127065537601 | 0.163 | 9.826 | 1.0055 | 0.0 | 6 (5) | 118944.4 | 117365.2 | 0.013277 | 1.013455 | 108.5 | 1.46 | 110.0 | YES | NO |
| TOI-2128 | 10995647342710731 | 0.084 | 8.870 | 0.9987 | 0.0 | 2 (1) | 288253.5 | 283051.3 | 0.018047 | 1.018379 | 372.1 | 6.84 | 378.9 | YES | NO |
| TOI-480 | 10995366152376685 | 0.050 | n/a | 0.0000 | 0.0 | 14 (13) | 0.0 | 0.0 | undefined | undefined | 334.0 | undefined | undefined | YES | NO |
| TOI-5807 | — | — | — | — | — | — | — | — | — | — | 225.0 | — | — | — | NO |

**Formulas.** `blend_fraction_r = sum(flux_r of neighbours within 15 arcsec) / sum(all flux_r within 15 arcsec)`, with negative or non-finite `flux_r` clipped to zero (they contribute no light) and the host being the nearest Tractor source inside 15 arcsec. `dilution_factor_r = 1 / (1 - blend_fraction_r)`. The observed transit depth is `d_obs = d_true * (1 - blend_fraction_r)`, so `dilution_correction_ppm = archive_depth_ppm * (dilution_factor_r - 1)` is the depth hidden by the blend and `corrected_depth_ppm = archive_depth_ppm * dilution_factor_r` is the undiluted depth. `archive_depth_ppm = pl_trandep (%) * 1e4`.

**Legacy Survey DR10.** The DESI Legacy Imaging Surveys (BASS, MzLS, DECaLS) have been combined into public Data Releases; DR10 provides griz optical coadds and Tractor source catalogs over about 20,000 deg^2 at ~1 arcsec resolution, with depths of roughly 24-25 mag (AB) in g/r/z and ~23 in i. It is a static imaging survey (not a time-domain alert stream), so asteroids appear as occasional moving sources or streaks in individual exposures rather than as tracked light curves. Cutouts are served as FITS cubes with a TAN WCS; catalogs are hosted by NOIRLab Astro Data Lab. [ref](https://www.legacysurvey.org/dr10/description/) [ref](https://doi.org/10.3847/1538-3881/ab089d)

**The Tractor source catalog.** The Tractor is the forward-modelling photometric pipeline used by the Legacy Survey: every source in a brick is modelled simultaneously (point sources, galaxies, and their blends) and fitted fluxes in g, r, i, z are stored as flux_g, flux_r, flux_i, flux_z (nanomaggies) and mag_g, mag_r, mag_i, mag_z (AB). Because sources are fitted jointly, Tractor photometry handles blending better than simple aperture photometry. Brick tables also provide the RA/Dec, type (PSF/DEV/EXP/REX), and quality flags. [ref](https://www.legacysurvey.org/dr10/description/)

**How to read this table.** 8 of 8 DR10 counterparts in this bright sample are saturated (`fracmasked_r` > 0.5 or `psfdepth_r` = 0), so Tractor's r-band fluxes of the host cores are not reliable photometry: the blend fractions are indicative, not measured corrections. The largest naive blend fraction is HR 858 (0.48060, dilution factor 1.92529, correction 197.74 ppm); inspect its neighbour list in the dossier table and evidence before treating it as a physical blend -- a bright, heavily masked source close to a saturated star can be bleed rather than a companion. TOI-480 has Tractor rows inside 15 arcsec but no positive r-band flux in the aperture, so its blend fraction is undefined rather than zero.

## Negative-evidence registry (this run)

### NEG-HOST-0001 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for HD 39091 (source_id 4623036865373793408)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 84.2992798, Dec -80.4646041 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 4623036865373793408}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0001_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 4623036865373793408, the Gaia counterpart of HD 39091 at 0.547 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0002 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for HR 858 (source_id 5064574724769475968)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 42.9849779, Dec -30.8140609 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 5064574724769475968}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0002_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 5064574724769475968, the Gaia counterpart of HR 858 at 0.081 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0003 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for HD 50554 (source_id 3380479015342121600)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 103.678273, Dec 24.2451409 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 3380479015342121600}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0003_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 3380479015342121600, the Gaia counterpart of HD 50554 at 0.051 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0004 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for HD 73344 (source_id 666427539629086976)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 129.6894456, Dec 23.6852651 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 666427539629086976}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0004_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 666427539629086976, the Gaia counterpart of HD 73344 at 0.078 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0005 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for HD 25463 (source_id 3301771025223950336)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 60.7483361, Dec 9.2077676 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 3301771025223950336}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0005_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 3301771025223950336, the Gaia counterpart of HD 25463 at 0.094 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0006 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for HD 63433 (source_id 875071278432954240)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 117.4793699, Dec 27.3631342 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 875071278432954240}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0006_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 875071278432954240, the Gaia counterpart of HD 63433 at 0.008 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0007 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for TOI-4307 (source_id 4648266774581927296)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 81.3274982, Dec -75.6937336 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 4648266774581927296}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0007_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 4648266774581927296, the Gaia counterpart of TOI-4307 at 0.163 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0008 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for TOI-2128 (source_id 1334288219648212352)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 256.9817998, Dec 32.1053027 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 1334288219648212352}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0008_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 1334288219648212352, the Gaia counterpart of TOI-2128 at 0.084 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0009 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for TOI-480 (source_id 2992025233741516928)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 88.3784618, Dec -16.2653974 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 2992025233741516928}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0009_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 2992025233741516928, the Gaia counterpart of TOI-480 at 0.050 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0010 — Gaia DR3 non-single-star (nss_two_body_orbit): Gaia DR3 NSS two-body/acceleration solution for TOI-5807 (source_id 2069743094972936832)

- **Catalogue / source:** Gaia Archive (ESA/DPAC) (https://gea.esac.esa.int/archive/)
- **Citations:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Search centre:** RA 308.5672242, Dec 43.3606897 (ICRS) · radius 3 arcsec
- **Epoch / date of search:** Gaia DR3 (epoch J2016.0)
- **Results returned:** 0
- **Exact query URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_id": 2069743094972936832}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0010_sync.bin` · 1,101 bytes · SHA-256 `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Completeness note (what this non-detection implies):** No NSS orbital/acceleration solution in Gaia DR3 for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at appropriate periods/separations); absence does not rule out planets.
- **Interpretation:** Gaia DR3 publishes no non-single-star two-body orbital solution for source_id 2069743094972936832, the Gaia counterpart of TOI-5807 at 0.040 arcsec. The host is absent from the NSS table, so no astrometric/spectroscopic orbital companion was characterised by Gaia DR3 for it.
- **Caveats:** NSS table completeness and selection function apply; only sources with an NSS solution appear in the table.
- **Links:** <https://gea.esac.esa.int/archive/> · <https://doi.org/10.1051/0004-6361/202243934>

### NEG-HOST-0011 — Legacy Survey DR10 Tractor (ls_dr10.tractor): Legacy Survey DR10 Tractor counterpart within 15 arcsec of HD 50554

- **Catalogue / source:** NOIRLab Astro Data Lab (https://datalab.noirlab.edu/)
- **Citations:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Search centre:** RA 103.678273, Dec 24.2451409 (ICRS) · radius 15 arcsec
- **Epoch / date of search:** Legacy Survey DR10 coadds (static imaging; mjd_min/mjd_max per source)
- **Results returned:** 0
- **Exact query URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+103.672273+and+103.684273%29+and+dec+between+24.239141+and+24.251141>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 103.672273 and 103.684273) and dec between 24.239141 and 24.251141", "radius_arcsec": 15.0, "box_half_deg": 0.006}`
- **Retrieved (UTC):** 2026-12-21T19:54:01Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0011_sync.bin` · 3,931 bytes · SHA-256 `7a625a79826a1b1ebb62d9aa3fdfbc09c09a57ef7b207e0fa8d44249b2daf152`
- **Completeness note (what this non-detection implies):** No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint (~20,000 deg^2, mostly northern sky) or no source was catalogued there; absence is not evidence about the host's nature.
- **Interpretation:** No Legacy Survey DR10 Tractor source lies within 15 arcsec of HD 50554 (RA 103.67827, Dec +24.24514). This is a footprint/cataloguing non-detection and says nothing about the host's nature.
- **Caveats:** Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated.
- **Links:** <https://www.legacysurvey.org/viewer?ra=103.6782730&dec=24.2451409&layer=ls-dr10&zoom=15>

### NEG-HOST-0012 — Legacy Survey DR10 Tractor (ls_dr10.tractor): Legacy Survey DR10 Tractor counterpart within 15 arcsec of TOI-5807

- **Catalogue / source:** NOIRLab Astro Data Lab (https://datalab.noirlab.edu/)
- **Citations:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Search centre:** RA 308.5672242, Dec 43.3606897 (ICRS) · radius 15 arcsec
- **Epoch / date of search:** Legacy Survey DR10 coadds (static imaging; mjd_min/mjd_max per source)
- **Results returned:** 0
- **Exact query URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+308.561224+and+308.573224%29+and+dec+between+43.354690+and+43.366690>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 308.561224 and 308.573224) and dec between 43.354690 and 43.366690", "radius_arcsec": 15.0, "box_half_deg": 0.006}`
- **Retrieved (UTC):** 2026-12-21T19:54:07Z
- **Raw empty response:** `runs/host_catalog/20261221T195353Z/negatives_raw/NEG-HOST-0012_sync.bin` · 3,931 bytes · SHA-256 `bb8f454769e2e36694d04a843c6d41d199a59eefcf64b0e8604166036580a9f3`
- **Completeness note (what this non-detection implies):** No DR10 Tractor source within 15 arcsec: either the position is outside the Legacy Survey DR10 footprint (~20,000 deg^2, mostly northern sky) or no source was catalogued there; absence is not evidence about the host's nature.
- **Interpretation:** No Legacy Survey DR10 Tractor source lies within 15 arcsec of TOI-5807 (RA 308.56722, Dec +43.36069). This is a footprint/cataloguing non-detection and says nothing about the host's nature.
- **Caveats:** Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated.
- **Links:** <https://www.legacysurvey.org/viewer?ra=308.5672242&dec=43.3606897&layer=ls-dr10&zoom=15>

## Interpretation for astronomers

- **Gaia DR3 positions and astrometric screen.** 10 of 10 hosts are matched to a Gaia DR3 source within 0.547 arcsec (range 0.008-0.547 arcsec; each host has a single Gaia source in the 3.6 arcsec ADQL circle), so the identification is secure. RUWE ranges 0.814-1.070 with 0 host(s) above the 1.4 screening threshold; astrometric excess noise is significant at > 5 sigma for 10 of 10 hosts, which reflects the very small formal errors of bright stars rather than companions. No host in this sample is flagged as an astrometric-binary candidate by RUWE.
- **Gaia DR3 non-single-star solutions.** gaiadr3.nss_two_body_orbit returns 0 row(s) for the 10 matched hosts, so 10 host(s) have no DR3 two-body orbital solution and each is recorded as a negative-evidence item. This is the expected outcome for short-period giant planets, whose reflex motion is far below Gaia's sensitivity; it does not rule out stellar or substellar companions outside the DR3 NSS selection function.
- **Hipparcos-2 baseline available for 10 of 10 hosts.** All hosts are brighter than V = 7.3, inside Hipparcos's completeness range, and HIP entries are found at separations of 0.367-26.546 arcsec from the J2000 archive position. Those offsets are dominated by 24.75 years of proper motion between the Hipparcos epoch J1991.25 and the archive position; they are not astrometric residuals, but they show why proper-motion propagation is required before a Hipparcos-Gaia acceleration analysis.
- **Legacy Survey DR10 and dilution.** 8 of 10 hosts have a DR10 Tractor counterpart within 15 arcsec; HD 50554, TOI-5807 have none (no DR10 source inside 15 arcsec in the ±0.006 deg box) and are recorded as negative-evidence items. Where fluxes are positive, the r-band blend fraction inside 15 arcsec is HD 39091 0.00001, HR 858 0.48060, HD 73344 0.00001, HD 25463 0.00193, HD 63433 0.00192, TOI-4307 0.01328, TOI-2128 0.01805 (dilution corrections 0.00 ppm, 197.74 ppm, 0.00 ppm, 0.58 ppm, 1.54 ppm, 1.46 ppm, 6.84 ppm). 8 of 8 counterparts are saturated in DR10 (fracmasked_r > 0.5 or psfdepth_r = 0), so only 0 blend estimate(s) are flagged reliable: the Tractor fluxes of these bright cores are affected by saturation and bleed. The largest naive blend fraction is HR 858 (0.48060, correction 197.74 ppm), driven by a heavily masked source close to the saturated host that is plausibly bleed rather than a physical blend. TOI-480 has Tractor rows with no positive r-band flux, so no blend fraction can be computed.
- **MAST archival coverage.** MAST CAOM returns observations for 10 of 10 hosts. Mast.Caom.Cone did not return a usable response within a single short attempt, so the Mast.Caom.Filtered fallback was used for every host; the counts refer to observations whose field centre lies inside a ±0.003 deg box around the host. Across the sample: SPITZER_SHA 14449, HLSP 349, TESS 166, HST 138, K2 5, GALEX 2. TESS is absent for HD 39091; large HLSP and Spitzer Heritage Archive row sets dominate some hosts' counts and are not targeted observations.
- **Negative-evidence registry.** 12 non-detection(s) are recorded: Gaia DR3 non-single-star (nss_two_body_orbit) (10), Legacy Survey DR10 Tractor (ls_dr10.tractor) (2). 0 host(s) have no negative record. Each record carries the exact query URL, search centre, radius, epoch, raw empty response (or shared query response) with SHA-256, and a completeness note.

**What the catalog is and is not.** It is a reproducible, evidence-linked snapshot of what five archives say about 10 bright transiting-planet hosts. It is not a companion census: every non-detection is bounded by the footprint, magnitude limit and selection function of the catalogue searched, and the blend analysis is limited by saturation in the DR10 coadds.

## Limitations and caveats

- Small, bright-biased sample: 10 hosts with V = 5.65-7.29 (the brightest confirmed transiting hosts with a tabulated depth); it is not volume-complete and cannot be used for population statistics.
- Archive snapshots: NASA Exoplanet Archive, Gaia DR3, Hipparcos-2, Legacy Survey DR10 and MAST holdings are revised over time; results reflect the single retrieval recorded in the evidence items.
- Catalogue footprints and sensitivities differ: Hipparcos-2 is complete only to V ~ 7.3-9 (all hosts here are brighter, so all have entries); Legacy Survey DR10 covers ~20,000 deg^2 mostly in the northern sky; MAST holdings depend on which missions observed the field.
- Non-detection is not absence: no Gaia DR3 NSS two-body solution, no Legacy Survey DR10 source, or no MAST observation only means the object is absent from that catalogue within the stated radius and selection function; absence does not rule out planets or companions.
- Tractor saturation: 8 of 8 DR10 counterparts in this sample have fracmasked_r > 0.5 or psfdepth_r = 0, so Tractor r-band fluxes of the host cores (and therefore the blend fractions and dilution corrections) are unreliable; a bright masked neighbour close to a saturated star may be bleed rather than a physical blend (see HR 858, naive blend fraction 0.48060). TOI-480 has zero r-band flux in all Tractor rows within 15 arcsec, so its blend fraction is undefined.
- Blend fractions use r-band flux only, whereas transit depths are measured in the discovery bandpass (TESS/K2); no colour-dependent correction is applied and negative fluxes are clipped to zero.
- RUWE and excess-noise screening is not proof of a single star or of a companion: RUWE <= 1.4 does not exclude companions, and the > 5 sigma excess-noise significance of these bright stars reflects tiny formal errors.
- Epoch differences: NASA Exoplanet Archive coordinates (near J2000), Gaia DR3 (J2016.0) and Hipparcos-2 (J1991.25) refer to different epochs and no proper-motion propagation is applied; separations (up to ~26.5 arcsec for Hipparcos-2) mix epoch motion with position errors.
- MAST search method: Mast.Caom.Cone did not return a usable response within its single short attempt, so Mast.Caom.Filtered (field-centre box) was used for every host; wide-field observations centred elsewhere (e.g. TESS full-frame images) are not counted and counts are observation-level rows, not unique targets or downloaded products.
- Fink/LSST alert cross-match was skipped (default off); no alert-based match or non-detection is claimed.
- Data Lab TAP is slow and intermittently returns JDBC pool errors; queries were run in a thread pool with retries and any host that still failed is marked 'failed' (not a non-detection).

## Citations for data used and conclusions made

This section ties the data used and the conclusions drawn in this report to the literature and data archives. Every evidence item in the register above also carries its own citations; DOIs were resolved against OpenAlex/DataCite on 2026-12-21 (entries without a DOI cite the official archive or record).

### Data used

| Reference | What it provides | DOI / URL |
| --- | --- | --- |
| NASA Exoplanet Archive (Caltech/IPAC) (2026). *NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)*. Archive: https://exoplanetarchive.ipac.caltech.edu/ | archive | [link](https://exoplanetarchive.ipac.caltech.edu/) |
| Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023). *Gaia Data Release 3: Summary of the content and survey properties*. Astronomy & Astrophysics 674, A1 | paper | [10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940) |
| Lindegren, L., Klioner, S. A., Hernandez, J., et al. (2021). *Gaia Early Data Release 3: The astrometric solution*. Astronomy & Astrophysics 649, A2 | paper | [10.1051/0004-6361/202039709](https://doi.org/10.1051/0004-6361/202039709) |
| van Leeuwen, F. (2007). *Validation of the new Hipparcos reduction*. Astronomy & Astrophysics 474, 653 | paper | [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) |
| Dey, A., Schlegel, D. J., Lang, D., et al. (2019). *Overview of the DESI Legacy Imaging Surveys*. The Astronomical Journal 157, 168 | paper | [10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d) |
| Legacy Surveys project (2023). *DESI Legacy Imaging Surveys Data Release 10 (griz imaging, Tractor catalogs, viewer and cutout service)*. Data release: https://www.legacysurvey.org/dr10/description/ | data | [link](https://www.legacysurvey.org/dr10/description/) |
| NOIRLab Astro Data Lab (2026). *NOIRLab Astro Data Lab TAP service (Legacy Survey DR10 tables and cross-matches)*. Service: https://datalab.noirlab.edu/ | archive | [link](https://datalab.noirlab.edu/) |
| Mikulski Archive for Space Telescopes (STScI) (2026). *Mikulski Archive for Space Telescopes: TESS, Kepler and JWST data products*. Archive: https://mast.stsci.edu/ | archive | [link](https://mast.stsci.edu/) |
| Moller, A., Peloton, J., Ishida, E. E. O., et al. (2021). *fink, a new generation of broker for the LSST community*. Monthly Notices of the Royal Astronomical Society 501, 3272 | paper | [10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602) |
| Fink broker collaboration (2026). *Fink/LSST public REST API (objects, sources, conesearch, SSO, SSoFT)*. API documentation: https://api.lsst.fink-portal.org/ | archive | [link](https://api.lsst.fink-portal.org/) |

### Citations for conclusions and methods

| Conclusion / method in this report | Supporting citation(s) |
| --- | --- |
| Cross-facility host dossier: stellar properties, RUWE/excess noise, NSS solutions, Hipparcos entry, archival imaging, observation coverage | NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Lindegren et al. 2021 ([10.1051/0004-6361/202039709](https://doi.org/10.1051/0004-6361/202039709)); van Leeuwen 2007 ([10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)); Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); MAST ([link](https://mast.stsci.edu/)) |
| Archival blend/dilution estimate from Legacy Survey DR10 neighbours (where covered) and its effect on transit depth | Dey et al. 2019 ([10.3847/1538-3881/ab089d](https://doi.org/10.3847/1538-3881/ab089d)); Legacy Survey DR10 ([link](https://www.legacysurvey.org/dr10/description/)); Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |
| Negative-evidence records (no Gaia NSS solution, no Hipparcos entry, no Legacy Survey counterpart, no Rubin alert) with search footprints and completeness caveats | Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Halbwachs et al. 2023 ([10.1051/0004-6361/202243969](https://doi.org/10.1051/0004-6361/202243969)); van Leeuwen 2007 ([10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)); Moller et al. 2021 ([10.1093/mnras/staa3602](https://doi.org/10.1093/mnras/staa3602)) |
| Host-star radius and effective temperature context for planet-radius interpretation | NASA Exoplanet Archive ([link](https://exoplanetarchive.ipac.caltech.edu/)); Gaia Collaboration 2023 (DR3) ([10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)); Mandel & Agol 2002 ([10.1086/345520](https://doi.org/10.1086/345520)) |

### Software

- Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al. (2022). *The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package*. The Astrophysical Journal 935, 167. [10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). *Array programming with NumPy*. Nature 585, 357. [10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). *SciPy 1.0: fundamental algorithms for scientific computing in Python*. Nature Methods 17, 261. [10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering 9, 90. [10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)

Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.

## Sources and further reading

- **[NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)** — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP) · API: `https://exoplanetarchive.ipac.caltech.edu/TAP/sync`
  - *Note:* TAP queries use ?query=<ADQL>&format=json. The archive is updated continuously; record retrieval timestamps with every result.
- **[Mikulski Archive for Space Telescopes (MAST)](https://mast.stsci.edu/)** — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute · API: `https://mast.stsci.edu/api/v0/invoke`
  - *Note:* API requests are JSON POSTs to /api/v0/invoke with {'request': <json string>}. Product files are fetched from https://mast.stsci.edu/api/v0.1/Download/file?uri=<dataURL>.
- **[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)** — NOIRLab Astro Data Lab (Legacy Survey DR10 tables) · API: `https://datalab.noirlab.edu/tap/sync`
  - *Note:* TAP requires REQUEST=doQuery&LANG=ADQL; JSON output is not supported -- use FORMAT=votable and parse the VOTable.
- **[Gaia Archive (ESA/DPAC)](https://gea.esac.esa.int/archive/)** — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/ · API: `https://gea.esac.esa.int/tap-server/tap/sync`
  - *Note:* TAP queries use REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=<adql>. Long queries may time out; filter with TOP and indexed columns.
- **[Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2)** — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction' · DOI: [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357) · API: `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/311/hip2`
  - *Note:* VizieR ASU query parameters: -source=I/311/hip2, -c=<ra> <dec>, -c.rs=<arcsec>, -out=<columns>, -out.max=<n>; response is TSV with '#' comment headers.

## Reproducibility

All raw responses are cached under `data/cache/<project>/` and copied byte-for-byte into `runs/host_catalog/20261221T195353Z/evidence_raw/`. The SHA-256 of every evidence file is recorded in `evidence.json` and can be re-verified with `python scripts/verify_evidence.py`.

- `python projects/host_catalog/run.py` (add `--offline` to reuse the HTTP cache without network access; `--limit N` changes the sample size; `--include-fink` enables the optional Fink/LSST alert conesearch).
- `python -m pytest projects/host_catalog/tests -q` runs the synthetic unit tests (nearest match, blend/dilution math, negative-store semantics, CSV/JSON export) and an optional cached-real-data test.
- `python scripts/replay_run.py --project host_catalog` re-executes this pipeline against a ReplayClient that serves every HTTP response from `evidence_raw/` and compares `results.json` field by field.
- `python scripts/verify_evidence.py --project host_catalog` re-hashes every stored raw evidence file and negative-evidence raw file.

## Evidence register (full)

Each item below was retrieved during this run. The linked URL is the exact query or download; the raw response copy and its SHA-256 are listed so every statement in this report can be audited.

### EV-HOST-0001 — NASA Exoplanet Archive pscomppars returns 756 confirmed-planet row(s) with a non-null transit depth and V < 11.5 (628 distinct hosts; 736 row(s) with discoverymethod='Transit' among 614 hosts). The deterministic sample is the first 10 distinct transiting hosts ordered by V magnitude: HD 39091, HR 858, HD 50554, HD 73344, HD 25463, HD 63433, TOI-4307, TOI-2128, TOI-480, TOI-5807 (V = 5.65-7.29).

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Exact query / download URL:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json>
- **Query parameters:** `{"table": "pscomppars", "ADQL": "select hostname, pl_name, ra, dec, pl_orbper, pl_trandep, pl_trandur, pl_rade, st_rad, st_teff, sy_vmag, discoverymethod, disc_facility from pscomppars where pl_trandep is not null and sy_vmag is not null and sy_vmag < 11.5 order by sy_vmag asc"}`
- **Retrieved (UTC):** 2026-12-21T19:53:54Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0001_sync.bin` · 254,233 bytes · `unknown`
- **SHA-256:** `0e462538f0d5c2f16333dbdaf345df7b07df23275191d9a01a8ae285f920c935`
- **Excerpt from the raw response:** `[{"hostname": "HD 39091", "pl_name": "pi Men c", "sy_vmag": 5.65, "pl_orbper": 6.267823, "pl_trandep": 0.026759, "ra": 84.2992798, "dec": -80.4646041}, {"hostname": "HR 858", "pl_name": "HR 858 b", "sy_vmag": 6.38, "pl_orbper": 3.585287, "pl_trandep": 0.02137, "ra": 42.9849779, "dec": -30.8140609}, {"hostname": "HD 50554", "pl_name": "HD 50554 d", "sy_vmag": 6.8561, "pl_orbper": 28.0694, "pl_trandep": 0.01543008, "ra": 103.678273, "dec": 24.2451409}]`
- **Interpretation (why this is evidence):** pscomppars holds one literature-composite row per confirmed planet with the host-star position and parameters. Rows with a tabulated transit depth and V < 11.5 define the bright-host parent sample; restricting to discoverymethod='Transit' keeps hosts whose depth is an actual transit measurement (radial-velocity discoveries can carry a non-null pl_trandep that is not a transit detection). One representative planet per host (largest transit depth, tie-break pl_name) and ordering by V magnitude make the sample deterministic.
- **Caveats:** Archive parameters are literature composites that change as new analyses appear; V magnitudes are catalogue values and a few hosts have multiple transiting planets (the deepest transit is kept). The sample is deliberately small and bright-biased (the brightest transiting hosts), not a volume-complete or magnitude-limited statistical sample.
- **Links:** <https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+hostname%2C+pl_name%2C+ra%2C+dec%2C+pl_orbper%2C+pl_trandep%2C+pl_trandur%2C+pl_rade%2C+st_rad%2C+st_teff%2C+sy_vmag%2C+discoverymethod%2C+disc_facility+from+pscomppars+where+pl_trandep+is+not+null+and+sy_vmag+is+not+null+and+sy_vmag+%3C+11.5+order+by+sy_vmag+asc&format=json> · <https://exoplanetarchive.ipac.caltech.edu/overview/pi%20Men%20c> · <https://exoplanetarchive.ipac.caltech.edu/overview/HR%20858%20b> · <https://exoplanetarchive.ipac.caltech.edu/overview/HD%2050554%20d>

### EV-HOST-0002 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near HD 39091 (pi Men c); nearest source_id 4623036865373793408 at 0.547 arcsec: G = 5.512 mag, parallax = 54.683 mas, RUWE = 0.814, astrometric excess noise = 0.290 mas at 77.133 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 84.2992798, -80.4646041, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:53:59Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0002_sync.bin` · 3,602 bytes · `unknown`
- **SHA-256:** `3f49930c8420bf0494c24ddc8fb15d3baa88e2b84d3fde73de8801d2785ac5d5`
- **Excerpt from the raw response:** `{"source_id": 4623036865373793408, "ra": 84.29954054316471, "dec": -80.46445831742687, "parallax": 54.682509087903306, "parallax_error": 0.03544243, "pmra": 310.9088263686165, "pmra_error": 0.046725154, "pmdec": 1049.0604902495015, "pmdec_error": 0.0601278, "ruwe": 0.81413287, "astrometric_excess_noise": 0.28966296, "astrometric_excess_noise_sig": 77.132675, "phot_g_mean_mag": 5.5115805, "bp_rp": 0.76070404, "non_single_star": 0, "radial_velocity": 10.706408}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+84.2992798%2C+-80.4646041%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0003 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near HR 858 (HR 858 b); nearest source_id 5064574724769475968 at 0.081 arcsec: G = 6.265 mag, parallax = 31.542 mas, RUWE = 0.889, astrometric excess noise = 0.224 mas at 90.790 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+42.9849779%2C+-30.8140609%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 42.9849779, -30.8140609, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0003_sync.bin` · 3,597 bytes · `unknown`
- **SHA-256:** `4bbfd611afea16d084e543c0439354a128f399458215997382d5539d066346cf`
- **Excerpt from the raw response:** `{"source_id": 5064574724769475968, "ra": 42.98499788942525, "dec": -30.81404621914154, "parallax": 31.541768915847552, "parallax_error": 0.035200343, "pmra": 123.435321716336, "pmra_error": 0.024857366, "pmdec": 105.9956322653701, "pmdec_error": 0.03730978, "ruwe": 0.8887221, "astrometric_excess_noise": 0.2242048, "astrometric_excess_noise_sig": 90.79028, "phot_g_mean_mag": 6.264977, "bp_rp": 0.65446234, "non_single_star": 0, "radial_velocity": 9.765037}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+42.9849779%2C+-30.8140609%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0004 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near HD 50554 (HD 50554 d); nearest source_id 3380479015342121600 at 0.051 arcsec: G = 6.715 mag, parallax = 32.185 mas, RUWE = 1.002, astrometric excess noise = 0.131 mas at 13.282 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+103.678273%2C+24.2451409%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 103.678273, 24.2451409, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:20Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0004_sync.bin` · 3,604 bytes · `unknown`
- **SHA-256:** `1a34eba959dc79ec37de3c2786a67293a03834e1ac79dbd09ff4d054a35f4fb6`
- **Excerpt from the raw response:** `{"source_id": 3380479015342121600, "ra": 103.67826759483295, "dec": 24.24512750011012, "parallax": 32.18549484347468, "parallax_error": 0.024155864, "pmra": -35.83855379617822, "pmra_error": 0.026264345, "pmdec": -96.66833713787612, "pmdec_error": 0.021514667, "ruwe": 1.0020081, "astrometric_excess_noise": 0.13139933, "astrometric_excess_noise_sig": 13.282295, "phot_g_mean_mag": 6.715178, "bp_rp": 0.72929716, "non_single_star": 0, "radial_velocity": -3.7679932}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+103.678273%2C+24.2451409%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0005 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near HD 73344 (HD 73344 b); nearest source_id 666427539629086976 at 0.078 arcsec: G = 6.763 mag, parallax = 28.376 mas, RUWE = 0.976, astrometric excess noise = 0.123 mas at 17.868 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+129.6894456%2C+23.6852651%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 129.6894456, 23.6852651, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:32Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0005_sync.bin` · 3,606 bytes · `unknown`
- **SHA-256:** `a63950590ad19e83b82539bfa30ca328182f47c5cc90c65d7103bf7ef608cc00`
- **Excerpt from the raw response:** `{"source_id": 666427539629086976, "ra": 129.68943839613348, "dec": 23.68524446703721, "parallax": 28.37571220384387, "parallax_error": 0.021329414, "pmra": -47.495264659551744, "pmra_error": 0.023090374, "pmdec": -148.50222449267642, "pmdec_error": 0.019527087, "ruwe": 0.97599405, "astrometric_excess_noise": 0.12275596, "astrometric_excess_noise_sig": 17.867582, "phot_g_mean_mag": 6.7626004, "bp_rp": 0.70770836, "non_single_star": 0, "radial_velocity": 6.2783246}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+129.6894456%2C+23.6852651%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0006 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near HD 25463 (HD 25463 b); nearest source_id 3301771025223950336 at 0.094 arcsec: G = 6.792 mag, parallax = 22.131 mas, RUWE = 1.027, astrometric excess noise = 0.137 mas at 20.902 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+60.7483361%2C+9.2077676%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 60.7483361, 9.2077676, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:39Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0006_sync.bin` · 3,599 bytes · `unknown`
- **SHA-256:** `1e8e107761bd266e14810034d4629d1ff55fbad7e12b4da19fccd9f6587aa660`
- **Excerpt from the raw response:** `{"source_id": 3301771025223950336, "ra": 60.74834873825633, "dec": 9.207744616517619, "parallax": 22.131454823845687, "parallax_error": 0.02462211, "pmra": 89.84390562691871, "pmra_error": 0.029873816, "pmdec": -165.82267103251843, "pmdec_error": 0.0176525, "ruwe": 1.0273341, "astrometric_excess_noise": 0.13733944, "astrometric_excess_noise_sig": 20.901972, "phot_g_mean_mag": 6.792206, "bp_rp": 0.6311922, "non_single_star": 0, "radial_velocity": 27.934275}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+60.7483361%2C+9.2077676%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0007 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near HD 63433 (HD 63433 c); nearest source_id 875071278432954240 at 0.008 arcsec: G = 6.737 mag, parallax = 44.685 mas, RUWE = 0.991, astrometric excess noise = 0.131 mas at 22.607 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+117.4793699%2C+27.3631342%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 117.4793699, 27.3631342, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0007_sync.bin` · 3,604 bytes · `unknown`
- **SHA-256:** `6274995017bd12372f113b7f4b40f653aefe8347cbbd10a7c68c7b0b8dde7bd8`
- **Excerpt from the raw response:** `{"source_id": 875071278432954240, "ra": 117.4793682618587, "dec": 27.363132695843213, "parallax": 44.684849211198234, "parallax_error": 0.022750994, "pmra": -10.220145850916207, "pmra_error": 0.021971336, "pmdec": -11.23527855383033, "pmdec_error": 0.013966461, "ruwe": 0.9908184, "astrometric_excess_noise": 0.13060829, "astrometric_excess_noise_sig": 22.606653, "phot_g_mean_mag": 6.7371826, "bp_rp": 0.8535037, "non_single_star": 0, "radial_velocity": -16.07124}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+117.4793699%2C+27.3631342%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0008 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near TOI-4307 (TOI-4307 b); nearest source_id 4648266774581927296 at 0.163 arcsec: G = 7.035 mag, parallax = 27.685 mas, RUWE = 0.939, astrometric excess noise = 0.119 mas at 13.790 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+81.3274982%2C+-75.6937336%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 81.3274982, -75.6937336, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:46Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0008_sync.bin` · 3,603 bytes · `unknown`
- **SHA-256:** `4b830fba09a24fe253bae59f6ceda2fc0193b236576ed9d98a20a46ce9a24db9`
- **Excerpt from the raw response:** `{"source_id": 4648266774581927296, "ra": 81.32744004329236, "dec": -75.69377655197798, "parallax": 27.6850515066893, "parallax_error": 0.012741704, "pmra": -103.75636408960997, "pmra_error": 0.01610809, "pmdec": -309.2631296364548, "pmdec_error": 0.018463518, "ruwe": 0.93916845, "astrometric_excess_noise": 0.11883178, "astrometric_excess_noise_sig": 13.7898445, "phot_g_mean_mag": 7.035059, "bp_rp": 0.7106247, "non_single_star": 0, "radial_velocity": 46.271923}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+81.3274982%2C+-75.6937336%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0009 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near TOI-2128 (TOI-2128 b); nearest source_id 1334288219648212352 at 0.084 arcsec: G = 7.081 mag, parallax = 27.269 mas, RUWE = 1.070, astrometric excess noise = 0.140 mas at 23.497 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+256.9817998%2C+32.1053027%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 256.9817998, 32.1053027, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:54:49Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0009_sync.bin` · 3,604 bytes · `unknown`
- **SHA-256:** `1d517df04286016012cb502e344aba4747563f6d1b15e4ae7ef9f7a5bbb1db03`
- **Excerpt from the raw response:** `{"source_id": 1334288219648212352, "ra": 256.9817733193837, "dec": 32.105296778215504, "parallax": 27.26855581852196, "parallax_error": 0.0151264705, "pmra": -161.88386314613868, "pmra_error": 0.015657507, "pmdec": -42.10572674883093, "pmdec_error": 0.016672002, "ruwe": 1.0698342, "astrometric_excess_noise": 0.14039831, "astrometric_excess_noise_sig": 23.49669, "phot_g_mean_mag": 7.081035, "bp_rp": 0.7232046, "non_single_star": 0, "radial_velocity": -10.537761}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+256.9817998%2C+32.1053027%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0010 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near TOI-480 (TOI-480 b); nearest source_id 2992025233741516928 at 0.050 arcsec: G = 7.159 mag, parallax = 18.423 mas, RUWE = 0.986, astrometric excess noise = 0.115 mas at 13.180 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+88.3784618%2C+-16.2653974%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 88.3784618, -16.2653974, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:55:11Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0010_sync.bin` · 3,604 bytes · `unknown`
- **SHA-256:** `f99a761e64b26af010085e516f2c52d32bce57d7186200951844c4bea93feb7f`
- **Excerpt from the raw response:** `{"source_id": 2992025233741516928, "ra": 88.37845558916297, "dec": -16.265409921750607, "parallax": 18.42299242029209, "parallax_error": 0.019203775, "pmra": -43.17892148474721, "pmra_error": 0.016428884, "pmdec": -89.89494428723413, "pmdec_error": 0.016059034, "ruwe": 0.9857429, "astrometric_excess_noise": 0.11475985, "astrometric_excess_noise_sig": 13.179793, "phot_g_mean_mag": 7.159053, "bp_rp": 0.68026924, "non_single_star": 0, "radial_velocity": 5.0094347}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+88.3784618%2C+-16.2653974%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0011 — Gaia DR3 cone search (ADQL circle 0.001 deg = 3.6 arcsec, matches required within 3.0 arcsec) returns 1 source(s) near TOI-5807 (TOI-5807 b); nearest source_id 2069743094972936832 at 0.040 arcsec: G = 7.184 mag, parallax = 13.687 mas, RUWE = 0.962, astrometric excess noise = 0.132 mas at 17.195 sigma.

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+308.5672242%2C+43.3606897%2C+0.001%29%29>
- **Query parameters:** `{"table": "gaiadr3.gaia_source", "ADQL": "SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 308.5672242, 43.3606897, 0.001))"}`
- **Retrieved (UTC):** 2026-12-21T19:55:16Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0011_sync.bin` · 3,603 bytes · `unknown`
- **SHA-256:** `359c5d7daa0f15a5051b319e27e897a09a121cf488bda16e86770ede61ba12ca`
- **Excerpt from the raw response:** `{"source_id": 2069743094972936832, "ra": 308.56722704696665, "dec": 43.36067888259742, "parallax": 13.687011785816507, "parallax_error": 0.014957341, "pmra": 14.876221085382166, "pmra_error": 0.015796708, "pmdec": -77.33178467167812, "pmdec_error": 0.017099233, "ruwe": 0.96167266, "astrometric_excess_noise": 0.13183405, "astrometric_excess_noise_sig": 17.195133, "phot_g_mean_mag": 7.18363, "bp_rp": 0.5377531, "non_single_star": 0, "radial_velocity": -8.958913}`
- **Interpretation (why this is evidence):** The nearest Gaia DR3 source inside 3 arcsec is the optical counterpart of the host star (separations well below 1 arcsec confirm the identification). Its parallax, proper motion, G magnitude and BP-RP colour anchor the dossier; RUWE > 1.4 or significant astrometric excess noise would flag a poor single-star astrometric solution worth follow-up for an unresolved companion, whereas RUWE near 1 means the five-parameter single-star model fits well (a screen, not proof of a single star).
- **Caveats:** Gaia DR3 positions refer to epoch J2016.0 and are not propagated to the archive epoch or to other catalogues here. The ADQL circle has radius 0.001 deg (3.6 arcsec) and the nearest source within 3.0 arcsec is kept. RUWE > 1.4 is a screening flag, not proof of a companion.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+ra%2C+dec%2C+parallax%2C+parallax_error%2C+pmra%2C+pmra_error%2C+pmdec%2C+pmdec_error%2C+ruwe%2C+astrometric_excess_noise%2C+astrometric_excess_noise_sig%2C+phot_g_mean_mag%2C+bp_rp%2C+non_single_star%2C+radial_velocity+FROM+gaiadr3.gaia_source+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2C+ra%2C+dec%29%2C+CIRCLE%28%27ICRS%27%2C+308.5672242%2C+43.3606897%2C+0.001%29%29> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0012 — Gaia DR3 nss_two_body_orbit returns 0 two-body orbital solution(s) for the 10 matched host source_ids (none).

- **Source:** Gaia Archive (ESA/DPAC) — Gaia Collaboration (2023); Gaia DR3 archive, https://gea.esac.esa.int/archive/
- **Citations for this data/source:** [Gaia Collaboration 2023 (DR3)](https://doi.org/10.1051/0004-6361/202243940); [Lindegren et al. 2021](https://doi.org/10.1051/0004-6361/202039709)
- **Landing page:** <https://gea.esac.esa.int/archive/>
- **Exact query / download URL:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29>
- **Query parameters:** `{"table": "gaiadr3.nss_two_body_orbit", "ADQL": "SELECT source_id, nss_solution_type, period, eccentricity, mass_ratio, significance FROM gaiadr3.nss_two_body_orbit WHERE source_id IN (666427539629086976,875071278432954240,1334288219648212352,2069743094972936832,2992025233741516928,3301771025223950336,3380479015342121600,4623036865373793408,4648266774581927296,5064574724769475968)", "source_ids": [666427539629086976, 875071278432954240, 1334288219648212352, 2069743094972936832, 2992025233741516928, 3301771025223950336, 3380479015342121600, 4623036865373793408, 4648266774581927296, 5064574724769475968]}`
- **Retrieved (UTC):** 2026-12-21T19:55:28Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0012_sync.bin` · 1,101 bytes · `unknown`
- **SHA-256:** `3098124df2a7003031e7b319d88f8279377ab0dbf1f8575dffcc81eb73f69013`
- **Excerpt from the raw response:** `Gaia TAP JSON response with zero data rows for the IN list.`
- **Interpretation (why this is evidence):** The NSS two-body table holds orbital models for stars whose motion is not a straight line (astrometric, spectroscopic, eclipsing or combined solutions). A matching source_id means Gaia DR3 published an orbital solution for that host, with solution type, period, eccentricity, mass ratio and significance; most such solutions are stellar binaries or brown-dwarf companions, not planets. A source_id absent from the result has no published two-body solution, which is recorded as a negative-evidence item because absence is informative only with the table's selection function.
- **Caveats:** Most Gaia DR3 NSS solutions are stellar binaries, not planets; a source may have several solutions. Absence of a row does not rule out a companion: DR3 NSS completeness is limited, especially for orbits longer than the 34-month DR3 baseline and for low-mass planets. mass_ratio is often empty.
- **Links:** <https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+source_id%2C+nss_solution_type%2C+period%2C+eccentricity%2C+mass_ratio%2C+significance+FROM+gaiadr3.nss_two_body_orbit+WHERE+source_id+IN+%28666427539629086976%2C875071278432954240%2C1334288219648212352%2C2069743094972936832%2C2992025233741516928%2C3301771025223950336%2C3380479015342121600%2C4623036865373793408%2C4648266774581927296%2C5064574724769475968%29> · <https://doi.org/10.1051/0004-6361/202243934> · <https://gea.esac.esa.int/archive/>

### EV-HOST-0013 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of HD 39091 (V = 5.65); nearest HIP 26394 at 26.546 arcsec: Hpmag = 5.785 mag, Plx = 54.600 mas, pmRA = 312.010 mas/yr, pmDE = 1050.380 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.2992798+-80.4646041&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "84.2992798 -80.4646041", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0013_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `887b222554898013edc826fb6c550e48822618fcb109340fba64be84e0281993`
- **Excerpt from the raw response:** `{"HIP": 26394, "RArad": 84.28663594, "DErad": -80.4716744, "Plx": 54.6, "pmRA": 312.01, "pmDE": 1050.38, "Hpmag": 5.7855}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=84.2992798+-80.4646041&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=26394>

### EV-HOST-0014 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of HR 858 (V = 6.38); nearest HIP 13363 at 3.945 arcsec: Hpmag = 6.494 mag, Plx = 30.730 mas, pmRA = 124.420 mas/yr, pmDE = 105.510 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=42.9849779+-30.8140609&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "42.9849779 -30.8140609", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0014_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `8ae57f82b9b8ae0ec27e1ea179be3131350fbdb559e86b0223a59ebe2c349289`
- **Excerpt from the raw response:** `{"HIP": 13363, "RArad": 42.98400995, "DErad": -30.81477502, "Plx": 30.73, "pmRA": 124.42, "pmDE": 105.51, "Hpmag": 6.4938}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=42.9849779+-30.8140609&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=13363>

### EV-HOST-0015 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of HD 50554 (V = 6.86); nearest HIP 33212 at 2.503 arcsec: Hpmag = 6.971 mag, Plx = 33.430 mas, pmRA = -37.580 mas/yr, pmDE = -95.540 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=103.678273+24.2451409&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "103.678273 24.2451409", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0015_asu-tsv.bin` · 2,335 bytes · `unknown`
- **SHA-256:** `3c847f0c63f088822ec1c55ca7d8716e16b0448172370a181e74445a8c5c5c6f`
- **Excerpt from the raw response:** `{"HIP": 33212, "RArad": 103.67853826, "DErad": 24.24579285, "Plx": 33.43, "pmRA": -37.58, "pmDE": -95.54, "Hpmag": 6.9706}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=103.678273+24.2451409&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=33212>

### EV-HOST-0016 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of HD 73344 (V = 6.89); nearest HIP 42403 at 3.782 arcsec: Hpmag = 7.010 mag, Plx = 28.900 mas, pmRA = -46.320 mas/yr, pmDE = -148.740 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=129.6894456+23.6852651&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "129.6894456 23.6852651", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0016_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `90ab77265dbd2d71a9389374fc728a8f39f00038356f47725e51726e40119a11`
- **Excerpt from the raw response:** `{"HIP": 42403, "RArad": 129.68979399, "DErad": 23.68626603, "Plx": 28.9, "pmRA": -46.32, "pmDE": -148.74, "Hpmag": 7.0097}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=129.6894456+23.6852651&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=42403>

### EV-HOST-0017 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of HD 25463 (V = 6.91); nearest HIP 18893 at 4.573 arcsec: Hpmag = 7.012 mag, Plx = 22.030 mas, pmRA = 91.580 mas/yr, pmDE = -165.600 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=60.7483361+9.2077676&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "60.7483361 9.2077676", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0017_asu-tsv.bin` · 2,334 bytes · `unknown`
- **SHA-256:** `6716b76c33401841b46134a54041ee1dc4a5b2204244741df375c7832c3bb7b0`
- **Excerpt from the raw response:** `{"HIP": 18893, "RArad": 60.74772307, "DErad": 9.20888457, "Plx": 22.03, "pmRA": 91.58, "pmDE": -165.6, "Hpmag": 7.0116}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=60.7483361+9.2077676&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=18893>

### EV-HOST-0018 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of HD 63433 (V = 6.92); nearest HIP 38228 at 0.367 arcsec: Hpmag = 7.043 mag, Plx = 45.450 mas, pmRA = -8.310 mas/yr, pmDE = -10.480 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=117.4793699+27.3631342&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "117.4793699 27.3631342", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0018_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `36f7a552a99a4bfd8760ffa35c47ef29cb64dffa8056100b49447c1adead4d97`
- **Excerpt from the raw response:** `{"HIP": 38228, "RArad": 117.47944676, "DErad": 27.36320997, "Plx": 45.45, "pmRA": -8.31, "pmDE": -10.48, "Hpmag": 7.0429}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=117.4793699+27.3631342&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=38228>

### EV-HOST-0019 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of TOI-4307 (V = 7.17); nearest HIP 25351 at 7.911 arcsec: Hpmag = 7.285 mag, Plx = 27.880 mas, pmRA = -103.610 mas/yr, pmDE = -309.980 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=81.3274982+-75.6937336&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "81.3274982 -75.6937336", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0019_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `be4a6837b5d1e831fae4eaee49d08fa4113f910ee08b3cdea1d5dc8edb857eb1`
- **Excerpt from the raw response:** `{"HIP": 25351, "RArad": 81.33032653, "DErad": -75.69165025, "Plx": 27.88, "pmRA": -103.61, "pmDE": -309.98, "Hpmag": 7.2845}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=81.3274982+-75.6937336&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=25351>

### EV-HOST-0020 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of TOI-2128 (V = 7.22); nearest HIP 83827 at 4.056 arcsec: Hpmag = 7.333 mag, Plx = 27.360 mas, pmRA = -161.870 mas/yr, pmDE = -41.460 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=256.9817998+32.1053027&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "256.9817998 32.1053027", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:30Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0020_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `5e6136e174381ebd99c0e36b606a1bdc6bb3526ad51e3c1996942b629617d4f4`
- **Excerpt from the raw response:** `{"HIP": 83827, "RArad": 256.98308698, "DErad": 32.10558648, "Plx": 27.36, "pmRA": -161.87, "pmDE": -41.46, "Hpmag": 7.333}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=256.9817998+32.1053027&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=83827>

### EV-HOST-0021 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of TOI-480 (V = 7.28); nearest HIP 27849 at 2.417 arcsec: Hpmag = 7.396 mag, Plx = 17.840 mas, pmRA = -43.120 mas/yr, pmDE = -88.960 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=88.3784618+-16.2653974&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "88.3784618 -16.2653974", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0021_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `949594688209c78b8b247932b4308eac1f4536c41dbc0a7051bdb7eb7901f7cd`
- **Excerpt from the raw response:** `{"HIP": 27849, "RArad": 88.37876416, "DErad": -16.26479187, "Plx": 17.84, "pmRA": -43.12, "pmDE": -88.96, "Hpmag": 7.3959}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=88.3784618+-16.2653974&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=27849>

### EV-HOST-0022 — Hipparcos-2 (VizieR I/311/hip2, Harvard mirror) returns 1 star(s) within 30 arcsec of TOI-5807 (V = 7.29); nearest HIP 101511 at 1.909 arcsec: Hpmag = 7.370 mag, Plx = 12.980 mas, pmRA = 15.670 mas/yr, pmDE = -77.300 mas/yr.

- **Source:** Hipparcos-2 catalogue (van Leeuwen 2007), VizieR I/311/hip2 — van Leeuwen, F. 2007, A&A 474, 653, 'Validation of the new Hipparcos reduction'
- **DOI:** [10.1051/0004-6361:20078357](https://doi.org/10.1051/0004-6361:20078357)
- **Citations for this data/source:** [van Leeuwen 2007](https://doi.org/10.1051/0004-6361:20078357); [Ochsenbein et al. 2000](https://doi.org/10.1051/aas:2000169)
- **Landing page:** <https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/311/hip2>
- **Exact query / download URL:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=308.5672242+43.3606897&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5>
- **Query parameters:** `{"table": "I/311/hip2", "params": {"-source": "I/311/hip2", "-c": "308.5672242 43.3606897", "-c.rs": "30", "-out": "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag", "-out.max": "5"}}`
- **Retrieved (UTC):** 2026-12-21T19:55:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0022_asu-tsv.bin` · 2,336 bytes · `unknown`
- **SHA-256:** `fdfeef75d5dc21e416b0b46ca6a824bb1ce425a990277bddc24a1b515c1207f3`
- **Excerpt from the raw response:** `{"HIP": 101511, "RArad": 308.56708644, "DErad": 43.36121043, "Plx": 12.98, "pmRA": 15.67, "pmDE": -77.3, "Hpmag": 7.3704}`
- **Interpretation (why this is evidence):** Hipparcos-2 provides the historical space-astrometry position, parallax and proper motion of the host at epoch J1991.25. Together with Gaia DR3 (J2016.0) it gives a 24.75-year astrometric baseline that is the basis of proper-motion-anomaly companion searches; the separation quoted here mixes the catalogue epoch difference with any real position error.
- **Caveats:** Hipparcos-2 positions refer to J1991.25 and the archive position is not propagated, so the separation grows with proper motion over 24.75 years; it is a cross-match diagnostic, not an astrometric residual. Hipparcos is magnitude-limited (complete to about V~7.3-9).
- **Links:** <https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F311%2Fhip2&-c=308.5672242+43.3606897&-c.rs=30&-out=HIP%2CRArad%2CDErad%2CPlx%2CpmRA%2CpmDE%2CHpmag&-out.max=5> · <https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=101511>

### EV-HOST-0023 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 4 source(s) in the +/-0.006 deg box around HD 39091; 4 within 15 arcsec; nearest counterpart ls_id 10995121117993653 at 0.547 arcsec (type PSF, r = 5.461 mag, flux_r = 6542857.0 nMgy, fracmasked_r = 1.0011, psfdepth_r = 0.0); r-band blend fraction = 0.00001, dilution factor = 1.00001, depth correction = 0.00 ppm (archive depth 267.6 ppm -> corrected 267.6 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+84.293280+and+84.305280%29+and+dec+between+-80.470604+and+-80.458604>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 84.293280 and 84.305280) and dec between -80.470604 and -80.458604"}`
- **Retrieved (UTC):** 2026-12-21T19:54:01Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0023_sync.bin` · 5,503 bytes · `unknown`
- **SHA-256:** `c7042404b38b5e7f973b612824f1c3e6e98c9e5011e6138e8220e597f9998a87`
- **Excerpt from the raw response:** `{"ls_id": 10995121117993653, "ra": 84.29954054316471, "dec": -80.46445831742687, "type": "PSF", "mag_g": 6.584993362426758, "mag_r": 5.460581302642822, "mag_i": 5.7775492668151855, "mag_z": 4.728840351104736, "flux_r": 6542857.0, "fracmasked_r": 1.0011452436447144, "rchisq_r": 1.1672364473342896, "psfdepth_r": 0.0, "brickid": 4616, "brickname": "0840m805", "objid": 6837, "mjd_min": 57437.13511510667, "mjd_max": 58911.16821194075}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+84.293280+and+84.305280%29+and+dec+between+-80.470604+and+-80.458604> · <https://www.legacysurvey.org/viewer?ra=84.2992798&dec=-80.4646041&layer=ls-dr10&zoom=15>

### EV-HOST-0024 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 12 source(s) in the +/-0.006 deg box around HR 858; 10 within 15 arcsec; nearest counterpart ls_id 10995285792654038 at 0.081 arcsec (type PSF, r = 11.072 mag, flux_r = 37242.6 nMgy, fracmasked_r = 1.0053, psfdepth_r = 0.0); r-band blend fraction = 0.48060, dilution factor = 1.92529, depth correction = 197.74 ppm (archive depth 213.7 ppm -> corrected 411.4 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+42.978978+and+42.990978%29+and+dec+between+-30.820061+and+-30.808061>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 42.978978 and 42.990978) and dec between -30.820061 and -30.808061"}`
- **Retrieved (UTC):** 2026-12-21T19:54:00Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0024_sync.bin` · 8,623 bytes · `unknown`
- **SHA-256:** `96fdaf5673677b17deb4f0dc594a7ec605db5fc122ce51ef358e7a7b22b0143a`
- **Excerpt from the raw response:** `{"ls_id": 10995285792654038, "ra": 42.98499788942525, "dec": -30.81404621914154, "type": "PSF", "mag_g": 9.208708763122559, "mag_r": 11.072400093078613, "mag_i": 11.31855297088623, "mag_z": 10.940912246704102, "flux_r": 37242.58203125, "fracmasked_r": 1.0053304433822632, "rchisq_r": 43.99538803100586, "psfdepth_r": 0.0, "brickid": 161662, "brickname": "0431m307", "objid": 726, "mjd_min": 57287.38584439667, "mjd_max": 58431.28574814075}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+42.978978+and+42.990978%29+and+dec+between+-30.820061+and+-30.808061> · <https://www.legacysurvey.org/viewer?ra=42.9849779&dec=-30.8140609&layer=ls-dr10&zoom=15>

### EV-HOST-0025 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 0 source(s) in the +/-0.006 deg box around HD 50554 and none within 15 arcsec.

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+103.672273+and+103.684273%29+and+dec+between+24.239141+and+24.251141>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 103.672273 and 103.684273) and dec between 24.239141 and 24.251141"}`
- **Retrieved (UTC):** 2026-12-21T19:54:01Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0025_sync.bin` · 3,931 bytes · `unknown`
- **SHA-256:** `7a625a79826a1b1ebb62d9aa3fdfbc09c09a57ef7b207e0fa8d44249b2daf152`
- **Excerpt from the raw response:** `VOTable with zero rows.`
- **Interpretation (why this is evidence):** No DR10 Tractor source lies within 15 arcsec of the host position. Either the position is outside the Legacy Survey DR10 footprint or no source was catalogued there; the empty 15 arcsec cross-match is recorded as negative evidence with that completeness note.
- **Caveats:** Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+103.672273+and+103.684273%29+and+dec+between+24.239141+and+24.251141> · <https://www.legacysurvey.org/viewer?ra=103.6782730&dec=24.2451409&layer=ls-dr10&zoom=15>

### EV-HOST-0026 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 5 source(s) in the +/-0.006 deg box around HD 73344; 2 within 15 arcsec; nearest counterpart ls_id 10995602784521210 at 0.078 arcsec (type PSF, r = 8.295 mag, flux_r = 480951.3 nMgy, fracmasked_r = 0.9987, psfdepth_r = 0.0); r-band blend fraction = 0.00001, dilution factor = 1.00001, depth correction = 0.00 ppm (archive depth 520.5 ppm -> corrected 520.5 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+129.683446+and+129.695446%29+and+dec+between+23.679265+and+23.691265>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 129.683446 and 129.695446) and dec between 23.679265 and 23.691265"}`
- **Retrieved (UTC):** 2026-12-21T19:54:01Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0026_sync.bin` · 5,873 bytes · `unknown`
- **SHA-256:** `20b62b41da8209ec92330cd7440f934797ae30812d0e1cc3857d2914981605cd`
- **Excerpt from the raw response:** `{"ls_id": 10995602784521210, "ra": 129.6894383961335, "dec": 23.68524446703721, "type": "PSF", "mag_g": 8.046466827392578, "mag_r": 8.294747352600098, "mag_i": 9.310503959655762, "mag_z": 10.505668640136719, "flux_r": 480951.28125, "fracmasked_r": 0.9986642003059387, "rchisq_r": 60.744564056396484, "psfdepth_r": 0.0, "brickid": 463969, "brickname": "1296p237", "objid": 3066, "mjd_min": 57019.2936053626, "mjd_max": 58519.21067541073}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+129.683446+and+129.695446%29+and+dec+between+23.679265+and+23.691265> · <https://www.legacysurvey.org/viewer?ra=129.6894456&dec=23.6852651&layer=ls-dr10&zoom=15>

### EV-HOST-0027 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 28 source(s) in the +/-0.006 deg box around HD 25463; 10 within 15 arcsec; nearest counterpart ls_id 10995518621616691 at 0.094 arcsec (type PSF, r = 8.289 mag, flux_r = 483471.7 nMgy, fracmasked_r = 0.9978, psfdepth_r = 0.0); r-band blend fraction = 0.00193, dilution factor = 1.00194, depth correction = 0.58 ppm (archive depth 300.5 ppm -> corrected 301.1 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+60.742336+and+60.754336%29+and+dec+between+9.201768+and+9.213768>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 60.742336 and 60.754336) and dec between 9.201768 and 9.213768"}`
- **Retrieved (UTC):** 2026-12-21T19:54:01Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0027_sync.bin` · 14,836 bytes · `unknown`
- **SHA-256:** `40952e4fbdfc05fa23bb9ad256ad4e0288b0bfab6b213bdce910500450daa2e2`
- **Excerpt from the raw response:** `{"ls_id": 10995518621616691, "ra": 60.74834873825633, "dec": 9.207744616517619, "type": "PSF", "mag_g": 7.541220188140869, "mag_r": 8.289072036743164, "mag_i": 15.274529457092285, "mag_z": 12.86864185333252, "flux_r": 483471.71875, "fracmasked_r": 0.9978371858596802, "rchisq_r": 16.846364974975586, "psfdepth_r": 0.0, "brickid": 383705, "brickname": "0606p092", "objid": 2611, "mjd_min": 58532.03549463073, "mjd_max": 59278.03498626073}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+60.742336+and+60.754336%29+and+dec+between+9.201768+and+9.213768> · <https://www.legacysurvey.org/viewer?ra=60.7483361&dec=9.2077676&layer=ls-dr10&zoom=15>

### EV-HOST-0028 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 14 source(s) in the +/-0.006 deg box around HD 63433; 10 within 15 arcsec; nearest counterpart ls_id 10995621857069264 at 0.008 arcsec (type PSF, r = 7.908 mag, flux_r = 686665.6 nMgy, fracmasked_r = 0.9981, psfdepth_r = 0.0); r-band blend fraction = 0.00192, dilution factor = 1.00192, depth correction = 1.54 ppm (archive depth 799.4 ppm -> corrected 800.9 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+117.473370+and+117.485370%29+and+dec+between+27.357134+and+27.369134>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 117.473370 and 117.485370) and dec between 27.357134 and 27.369134"}`
- **Retrieved (UTC):** 2026-12-21T19:54:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0028_sync.bin` · 9,423 bytes · `unknown`
- **SHA-256:** `ff32d35b8e9348036eebfd22d7c44cf9c29fce8e1fd20549464646e06914101a`
- **Excerpt from the raw response:** `{"ls_id": 10995621857069264, "ra": 117.4793682618587, "dec": 27.36313269584321, "type": "PSF", "mag_g": 8.801295280456543, "mag_r": 7.90813684463501, "mag_i": null, "mag_z": 9.445430755615234, "flux_r": 686665.625, "fracmasked_r": 0.9980639815330505, "rchisq_r": 31.34619903564453, "psfdepth_r": 0.0, "brickid": 482158, "brickname": "1175p272", "objid": 2256, "mjd_min": 57019.23179655259, "mjd_max": 59252.13486534073}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+117.473370+and+117.485370%29+and+dec+between+27.357134+and+27.369134> · <https://www.legacysurvey.org/viewer?ra=117.4793699&dec=27.3631342&layer=ls-dr10&zoom=15>

### EV-HOST-0029 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 7 source(s) in the +/-0.006 deg box around TOI-4307; 6 within 15 arcsec; nearest counterpart ls_id 10995127065537601 at 0.163 arcsec (type PSF, r = 9.826 mag, flux_r = 117365.2 nMgy, fracmasked_r = 1.0055, psfdepth_r = 0.0); r-band blend fraction = 0.01328, dilution factor = 1.01346, depth correction = 1.46 ppm (archive depth 108.5 ppm -> corrected 110.0 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+81.321498+and+81.333498%29+and+dec+between+-75.699734+and+-75.687734>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 81.321498 and 81.333498) and dec between -75.699734 and -75.687734"}`
- **Retrieved (UTC):** 2026-12-21T19:54:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0029_sync.bin` · 6,654 bytes · `unknown`
- **SHA-256:** `0241db767ba21142b2e92edd0a998e584b4791a21ae900930cf43ad7c08aeef4`
- **Excerpt from the raw response:** `{"ls_id": 10995127065537601, "ra": 81.32744004329236, "dec": -75.69377655197798, "type": "PSF", "mag_g": 8.397006034851074, "mag_r": 9.826150894165039, "mag_i": 10.882854461669922, "mag_z": 8.892438888549805, "flux_r": 117365.2421875, "fracmasked_r": 1.0055397748947144, "rchisq_r": 18.91069221496582, "psfdepth_r": 0.0, "brickid": 10288, "brickname": "0809m757", "objid": 27713, "mjd_min": 57437.06562980668, "mjd_max": 59235.10870932073}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+81.321498+and+81.333498%29+and+dec+between+-75.699734+and+-75.687734> · <https://www.legacysurvey.org/viewer?ra=81.3274982&dec=-75.6937336&layer=ls-dr10&zoom=15>

### EV-HOST-0030 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 3 source(s) in the +/-0.006 deg box around TOI-2128; 2 within 15 arcsec; nearest counterpart ls_id 10995647342710731 at 0.084 arcsec (type PSF, r = 8.870 mag, flux_r = 283051.3 nMgy, fracmasked_r = 0.9987, psfdepth_r = 0.0); r-band blend fraction = 0.01805, dilution factor = 1.01838, depth correction = 6.84 ppm (archive depth 372.1 ppm -> corrected 378.9 ppm).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+256.975800+and+256.987800%29+and+dec+between+32.099303+and+32.111303>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 256.975800 and 256.987800) and dec between 32.099303 and 32.111303"}`
- **Retrieved (UTC):** 2026-12-21T19:54:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0030_sync.bin` · 5,062 bytes · `unknown`
- **SHA-256:** `e3b3502cf8cf88512e13197916a871a427330c54b8b0a998baa842b79abcee02`
- **Excerpt from the raw response:** `{"ls_id": 10995647342710731, "ra": 256.9817733193837, "dec": 32.1052967782155, "type": "PSF", "mag_g": 8.38070297241211, "mag_r": 8.87033748626709, "mag_i": null, "mag_z": 10.645343780517578, "flux_r": 283051.28125, "fracmasked_r": 0.9986535906791687, "rchisq_r": 38.982357025146484, "psfdepth_r": 0.0, "brickid": 506463, "brickname": "2569p320", "objid": 4043, "mjd_min": 57865.33441627074, "mjd_max": 58340.01970682073}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+256.975800+and+256.987800%29+and+dec+between+32.099303+and+32.111303> · <https://www.legacysurvey.org/viewer?ra=256.9817998&dec=32.1053027&layer=ls-dr10&zoom=15>

### EV-HOST-0031 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 20 source(s) in the +/-0.006 deg box around TOI-480; 14 within 15 arcsec; nearest counterpart ls_id 10995366152376685 at 0.050 arcsec (type PSF, r = n/a mag, flux_r = 0.0 nMgy, fracmasked_r = 0.0000, psfdepth_r = 0.0); r-band blend fraction undefined (counterpart flux_r <= 0: no positive r-band flux in the 15 arcsec aperture).

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+88.372462+and+88.384462%29+and+dec+between+-16.271397+and+-16.259397>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 88.372462 and 88.384462) and dec between -16.271397 and -16.259397"}`
- **Retrieved (UTC):** 2026-12-21T19:54:08Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0031_sync.bin` · 11,157 bytes · `unknown`
- **SHA-256:** `08556e71e609c7020d3a2f8581a3927c5b5ce7b96f6ef41af14195f687e011f0`
- **Excerpt from the raw response:** `{"ls_id": 10995366152376685, "ra": 88.37845558916297, "dec": -16.26540992175061, "type": "PSF", "mag_g": 7.723751068115234, "mag_r": null, "mag_i": 8.683579444885254, "mag_z": 8.139598846435547, "flux_r": 0.0, "fracmasked_r": 0.0, "rchisq_r": 0.0, "psfdepth_r": 0.0, "brickid": 238299, "brickname": "0883m162", "objid": 4461, "mjd_min": 58532.13724495074, "mjd_max": 58903.13109451074}`
- **Interpretation (why this is evidence):** The nearest Legacy Survey DR10 Tractor source inside 15 arcsec is the optical counterpart of the host star; its griz photometry and type are an independent check on the Gaia position and colour. The other Tractor sources inside 15 arcsec contribute r-band flux to a transit aperture centred on the host: blend_fraction_r = sum(flux_r of neighbours)/sum(all flux_r) and the dilution factor 1/(1 - blend_fraction) scales the observed transit depth up to the undiluted value. Because the hosts are bright (r ~ 5.5-9.8), the Tractor fluxes of their saturated cores (fracmasked_r near 1, psfdepth_r = 0) are unreliable, so the blend numbers are flagged and should be treated as rough.
- **Caveats:** Tractor flux_r is in nanomaggies; negative fluxes are clipped to zero before summing. A counterpart with fracmasked_r > 0.5 or psfdepth_r <= 0 is flagged saturated: bright-star saturation and bleed make its Tractor flux (and any blend fraction built from it) unreliable. Data Lab TAP is slow and may return transient JDBC pool errors (the helper retries). Legacy Survey DR10 covers ~20,000 deg^2, mostly the northern sky.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+88.372462+and+88.384462%29+and+dec+between+-16.271397+and+-16.259397> · <https://www.legacysurvey.org/viewer?ra=88.3784618&dec=-16.2653974&layer=ls-dr10&zoom=15>

### EV-HOST-0032 — Legacy Survey DR10 Tractor (Data Lab TAP) returns 0 source(s) in the +/-0.006 deg box around TOI-5807 and none within 15 arcsec.

- **Source:** NOIRLab Astro Data Lab — NOIRLab Astro Data Lab (Legacy Survey DR10 tables)
- **Citations for this data/source:** [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/); [Dey et al. 2019](https://doi.org/10.3847/1538-3881/ab089d)
- **Landing page:** <https://datalab.noirlab.edu/>
- **Exact query / download URL:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+308.561224+and+308.573224%29+and+dec+between+43.354690+and+43.366690>
- **Query parameters:** `{"table": "ls_dr10.tractor", "ADQL": "select top 500 brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max from ls_dr10.tractor where (ra between 308.561224 and 308.573224) and dec between 43.354690 and 43.366690"}`
- **Retrieved (UTC):** 2026-12-21T19:54:07Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0032_sync.bin` · 3,931 bytes · `unknown`
- **SHA-256:** `bb8f454769e2e36694d04a843c6d41d199a59eefcf64b0e8604166036580a9f3`
- **Excerpt from the raw response:** `VOTable with zero rows.`
- **Interpretation (why this is evidence):** No DR10 Tractor source lies within 15 arcsec of the host position. Either the position is outside the Legacy Survey DR10 footprint or no source was catalogued there; the empty 15 arcsec cross-match is recorded as negative evidence with that completeness note.
- **Caveats:** Legacy Survey DR10 is static imaging over ~20,000 deg^2 (mostly northern sky); a zero result reflects footprint coverage or cataloguing, not the nature of the host. Tractor flux_r is in nanomaggies and bright stars are saturated.
- **Links:** <https://datalab.noirlab.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=votable&QUERY=select+top+500+brickid%2C+brickname%2C+objid%2C+ls_id%2C+ra%2C+dec%2C+type%2C+mag_g%2C+mag_r%2C+mag_i%2C+mag_z%2C+flux_g%2C+flux_r%2C+flux_i%2C+flux_z%2C+fracmasked_r%2C+rchisq_r%2C+psfdepth_r%2C+mjd_min%2C+mjd_max+from+ls_dr10.tractor+where+%28ra+between+308.561224+and+308.573224%29+and+dec+between+43.354690+and+43.366690> · <https://www.legacysurvey.org/viewer?ra=308.5672242&dec=43.3606897&layer=ls-dr10&zoom=15>

### EV-HOST-0033 — MAST Mast.Caom.Cone query failed for HD 39091; falling back to Mast.Caom.Filtered

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Cone", "format": "json", "params": {"ra": 84.2992798, "dec": -80.4646041, "radius": 0.003}}`
- **Retrieved (UTC):** 2026-12-21T19:55:42Z
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0033_query_error.txt` · 192 bytes · `unknown`
- **SHA-256:** `03a84776b7674df2b66a10a30feaf9bbf3faace10e60b13e5f41a64cdc24b67d`
- **Excerpt from the raw response:** `HttpError: Request failed after 1 attempt(s): POST https://mast.stsci.edu/api/v0/invoke: HTTPSConnectionPool(host='mast.stsci.edu', port=443): Read timed out. (read timeout=10.0)`
- **Interpretation (why this is evidence):** Mast.Caom.Cone (footprint-overlap search) did not return a usable response within a single short attempt; the failure is preserved as evidence and the Mast.Caom.Filtered field-centre box query is used instead.
- **Caveats:** Query failed: HttpError: Request failed after 1 attempt(s): POST https://mast.stsci.edu/api/v0/invoke: HTTPSConnectionPool(host='mast.stsci.edu', port=443): Read timed out. (read timeout=10.0). A Mast.Caom.Cone failure is recorded as a caveat, not as a non-detection.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0034 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 64 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around HD 39091; collections: HST 36, HLSP 28.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 84.28117007792908, "max": 84.31738952207091}]}, {"paramName": "s_dec", "values": [{"min": -80.4676041, "max": -80.4616041}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:56:29Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0034_invoke.bin` · 20,338 bytes · `unknown`
- **SHA-256:** `19a33d8efe0a8f1edc842559706bdee5d29d5c4a1dfb644998281795cf1220bd`
- **Excerpt from the raw response:** `{"n_observations": 64, "by_collection": {"HST": 36, "HLSP": 28}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0035 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 7973 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around HR 858; collections: SPITZER_SHA 7923, HLSP 28, TESS 16, HST 6.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 42.98148479276103, "max": 42.988471007238964}]}, {"paramName": "s_dec", "values": [{"min": -30.8170609, "max": -30.8110609}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0035_invoke.bin` · 2,982,401 bytes · `unknown`
- **SHA-256:** `3ec81ef887e428e5eeeafdf369f2e8f17b3d350a10b97936f58b0f86539b2b97`
- **Excerpt from the raw response:** `{"n_observations": 7973, "by_collection": {"SPITZER_SHA": 7923, "HLSP": 28, "TESS": 16, "HST": 6}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0036 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 2752 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around HD 50554; collections: SPITZER_SHA 2719, HLSP 16, TESS 9, HST 6, K2 2.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 103.67498279349536, "max": 103.68156320650465}]}, {"paramName": "s_dec", "values": [{"min": 24.2421409, "max": 24.2481409}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0036_invoke.bin` · 982,275 bytes · `unknown`
- **SHA-256:** `0276aa4fbbcee35619ac9619d0321a69e5b8bf2dad9ad59b27b5036989a9cebc`
- **Excerpt from the raw response:** `{"n_observations": 2752, "by_collection": {"SPITZER_SHA": 2719, "HLSP": 16, "TESS": 9, "HST": 6, "K2": 2}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0037 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 3636 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around HD 73344; collections: SPITZER_SHA 3600, HLSP 17, TESS 10, HST 6, K2 3.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 129.68616965372163, "max": 129.69272154627836}]}, {"paramName": "s_dec", "values": [{"min": 23.6822651, "max": 23.6882651}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0037_invoke.bin` · 1,399,376 bytes · `unknown`
- **SHA-256:** `aed499a6965dcbfc4a70457b01f22aeb5315c03feb0b1413abd473ba4840cdb1`
- **Excerpt from the raw response:** `{"n_observations": 3636, "by_collection": {"SPITZER_SHA": 3600, "HLSP": 17, "TESS": 10, "HST": 6, "K2": 3}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0038 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 37 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around HD 25463; collections: HLSP 24, TESS 13.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 60.74529693913853, "max": 60.75137526086148}]}, {"paramName": "s_dec", "values": [{"min": 9.2047676, "max": 9.2107676}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:42Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0038_invoke.bin` · 14,489 bytes · `unknown`
- **SHA-256:** `daeb6dbad71d84df779d17734e73e1c5e802d4fa2bca42a5fbb4ec43d6e01fba`
- **Excerpt from the raw response:** `{"n_observations": 37, "by_collection": {"HLSP": 24, "TESS": 13}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0039 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 314 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around HD 63433; collections: SPITZER_SHA 207, HST 71, HLSP 19, TESS 15, GALEX 2.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 117.4759919450357, "max": 117.48274785496429}]}, {"paramName": "s_dec", "values": [{"min": 27.3601342, "max": 27.3661342}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0039_invoke.bin` · 105,930 bytes · `unknown`
- **SHA-256:** `dc3a27025b34d0f330ac83f6ce55131c9b9b152146704b1b232844ccdad87c4a`
- **Excerpt from the raw response:** `{"n_observations": 314, "by_collection": {"SPITZER_SHA": 207, "HST": 71, "HLSP": 19, "TESS": 15, "GALEX": 2}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0040 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 229 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around TOI-4307; collections: HLSP 153, TESS 71, HST 5.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 81.31535761158942, "max": 81.33963878841057}]}, {"paramName": "s_dec", "values": [{"min": -75.6967336, "max": -75.6907336}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0040_invoke.bin` · 87,039 bytes · `unknown`
- **SHA-256:** `eb3bc0183c1706883827e73f3e86242824164c5949636e5d1245235fd4ab24a8`
- **Excerpt from the raw response:** `{"n_observations": 229, "by_collection": {"HLSP": 153, "TESS": 71, "HST": 5}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0041 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 37 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around TOI-2128; collections: HLSP 26, TESS 9, HST 2.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 256.9782581915066, "max": 256.98534140849335}]}, {"paramName": "s_dec", "values": [{"min": 32.1023027, "max": 32.1083027}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:55:43Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0041_invoke.bin` · 14,027 bytes · `unknown`
- **SHA-256:** `798b61fec3eee6cb4731ab94622af2bb1808c12e70bc2583d8b6449419a27612`
- **Excerpt from the raw response:** `{"n_observations": 37, "by_collection": {"HLSP": 26, "TESS": 9, "HST": 2}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0042 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 33 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around TOI-480; collections: TESS 14, HLSP 13, HST 6.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 88.37533671737991, "max": 88.38158688262008}]}, {"paramName": "s_dec", "values": [{"min": -16.2683974, "max": -16.2623974}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:56:31Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0042_invoke.bin` · 12,239 bytes · `unknown`
- **SHA-256:** `95701443e3df7eebc7664456a2ba8cd0b84261911a4af4da1c490b0a38e7d295`
- **Excerpt from the raw response:** `{"n_observations": 33, "by_collection": {"TESS": 14, "HLSP": 13, "HST": 6}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0043 — MAST CAOM (Mast.Caom.Filtered (fallback; Mast.Caom.Cone unavailable), radius 10.8 arcsec) returns 34 observation(s) whose field centre (s_ra, s_dec) lies inside the +/-0.003 deg box (Mast.Caom.Filtered fallback) around TOI-5807; collections: HLSP 25, TESS 9.

- **Source:** Mikulski Archive for Space Telescopes (MAST) — Mikulski Archive for Space Telescopes (MAST), Space Telescope Science Institute
- **Citations for this data/source:** [MAST](https://mast.stsci.edu/)
- **Landing page:** <https://mast.stsci.edu/>
- **Exact query / download URL:** <https://mast.stsci.edu/api/v0/invoke>
- **Query parameters:** `{"service": "Mast.Caom.Filtered", "format": "json", "params": {"columns": "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL", "filters": [{"paramName": "s_ra", "values": [{"min": 308.5630979131005, "max": 308.5713504868995}]}, {"paramName": "s_dec", "values": [{"min": 43.3576897, "max": 43.3636897}]}]}}`
- **Retrieved (UTC):** 2026-12-21T19:57:11Z
- **HTTP status:** 200
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0043_invoke.bin` · 13,325 bytes · `unknown`
- **SHA-256:** `2b966a4270bd8f289b5ec1ba0e51a66685daf6789ca2178300977185a5913794`
- **Excerpt from the raw response:** `{"n_observations": 34, "by_collection": {"HLSP": 25, "TESS": 9}}`
- **Interpretation (why this is evidence):** The MAST CAOM query lists archival observations associated with this sky position, grouped by mission (TESS, Kepler/K2, HST, JWST, GALEX, HLSP products, ...). It is a data-availability summary that tells an astronomer which facilities have looked at or near this host; it is not a detection and no data products are downloaded or analysed here.
- **Caveats:** Counts are observation-level CAOM rows, not unique targets or data products; no products are downloaded or analysed. Wide-field observations (e.g. TESS full-frame images) overlap a cone without being targeted at the position. Mast.Caom.Cone was unavailable (its single short probe on the first host failed) and the Mast.Caom.Filtered fallback was used for every host, so wide-field observations centred elsewhere (e.g. TESS full-frame images, PS1 skycells) are not counted.
- **Links:** <https://mast.stsci.edu/api/v0/invoke> · <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html>

### EV-HOST-0044 — Compiled host dossier catalog CSV: 10 host(s), 74 columns, one row per host, assembled from the NASA Exoplanet Archive sample and the Gaia DR3, Hipparcos-2, Legacy Survey DR10 and MAST evidence items cited in each row.

- **Source:** NASA Exoplanet Archive — NASA Exoplanet Archive, Caltech/IPAC (accessed via TAP)
- **Citations for this data/source:** [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- **Landing page:** <https://exoplanetarchive.ipac.caltech.edu/>
- **Query parameters:** `{"artifact": "artifacts/host_catalog.csv", "n_rows": 10, "columns": ["hostname", "planet", "ra", "dec", "sy_vmag", "pl_orbper_d", "pl_trandep_pct", "pl_trandep_ppm", "pl_trandur_h", "pl_rade_rearth", "st_rad_rsun", "st_teff_k", "discoverymethod", "disc_facility", "host_planets_transiting", "gaia_status", "gaia_source_id", "gaia_sep_arcsec", "gaia_g", "parallax", "parallax_error", "pmra", "pmdec", "bp_rp", "ruwe", "excess_noise", "excess_noise_sig", "ruwe_flag", "excess_noise_flag", "gaia_non_single_star", "gaia_n_in_cone", "nss_status", "nss_solution", "nss_solution_types", "nss_period_d", "nss_eccentricity", "nss_mass_ratio", "nss_significance", "hip_status", "hip_id", "hip_sep_arcsec", …`
- **Retrieved (UTC):** 2026-12-21T19:57:12Z
- **Raw response (byte-exact copy):** `runs/host_catalog/20261221T195353Z/evidence_raw/EV-HOST-0044_host_catalog.csv` · 14,701 bytes · `unknown`
- **SHA-256:** `3ad739fd4be885f9e1a05fed0120d5b6d1d2a0c6c838c11306739dba2315474a`
- **Excerpt from the raw response:** `hostname,planet,ra,dec,sy_vmag,pl_orbper_d,pl_trandep_pct,pl_trandep_ppm,pl_trandur_h,pl_rade_rearth,st_rad_rsun,st_teff_k,discoverymethod,disc_facility,host_planets_transiting,gaia_status,gaia_source_id,gaia_sep_arcsec,gaia_g,parallax,parallax_error,pmra,pmdec,bp_rp,ruwe,excess_noise,excess_noise_sig,ruwe_flag,excess_noise_flag,gaia_non_single_star,gaia_n_in_cone,nss_status,nss_solution,nss_solution_types,nss_period_d,nss_eccentricity,nss_mass_ratio,nss_significance,hip_status,hip_id,hip_sep_ar`
- **Interpretation (why this is evidence):** This is a derived data product, not an archive response: the CSV bytes are stored as evidence so the exact catalog table used in the report can be audited and re-hashed. Every cell traces back to the archive evidence items listed in the row's evidence_ids column.
- **Caveats:** Derived from a single snapshot of each archive; nested fields (links, service_status, mast_counts_by_collection, negative_ids, evidence_ids, host_planets_transiting, nss_solution_types) are compact JSON inside CSV cells. Nested neighbour/solution detail is kept only in artifacts/host_catalog.json.
- **Links:**
