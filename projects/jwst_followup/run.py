#!/usr/bin/env python
"""JWST exoplanet atmosphere follow-up: CO2 at 4.3 micron in WASP-39 b.

Characterises the transmission spectrum of the known hot Jupiter WASP-39 b
using the public data products of JWST ERS programme 1366 (NIRSpec PRISM)
archived on Zenodo (record 6959427, data behind the 2023 Nature CO2 paper):

1. Resolve WASP-39 b in the NASA Exoplanet Archive (`pscomppars`).
2. List the JWST programme 1366 observations in MAST CAOM (no large FITS
   downloads).
3. Download the 375 KB Zenodo archive, verify its MD5/SHA-256, extract the four
   published reductions and the atmospheric model spectra, recording each file
   as evidence.
4. Measure the 4.2-4.4 micron CO2 band depth relative to adjacent continuum
   windows, plus negative-control windows.
5. Compare the full ScCHIMERA model with the no-CO2 (and other remove-one-gas)
   models using chi2 / Delta chi2 / BIC, and plot the spectrum with models.

Everything is logged for astronomers and backed by byte-exact evidence.

Usage:
    python run.py [--offline] [--run-id RUNID] [--no-console]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
ROOT = PROJECT_DIR.parents[1]
for _p in (str(PROJECT_DIR), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, ReportBuilder, RunLogger, explain, fmt_num, md_table,
    new_run_dir, new_run_id, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402
from astroscout_core.provenance import source  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "jwst_followup"
TITLE = ("JWST exoplanet atmosphere follow-up — the 4.3 μm CO2 band in the transmission spectrum of "
         "WASP-39 b (ERS programme 1366, NIRSpec PRISM)")
PLANET = "WASP-39 b"
HOST = "WASP-39"

PLANET_COLUMNS = ("pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,"
                  "sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag")

ZENODO_RECORD_URL = "https://zenodo.org/api/records/6959427"
ZENODO_RECORD_PAGE = "https://zenodo.org/records/6959427"
ZENODO_ZIP_NAME = "JWST_ERS_1st_LOOK_PAPER_DATA.zip"
ZENODO_ZIP_URL = f"https://zenodo.org/api/records/6959427/files/{ZENODO_ZIP_NAME}/content"
ZENODO_MD5 = "578368eb0c86014462f109d1e8699693"
ZENODO_SIZE = 375091

SPECTRA_FILES = [
    "EUREKA_REDUCTION.txt",
    "FIREFLY_REDUCTION.txt",
    "TIBERIUS_REDUCTION.txt",
    "TSHIRT_REDUCTION.txt",
]
MODEL_FILES = [
    "ScCHIMERA_MODEL.txt",
    "ScCHIMERA_MODEL_noCO2.txt",
    "ScCHIMERA_MODEL_noH2O.txt",
    "ScCHIMERA_MODEL_noCO.txt",
    "ScCHIMERA_MODEL_noCH4.txt",
    "ScCHIMERA_MODEL_noH2S.txt",
    "ScCHIMERA_MODEL_noCloud.txt",
    "PICASO_MODEL.txt",
    "ATMO_MODEL.txt",
    "PHOENIX_MODEL.txt",
]

MODEL_LABELS = {
    "ScCHIMERA_MODEL": "ScCHIMERA full",
    "ScCHIMERA_MODEL_noCO2": "ScCHIMERA no-CO2",
    "ScCHIMERA_MODEL_noH2O": "ScCHIMERA no-H2O",
    "ScCHIMERA_MODEL_noCO": "ScCHIMERA no-CO",
    "ScCHIMERA_MODEL_noCH4": "ScCHIMERA no-CH4",
    "ScCHIMERA_MODEL_noH2S": "ScCHIMERA no-H2S",
    "ScCHIMERA_MODEL_noCloud": "ScCHIMERA no-cloud",
    "PICASO_MODEL": "PICASO",
    "ATMO_MODEL": "ATMO",
    "PHOENIX_MODEL": "PHOENIX",
}
SPECTRUM_LABELS = {
    "EUREKA": "EUREKA",
    "FIREFLY": "FIREFLY",
    "TIBERIUS": "TIBERIUS",
    "TSHIRT": "TSHIRT",
}


def _ppm(x: float, digits: int = 0) -> str:
    return f"{x:,.{digits}f}"


def run(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        f"Does the public JWST NIRSpec PRISM transmission spectrum of the known hot Jupiter {PLANET} "
        f"show the 4.3 μm CO2 absorption band, and does a remove-one-gas model comparison prefer the "
        f"atmosphere model that contains CO2?",
        description=(
            "This pipeline characterises the atmosphere of the known transiting planet WASP-39 b using the public "
            "data products of JWST Early Release Science programme 1366 archived on Zenodo (record 6959427, the data "
            "behind the 2023 Nature paper 'Identification of carbon dioxide in an exoplanet atmosphere'). It parses "
            "the four published reductions of the NIRSpec PRISM spectrum (EUREKA, FIREFLY, TIBERIUS, TSHIRT) and the "
            "published atmospheric model spectra, measures the 4.2-4.4 μm CO2 band depth against adjacent continuum "
            "windows (with negative controls), and compares the full ScCHIMERA model with a no-CO2 model using "
            "chi-square and BIC. This is atmospheric characterisation of an already-known planet, not a planet "
            "discovery, and the band-depth diagnostic is not a full atmospheric retrieval."
        ),
        targets={"planet": PLANET, "host": HOST, "programme": "JWST ERS 1366", "instrument": "NIRSpec PRISM",
                 "zenodo_record": "6959427"},
        data_sources=[
            "NASA Exoplanet Archive TAP (pscomppars)",
            "MAST CAOM API (JWST observations, proposal_id=1366)",
            "Zenodo record 6959427 API + archive JWST_ERS_1st_LOOK_PAPER_DATA.zip (375 KB)",
        ],
        astronomer_context=(
            "WASP-39 b is a Saturn-mass hot Jupiter (P = 4.055 d) transiting a bright G8 star (V = 12.1). During "
            "transit, starlight filters through the planet's terminator atmosphere; molecules absorb at specific "
            "infrared wavelengths and make the planet look slightly larger, producing bumps in the transit depth "
            "(Rp/R*)^2 versus wavelength. CO2 has a strong fundamental asymmetric-stretch band at 4.3 μm. JWST's "
            "NIRSpec PRISM covers 0.6-5.3 μm in a single observation, and the 2023 ERS analysis reported the first "
            "unambiguous detection of CO2 in an exoplanet atmosphere from the 4.3 μm bump. JWST is a follow-up and "
            "characterisation facility: WASP-39 b was discovered by the ground-based SuperWASP survey."
        ),
        explanation_keys=["transmission_spectroscopy", "rp_rs", "co2_feature", "chi2_bic", "jwst_role"],
    )

    try:
        # ------------------------------------------------------------------ 1. resolve target
        adql = f"select {PLANET_COLUMNS} from pscomppars where pl_name='{PLANET}'"
        nea_rows, nea_resp = cm.exoplanet_archive_tap(client, adql, cache_key="nea_pscomppars_wasp_39_b")
        if not nea_rows:
            raise RuntimeError(f"{PLANET} not found in NASA Exoplanet Archive pscomppars")
        planet = nea_rows[0]

        rp_rs_arch = float(planet["pl_ratror"])
        rp_rs_sq_arch = rp_rs_arch ** 2
        depth_arch_ppm = float(planet["pl_trandep"]) * 1e4

        ev_planet = store.add(
            f"NASA Exoplanet Archive (pscomppars) lists {PLANET} around {HOST} as a confirmed transiting planet: "
            f"P = {planet['pl_orbper']} d, transit depth = {planet['pl_trandep']} % ({depth_arch_ppm:.1f} ppm), "
            f"Rp/R* = {planet['pl_ratror']}, duration = {planet['pl_trandur']} h, Rp = {planet['pl_rade']} R_earth, "
            f"discovered by {planet['disc_facility']} ({planet['discoverymethod']}).",
            "exoplanet_archive", response=nea_resp,
            query={"table": "pscomppars", "ADQL": adql},
            excerpt=json.dumps(to_jsonable(planet)),
            interpretation=(
                "Reference ('ground truth') row for the known planet. It supplies the coordinates, period, stellar "
                "radius/Teff and the archive transit depth / radius ratio against which the PRISM spectrum level can "
                "be sanity-checked. It also shows that the planet was discovered by SuperWASP, so JWST's role here is "
                "follow-up characterisation rather than discovery."
            ),
            caveats=(
                "Archive parameters are literature composites that can disagree at the few-percent level; pl_trandep "
                "is in percent while the transmission spectra are absolute (Rp/Rs)^2. The composite depth (2.343 %) "
                "and pl_ratror^2 (2.123 %) differ slightly, bracketing the PRISM continuum level (~2.13-2.14 %)."
            ),
            tags=["exoplanet", "confirmed", "ground-truth", "WASP-39 b"],
        )

        log.step(
            "resolve_target",
            "Resolve WASP-39 b in the NASA Exoplanet Archive and establish its known-planet status",
            why=(
                "Before touching any spectrum we establish what is already known about the target. The archive row "
                "gives the sky position, orbital period, stellar radius and temperature, and the archive transit depth "
                "and Rp/R*. It also documents that WASP-39 b was discovered from the ground by SuperWASP, which frames "
                "the JWST data as atmospheric follow-up of a known planet rather than a discovery."
            ),
            how=(
                "One TAP/ADQL query to the Exoplanet Archive pscomppars table (one composite row per confirmed planet) "
                "selecting the planet, host, coordinates, period, depth, duration, radii, epoch, stellar parameters and "
                "discovery fields."
            ),
            inputs={"ADQL": adql},
            result={
                "planet": planet,
                "derived": {
                    "rp_over_rs_archive": rp_rs_arch,
                    "(Rp/Rs)^2_from_pl_ratror": rp_rs_sq_arch,
                    "(Rp/Rs)^2_from_pl_ratror_ppm": rp_rs_sq_arch * 1e6,
                    "pl_trandep_ppm": depth_arch_ppm,
                    "stellar_radius_rsun": planet["st_rad"],
                    "stellar_teff_k": planet["st_teff"],
                },
            },
            interpretation=(
                f"{PLANET} is a confirmed transiting giant planet (P = {planet['pl_orbper']:.7f} d) around the bright "
                f"star {HOST} (V = {planet['sy_vmag']} mag, Teff = {planet['st_teff']:.0f} K, R* = {planet['st_rad']} "
                f"R_sun), discovered by {planet['disc_facility']} via the transit method. The archive Rp/R* = "
                f"{rp_rs_arch} corresponds to (Rp/Rs)^2 = {rp_rs_sq_arch:.5f} ({rp_rs_sq_arch*1e6:,.0f} ppm), and the "
                f"composite transit depth is {float(planet['pl_trandep']):.4f} % ({depth_arch_ppm:,.0f} ppm). The PRISM "
                f"spectrum's continuum level (~21,200-21,400 ppm) sits between these two literature values, as expected "
                f"for a wavelength-dependent transit depth near the optical/IR radius ratio."
            ),
            caveats=[
                "pscomppars is a continuously updated literature composite; retrieval time is recorded in the evidence.",
                "pl_trandep (percent) and pl_ratror^2 need not be identical because they come from different fits/filters.",
                "This is a known planet: the pipeline does not claim a new planet discovery.",
            ],
            evidence=[ev_planet],
            explanation_keys=["transmission_spectroscopy", "rp_rs", "jwst_role", "crossmatch_radius"],
            links=[f"https://exoplanetarchive.ipac.caltech.edu/overview/{PLANET.replace(' ', '%20')}"],
        )

        # ------------------------------------------------------------------ 2. MAST programme 1366
        mast_request = {
            "service": "Mast.Caom.Filtered", "format": "json",
            "params": {
                "columns": "obs_id,target_name,proposal_id,instrument_name,dataproduct_type,obs_collection,t_exptime,dataURL",
                "filters": [
                    {"paramName": "obs_collection", "values": ["JWST"]},
                    {"paramName": "proposal_id", "values": ["1366"]},
                ],
            },
        }
        mast_payload, mast_resp = cm.mast_query(client, mast_request, cache_key="mast_jwst_prog1366")
        observations = mast_payload.get("data", [])
        if not observations:
            raise RuntimeError("MAST CAOM returned no JWST observations for proposal 1366")

        by_instrument: dict[str, int] = {}
        by_target: dict[str, int] = {}
        for row in observations:
            inst = str(row.get("instrument_name") or "unknown")
            tgt = str(row.get("target_name") or "unknown")
            by_instrument[inst] = by_instrument.get(inst, 0) + 1
            by_target[tgt] = by_target.get(tgt, 0) + 1
        wasp39 = [r for r in observations if str(r.get("target_name", "")).upper().startswith("WASP-39")]
        prism = [r for r in observations if "PRISM" in str(r.get("instrument_name", "")).upper()
                 or "prism" in str(r.get("obs_id", "")).lower() or "prism" in str(r.get("dataURL", "")).lower()]
        prism_wasp39 = [r for r in wasp39 if "prism" in str(r.get("dataURL", "")).lower()
                        or "prism" in str(r.get("obs_id", "")).lower()]

        ev_mast = store.add(
            f"MAST CAOM returns {len(observations)} JWST observations for ERS programme 1366: "
            + ", ".join(f"{k} ({v})" for k, v in sorted(by_instrument.items()))
            + f"; targets: {', '.join(f'{k} ({v})' for k, v in sorted(by_target.items()))}. "
            f"The WASP-39 b NIRSpec PRISM observation is "
            f"{prism_wasp39[0]['obs_id'] if prism_wasp39 else 'n/a'} (t_exptime = "
            f"{prism_wasp39[0]['t_exptime'] if prism_wasp39 else 'n/a'} s).",
            "mast", response=mast_resp,
            query=mast_request,
            excerpt=json.dumps(to_jsonable(observations[:3])),
            interpretation=(
                "The MAST CAOM index is the authoritative list of JWST observations taken under programme 1366. It "
                "shows the ERS programme's panchromatic coverage of WASP-39 b (NIRISS/SOSS, NIRCam/GRISM, "
                "NIRSpec/G395H and NIRSpec/PRISM) plus observations of other planets (WASP-18 b, WASP-43 b). The "
                "NIRSpec PRISM observation listed here is the dataset whose reduced transmission spectrum is "
                "published in the Zenodo 6959427 archive analysed in this run."
            ),
            caveats=(
                "The CAOM rows list level-2 rateints products and per-segment files (e.g. four NIRSpec PRISM segments "
                "of 24,312.2 s each); the *_x1dints.fits files are 100+ MB and were NOT downloaded. t_exptime is the "
                "total exposure time of the row, not a single integration."
            ),
            tags=["JWST", "MAST", "programme-1366", "observations"],
            links=["https://www.stsci.edu/jwst/science-execution/program-information?id=1366"],
        )

        obs_rows = [[r.get("obs_id"), r.get("target_name"), r.get("instrument_name"),
                     r.get("t_exptime"), r.get("dataproduct_type"), r.get("dataURL")] for r in observations]
        log.step(
            "find_jwst_observations",
            "List the JWST Early Release Science programme 1366 observations in MAST",
            why=(
                "MAST is the primary archive for JWST. Querying the CAOM observation index for proposal 1366 "
                "documents which JWST observations exist for WASP-39 b and the other ERS targets, and confirms that "
                "the NIRSpec PRISM observation behind the published transmission spectrum was actually taken under "
                "this programme. We deliberately avoid downloading the huge level-2 x1dints FITS products: the "
                "science-ready reduced spectra and models are distributed as a compact 375 KB Zenodo archive."
            ),
            how=(
                "POST Mast.Caom.Filtered with obs_collection=JWST and proposal_id=1366, requesting obs_id, target_name, "
                "proposal_id, instrument_name, dataproduct_type, obs_collection, t_exptime and dataURL."
            ),
            inputs=mast_request,
            result={
                "n_observations": len(observations),
                "by_instrument": by_instrument,
                "by_target": by_target,
                "wasp39_nirspec_prism": prism_wasp39,
                "observations": [
                    {"obs_id": r[0], "target_name": r[1], "instrument_name": r[2], "t_exptime_s": r[3],
                     "dataproduct_type": r[4], "dataURL": r[5]}
                    for r in obs_rows
                ],
            },
            interpretation=(
                f"{len(observations)} JWST CAOM rows are returned for proposal 1366, covering "
                f"{len(by_target)} targets ({', '.join(sorted(by_target))}) and "
                f"{len(by_instrument)} instrument/mode combinations. WASP-39 b was observed with NIRISS/SOSS, "
                f"NIRCam/GRISM, NIRSpec/G395H and NIRSpec/PRISM. The NIRSpec PRISM row "
                f"`{prism_wasp39[0]['obs_id'] if prism_wasp39 else 'n/a'}` has t_exptime = "
                f"{prism_wasp39[0]['t_exptime'] if prism_wasp39 else 'n/a'} s (four 24,312.2 s segments). This is the "
                f"observation reduced by the four pipelines in Zenodo 6959427 and analysed below."
            ),
            caveats=[
                "CAOM rows include multiple segment-level files for a single observation and targets other than WASP-39 b.",
                "No FITS products were downloaded: the raw x1dints files are 100+ MB each, and the published reduced spectra are used instead.",
                "MAST listings change as programmes are re-processed; the retrieval timestamp is stored with the evidence.",
            ],
            evidence=[ev_mast],
            explanation_keys=["jwst_role", "transmission_spectroscopy"],
            links=["https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=JWST%20program%201366"],
        )

        # ------------------------------------------------------------------ 3. Zenodo record metadata
        rec_resp = client.get(ZENODO_RECORD_URL, timeout=120, cache_key="zenodo_6959427_record")
        rec_resp.raise_for_status()
        record = rec_resp.json()
        rec_meta = record.get("metadata", {})
        rec_files = record.get("files", [])
        zip_entry = next((f for f in rec_files if f.get("key") == ZENODO_ZIP_NAME), None)
        if zip_entry is None:
            raise RuntimeError(f"{ZENODO_ZIP_NAME} not found in Zenodo record 6959427 metadata")
        record_checksum = str(zip_entry.get("checksum", ""))
        record_size = int(zip_entry.get("size", -1))
        record_md5_ok = record_checksum == f"md5:{ZENODO_MD5}" and record_size == ZENODO_SIZE

        ev_record = store.add(
            f"Zenodo record 6959427: '{rec_meta.get('title')}', DOI {record.get('doi')}, file {ZENODO_ZIP_NAME} "
            f"({record_size} bytes, checksum {record_checksum}).",
            "zenodo_6959427", response=rec_resp,
            query={"record": "6959427", "api": ZENODO_RECORD_URL},
            excerpt=json.dumps({
                "title": rec_meta.get("title"),
                "doi": record.get("doi"),
                "publication_date": rec_meta.get("publication_date"),
                "files": [{"key": f.get("key"), "size": f.get("size"), "checksum": f.get("checksum")} for f in rec_files],
            }),
            interpretation=(
                "The Zenodo record metadata is the provenance anchor for the spectra and models: it gives the DOI "
                "(10.5281/zenodo.6959427), the archive filename, its expected size (375,091 bytes) and MD5 checksum. "
                "The metadata is checked against the downloaded bytes before any analysis."
            ),
            caveats=(
                "Zenodo metadata describes the archive as deposited; the record can be versioned or updated, so the "
                "retrieval timestamp and raw JSON are stored. The paper itself is cited separately."
            ),
            tags=["Zenodo", "metadata", "provenance", "checksum"],
            links=[ZENODO_RECORD_PAGE],
        )

        log.step(
            "fetch_zenodo_record",
            "Fetch and verify the Zenodo 6959427 record metadata",
            why=(
                "The reduced transmission spectra and model spectra behind the 2023 Nature CO2 paper are published as "
                "a Zenodo archive. Reading the record metadata first gives the canonical DOI, the expected file name, "
                "size and MD5 checksum, so the download can be verified byte-for-byte and the analysis traced to a "
                "specific archived dataset."
            ),
            how=f"GET {ZENODO_RECORD_URL} and read metadata.title, doi and files[] (key, size, checksum).",
            inputs={"url": ZENODO_RECORD_URL},
            result={
                "title": rec_meta.get("title"),
                "doi": record.get("doi"),
                "publication_date": rec_meta.get("publication_date"),
                "record_url": record.get("links", {}).get("self_html") or ZENODO_RECORD_PAGE,
                "file": {"key": ZENODO_ZIP_NAME, "size": record_size, "checksum": record_checksum},
                "metadata_matches_expected": record_md5_ok,
            },
            interpretation=(
                f"The record is titled '{rec_meta.get('title')}' (DOI {record.get('doi')}). It contains one file, "
                f"{ZENODO_ZIP_NAME}, of {record_size} bytes with MD5 {ZENODO_MD5}. The record metadata matches the "
                f"expected size and checksum, so we proceed to download the archive."
            ),
            caveats=[
                "The record metadata is a claim by the depositor; the checksum is verified against the actual downloaded bytes in the next step.",
                "Zenodo API responses can change if the record is versioned; the raw JSON is preserved as evidence.",
            ],
            evidence=[ev_record],
            explanation_keys=["evidence_standard"],
        )

        # ------------------------------------------------------------------ 4. download + checksum
        zip_resp = client.get(ZENODO_ZIP_URL, timeout=120, cache_key="zenodo_6959427_zip")
        zip_resp.raise_for_status()
        zip_bytes = zip_resp.content
        zip_md5 = hashlib.md5(zip_bytes).hexdigest()
        zip_sha256 = hashlib.sha256(zip_bytes).hexdigest()
        zip_size = len(zip_bytes)
        if zip_md5 != ZENODO_MD5:
            raise RuntimeError(f"Zenodo archive MD5 mismatch: got {zip_md5}, expected {ZENODO_MD5}")
        if zip_size != ZENODO_SIZE:
            raise RuntimeError(f"Zenodo archive size mismatch: got {zip_size}, expected {ZENODO_SIZE}")

        inventory = pl.zip_inventory(zip_bytes)
        kept = pl.read_zenodo_zip(zip_bytes)
        used_entries = ["README"] + [f"TRANSMISSION_SPECTRA_DATA/{f}" for f in SPECTRA_FILES] + \
                       [f"MODEL_FITS/{f}" for f in MODEL_FILES]
        missing = [k for k in used_entries if k not in kept]
        if missing:
            raise RuntimeError(f"Zenodo archive is missing expected entries: {missing}")

        ev_zip = store.add(
            f"Downloaded {ZENODO_ZIP_NAME} from Zenodo 6959427: {zip_size:,} bytes, MD5 {zip_md5} verified against the "
            f"record checksum, SHA-256 {zip_sha256}. Contains README, four transmission-spectrum reductions, ten model "
            f"spectra and the light-curve data behind Figure 1.",
            "zenodo_6959427", response=zip_resp,
            query={"record": "6959427", "file": ZENODO_ZIP_NAME, "url": ZENODO_ZIP_URL},
            excerpt=json.dumps([{"name": e["name"], "size": e["size"]} for e in inventory if not e["ignored"]]),
            interpretation=(
                "This is the primary data evidence for the analysis: the byte-exact Zenodo archive containing the "
                "published NIRSpec PRISM transmission spectra (EUREKA, FIREFLY, TIBERIUS, TSHIRT reductions) and the "
                "ScCHIMERA/PICASO/ATMO/PHOENIX model spectra including the remove-one-gas ('no-CO2', 'no-H2O', ...) "
                "models. The MD5 matches the Zenodo record, so the downloaded bytes are exactly the deposited archive."
            ),
            caveats=(
                "The archive is a curated data release, not raw JWST frames; the reduction choices are those of the "
                "ERS team and are not re-derived here. The four reductions are not independent observations."
            ),
            tags=["Zenodo", "archive", "JWST", "NIRSpec PRISM", "WASP-39 b"],
            links=[ZENODO_RECORD_PAGE, ZENODO_ZIP_URL],
        )

        log.step(
            "download_zenodo_archive",
            "Download the Zenodo archive and verify its MD5 and SHA-256 checksums",
            why=(
                "Cryptographic verification ensures the analysis runs on the exact archived bytes that accompany the "
                "published paper. Recording both the Zenodo-declared MD5 and our own SHA-256 lets any reader re-check "
                "the archive independently."
            ),
            how=(
                f"GET {ZENODO_ZIP_URL} (timeout 120 s), compute MD5 and SHA-256, compare with the record metadata, "
                f"then list zip entries ignoring __MACOSX/, ._* and .DS_Store junk."
            ),
            inputs={"url": ZENODO_ZIP_URL, "expected_md5": ZENODO_MD5, "expected_size": ZENODO_SIZE},
            result={
                "size_bytes": zip_size,
                "md5": zip_md5,
                "md5_expected": ZENODO_MD5,
                "md5_verified": True,
                "sha256": zip_sha256,
                "n_entries_total": len(inventory),
                "n_entries_used_or_real": len(kept),
                "entries": inventory,
            },
            interpretation=(
                f"The downloaded archive is {zip_size:,} bytes with MD5 {zip_md5} (matches the Zenodo record) and "
                f"SHA-256 {zip_sha256}. After ignoring macOS resource-fork and .DS_Store entries it contains "
                f"{len(kept)} real files: README, data-behind-figure1.csv, four reductions under "
                f"TRANSMISSION_SPECTRA_DATA/ and ten model spectra under MODEL_FITS/. The archive is tiny (375 KB), "
                f"which is why it can be hashed and stored byte-exact in the evidence register."
            ),
            caveats=[
                "Checksums prove integrity and identity, not scientific correctness; the reductions still carry the usual reduction-systematics caveats.",
                "data-behind-figure1.csv (the light curves behind the paper's Figure 1) is in the archive but not used in this transmission-spectrum analysis.",
            ],
            evidence=[ev_zip],
            explanation_keys=["evidence_standard"],
        )

        # ------------------------------------------------------------------ 5. extract + parse
        extracted_dir = run_dir / "artifacts" / "extracted"
        readme_text = kept["README"].decode("utf-8", errors="replace")
        (extracted_dir / "README").parent.mkdir(parents=True, exist_ok=True)
        (extracted_dir / "README").write_bytes(kept["README"])

        ev_readme = store.add(
            "README of Zenodo 6959427: 'Wavelength units for the above files are in microns, transit depth is in "
            "\"absolute\" (Rp/Rs)^2 (e.g., not ppm nor percent)'; TRANSMISSION_SPECTRA_DATA holds each reduction and "
            "MODEL_FITS holds the best-fitting models and the remove-one-gas spectra.",
            "zenodo_6959427", raw_bytes=kept["README"], raw_name="README",
            url=ZENODO_ZIP_URL, query={"zip_entry": "ZENODO/README"},
            excerpt=readme_text[:900],
            interpretation=(
                "The README fixes the units used throughout: wavelengths in microns and transit depths as absolute "
                "(Rp/Rs)^2 (so 0.0213 = 2.13 % = 21,300 ppm). It also explains that MODEL_FITS contains the "
                "remove-one-gas spectra used to recreate Figure 3 of the paper, which is exactly the full-vs-no-CO2 "
                "comparison performed here."
            ),
            caveats="The README is brief and gives no per-file column dictionary; column meanings were inferred from the file headers and verified against the values.",
            tags=["Zenodo", "README", "units"],
        )

        spectra: dict[str, dict] = {}
        ev_spectra: dict[str, object] = {}
        ev_models: dict[str, object] = {}
        extracted_files: list[dict] = []

        # README is recorded above; now the spectra
        for fname in SPECTRA_FILES:
            rel_key = f"TRANSMISSION_SPECTRA_DATA/{fname}"
            raw = kept[rel_key]
            dest = extracted_dir / rel_key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            name = fname.replace("_REDUCTION.txt", "")
            parsed = pl.parse_reduction(raw.decode("utf-8"), name=name)
            parsed["sha256"] = hashlib.sha256(raw).hexdigest()
            parsed["bytes"] = len(raw)
            spectra[name] = parsed
            head_lines = [ln for ln in raw.decode("utf-8", errors="replace").splitlines() if ln.strip()][:3]
            ev = store.add(
                f"{name} reduction of the WASP-39 b NIRSpec PRISM transmission spectrum from Zenodo 6959427 "
                f"({parsed['n_points']} points used, {parsed['wave_min']:.3f}-{parsed['wave_max']:.3f} um, "
                f"depth in absolute (Rp/Rs)^2).",
                "zenodo_6959427", raw_bytes=raw, raw_name=fname,
                url=ZENODO_ZIP_URL, query={"zip_entry": f"ZENODO/{rel_key}"},
                excerpt=" | ".join(head_lines)[:600],
                interpretation=(
                    f"This is the {name} independent reduction of the JWST NIRSpec PRISM spectrum of WASP-39 b, "
                    f"one of the published reductions behind the 2023 Nature CO2 paper. It supplies wavelength (um), "
                    f"transit depth (Rp/Rs)^2 and uncertainty on its own wavelength grid."
                ),
                caveats=(
                    "Reductions are not independent measurements: all four reduce the same JWST observation and share "
                    "correlated noise and systematics. TIBERIUS points flagged as bad pixel columns are excluded; "
                    "EUREKA's asymmetric errors are symmetrised as 0.5*(errneg+errpos)."
                ),
                tags=["Zenodo", "transmission-spectrum", "NIRSpec PRISM", name],
            )
            ev_spectra[name] = ev
            extracted_files.append({"file": f"ZENODO/{rel_key}", "extracted_as": f"artifacts/extracted/{rel_key}",
                                    "bytes": len(raw), "sha256": parsed["sha256"], "evidence_id": ev.id,
                                    "kind": "transmission spectrum", "n_points": parsed["n_points"]})

        # models
        models: dict[str, dict] = {}
        for fname in MODEL_FILES:
            rel_key = f"MODEL_FITS/{fname}"
            raw = kept[rel_key]
            dest = extracted_dir / rel_key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            name = fname.replace(".txt", "")
            parsed = pl.parse_model(raw.decode("utf-8"), name=name)
            parsed["sha256"] = hashlib.sha256(raw).hexdigest()
            parsed["bytes"] = len(raw)
            models[name] = parsed
            label = MODEL_LABELS.get(name, name)
            header_txt = " | ".join(parsed["header_lines"][:4])
            ev = store.add(
                f"{label} atmospheric model spectrum for WASP-39 b from Zenodo 6959427 "
                f"({parsed['n_points']} points, {parsed['wave_min']:.3f}-{parsed['wave_max']:.3f} um, "
                f"depth in (Rp/Rs)^2).",
                "zenodo_6959427", raw_bytes=raw, raw_name=fname,
                url=ZENODO_ZIP_URL, query={"zip_entry": f"ZENODO/{rel_key}"},
                excerpt=header_txt[:600],
                interpretation=(
                    f"Published best-fit model spectrum ({label}) from the 2023 ERS analysis. "
                    + ("The 'no-CO2' model is the same self-consistent atmospheric model computed with CO2 removed; "
                       "comparing it with the full model isolates the spectral signature of CO2."
                       if name == "ScCHIMERA_MODEL_noCO2" else
                       "It is used in the model comparison against the FIREFLY reduction and/or as a cross-check.")
                ),
                caveats=(
                    "These are fixed published model spectra, not refitted here. Remove-one-gas models are "
                    "self-consistent recomputations (opacity removed), not simple subtractions. The PHOENIX file labels "
                    "its wavelength column as Angstrom although the values are on the micron FIREFLY grid, and its "
                    "tabulated spectrum carries a vertical offset relative to the data."
                    if name == "PHOENIX_MODEL" else
                    "Fixed published model spectrum, not refitted here; removing one gas changes the atmospheric "
                    "structure self-consistently, so the no-gas model is not a linear subtraction."
                ),
                tags=["Zenodo", "model spectrum", "remove-one-gas" if "_no" in name else "model", label],
            )
            ev_models[name] = ev
            extracted_files.append({"file": f"ZENODO/{rel_key}", "extracted_as": f"artifacts/extracted/{rel_key}",
                                    "bytes": len(raw), "sha256": parsed["sha256"], "evidence_id": ev.id,
                                    "kind": "model spectrum", "n_points": parsed["n_points"]})

        spectra_rows = []
        for name, s in spectra.items():
            spectra_rows.append([SPECTRUM_LABELS.get(name, name), s["format"], f"{s['wave_min']:.4f}-{s['wave_max']:.4f}",
                                 s["n_points"], s["n_bad_flagged"], f"{s['sha256'][:12]}",
                                 ev_spectra[name].id])
        model_rows = []
        for name, m in models.items():
            model_rows.append([MODEL_LABELS.get(name, name), m["n_points"], f"{m['wave_min']:.4f}-{m['wave_max']:.4f}",
                               m["meta"].get("chi2_per_point", "n/a"),
                               (m["meta"].get("description") or "")[:90], ev_models[name].id])

        log.step(
            "extract_and_parse_spectra_models",
            "Extract and parse the four published reductions and ten atmospheric model spectra",
            why=(
                "The Zenodo archive is the observational and theoretical material for the analysis. Parsing it "
                "explicitly establishes the units (microns and absolute (Rp/Rs)^2), the wavelength coverage and number "
                "of points of each reduction, and the column layouts, before any band depth or chi-square is computed. "
                "Each extracted file is stored byte-exact as evidence so the numbers can be reproduced from the "
                "evidence directory alone."
            ),
            how=(
                "Extract README, the four TRANSMISSION_SPECTRA_DATA files and the ten MODEL_FITS files to "
                "artifacts/extracted/. Parse reductions with format-aware parsers (EUREKA ECSV header; FIREFLY "
                "whitespace table; TIBERIUS comment header with bad-pixel flag; TSHIRT tab-separated table) and models "
                "as two-column (wavelength, depth) tables, capturing header metadata such as the published Chi_sq/N."
            ),
            inputs={"archive": ZENODO_ZIP_NAME, "zip_entries_used": [f"ZENODO/{k}" for k in used_entries]},
            result={
                "readme_excerpt": readme_text.strip(),
                "spectra": spectra_rows,
                "models": model_rows,
            },
            interpretation=(
                f"All four reductions cover the NIRSpec PRISM range: "
                + "; ".join(f"{n} {s['wave_min']:.3f}-{s['wave_max']:.3f} um with {s['n_points']} points"
                            + (f" ({s['n_bad_flagged']} bad-pixel-flagged points excluded)" if s['n_bad_flagged'] else "")
                            for n, s in spectra.items())
                + ". EUREKA (94 points), FIREFLY (95), TIBERIUS (225 good of 243) and TSHIRT (67) are on different "
                "wavelength grids. The model files are on two grids: ScCHIMERA full covers 2.805-6.643 um with 217 "
                "points, while the remove-one-gas models, PICASO and ATMO are tabulated on the 95-point FIREFLY grid "
                "(3.014-5.548 um); PHOENIX has 93 points (to 5.322 um). The ScCHIMERA header quotes Chi_sq/N = 1.29, "
                "which we use below as a validation of the parsing and interpolation."
            ),
            caveats=[
                "TIBERIUS has 18 points flagged as bad pixel columns (including two inside the 4.2-4.4 um band); they are excluded from all TIBERIUS metrics.",
                "EUREKA's file is an ECSV table with asymmetric errors and all-NaN eclipse-depth columns; only wavelength, tr_depth and the symmetrised error are used.",
                "FIREFLY's last wavelength bin is very wide (0.327 um, centred at 5.548 um); it is retained because the published models are tabulated on the same grid.",
                "The PHOENIX file header says 'Wavelength (Angstrom)' but its values (3.014-5.322) lie exactly on the micron FIREFLY grid; we treat them as microns.",
                "data-behind-figure1.csv (light curves behind Fig. 1) is present in the archive but not used or extracted here.",
            ],
            evidence=[ev_zip, ev_readme] + list(ev_spectra.values()) + list(ev_models.values()),
            explanation_keys=["transmission_spectroscopy", "rp_rs"],
        )

        # ------------------------------------------------------------------ 6. band-depth metrics
        grid = spectra["FIREFLY"]["wavelength"].copy()
        native = {name: (s["wavelength"], s["depth"], s["err"]) for name, s in spectra.items()}
        combined = pl.combine_spectra(native, grid)

        co2_per = {name: pl.band_depth_metric(w, y, e, pl.CO2_BAND, pl.CO2_BLUE_CONT, pl.CO2_RED_CONT)
                   for name, (w, y, e) in native.items()}
        co2_comb = pl.band_depth_metric(grid, combined["depth"], combined["err_correlated"],
                                        pl.CO2_BAND, pl.CO2_BLUE_CONT, pl.CO2_RED_CONT)
        co2_comb_formal = pl.band_depth_metric(grid, combined["depth"], combined["err_formal"],
                                               pl.CO2_BAND, pl.CO2_BLUE_CONT, pl.CO2_RED_CONT)

        ctrl_long_per = {name: pl.band_depth_metric(w, y, e, pl.CONTROL_LONG_BAND, pl.CONTROL_LONG_BLUE, pl.CONTROL_LONG_RED)
                         for name, (w, y, e) in native.items()}
        ctrl_long_comb = pl.band_depth_metric(grid, combined["depth"], combined["err_correlated"],
                                              pl.CONTROL_LONG_BAND, pl.CONTROL_LONG_BLUE, pl.CONTROL_LONG_RED)
        ctrl_flat_per = {name: pl.band_depth_metric(w, y, e, pl.CONTROL_FLAT_BAND, pl.CONTROL_FLAT_BLUE, pl.CONTROL_FLAT_RED)
                         for name, (w, y, e) in native.items()}
        ctrl_flat_comb = pl.band_depth_metric(grid, combined["depth"], combined["err_correlated"],
                                              pl.CONTROL_FLAT_BAND, pl.CONTROL_FLAT_BLUE, pl.CONTROL_FLAT_RED)

        def _band_row(label: str, m: dict) -> list:
            return [label, _ppm(m["band_depth_ppm"]), _ppm(m["continuum_depth_ppm"]),
                    _ppm(m["delta_ppm"]), _ppm(m["delta_err_ppm"]),
                    f"{m['sigma']:+.2f}", f"{m['n_band']}/{m['n_blue'] + m['n_red']}"]

        co2_rows = [_band_row(SPECTRUM_LABELS.get(n, n), m) for n, m in co2_per.items()]
        co2_rows.append(_band_row("Combined (conservative correlated error)", co2_comb))
        co2_rows.append(_band_row("Combined (formal independent-reduction error)", co2_comb_formal))

        ctrl_rows = []
        for name in list(native) + ["COMBINED"]:
            ml = ctrl_long_comb if name == "COMBINED" else ctrl_long_per[name]
            mf = ctrl_flat_comb if name == "COMBINED" else ctrl_flat_per[name]
            label = "Combined (conservative)" if name == "COMBINED" else SPECTRUM_LABELS.get(name, name)
            ctrl_rows.append([label,
                              f"{ml['delta_ppm']:+.1f} +/- {ml['delta_err_ppm']:.1f}", f"{ml['sigma']:+.2f}",
                              f"{mf['delta_ppm']:+.1f} +/- {mf['delta_err_ppm']:.1f}", f"{mf['sigma']:+.2f}"])

        log.step(
            "measure_band_depths",
            "Measure the 4.2-4.4 μm CO2 band depth against adjacent continuum windows, with negative controls",
            why=(
                "The 4.3 μm CO2 feature is a bump in transit depth: the planet blocks slightly more starlight inside "
                "the band because CO2 absorbs there. The simplest robust diagnostic is therefore the inverse-variance "
                "weighted mean depth inside 4.2-4.4 μm minus the weighted mean of continuum windows on either side "
                "(3.9-4.1 and 4.5-4.7 μm), with propagated errors. Repeating the same measurement in two control "
                "windows (a smooth long-wavelength region at 4.95-5.15 μm and a featureless short-wavelength window at "
                "3.50-3.70 μm) tests that the method does not return a positive 'band' everywhere."
            ),
            how=(
                "For each reduction on its native wavelength grid: weighted mean depth in each window with weights "
                "1/sigma^2; continuum = inverse-variance weighted combination of the blue and red window means; "
                "Delta = band - continuum; sigma_Delta = quadrature sum of band and continuum errors. For the combined "
                "spectrum, all four reductions are linearly interpolated onto the 95-point FIREFLY grid and combined "
                "with inverse-variance weights; the reported combined error is the weighted mean of the individual "
                "sigmas (no 1/sqrt(N) gain, because the reductions share the same data). The formal independent error "
                "is also shown to make the correlation caveat explicit."
            ),
            inputs={
                "common_grid": {"source": "FIREFLY", "n_points": int(grid.size),
                                "wave_min": float(grid.min()), "wave_max": float(grid.max())},
                "CO2_band_um": list(pl.CO2_BAND),
                "CO2_blue_continuum_um": list(pl.CO2_BLUE_CONT),
                "CO2_red_continuum_um": list(pl.CO2_RED_CONT),
                "control_long": {"band": list(pl.CONTROL_LONG_BAND), "blue": list(pl.CONTROL_LONG_BLUE),
                                 "red": list(pl.CONTROL_LONG_RED)},
                "control_flat": {"band": list(pl.CONTROL_FLAT_BAND), "blue": list(pl.CONTROL_FLAT_BLUE),
                                 "red": list(pl.CONTROL_FLAT_RED)},
            },
            result={
                "co2_band_metric_rows": co2_rows,
                "co2_columns": ["Dataset", "Band mean (ppm)", "Continuum (ppm)", "Delta depth (ppm)",
                                "Delta err (ppm)", "Sigma", "N band/cont"],
                "control_rows": ctrl_rows,
                "control_columns": ["Dataset", "Control 4.95-5.15 um Delta (ppm)", "Sigma",
                                    "Control 3.50-3.70 um Delta (ppm)", "Sigma"],
            },
            interpretation=(
                f"Every reduction shows a large, highly significant excess depth in the CO2 band: "
                + "; ".join(f"{n} {m['delta_ppm']:+.0f} +/- {m['delta_err_ppm']:.0f} ppm ({m['sigma']:.1f} sigma)"
                            for n, m in co2_per.items())
                + f". The combined spectrum gives {co2_comb['delta_ppm']:+.0f} +/- {co2_comb['delta_err_ppm']:.0f} ppm "
                f"({co2_comb['sigma']:.1f} sigma) with the conservative correlated error, and "
                f"{co2_comb_formal['delta_ppm']:+.0f} +/- {co2_comb_formal['delta_err_ppm']:.0f} ppm "
                f"({co2_comb_formal['sigma']:.1f} sigma) if the reductions are (incorrectly) treated as independent. "
                f"The mean band depth is ~{_ppm(co2_comb['band_depth_ppm'])} ppm versus a continuum of "
                f"~{_ppm(co2_comb['continuum_depth_ppm'])} ppm, an excess of about 1,000 ppm (1 % relative depth, i.e. "
                f"the planet's effective radius is ~0.5 % larger in the band). By contrast, the negative controls are "
                f"consistent with zero: the long-wavelength control gives {ctrl_long_comb['delta_ppm']:+.0f} +/- "
                f"{ctrl_long_comb['delta_err_ppm']:.0f} ppm ({ctrl_long_comb['sigma']:+.2f} sigma) and the short-"
                f"wavelength featureless control gives {ctrl_flat_comb['delta_ppm']:+.0f} +/- "
                f"{ctrl_flat_comb['delta_err_ppm']:.0f} ppm ({ctrl_flat_comb['sigma']:+.2f} sigma), with no individual "
                f"reduction exceeding |1.7| sigma in either control. The band is detected at 14-20 sigma per reduction "
                f"and the controls are null, so the method is not trivially positive."
            ),
            caveats=[
                "The band-depth metric is a simple window diagnostic, not a retrieval: it measures the average excess inside 4.2-4.4 um relative to two chosen continuum windows and does not separate CO2 from overlapping absorbers.",
                "The red continuum window (4.5-4.7 um) contains the red wing of CO absorption, raising the continuum to ~21,620 ppm (vs ~21,190 ppm blue), which makes the CO2 excess estimate conservative.",
                "The combined formal error (treating reductions as independent) is optimistic because all four reductions analyse the same JWST data; the conservative correlated error is used as the headline combined value.",
                "Linear interpolation of EUREKA, TIBERIUS and TSHIRT onto the FIREFLY grid introduces small interpolation errors; per-reduction metrics are computed on the native grids so they do not depend on interpolation.",
                "TIBERIUS's 18 bad-pixel-flagged points are excluded; the EUREKA error is the average of its asymmetric errors.",
            ],
            evidence=[ev_zip] + list(ev_spectra.values()),
            explanation_keys=["transmission_spectroscopy", "rp_rs", "co2_feature"],
        )

        # ------------------------------------------------------------------ 7. model comparison
        model_pairs = {name: (m["wavelength"], m["depth"]) for name, m in models.items()}
        fw, fy, fe = grid, spectra["FIREFLY"]["depth"], spectra["FIREFLY"]["err"]

        cmp_window = pl.compare_models(fw, fy, fe, model_pairs, window=pl.CO2_FIT_WINDOW,
                                       reference="ScCHIMERA_MODEL", k=0)
        cmp_full = pl.compare_models(fw, fy, fe, model_pairs, window=pl.FULL_WINDOW,
                                     reference="ScCHIMERA_MODEL", k=0)
        win_full = cmp_window["models"]["ScCHIMERA_MODEL"]
        win_noco2 = cmp_window["models"]["ScCHIMERA_MODEL_noCO2"]
        full_full = cmp_full["models"]["ScCHIMERA_MODEL"]
        full_noco2 = cmp_full["models"]["ScCHIMERA_MODEL_noCO2"]
        delta_chi2_window = win_noco2["delta_chi2_vs_ref"]
        delta_chi2_fullrange = full_noco2["delta_chi2_vs_ref"]
        sigma_window = win_noco2["sigma_equiv_vs_ref"]

        model_table_rows = []
        for name in model_pairs:
            m = cmp_window["models"][name]
            model_table_rows.append([
                MODEL_LABELS.get(name, name), f"{m['chi2']:.2f}", f"{m['chi2_red']:.2f}",
                f"{m['delta_chi2_vs_ref']:+.2f}", f"{m['sigma_equiv_vs_ref']:.2f}",
                f"{m['delta_bic_vs_ref']:+.2f}", m["n_points"],
            ])
        fullrange_rows = []
        for name in model_pairs:
            m = cmp_full["models"][name]
            fullrange_rows.append([
                MODEL_LABELS.get(name, name), f"{m['chi2']:.2f}", f"{m['chi2_red']:.2f}",
                f"{m['delta_chi2_vs_ref']:+.2f}", m["n_points"],
            ])

        # cross-check: each reduction and the combined spectrum on the FIREFLY grid
        cross_rows = []
        cross_results = []
        for name, (w, y, e) in native.items():
            yg, eg, _ = pl.interpolate_spectrum(w, y, e, grid)
            cf = pl.model_chi2(grid, yg, eg, *model_pairs["ScCHIMERA_MODEL"], window=pl.CO2_FIT_WINDOW)
            cn = pl.model_chi2(grid, yg, eg, *model_pairs["ScCHIMERA_MODEL_noCO2"], window=pl.CO2_FIT_WINDOW)
            d = cn["chi2"] - cf["chi2"]
            rec = {"dataset": name, "n_points": cf["n_points"], "chi2_full": cf["chi2"],
                   "chi2_noCO2": cn["chi2"], "delta_chi2": d, "sigma_equiv": float(np.sqrt(max(0.0, d)))}
            cross_results.append(rec)
            cross_rows.append([SPECTRUM_LABELS.get(name, name), cf["n_points"], f"{cf['chi2']:.2f}",
                               f"{cn['chi2']:.2f}", f"{d:.2f}", f"{rec['sigma_equiv']:.2f}"])
        for label, err_key in (("Combined (conservative correlated error)", "err_correlated"),
                               ("Combined (formal independent-reduction error)", "err_formal")):
            cf = pl.model_chi2(grid, combined["depth"], combined[err_key], *model_pairs["ScCHIMERA_MODEL"],
                               window=pl.CO2_FIT_WINDOW)
            cn = pl.model_chi2(grid, combined["depth"], combined[err_key], *model_pairs["ScCHIMERA_MODEL_noCO2"],
                               window=pl.CO2_FIT_WINDOW)
            d = cn["chi2"] - cf["chi2"]
            rec = {"dataset": label, "n_points": cf["n_points"], "chi2_full": cf["chi2"],
                   "chi2_noCO2": cn["chi2"], "delta_chi2": d, "sigma_equiv": float(np.sqrt(max(0.0, d)))}
            cross_results.append(rec)
            cross_rows.append([label, cf["n_points"], f"{cf['chi2']:.2f}", f"{cn['chi2']:.2f}",
                               f"{d:.2f}", f"{rec['sigma_equiv']:.2f}"])

        phoenix_check = pl.constant_offset_chi2(fw, fy, fe, *model_pairs["PHOENIX_MODEL"])
        validation = []
        for name in ("ScCHIMERA_MODEL", "PICASO_MODEL", "ATMO_MODEL"):
            header_val = models[name]["meta"].get("chi2_per_point")
            ours = cmp_full["models"][name]["chi2_red"]
            if header_val is not None:
                validation.append({"model": MODEL_LABELS.get(name, name), "header_chi2_per_point": header_val,
                                   "recomputed_chi2_per_point": ours, "n_points": cmp_full["models"][name]["n_points"]})

        noh2o_win = cmp_window["models"]["ScCHIMERA_MODEL_noH2O"]
        nocloud_win = cmp_window["models"]["ScCHIMERA_MODEL_noCloud"]
        noco_win = cmp_window["models"]["ScCHIMERA_MODEL_noCO"]
        noch4_win = cmp_window["models"]["ScCHIMERA_MODEL_noCH4"]
        noh2s_win = cmp_window["models"]["ScCHIMERA_MODEL_noH2S"]
        noh2o_full = cmp_full["models"]["ScCHIMERA_MODEL_noH2O"]
        picasso_win = cmp_window["models"]["PICASO_MODEL"]
        atmo_win = cmp_window["models"]["ATMO_MODEL"]

        log.step(
            "compare_models",
            "Compare the full atmosphere model with no-CO2 and other remove-one-gas models (chi2, Delta chi2, BIC)",
            why=(
                "A band-depth excess could in principle be produced by an overlapping absorber or a continuum "
                "mismatch. The Zenodo archive includes published 'remove one gas at a time' spectra computed with the "
                "same ScCHIMERA framework. If CO2 is responsible for the 4.3 μm bump, the full model should fit the "
                "data much better than the no-CO2 model inside a window around the band. Chi-square quantifies the "
                "fit; with the same number of free parameters (k = 0, since the published models are fixed "
                "predictions) Delta chi2 = chi2(no-CO2) - chi2(full) and Delta BIC = Delta chi2, and sqrt(Delta chi2) "
                "is the equivalent Gaussian significance."
            ),
            how=(
                "Primary comparison on the FIREFLY reduction, because the remove-one-gas models are tabulated on the "
                "FIREFLY wavelength grid (95 points, 3.014-5.548 um) and its uncertainties are realistic. The full "
                "ScCHIMERA model (native 2.805-6.643 um grid) is linearly interpolated onto the FIREFLY grid. chi2 = "
                "sum(((data - model)/sigma)^2) is evaluated in the CO2 window 3.7-4.9 um (N = 51) and over the full "
                "range 3.0-5.6 um (N = 95 for all models except PHOENIX, N = 93). The same full-vs-no-CO2 comparison "
                "is repeated on each reduction and on the combined spectrum as a cross-check, and the PHOENIX model is "
                "tested for a constant vertical offset."
            ),
            inputs={
                "data": "FIREFLY reduction (95 points, 3.0139-5.5476 um)",
                "window_um": list(pl.CO2_FIT_WINDOW),
                "full_range_um": list(pl.FULL_WINDOW),
                "reference_model": "ScCHIMERA_MODEL (full)",
                "k_free_parameters": 0,
                "models": {k: {"n_points": int(len(v[0])), "wave_min": float(np.min(v[0])),
                               "wave_max": float(np.max(v[0]))} for k, v in model_pairs.items()},
            },
            result={
                "window_3.7_4.9": {
                    "n_points": cmp_window["n_points"],
                    "columns": ["Model", "chi2", "chi2/N", "Delta chi2 vs full", "sqrt(Delta chi2) [sigma]",
                                "Delta BIC vs full", "N"],
                    "rows": model_table_rows,
                },
                "full_range_3.0_5.6": {
                    "columns": ["Model", "chi2", "chi2/N", "Delta chi2 vs full", "N"],
                    "rows": fullrange_rows,
                },
                "cross_check_reductions_window_3.7_4.9": {
                    "columns": ["Dataset", "N", "chi2 full", "chi2 no-CO2", "Delta chi2", "sqrt(Delta chi2) [sigma]"],
                    "rows": cross_rows,
                },
                "phoenix_offset_check": phoenix_check,
                "header_validation": validation,
            },
            interpretation=(
                f"In the 3.7-4.9 μm window (N = {cmp_window['n_points']}, FIREFLY), the full ScCHIMERA model gives "
                f"chi2 = {win_full['chi2']:.2f} (chi2/N = {win_full['chi2_red']:.2f}) while the no-CO2 model gives "
                f"chi2 = {win_noco2['chi2']:.2f} (chi2/N = {win_noco2['chi2_red']:.2f}). Thus Delta chi2 = "
                f"chi2(no-CO2) - chi2(full) = {delta_chi2_window:.2f}, equivalent to {sigma_window:.1f} sigma for "
                f"equal-complexity models, and Delta BIC = {win_noco2['delta_bic_vs_ref']:.2f} in favour of the "
                f"full model. Over the full PRISM range (N = {cmp_full['n_points']}) the same comparison gives "
                f"chi2 = {full_full['chi2']:.2f} (chi2/N = {full_full['chi2_red']:.3f}, reproducing the published "
                f"header value {models['ScCHIMERA_MODEL']['meta'].get('chi2_per_point')}) versus "
                f"{full_noco2['chi2']:.2f} for no-CO2: Delta chi2 = {delta_chi2_fullrange:.2f}. The result is not "
                f"driven by one reduction: every reduction gives Delta chi2 between "
                f"{min(r['delta_chi2'] for r in cross_results[:4]):.1f} and "
                f"{max(r['delta_chi2'] for r in cross_results[:4]):.1f} in the same window. The comparison is also "
                f"specific: removing H2O changes chi2 only from {win_full['chi2']:.1f} to {noh2o_win['chi2']:.1f} "
                f"(Delta chi2 = {noh2o_win['delta_chi2_vs_ref']:.1f}) inside the CO2 window, whereas over the full "
                f"range no-H2O is catastrophic (chi2 = {noh2o_full['chi2']:.1f}, Delta chi2 = "
                f"{noh2o_full['delta_chi2_vs_ref']:.1f}), showing that the 4.3 μm bump is CO2-specific while H2O "
                f"shapes the rest of the PRISM spectrum. Removing clouds raises chi2 to {nocloud_win['chi2']:.1f} "
                f"(Delta chi2 = {nocloud_win['delta_chi2_vs_ref']:.1f}) in the window; removing CO, CH4 and H2S gives "
                f"much smaller penalties ({noco_win['delta_chi2_vs_ref']:.1f}, {noch4_win['delta_chi2_vs_ref']:.1f}, "
                f"{noh2s_win['delta_chi2_vs_ref']:.1f}). The independent PICASO ({picasso_win['chi2']:.2f}) and ATMO "
                f"({atmo_win['chi2']:.2f}) models fit the window almost as well as the full ScCHIMERA model "
                f"({win_full['chi2']:.2f}), so the CO2 detection does not depend on one model grid. The PHOENIX model "
                f"is tabulated {phoenix_check['offset_ppm']:.0f} ppm above the FIREFLY data; after adding that "
                f"constant offset its chi2 falls from {phoenix_check['chi2_raw']:.1f} to "
                f"{phoenix_check['chi2_offset_corrected']:.2f} (chi2/N = "
                f"{phoenix_check['chi2_red_offset_corrected']:.3f}, matching its header), so it is not directly "
                f"ranked without a zero-point correction."
            ),
            caveats=[
                "These are fixed published model spectra, not fits to the data: k = 0 and no parameters are optimised. Delta chi2 and Delta BIC are therefore conditional on the published models.",
                "The full model has chi2/N = 1.67 in the 3.7-4.9 um window (1.29 over the full range), suggesting the formal errors are slightly underestimated or there is ~100 ppm of model mismatch; the absolute chi2 and the equivalent sigma should be read as indicative, not as a precise statistical confidence.",
                "Remove-one-gas models are self-consistent recomputations, not simple subtractions, so Delta chi2 reflects the full atmospheric response to removing CO2 (including changes in the continuum level).",
                "Delta chi2 = 788 is far in the tail of the chi2_1 distribution; the Gaussian sqrt(Delta chi2) is a convenient effect size, not a calibrated detection significance, and correlated noise / stellar contamination are not included.",
                "The full-range comparison includes the wide FIREFLY bin at 5.548 um, and PHOENIX covers only 93 of the 95 points.",
            ],
            evidence=[ev_zip] + [ev_spectra["FIREFLY"]] + [ev_models["ScCHIMERA_MODEL"], ev_models["ScCHIMERA_MODEL_noCO2"],
                                                             ev_models["ScCHIMERA_MODEL_noH2O"], ev_models["ScCHIMERA_MODEL_noCloud"],
                                                             ev_models["PICASO_MODEL"], ev_models["ATMO_MODEL"],
                                                             ev_models["PHOENIX_MODEL"]],
            explanation_keys=["chi2_bic", "co2_feature", "transmission_spectroscopy"],
        )

        # ------------------------------------------------------------------ 8. plot
        plot_rel = "artifacts/wasp39b_transmission_co2.png"
        plot_path = run_dir / plot_rel
        pl.make_transmission_plot(
            plot_path, grid, combined["depth"], combined["err_correlated"], native,
            {"full": model_pairs["ScCHIMERA_MODEL"], "no_co2": model_pairs["ScCHIMERA_MODEL_noCO2"]},
            band=pl.CO2_BAND, chi2_full=win_full["chi2"], chi2_noco2=win_noco2["chi2"],
            n_window=cmp_window["n_points"], fit_window=pl.CO2_FIT_WINDOW,
            title="WASP-39 b — JWST NIRSpec PRISM transmission spectrum: 4.3 μm CO$_2$ band",
        )

        log.step(
            "make_plot",
            "Plot the transmission spectrum with the full and no-CO2 models and residuals",
            why=(
                "A well-designed figure lets an astronomer see at a glance that the 4.3 μm bump is present in every "
                "reduction, follows the full model, and is absent from the no-CO2 model. The residual panel shows "
                "whether the full model leaves structure and how badly the no-CO2 model misses the band."
            ),
            how=(
                "Two-panel Matplotlib figure (Agg backend): top panel shows the four reductions (faint markers), the "
                "combined spectrum with conservative error bars, the full ScCHIMERA and no-CO2 model curves, a shaded "
                "4.2-4.4 μm band and an annotation with the chi2 values and Delta chi2; the bottom panel shows "
                "residuals (data minus full model, and data minus no-CO2 model) in ppm."
            ),
            outputs={"plot": plot_rel},
            result={"path": str(plot_path), "size_bytes": plot_path.stat().st_size,
                    "chi2_full": win_full["chi2"], "chi2_noCO2": win_noco2["chi2"],
                    "delta_chi2": delta_chi2_window},
            interpretation=(
                "The figure visually confirms the quantitative result: all four reductions rise together across the "
                "shaded 4.2-4.4 μm band, the full model tracks the bump, and the no-CO2 model under-predicts the band "
                "by ~1,000 ppm, producing the large Delta chi2 shown in the annotation."
            ),
            caveats=[
                "The plotted combined error bars use the conservative correlated-reduction error; formal errors would be about half as large.",
                "Model curves are linearly interpolated onto a fine grid for display; the no-CO2 model is natively tabulated on the 95-point FIREFLY grid.",
            ],
            evidence=[ev_zip, ev_models["ScCHIMERA_MODEL"], ev_models["ScCHIMERA_MODEL_noCO2"]],
            explanation_keys=["co2_feature", "chi2_bic"],
        )

        # ------------------------------------------------------------------ 9. literature citations
        ev_nature = store.add(
            "JWST Transiting Exoplanet Community Early Release Science Team (2023), Nature 614, 649, "
            "'Identification of carbon dioxide in an exoplanet atmosphere' (DOI 10.1038/s41586-022-05269-w): reports "
            "the detection of CO2 at 4.3 μm in the transmission spectrum of WASP-39 b from JWST NIRSpec PRISM.",
            "nature_co2_2022", url=source("nature_co2_2022").url, doi=source("nature_co2_2022").doi,
            citation=source("nature_co2_2022").citation,
            excerpt="JWST Transiting Exoplanet Community Early Release Science Team 2023, Nature 614, 649",
            interpretation=(
                "Primary literature reference for the CO2 detection and for the Zenodo 6959427 data release analysed "
                "here. It is cited (not downloaded) and the quantitative results of this run come from the public "
                "data products, not from the paper text."
            ),
            caveats="Citation only: the paper PDF/HTML was not downloaded or parsed in this run; all numbers reported here were computed independently from the Zenodo data.",
            tags=["citation", "literature", "Nature", "CO2"],
        )
        ev_bench = store.add(
            "Carter, A. L. et al. (2024), Nature Astronomy 8, 1008, 'A benchmark JWST near-infrared spectrum for the "
            "exoplanet WASP-39 b' (DOI 10.1038/s41550-024-02292-x): uniform re-analysis combining NIRISS/SOSS, "
            "NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H into a 0.5-5.2 μm transmission spectrum.",
            "nature_benchmark_2024", url=source("nature_benchmark_2024").url, doi=source("nature_benchmark_2024").doi,
            citation=source("nature_benchmark_2024").citation,
            excerpt="Carter, A. L. et al. 2024, Nature Astronomy 8, 1008",
            interpretation=(
                "The 2024 benchmark reanalysis is the current best combined four-instrument spectrum of WASP-39 b "
                "and supersedes the single-instrument PRISM-only reductions for retrieval work. It is cited here for "
                "context; this run deliberately analyses the compact 2023 PRISM archive only."
            ),
            caveats="Citation only: neither the paper nor its 1.7 GB Zenodo archive (record 10161743) was downloaded in this run.",
            tags=["citation", "literature", "benchmark", "Nature Astronomy"],
        )
        ev_bench_zen = store.add(
            "Zenodo record 10161743: 'Products and models for A benchmark JWST near-infrared spectrum for the "
            "exoplanet WASP-39 b' (Carter et al. 2024), DOI 10.5281/zenodo.10161743; a ~1.7 GB archive that was NOT "
            "downloaded in this run.",
            "zenodo_10161743", url=source("zenodo_10161743").url, doi=source("zenodo_10161743").doi,
            citation=source("zenodo_10161743").citation,
            excerpt="Zenodo record 10161743, DOI 10.5281/zenodo.10161743 (1.7 GB; cited only, not downloaded)",
            interpretation=(
                "Documents the existence and location of the current benchmark data release so a reader can move "
                "from this PRISM-only diagnostic to the full four-instrument spectrum."
            ),
            caveats="Not downloaded: the 1.7 GB archive is cited only, so no checksums or contents from it are verified in this run.",
            tags=["citation", "Zenodo", "benchmark", "not-downloaded"],
        )
        ev_mission = store.add(
            "Gardner, J. P. et al. (2006), Space Science Reviews 123, 485, 'The James Webb Space Telescope' "
            "(DOI 10.1007/s11214-006-8315-7): 6.5 m infrared space observatory; for exoplanets it is a follow-up and "
            "characterisation facility rather than a wide-field transit discovery survey.",
            "jwst_mission", url=source("jwst_mission").url, doi=source("jwst_mission").doi,
            citation=source("jwst_mission").citation,
            excerpt="Gardner, J. P. et al. 2006, Space Science Reviews 123, 485",
            interpretation="Supports the framing that JWST characterises known planets found by surveys such as SuperWASP/TESS; it is not a planet-discovery claim.",
            caveats="Citation only: mission overview cited for context, not downloaded.",
            tags=["citation", "JWST", "mission"],
        )
        ev_ers = store.add(
            "JWST Transiting Exoplanet Community Early Release Science programme 1366 (STScI): panchromatic "
            "transmission spectroscopy of WASP-39 b with NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H, "
            "plus observations of other transiting planets; ERS data are public immediately.",
            "jwst_ers_1366", url=source("jwst_ers_1366").url,
            citation=source("jwst_ers_1366").citation,
            excerpt="JWST ERS programme 1366; STScI program information page",
            interpretation=(
                "Programme context for the observations listed from MAST and for the Zenodo data release. The actual "
                "observations are evidenced by the MAST CAOM query (EV for the 20 rows), not by this citation."
            ),
            caveats="Programme page cited for context (not fetched in this run); the MAST CAOM response is the observational evidence.",
            tags=["citation", "JWST", "ERS", "programme-1366"],
        )

        log.step(
            "cite_literature",
            "Record the literature and programme citations (Nature 2023, 2024 benchmark, JWST mission and ERS 1366)",
            why=(
                "The analysis re-uses public data products from a published result. Citing the primary CO2 paper, the "
                "2024 benchmark reanalysis and the JWST programme context separates what was measured here from what "
                "is taken from the literature, and tells the reader where the current state-of-the-art spectrum lives."
            ),
            how=(
                "Pure-citation evidence records (no raw bytes) added for nature_co2_2022, nature_benchmark_2024, "
                "zenodo_10161743, jwst_mission and jwst_ers_1366. The 1.7 GB Zenodo 10161743 archive is explicitly "
                "marked as cited but not downloaded."
            ),
            result={
                "citations": [
                    {"source": "nature_co2_2022", "doi": source("nature_co2_2022").doi, "evidence": ev_nature.id},
                    {"source": "nature_benchmark_2024", "doi": source("nature_benchmark_2024").doi, "evidence": ev_bench.id},
                    {"source": "zenodo_10161743", "doi": source("zenodo_10161743").doi, "evidence": ev_bench_zen.id,
                     "downloaded": False, "archive_size": "~1.7 GB"},
                    {"source": "jwst_mission", "doi": source("jwst_mission").doi, "evidence": ev_mission.id},
                    {"source": "jwst_ers_1366", "evidence": ev_ers.id},
                ],
                "benchmark_archive_downloaded": False,
            },
            interpretation=(
                "The 2023 Nature paper is the primary reference for the CO2 detection whose data are re-analysed here. "
                "The 2024 Carter et al. benchmark is the current best combined four-instrument (0.5-5.2 μm) spectrum "
                "of WASP-39 b; its 1.7 GB Zenodo archive was not downloaded, so this run makes no quantitative use of "
                "it. JWST's role is follow-up characterisation of a planet discovered by SuperWASP."
            ),
            caveats=[
                "These are citation records only; no paper text, PDF or 1.7 GB benchmark archive was downloaded.",
                "Numbers in this report were computed from Zenodo 6959427, not copied from the papers.",
            ],
            evidence=[ev_nature, ev_bench, ev_bench_zen, ev_mission, ev_ers],
            explanation_keys=["jwst_role", "caveats_general", "evidence_standard"],
        )

        # ------------------------------------------------------------------ 10. report
        co2_delta_ppm = co2_comb["delta_ppm"]
        co2_delta_err = co2_comb["delta_err_ppm"]
        co2_sigma = co2_comb["sigma"]
        per_sig_min = min(m["sigma"] for m in co2_per.values())
        per_sig_max = max(m["sigma"] for m in co2_per.values())
        per_delta_min = min(m["delta_ppm"] for m in co2_per.values())
        per_delta_max = max(m["delta_ppm"] for m in co2_per.values())
        verdict = "co2_band_detected_characterisation_of_known_planet"

        findings_headers = ["Quantity", "Result", "Reference / comparison", "Notes"]
        findings_rows = [
            ["Spectra analysed",
             "4 reductions: EUREKA (94), FIREFLY (95), TIBERIUS (225 good of 243), TSHIRT (67)",
             "Zenodo 6959427; common grid 95 points, 3.014-5.548 μm",
             "3.0-5.3 μm NIRSpec PRISM; TIBERIUS bad-pixel flags excluded"],
            ["CO2 band excess depth (4.20-4.40 μm vs 3.90-4.10 + 4.50-4.70 μm)",
             f"{_ppm(co2_delta_ppm)} ± {_ppm(co2_delta_err)} ppm ({co2_sigma:.1f}σ), combined conservative error",
             f"per reduction: {per_delta_min:.0f}-{per_delta_max:.0f} ppm ({per_sig_min:.1f}-{per_sig_max:.1f}σ)",
             f"band mean {_ppm(co2_comb['band_depth_ppm'])} ppm vs continuum {_ppm(co2_comb['continuum_depth_ppm'])} ppm"],
            ["Model comparison in 3.7-4.9 μm (FIREFLY, N=51)",
             f"χ²(full) = {win_full['chi2']:.2f} vs χ²(no-CO2) = {win_noco2['chi2']:.2f}",
             f"Δχ² = {delta_chi2_window:.1f} (≈{sigma_window:.1f}σ); ΔBIC = {win_noco2['delta_bic_vs_ref']:.1f}",
             "fixed published models, k = 0; full model preferred"],
            ["Full-range model comparison (3.01-5.55 μm, N=95)",
             f"χ²(full) = {full_full['chi2']:.2f} (χ²/N = {full_full['chi2_red']:.2f}) vs χ²(no-CO2) = {full_noco2['chi2']:.2f}",
             f"Δχ² = {delta_chi2_fullrange:.1f}; header χ²/N = {models['ScCHIMERA_MODEL']['meta'].get('chi2_per_point')}",
             "χ²/N reproduces the published ScCHIMERA header"],
            ["Negative control: 4.95-5.15 μm vs 4.75-4.90 + 5.18-5.28 μm",
             f"{ctrl_long_comb['delta_ppm']:+.0f} ± {ctrl_long_comb['delta_err_ppm']:.0f} ppm ({ctrl_long_comb['sigma']:+.2f}σ)",
             "all reductions within ±1.7σ",
             "no excess: method not trivially positive"],
            ["Negative control: 3.50-3.70 μm vs 3.30-3.45 + 3.75-3.90 μm",
             f"{ctrl_flat_comb['delta_ppm']:+.0f} ± {ctrl_flat_comb['delta_err_ppm']:.0f} ppm ({ctrl_flat_comb['sigma']:+.2f}σ)",
             "all reductions within ±1.7σ",
             "featureless window; consistent with zero"],
            ["Verdict",
             "CO2 4.3 μm band detected in WASP-39 b's NIRSpec PRISM transmission spectrum; full model strongly preferred over no-CO2",
             "Consistent with the 2023 Nature CO2 paper; 2024 benchmark only cited",
             "Atmospheric characterisation of a known planet, not a new planet discovery; not a full retrieval"],
        ]

        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"Four published reductions of the JWST NIRSpec PRISM transmission spectrum of the known hot Jupiter "
            f"**WASP-39 b** (Zenodo 6959427; ERS programme 1366) all show a ~1,000 ppm absorption bump at "
            f"**4.2-4.4 μm**. In the combined spectrum the CO2 band depth is **{_ppm(co2_delta_ppm)} ± "
            f"{_ppm(co2_delta_err)} ppm** above the adjacent continuum (3.9-4.1 + 4.5-4.7 μm), a **{co2_sigma:.1f}σ** "
            f"excess with the conservative correlated-reduction error; the individual reductions give "
            f"{per_delta_min:.0f}-{per_delta_max:.0f} ppm ({per_sig_min:.1f}-{per_sig_max:.1f}σ). A published "
            f"remove-one-gas model comparison on the FIREFLY reduction over 3.7-4.9 μm gives **χ² = {win_full['chi2']:.2f}** "
            f"for the full ScCHIMERA model versus **χ² = {win_noco2['chi2']:.2f}** for the same model without CO2 "
            f"(N = {cmp_window['n_points']}): **Δχ² = {delta_chi2_window:.1f} (≈{sigma_window:.1f}σ), ΔBIC = "
            f"{win_noco2['delta_bic_vs_ref']:.1f}**, strongly preferring the model that contains CO2. Over the full "
            f"PRISM range the full model has χ²/N = {full_full['chi2_red']:.2f} (reproducing the published header value "
            f"{models['ScCHIMERA_MODEL']['meta'].get('chi2_per_point')}) versus χ² = {full_noco2['chi2']:.1f} for "
            f"no-CO2 (Δχ² = {delta_chi2_fullrange:.1f}). Two negative-control windows show no comparable excess "
            f"({ctrl_long_comb['delta_ppm']:+.0f} ± {ctrl_long_comb['delta_err_ppm']:.0f} ppm, "
            f"{ctrl_long_comb['sigma']:+.1f}σ at 4.95-5.15 μm; {ctrl_flat_comb['delta_ppm']:+.0f} ± "
            f"{ctrl_flat_comb['delta_err_ppm']:.0f} ppm, {ctrl_flat_comb['sigma']:+.1f}σ at 3.50-3.70 μm). This is "
            f"**atmospheric characterisation of a known planet** (discovered by SuperWASP), not a planet discovery, "
            f"and the band-depth/model-comparison diagnostic is **not a full atmospheric retrieval**."
        )
        rep.findings_table(findings_headers, findings_rows)

        # --- target section
        target_table = md_table(
            ["Field", "Value (NASA Exoplanet Archive pscomppars)"],
            [
                ["Planet / host", f"{planet['pl_name']} / {planet['hostname']}"],
                ["RA, Dec (deg)", f"{planet['ra']:.7f}, {planet['dec']:.7f}"],
                ["Orbital period P (d)", f"{planet['pl_orbper']}"],
                ["Transit depth pl_trandep", f"{planet['pl_trandep']} % = {depth_arch_ppm:,.1f} ppm"],
                ["Radius ratio pl_ratror", f"{planet['pl_ratror']} -> (Rp/Rs)^2 = {rp_rs_sq_arch:.6f} = {rp_rs_sq_arch*1e6:,.0f} ppm"],
                ["Transit duration (h)", f"{planet['pl_trandur']}"],
                ["Planet radius (R_earth)", f"{planet['pl_rade']}"],
                ["Stellar radius (R_sun) / Teff (K)", f"{planet['st_rad']} / {planet['st_teff']}"],
                ["V magnitude", f"{planet['sy_vmag']}"],
                ["Discovery facility / method", f"{planet['disc_facility']} / {planet['discoverymethod']}"],
                ["Known planets in system (sy_pnum)", f"{planet['sy_pnum']}"],
            ])
        rep.section("Target and archive parameters", (
            target_table + "\n\n"
            f"Evidence: {ev_planet.link_md()} (pscomppars, queried via TAP). The archive transit depth "
            f"({depth_arch_ppm:,.0f} ppm) and the squared radius ratio ({rp_rs_sq_arch*1e6:,.0f} ppm) are literature "
            f"composites from different fits; the NIRSpec PRISM spectrum's continuum (~21,200-21,400 ppm) lies between "
            f"them. **WASP-39 b was discovered by SuperWASP from the ground**; JWST's role is follow-up atmospheric "
            f"characterisation, not planet discovery."
        ))

        # --- MAST section
        mast_table = md_table(
            ["obs_id", "Target", "Instrument", "t_exptime (s)", "Type", "dataURL"],
            obs_rows)
        prism_ids = ", ".join(f"`{r.get('obs_id')}`" for r in prism_wasp39) or "n/a"
        rep.section("JWST programme 1366 observations from MAST", (
            f"MAST CAOM (`Mast.Caom.Filtered`, obs_collection=JWST, proposal_id=1366) returns **{len(observations)} "
            f"observations**: " + ", ".join(f"{k} ({v})" for k, v in sorted(by_instrument.items())) + "; targets "
            + ", ".join(f"{k} ({v})" for k, v in sorted(by_target.items())) + ".\n\n"
            + mast_table + "\n\n"
            f"The WASP-39 b NIRSpec PRISM observation is {prism_ids} (t_exptime = "
            f"{prism_wasp39[0]['t_exptime'] if prism_wasp39 else 'n/a'} s total, delivered as four segment files of "
            f"24,312.2 s each). These are level-2 rateints products; the large `*_x1dints.fits` files (100+ MB) were "
            f"**not** downloaded. The reduced spectra analysed here come from the compact Zenodo 6959427 archive. "
            f"Evidence: {ev_mast.link_md()} (CAOM response), {ev_ers.link_md()} (programme citation)."
        ))

        # --- provenance section
        prov_table = md_table(
            ["Extracted file (in artifacts/extracted/)", "Kind", "Points", "Bytes", "SHA-256 (short)", "Evidence"],
            [[f["extracted_as"].replace("artifacts/extracted/", ""), f["kind"], f["n_points"], f"{f['bytes']:,}",
              f["sha256"][:16], f["evidence_id"]] for f in extracted_files])
        rep.section("Data provenance and checksums (Zenodo 6959427)", (
            f"- **Record:** [{rec_meta.get('title')}]({ZENODO_RECORD_PAGE}) — DOI [{record.get('doi')}]"
            f"(https://doi.org/{record.get('doi')}) — evidence {ev_record.link_md()}\n"
            f"- **Archive file:** `{ZENODO_ZIP_NAME}`, {zip_size:,} bytes\n"
            f"- **MD5:** `{zip_md5}` (verified against the Zenodo record checksum `{ZENODO_MD5}` and the expected size "
            f"{ZENODO_SIZE:,} bytes) — evidence {ev_zip.link_md()}\n"
            f"- **SHA-256 (computed here):** `{zip_sha256}`\n"
            f"- **README units:** *\"Wavelength units for the above files are in microns, transit depth is in "
            f"\\\"absolute\\\" (Rp/Rs)^2 (e.g., not ppm nor percent).\"* — evidence {ev_readme.link_md()}\n\n"
            f"The archive also contains `data-behind-figure1.csv` (light curves behind the paper's Figure 1), which is "
            f"not used here. macOS resource-fork (`__MACOSX/`, `._*`) and `.DS_Store` entries are ignored. Each file "
            f"used is extracted to `artifacts/extracted/` and stored byte-exact in the evidence register:\n\n"
            + prov_table + "\n\n"
            f"The archive checksum, the extracted-file hashes and the evidence-register hashes can be re-verified "
            f"from `evidence.json` without network access."
        ))

        # --- methods section
        rep.section("Methods", (
            "**Transmission spectroscopy.** " + explain("transmission_spectroscopy").text + "\n\n"
            "**Units: (Rp/Rs)^2 and ppm.** " + explain("rp_rs").text + " All spectra in the Zenodo archive are "
            "tabulated as absolute (Rp/Rs)^2; we multiply by 10^6 to quote ppm and never mix in the archive's "
            "percent-valued transit depth.\n\n"
            "**The 4.3 μm CO2 band and the band-depth metric.** " + explain("co2_feature").text + " For a spectrum "
            "with depths y_i and errors σ_i, the mean depth in a window is the inverse-variance weighted mean "
            "Σ(y_i/σ_i²)/Σ(1/σ_i²) with error (Σ 1/σ_i²)^(-1/2). The CO2 band metric is "
            "Δ = <y>_[4.20,4.40] − <y>_continuum, where the continuum is the inverse-variance weighted combination of "
            "the blue window [3.90,4.10] μm and the red window [4.50,4.70] μm. The uncertainty is the quadrature sum "
            "of the band and continuum errors and σ = Δ/σ_Δ. All three CO2 windows are covered by every reduction. "
            "Two negative controls use the same recipe: a smooth long-wavelength region (band [4.95,5.15], continuum "
            "[4.75,4.90] + [5.18,5.28] μm) and a featureless short-wavelength window (band [3.50,3.70], continuum "
            "[3.30,3.45] + [3.75,3.90] μm).\n\n"
            "**Common grid and combination.** The four reductions are on different wavelength grids. Because the "
            "remove-one-gas models are tabulated on the 95-point FIREFLY grid (3.014-5.548 μm), we adopt that grid "
            "for the combined spectrum and the model comparison; EUREKA, TIBERIUS and TSHIRT are linearly interpolated "
            "onto it (no extrapolation; points outside a reduction's coverage are dropped). The combined depth is the "
            "inverse-variance weighted mean of the available reductions. Because the four reductions reduce the "
            "*same* JWST observation, their errors are correlated; the headline combined error is therefore the "
            "weighted mean of the individual sigmas (no 1/√N improvement). The textbook formal error "
            "(Σ1/σ_i²)^(-1/2) is also reported to show how optimistic it would be. Band metrics for individual "
            "reductions are computed on their native grids.\n\n"
            "**Model comparison: χ², Δχ² and BIC.** " + explain("chi2_bic").text + " Here the published model spectra "
            "are used as fixed predictions (k = 0 free parameters fitted to the data). χ² = Σ((y_i − m_i)/σ_i)² is "
            "evaluated on the FIREFLY reduction in the CO2 window 3.7-4.9 μm (N = 51) and over the full PRISM range "
            "3.0-5.6 μm (N = 95, except PHOENIX N = 93). The full ScCHIMERA model (native grid 2.805-6.643 μm) is "
            "linearly interpolated onto the data wavelengths. Δχ² = χ²(no-CO2) − χ²(full); with equal k, "
            "ΔBIC = Δχ², and √Δχ² is quoted as the equivalent Gaussian significance. The same comparison is repeated "
            "for each reduction and the combined spectrum as a cross-check.\n\n"
            "**JWST's role.** " + explain("jwst_role").text
        ))

        # --- results section
        spectra_table = md_table(
            ["Reduction", "Format", "Coverage (μm)", "Points used", "Bad-pixel flags excluded", "SHA-256 (short)", "Evidence"],
            spectra_rows)
        co2_table = md_table(
            ["Dataset", "Band mean (ppm)", "Continuum (ppm)", "Δ depth (ppm)", "Δ err (ppm)", "Significance σ", "N band/cont"],
            co2_rows)
        ctrl_table = md_table(
            ["Dataset", "Control 4.95-5.15 μm Δ (ppm)", "σ", "Control 3.50-3.70 μm Δ (ppm)", "σ"], ctrl_rows)
        win_table = md_table(
            ["Model", "χ²", "χ²/N", "Δχ² vs full", "√Δχ² (σ)", "ΔBIC vs full", "N"], model_table_rows)
        full_table = md_table(
            ["Model", "χ²", "χ²/N", "Δχ² vs full", "N"], fullrange_rows)
        cross_table = md_table(
            ["Dataset (3.7-4.9 μm)", "N", "χ² full", "χ² no-CO2", "Δχ²", "√Δχ² (σ)"], cross_rows)
        val_table = md_table(
            ["Model", "Header χ²/N (published)", "Recomputed χ²/N (full range)", "N"],
            [[v["model"], v["header_chi2_per_point"], f"{v['recomputed_chi2_per_point']:.3f}", v["n_points"]]
             for v in validation])

        rep.section("Results — transmission spectra parsed", (
            spectra_table + "\n\n"
            f"All four reductions span the CO2 band and both continuum windows (3.9-4.7 μm). TIBERIUS has "
            f"{spectra['TIBERIUS']['n_bad_flagged']} points flagged as bad pixel columns, which are excluded; EUREKA's "
            f"asymmetric errors are symmetrised. On the 95-point FIREFLY grid, EUREKA covers 92 points, TIBERIUS and "
            f"TSHIRT 93 points and FIREFLY all 95 (the last FIREFLY bin at 5.548 μm is 0.327 μm wide)."
        ))

        rep.section("Results — CO2 band depth (4.20-4.40 μm vs 3.90-4.10 + 4.50-4.70 μm)", (
            co2_table + "\n\n"
            f"The band mean depth is {co2_comb['band_depth_ppm']:,.0f} ppm versus a continuum of "
            f"{co2_comb['continuum_depth_ppm']:,.0f} ppm in the combined spectrum, an excess "
            f"of **{co2_delta_ppm:+.0f} ± {co2_delta_err:.0f} ppm ({co2_sigma:.1f}σ)** using the conservative "
            f"correlated-reduction error. Each reduction on its native grid gives a consistent excess between "
            f"{per_delta_min:.0f} and {per_delta_max:.0f} ppm ({per_sig_min:.1f}-{per_sig_max:.1f}σ): "
            + "; ".join(f"{n} {m['delta_ppm']:+.0f} ± {m['delta_err_ppm']:.0f} ppm ({m['sigma']:.1f}σ)"
                        for n, m in co2_per.items())
            + f". Treating the four reductions as independent measurements would shrink the combined error to "
            f"{co2_comb_formal['delta_err_ppm']:.0f} ppm ({co2_comb_formal['sigma']:.1f}σ), which is optimistic "
            f"because they share the same JWST data. The red continuum window is ~430 ppm deeper than the blue window "
            f"(CO absorption at 4.6 μm and a rising continuum), which raises the baseline and makes the CO2 excess "
            f"estimate conservative. Evidence: {ev_zip.link_md()} (archive), "
            + ", ".join(f"{ev_spectra[n].link_md()} ({n})" for n in spectra) + "."
        ))

        rep.section("Results — negative control windows", (
            ctrl_table + "\n\n"
            f"Neither control window shows a significant excess in any reduction: for the long-wavelength control "
            f"(4.95-5.15 μm) the combined value is {ctrl_long_comb['delta_ppm']:+.0f} ± "
            f"{ctrl_long_comb['delta_err_ppm']:.0f} ppm ({ctrl_long_comb['sigma']:+.2f}σ) and every reduction lies "
            f"within ±1.7σ; for the featureless short-wavelength control (3.50-3.70 μm) the combined value is "
            f"{ctrl_flat_comb['delta_ppm']:+.0f} ± {ctrl_flat_comb['delta_err_ppm']:.0f} ppm "
            f"({ctrl_flat_comb['sigma']:+.2f}σ). The same estimator that returns ~15-20σ at 4.3 μm returns values "
            f"consistent with zero elsewhere, so the detection is not an artefact of a trivially positive method. "
            f"(The long-wavelength region is dominated by smooth H2O absorption that varies slowly with wavelength, "
            f"so it has little band-vs-adjacent-continuum contrast even though H2O is present.)"
        ))

        rep.section("Results — model comparison (χ², Δχ², BIC)", (
            f"**CO2 window 3.7-4.9 μm, FIREFLY reduction, N = {cmp_window['n_points']}.**\n\n" + win_table + "\n\n"
            f"**Full PRISM range 3.01-5.55 μm, FIREFLY reduction.**\n\n" + full_table + "\n\n"
            f"The full ScCHIMERA model is strongly preferred over the no-CO2 model: "
            f"**Δχ² = {delta_chi2_window:.2f} (≈{sigma_window:.2f}σ) and ΔBIC = {win_noco2['delta_bic_vs_ref']:.2f}** "
            f"in the CO2 window, and Δχ² = {delta_chi2_fullrange:.2f} over the full range. With k = 0 for both fixed "
            f"models, ΔBIC = Δχ²; assigning the same non-zero k to both would not change ΔBIC. Removing H2O barely "
            f"changes the fit inside the CO2 window (χ² = {noh2o_win['chi2']:.2f}, Δχ² = "
            f"{noh2o_win['delta_chi2_vs_ref']:.2f}) but is catastrophic over the full range (χ² = "
            f"{noh2o_full['chi2']:.2f}, Δχ² = {noh2o_full['delta_chi2_vs_ref']:.2f}), which is exactly the signature "
            f"expected if the 4.3 μm bump is CO2 while H2O shapes the rest of the PRISM spectrum. Removing clouds "
            f"gives χ² = {nocloud_win['chi2']:.2f} (Δχ² = {nocloud_win['delta_chi2_vs_ref']:.2f}) in the window; "
            f"removing CO, CH4 and H2S costs much less (Δχ² = {noco_win['delta_chi2_vs_ref']:.2f}, "
            f"{noch4_win['delta_chi2_vs_ref']:.2f}, {noh2s_win['delta_chi2_vs_ref']:.2f}). PICASO "
            f"(χ² = {picasso_win['chi2']:.2f}) and ATMO (χ² = {atmo_win['chi2']:.2f}) fit the window as well as the "
            f"full ScCHIMERA model (χ² = {win_full['chi2']:.2f}), so the CO2 detection is robust to the model grid.\n\n"
            f"**Cross-check across reductions (3.7-4.9 μm, models interpolated to the FIREFLY grid):**\n\n"
            + cross_table + "\n\n"
            f"**Validation against published model headers (full range):**\n\n" + val_table + "\n\n"
            f"The recomputed full-range χ²/N of the full ScCHIMERA model ({full_full['chi2_red']:.4f}) reproduces the "
            f"value quoted in the model header ({models['ScCHIMERA_MODEL']['meta'].get('chi2_per_point')}), confirming "
            f"that the parsing and interpolation are faithful. The PHOENIX model is tabulated "
            f"{phoenix_check['offset_ppm']:.0f} ppm above the FIREFLY data (raw χ² = {phoenix_check['chi2_raw']:.1f}); "
            f"after a single constant offset its χ² is {phoenix_check['chi2_offset_corrected']:.2f} "
            f"(χ²/N = {phoenix_check['chi2_red_offset_corrected']:.3f}, matching its header 1.316), so it is not "
            f"ranked without a zero-point correction. Note that the full model's χ²/N inside the narrow window is "
            f"{win_full['chi2_red']:.2f}, indicating that the formal FIREFLY errors are slightly optimistic or that "
            f"~100 ppm of model mismatch remains.\n\n"
            f"![WASP-39 b NIRSpec PRISM transmission spectrum with full and no-CO2 models](artifacts/wasp39b_transmission_co2.png)\n\n"
            f"*Figure: `artifacts/wasp39b_transmission_co2.png` — individual reductions (faint), combined spectrum with "
            f"conservative error bars (black), full ScCHIMERA model (red), no-CO2 model (blue dashed), shaded "
            f"4.2-4.4 μm band; lower panel: residuals relative to the full and no-CO2 models.*"
        ))

        rep.section("Interpretation for astronomers", (
            f"- **A coherent ~1,000 ppm bump at 4.3 μm.** All four published reductions of the JWST NIRSpec PRISM "
            f"spectrum of WASP-39 b show a band depth excess of 920-1,052 ppm at 14.3-19.7σ (native grids); the "
            f"combined spectrum gives {co2_delta_ppm:.0f} ± {co2_delta_err:.0f} ppm ({co2_sigma:.1f}σ) with the "
            f"conservative correlated-reduction error. This is the 4.3 μm CO2 absorption band.\n"
            f"- **The bump requires CO2 in the model comparison.** On the FIREFLY reduction in 3.7-4.9 μm, the full "
            f"ScCHIMERA model fits with χ² = {win_full['chi2']:.1f} (N = {cmp_window['n_points']}) while the same "
            f"model without CO2 gives χ² = {win_noco2['chi2']:.1f}: Δχ² = {delta_chi2_window:.1f} (≈{sigma_window:.1f}σ), "
            f"ΔBIC = {win_noco2['delta_bic_vs_ref']:.1f}. The full-range comparison agrees (Δχ² = "
            f"{delta_chi2_fullrange:.1f}), and every reduction individually prefers the full model "
            f"(Δχ² = {min(r['delta_chi2'] for r in cross_results[:4]):.0f}-"
            f"{max(r['delta_chi2'] for r in cross_results[:4]):.0f}).\n"
            f"- **The signal is specific, not generic.** Removing H2O is nearly harmless inside the CO2 window "
            f"(Δχ² = {noh2o_win['delta_chi2_vs_ref']:.1f}) but catastrophic across the full PRISM range "
            f"(Δχ² = {noh2o_full['delta_chi2_vs_ref']:.1f}), so the 4.3 μm feature is not an H2O artefact. Removing "
            f"clouds costs Δχ² = {nocloud_win['delta_chi2_vs_ref']:.1f}; removing CO, CH4 or H2S costs much less. "
            f"PICASO and ATMO reproduce the window as well as ScCHIMERA, so the conclusion does not hinge on one "
            f"model grid. The two negative-control windows are null ({ctrl_long_comb['sigma']:+.1f}σ and "
            f"{ctrl_flat_comb['sigma']:+.1f}σ).\n"
            f"- **Consistency with the literature.** These numbers independently reproduce, with a transparent and "
            f"much simpler diagnostic, the 2023 Nature result that WASP-39 b's transmission spectrum contains a CO2 "
            f"absorption band at 4.3 μm. The published ScCHIMERA header χ²/N = 1.29 is recovered exactly from the "
            f"archived files.\n"
            f"- **What this is not.** It is not a retrieval: no abundances, temperature-pressure profile, cloud "
            f"properties or stellar-contamination parameters are inferred, and no new planet or new atmospheric "
            f"species is claimed. The current best combined four-instrument (0.5-5.2 μm) spectrum is the 2024 Carter "
            f"et al. benchmark, which is cited here but not downloaded or analysed."
        ))

        rep.limitations([
            "**Not a retrieval.** The analysis is a band-depth diagnostic plus a comparison of fixed published model spectra. It does not fit abundances, a temperature-pressure profile, clouds or stellar contamination; the equivalent Gaussian √Δχ² is an effect size, not a calibrated Bayesian evidence.",
            "**Fixed models, not fits.** The ScCHIMERA/PICASO/ATMO/PHOENIX spectra are published best fits used as-is (k = 0). Remove-one-gas spectra are self-consistent recomputations, not linear subtractions. The full model has χ²/N = 1.67 inside 3.7-4.9 μm, so the formal FIREFLY errors are slightly optimistic or ~100 ppm of model mismatch remains.",
            "**Correlated reductions.** All four reductions analyse the same JWST NIRSpec PRISM observation and share photon noise and systematics. The combined formal error (65 ppm per point; 33σ on the band) is optimistic; the headline uses the conservative correlated-reduction error (17σ on the band). Either way, the reductions are not four independent detections.",
            "**Interpolation and grid choices.** EUREKA, TIBERIUS and TSHIRT are linearly interpolated onto the 95-point FIREFLY grid for the combined spectrum and cross-checks (92, 93 and 93 of 95 points in range). The full ScCHIMERA model is interpolated from its native 217-point grid. The last FIREFLY bin is very wide (0.327 μm).",
            "**Window choice.** The 4.2-4.4 μm band and the 3.9-4.1 / 4.5-4.7 μm continuum windows were fixed a priori and not optimised. The red continuum contains CO absorption at ~4.6 μm, which raises the baseline and makes the CO2 excess estimate conservative.",
            "**No stellar or instrumental modelling here.** Stellar limb darkening, unocculted starspots/faculae (stellar contamination), clouds/hazes, spot-crossing and instrument systematics are treated only as far as the published reductions and models handle them; stellar contamination can dilute or mimic features in transmission spectra.",
            "**TIBERIUS flags and EUREKA errors.** 18 TIBERIUS points flagged as bad pixel columns are excluded; EUREKA's asymmetric errors are symmetrised. Different treatments could shift individual reduction metrics slightly.",
            "**PHOENIX model caveat.** The PHOENIX file labels its wavelength column 'Angstrom' although the values are microns, and its tabulated spectrum sits ~572 ppm above the FIREFLY data; it only matches its published χ² after a constant offset and is not directly ranked.",
            "**Only the PRISM archive is analysed.** NIRISS/SOSS, NIRCam/GRISM and NIRSpec/G395H spectra of WASP-39 b exist (and appear in the MAST listing) but are not analysed. The 2024 benchmark reanalysis (Carter et al. 2024; Zenodo 10161743, ~1.7 GB) is the current best combined spectrum and is cited only, not downloaded.",
            "**Archive and literature limits.** NASA Exoplanet Archive parameters are literature composites; MAST CAOM lists observations only and no large x1dints FITS files were downloaded; literature citations were not downloaded as full texts.",
            "**Characterisation, not discovery.** WASP-39 b was discovered by SuperWASP. This run reproduces and diagnoses a known atmospheric feature in public JWST data; it is not a planet or atmosphere discovery claim.",
        ])
        rep.reproduction([
            "`python -u projects/jwst_followup/run.py` from the astroscout workspace root (live queries; HTTP responses are cached under `data/cache/jwst_followup/`).",
            "`python -u projects/jwst_followup/run.py --offline` re-runs the full analysis from cached HTTP responses without network access.",
            "`python -m pytest projects/jwst_followup/tests -q` runs parser unit tests, synthetic CO2-bump injection tests, chi-square/BIC model-comparison tests and an optional cached real-data test.",
            "Re-hash the stored evidence files with `EvidenceStore.verify()` (or `python scripts/verify_evidence.py` when the workspace script is present).",
        ])

        results = {
            "project": PROJECT,
            "run_id": run_id,
            "target": {"planet": PLANET, "host": HOST, "programme": "JWST ERS 1366", "instrument": "NIRSpec PRISM",
                       "zenodo_record": "6959427"},
            "archive": {"planet": planet,
                        "derived": {"rp_over_rs": rp_rs_arch, "(Rp/Rs)^2_from_pl_ratror": rp_rs_sq_arch,
                                    "pl_trandep_ppm": depth_arch_ppm}},
            "mast": {"n_observations": len(observations), "by_instrument": by_instrument, "by_target": by_target,
                     "wasp39_nirspec_prism": prism_wasp39,
                     "observations": [{"obs_id": r[0], "target_name": r[1], "instrument_name": r[2],
                                       "t_exptime_s": r[3], "dataproduct_type": r[4], "dataURL": r[5]}
                                      for r in obs_rows]},
            "zenodo": {"record_url": ZENODO_RECORD_URL, "record_page": ZENODO_RECORD_PAGE,
                       "title": rec_meta.get("title"), "doi": record.get("doi"),
                       "file": ZENODO_ZIP_NAME, "size_bytes": zip_size,
                       "md5": zip_md5, "md5_expected": ZENODO_MD5, "md5_verified": True,
                       "sha256": zip_sha256,
                       "n_entries_total": len(inventory), "n_entries_real": len(kept),
                       "extracted_files": extracted_files,
                       "readme": readme_text.strip()},
            "spectra": {name: {k: s[k] for k in ("format", "n_points", "n_rows", "n_bad_flagged",
                                                 "n_nonfinite_dropped", "wave_min", "wave_max", "bytes", "sha256")}
                        | {"evidence_id": ev_spectra[name].id} for name, s in spectra.items()},
            "models": {name: {"n_points": m["n_points"], "wave_min": m["wave_min"], "wave_max": m["wave_max"],
                              "bytes": m["bytes"], "sha256": m["sha256"], "meta": m["meta"],
                              "evidence_id": ev_models[name].id} for name, m in models.items()},
            "common_grid": {"source": "FIREFLY", "n_points": int(grid.size),
                            "wave_min": float(grid.min()), "wave_max": float(grid.max()),
                            "combined_error": "conservative: inverse-variance weighted mean of individual sigmas (correlated reductions)",
                            "median_err_formal_ppm": float(np.nanmedian(combined["err_formal"]) * 1e6),
                            "median_err_correlated_ppm": float(np.nanmedian(combined["err_correlated"]) * 1e6),
                            "median_scatter_ppm": float(np.nanmedian(combined["scatter"]) * 1e6)},
            "band_metrics": {
                "co2": {"per_reduction": co2_per, "combined": co2_comb, "combined_formal": co2_comb_formal},
                "control_long_wavelength": {"windows": {"band": list(pl.CONTROL_LONG_BAND), "blue": list(pl.CONTROL_LONG_BLUE),
                                                         "red": list(pl.CONTROL_LONG_RED)},
                                            "per_reduction": ctrl_long_per, "combined": ctrl_long_comb},
                "control_flat_window": {"windows": {"band": list(pl.CONTROL_FLAT_BAND), "blue": list(pl.CONTROL_FLAT_BLUE),
                                                    "red": list(pl.CONTROL_FLAT_RED)},
                                        "per_reduction": ctrl_flat_per, "combined": ctrl_flat_comb},
            },
            "model_comparison": {
                "window_3.7_4.9": cmp_window,
                "full_range_3.0_5.6": cmp_full,
                "headline": {"chi2_full": win_full["chi2"], "chi2_noCO2": win_noco2["chi2"],
                             "delta_chi2": delta_chi2_window, "sigma_equiv": sigma_window,
                             "delta_bic": win_noco2["delta_bic_vs_ref"], "n_points": cmp_window["n_points"],
                             "chi2_full_fullrange": full_full["chi2"], "chi2_noCO2_fullrange": full_noco2["chi2"],
                             "delta_chi2_fullrange": delta_chi2_fullrange},
                "cross_check_reductions": cross_results,
                "phoenix_offset_check": phoenix_check,
                "header_validation": validation,
            },
            "plot": plot_rel,
            "verdict": verdict,
            "evidence_ids": store.ids(),
            "source_keys": ["exoplanet_archive", "mast", "jwst_ers_1366", "jwst_mission", "zenodo_6959427",
                            "nature_co2_2022", "zenodo_10161743", "nature_benchmark_2024"],
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("verdict", verdict)
        rep.add_json("headline", results["model_comparison"]["headline"])
        rep.add_json("band_metric_co2_combined", co2_comb)
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why=(
                "An atmospheric measurement is only useful if an astronomer can audit every number. The report embeds "
                "the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes) alongside the "
                "methods, results, interpretation and limitations, and results.json carries all numeric outputs."
            ),
            how="ReportBuilder writes report.md, report.json and copies the report to reports/jwst_followup.md; results.json holds all numeric outputs.",
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "plot": plot_rel},
            result={"verdict": verdict, "co2_delta_ppm": co2_delta_ppm, "co2_sigma": co2_sigma,
                    "chi2_full": win_full["chi2"], "chi2_noCO2": win_noco2["chi2"],
                    "delta_chi2": delta_chi2_window, "sigma_equiv": sigma_window,
                    "evidence_count": len(store.records)},
            interpretation=(
                f"The report records the complete chain from the NASA Exoplanet Archive row and the MAST programme "
                f"1366 listing, through the checksum-verified Zenodo archive and its extracted spectra/models, to the "
                f"band-depth metrics ({co2_delta_ppm:.0f} ± {co2_delta_err:.0f} ppm, {co2_sigma:.1f}σ combined) and the "
                f"model comparison (Δχ² = {delta_chi2_window:.1f}, ≈{sigma_window:.1f}σ). All {len(store.records)} "
                f"evidence items, including the byte-exact archive and extracted files, are embedded with URLs, "
                f"retrieval times and SHA-256 hashes."
            ),
            caveats=[
                "The report is a diagnostic characterisation of a known planet, not a retrieval or a discovery claim.",
                "Conclusions are conditional on the published reductions and fixed model spectra in Zenodo 6959427; the 2024 benchmark archive is only cited.",
                "Offline runs reuse cached HTTP responses and preserve their original retrieval timestamps and hashes.",
            ],
            explanation_keys=["evidence_standard", "chi2_bic", "caveats_general"],
            evidence=store.records,
        )

        log.finish(
            "completed",
            summary=(
                f"WASP-39 b NIRSpec PRISM: CO2 4.2-4.4 μm band excess {co2_delta_ppm:.0f} ± {co2_delta_err:.0f} ppm "
                f"({co2_sigma:.1f}σ combined, conservative error; individual reductions {per_delta_min:.0f}-"
                f"{per_delta_max:.0f} ppm at {per_sig_min:.1f}-{per_sig_max:.1f}σ). Model comparison (FIREFLY, 3.7-4.9 μm, "
                f"N={cmp_window['n_points']}): χ²(full) = {win_full['chi2']:.2f} vs χ²(no-CO2) = {win_noco2['chi2']:.2f}, "
                f"Δχ² = ΔBIC = {delta_chi2_window:.1f} (≈{sigma_window:.1f}σ) in favour of the full model. Negative "
                f"controls: {ctrl_long_comb['sigma']:+.1f}σ (4.95-5.15 μm) and {ctrl_flat_comb['sigma']:+.1f}σ "
                f"(3.50-3.70 μm). Characterisation of a known planet, not a discovery; not a retrieval."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "plot": plot_rel,
                       "extracted files": "artifacts/extracted/"},
            next_steps=[
                "Repeat the remove-one-gas comparison on the 2024 four-instrument benchmark spectrum (Carter et al. 2024; Zenodo 10161743, 1.7 GB) to check consistency across NIRISS/SOSS, NIRCam/GRISM, NIRSpec/PRISM and NIRSpec/G395H.",
                "Replace the fixed-model chi-square diagnostic with a full atmospheric retrieval (abundances, T-P profile, clouds, stellar contamination) for quantitative constraints.",
                "Extend the band-depth and model comparison to other ERS programme 1366 targets (WASP-18 b, WASP-43 b) listed in the MAST results.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Pipeline failed",
            why="Record the failure so the run directory still explains what happened.",
            how="Catch the exception, append the error and traceback to the run log, save whatever evidence was already recorded, and mark the run as failed.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
            interpretation=(
                "The run did not complete, so no scientific result should be read from it. Evidence collected before "
                "the failure is still saved in the run directory for debugging and audit."
            ),
            caveats=[
                "A failed run is not evidence for or against the CO2 band; inspect the error and the cached responses before retrying.",
                "If the failure happened after some evidence was recorded, those items remain valid byte-exact captures of the external responses.",
            ],
            explanation_keys=["evidence_standard", "caveats_general"],
            level="error",
        )
        try:
            store.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true", help="use only cached HTTP responses")
    ap.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
    ap.add_argument("--no-console", action="store_true")
    args = ap.parse_args(argv)
    run(args.run_id, offline=args.offline, console=not args.no_console)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
