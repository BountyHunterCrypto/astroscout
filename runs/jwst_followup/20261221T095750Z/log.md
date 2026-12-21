# Run log — JWST exoplanet atmosphere follow-up — the 4.3 μm CO2 band in the transmission spectrum of WASP-39 b (ERS programme 1366, NIRSpec PRISM)

- **Project:** `jwst_followup` · **Run directory:** `runs/jwst_followup/20261221T095750Z` · **Started (UTC):** 2026-12-21T09:57:50Z
## 0. Scientific question and context

**Question.** Does the public JWST NIRSpec PRISM transmission spectrum of the known hot Jupiter WASP-39 b show the 4.3 μm CO2 absorption band, and does a remove-one-gas model comparison prefer the atmosphere model that contains CO2?

This pipeline characterises the atmosphere of the known transiting planet WASP-39 b using the public data products of JWST Early Release Science programme 1366 archived on Zenodo (record 6959427, the data behind the 2023 Nature paper 'Identification of carbon dioxide in an exoplanet atmosphere'). It parses the four published reductions of the NIRSpec PRISM spectrum (EUREKA, FIREFLY, TIBERIUS, TSHIRT) and the published atmospheric model spectra, measures the 4.2-4.4 μm CO2 band depth against adjacent continuum windows (with negative controls), and compares the full ScCHIMERA model with a no-CO2 model using chi-square and BIC. This is atmospheric characterisation of an already-known planet, not a planet discovery, and the band-depth diagnostic is not a full atmospheric retrieval.

**Targets / inputs.**

- **planet:** WASP-39 b
- **host:** WASP-39
- **programme:** JWST ERS 1366
- **instrument:** NIRSpec PRISM
- **zenodo_record:** 6959427

**Data sources.**

- NASA Exoplanet Archive TAP (pscomppars)
- MAST CAOM API (JWST observations, proposal_id=1366)
- Zenodo record 6959427 API + archive JWST_ERS_1st_LOOK_PAPER_DATA.zip (375 KB)

**Why this matters (for astronomers).** WASP-39 b is a Saturn-mass hot Jupiter (P = 4.055 d) transiting a bright G8 star (V = 12.1). During transit, starlight filters through the planet's terminator atmosphere; molecules absorb at specific infrared wavelengths and make the planet look slightly larger, producing bumps in the transit depth (Rp/R*)^2 versus wavelength. CO2 has a strong fundamental asymmetric-stretch band at 4.3 μm. JWST's NIRSpec PRISM covers 0.6-5.3 μm in a single observation, and the 2023 ERS analysis reported the first unambiguous detection of CO2 in an exoplanet atmosphere from the 4.3 μm bump. JWST is a follow-up and characterisation facility: WASP-39 b was discovered by the ground-based SuperWASP survey.

> **Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds. <https://doi.org/10.1038/s41586-022-05269-w> <https://www.nature.com/articles/s41550-024-02292-x>

> **Transit depth units: (Rp/R*)^2 versus ppm.** Transmission spectra are commonly tabulated as (Rp/R*)^2, the wavelength-dependent ratio of planet to stellar area, or equivalently as transit depth in parts per million (1% = 10,000 ppm). For WASP-39 b, (Rp/R*)^2 is ~0.014 (1.4%, 14,000 ppm) in the optical and varies by hundreds of ppm across infrared absorption bands. The absolute level is set by the planet's radius at the reference pressure; the wavelength-dependent shape carries the atmospheric information. <https://zenodo.org/records/6959427>

> **The 4.3 micron CO2 absorption band.** CO2 has a strong fundamental asymmetric-stretch absorption band centred near 4.3 micron. In WASP-39 b's JWST NIRSpec PRISM spectrum the 4.3 micron region shows a clear bump in transit depth of several hundred ppm above the surrounding continuum, which is the basis of the 2023 Nature paper reporting the first unambiguous detection of CO2 in an exoplanet atmosphere. A 'remove-one-gas' model spectrum computed without CO2 (included in the Zenodo archive) provides a direct visual and statistical comparison. <https://doi.org/10.1038/s41586-022-05269-w> <https://zenodo.org/records/6959427>

> **Chi-square and BIC model comparison.** Given data points y_i with uncertainties sigma_i and a model m_i, chi-square = sum((y_i - m_i)^2 / sigma_i^2). The Bayesian Information Criterion BIC = chi-square + k ln(N) penalises model complexity (k parameters, N points). When comparing a full model with a model in which one gas has been removed (same number of parameters), a lower chi-square for the full model is evidence that the gas is required; AstroScout reports Delta chi-square = chi2(no-gas) - chi2(full) and the corresponding significance. This is a model-comparison diagnostic, not a full Bayesian retrieval. <https://zenodo.org/records/6959427>

> **JWST's role: follow-up, not discovery.** JWST has a small field of view and is heavily oversubscribed; it is not used to blindly search for transiting planets. Its exoplanet role is to characterise planets already found by surveys such as TESS, Kepler, WASP and K2 -- measuring transmission/emission spectra, phase curves and eclipse mapping. The AstroScout JWST pipeline therefore cross-matches a known planet and analyses its public JWST spectra rather than claiming new planet discoveries. <https://doi.org/10.1007/s11214-006-8315-7> <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>
## 1. Resolve WASP-39 b in the NASA Exoplanet Archive and establish its known-planet status

*Step key:* `resolve_target` · *UTC:* 2026-12-21T09:57:51Z

**Why (for astronomers).** Before touching any spectrum we establish what is already known about the target. The archive row gives the sky position, orbital period, stellar radius and temperature, and the archive transit depth and Rp/R*. It also documents that WASP-39 b was discovered from the ground by SuperWASP, which frames the JWST data as atmospheric follow-up of a known planet rather than a discovery.

**How.** One TAP/ADQL query to the Exoplanet Archive pscomppars table (one composite row per confirmed planet) selecting the planet, host, coordinates, period, depth, duration, radii, epoch, stellar parameters and discovery fields.

> **Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds. <https://doi.org/10.1038/s41586-022-05269-w> <https://www.nature.com/articles/s41550-024-02292-x>

> **Transit depth units: (Rp/R*)^2 versus ppm.** Transmission spectra are commonly tabulated as (Rp/R*)^2, the wavelength-dependent ratio of planet to stellar area, or equivalently as transit depth in parts per million (1% = 10,000 ppm). For WASP-39 b, (Rp/R*)^2 is ~0.014 (1.4%, 14,000 ppm) in the optical and varies by hundreds of ppm across infrared absorption bands. The absolute level is set by the planet's radius at the reference pressure; the wavelength-dependent shape carries the atmospheric information. <https://zenodo.org/records/6959427>

> **JWST's role: follow-up, not discovery.** JWST has a small field of view and is heavily oversubscribed; it is not used to blindly search for transiting planets. Its exoplanet role is to characterise planets already found by surveys such as TESS, Kepler, WASP and K2 -- measuring transmission/emission spectra, phase curves and eclipse mapping. The AstroScout JWST pipeline therefore cross-matches a known planet and analyses its public JWST spectra rather than claiming new planet discoveries. <https://doi.org/10.1007/s11214-006-8315-7> <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>

> **Cone searches and matching radii.** A cone search returns catalogue rows within an angular radius of a sky position. The radius must reflect the astrometric uncertainty of both catalogues, not be chosen to make a match appear: 1-2 arcsec is typical for matching a Gaia or Legacy Survey optical source to a star with a good position, while matching to a coarse catalogue (Hipparcos, ~1 mas-level formal but with epoch propagation over 25 yr) needs a few arcsec. AstroScout reports the actual angular separation for every match and never hides a mismatch behind the radius. <https://gea.esac.esa.int/archive/>

**Inputs.**

- **ADQL:** select pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag from pscomppars where pl_name='WASP-39 b'

**Result.**

- **planet:**
  - **pl_name:** WASP-39 b
  - **hostname:** WASP-39
  - **ra:** 217.327
  - **dec:** -3.4445
  - **pl_orbper:** 4.05529
  - **pl_trandep:** 2.34348
  - **pl_trandur:** 2.8032
  - **pl_rade:** 14.3363
  - **pl_ratror:** 0.1457
  - **pl_tranmid:** 2.45534e+06
  - **sy_pnum:** 1
  - **st_rad:** 0.939
  - **st_teff:** 5485
  - **disc_facility:** SuperWASP
  - **discoverymethod:** Transit
  - **sy_vmag:** 12.095
- **derived:**
  - **rp_over_rs_archive:** 0.1457
  - **(Rp/Rs)^2_from_pl_ratror:** 0.0212285
  - **(Rp/Rs)^2_from_pl_ratror_ppm:** 21228.5
  - **pl_trandep_ppm:** 23434.8
  - **stellar_radius_rsun:** 0.939
  - **stellar_teff_k:** 5485

**Interpretation.** WASP-39 b is a confirmed transiting giant planet (P = 4.0552941 d) around the bright star WASP-39 (V = 12.095 mag, Teff = 5485 K, R* = 0.939 R_sun), discovered by SuperWASP via the transit method. The archive Rp/R* = 0.1457 corresponds to (Rp/Rs)^2 = 0.02123 (21,228 ppm), and the composite transit depth is 2.3435 % (23,435 ppm). The PRISM spectrum's continuum level (~21,200-21,400 ppm) sits between these two literature values, as expected for a wavelength-dependent transit depth near the optical/IR radius ratio.

**Caveats & limitations.**

- pscomppars is a continuously updated literature composite; retrieval time is recorded in the evidence.
- pl_trandep (percent) and pl_ratror^2 need not be identical because they come from different fits/filters.
- This is a known planet: the pipeline does not claim a new planet discovery.

**Evidence & links.**

- [EV-JWST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json)
- <https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b>
## 2. List the JWST Early Release Science programme 1366 observations in MAST

*Step key:* `find_jwst_observations` · *UTC:* 2026-12-21T09:57:52Z

**Why (for astronomers).** MAST is the primary archive for JWST. Querying the CAOM observation index for proposal 1366 documents which JWST observations exist for WASP-39 b and the other ERS targets, and confirms that the NIRSpec PRISM observation behind the published transmission spectrum was actually taken under this programme. We deliberately avoid downloading the huge level-2 x1dints FITS products: the science-ready reduced spectra and models are distributed as a compact 375 KB Zenodo archive.

**How.** POST Mast.Caom.Filtered with obs_collection=JWST and proposal_id=1366, requesting obs_id, target_name, proposal_id, instrument_name, dataproduct_type, obs_collection, t_exptime and dataURL.

> **JWST's role: follow-up, not discovery.** JWST has a small field of view and is heavily oversubscribed; it is not used to blindly search for transiting planets. Its exoplanet role is to characterise planets already found by surveys such as TESS, Kepler, WASP and K2 -- measuring transmission/emission spectra, phase curves and eclipse mapping. The AstroScout JWST pipeline therefore cross-matches a known planet and analyses its public JWST spectra rather than claiming new planet discoveries. <https://doi.org/10.1007/s11214-006-8315-7> <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>

> **Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds. <https://doi.org/10.1038/s41586-022-05269-w> <https://www.nature.com/articles/s41550-024-02292-x>

**Inputs.**

- **service:** Mast.Caom.Filtered
- **format:** json
- **params:**
  - **columns:** obs_id,target_name,proposal_id,instrument_name,dataproduct_type,obs_collection,t_exptime,dataURL
  - **filters:**
| paramName | values |
| --- | --- |
| obs_collection | ["JWST"] |
| proposal_id | ["1366"] |

**Result.**

- **n_observations:** 20
- **by_instrument:**
  - **NIRCAM/GRISM:** 1
  - **NIRISS/SOSS:** 4
  - **NIRSPEC/SLIT:** 6
  - **MIRI/SLITLESS:** 1
  - **NIRCAM/IMAGE:** 8
- **by_target:**
  - **WASP-39:** 17
  - **WASP-18:** 2
  - **WASP-43:** 1
- **wasp39_nirspec_prism:**
  - {"proposal_id": "1366", "obs_collection": "JWST", "dataproduct_type": "timeseries", "instrument_name": "NIRSPEC/SLIT", "t_exptime": 97248.8, "dataURL": "mast:JWST/product/jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512_x1dints.fits", "target_name": "WASP-39", "obs_id": "jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512"}
- **observations:**
| obs_id | target_name | instrument_name | t_exptime_s | dataproduct_type | dataURL |
| --- | --- | --- | --- | --- | --- |
| jw01366-o002_t001_nircam_f322w2-grismr-subgrism256 | WASP-39 | NIRCAM/GRISM | 29080.4 | timeseries | mast:JWST/product/jw01366-o002_t001_nircam_f322w2-grismr-subgrism256_x1dints.fits |
| jw01366021001_04102_00001-seg001_nis | WASP-18 | NIRISS/SOSS | 99.63 | timeseries | mast:JWST/product/jw01366021001_04102_00001-seg001_nis_rateints.fits |
| jw01366001001_04102_00001-seg001_nis | WASP-39 | NIRISS/SOSS | 494.46 | timeseries | mast:JWST/product/jw01366001001_04102_00001-seg001_nis_rateints.fits |
| jw01366-o003_t001_nirspec_f290lp-g395h-s1600a1-sub2048 | WASP-39 | NIRSPEC/SLIT | 176161 | timeseries | mast:JWST/product/jw01366-o003_t001_nirspec_f290lp-g395h-s1600a1-sub2048_x1dints.fits |
| jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512 | WASP-39 | NIRSPEC/SLIT | 97248.8 | timeseries | mast:JWST/product/jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512_x1dints.fits |
| jw01366004001_04101_00001-seg002_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg002_nrs2_rateints.fits |
| jw01366004001_04101_00001-seg001_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg001_nrs2_rateints.fits |
| jw01366004001_04101_00001-seg003_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg003_nrs2_rateints.fits |
| jw01366004001_04101_00001-seg004_nrs2 | WASP-39 | NIRSPEC/SLIT | 24312.2 | timeseries | mast:JWST/product/jw01366004001_04101_00001-seg004_nrs2_rateints.fits |
| jw01366-o001_t001_niriss_clear-gr700xd-substrip256 | WASP-39 | NIRISS/SOSS | 106210 | timeseries | mast:JWST/product/jw01366-o001_t001_niriss_clear-gr700xd-substrip256_x1dints.fits |
| jw01366-o021_t003_niriss_clear-gr700xd-substrip96 | WASP-18 | NIRISS/SOSS | 108397 | timeseries | mast:JWST/product/jw01366-o021_t003_niriss_clear-gr700xd-substrip96_x1dints.fits |
| jw01366-o011_t002_miri_p750l-slitlessprism | WASP-43 | MIRI/SLITLESS | 952708 | timeseries | mast:JWST/product/jw01366-o011_t002_miri_p750l-slitlessprism_x1dints.fits |
| jw01366002001_04103_00001-seg003_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg003_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg002_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg002_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg001_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg001_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg004_nrca1 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg004_nrca1_rateints.fits |
| jw01366002001_04103_00001-seg002_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg002_nrca3_rateints.fits |
| jw01366002001_04103_00001-seg001_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg001_nrca3_rateints.fits |
| jw01366002001_04103_00001-seg003_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg003_nrca3_rateints.fits |
| jw01366002001_04103_00001-seg004_nrca3 | WASP-39 | NIRCAM/IMAGE | 29080.4 | timeseries | mast:JWST/product/jw01366002001_04103_00001-seg004_nrca3_rateints.fits |

**Interpretation.** 20 JWST CAOM rows are returned for proposal 1366, covering 3 targets (WASP-18, WASP-39, WASP-43) and 5 instrument/mode combinations. WASP-39 b was observed with NIRISS/SOSS, NIRCam/GRISM, NIRSpec/G395H and NIRSpec/PRISM. The NIRSpec PRISM row `jw01366-o004_t001_nirspec_clear-prism-s1600a1-sub512` has t_exptime = 97248.8 s (four 24,312.2 s segments). This is the observation reduced by the four pipelines in Zenodo 6959427 and analysed below.

**Caveats & limitations.**

- CAOM rows include multiple segment-level files for a single observation and targets other than WASP-39 b.
- No FITS products were downloaded: the raw x1dints files are 100+ MB each, and the published reduced spectra are used instead.
- MAST listings change as programmes are re-processed; the retrieval timestamp is stored with the evidence.

**Evidence & links.**

- [EV-JWST-0002](https://mast.stsci.edu/api/v0/invoke)
- <https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=JWST%20program%201366>
## 3. Fetch and verify the Zenodo 6959427 record metadata

*Step key:* `fetch_zenodo_record` · *UTC:* 2026-12-21T09:57:53Z

**Why (for astronomers).** The reduced transmission spectra and model spectra behind the 2023 Nature CO2 paper are published as a Zenodo archive. Reading the record metadata first gives the canonical DOI, the expected file name, size and MD5 checksum, so the download can be verified byte-for-byte and the analysis traced to a specific archived dataset.

**How.** GET https://zenodo.org/api/records/6959427 and read metadata.title, doi and files[] (key, size, checksum).

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **url:** https://zenodo.org/api/records/6959427

**Result.**

- **title:** Data & model products from "Identification of carbon dioxide in an exoplanet atmosphere"
- **doi:** 10.5281/zenodo.6959427
- **publication_date:** 2022-08-03
- **record_url:** https://zenodo.org/records/6959427
- **file:**
  - **key:** JWST_ERS_1st_LOOK_PAPER_DATA.zip
  - **size:** 375091
  - **checksum:** md5:578368eb0c86014462f109d1e8699693
- **metadata_matches_expected:** True

**Interpretation.** The record is titled 'Data & model products from "Identification of carbon dioxide in an exoplanet atmosphere"' (DOI 10.5281/zenodo.6959427). It contains one file, JWST_ERS_1st_LOOK_PAPER_DATA.zip, of 375091 bytes with MD5 578368eb0c86014462f109d1e8699693. The record metadata matches the expected size and checksum, so we proceed to download the archive.

**Caveats & limitations.**

- The record metadata is a claim by the depositor; the checksum is verified against the actual downloaded bytes in the next step.
- Zenodo API responses can change if the record is versioned; the raw JSON is preserved as evidence.

**Evidence & links.**

- [EV-JWST-0003](https://zenodo.org/api/records/6959427)
## 4. Download the Zenodo archive and verify its MD5 and SHA-256 checksums

*Step key:* `download_zenodo_archive` · *UTC:* 2026-12-21T09:57:54Z

**Why (for astronomers).** Cryptographic verification ensures the analysis runs on the exact archived bytes that accompany the published paper. Recording both the Zenodo-declared MD5 and our own SHA-256 lets any reader re-check the archive independently.

**How.** GET https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content (timeout 120 s), compute MD5 and SHA-256, compare with the record metadata, then list zip entries ignoring __MACOSX/, ._* and .DS_Store junk.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Inputs.**

- **url:** https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content
- **expected_md5:** 578368eb0c86014462f109d1e8699693
- **expected_size:** 375091

**Result.**

- **size_bytes:** 375091
- **md5:** 578368eb0c86014462f109d1e8699693
- **md5_expected:** 578368eb0c86014462f109d1e8699693
- **md5_verified:** True
- **sha256:** 5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb
- **n_entries_total:** 42
- **n_entries_used_or_real:** 16
- **entries:**
| name | size | ignored |
| --- | --- | --- |
| ZENODO/ | 0 | True |
| __MACOSX/._ZENODO | 178 | True |
| ZENODO/.DS_Store | 8196 | True |
| __MACOSX/ZENODO/._.DS_Store | 120 | True |
| ZENODO/data-behind-figure1.csv | 893036 | False |
| __MACOSX/ZENODO/._data-behind-figure1.csv | 369 | True |
| ZENODO/MODEL_FITS/ | 0 | True |
| __MACOSX/ZENODO/._MODEL_FITS | 178 | True |
| ZENODO/README | 548 | False |
| __MACOSX/ZENODO/._README | 234 | True |
| ZENODO/TRANSMISSION_SPECTRA_DATA/ | 0 | True |
| __MACOSX/ZENODO/._TRANSMISSION_SPECTRA_DATA | 178 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO2.txt | 4778 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL_noCO2.txt | 178 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2O.txt | 4778 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL_noH2O.txt | 178 | True |
| ZENODO/MODEL_FITS/.DS_Store | 6148 | True |
| __MACOSX/ZENODO/MODEL_FITS/._.DS_Store | 120 | True |
| ZENODO/MODEL_FITS/PICASO_MODEL.txt | 4901 | False |
| __MACOSX/ZENODO/MODEL_FITS/._PICASO_MODEL.txt | 442 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCloud.txt | 4778 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL_noCloud.txt | 178 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCH4.txt | 4778 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL_noCH4.txt | 178 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL.txt | 10985 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL.txt | 442 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO.txt | 4778 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL_noCO.txt | 178 | True |
| ZENODO/MODEL_FITS/PHOENIX_MODEL.txt | 4151 | False |
| __MACOSX/ZENODO/MODEL_FITS/._PHOENIX_MODEL.txt | 285 | True |
| ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2S.txt | 4778 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ScCHIMERA_MODEL_noH2S.txt | 178 | True |
| ZENODO/MODEL_FITS/ATMO_MODEL.txt | 3451 | False |
| __MACOSX/ZENODO/MODEL_FITS/._ATMO_MODEL.txt | 442 | True |
| ZENODO/TRANSMISSION_SPECTRA_DATA/TIBERIUS_REDUCTION.txt | 7357 | False |
| __MACOSX/ZENODO/TRANSMISSION_SPECTRA_DATA/._TIBERIUS_REDUCTION.txt | 442 | True |
| ZENODO/TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt | 10653 | False |
| __MACOSX/ZENODO/TRANSMISSION_SPECTRA_DATA/._EUREKA_REDUCTION.txt | 442 | True |
| ZENODO/TRANSMISSION_SPECTRA_DATA/FIREFLY_REDUCTION.txt | 7833 | False |
| __MACOSX/ZENODO/TRANSMISSION_SPECTRA_DATA/._FIREFLY_REDUCTION.txt | 285 | True |
| ZENODO/TRANSMISSION_SPECTRA_DATA/TSHIRT_REDUCTION.txt | 2015 | False |
| __MACOSX/ZENODO/TRANSMISSION_SPECTRA_DATA/._TSHIRT_REDUCTION.txt | 285 | True |

**Interpretation.** The downloaded archive is 375,091 bytes with MD5 578368eb0c86014462f109d1e8699693 (matches the Zenodo record) and SHA-256 5f69e0279885104b49593aea7523903118895a0dadaaff47a5f6a1beda82f7fb. After ignoring macOS resource-fork and .DS_Store entries it contains 16 real files: README, data-behind-figure1.csv, four reductions under TRANSMISSION_SPECTRA_DATA/ and ten model spectra under MODEL_FITS/. The archive is tiny (375 KB), which is why it can be hashed and stored byte-exact in the evidence register.

**Caveats & limitations.**

- Checksums prove integrity and identity, not scientific correctness; the reductions still carry the usual reduction-systematics caveats.
- data-behind-figure1.csv (the light curves behind the paper's Figure 1) is in the archive but not used in this transmission-spectrum analysis.

**Evidence & links.**

- [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
## 5. Extract and parse the four published reductions and ten atmospheric model spectra

*Step key:* `extract_and_parse_spectra_models` · *UTC:* 2026-12-21T09:57:54Z

**Why (for astronomers).** The Zenodo archive is the observational and theoretical material for the analysis. Parsing it explicitly establishes the units (microns and absolute (Rp/Rs)^2), the wavelength coverage and number of points of each reduction, and the column layouts, before any band depth or chi-square is computed. Each extracted file is stored byte-exact as evidence so the numbers can be reproduced from the evidence directory alone.

**How.** Extract README, the four TRANSMISSION_SPECTRA_DATA files and the ten MODEL_FITS files to artifacts/extracted/. Parse reductions with format-aware parsers (EUREKA ECSV header; FIREFLY whitespace table; TIBERIUS comment header with bad-pixel flag; TSHIRT tab-separated table) and models as two-column (wavelength, depth) tables, capturing header metadata such as the published Chi_sq/N.

> **Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds. <https://doi.org/10.1038/s41586-022-05269-w> <https://www.nature.com/articles/s41550-024-02292-x>

> **Transit depth units: (Rp/R*)^2 versus ppm.** Transmission spectra are commonly tabulated as (Rp/R*)^2, the wavelength-dependent ratio of planet to stellar area, or equivalently as transit depth in parts per million (1% = 10,000 ppm). For WASP-39 b, (Rp/R*)^2 is ~0.014 (1.4%, 14,000 ppm) in the optical and varies by hundreds of ppm across infrared absorption bands. The absolute level is set by the planet's radius at the reference pressure; the wavelength-dependent shape carries the atmospheric information. <https://zenodo.org/records/6959427>

**Inputs.**

- **archive:** JWST_ERS_1st_LOOK_PAPER_DATA.zip
- **zip_entries_used:**
  - ZENODO/README
  - ZENODO/TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt
  - ZENODO/TRANSMISSION_SPECTRA_DATA/FIREFLY_REDUCTION.txt
  - ZENODO/TRANSMISSION_SPECTRA_DATA/TIBERIUS_REDUCTION.txt
  - ZENODO/TRANSMISSION_SPECTRA_DATA/TSHIRT_REDUCTION.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO2.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2O.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCO.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCH4.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noH2S.txt
  - ZENODO/MODEL_FITS/ScCHIMERA_MODEL_noCloud.txt
  - ZENODO/MODEL_FITS/PICASO_MODEL.txt
  - ZENODO/MODEL_FITS/ATMO_MODEL.txt
  - ZENODO/MODEL_FITS/PHOENIX_MODEL.txt

**Result.**

- **readme_excerpt:** Contains the files to recreate the main text figures. 

TRANSMISSION_SPECTRA_DATA contains the data from each reduction.  

MODEL_FITS contains the best fitting model spectra from each of the four model grids described in the manuscript.
It also contains the "remove one gas at a time" spectra to recreate the top panel of Figure 3.

Wavelength units for the above files are in microns, transit depth is in "absolute" (Rp/Rs)^2 (e.g., not ppm nor percent).

The CSV file contains the data necessary to reproduce the lightcurves shown in Figure 1.
- **spectra:**
  - ["EUREKA", "eureka_ecsv", "3.0085-5.2880", 94, 0, "18ab790d131d", "EV-JWST-0006"]
  - ["FIREFLY", "firefly", "3.0139-5.5476", 95, 0, "83e5e45d5867", "EV-JWST-0007"]
  - ["TIBERIUS", "tiberius", "3.0007-5.3405", 225, 18, "1025b98443d8", "EV-JWST-0008"]
  - ["TSHIRT", "tshirt", "3.0170-5.4650", 67, 0, "5b789c655820", "EV-JWST-0009"]
- **models:**
  - ["ScCHIMERA full", 217, "2.8047-6.6431", 1.29, "redist=full, Metallicity = 10 solar ([M/H]=+1 dex) , C/O= 0.35, log(K_cld)=-2.15 cm2/g , C", "EV-JWST-0010"]
  - ["ScCHIMERA no-CO2", 95, "3.0139-5.5476", "n/a", "wl [um]           Depth", "EV-JWST-0011"]
  - ["ScCHIMERA no-H2O", 95, "3.0139-5.5476", "n/a", "wl [um]           Depth", "EV-JWST-0012"]
  - ["ScCHIMERA no-CO", 95, "3.0139-5.5476", "n/a", "wl [um]           Depth", "EV-JWST-0013"]
  - ["ScCHIMERA no-CH4", 95, "3.0139-5.5476", "n/a", "wl [um]           Depth", "EV-JWST-0014"]
  - ["ScCHIMERA no-H2S", 95, "3.0139-5.5476", "n/a", "wl [um]           Depth", "EV-JWST-0015"]
  - ["ScCHIMERA no-cloud", 95, "3.0139-5.5476", "n/a", "wl [um]           Depth", "EV-JWST-0016"]
  - ["PICASO", 95, "3.0139-5.5476", 1.34, "redist=full, Metallicity = 10 solar , C/O= 0.5xsolar, fsed=0.6, log(kzz) = 9 (cgs) , Chi_s", "EV-JWST-0017"]
  - ["ATMO", 95, "3.0139-5.5476", 1.39, "redist=0.75, Metallicity = 10 solar , C/O= 0.7, haze factor=10, cloud factor=5 , Chi_sq/N ", "EV-JWST-0018"]
  - ["PHOENIX", 93, "3.0139-5.3222", 1.3158494393693982, "Transit Spectrum (binned to PRISM Firefly obs, trimmed at 3.0 microns and last two data po", "EV-JWST-0019"]

**Interpretation.** All four reductions cover the NIRSpec PRISM range: EUREKA 3.008-5.288 um with 94 points; FIREFLY 3.014-5.548 um with 95 points; TIBERIUS 3.001-5.340 um with 225 points (18 bad-pixel-flagged points excluded); TSHIRT 3.017-5.465 um with 67 points. EUREKA (94 points), FIREFLY (95), TIBERIUS (225 good of 243) and TSHIRT (67) are on different wavelength grids. The model files are on two grids: ScCHIMERA full covers 2.805-6.643 um with 217 points, while the remove-one-gas models, PICASO and ATMO are tabulated on the 95-point FIREFLY grid (3.014-5.548 um); PHOENIX has 93 points (to 5.322 um). The ScCHIMERA header quotes Chi_sq/N = 1.29, which we use below as a validation of the parsing and interpolation.

**Caveats & limitations.**

- TIBERIUS has 18 points flagged as bad pixel columns (including two inside the 4.2-4.4 um band); they are excluded from all TIBERIUS metrics.
- EUREKA's file is an ECSV table with asymmetric errors and all-NaN eclipse-depth columns; only wavelength, tr_depth and the symmetrised error are used.
- FIREFLY's last wavelength bin is very wide (0.327 um, centred at 5.548 um); it is retained because the published models are tabulated on the same grid.
- The PHOENIX file header says 'Wavelength (Angstrom)' but its values (3.014-5.322) lie exactly on the micron FIREFLY grid; we treat them as microns.
- data-behind-figure1.csv (light curves behind Fig. 1) is present in the archive but not used or extracted here.

**Evidence & links.**

- [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0005](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0006](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0007](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0008](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0009](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0010](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0011](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0012](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0013](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0014](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0015](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0016](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0017](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0018](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0019](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
## 6. Measure the 4.2-4.4 μm CO2 band depth against adjacent continuum windows, with negative controls

*Step key:* `measure_band_depths` · *UTC:* 2026-12-21T09:57:54Z

**Why (for astronomers).** The 4.3 μm CO2 feature is a bump in transit depth: the planet blocks slightly more starlight inside the band because CO2 absorbs there. The simplest robust diagnostic is therefore the inverse-variance weighted mean depth inside 4.2-4.4 μm minus the weighted mean of continuum windows on either side (3.9-4.1 and 4.5-4.7 μm), with propagated errors. Repeating the same measurement in two control windows (a smooth long-wavelength region at 4.95-5.15 μm and a featureless short-wavelength window at 3.50-3.70 μm) tests that the method does not return a positive 'band' everywhere.

**How.** For each reduction on its native wavelength grid: weighted mean depth in each window with weights 1/sigma^2; continuum = inverse-variance weighted combination of the blue and red window means; Delta = band - continuum; sigma_Delta = quadrature sum of band and continuum errors. For the combined spectrum, all four reductions are linearly interpolated onto the 95-point FIREFLY grid and combined with inverse-variance weights; the reported combined error is the weighted mean of the individual sigmas (no 1/sqrt(N) gain, because the reductions share the same data). The formal independent error is also shown to make the correlation caveat explicit.

> **Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds. <https://doi.org/10.1038/s41586-022-05269-w> <https://www.nature.com/articles/s41550-024-02292-x>

> **Transit depth units: (Rp/R*)^2 versus ppm.** Transmission spectra are commonly tabulated as (Rp/R*)^2, the wavelength-dependent ratio of planet to stellar area, or equivalently as transit depth in parts per million (1% = 10,000 ppm). For WASP-39 b, (Rp/R*)^2 is ~0.014 (1.4%, 14,000 ppm) in the optical and varies by hundreds of ppm across infrared absorption bands. The absolute level is set by the planet's radius at the reference pressure; the wavelength-dependent shape carries the atmospheric information. <https://zenodo.org/records/6959427>

> **The 4.3 micron CO2 absorption band.** CO2 has a strong fundamental asymmetric-stretch absorption band centred near 4.3 micron. In WASP-39 b's JWST NIRSpec PRISM spectrum the 4.3 micron region shows a clear bump in transit depth of several hundred ppm above the surrounding continuum, which is the basis of the 2023 Nature paper reporting the first unambiguous detection of CO2 in an exoplanet atmosphere. A 'remove-one-gas' model spectrum computed without CO2 (included in the Zenodo archive) provides a direct visual and statistical comparison. <https://doi.org/10.1038/s41586-022-05269-w> <https://zenodo.org/records/6959427>

**Inputs.**

- **common_grid:**
  - **source:** FIREFLY
  - **n_points:** 95
  - **wave_min:** 3.01386
  - **wave_max:** 5.54762
- **CO2_band_um:**
  - 4.2
  - 4.4
- **CO2_blue_continuum_um:**
  - 3.9
  - 4.1
- **CO2_red_continuum_um:**
  - 4.5
  - 4.7
- **control_long:**
  - **band:**
    - 4.95
    - 5.15
  - **blue:**
    - 4.75
    - 4.9
  - **red:**
    - 5.18
    - 5.28
- **control_flat:**
  - **band:**
    - 3.5
    - 3.7
  - **blue:**
    - 3.3
    - 3.45
  - **red:**
    - 3.75
    - 3.9

**Result.**

- **co2_band_metric_rows:**
  - ["EUREKA", "22,344", "21,320", "1,024", "52", "+19.68", "9/17"]
  - ["FIREFLY", "22,400", "21,369", "1,032", "57", "+17.98", "7/18"]
  - ["TIBERIUS", "22,376", "21,325", "1,052", "67", "+15.78", "19/36"]
  - ["TSHIRT", "22,276", "21,356", "920", "64", "+14.27", "6/11"]
  - ["Combined (conservative correlated error)", "22,365", "21,331", "1,035", "61", "+17.04", "7/18"]
  - ["Combined (formal independent-reduction error)", "22,365", "21,329", "1,036", "31", "+33.25", "7/18"]
- **co2_columns:**
  - Dataset
  - Band mean (ppm)
  - Continuum (ppm)
  - Delta depth (ppm)
  - Delta err (ppm)
  - Sigma
  - N band/cont
- **control_rows:**
  - ["EUREKA", "-68.3 +/- 78.7", "-0.87", "+33.4 +/- 44.0", "+0.76"]
  - ["FIREFLY", "-65.2 +/- 87.4", "-0.75", "+20.2 +/- 44.0", "+0.46"]
  - ["TIBERIUS", "-22.5 +/- 103.2", "-0.22", "+70.5 +/- 44.3", "+1.59"]
  - ["TSHIRT", "-166.8 +/- 98.4", "-1.70", "+92.1 +/- 56.4", "+1.63"]
  - ["Combined (conservative)", "-90.7 +/- 97.6", "-0.93", "+61.7 +/- 43.9", "+1.41"]
- **control_columns:**
  - Dataset
  - Control 4.95-5.15 um Delta (ppm)
  - Sigma
  - Control 3.50-3.70 um Delta (ppm)
  - Sigma

**Interpretation.** Every reduction shows a large, highly significant excess depth in the CO2 band: EUREKA +1024 +/- 52 ppm (19.7 sigma); FIREFLY +1032 +/- 57 ppm (18.0 sigma); TIBERIUS +1052 +/- 67 ppm (15.8 sigma); TSHIRT +920 +/- 64 ppm (14.3 sigma). The combined spectrum gives +1035 +/- 61 ppm (17.0 sigma) with the conservative correlated error, and +1036 +/- 31 ppm (33.3 sigma) if the reductions are (incorrectly) treated as independent. The mean band depth is ~22,365 ppm versus a continuum of ~21,331 ppm, an excess of about 1,000 ppm (1 % relative depth, i.e. the planet's effective radius is ~0.5 % larger in the band). By contrast, the negative controls are consistent with zero: the long-wavelength control gives -91 +/- 98 ppm (-0.93 sigma) and the short-wavelength featureless control gives +62 +/- 44 ppm (+1.41 sigma), with no individual reduction exceeding |1.7| sigma in either control. The band is detected at 14-20 sigma per reduction and the controls are null, so the method is not trivially positive.

**Caveats & limitations.**

- The band-depth metric is a simple window diagnostic, not a retrieval: it measures the average excess inside 4.2-4.4 um relative to two chosen continuum windows and does not separate CO2 from overlapping absorbers.
- The red continuum window (4.5-4.7 um) contains the red wing of CO absorption, raising the continuum to ~21,620 ppm (vs ~21,190 ppm blue), which makes the CO2 excess estimate conservative.
- The combined formal error (treating reductions as independent) is optimistic because all four reductions analyse the same JWST data; the conservative correlated error is used as the headline combined value.
- Linear interpolation of EUREKA, TIBERIUS and TSHIRT onto the FIREFLY grid introduces small interpolation errors; per-reduction metrics are computed on the native grids so they do not depend on interpolation.
- TIBERIUS's 18 bad-pixel-flagged points are excluded; the EUREKA error is the average of its asymmetric errors.

**Evidence & links.**

- [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0006](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0007](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0008](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0009](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
## 7. Compare the full atmosphere model with no-CO2 and other remove-one-gas models (chi2, Delta chi2, BIC)

*Step key:* `compare_models` · *UTC:* 2026-12-21T09:57:54Z

**Why (for astronomers).** A band-depth excess could in principle be produced by an overlapping absorber or a continuum mismatch. The Zenodo archive includes published 'remove one gas at a time' spectra computed with the same ScCHIMERA framework. If CO2 is responsible for the 4.3 μm bump, the full model should fit the data much better than the no-CO2 model inside a window around the band. Chi-square quantifies the fit; with the same number of free parameters (k = 0, since the published models are fixed predictions) Delta chi2 = chi2(no-CO2) - chi2(full) and Delta BIC = Delta chi2, and sqrt(Delta chi2) is the equivalent Gaussian significance.

**How.** Primary comparison on the FIREFLY reduction, because the remove-one-gas models are tabulated on the FIREFLY wavelength grid (95 points, 3.014-5.548 um) and its uncertainties are realistic. The full ScCHIMERA model (native 2.805-6.643 um grid) is linearly interpolated onto the FIREFLY grid. chi2 = sum(((data - model)/sigma)^2) is evaluated in the CO2 window 3.7-4.9 um (N = 51) and over the full range 3.0-5.6 um (N = 95 for all models except PHOENIX, N = 93). The same full-vs-no-CO2 comparison is repeated on each reduction and on the combined spectrum as a cross-check, and the PHOENIX model is tested for a constant vertical offset.

> **Chi-square and BIC model comparison.** Given data points y_i with uncertainties sigma_i and a model m_i, chi-square = sum((y_i - m_i)^2 / sigma_i^2). The Bayesian Information Criterion BIC = chi-square + k ln(N) penalises model complexity (k parameters, N points). When comparing a full model with a model in which one gas has been removed (same number of parameters), a lower chi-square for the full model is evidence that the gas is required; AstroScout reports Delta chi-square = chi2(no-gas) - chi2(full) and the corresponding significance. This is a model-comparison diagnostic, not a full Bayesian retrieval. <https://zenodo.org/records/6959427>

> **The 4.3 micron CO2 absorption band.** CO2 has a strong fundamental asymmetric-stretch absorption band centred near 4.3 micron. In WASP-39 b's JWST NIRSpec PRISM spectrum the 4.3 micron region shows a clear bump in transit depth of several hundred ppm above the surrounding continuum, which is the basis of the 2023 Nature paper reporting the first unambiguous detection of CO2 in an exoplanet atmosphere. A 'remove-one-gas' model spectrum computed without CO2 (included in the Zenodo archive) provides a direct visual and statistical comparison. <https://doi.org/10.1038/s41586-022-05269-w> <https://zenodo.org/records/6959427>

> **Transmission spectroscopy.** During a transit, starlight filters through the planet's terminator atmosphere. At wavelengths where atmospheric gases absorb, the planet appears slightly larger and the transit is deeper. Plotting the measured transit depth (often expressed as (Rp/R*)^2 or transit depth in ppm) against wavelength yields a transmission spectrum whose peaks are absorption features of H2O, CO2, CO, SO2, Na, K and CH4. JWST's infrared sensitivity and stability make it the premier facility for this measurement, but interpreting abundances requires atmospheric retrievals and careful treatment of stellar contamination and clouds. <https://doi.org/10.1038/s41586-022-05269-w> <https://www.nature.com/articles/s41550-024-02292-x>

**Inputs.**

- **data:** FIREFLY reduction (95 points, 3.0139-5.5476 um)
- **window_um:**
  - 3.7
  - 4.9
- **full_range_um:**
  - 3
  - 5.6
- **reference_model:** ScCHIMERA_MODEL (full)
- **k_free_parameters:** 0
- **models:**
  - **ScCHIMERA_MODEL:**
    - **n_points:** 217
    - **wave_min:** 2.80473
    - **wave_max:** 6.64312
  - **ScCHIMERA_MODEL_noCO2:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **ScCHIMERA_MODEL_noH2O:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **ScCHIMERA_MODEL_noCO:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **ScCHIMERA_MODEL_noCH4:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **ScCHIMERA_MODEL_noH2S:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **ScCHIMERA_MODEL_noCloud:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **PICASO_MODEL:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **ATMO_MODEL:**
    - **n_points:** 95
    - **wave_min:** 3.01386
    - **wave_max:** 5.54762
  - **PHOENIX_MODEL:**
    - **n_points:** 93
    - **wave_min:** 3.01386
    - **wave_max:** 5.32225

**Result.**

- **window_3.7_4.9:**
  - **n_points:** 51
  - **columns:**
    - Model
    - chi2
    - chi2/N
    - Delta chi2 vs full
    - sqrt(Delta chi2) [sigma]
    - Delta BIC vs full
    - N
  - **rows:**
    - ["ScCHIMERA full", "85.02", "1.67", "+0.00", "0.00", "+0.00", 51]
    - ["ScCHIMERA no-CO2", "873.24", "17.12", "+788.22", "28.08", "+788.22", 51]
    - ["ScCHIMERA no-H2O", "141.70", "2.78", "+56.68", "7.53", "+56.68", 51]
    - ["ScCHIMERA no-CO", "99.71", "1.96", "+14.69", "3.83", "+14.69", 51]
    - ["ScCHIMERA no-CH4", "90.99", "1.78", "+5.96", "2.44", "+5.96", 51]
    - ["ScCHIMERA no-H2S", "112.64", "2.21", "+27.61", "5.25", "+27.61", 51]
    - ["ScCHIMERA no-cloud", "343.63", "6.74", "+258.60", "16.08", "+258.60", 51]
    - ["PICASO", "85.28", "1.67", "+0.26", "0.51", "+0.26", 51]
    - ["ATMO", "85.38", "1.67", "+0.36", "0.60", "+0.36", 51]
    - ["PHOENIX", "962.19", "18.87", "+877.17", "29.62", "+877.17", 51]
- **full_range_3.0_5.6:**
  - **columns:**
    - Model
    - chi2
    - chi2/N
    - Delta chi2 vs full
    - N
  - **rows:**
    - ["ScCHIMERA full", "122.60", "1.29", "+0.00", 95]
    - ["ScCHIMERA no-CO2", "911.66", "9.60", "+789.05", 95]
    - ["ScCHIMERA no-H2O", "927.43", "9.76", "+804.82", 95]
    - ["ScCHIMERA no-CO", "140.07", "1.47", "+17.46", 95]
    - ["ScCHIMERA no-CH4", "128.88", "1.36", "+6.27", 95]
    - ["ScCHIMERA no-H2S", "164.96", "1.74", "+42.35", 95]
    - ["ScCHIMERA no-cloud", "599.35", "6.31", "+476.75", 95]
    - ["PICASO", "126.18", "1.33", "+3.58", 95]
    - ["ATMO", "130.44", "1.39", "+7.84", 94]
    - ["PHOENIX", "2440.94", "26.25", "+2318.34", 93]
- **cross_check_reductions_window_3.7_4.9:**
  - **columns:**
    - Dataset
    - N
    - chi2 full
    - chi2 no-CO2
    - Delta chi2
    - sqrt(Delta chi2) [sigma]
  - **rows:**
    - ["EUREKA", 51, "99.96", "793.13", "693.17", "26.33"]
    - ["FIREFLY", 51, "85.02", "873.24", "788.22", "28.08"]
    - ["TIBERIUS", 51, "51.24", "265.01", "213.76", "14.62"]
    - ["TSHIRT", 51, "124.14", "797.09", "672.95", "25.94"]
    - ["Combined (conservative correlated error)", 51, "73.80", "699.21", "625.41", "25.01"]
    - ["Combined (formal independent-reduction error)", 51, "281.07", "2649.18", "2368.11", "48.66"]
- **phoenix_offset_check:**
  - **n_points:** 93
  - **offset:** -0.000571662
  - **offset_ppm:** -571.662
  - **chi2_raw:** 2440.94
  - **chi2_red_raw:** 26.2467
  - **chi2_offset_corrected:** 122.345
  - **chi2_red_offset_corrected:** 1.31554
- **header_validation:**
| model | header_chi2_per_point | recomputed_chi2_per_point | n_points |
| --- | --- | --- | --- |
| ScCHIMERA full | 1.29 | 1.29056 | 95 |
| PICASO | 1.34 | 1.32825 | 95 |
| ATMO | 1.39 | 1.38768 | 94 |

**Interpretation.** In the 3.7-4.9 μm window (N = 51, FIREFLY), the full ScCHIMERA model gives chi2 = 85.02 (chi2/N = 1.67) while the no-CO2 model gives chi2 = 873.24 (chi2/N = 17.12). Thus Delta chi2 = chi2(no-CO2) - chi2(full) = 788.22, equivalent to 28.1 sigma for equal-complexity models, and Delta BIC = 788.22 in favour of the full model. Over the full PRISM range (N = 95) the same comparison gives chi2 = 122.60 (chi2/N = 1.291, reproducing the published header value 1.29) versus 911.66 for no-CO2: Delta chi2 = 789.05. The result is not driven by one reduction: every reduction gives Delta chi2 between 213.8 and 788.2 in the same window. The comparison is also specific: removing H2O changes chi2 only from 85.0 to 141.7 (Delta chi2 = 56.7) inside the CO2 window, whereas over the full range no-H2O is catastrophic (chi2 = 927.4, Delta chi2 = 804.8), showing that the 4.3 μm bump is CO2-specific while H2O shapes the rest of the PRISM spectrum. Removing clouds raises chi2 to 343.6 (Delta chi2 = 258.6) in the window; removing CO, CH4 and H2S gives much smaller penalties (14.7, 6.0, 27.6). The independent PICASO (85.28) and ATMO (85.38) models fit the window almost as well as the full ScCHIMERA model (85.02), so the CO2 detection does not depend on one model grid. The PHOENIX model is tabulated -572 ppm above the FIREFLY data; after adding that constant offset its chi2 falls from 2440.9 to 122.35 (chi2/N = 1.316, matching its header), so it is not directly ranked without a zero-point correction.

**Caveats & limitations.**

- These are fixed published model spectra, not fits to the data: k = 0 and no parameters are optimised. Delta chi2 and Delta BIC are therefore conditional on the published models.
- The full model has chi2/N = 1.67 in the 3.7-4.9 um window (1.29 over the full range), suggesting the formal errors are slightly underestimated or there is ~100 ppm of model mismatch; the absolute chi2 and the equivalent sigma should be read as indicative, not as a precise statistical confidence.
- Remove-one-gas models are self-consistent recomputations, not simple subtractions, so Delta chi2 reflects the full atmospheric response to removing CO2 (including changes in the continuum level).
- Delta chi2 = 788 is far in the tail of the chi2_1 distribution; the Gaussian sqrt(Delta chi2) is a convenient effect size, not a calibrated detection significance, and correlated noise / stellar contamination are not included.
- The full-range comparison includes the wide FIREFLY bin at 5.548 um, and PHOENIX covers only 93 of the 95 points.

**Evidence & links.**

- [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0007](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0010](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0011](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0012](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0016](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0017](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0018](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0019](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
## 8. Plot the transmission spectrum with the full and no-CO2 models and residuals

*Step key:* `make_plot` · *UTC:* 2026-12-21T09:57:55Z

**Why (for astronomers).** A well-designed figure lets an astronomer see at a glance that the 4.3 μm bump is present in every reduction, follows the full model, and is absent from the no-CO2 model. The residual panel shows whether the full model leaves structure and how badly the no-CO2 model misses the band.

**How.** Two-panel Matplotlib figure (Agg backend): top panel shows the four reductions (faint markers), the combined spectrum with conservative error bars, the full ScCHIMERA and no-CO2 model curves, a shaded 4.2-4.4 μm band and an annotation with the chi2 values and Delta chi2; the bottom panel shows residuals (data minus full model, and data minus no-CO2 model) in ppm.

> **The 4.3 micron CO2 absorption band.** CO2 has a strong fundamental asymmetric-stretch absorption band centred near 4.3 micron. In WASP-39 b's JWST NIRSpec PRISM spectrum the 4.3 micron region shows a clear bump in transit depth of several hundred ppm above the surrounding continuum, which is the basis of the 2023 Nature paper reporting the first unambiguous detection of CO2 in an exoplanet atmosphere. A 'remove-one-gas' model spectrum computed without CO2 (included in the Zenodo archive) provides a direct visual and statistical comparison. <https://doi.org/10.1038/s41586-022-05269-w> <https://zenodo.org/records/6959427>

> **Chi-square and BIC model comparison.** Given data points y_i with uncertainties sigma_i and a model m_i, chi-square = sum((y_i - m_i)^2 / sigma_i^2). The Bayesian Information Criterion BIC = chi-square + k ln(N) penalises model complexity (k parameters, N points). When comparing a full model with a model in which one gas has been removed (same number of parameters), a lower chi-square for the full model is evidence that the gas is required; AstroScout reports Delta chi-square = chi2(no-gas) - chi2(full) and the corresponding significance. This is a model-comparison diagnostic, not a full Bayesian retrieval. <https://zenodo.org/records/6959427>

**Outputs.**

- **plot:** artifacts/wasp39b_transmission_co2.png

**Result.**

- **path:** C:\Users\ryanm\OneDrive\Documents\Default Project\astroscout\runs\jwst_followup\20261221T095750Z\artifacts\wasp39b_transmission_co2.png
- **size_bytes:** 218353
- **chi2_full:** 85.0246
- **chi2_noCO2:** 873.245
- **delta_chi2:** 788.22

**Interpretation.** The figure visually confirms the quantitative result: all four reductions rise together across the shaded 4.2-4.4 μm band, the full model tracks the bump, and the no-CO2 model under-predicts the band by ~1,000 ppm, producing the large Delta chi2 shown in the annotation.

**Caveats & limitations.**

- The plotted combined error bars use the conservative correlated-reduction error; formal errors would be about half as large.
- Model curves are linearly interpolated onto a fine grid for display; the no-CO2 model is natively tabulated on the 95-point FIREFLY grid.

**Evidence & links.**

- [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0010](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0011](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
## 9. Record the literature and programme citations (Nature 2023, 2024 benchmark, JWST mission and ERS 1366)

*Step key:* `cite_literature` · *UTC:* 2026-12-21T09:57:55Z

**Why (for astronomers).** The analysis re-uses public data products from a published result. Citing the primary CO2 paper, the 2024 benchmark reanalysis and the JWST programme context separates what was measured here from what is taken from the literature, and tells the reader where the current state-of-the-art spectrum lives.

**How.** Pure-citation evidence records (no raw bytes) added for nature_co2_2022, nature_benchmark_2024, zenodo_10161743, jwst_mission and jwst_ers_1366. The 1.7 GB Zenodo 10161743 archive is explicitly marked as cited but not downloaded.

> **JWST's role: follow-up, not discovery.** JWST has a small field of view and is heavily oversubscribed; it is not used to blindly search for transiting planets. Its exoplanet role is to characterise planets already found by surveys such as TESS, Kepler, WASP and K2 -- measuring transmission/emission spectra, phase curves and eclipse mapping. The AstroScout JWST pipeline therefore cross-matches a known planet and analyses its public JWST spectra rather than claiming new planet discoveries. <https://doi.org/10.1007/s11214-006-8315-7> <https://www.stsci.edu/jwst/science-execution/program-information?id=1366>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

**Result.**

- **citations:**
| source | doi | evidence | downloaded | archive_size |
| --- | --- | --- | --- | --- |
| nature_co2_2022 | 10.1038/s41586-022-05269-w | EV-JWST-0020 | n/a | n/a |
| nature_benchmark_2024 | 10.1038/s41550-024-02292-x | EV-JWST-0021 | n/a | n/a |
| zenodo_10161743 | 10.5281/zenodo.10161743 | EV-JWST-0022 | False | ~1.7 GB |
| jwst_mission | 10.1007/s11214-006-8315-7 | EV-JWST-0023 | n/a | n/a |
| jwst_ers_1366 | n/a | EV-JWST-0024 | n/a | n/a |
- **benchmark_archive_downloaded:** False

**Interpretation.** The 2023 Nature paper is the primary reference for the CO2 detection whose data are re-analysed here. The 2024 Carter et al. benchmark is the current best combined four-instrument (0.5-5.2 μm) spectrum of WASP-39 b; its 1.7 GB Zenodo archive was not downloaded, so this run makes no quantitative use of it. JWST's role is follow-up characterisation of a planet discovered by SuperWASP.

**Caveats & limitations.**

- These are citation records only; no paper text, PDF or 1.7 GB benchmark archive was downloaded.
- Numbers in this report were computed from Zenodo 6959427, not copied from the papers.

**Evidence & links.**

- [EV-JWST-0020](https://www.nature.com/articles/s41586-022-05269-w)
- [EV-JWST-0021](https://www.nature.com/articles/s41550-024-02292-x)
- [EV-JWST-0022](https://zenodo.org/records/10161743)
- [EV-JWST-0023](https://doi.org/10.1007/s11214-006-8315-7)
- [EV-JWST-0024](https://www.stsci.edu/jwst/science-execution/program-information?id=1366)
## 10. Write the evidence-backed report and machine-readable results

*Step key:* `write_report` · *UTC:* 2026-12-21T09:57:56Z

**Why (for astronomers).** An atmospheric measurement is only useful if an astronomer can audit every number. The report embeds the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes) alongside the methods, results, interpretation and limitations, and results.json carries all numeric outputs.

**How.** ReportBuilder writes report.md, report.json and copies the report to reports/jwst_followup.md; results.json holds all numeric outputs.

> **What counts as evidence in AstroScout.** Every external fact used by a pipeline is recorded as an evidence item: the exact query URL, the source registry entry (landing page, citation, DOI when one exists), the UTC retrieval time, the HTTP status, a byte-exact copy of the raw response, and its SHA-256 hash. Interpretations are stored separately from the raw excerpt so a reader can check the claim against the bytes. Hash verification (`scripts/verify_evidence.py`) re-hashes every stored raw file, so evidence cannot silently drift. Computed results cite the evidence items they depend on. <https://www.ivoa.net/documents/DataLink/>

> **Chi-square and BIC model comparison.** Given data points y_i with uncertainties sigma_i and a model m_i, chi-square = sum((y_i - m_i)^2 / sigma_i^2). The Bayesian Information Criterion BIC = chi-square + k ln(N) penalises model complexity (k parameters, N points). When comparing a full model with a model in which one gas has been removed (same number of parameters), a lower chi-square for the full model is evidence that the gas is required; AstroScout reports Delta chi-square = chi2(no-gas) - chi2(full) and the corresponding significance. This is a model-comparison diagnostic, not a full Bayesian retrieval. <https://zenodo.org/records/6959427>

> **General limitations of automated candidate searches.** Automated searches produce candidates, not discoveries. Every candidate needs independent vetting: false positives from eclipsing binaries, blends, stellar variability and instrumental systematics dominate transit lists; single-epoch moving-object detections cannot establish an orbit; and catalogue matches can be chance alignments. AstroScout labels results as recovered known objects, cross-matched known objects, or unvetted candidates, and records the evidence and caveats for each so that a human can audit the chain of reasoning. <https://exoplanetarchive.ipac.caltech.edu/>

**Outputs.**

- **report:** report.md
- **evidence:** evidence.md
- **log:** log.md
- **results:** results.json
- **plot:** artifacts/wasp39b_transmission_co2.png

**Result.**

- **verdict:** co2_band_detected_characterisation_of_known_planet
- **co2_delta_ppm:** 1034.86
- **co2_sigma:** 17.0449
- **chi2_full:** 85.0246
- **chi2_noCO2:** 873.245
- **delta_chi2:** 788.22
- **sigma_equiv:** 28.0753
- **evidence_count:** 24

**Interpretation.** The report records the complete chain from the NASA Exoplanet Archive row and the MAST programme 1366 listing, through the checksum-verified Zenodo archive and its extracted spectra/models, to the band-depth metrics (1035 ± 61 ppm, 17.0σ combined) and the model comparison (Δχ² = 788.2, ≈28.1σ). All 24 evidence items, including the byte-exact archive and extracted files, are embedded with URLs, retrieval times and SHA-256 hashes.

**Caveats & limitations.**

- The report is a diagnostic characterisation of a known planet, not a retrieval or a discovery claim.
- Conclusions are conditional on the published reductions and fixed model spectra in Zenodo 6959427; the 2024 benchmark archive is only cited.
- Offline runs reuse cached HTTP responses and preserve their original retrieval timestamps and hashes.

**Evidence & links.**

- [EV-JWST-0001](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name%2Chostname%2Cra%2Cdec%2Cpl_orbper%2Cpl_trandep%2Cpl_trandur%2Cpl_rade%2Cpl_ratror%2Cpl_tranmid%2Csy_pnum%2Cst_rad%2Cst_teff%2Cdisc_facility%2Cdiscoverymethod%2Csy_vmag+from+pscomppars+where+pl_name%3D%27WASP-39+b%27&format=json)
- [EV-JWST-0002](https://mast.stsci.edu/api/v0/invoke)
- [EV-JWST-0003](https://zenodo.org/api/records/6959427)
- [EV-JWST-0004](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0005](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0006](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0007](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0008](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0009](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0010](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0011](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0012](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0013](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0014](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0015](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0016](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0017](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0018](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0019](https://zenodo.org/api/records/6959427/files/JWST_ERS_1st_LOOK_PAPER_DATA.zip/content)
- [EV-JWST-0020](https://www.nature.com/articles/s41586-022-05269-w)
- [EV-JWST-0021](https://www.nature.com/articles/s41550-024-02292-x)
- [EV-JWST-0022](https://zenodo.org/records/10161743)
- [EV-JWST-0023](https://doi.org/10.1007/s11214-006-8315-7)
- [EV-JWST-0024](https://www.stsci.edu/jwst/science-execution/program-information?id=1366)
---

## Run finished — status: **completed**

- Finished (UTC): 2026-12-21T09:57:56Z · Steps: 10

### Summary

WASP-39 b NIRSpec PRISM: CO2 4.2-4.4 μm band excess 1035 ± 61 ppm (17.0σ combined, conservative error; individual reductions 920-1052 ppm at 14.3-19.7σ). Model comparison (FIREFLY, 3.7-4.9 μm, N=51): χ²(full) = 85.02 vs χ²(no-CO2) = 873.24, Δχ² = ΔBIC = 788.2 (≈28.1σ) in favour of the full model. Negative controls: -0.9σ (4.95-5.15 μm) and +1.4σ (3.50-3.70 μm). Characterisation of a known planet, not a discovery; not a retrieval.

### Artifacts

- **report:** `report.md`
- **evidence register:** `evidence.md`
- **run log:** `log.md`
- **results:** `results.json`
- **plot:** `artifacts/wasp39b_transmission_co2.png`
- **extracted files:** `artifacts/extracted/`

### Suggested next steps

- Repeat the remove-one-gas comparison on the 2024 four-instrument benchmark spectrum (Carter et al. 2024; Zenodo 10161743, 1.7 GB) to check consistency across NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H.
- Replace the fixed-model chi-square diagnostic with a full atmospheric retrieval (abundances, T-P profile, clouds, stellar contamination) for quantitative constraints.
- Extend the band-depth and model comparison to other ERS programme 1366 targets (WASP-18 b, WASP-43 b) listed in the MAST results.
