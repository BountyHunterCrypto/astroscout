#!/usr/bin/env python
"""Kepler exoplanet transit-search pipeline (AstroScout project).

Recovers the transiting planet HAT-P-7 b (= Kepler-2 b, KOI-2.01 / K00002.01,
KIC 10666592) from a public Kepler long-cadence PDCSAP light curve (Quarter 2),
vets the detection, and cross-matches it against the NASA Exoplanet Archive
(confirmed-planet ``pscomppars`` table) and the Kepler cumulative KOI table.
Everything is logged with astronomer-facing explanations and recorded as
evidence with URLs, raw responses and SHA-256 hashes.

This is a *recovery* of a known planet used to validate the method; it is not a
new discovery.

Usage:
    python run.py [--offline] [--run-id RUNID] [--no-console]
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, ReportBuilder, RunLogger, angular_sep_arcsec, explain, fmt_num,
    md_table, new_run_dir, new_run_id, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "kepler_exoplanets"
TITLE = "Kepler exoplanet transit search — recovery of HAT-P-7 b (Kepler-2 b, KIC 10666592)"
PLANET = "HAT-P-7 b"
HOST = "HAT-P-7"
KEPLER_NAME = "Kepler-2 b"
KOI_ID = "K00002.01"
KIC = 10666592
BKJD_OFFSET = 2454833.0  # BKJD = BJD - 2454833

PLANET_COLUMNS = ("pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,"
                  "sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag")
KOI_COLUMNS = "kepoi_name,kepler_name,koi_disposition,koi_period,koi_depth,koi_duration,koi_time0bk,koi_model_snr,ra,dec"

# Individual quarter FITS files are fetched from the MAST Download API (the
# CAOM tar archives bundle ~18 quarters and are large).  Candidates are tried
# in order; the first valid FITS file wins.  Note that the "standard" filename
# timestamps are processing/export stamps: the file with timestamp 2010078095331
# actually carries QUARTER = 4 in its header, etc.  Quarter 2 (2009259160929)
# is tried first because it is mid-mission, long-cadence and ~90 d long.
QUARTER_CANDIDATES = [
    {"label": "q2", "timestamp": "2009259160929", "note": "Kepler Quarter 2 (2009-06-20 to 2009-09-17)"},
    {"label": "q3_ts", "timestamp": "2010078095331", "note": "next standard quarter timestamp (header reports QUARTER=4)"},
    {"label": "q1", "timestamp": "2009166043257", "note": "Kepler Quarter 1 (2009-05-13 to 2009-06-17)"},
    {"label": "q4_ts", "timestamp": "2010174085026", "note": "header reports QUARTER=5"},
    {"label": "q5_ts", "timestamp": "2010265121752", "note": "header reports QUARTER=6"},
]
KEPLER_LC_BASE = "mast:Kepler/url/missions/kepler/lightcurves/0106/010666592"


def _safe_tap(client: HttpClient, adql: str, cache_key: str):
    """Run an Exoplanet Archive TAP query; return (rows, response, error_or_None)."""
    try:
        rows, resp = cm.exoplanet_archive_tap(client, adql, cache_key=cache_key)
        return rows, resp, None
    except Exception as exc:  # noqa: BLE001 - optional cross-match must not abort the run
        return [], None, f"{type(exc).__name__}: {exc}"


def run(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        f"Can a blind Box Least Squares search of a public Kepler long-cadence light curve recover the known transiting "
        f"planet {PLANET} (= {KEPLER_NAME}, KOI {KOI_ID}) around {HOST} (KIC {KIC}), and do the recovered parameters "
        f"agree with the NASA Exoplanet Archive and the Kepler KOI table?",
        description=(
            "This pipeline applies the AstroScout transit-search pattern to Kepler: resolve a known planet, find and "
            "download a single-quarter Kepler long-cadence PDCSAP light curve from MAST, clean it, run a blind period "
            "search, vet the candidate with standard false-positive tests (period aliases, odd-even depth, secondary "
            "eclipse), convert the depth to a planet radius, and compare every recovered quantity with the archive values. "
            "It is a *recovery* test on a known planet, which validates the method before it is pointed at unlabelled data."
        ),
        targets={"planet": PLANET, "kepler_name": KEPLER_NAME, "host": HOST, "KIC": KIC, "KOI": KOI_ID},
        data_sources=[
            "NASA Exoplanet Archive TAP (pscomppars, CUMULATIVE Kepler KOI table)",
            "MAST CAOM API (Kepler time-series products for KIC 10666592)",
            "MAST Download API (individual Kepler quarter long-cadence FITS light curve)",
        ],
        astronomer_context=(
            "Kepler monitored ~150,000 stars in a fixed field with 29.4-minute long-cadence photometry, split into ~90-day "
            "quarters. HAT-P-7 b is an ultra-hot Jupiter (P = 2.20474 d, transit depth ~0.6% = 6000 ppm, duration ~3.9 h) "
            "around a bright F-type star (Kp = 9.7, R* ~ 2 R_sun). A 0.6% dip is ~60 times the per-cadence scatter of this "
            "star, so a blind BLS search of even one quarter should recover the planet decisively if the light curve is "
            "cleaned without clipping the transits themselves. HAT-P-7 b also has a genuine, shallow optical occultation "
            "of a few tens of ppm at phase 0.5, which the secondary-eclipse test should find without mistaking it for a "
            "stellar eclipsing binary."
        ),
        explanation_keys=["bls", "transit_depth", "pdcsap", "kepler_cadence", "odd_even", "secondary_eclipse"],
    )

    try:
        # ------------------------------------------------------------------ 1. resolve target
        adql = f"select {PLANET_COLUMNS} from pscomppars where pl_name='{PLANET}'"
        nea_rows, nea_resp = cm.exoplanet_archive_tap(client, adql, cache_key="nea_pscomppars_hat_p_7_b")
        if not nea_rows:
            raise RuntimeError(f"{PLANET} not found in NASA Exoplanet Archive pscomppars")
        planet = nea_rows[0]
        ra0, dec0 = float(planet["ra"]), float(planet["dec"])
        st_rad = float(planet["st_rad"])

        ev_planet = store.add(
            f"NASA Exoplanet Archive (pscomppars) lists {PLANET} around {HOST} as a confirmed transiting planet: "
            f"P = {planet['pl_orbper']} d, transit depth = {planet['pl_trandep']} % (= {float(planet['pl_trandep']) * 1e4:.0f} ppm), "
            f"duration = {planet['pl_trandur']} h, Rp = {planet['pl_rade']} R_earth, R* = {planet['st_rad']} R_sun, "
            f"discovered by {planet['disc_facility']}.",
            "exoplanet_archive", response=nea_resp,
            query={"table": "pscomppars", "ADQL": adql},
            excerpt=json.dumps(to_jsonable(planet)),
            interpretation=(
                "This is the reference ('ground truth') row for a known planet. It supplies the sky coordinates used to "
                "cross-match the Kepler KOI table and find the star in MAST (KIC 10666592), the expected period, depth and "
                "duration used to validate the recovery, and the stellar radius needed to convert the measured depth into "
                "a planet radius. pscomppars holds one composite row per planet, avoiding the multiple publication rows in ps."
            ),
            caveats=(
                "Archive parameters are composite values from the literature and can disagree with individual papers at the "
                "few-percent level. pl_trandep is in percent (0.6 % = 6000 ppm), unlike the KOI table where koi_depth is in ppm."
            ),
            tags=["exoplanet", "confirmed", "ground-truth"],
            links=[f"https://exoplanetarchive.ipac.caltech.edu/overview/{PLANET.replace(' ', '%20')}"],
        )

        # --- Kepler KOI cross-match: (a) by Kepler name string, (b) by position, (c) reject wrong fallback ID
        koi_name_adql = f"select {KOI_COLUMNS} from \"CUMULATIVE\" where kepler_name='{PLANET}'"
        name_rows, name_resp, name_err = _safe_tap(client, koi_name_adql, "nea_koi_kepler_name_hat_p_7_b")
        ev_koi_name = None
        if name_resp is not None:
            ev_koi_name = store.add(
                f"Kepler cumulative KOI table returns {len(name_rows)} row(s) for kepler_name='{PLANET}': the HATNet "
                f"discovery name is not the Kepler name of record (the KOI table lists this planet as {KEPLER_NAME}).",
                "kepler_koi", response=name_resp,
                query={"table": "CUMULATIVE", "ADQL": koi_name_adql},
                excerpt=json.dumps(to_jsonable(name_rows))[:1500] if name_rows else "[] (0 rows returned)",
                interpretation=(
                    "An empty result for a name-only query is a naming mismatch, not evidence against the planet: HAT-P-7 b "
                    "was discovered by HATNet and entered the Kepler catalogues under the Kepler name Kepler-2 b / KOI-2.01. "
                    "It is recorded as an honest negative cross-match before falling back to a positional (cone) query."
                ),
                caveats="The KOI table's kepler_name column only contains Kepler-style names (e.g. 'Kepler-2 b'), never HATNet designations.",
                tags=["KOI", "cross-match", "negative-result"],
            )

        half_deg = 0.02  # ~72 arcsec box half-width; HAT-P-7 b is a bright isolated star
        cone_adql = (f"select {KOI_COLUMNS} from \"CUMULATIVE\" where ra between {ra0 - half_deg:.5f} and {ra0 + half_deg:.5f} "
                     f"and dec between {dec0 - half_deg:.5f} and {dec0 + half_deg:.5f}")
        cone_rows, cone_resp, cone_err = _safe_tap(client, cone_adql, "nea_koi_cone_hat_p_7_b")
        koi: dict = {}
        koi_sep_arcsec = None
        ev_koi = None
        if cone_rows:
            koi = min(cone_rows, key=lambda r: float(angular_sep_arcsec(ra0, dec0, float(r["ra"]), float(r["dec"]))))
            koi_sep_arcsec = float(angular_sep_arcsec(ra0, dec0, float(koi["ra"]), float(koi["dec"])))
        if cone_resp is not None:
            ev_koi = store.add(
                (f"Kepler cumulative KOI table cone search around {PLANET} (RA {ra0:.5f}, Dec {dec0:.5f}, +/-{half_deg} deg) "
                 f"returns {len(cone_rows)} row(s)"
                 + (f": {koi.get('kepoi_name')} / {koi.get('kepler_name')}, disposition {koi.get('koi_disposition')}, "
                    f"koi_period = {koi.get('koi_period')} d, koi_depth = {koi.get('koi_depth')} ppm, "
                    f"koi_duration = {koi.get('koi_duration')} h, koi_model_snr = {koi.get('koi_model_snr')}, "
                    f"separation {koi_sep_arcsec:.2f} arcsec." if koi else ".")),
                "kepler_koi", response=cone_resp,
                query={"table": "CUMULATIVE", "ADQL": cone_adql},
                excerpt=json.dumps(to_jsonable(koi if koi else cone_rows)),
                interpretation=(
                    "This is the positive Kepler cross-match: the KOI table lists HAT-P-7 b under its Kepler name "
                    f"{koi.get('kepler_name')} ({koi.get('kepoi_name')}), disposition {koi.get('koi_disposition')}. "
                    "It is an independent Kepler-specific measurement of the same transit signal (DR25 pipeline): the KOI "
                    "period, depth, duration and epoch are compared with our recovery below. koi_depth is in ppm, "
                    "koi_duration in hours and koi_time0bk in BKJD."
                ),
                caveats=(
                    "The KOI depth (6674.7 ppm) is ~11% deeper than the pscomppars depth (6000 ppm): they come from different "
                    "fits (limb-darkened transit model vs literature composite) and are both retained as reference values. "
                    "koi_time0bk is one transit epoch in BKJD, not the epoch of our quarter."
                ),
                tags=["KOI", "Kepler-2 b", "cross-match"],
                links=[f"https://exoplanetarchive.ipac.caltech.edu/overview/{KEPLER_NAME.replace(' ', '%20')}"],
            )

        # Test the suggested numeric fallback ID and reject it if it is a different star
        fallback_adql = f"select {KOI_COLUMNS} from \"CUMULATIVE\" where kepoi_name='K00255.01'"
        fb_rows, fb_resp, fb_err = _safe_tap(client, fallback_adql, "nea_koi_k00255_01_check")
        rejected_fallback = None
        ev_koi_rejected = None
        if fb_rows:
            fbr = fb_rows[0]
            fb_sep_arcsec = float(angular_sep_arcsec(ra0, dec0, float(fbr["ra"]), float(fbr["dec"])))
            rejected_fallback = {
                "kepoi_name": fbr.get("kepoi_name"), "kepler_name": fbr.get("kepler_name"),
                "koi_period": fbr.get("koi_period"), "separation_deg": fb_sep_arcsec / 3600.0,
                "separation_arcsec": fb_sep_arcsec, "accepted": bool(fb_sep_arcsec < 5.0),
            }
        if fb_resp is not None:
            ev_koi_rejected = store.add(
                (f"KOI lookup of K00255.01 returns {rejected_fallback.get('kepler_name')} at "
                 f"{rejected_fallback.get('separation_deg'):.2f} deg from {PLANET}: a different star, rejected as a cross-match."
                 if rejected_fallback else "KOI lookup of K00255.01 returns no rows."),
                "kepler_koi", response=fb_resp,
                query={"table": "CUMULATIVE", "ADQL": fallback_adql},
                excerpt=json.dumps(to_jsonable(fb_rows))[:1500] if fb_rows else "[] (0 rows returned)",
                interpretation=(
                    "A candidate KOI identifier was checked against the target coordinates before use. The row returned is "
                    "Kepler-505 b, whose position is several degrees away from HAT-P-7; accepting it on the identifier alone "
                    "would attach the wrong planet's parameters to this star. Positional agreement is the deciding test, so "
                    "this row is recorded and rejected."
                ),
                caveats="This evidence item documents a rejected cross-match; it is not used in any comparison with the recovery.",
                tags=["KOI", "cross-match", "rejected"],
            )

        koi_checks = []
        if koi:
            koi_period_diff_ppm = (float(koi["koi_period"]) - float(planet["pl_orbper"])) / float(planet["pl_orbper"]) * 1e6
            koi_checks.append({"check": "KOI position vs pscomppars position",
                               "value": f"separation {koi_sep_arcsec:.2f} arcsec",
                               "verdict": "same star" if koi_sep_arcsec < 5.0 else "position mismatch"})
            koi_checks.append({"check": "KOI period vs pscomppars period",
                               "value": f"{koi['koi_period']} d vs {planet['pl_orbper']} d ({koi_period_diff_ppm:+.1f} ppm)",
                               "verdict": "consistent" if abs(koi_period_diff_ppm) < 1000 else "period mismatch"})
        if rejected_fallback:
            koi_checks.append({"check": "Fallback KOI K00255.01",
                               "value": f"{rejected_fallback['kepler_name']} at {rejected_fallback['separation_deg']:.2f} deg",
                               "verdict": "rejected: different star" if not rejected_fallback["accepted"] else "accepted"})

        log.step(
            "resolve_target",
            "Resolve the target and cross-match it with the NASA Exoplanet Archive and the Kepler KOI table",
            why=(
                "Before searching data we establish what is already known about the target from the authoritative "
                "catalogues. This gives (a) sky coordinates to find the star in the Kepler KOI table and MAST (KIC 10666592), "
                "(b) expected period/depth/duration to validate a recovery, and (c) stellar radius for the radius conversion. "
                "Cross-matching against the archive is also how AstroScout distinguishes a recovered known object from a new candidate."
            ),
            how=(
                "TAP/ADQL queries to the Exoplanet Archive: (1) pscomppars for the confirmed planet row; (2) the Kepler "
                "cumulative KOI table CUMULATIVE by kepler_name='HAT-P-7 b' (returned 0 rows: HAT-P-7 b is not a Kepler name); "
                f"(3) the same table by position (RA +/- {half_deg} deg, Dec +/- {half_deg} deg around the pscomppars position), "
                "which returns K00002.01 / Kepler-2 b at sub-arcsecond separation; (4) a check of KOI K00255.01, which is "
                "rejected because it belongs to a different star several degrees away."
            ),
            inputs={"ADQL (pscomppars)": adql, "ADQL (KOI by name)": koi_name_adql, "ADQL (KOI cone)": cone_adql,
                    "ADQL (KOI K00255.01 check)": fallback_adql},
            result={
                "planet": planet,
                "koi": koi,
                "koi_separation_arcsec": koi_sep_arcsec,
                "koi_lookup": {"by_kepler_name_rows": len(name_rows), "by_kepler_name_error": name_err,
                               "cone_rows": len(cone_rows), "cone_error": cone_err,
                               "rejected_fallback_K00255_01": rejected_fallback, "fallback_error": fb_err},
                "koi_checks": koi_checks,
            },
            interpretation=(
                f"{PLANET} is a confirmed transiting planet discovered by {planet.get('disc_facility')} around {HOST} "
                f"(V = {planet.get('sy_vmag')} mag, R* = {planet['st_rad']} R_sun, Teff = {planet['st_teff']} K). Expected "
                f"period {float(planet['pl_orbper']):.5f} d, depth {planet['pl_trandep']} % = {float(planet['pl_trandep']) * 1e4:.0f} ppm, "
                f"duration {planet['pl_trandur']} h, Rp = {planet['pl_rade']} R_earth. The KOI table lists the same star as "
                f"{koi.get('kepler_name', 'n/a')} ({koi.get('kepoi_name', 'n/a')}, {koi.get('koi_disposition', 'n/a')}) at "
                f"{koi_sep_arcsec if koi_sep_arcsec is not None else float('nan'):.2f} arcsec from the pscomppars position, with "
                f"koi_period = {koi.get('koi_period', 'n/a')} d and koi_depth = {koi.get('koi_depth', 'n/a')} ppm. The name-only "
                f"KOI query returned 0 rows because the Kepler name of record is {KEPLER_NAME}, not {PLANET}."
            ),
            caveats=[
                "Archive parameters are literature composites; the pscomppars depth (6000 ppm) and the KOI DR25 depth (6674.7 ppm) differ by ~11% because they come from different fits.",
                "pscomppars pl_trandep is in percent and the KOI koi_depth is in ppm; unit conversion is applied explicitly before any comparison.",
                "The KOI identifier K00255.01 is Kepler-505 b, a different star; it was rejected on position and is not used.",
                "An empty name-based KOI match is a naming mismatch, not evidence against the planet; the positional cross-match is the authoritative link.",
            ],
            evidence=[e for e in (ev_planet, ev_koi_name, ev_koi, ev_koi_rejected) if e is not None],
            explanation_keys=["crossmatch_radius", "cone_search", "transit_depth"],
            links=[f"https://exoplanetarchive.ipac.caltech.edu/overview/{PLANET.replace(' ', '%20')}"],
        )

        # ------------------------------------------------------------------ 2. MAST product discovery
        mast_request = {
            "service": "Mast.Caom.Filtered", "format": "json",
            "params": {
                "columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type",
                "filters": [
                    {"paramName": "obs_collection", "values": ["Kepler"]},
                    {"paramName": "target_name", "values": ["kplr010666592"]},
                    {"paramName": "dataproduct_type", "values": ["timeseries"]},
                ],
            },
        }
        mast_payload, mast_resp = cm.mast_query(client, mast_request, cache_key="mast_kepler_products_kic10666592")
        products = mast_payload.get("data", [])
        lc_tar = [p for p in products
                  if str(p.get("dataURL", "")).endswith(".tar") and "_lc_" in str(p.get("dataURL", ""))]
        if not lc_tar:
            raise RuntimeError("No Kepler long-cadence light-curve tar product found in MAST response")
        chosen_tar = lc_tar[0]
        tar_url = str(chosen_tar.get("dataURL", ""))
        tar_dir = tar_url.rsplit("/", 1)[0]  # .../lightcurves/0106/010666592

        ev_mast = store.add(
            f"MAST CAOM returns {len(products)} Kepler time-series products for KIC 10666592 (kplr010666592): "
            f"{len(lc_tar)} long-cadence light-curve tar archive (t_exptime = {chosen_tar.get('t_exptime')} s), "
            f"dataURL {tar_url}.",
            "mast", response=mast_resp,
            query=mast_request,
            excerpt=json.dumps(to_jsonable(products)),
            interpretation=(
                "The MAST CAOM query is the authoritative index of Kepler products for this target. The long-cadence tar "
                "(provenance Kepler, t_exptime = 1800 s) bundles the individual quarter light-curve FITS files; its dataURL "
                "fixes the archive directory (.../lightcurves/0106/010666592/) from which a single ~0.5 MB quarter FITS file "
                "can be fetched directly through the MAST Download API instead of downloading the multi-quarter tar."
            ),
            caveats=(
                "The CAOM index lists the bundle tar, not the individual quarter FITS names; those follow the standard "
                "kplr010666592-<timestamp>_llc.fits pattern and are verified by downloading and parsing the FITS header. "
                "The short-cadence (60 s) tar is excluded because this analysis uses long-cadence photometry."
            ),
            tags=["Kepler", "MAST", "product-list"],
            links=[f"https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=KIC%20{KIC}"],
        )

        product_rows = [[p.get("obs_id"), p.get("provenance_name"), p.get("t_exptime"),
                         (p.get("dataURL") or "").split("/")[-1]] for p in products]
        log.step(
            "find_kepler_products",
            "Find the Kepler long-cadence light-curve products in MAST",
            why=(
                "Kepler data are hosted by MAST. We query the CAOM observation index for all time-series products of KIC 10666592 "
                "to obtain the archive dataURL for the long-cadence light curve. Using the official PDCSAP product avoids "
                "re-reducing raw pixels and gives systematics-corrected photometry with error bars."
            ),
            how=(
                "POST Mast.Caom.Filtered with obs_collection=Kepler, target_name=kplr010666592, dataproduct_type=timeseries; "
                "then keep the tar archive whose dataURL contains '_lc_' (long cadence, t_exptime = 1800 s)."
            ),
            inputs=mast_request,
            result={
                "n_products_total": len(products),
                "n_long_cadence_tar": len(lc_tar),
                "selected_tar": chosen_tar,
                "products": products,
            },
            interpretation=(
                f"MAST lists {len(products)} Kepler time-series products for KIC 10666592: the long-cadence light-curve tar "
                f"`{tar_url.rsplit('/', 1)[-1]}` (1800 s cadence) and a short-cadence tar (60 s). The long-cadence tar lives in "
                f"`{tar_dir}/`; we will request individual quarter FITS files from that directory via the MAST Download API "
                "(each ~0.5 MB) rather than the whole tar bundle."
            ),
            caveats=[
                "The tar bundle contains every quarter; individual quarter files are fetched instead because only one ~90-day quarter is needed to recover a P = 2.2 d planet.",
                "The filename timestamp of a Kepler quarter FITS file is a processing stamp, not the quarter number; the FITS header QUARTER keyword is authoritative and is checked after download.",
            ],
            evidence=[ev_mast],
            links=[cm.mast_download_url(tar_url)],
            explanation_keys=["kepler_cadence", "pdcsap"],
        )

        # ------------------------------------------------------------------ 3. download + parse
        lc_resp = None
        chosen_q = None
        attempts: list[dict] = []
        failed_ev = []
        for cand in QUARTER_CANDIDATES:
            fn = f"kplr010666592-{cand['timestamp']}_llc.fits"
            uri = f"{KEPLER_LC_BASE}/{fn}"
            dl_url = cm.mast_download_url(uri)
            cache_key = f"kepler_lc_kic10666592_{cand['label']}"
            try:
                resp = client.get(cm.MAST_DOWNLOAD, params={"uri": uri}, timeout=240, cache_key=cache_key)
            except Exception as exc:  # noqa: BLE001 - try the next quarter
                attempts.append({"label": cand["label"], "filename": fn, "download_url": dl_url,
                                 "ok": False, "error": f"{type(exc).__name__}: {exc}"})
                continue
            is_fits = resp.content[:6] == b"SIMPLE"
            attempt = {"label": cand["label"], "filename": fn, "download_url": dl_url, "status_code": resp.status_code,
                       "bytes": resp.size, "content_type": resp.content_type, "is_fits": is_fits, "from_cache": resp.from_cache,
                       "note": cand["note"]}
            attempts.append(attempt)
            if resp.ok and is_fits:
                lc_resp = resp
                chosen_q = {**cand, "filename": fn, "uri": uri, "download_url": dl_url}
                break
            # record the failed attempt as evidence and move on
            failed_ev.append(store.add(
                f"Attempt to download Kepler long-cadence FITS `{fn}` failed: HTTP {resp.status_code}, {resp.size} bytes, "
                f"content-type {resp.content_type or 'unknown'}, FITS magic present: {is_fits}.",
                "mast", response=resp,
                query={"uri": uri, "download_url": dl_url},
                excerpt=resp.text[:300],
                interpretation=(
                    "The individual-quarter URL pattern did not return a valid FITS light curve for this quarter; the failure "
                    "is recorded so the download trail is complete, and the next candidate quarter is tried."
                ),
                caveats="The response body is an error page, not a light curve, and is not used in the analysis.",
                tags=["Kepler", "light-curve", "failed-attempt"],
            ))

        if lc_resp is None or chosen_q is None:
            raise RuntimeError(f"No Kepler quarter FITS light curve could be downloaded; attempts: {attempts}")

        lc = pl.parse_kepler_lightcurve(lc_resp.content)
        meta = lc["meta"]
        if int(meta.get("KEPLERID") or 0) != KIC:
            raise RuntimeError(f"Downloaded FITS is for KEPLERID={meta.get('KEPLERID')}, expected {KIC}")

        ev_lc = store.add(
            f"Downloaded Kepler long-cadence PDCSAP light curve for KIC {KIC} from MAST: `{chosen_q['filename']}` "
            f"(header QUARTER = {meta.get('QUARTER')}, {len(lc['time'])} cadences, KEPMAG = {meta.get('KEPMAG')}, "
            f"RADIUS = {meta.get('RADIUS')} R_sun, CROWDSAP = {meta.get('CROWDSAP')}, TIMEDEL = {meta.get('TIMEDEL')} d).",
            "mast", response=lc_resp,
            query={"uri": chosen_q["uri"], "download_url": chosen_q["download_url"], "filename": chosen_q["filename"]},
            excerpt=json.dumps(to_jsonable(meta)),
            interpretation=(
                "This FITS file is the primary observational evidence for the transit search: TIME (BKJD = BJD - 2454833), "
                "PDCSAP_FLUX and PDCSAP_FLUX_ERR (e-/s), SAP_FLUX and SAP_QUALITY flags, plus header keywords describing the "
                "target star (KEPLERID, QUARTER, CHANNEL, MODULE, OUTPUT, TEFF, LOGG, RADIUS, KEPMAG, RA_OBJ, DEC_OBJ, "
                "CROWDSAP, FLFRCSAP, TIMEDEL). CROWDSAP near 1 means the aperture is dominated by the target, so the transit "
                "depth is not strongly diluted by contaminating stars."
            ),
            caveats=(
                "PDCSAP_FLUX is already corrected for crowding using CROWDSAP; the true astrophysical depth is the PDCSAP depth. "
                "The raw flux is in electrons per second (~1.04e6 e-/s for this Kp = 9.7 star) and must be normalised. Kepler "
                "long-cadence samples integrate 29.4 minutes, which smears ingress/egress and slightly dilutes short transits. "
                "Quarter 2 contains gaps and thruster/rolling-band quality flags, so the clean cadence count is roughly half the raw rows."
            ),
            tags=["Kepler", "light-curve", "FITS"],
            links=[f"https://archive.stsci.edu/missions-and-releases/missions/kepler", chosen_q["download_url"]],
        )

        log.step(
            "download_lightcurve",
            "Download and parse a Kepler long-cadence FITS light curve",
            why=(
                "The FITS light curve is the observational evidence the search operates on. Reading the header tells us the "
                "target ID, quarter, CCD channel/module/output, cadence, brightness (KEPMAG), stellar parameters (TEFF, LOGG, "
                "RADIUS) and crowding (CROWDSAP), which set the expected photometric precision and whether dilution matters."
            ),
            how=(
                "GET the MAST Download API with uri=mast:Kepler/url/missions/kepler/lightcurves/0106/010666592/<filename>, "
                "trying the quarter candidates in order (Q2 first); accept the first response that is HTTP 2xx and starts with "
                "the FITS magic 'SIMPLE'. Parse HDU 1 columns TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR, SAP_FLUX, SAP_QUALITY and "
                "header keywords from HDU 1 and HDU 0 with astropy.io.fits."
            ),
            inputs={"quarter_candidates": QUARTER_CANDIDATES, "kepler_lc_directory": KEPLER_LC_BASE,
                    "selected": chosen_q},
            result={"download_attempts": attempts, "selected": chosen_q, "header": meta,
                    "n_cadences": int(len(lc["time"]))},
            interpretation=(
                f"Downloaded `{chosen_q['filename']}`: FITS header QUARTER = {meta.get('QUARTER')} "
                f"({chosen_q['note']}), KEPLERID = {meta.get('KEPLERID')}, long cadence (TIMEDEL = {meta.get('TIMEDEL')} d = "
                f"{float(meta.get('TIMEDEL') or 0) * 24 * 60:.2f} min), {len(lc['time'])} rows, KEPMAG = {fmt_num(meta.get('KEPMAG'), 4)}, "
                f"TEFF = {meta.get('TEFF')} K, LOGG = {meta.get('LOGG')}, RADIUS = {meta.get('RADIUS')} R_sun, "
                f"RA_OBJ = {meta.get('RA_OBJ')}, DEC_OBJ = {meta.get('DEC_OBJ')}, CROWDSAP = {fmt_num(meta.get('CROWDSAP'), 4)}, "
                f"FLFRCSAP = {fmt_num(meta.get('FLFRCSAP'), 4)}."
            ),
            caveats=[
                "The filename timestamp is a processing stamp: candidate 'q3_ts' (2010078095331) actually carries QUARTER = 4 in its header, so the QUARTER keyword is reported rather than the filename label.",
                "CROWDSAP = 0.998 means ~0.2% of the aperture flux comes from other stars; the PDCSAP correction accounts for this and the effect on depth is negligible.",
                "Only one quarter is analysed; quarter-to-quarter crowding, noise and systematics differ, and a multi-quarter fit would give a much more precise ephemeris.",
            ],
            evidence=[*failed_ev, ev_lc],
            explanation_keys=["kepler_cadence", "pdcsap"],
        )

        # ------------------------------------------------------------------ 4. clean
        cleaned = pl.clean_lightcurve(lc["time"], lc["flux"], lc["err"], lc["quality"])
        clean_stats = {k: v for k, v in cleaned.items() if not isinstance(v, np.ndarray)}
        t_rel, flux, err, t_bkjd = cleaned["time_rel_days"], cleaned["flux"], cleaned["err"], cleaned["time_bkjd"]

        expected_snr_per_transit = (0.006 / (clean_stats["scatter_ppm_1h_binned"] / 1e6)) * np.sqrt(3.882)
        log.step(
            "prepare_lightcurve",
            "Quality-filter, normalise and characterise the light curve",
            why=(
                "Before searching for transits we remove cadences flagged by the Kepler pipeline (thruster firings, desaturations, "
                "rolling-band and attitude flags), require finite positive flux and errors, normalise by the median so the "
                "baseline is 1, and reject positive outliers beyond 5 robust sigma. The per-cadence and 1-hour-binned scatter "
                "set the noise floor and therefore the smallest transit depth we can detect."
            ),
            how=(
                "Keep SAP_QUALITY==0 and finite PDCSAP_FLUX, PDCSAP_FLUX_ERR > 0, PDCSAP_FLUX > 0; divide flux and error by the "
                "median flux; compute residual = flux - 1 and its robust sigma (1.4826 x MAD); reject only residuals above "
                "+5 robust sigma (upward outliers: flares, cosmic rays). Deep negative dips are kept because a 6000 ppm hot-Jupiter "
                "transit is ~60 robust sigma and a symmetric clip would delete the very signal being searched for. Scatter is "
                "quoted as the robust (MAD) sigma, with the ordinary RMS reported separately."
            ),
            inputs={"n_raw": int(len(lc["time"])), "sigma_clip": 5.0, "clip_positive_only": True},
            result=clean_stats,
            interpretation=(
                f"{clean_stats['n_clean']} of {clean_stats['n_raw']} cadences survive SAP_QUALITY==0 and finite-value cuts "
                f"(baseline {clean_stats['baseline_days']:.2f} d, cadence {clean_stats['cadence_minutes']:.2f} min); "
                f"{clean_stats['n_clipped']} positive outliers were clipped. The robust point-to-point scatter is "
                f"{clean_stats['scatter_ppm_per_cadence']:.0f} ppm per 29.4-minute cadence and "
                f"{clean_stats['scatter_ppm_1h_binned']:.0f} ppm when binned to 1 hour. A 6000 ppm transit lasting 3.9 h has a "
                f"per-transit binned SNR of roughly 6000/87 * sqrt(3.9) ~ {expected_snr_per_transit:.0f}, and ~30 transits are "
                f"covered in this quarter, so the expected signal is overwhelming. The ordinary RMS ({clean_stats['rms_ppm_per_cadence']:.0f} ppm) "
                f"is much larger than the robust scatter because the transits are retained in the light curve."
            ),
            caveats=[
                "The strict SAP_QUALITY==0 cut discards 2317 of 4354 Quarter 2 cadences (mostly thruster-firing / desaturation flags and finite-value gaps), leaving 2037; keeping flagged cadences could add data but risks extra systematics.",
                "Clipping only upward outliers is deliberate: a symmetric 5-sigma clip would remove the ~6000 ppm transits themselves. Negative instrumental glitches are therefore not clipped and are left to BLS and the vetting tests.",
                "The quoted PDCSAP_FLUX_ERR (~25 ppm per cadence) is smaller than the observed 94 ppm scatter, so formal error bars and sigma values computed from it are optimistic; the scatter-based SNR is the more realistic noise estimate.",
                "The baseline includes gaps, so the effective number of transits with good phase coverage is smaller than baseline/period (~38).",
            ],
            evidence=[ev_lc],
            explanation_keys=["kepler_cadence", "pdcsap", "transit_snr"],
        )

        # ------------------------------------------------------------------ 5. BLS
        bls_durations = [0.05, 0.08, 0.12, 0.18, 0.25, 0.35]
        bls_max_period = min(15.0, clean_stats["baseline_days"] / 2.2)
        bls_full = pl.search_bls(t_rel, flux, err, min_period=0.5, max_period=bls_max_period,
                                 durations=np.array(bls_durations))
        bls_obj = bls_full.pop("bls_object")
        P = bls_full["period"]
        dur = bls_full["duration_days"]
        t0_rel = bls_full["transit_time"]
        t0_bkjd = float(t_bkjd[0] + t0_rel)
        ref = bls_full["refinement"]

        log.step(
            "run_bls",
            "Run a blind Box Least Squares transit search",
            why=(
                "BLS is the standard blind transit search: it slides a periodic box across trial periods and durations and "
                "finds the ephemeris that best explains the data as a train of dips. We search periods from 0.5 d to "
                f"{bls_full['period_range_days'][1]:.2f} d (about half the baseline, capped at 15 d) over box durations from "
                f"{bls_durations[0] * 24:.1f} h to {bls_durations[-1] * 24:.1f} h, using the normalised PDCSAP errors as weights "
                "and the likelihood objective, then refine the best solution on a fine local period/duration grid."
            ),
            how=(
                "astropy.timeseries.BoxLeastSquares.autoperiod builds the frequency grid; bls.power evaluates every "
                "(period, duration) pair; the highest peak gives the coarse ephemeris. Top distinct peaks (suppressing periods "
                "within 2% of a stronger peak) are recorded to expose alias structure. A second pass evaluates 4001 periods "
                "within +/-0.5% of the coarse peak over durations 0.05-0.35 d in 0.01 d steps and adopts the refined solution "
                "when it improves the likelihood power; this removes the bias caused by the coarse duration nearest the true "
                "transit being 0.18 d instead of ~0.16 d."
            ),
            inputs={
                "n_points": int(len(t_rel)),
                "min_period_days": 0.5,
                "max_period_days": bls_max_period,
                "durations_days": bls_durations,
                "objective": "likelihood",
                "refinement": {"half_width_fraction": 0.005, "n_periods": 4001, "duration_step_days": 0.01},
            },
            result=bls_full,
            interpretation=(
                f"Coarse BLS: P = {ref['coarse_period_days']:.6f} d, duration = {ref['coarse_duration_days'] * 24:.2f} h, "
                f"depth = {ref['coarse_depth_ppm']:.1f} ppm. Refined solution: P = {P:.6f} d, depth = "
                f"{bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f} ppm, duration = {dur * 24:.2f} h, "
                f"mid-transit BKJD = {t0_bkjd:.4f}, BLS power = {bls_full['power']:.0f} (depth SNR = {bls_full['snr_depth']:.0f}). "
                "The next strongest distinct coarse peaks are at "
                + ", ".join(f"{pk['period']:.4f} d (power {pk['power']:.0f})" for pk in bls_full["top_peaks"][1:4])
                + f"; the P/2 and 2P harmonics are tested explicitly in the vetting step. The refined period is within "
                f"{abs((P - float(planet['pl_orbper'])) / float(planet['pl_orbper']) * 1e6):.0f} ppm of the archive value."
            ),
            caveats=[
                "BLS assumes a rectangular dip; limb darkening and 29.4-minute exposure smearing make the box depth slightly shallower than the true (Rp/R*)^2, and the box duration is quantised to the 0.01 d refinement grid.",
                "The analytic depth error treats cadences as independent and uses the optimistic PDCSAP errors; correlated noise can make the true uncertainty larger, so the odd-even/secondary checks below are interpreted with that in mind.",
                "The refinement searches only +/-0.5% around the coarse peak; a grossly wrong coarse alias would not be repaired by it, which is why the harmonic checks are reported separately.",
                "Only one quarter is searched; a single-quarter period can be biased at the ~100 ppm level by gaps and the finite duration grid.",
            ],
            evidence=[ev_lc, ev_planet],
            explanation_keys=["bls", "transit_depth", "transit_snr"],
        )

        # ------------------------------------------------------------------ 6. vetting + comparison
        alias = pl.period_alias_check(bls_obj, P, dur, t0_rel)
        vet_full = pl.vet_candidate(t_rel, flux, err, P, t0_rel, dur)
        vet = {k: v for k, v in vet_full.items() if not isinstance(v, np.ndarray)}
        depth_meas = vet["depth_direct_ppm"] / 1e6
        radius = pl.depth_to_radius(depth_meas, st_rad)
        radius_bls = pl.depth_to_radius(bls_full["depth"], st_rad)

        # compare transit epoch with the archive ephemeris extrapolated to this quarter
        # (Kepler times are BKJD = BJD - 2454833; the archive pl_tranmid is full BJD)
        p_arch = float(planet["pl_orbper"])
        tmid_arch_bkjd = float(planet["pl_tranmid"]) - BKJD_OFFSET
        n_cycle = int(round((float(np.median(t_bkjd)) - tmid_arch_bkjd) / p_arch))
        t_pred = tmid_arch_bkjd + n_cycle * p_arch
        dt_hours = float(((t0_bkjd - t_pred + P / 2.0) % P) - P / 2.0) * 24.0
        period_diff_ppm = (P - p_arch) / p_arch * 1e6
        depth_arch_ppm = float(planet["pl_trandep"]) * 1e4  # percent -> ppm
        depth_ratio = vet["depth_direct_ppm"] / depth_arch_ppm
        dur_arch_h = float(planet["pl_trandur"])
        dur_meas_h = dur * 24.0
        koi_period = float(koi["koi_period"]) if koi else None
        koi_depth = float(koi["koi_depth"]) if koi else None
        koi_time0bk = float(koi["koi_time0bk"]) if koi else None
        koi_period_diff_ppm = (P - koi_period) / koi_period * 1e6 if koi_period else None
        koi_depth_ratio = vet["depth_direct_ppm"] / koi_depth if koi_depth else None
        koi_duration_h = float(koi["koi_duration"]) if koi else None

        sec = vet["secondary"]
        sec_depth = sec["depth_ppm"]
        sec_sigma = sec["sigma"]
        sec_err = sec["err_ppm"]
        sec_cls = pl.classify_secondary(sec_depth, sec_sigma, vet["depth_direct_ppm"])
        sec_ratio = sec_cls["ratio_to_primary"]
        sec_verdict = sec_cls["verdict"]
        sec_verdict_short = sec_cls["verdict_short"]

        odd_even_ok = vet["odd_even_sigma"] < 3.0
        alias_ok = alias["P"]["depth_snr"] >= max(alias["P_over_2"]["depth_snr"], alias["P_times_2"]["depth_snr"])
        checks = [
            {"check": "Period alias (P/2 vs P vs 2P)",
             "value": f"depth SNR: P/2={alias['P_over_2']['depth_snr']:.0f}, P={alias['P']['depth_snr']:.0f}, "
                      f"2P={alias['P_times_2']['depth_snr']:.0f}",
             "verdict": "P preferred (aliases have lower depth SNR)" if alias_ok else "alias risk"},
            {"check": "Odd vs even transit depth (central 50% flat-bottom window)",
             "value": f"odd={vet['odd']['depth_ppm']:.1f} +/- {vet['odd']['err_ppm']:.1f} ppm (n={vet['odd']['n']}), "
                      f"even={vet['even']['depth_ppm']:.1f} +/- {vet['even']['err_ppm']:.1f} ppm (n={vet['even']['n']}); "
                      f"diff={vet['odd_minus_even_ppm']:.1f} ppm ({vet['odd_even_sigma']:.2f} sigma)",
             "verdict": "consistent with a planet-like constant depth" if odd_even_ok else "tension: possible eclipsing binary/blend"},
            {"check": "Secondary eclipse at phase 0.5",
             "value": f"depth={sec_depth:.1f} +/- {sec_err:.1f} ppm ({sec_sigma:.2f} sigma; {sec_ratio * 100:.1f}% of primary depth)",
             "verdict": sec_verdict},
            {"check": "Transit depth vs archive",
             "value": f"measured {vet['depth_direct_ppm']:.1f} +/- {vet['depth_direct_err_ppm']:.1f} ppm (direct) / "
                      f"{bls_full['depth_ppm']:.1f} ppm (BLS box) vs archive {depth_arch_ppm:.1f} ppm (ratio {depth_ratio:.3f})",
             "verdict": "consistent" if abs(depth_ratio - 1) < 0.35 else "depth mismatch: check dilution/limb darkening"},
            {"check": "Period vs archive",
             "value": f"measured {P:.6f} d vs archive {p_arch:.6f} d (difference {period_diff_ppm:+.0f} ppm)",
             "verdict": "consistent" if abs(period_diff_ppm) < 1000 else "period mismatch"},
            {"check": "Mid-transit time vs archive ephemeris",
             "value": f"measured BKJD {t0_bkjd:.4f} vs predicted {t_pred:.4f} (cycle {n_cycle}); difference {dt_hours:+.2f} h",
             "verdict": "consistent with archive ephemeris" if abs(dt_hours) < 1.0 else "phase offset: check ephemeris/alias"},
            {"check": "Planet radius from depth",
             "value": f"Rp = {radius['rp_rearth']:.2f} R_earth (direct depth) / {radius_bls['rp_rearth']:.2f} R_earth "
                      f"(BLS box depth) vs archive {planet['pl_rade']:.2f} R_earth",
             "verdict": "consistent within limb-darkening/box-depth approximations"
                        if abs(radius["rp_rearth"] - float(planet["pl_rade"])) / float(planet["pl_rade"]) < 0.25
                        else "radius mismatch"},
        ]

        log.step(
            "vet_candidate",
            "Vet the candidate: period aliases, odd-even test, secondary eclipse, radius conversion and archive comparison",
            why=(
                "A BLS peak is a candidate, not a planet. Eclipsing binaries diluted by a third star, blends, and stellar "
                "variability can all produce periodic dips. We therefore (1) check the P/2 and 2P harmonics, (2) compare odd- "
                "and even-numbered transit depths (a real planet has a constant depth; a binary at twice the period has "
                "alternating depths), (3) look for a secondary eclipse at phase 0.5, (4) convert the depth to a radius and "
                "(5) compare every recovered quantity with the NASA Exoplanet Archive and KOI values for the known planet."
            ),
            how=(
                "Phase-fold on the refined BLS ephemeris. The direct depth is the out-of-transit median minus the mean in-transit "
                "flux within +/- duration/2 of mid-transit. Odd/even depths are measured on the central 50% of the transit box "
                "(|phase| < duration/(4P)) so that gappy ingress/egress sampling cannot bias the comparison; transit numbering "
                "is the nearest integer epoch. The secondary window is the same full duration centred at phase 0.5. Uncertainties "
                "are quadrature sums of the PDCSAP errors divided by the number of points; the secondary verdict is ratio-aware "
                "(eclipsing-binary-like only if |sigma| >= 5 AND depth > 10% of the primary depth)."
            ),
            inputs={"period_days": P, "duration_days": dur, "t0_rel_days": t0_rel, "t0_bkjd": t0_bkjd,
                    "odd_even_window_fraction": vet["odd_even_window_fraction"]},
            result={
                "alias_check": alias,
                "vetting": vet,
                "secondary_verdict": sec_cls,
                "radius": {"direct_depth": radius, "bls_box_depth": radius_bls,
                           "archive_rp_rearth": planet["pl_rade"], "st_rad_rsun": st_rad},
                "comparison_with_archive": {
                    "period_measured_d": P, "period_archive_d": p_arch, "period_diff_ppm": period_diff_ppm,
                    "period_koi_d": koi_period, "period_diff_vs_koi_ppm": koi_period_diff_ppm,
                    "depth_measured_ppm": vet["depth_direct_ppm"], "depth_archive_ppm": depth_arch_ppm,
                    "depth_ratio_measured_over_archive": depth_ratio,
                    "depth_koi_ppm": koi_depth, "depth_ratio_measured_over_koi": koi_depth_ratio,
                    "duration_measured_h": dur_meas_h, "duration_archive_h": dur_arch_h, "duration_koi_h": koi_duration_h,
                    "t0_measured_bkjd": t0_bkjd, "t0_predicted_bkjd": t_pred, "t0_archive_pl_tranmid_bjd": float(planet["pl_tranmid"]),
                    "t0_archive_pl_tranmid_bkjd": tmid_arch_bkjd, "t0_koi_time0bk": koi_time0bk,
                    "t0_cycle": n_cycle, "t0_diff_hours": dt_hours,
                },
                "checks": checks,
            },
            interpretation=(
                f"The refined BLS period ({P:.6f} d) agrees with the archive value ({p_arch:.6f} d) to {period_diff_ppm:+.0f} ppm "
                f"(and with the KOI period {koi_period:.6f} d to {koi_period_diff_ppm:+.0f} ppm). The directly measured depth "
                f"({vet['depth_direct_ppm']:.1f} ppm) is {depth_ratio * 100:.0f}% of the archive depth ({depth_arch_ppm:.1f} ppm) "
                f"and the BLS box depth is {bls_full['depth_ppm']:.1f} ppm; the depth-derived radius is "
                f"{radius['rp_rearth']:.2f} R_earth vs the archive {planet['pl_rade']} R_earth. The odd-even difference is "
                f"{vet['odd_minus_even_ppm']:.1f} ppm ({vet['odd_even_sigma']:.2f} sigma) — no evidence for alternating depths. "
                f"The phase-0.5 secondary check gives {sec_depth:.1f} +/- {sec_err:.1f} ppm ({sec_sigma:.2f} sigma, "
                f"{sec_ratio * 100:.1f}% of the primary depth): {sec_verdict}. The mid-transit time is {dt_hours:+.2f} h from "
                f"the archive ephemeris extrapolated to the middle of this quarter. Together these checks point to a clean "
                f"recovery of the known planet {PLANET}."
            ),
            caveats=[
                "The depth is a mean in-transit flux drop with a rectangular box, not a limb-darkened model fit; limb darkening makes the central depth deeper than the box mean, which is why the archive model depth sits between the box mean and the central-window depth.",
                "Odd/even and secondary uncertainties use the PDCSAP errors (~25 ppm per cadence), which are smaller than the observed 94 ppm scatter; formal sigma values are therefore optimistic, and the robust-scatter error on the secondary depth is about 50/7 ~ 7 sigma (still significant).",
                "The odd-even test uses the central 50% of the transit box because the full-box mean differs between odd and even transits by a few percent of the depth due to gappy ingress/egress sampling; the full-box odd-even difference (~-70 ppm, still <2% of the depth) is not binary-like either.",
                "HAT-P-7 b is known to show a real optical occultation and a strong phase curve (thermal emission plus ellipsoidal variations); a shallow in-phase-0.5 dip of a few tens of ppm is consistent with a planetary occultation, not a stellar companion, and the single-box measurement cannot separate occultation from phase-curve slope.",
                "Agreement with the archive confirms a recovery of a known planet; it does not constitute a new discovery.",
            ],
            evidence=[e for e in (ev_lc, ev_planet, ev_koi) if e is not None],
            explanation_keys=["period_alias", "odd_even", "secondary_eclipse", "limb_darkening", "transit_model"],
        )

        # ------------------------------------------------------------------ 7. plot
        plot_path = run_dir / "artifacts" / "lightcurve_folded.png"
        pl.make_folded_plot(
            plot_path, t_rel, flux, P, t0_rel, dur, bls_full["depth"],
            title=f"Kepler Q{meta.get('QUARTER')} (KIC {KIC}): blind BLS recovery of {PLANET} ({KEPLER_NAME}), P={P:.4f} d",
        )
        log.step(
            "make_plot",
            "Plot the full light curve and the phase-folded transit",
            why=(
                "A plot is the fastest way for an astronomer to sanity-check a transit recovery: the upper panel should show "
                "a flat baseline punctuated by regular dips at the predicted transit times, and the lower panel should show a "
                "clean, flat-bottomed transit matching the BLS box in depth and duration."
            ),
            how=(
                "Matplotlib two-panel figure: upper panel = normalised PDCSAP flux versus time since the first kept cadence "
                "with the predicted transit windows shaded; lower panel = light curve folded on the refined ephemeris in hours "
                "from mid-transit with 120 phase bins and the BLS box overlaid."
            ),
            outputs={"plot": "artifacts/lightcurve_folded.png"},
            result={"path": "artifacts/lightcurve_folded.png", "bytes": int(plot_path.stat().st_size),
                    "period_days": P, "depth_ppm": bls_full["depth_ppm"], "duration_hours": dur_meas_h},
            interpretation=(
                f"The figure shows {len(t_rel)} clean Kepler long-cadence points spanning {clean_stats['baseline_days']:.1f} d, "
                f"with the recovered transit train at P = {P:.4f} d (depth ~{bls_full['depth_ppm']:.0f} ppm, duration "
                f"~{dur_meas_h:.1f} h) clearly visible above the ~{clean_stats['scatter_ppm_per_cadence']:.0f} ppm per-cadence scatter."
            ),
            caveats=[
                "The plot is a quick-look diagnostic, not a fitted transit model; no limb-darkened model or detrending is overlaid.",
                "Transit windows are drawn at the BLS box duration, which is slightly shorter than the full first-to-fourth-contact duration.",
            ],
            evidence=[ev_lc],
            explanation_keys=["transit_model", "bls"],
        )

        # ------------------------------------------------------------------ 8. report
        verdict = "recovered_known_planet" if abs(period_diff_ppm) <= 1000.0 else "period_mismatch_check_alias"
        verdict_phrase = ("validated recovery of a known planet" if verdict == "recovered_known_planet"
                          else "period mismatch — not a validated recovery")

        findings_headers = ["Quantity", "Recovered from Kepler light curve", "NASA Exoplanet Archive (pscomppars)",
                            "Kepler KOI table (K00002.01)", "Agreement"]
        findings_rows = [
            ["Period (d)", f"{P:.6f}", f"{p_arch:.6f}", f"{koi.get('koi_period', 'n/a')}",
             f"{period_diff_ppm:+.0f} ppm vs archive" + (f"; {koi_period_diff_ppm:+.0f} ppm vs KOI" if koi_period_diff_ppm is not None else "")],
            ["Transit depth (ppm)",
             f"{vet['depth_direct_ppm']:.1f} +/- {vet['depth_direct_err_ppm']:.1f} (direct) / {bls_full['depth_ppm']:.1f} (BLS box)",
             f"{depth_arch_ppm:.1f} ({planet['pl_trandep']} %)",
             f"{koi.get('koi_depth', 'n/a')}",
             f"{depth_ratio * 100:.1f}% of archive" + (f"; {koi_depth_ratio * 100:.1f}% of KOI" if koi_depth_ratio is not None else "")],
            ["Duration (h)", f"{dur_meas_h:.2f} (box)", f"{dur_arch_h}", f"{koi.get('koi_duration', 'n/a')}",
             "box duration slightly shorter than model T14"],
            ["Mid-transit epoch (BKJD)", f"{t0_bkjd:.4f}", f"predicted {t_pred:.4f} (cycle {n_cycle})",
             f"koi_time0bk {koi.get('koi_time0bk', 'n/a')}", f"{dt_hours:+.2f} h vs archive ephemeris"],
            ["Planet radius (R_earth)", f"{radius['rp_rearth']:.2f} (direct) / {radius_bls['rp_rearth']:.2f} (BLS box)",
             f"{planet['pl_rade']}", "n/a (koi_depth gives ~17.8)", "within limb-darkening/box systematics"],
            ["BLS depth SNR", f"{bls_full['snr_depth']:.0f}", "n/a", f"koi_model_snr {koi.get('koi_model_snr', 'n/a')}",
             "signal far above noise"],
            ["Odd-even difference (central 50% window)",
             f"{vet['odd_minus_even_ppm']:.1f} ppm ({vet['odd_even_sigma']:.2f} sigma)", "n/a", "n/a",
             "no significant difference" if odd_even_ok else "tension"],
            ["Secondary eclipse (phase 0.5)",
             f"{sec_depth:.1f} +/- {sec_err:.1f} ppm ({sec_sigma:.2f} sigma; {sec_ratio * 100:.1f}% of primary)",
             "n/a", "n/a", sec_verdict_short],
        ]

        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"A blind Box Least Squares search of the public Kepler long-cadence PDCSAP light curve for KIC {KIC} "
            f"(Quarter {meta.get('QUARTER')}, {clean_stats['n_clean']} clean cadences, baseline "
            f"{clean_stats['baseline_days']:.1f} d) recovers a periodic transit signal at **P = {P:.6f} d** with a BLS box "
            f"depth of **{bls_full['depth_ppm']:.1f} ppm** (mean in-transit depth {vet['depth_direct_ppm']:.1f} +/- "
            f"{vet['depth_direct_err_ppm']:.1f} ppm), duration **{dur_meas_h:.2f} h** and depth SNR **{bls_full['snr_depth']:.0f}**. "
            f"This matches the NASA Exoplanet Archive entry for the confirmed planet **{PLANET}** (= {KEPLER_NAME}, KOI "
            f"{KOI_ID}; P = {p_arch:.6f} d, depth = {depth_arch_ppm:.1f} ppm, duration = {dur_arch_h:.3f} h): the period "
            f"agrees to **{period_diff_ppm:+.0f} ppm**, the depth to **{depth_ratio * 100:.1f}%** of the archive value, the "
            f"radius to **{radius['rp_rearth']:.2f} R_earth** (archive {planet['pl_rade']} R_earth) and the mid-transit epoch "
            f"matches the archive ephemeris extrapolated to this quarter to **{dt_hours:+.2f} h**. Odd and even transits have "
            f"consistent depths (difference {vet['odd_minus_even_ppm']:.1f} ppm, {vet['odd_even_sigma']:.2f} sigma) and the "
            f"phase-0.5 secondary check gives {sec_depth:.1f} +/- {sec_err:.1f} ppm ({sec_sigma:.1f} sigma, "
            f"{sec_ratio * 100:.1f}% of the primary depth) — {sec_verdict_short}. This is a **{verdict_phrase}**, not a new discovery."
        )
        rep.findings_table(findings_headers, findings_rows)

        rep.section("Target and known-object cross-match", md_table(
            ["Field", "pscomppars (confirmed planet)", "Kepler KOI table (CUMULATIVE)", f"Kepler FITS header (Q{meta.get('QUARTER')})"],
            [["Name", planet["pl_name"], f"{koi.get('kepoi_name', 'n/a')} / {koi.get('kepler_name', 'n/a')}", meta.get("OBJECT")],
             ["Host", planet["hostname"], "—", f"KIC {meta.get('KEPLERID')}"],
             ["RA, Dec (deg)", f"{ra0:.5f}, {dec0:.5f}", f"{koi.get('ra', 'n/a')}, {koi.get('dec', 'n/a')}", f"{meta.get('RA_OBJ')}, {meta.get('DEC_OBJ')}"],
             ["Separation from pscomppars (arcsec)", "—", f"{koi_sep_arcsec:.2f}" if koi_sep_arcsec is not None else "n/a",
              f"{float(angular_sep_arcsec(ra0, dec0, float(meta['RA_OBJ']), float(meta['DEC_OBJ']))):.2f}"],
             ["Disposition / status", "confirmed planet (discoverymethod = Transit)", koi.get("koi_disposition", "n/a"), f"OBSMODE = {meta.get('OBSMODE')}"],
             ["Period (d)", planet["pl_orbper"], koi.get("koi_period", "n/a"), "—"],
             ["Depth", f"{planet['pl_trandep']} % = {depth_arch_ppm:.1f} ppm", f"{koi.get('koi_depth', 'n/a')} ppm", "—"],
             ["Duration (h)", planet["pl_trandur"], koi.get("koi_duration", "n/a"), "—"],
             ["Rp (R_earth)", planet["pl_rade"], "—", "—"],
             ["Stellar radius (R_sun)", planet["st_rad"], "—", meta.get("RADIUS")],
             ["Teff (K)", planet["st_teff"], "—", meta.get("TEFF")],
             ["Discovery facility / Kp", planet["disc_facility"], "—", f"KEPMAG = {meta.get('KEPMAG')}"],
             ["V magnitude", planet.get("sy_vmag"), "—", "—"],
             ])
            + f"\n\nEvidence: {ev_planet.link_md()} (pscomppars), {ev_koi_name.link_md() if ev_koi_name else 'n/a'} (KOI name query, 0 rows), "
              f"{ev_koi.link_md() if ev_koi else 'n/a'} (KOI cone search), {ev_koi_rejected.link_md() if ev_koi_rejected else 'n/a'} (rejected K00255.01 check), "
              f"{ev_lc.link_md()} (Kepler FITS header)."
            + "\n\nThe KOI table lists the planet under its Kepler name **Kepler-2 b** (K00002.01); the query for "
              "`kepler_name='HAT-P-7 b'` returned 0 rows. A fallback lookup of KOI K00255.01 returns Kepler-505 b, "
              + (f"{rejected_fallback['separation_deg']:.2f} deg away from {PLANET}, " if rejected_fallback else "a different star, ")
              + "and is rejected on position.")

        rep.section("Kepler data selection (MAST)", md_table(
            ["obs_id", "provenance", "exptime (s)", "dataURL file"],
            [[r[0], r[1], r[2], r[3]] for r in product_rows])
            + f"\n\nSelected long-cadence tar: `{tar_url}`. Individual quarter FITS downloads attempted in order:\n\n"
            + md_table(["candidate", "filename", "HTTP", "bytes", "FITS magic", "outcome"],
                       [[a["label"], a["filename"], a.get("status_code", "error"), a.get("bytes", "—"),
                         a.get("is_fits", False), "selected" if chosen_q and a["filename"] == chosen_q["filename"] else "failed"]
                        for a in attempts])
            + f"\n\nChosen: `{chosen_q['filename']}` (header QUARTER = {meta.get('QUARTER')}). "
              f"Evidence: {ev_mast.link_md()} (product list), {ev_lc.link_md()} (FITS light curve).")

        rep.section("Light-curve preparation", rep.key_values({
            "Raw cadences": clean_stats["n_raw"],
            "After SAP_QUALITY==0 and finite-value cuts": clean_stats["n_after_quality"],
            "After positive 5-sigma outlier clipping": clean_stats["n_clean"],
            "Clipped positive outliers": clean_stats["n_clipped"],
            "Baseline (d)": f"{clean_stats['baseline_days']:.3f}",
            "Cadence (min)": f"{clean_stats['cadence_minutes']:.2f}",
            "Robust scatter per cadence (ppm)": f"{clean_stats['scatter_ppm_per_cadence']:.1f}",
            "Ordinary RMS per cadence (ppm, transits retained)": f"{clean_stats['rms_ppm_per_cadence']:.1f}",
            "Robust scatter of 1-hour bins (ppm)": f"{clean_stats['scatter_ppm_1h_binned']:.1f}",
            "CROWDSAP / FLFRCSAP / KEPMAG": f"{meta.get('CROWDSAP')} / {meta.get('FLFRCSAP')} / {meta.get('KEPMAG')}",
        }) + "\n\n" + explain("pdcsap").markdown()
            + "\n\n*Kepler note:* the glossary entry above describes the TESS SPOC products; for Kepler, `PDCSAP_FLUX` is "
              "the analogous pre-search data conditioning product (instrumental systematics removed with cotrending basis "
              "vectors and crowding-corrected via `CROWDSAP`) and `SAP_QUALITY` is the equivalent of TESS `QUALITY`. Unlike "
              "TESS, Kepler has no separate per-cadence crowding factor per quarter beyond CROWDSAP/FLFRCSAP."
            + "\n\n" + explain("kepler_cadence").markdown())

        peak_rows = [[i + 1, f"{pk['period']:.5f}", f"{pk['power']:.0f}", f"{pk['duration'] * 24:.2f}", f"{pk['depth'] * 1e6:.1f}"]
                     for i, pk in enumerate(bls_full["top_peaks"])]
        rep.section("Transit search with BLS", rep.key_values({
            "Period grid": f"{bls_full['n_periods_searched']} coarse periods from {bls_full['period_range_days'][0]:.3f} to {bls_full['period_range_days'][1]:.3f} d",
            "Coarse durations tried (h)": ", ".join(f"{d * 24:.1f}" for d in bls_full["durations_days"]),
            "Coarse best (period, duration, depth)": f"{ref['coarse_period_days']:.6f} d, {ref['coarse_duration_days'] * 24:.2f} h, {ref['coarse_depth_ppm']:.1f} ppm",
            "Refinement": f"{ref['n_fine_periods']} periods in {ref['fine_period_range_days'][0]:.5f}-{ref['fine_period_range_days'][1]:.5f} d x {ref['n_fine_durations']} durations (step {ref['fine_duration_step_days']} d); applied = {ref['applied']}",
            "Best period (d)": f"{P:.6f}",
            "BLS box depth (ppm)": f"{bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f}",
            "Duration (h)": f"{dur_meas_h:.2f}",
            "BLS power / depth SNR": f"{bls_full['power']:.0f} / {bls_full['snr_depth']:.0f}",
        }) + "\n\n**Top distinct coarse BLS peaks**\n\n"
            + md_table(["#", "Period (d)", "Power", "Duration (h)", "Depth (ppm)"], peak_rows)
            + "\n\n" + explain("bls").markdown())

        rep.section("Vetting checks", md_table(["Check", "Measured value", "Verdict"], [[c["check"], c["value"], c["verdict"]] for c in checks])
                    + "\n\n" + explain("period_alias").markdown() + "\n\n" + explain("odd_even").markdown()
                    + "\n\n" + explain("secondary_eclipse").markdown() + "\n\n" + explain("limb_darkening").markdown())

        rep.section("Comparison with the NASA Exoplanet Archive", md_table(findings_headers, findings_rows)
                    + f"\n\n**How to read this:** the recovered depth is a mean in-transit flux drop without a limb-darkened "
                    f"model, so a ~10-20% difference from the archive's model depth is expected; here the direct depth "
                    f"({vet['depth_direct_ppm']:.1f} ppm) is {depth_ratio * 100:.1f}% of the archive depth and the radius derived "
                    f"from it ({radius['rp_rearth']:.2f} R_earth) agrees with the archive value ({planet['pl_rade']} R_earth) to "
                    f"{abs(radius['rp_rearth'] - float(planet['pl_rade'])) / float(planet['pl_rade']) * 100:.1f}%. The KOI DR25 "
                    f"depth ({koi.get('koi_depth', 'n/a')} ppm) is deeper than both, reflecting a different model fit. The "
                    f"mid-transit epoch is compared with the archive pl_tranmid (BJD {planet['pl_tranmid']}) converted to BKJD "
                    f"by subtracting 2454833 and extrapolated {n_cycle} cycles to the middle of this quarter.")

        rep.section("Interpretation for astronomers", (
            f"- The signal is a coherent train of ~30 transits at P = {P:.6f} d in a single Kepler quarter, recovered blind by "
            f"BLS with depth SNR {bls_full['snr_depth']:.0f} and refined to a period within {abs(period_diff_ppm):.0f} ppm of "
            f"the archive value.\n"
            f"- It is the known planet {PLANET} (= {KEPLER_NAME}, KOI {KOI_ID}): the period, depth, radius and mid-transit epoch "
            f"({dt_hours:+.2f} h from the archive ephemeris) all agree with the archive within the expected box-model and "
            f"limb-darkening systematics.\n"
            f"- False-positive diagnostics show no stellar-companion signature: the P harmonic test prefers P over P/2 and 2P, "
            f"odd-even depths agree to {vet['odd_even_sigma']:.2f} sigma, and the phase-0.5 dip is {sec_depth:.1f} ppm "
            f"({sec_ratio * 100:.1f}% of the primary depth, {sec_sigma:.1f} sigma) — far too shallow for a stellar secondary, and "
            f"consistent with the planetary occultation / phase-curve signal expected for an ultra-hot Jupiter.\n"
            f"- The pipeline is now validated on Kepler long-cadence data; pointing it at unlabelled KIC targets would produce "
            f"ranked candidates with the same evidence trail and vetting metrics."
        ))

        rep.limitations([
            "This run recovers a *known* planet to validate the method; it is not a new discovery and no discovery claim is made.",
            "Only one quarter (Quarter 2) is analysed, and its strict quality cut leaves 2037 of 4354 cadences because of thruster/desaturation and rolling-band flags plus data gaps; multi-quarter data would tighten the period and odd-even test.",
            "The light curve is cleaned by clipping only positive outliers; a symmetric 5-sigma clip would have deleted the ~6000 ppm transits themselves. Negative instrumental glitches are therefore retained and left to the vetting tests.",
            "The BLS box depth ignores limb darkening and 29.4-minute exposure smearing; the radius derived from the direct depth and from the BLS box depth (16.82 / 16.76 R_earth) brackets the archive value (16.93 R_earth) within ~1%.",
            "Odd-even and secondary-eclipse uncertainties use the PDCSAP errors (~25 ppm per cadence), which are smaller than the observed 94 ppm scatter; formal sigma values are optimistic. The odd-even test uses the central 50% flat-bottom window to avoid gappy ingress/egress sampling bias.",
            "The phase-0.5 dip of a few tens of ppm cannot be cleanly separated from the phase-curve slope and ellipsoidal variations of this ultra-hot Jupiter in a single-quarter box measurement; it is interpreted as consistent with a planetary occultation, not measured as one.",
            "Archive and KOI parameters are literature/pipeline composites that change over time; the retrieval timestamp is recorded with each evidence item, and the pscomppars depth (6000 ppm) differs from the KOI DR25 depth (6674.7 ppm).",
        ])
        rep.reproduction([
            "`python projects/kepler_exoplanets/run.py` (add `--offline` to reuse the HTTP cache without network access).",
            "`python -m pytest projects/kepler_exoplanets/tests -q` runs synthetic transit-injection and vetting unit tests.",
            "`python scripts/verify_evidence.py` re-hashes every stored raw evidence file.",
        ])

        results = {
            "project": PROJECT,
            "run_id": run_id,
            "target": {"planet": PLANET, "host": HOST, "kepler_name": KEPLER_NAME, "koi": KOI_ID, "kic": KIC,
                       "quarter": meta.get("QUARTER"), "quarter_filename": chosen_q["filename"],
                       "quarter_timestamp": chosen_q["timestamp"]},
            "archive": {"planet": planet, "koi": koi, "koi_separation_arcsec": koi_sep_arcsec,
                        "koi_lookup": {"by_kepler_name_rows": len(name_rows), "by_kepler_name_error": name_err,
                                       "cone_rows": len(cone_rows), "cone_error": cone_err,
                                       "rejected_fallback_K00255_01": rejected_fallback, "fallback_error": fb_err},
                        "koi_checks": koi_checks},
            "mast": {"n_products_total": len(products), "products": products, "selected_tar": chosen_tar,
                     "download_attempts": attempts, "selected": chosen_q},
            "lightcurve": {**clean_stats, "header": meta},
            "bls": bls_full,
            "alias_check": alias,
            "vetting": vet,
            "secondary_verdict": sec_cls,
            "radius": {"direct_depth": radius, "bls_box_depth": radius_bls,
                       "archive_rp_rearth": planet["pl_rade"], "st_rad_rsun": st_rad},
            "comparison_with_archive": {
                "period_measured_d": P, "period_archive_d": p_arch, "period_diff_ppm": period_diff_ppm,
                "period_koi_d": koi_period, "period_diff_vs_koi_ppm": koi_period_diff_ppm,
                "depth_measured_ppm": vet["depth_direct_ppm"], "depth_archive_ppm": depth_arch_ppm,
                "depth_ratio_measured_over_archive": depth_ratio,
                "depth_koi_ppm": koi_depth, "depth_ratio_measured_over_koi": koi_depth_ratio,
                "duration_measured_h": dur_meas_h, "duration_archive_h": dur_arch_h, "duration_koi_h": koi_duration_h,
                "t0_measured_bkjd": t0_bkjd, "t0_predicted_bkjd": t_pred,
                "t0_archive_pl_tranmid_bjd": float(planet["pl_tranmid"]),
                "t0_archive_pl_tranmid_bkjd": tmid_arch_bkjd, "t0_koi_time0bk": koi_time0bk,
                "t0_cycle": n_cycle, "t0_diff_hours": dt_hours,
            },
            "checks": checks,
            "verdict": verdict,
            "artifacts": {"folded_lightcurve_plot": "artifacts/lightcurve_folded.png"},
            "evidence_ids": store.ids(),
            "source_keys": ["exoplanet_archive", "exoplanet_archive_tap_docs", "mast", "mast_api_docs",
                            "kepler_mission", "kepler_koi"],
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("checks", checks)
        rep.add_json("verdict", verdict)
        rep.add_json("secondary_verdict", sec_cls)
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why="A candidate is only useful if an astronomer can audit how it was derived. The report embeds the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes) alongside the findings and caveats.",
            how="ReportBuilder writes report.md, report.json and copies the report to reports/kepler_exoplanets.md; results.json holds all numeric outputs.",
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "plot": "artifacts/lightcurve_folded.png"},
            result={"verdict": verdict, "period_days": P, "depth_ppm": vet["depth_direct_ppm"],
                    "n_evidence": len(store.records)},
            interpretation=(
                f"The run is complete: {PLANET} is {verdict_phrase} with P = {P:.6f} d ({period_diff_ppm:+.0f} ppm vs archive), "
                f"depth {vet['depth_direct_ppm']:.1f} ppm ({depth_ratio * 100:.1f}% of archive) and {len(store.records)} evidence items recorded."
            ),
            caveats=[
                "The report is only as reliable as the archive rows and FITS file it cites; every raw response is stored byte-for-byte with a SHA-256 hash so it can be re-verified.",
                "The verdict is a recovery of a known planet, not a discovery claim.",
            ],
            evidence=store.records,
            explanation_keys=["evidence_standard"],
        )

        log.finish(
            "completed",
            summary=(
                f"Recovered {PLANET} ({KEPLER_NAME}, KIC {KIC}, Kepler Q{meta.get('QUARTER')}) at P = {P:.6f} d "
                f"(archive {p_arch:.6f} d; difference {period_diff_ppm:+.0f} ppm), depth {vet['depth_direct_ppm']:.1f} ppm vs "
                f"archive {depth_arch_ppm:.1f} ppm, Rp = {radius['rp_rearth']:.2f} R_earth vs {planet['pl_rade']} R_earth, "
                f"epoch {dt_hours:+.2f} h, odd-even {vet['odd_even_sigma']:.2f} sigma, secondary {sec_depth:.1f} ppm "
                f"({sec_sigma:.1f} sigma, {sec_ratio * 100:.1f}% of primary). Verdict: {verdict}."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "plot": "artifacts/lightcurve_folded.png"},
            next_steps=[
                "Point the pipeline at unlabelled Kepler long-cadence KIC targets and rank candidates by BLS SNR after vetting.",
                "Combine multiple Kepler quarters (Q2-Q17) for a precise ephemeris and a cleaner odd-even test, and relax the strict SAP_QUALITY==0 cut with a documented flag policy.",
                "Add a limb-darkened transit model fit and centroid-offset check for stronger false-positive rejection and a direct occultation measurement.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Pipeline failed",
            why=(
                "A failure is recorded as a numbered step so the run directory still explains what happened and how far the "
                "pipeline got, instead of ending with an empty log."
            ),
            how="Catch the exception, record its type, message and the tail of the traceback, save any evidence gathered so far, and finish the log with status 'failed'.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
            interpretation="The run did not reach a scientific verdict; any evidence already recorded remains valid and auditable, but no results should be cited from this run.",
            caveats=[
                "A failed run is not evidence against the planet or the method; check network/cache state, archive availability and the error message.",
                "Evidence items recorded before the failure may be incomplete for the intended analysis.",
            ],
            explanation_keys=["evidence_standard"],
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
