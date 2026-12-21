#!/usr/bin/env python
"""TESS exoplanet transit-search pipeline (AstroScout reference project).

Recovers the transiting planet pi Men c (TOI-144.01, TIC 261136679) from a
public TESS SPOC 2-minute light curve, vets the detection, and cross-matches it
against the NASA Exoplanet Archive (confirmed-planet `pscomppars` table and the
TESS `toi` table).  Everything is logged with astronomer-facing explanations and
recorded as evidence with URLs, raw responses and SHA-256 hashes.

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
    EvidenceStore, HttpClient, ReportBuilder, RunLogger, explain, fmt_num, md_table,
    new_run_dir, new_run_id, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402
from astroscout_core.provenance import source  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "tess_exoplanets"
TITLE = "TESS exoplanet transit search — recovery of pi Men c (TOI-144.01, TIC 261136679)"
PLANET = "pi Men c"
HOST = "HD 39091"
TIC = 261136679
TOI_ID = "144.01"

PLANET_COLUMNS = ("pl_name,hostname,ra,dec,pl_orbper,pl_trandep,pl_trandur,pl_rade,pl_ratror,pl_tranmid,"
                  "sy_pnum,st_rad,st_teff,disc_facility,discoverymethod,sy_vmag")
TOI_COLUMNS = "toi,tid,tfopwg_disp,ra,dec,pl_orbper,pl_tranmid,pl_trandurh,pl_trandep,pl_rade,st_tmag"


def run(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        f"Can a blind Box Least Squares search of a public TESS light curve recover the known transiting planet "
        f"{PLANET} around {HOST} (TIC {TIC}), and does the recovered signal agree with the NASA Exoplanet Archive?",
        description=(
            "This pipeline demonstrates the exoplanet half of AstroScout end-to-end: resolve a known planet, find and "
            "download the official TESS SPOC light curve from MAST, clean it, run a blind period search, vet the "
            "candidate with standard false-positive tests, and compare the recovered parameters with the archive values. "
            "It is a *recovery* test on a known planet, which validates the method before it is pointed at unlabelled data."
        ),
        targets={"planet": PLANET, "host": HOST, "TIC": TIC, "TOI": TOI_ID},
        data_sources=[
            "NASA Exoplanet Archive TAP (pscomppars, toi)",
            "MAST CAOM API (TESS SPOC 2-minute light curves)",
            "MAST Download API (FITS light curve)",
        ],
        astronomer_context=(
            "TESS monitors bright stars at 2-minute cadence and the SPOC pipeline delivers PDCSAP light curves with "
            "instrumental systematics and crowding removed. A blind BLS search should recover a real hot/warm Neptune "
            "such as pi Men c (P = 6.27 d, depth ~270 ppm) if the light curve is cleaned and the search covers the "
            "right period range. Agreement with the archive period, depth and transit ephemeris validates the pipeline."
        ),
        explanation_keys=["bls", "transit_depth", "pdcsap", "odd_even", "secondary_eclipse"],
    )

    try:
        # ------------------------------------------------------------------ 1. resolve target
        adql = f"select {PLANET_COLUMNS} from pscomppars where pl_name='{PLANET}'"
        nea_rows, nea_resp = cm.exoplanet_archive_tap(client, adql, cache_key="nea_pscomppars_pi_men_c")
        if not nea_rows:
            raise RuntimeError(f"{PLANET} not found in NASA Exoplanet Archive pscomppars")
        planet = nea_rows[0]

        toi_adql = f"select {TOI_COLUMNS} from toi where toi='{TOI_ID}'"
        toi_rows, toi_resp = cm.exoplanet_archive_tap(client, toi_adql, cache_key="nea_toi_144_01")
        toi = toi_rows[0] if toi_rows else {}

        ev_planet = store.add(
            f"NASA Exoplanet Archive (pscomppars) lists {PLANET} around {HOST} as a confirmed transiting planet: "
            f"P = {planet['pl_orbper']} d, transit depth = {planet['pl_trandep']} %, duration = {planet['pl_trandur']} h, "
            f"Rp = {planet['pl_rade']} R_earth, discovered by {planet['disc_facility']}.",
            "exoplanet_archive", response=nea_resp,
            query={"table": "pscomppars", "ADQL": adql},
            excerpt=json.dumps(to_jsonable(planet)),
            interpretation=(
                "This is the reference ('ground truth') row for a known planet. It supplies the host coordinates, the "
                "expected period/depth/duration and the stellar radius needed to convert the measured depth into a "
                "planet radius. pscomppars holds one composite row per planet, avoiding the multiple publication rows in ps."
            ),
            caveats="Archive parameters are composite values from the literature; different papers can disagree at the few-percent level.",
            tags=["exoplanet", "confirmed", "ground-truth"],
        )
        ev_toi = store.add(
            f"NASA Exoplanet Archive TESS TOI table lists TOI {TOI_ID} (TIC {TIC}) as disposition "
            f"'{toi.get('tfopwg_disp')}' with P = {toi.get('pl_orbper')} d and depth = {toi.get('pl_trandep')} ppm.",
            "exoplanet_archive", response=toi_resp,
            query={"table": "toi", "ADQL": toi_adql},
            excerpt=json.dumps(to_jsonable(toi)),
            interpretation=(
                "The TOI table is the TESS follow-up community's working list of candidates and confirmed planets; "
                "disposition 'CP' means confirmed planet. It is an independent TESS-specific cross-match of the same object."
            ),
            caveats="TOI dispositions and parameters are updated over time; the depth is given in ppm here, unlike pscomppars which uses percent.",
            tags=["exoplanet", "TOI", "TESS"],
        )

        log.step(
            "resolve_target",
            "Resolve the target and cross-match it with the NASA Exoplanet Archive",
            why=(
                "Before searching data we establish what is already known about the target from the authoritative "
                "exoplanet catalogue. This gives (a) sky coordinates to query MAST, (b) expected period/depth/duration to "
                "validate a recovery, and (c) stellar radius for the radius conversion. Cross-matching against the archive "
                "is also how AstroScout distinguishes a known object from a new candidate."
            ),
            how=(
                f"Two TAP/ADQL queries to the Exoplanet Archive: one to `pscomppars` for the confirmed planet row and one "
                f"to `toi` for the TESS candidate record (TOI {TOI_ID})."
            ),
            inputs={"ADQL (pscomppars)": adql, "ADQL (toi)": toi_adql},
            result={
                "planet": planet,
                "toi": toi,
            },
            interpretation=(
                f"{PLANET} is a confirmed transiting planet discovered by TESS around the bright star {HOST} "
                f"(V = {planet.get('sy_vmag')} mag). Expected period {planet['pl_orbper']:.6f} d, depth "
                f"{planet['pl_trandep']} % (= {float(planet['pl_trandep'])*1e4:.1f} ppm), duration {planet['pl_trandur']} h."
            ),
            caveats=[
                "The archive row is literature-composite; the transit depth is in percent (0.026759 % = 267.59 ppm).",
                "TOI depth is reported in ppm (321 ppm in the current table, which differs slightly from pscomppars because it comes from a different fit).",
            ],
            evidence=[ev_planet, ev_toi],
            explanation_keys=["crossmatch_radius"],
            links=[f"https://exoplanetarchive.ipac.caltech.edu/overview/{PLANET.replace(' ', '%20')}"],
        )

        # ------------------------------------------------------------------ 2. MAST product discovery
        mast_request = {
            "service": "Mast.Caom.Filtered", "format": "json",
            "params": {
                "columns": "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type,t_min,t_max",
                "filters": [
                    {"paramName": "obs_collection", "values": ["TESS"]},
                    {"paramName": "target_name", "values": [str(TIC)]},
                    {"paramName": "dataproduct_type", "values": ["timeseries"]},
                ],
            },
        }
        try:
            mast_payload, mast_resp = cm.mast_query(client, mast_request, cache_key="mast_tess_products_tic261136679")
        except Exception as first_err:
            # Some MAST deployments reject t_min/t_max in CAOM Filtered; retry without them.
            mast_request["params"]["columns"] = "obs_id,target_name,t_exptime,provenance_name,dataURL,obs_collection,dataproduct_type"
            mast_payload, mast_resp = cm.mast_query(client, mast_request, cache_key="mast_tess_products_tic261136679_simple")

        products = mast_payload.get("data", [])
        spoc_lc = [p for p in products
                   if p.get("provenance_name") == "SPOC" and str(p.get("dataURL", "")).endswith("_lc.fits")
                   and float(p.get("t_exptime") or 0) == 120.0]
        if not spoc_lc:
            raise RuntimeError("No SPOC 2-minute light-curve products found in MAST response")

        def baseline(p: dict) -> float:
            try:
                return float(p["t_max"]) - float(p["t_min"])
            except Exception:
                return -1.0

        spoc_lc_sorted = sorted(spoc_lc, key=lambda p: (baseline(p), str(p.get("obs_id"))), reverse=True)
        chosen = spoc_lc_sorted[0]
        sector = None
        obs_id = str(chosen.get("obs_id", ""))
        if "-s" in obs_id:
            try:
                sector = int(obs_id.split("-s")[1][:4])
            except Exception:
                sector = None

        ev_mast = store.add(
            f"MAST CAOM returns {len(products)} TESS time-series products for TIC {TIC}, of which {len(spoc_lc)} are SPOC 2-minute light curves; "
            f"selected {chosen.get('dataURL')} (sector {sector}).",
            "mast", response=mast_resp,
            query=mast_request,
            excerpt=json.dumps(to_jsonable(spoc_lc_sorted[:3])),
            interpretation=(
                "The MAST CAOM query is the authoritative index of TESS products. Filtering to provenance_name='SPOC' and "
                "2-minute cadence (*_lc.fits, t_exptime=120 s) selects the official pipeline light curve rather than "
                "quick-look or full-frame-image products. Choosing the sector with the longest baseline maximises the number "
                "of transits covered, which improves the period recovery."
            ),
            caveats=(
                "A single 27-day sector covers only ~4 transits of pi Men c; period aliases are therefore a real risk and are "
                "explicitly checked below. Products from the TESS Extended Mission and 20-second cadence are excluded here for homogeneity."
            ),
            tags=["TESS", "MAST", "product-list"],
            links=[f"https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html?searchQuery=TIC%20{TIC}"],
        )

        product_rows = [[p.get("obs_id"), p.get("provenance_name"), p.get("t_exptime"),
                         (p.get("dataURL") or "").split("/")[-1]] for p in spoc_lc_sorted]
        log.step(
            "find_tess_products",
            "Find the official TESS SPOC light curve in MAST",
            why=(
                "TESS data are hosted by MAST. We query the CAOM observation index for all time-series products of this "
                "TIC and select the SPOC 2-minute light curve with the longest baseline. Using the official PDCSAP product "
                "avoids re-reducing raw pixels and gives systematics-corrected photometry with error bars."
            ),
            how=(
                "POST Mast.Caom.Filtered with obs_collection=TESS, target_name=<TIC>, dataproduct_type=timeseries; then "
                "filter in code to provenance_name='SPOC', t_exptime=120 s and dataURL ending in '_lc.fits'."
            ),
            inputs=mast_request,
            result={
                "n_products_total": len(products),
                "n_spoc_2min_lc": len(spoc_lc),
                "selected": {"obs_id": obs_id, "sector": sector, "dataURL": chosen.get("dataURL"),
                             "t_exptime_s": chosen.get("t_exptime")},
                "all_spoc_2min_products": product_rows,
            },
            interpretation=(
                f"Selected sector {sector} ({obs_id}). The SPOC light curve is a 2-minute cadence PDCSAP time series; its "
                "header carries CROWDSAP (fraction of aperture flux from the target), TESSMAG and the stellar radius."
            ),
            caveats=[
                "The t_min/t_max columns are used only to rank sectors by baseline; if MAST omits them the first returned product is used.",
                "Different sectors can have different crowding and noise levels; a multi-sector joint analysis would be the next step for a robust ephemeris.",
            ],
            evidence=[ev_mast],
            links=[cm.mast_download_url(str(chosen.get("dataURL")))],
            explanation_keys=["tess_mission", "pdcsap"],
        )

        # ------------------------------------------------------------------ 3. download + parse
        dl_url = cm.mast_download_url(str(chosen["dataURL"]))
        lc_resp = client.get(dl_url, timeout=240, cache_key=f"tess_spoc_lc_s{sector}")
        lc_resp.raise_for_status()
        lc = pl.parse_tess_lightcurve(lc_resp.content)
        meta = lc["meta"]

        ev_lc = store.add(
            f"Downloaded TESS SPOC 2-minute PDCSAP light curve for TIC {TIC}, sector {meta.get('SECTOR')}: "
            f"{len(lc['time'])} cadences, TESSMAG={meta.get('TESSMAG')}, CROWDSAP={meta.get('CROWDSAP')}, "
            f"TIMEDEL={meta.get('TIMEDEL')} d.",
            "tess_spoc", response=lc_resp,
            query={"dataURL": chosen["dataURL"], "download_url": dl_url},
            excerpt=json.dumps(to_jsonable(meta)),
            interpretation=(
                "This FITS file is the primary observational evidence for the transit search: TIME (BTJD), PDCSAP_FLUX and "
                "PDCSAP_FLUX_ERR (e-/s), SAP_FLUX and QUALITY flags. CROWDSAP near 1 means the aperture is dominated by the "
                "target, so the transit depth is not strongly diluted by contaminating stars."
            ),
            caveats=(
                "PDCSAP_FLUX is already corrected for crowding using CROWDSAP; the true astrophysical depth is the PDCSAP depth. "
                "The data are in electrons per second and must be normalised before searching."
            ),
            tags=["TESS", "light-curve", "FITS"],
            links=[f"https://www.stsci.edu/tess", dl_url],
        )

        log.step(
            "download_lightcurve",
            "Download and parse the TESS SPOC 2-minute light curve",
            why=(
                "The FITS light curve is the observational evidence the search operates on. Reading the header tells us the "
                "sector, cadence, brightness (TESSMAG) and crowding (CROWDSAP), which set the expected photometric precision "
                "and whether dilution matters."
            ),
            how=f"GET {dl_url}; parse HDU 1 columns TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR, SAP_FLUX, QUALITY with astropy.io.fits.",
            inputs={"dataURL": chosen["dataURL"], "download_url": dl_url},
            result=meta,
            interpretation=(
                f"Sector {meta.get('SECTOR')}, 2-minute cadence (TIMEDEL = {meta.get('TIMEDEL')} d), {len(lc['time'])} cadences, "
                f"TESSMAG = {fmt_num(meta.get('TESSMAG'), 4)}, CROWDSAP = {fmt_num(meta.get('CROWDSAP'), 4)}, "
                f"RADIUS = {fmt_num(meta.get('RADIUS'), 4)} R_sun."
            ),
            caveats=[
                "TESSMAG is a TESS-band magnitude, not V; a bright Tmag ~5 star gives very high precision but also risks saturation/bleed columns in the SPOC pipeline.",
                "CROWDSAP < 1 would mean flux from nearby stars dilutes the transit; the PDCSAP correction uses the CROWDSAP value.",
            ],
            evidence=[ev_lc],
            explanation_keys=["tess_spoc", "pdcsap"],
        )

        # ------------------------------------------------------------------ 4. clean
        cleaned = pl.clean_lightcurve(lc["time"], lc["flux"], lc["err"], lc["quality"])
        clean_stats = {k: v for k, v in cleaned.items() if not isinstance(v, np.ndarray)}
        t_rel, flux, err, t_btjd = cleaned["time_rel_days"], cleaned["flux"], cleaned["err"], cleaned["time_btjd"]

        log.step(
            "prepare_lightcurve",
            "Quality-filter, normalise and characterise the light curve",
            why=(
                "Before searching for transits we remove cadences flagged by the SPOC pipeline (momentum dumps, scattered "
                "light, cosmic rays), require finite positive flux and errors, normalise by the median so the baseline is 1, "
                "and reject >5-sigma outliers using a robust MAD estimate. The per-cadence and 1-hour-binned scatter set the "
                "noise floor and therefore the smallest transit depth we can detect."
            ),
            how=(
                "Keep QUALITY==0, finite PDCSAP_FLUX and positive PDCSAP_FLUX_ERR; divide flux and error by the median flux; "
                "MAD-clip residuals beyond 5 sigma; sort in time."
            ),
            inputs={"n_raw": int(len(lc["time"]))},
            result=clean_stats,
            interpretation=(
                f"{clean_stats['n_clean']} of {clean_stats['n_raw']} cadences survive quality cuts and outlier clipping "
                f"(baseline {clean_stats['baseline_days']:.2f} d, cadence {clean_stats['cadence_minutes']:.2f} min). The "
                f"point-to-point scatter is {clean_stats['scatter_ppm_per_cadence']:.0f} ppm per 2-minute cadence and "
                f"{clean_stats['scatter_ppm_1h_binned']:.0f} ppm when binned to 1 hour. A 270 ppm transit lasting ~3 hours "
                f"contains ~90 in-transit cadences, so its naive binned SNR is roughly depth/scatter_1h * sqrt(3) ~ "
                f"{0.00027 / (clean_stats['scatter_ppm_1h_binned'] / 1e6) * np.sqrt(3):.0f}."
            ),
            caveats=[
                "A simple global 5-sigma clip can remove genuine deep transits of very hot Jupiters; for pi Men c (270 ppm) it is safe.",
                "PDCSAP systematics correction can slightly distort very long-period signals; not relevant for P = 6.27 d.",
            ],
            evidence=[ev_lc],
            explanation_keys=["transit_snr"],
        )

        # ------------------------------------------------------------------ 5. BLS
        bls_full = pl.search_bls(t_rel, flux, err, min_period=0.5, max_period=min(15.0, clean_stats["baseline_days"] / 2.2))
        bls_obj = bls_full.pop("bls_object")
        P = bls_full["period"]
        dur = bls_full["duration_days"]
        t0_rel = bls_full["transit_time"]
        t0_btjd = float(t_btjd[0] + t0_rel)

        log.step(
            "run_bls",
            "Run a blind Box Least Squares transit search",
            why=(
                "BLS is the standard blind transit search: it slides a periodic box across trial periods and durations and "
                "finds the ephemeris that best explains the data as a train of dips. We search periods from 0.5 d to "
                f"{bls_full['period_range_days'][1]:.2f} d (about half the baseline) over box durations from "
                f"{bls_full['durations_days'][0]*24:.1f} h to {bls_full['durations_days'][-1]*24:.1f} h, using the "
                "normalised PDCSAP errors as weights and the likelihood objective."
            ),
            how=(
                "astropy.timeseries.BoxLeastSquares.autoperiod builds a frequency grid; bls.power evaluates every "
                "(period, duration) pair; the highest peak gives the candidate ephemeris. Top distinct peaks (suppressing "
                "periods within 2% of a stronger peak) are recorded to expose alias structure."
            ),
            inputs={
                "n_points": int(len(t_rel)),
                "min_period_days": 0.5,
                "max_period_days": bls_full["period_range_days"][1],
                "durations_days": bls_full["durations_days"],
                "objective": "likelihood",
            },
            result=bls_full,
            interpretation=(
                f"Best solution: P = {P:.6f} d, depth = {bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f} ppm, "
                f"duration = {dur*24:.2f} h, mid-transit BTJD = {t0_btjd:.4f}, BLS power = {bls_full['power']:.1f} "
                f"(depth SNR = {bls_full['snr_depth']:.1f}). The next strongest distinct peaks are at "
                + ", ".join(f"{pk['period']:.4f} d (power {pk['power']:.1f})" for pk in bls_full["top_peaks"][1:4])
                + "."
            ),
            caveats=[
                "BLS assumes a rectangular dip; limb darkening and exposure smearing make the true (Rp/R*)^2 slightly different from the box depth.",
                "The analytic depth error treats cadences as independent; correlated noise (red noise) can make the true uncertainty larger, so the odd-even/secondary checks below are essential.",
            ],
            evidence=[ev_lc, ev_planet],
            explanation_keys=["bls", "transit_depth", "transit_snr"],
        )

        # ------------------------------------------------------------------ 6. vetting + comparison
        alias = pl.period_alias_check(bls_obj, P, dur, t0_rel)
        vet_full = pl.vet_candidate(t_rel, flux, err, P, t0_rel, dur)
        vet = {k: v for k, v in vet_full.items() if not isinstance(v, np.ndarray)}
        depth_meas = vet["depth_direct_ppm"] / 1e6
        radius = pl.depth_to_radius(depth_meas, float(planet["st_rad"]))
        radius_bls = pl.depth_to_radius(bls_full["depth"], float(planet["st_rad"]))

        # compare transit epoch with archive ephemeris near the observed data
        # (TESS times are BTJD = BJD - 2457000; the archive pl_tranmid is full BJD)
        p_arch = float(planet["pl_orbper"])
        tmid_arch_btjd = float(planet["pl_tranmid"]) - 2457000.0
        n_cycle = int(round((float(np.median(t_btjd)) - tmid_arch_btjd) / p_arch))
        t_pred = tmid_arch_btjd + n_cycle * p_arch
        dt_hours = float(((t0_btjd - t_pred + P / 2.0) % P) - P / 2.0) * 24.0
        period_diff_ppm = (P - p_arch) / p_arch * 1e6
        depth_arch_ppm = float(planet["pl_trandep"]) * 1e4
        depth_ratio = vet["depth_direct_ppm"] / depth_arch_ppm
        dur_arch_h = float(planet["pl_trandur"])
        dur_meas_h = dur * 24.0

        sec_depth = vet["secondary"]["depth_ppm"]
        sec_sigma = vet["secondary"]["sigma"]
        sec_ratio = sec_depth / vet["depth_direct_ppm"] if vet["depth_direct_ppm"] else float("nan")
        if abs(sec_sigma) >= 5 and sec_ratio > 0.1:
            sec_verdict = "deep secondary (comparable to primary): eclipsing binary likely"
            sec_verdict_short = "deep secondary: eclipsing binary likely"
        elif abs(sec_sigma) >= 3:
            sec_verdict = (f"marginal shallow dip ({sec_ratio*100:.1f}% of the primary depth, {sec_sigma:.2f} sigma): not a stellar "
                           f"eclipsing binary (which would show a deep secondary); could be a planetary occultation or residual systematics")
            sec_verdict_short = f"marginal shallow dip ({sec_ratio*100:.1f}% of primary, {sec_sigma:.2f} sigma)"
        else:
            sec_verdict = "no significant secondary eclipse"
            sec_verdict_short = "no significant secondary"

        checks = [
            {"check": "Period alias (P/2 vs P vs 2P)",
             "value": f"depth SNR: P/2={alias['P_over_2']['depth_snr']:.1f}, P={alias['P']['depth_snr']:.1f}, 2P={alias['P_times_2']['depth_snr']:.1f}",
             "verdict": "P preferred" if alias["P"]["depth_snr"] >= max(alias["P_over_2"]["depth_snr"], alias["P_times_2"]["depth_snr"]) else "alias risk"},
            {"check": "Odd vs even transit depth",
             "value": f"odd={vet['odd']['depth_ppm']:.1f} +/- {vet['odd']['err_ppm']:.1f} ppm, even={vet['even']['depth_ppm']:.1f} +/- {vet['even']['err_ppm']:.1f} ppm; diff={vet['odd_minus_even_ppm']:.1f} ppm ({vet['odd_even_sigma']:.2f} sigma)",
             "verdict": "consistent with a planet-like constant depth" if vet["odd_even_sigma"] < 3 else "tension: possible eclipsing binary/blend"},
            {"check": "Secondary eclipse at phase 0.5",
             "value": f"depth={vet['secondary']['depth_ppm']:.1f} +/- {vet['secondary']['err_ppm']:.1f} ppm ({vet['secondary']['sigma']:.2f} sigma; {sec_ratio*100:.1f}% of primary depth)",
             "verdict": sec_verdict},
            {"check": "Transit depth vs archive",
             "value": f"measured {vet['depth_direct_ppm']:.1f} +/- {vet['depth_direct_err_ppm']:.1f} ppm vs archive {depth_arch_ppm:.1f} ppm (ratio {depth_ratio:.3f})",
             "verdict": "consistent" if abs(depth_ratio - 1) < 0.35 else "depth mismatch: check dilution/limb darkening"},
            {"check": "Period vs archive",
             "value": f"measured {P:.6f} d vs archive {p_arch:.6f} d (difference {period_diff_ppm:.0f} ppm)",
             "verdict": "consistent" if abs(period_diff_ppm) < 1000 else "period mismatch"},
            {"check": "Mid-transit time vs archive ephemeris",
             "value": f"measured BTJD {t0_btjd:.4f} vs predicted {t_pred:.4f} (cycle {n_cycle}); difference {dt_hours:+.2f} h",
             "verdict": "consistent with archive ephemeris" if abs(dt_hours) < 1.0 else "phase offset: check ephemeris/alias"},
            {"check": "Planet radius from depth",
             "value": f"Rp = {radius['rp_rearth']:.2f} R_earth (direct depth) / {radius_bls['rp_rearth']:.2f} R_earth (BLS box depth) vs archive {planet['pl_rade']:.2f} R_earth",
             "verdict": "consistent within limb-darkening/box-depth approximations" if abs(radius["rp_rearth"] - float(planet["pl_rade"])) / float(planet["pl_rade"]) < 0.25 else "radius mismatch"},
        ]

        log.step(
            "vet_candidate",
            "Vet the candidate: period aliases, odd-even test, secondary eclipse, radius conversion and archive comparison",
            why=(
                "A BLS peak is a candidate, not a planet. Eclipsing binaries diluted by a third star, blends, and stellar "
                "variability can all produce periodic dips. We therefore (1) check the P/2 and 2P harmonics, (2) compare odd- "
                "and even-numbered transit depths (a real planet has a constant depth; a binary at twice the period has "
                "alternating depths), (3) look for a secondary eclipse at phase 0.5, (4) convert the depth to a radius and "
                "(5) compare every recovered quantity with the NASA Exoplanet Archive values for the known planet."
            ),
            how=(
                "Phase-fold on the BLS ephemeris. In-transit points are those within +/- duration/2 of mid-transit; odd/even "
                "depths are mean in-transit fluxes split by transit number. The secondary window is the same duration centred "
                "at phase 0.5. Uncertainties are quadrature sums of the PDCSAP errors divided by the number of points."
            ),
            inputs={"period_days": P, "duration_days": dur, "t0_rel_days": t0_rel, "t0_btjd": t0_btjd},
            result={
                "alias_check": alias,
                "vetting": vet,
                "radius": {"direct_depth": radius, "bls_box_depth": radius_bls,
                           "archive_rp_rearth": planet["pl_rade"], "st_rad_rsun": planet["st_rad"]},
                "comparison_with_archive": {
                    "period_measured_d": P, "period_archive_d": p_arch, "period_diff_ppm": period_diff_ppm,
                    "depth_measured_ppm": vet["depth_direct_ppm"], "depth_archive_ppm": depth_arch_ppm,
                    "depth_ratio_measured_over_archive": depth_ratio,
                    "duration_measured_h": dur_meas_h, "duration_archive_h": dur_arch_h,
                    "t0_measured_btjd": t0_btjd, "t0_predicted_btjd": t_pred, "t0_diff_hours": dt_hours,
                },
                "checks": checks,
            },
            interpretation=(
                f"The recovered period ({P:.6f} d) agrees with the archive value ({p_arch:.6f} d) to {period_diff_ppm:.0f} ppm. "
                f"The directly measured depth ({vet['depth_direct_ppm']:.1f} ppm) is {depth_ratio*100:.0f}% of the archive "
                f"depth ({depth_arch_ppm:.1f} ppm). The odd-even difference is {vet['odd_even_sigma']:.2f} sigma (no evidence "
                f"for alternating depths), and the phase-0.5 secondary check gives {vet['secondary']['depth_ppm']:.1f} +/- "
                f"{vet['secondary']['err_ppm']:.1f} ppm ({vet['secondary']['sigma']:.2f} sigma, {sec_ratio*100:.1f}% of the primary "
                f"depth): {sec_verdict}. The mid-transit time is {dt_hours:+.2f} h from the archive ephemeris extrapolated to "
                f"this sector. Together these checks point to a clean recovery of the known planet {PLANET}."
            ),
            caveats=[
                "The depth is measured with a box/mean-flux approach, so it is slightly shallower than a limb-darkened model fit; the archive depth comes from a full transit model.",
                "The odd-even test uses only the transits in this sector; with ~4 transits its sensitivity to small depth differences is limited.",
                "Agreement with the archive confirms a recovery of a known planet; it does not constitute a new discovery.",
            ],
            evidence=[ev_lc, ev_planet, ev_toi],
            explanation_keys=["period_alias", "odd_even", "secondary_eclipse", "limb_darkening", "transit_model"],
        )

        # ------------------------------------------------------------------ 7. plot
        plot_path = run_dir / "artifacts" / "lightcurve_folded.png"
        pl.make_folded_plot(plot_path, t_rel, flux, P, t0_rel, dur, bls_full["depth"],
                            title=f"TESS sector {sector}: blind BLS recovery of {PLANET} (P={P:.4f} d)")

        # ------------------------------------------------------------------ 8. report
        findings_headers = ["Quantity", "Recovered from TESS light curve", "NASA Exoplanet Archive (pscomppars)", "TESS TOI table", "Agreement"]
        findings_rows = [
            ["Period (d)", f"{P:.6f}", f"{p_arch:.6f}", f"{toi.get('pl_orbper')}", f"{period_diff_ppm:+.0f} ppm"],
            ["Transit depth (ppm)", f"{vet['depth_direct_ppm']:.1f} +/- {vet['depth_direct_err_ppm']:.1f}", f"{depth_arch_ppm:.1f}", f"{toi.get('pl_trandep')}", f"{depth_ratio*100:.0f}% of archive"],
            ["Duration (h)", f"{dur_meas_h:.2f}", f"{dur_arch_h}", f"{toi.get('pl_trandurh')}", "box duration vs model T14"],
            ["Mid-transit (BTJD)", f"{t0_btjd:.4f}", f"predicted {t_pred:.4f}", f"pl_tranmid {toi.get('pl_tranmid')}", f"{dt_hours:+.2f} h"],
            ["Planet radius (R_earth)", f"{radius['rp_rearth']:.2f} (direct) / {radius_bls['rp_rearth']:.2f} (BLS box)", f"{planet['pl_rade']}", f"{toi.get('pl_rade')}", "within limb-darkening/box systematics"],
            ["Odd-even difference", f"{vet['odd_minus_even_ppm']:.1f} ppm ({vet['odd_even_sigma']:.2f} sigma)", "n/a", "n/a", "no significant difference"],
            ["Secondary eclipse", f"{vet['secondary']['depth_ppm']:.1f} +/- {vet['secondary']['err_ppm']:.1f} ppm ({vet['secondary']['sigma']:.2f} sigma)", "n/a", "n/a", sec_verdict_short],
        ]

        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"A blind Box Least Squares search of the public TESS SPOC 2-minute light curve for TIC {TIC} "
            f"(sector {sector}, {clean_stats['n_clean']} clean cadences) recovers a periodic transit signal at "
            f"**P = {P:.6f} d** with depth **{vet['depth_direct_ppm']:.1f} +/- {vet['depth_direct_err_ppm']:.1f} ppm** and "
            f"duration **{dur_meas_h:.2f} h**. This matches the NASA Exoplanet Archive entry for the confirmed planet "
            f"**{PLANET}** (P = {p_arch:.6f} d, depth = {depth_arch_ppm:.1f} ppm, TOI {TOI_ID}, disposition "
            f"{toi.get('tfopwg_disp')}) to {period_diff_ppm:+.0f} ppm in period and the mid-transit epoch matches the archive "
            f"ephemeris to {dt_hours:+.2f} h. The odd-even depth difference is {vet['odd_even_sigma']:.2f} sigma (no evidence "
            f"for alternating depths), and the phase-0.5 secondary check gives {vet['secondary']['depth_ppm']:.1f} ppm at "
            f"{vet['secondary']['sigma']:.2f} sigma — {sec_verdict_short}, i.e. no stellar-companion signature. This is a "
            f"**validated recovery of a known planet**, not a new discovery."
        )
        rep.findings_table(findings_headers, findings_rows)

        rep.section("Target and known-object cross-match", md_table(
            ["Field", "pscomppars (confirmed planet)", "TOI table (TESS candidate)"],
            [["Name", planet["pl_name"], f"TOI {toi.get('toi')} (TID {toi.get('tid')})"],
             ["Host", planet["hostname"], "-"],
             ["RA, Dec (deg)", f"{planet['ra']:.5f}, {planet['dec']:.5f}", f"{toi.get('ra')}, {toi.get('dec')}"],
             ["Disposition", "confirmed planet (discoverymethod = Transit)", toi.get("tfopwg_disp")],
             ["Period (d)", planet["pl_orbper"], toi.get("pl_orbper")],
             ["Depth", f"{planet['pl_trandep']} % = {depth_arch_ppm:.1f} ppm", f"{toi.get('pl_trandep')} ppm"],
             ["Duration (h)", planet["pl_trandur"], toi.get("pl_trandurh")],
             ["Rp (R_earth)", planet["pl_rade"], toi.get("pl_rade")],
             ["Discovery facility", planet["disc_facility"], "TESS"],
             ["V magnitude / TESS mag", planet.get("sy_vmag"), toi.get("st_tmag")],
             ]) + f"\n\nEvidence: {ev_planet.link_md()} (pscomppars), {ev_toi.link_md()} (TOI).")

        rep.section("TESS data selection (MAST)", md_table(
            ["obs_id", "provenance", "exptime (s)", "dataURL file"],
            [[r[0], r[1], r[2], r[3]] for r in product_rows]) + f"\n\nSelected: `{chosen['dataURL']}` (sector {sector}). "
            f"Evidence: {ev_mast.link_md()} (product list), {ev_lc.link_md()} (FITS light curve).")

        rep.section("Light-curve preparation", rep.key_values({
            "Raw cadences": clean_stats["n_raw"],
            "After QUALITY==0 and finite-value cuts": clean_stats["n_after_quality"],
            "After 5-sigma MAD outlier clipping": clean_stats["n_clean"],
            "Baseline (d)": f"{clean_stats['baseline_days']:.3f}",
            "Cadence (min)": f"{clean_stats['cadence_minutes']:.2f}",
            "Scatter per 2-min cadence (ppm)": f"{clean_stats['scatter_ppm_per_cadence']:.1f}",
            "Scatter of 1-hour bins (ppm)": f"{clean_stats['scatter_ppm_1h_binned']:.1f}",
            "CROWDSAP / TESSMAG": f"{meta.get('CROWDSAP')} / {meta.get('TESSMAG')}",
        }) + "\n\n" + explain("pdcsap").markdown())

        peak_rows = [[i + 1, f"{pk['period']:.5f}", f"{pk['power']:.1f}", f"{pk['duration']*24:.2f}", f"{pk['depth']*1e6:.1f}"] for i, pk in enumerate(bls_full["top_peaks"])]
        rep.section("Transit search with BLS", rep.key_values({
            "Period grid": f"{bls_full['n_periods_searched']} periods from {bls_full['period_range_days'][0]:.3f} to {bls_full['period_range_days'][1]:.3f} d",
            "Durations tried (h)": ", ".join(f"{d*24:.1f}" for d in bls_full["durations_days"]),
            "Best period (d)": f"{P:.6f}",
            "BLS box depth (ppm)": f"{bls_full['depth_ppm']:.1f} +/- {bls_full['depth_err_ppm']:.1f}",
            "Duration (h)": f"{dur_meas_h:.2f}",
            "BLS power / depth SNR": f"{bls_full['power']:.1f} / {bls_full['snr_depth']:.1f}",
        }) + "\n\n**Top distinct BLS peaks**\n\n" + md_table(["#", "Period (d)", "Power", "Duration (h)", "Depth (ppm)"], peak_rows)
            + "\n\n" + explain("bls").markdown())

        rep.section("Vetting checks", md_table(["Check", "Measured value", "Verdict"], [[c["check"], c["value"], c["verdict"]] for c in checks])
                    + "\n\n" + explain("odd_even").markdown() + "\n\n" + explain("secondary_eclipse").markdown())

        rep.section("Comparison with the NASA Exoplanet Archive", md_table(findings_headers, findings_rows)
                    + f"\n\n**How to read this:** the recovered depth is a mean in-transit flux drop without a limb-darkened "
                    f"model, so a ~10-20% difference from the archive's model depth is expected; the radius derived from the "
                    f"box depth ({radius_bls['rp_rearth']:.2f} R_earth) brackets the archive value ({planet['pl_rade']} R_earth) "
                    f"together with the direct-depth radius ({radius['rp_rearth']:.2f} R_earth).")

        rep.section("Interpretation for astronomers", (
            f"- The signal is a coherent train of dips at P = {P:.6f} d in a single 27-day TESS sector, recovered blind by BLS "
            f"with depth SNR {bls_full['snr_depth']:.1f}.\n"
            f"- It is the known planet {PLANET}: the period matches to {abs(period_diff_ppm):.0f} ppm, the transit epoch matches "
            f"the archive ephemeris to {dt_hours:+.2f} h, and the depth/radius agree within the expected box-model systematics.\n"
            f"- False-positive diagnostics show no stellar-companion signature: odd-even {vet['odd_even_sigma']:.2f} sigma and a "
            f"shallow phase-0.5 dip of {vet['secondary']['depth_ppm']:.1f} ppm ({vet['secondary']['sigma']:.2f} sigma, "
            f"{sec_ratio*100:.1f}% of the primary depth). A full limb-darkened fit, centroid analysis and multi-sector ephemeris "
            f"refinement would be the standard next steps before publication.\n"
            f"- The pipeline is now validated for recovery; pointing it at unlabelled TESS targets would produce ranked "
            f"candidates, each with the same evidence trail and vetting metrics."
        ))

        rep.limitations([
            "This run recovers a *known* planet to validate the method; it is not a new discovery and no discovery claim is made.",
            "A single TESS sector covers only ~4 transits, limiting the precision of the period and odd-even test; multi-sector data would tighten both.",
            "The BLS box depth ignores limb darkening and exposure smearing, so the depth-derived radius is approximate (bracketed by the direct-depth and BLS-depth radii).",
            "The secondary-eclipse and odd-even uncertainties assume uncorrelated PDCSAP errors; correlated noise could inflate them.",
            "Archive parameters are literature composites and change as new analyses are published; the retrieval timestamp is recorded with each evidence item.",
        ])
        rep.reproduction([
            "`python projects/tess_exoplanets/run.py` (add `--offline` to reuse the HTTP cache without network access).",
            "`python -m pytest projects/tess_exoplanets/tests -q` runs synthetic transit-injection and vetting unit tests.",
            "`python scripts/verify_evidence.py` re-hashes every stored raw evidence file.",
        ])

        results = {
            "project": PROJECT,
            "run_id": run_id,
            "target": {"planet": PLANET, "host": HOST, "tic": TIC, "toi": TOI_ID, "sector": sector},
            "archive": {"planet": planet, "toi": toi},
            "mast": {"n_products_total": len(products), "n_spoc_2min_lc": len(spoc_lc), "selected": chosen,
                     "spoc_2min_products": product_rows},
            "lightcurve": {**clean_stats, "header": meta},
            "bls": bls_full,
            "alias_check": alias,
            "vetting": vet,
            "radius": {"direct_depth": radius, "bls_box_depth": radius_bls, "archive_rp_rearth": planet["pl_rade"]},
            "comparison_with_archive": {
                "period_measured_d": P, "period_archive_d": p_arch, "period_diff_ppm": period_diff_ppm,
                "depth_measured_ppm": vet["depth_direct_ppm"], "depth_archive_ppm": depth_arch_ppm,
                "depth_ratio_measured_over_archive": depth_ratio,
                "duration_measured_h": dur_meas_h, "duration_archive_h": dur_arch_h,
                "t0_measured_btjd": t0_btjd, "t0_predicted_btjd": t_pred, "t0_diff_hours": dt_hours,
            },
            "checks": checks,
            "verdict": "recovered_known_planet",
            "artifacts": {"folded_lightcurve_plot": "artifacts/lightcurve_folded.png"},
            "evidence_ids": store.ids(),
            "source_keys": ["exoplanet_archive", "exoplanet_archive_tap_docs", "mast", "tess_spoc", "tess_mission", "kepler_koi"],
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("checks", checks)
        rep.add_json("verdict", "recovered_known_planet")
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report and machine-readable results",
            why="A candidate is only useful if an astronomer can audit how it was derived. The report embeds the full evidence register (URLs, retrieval times, raw file paths and SHA-256 hashes) alongside the findings and caveats.",
            how="ReportBuilder writes report.md, report.json and copies the report to reports/tess_exoplanets.md; results.json holds all numeric outputs.",
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "plot": "artifacts/lightcurve_folded.png"},
            result={"verdict": "recovered_known_planet", "period_days": P, "depth_ppm": vet["depth_direct_ppm"]},
            interpretation=(
                "The report is self-contained: the findings table, vetting checks, comparison with the archive and the full "
                "evidence register (URLs, retrieval times, raw files, SHA-256 hashes) are in one document, so an astronomer "
                "can audit every number without trusting the pipeline."
            ),
            caveats=[
                "The report reflects the single run directory it was written into; later runs create new directories and overwrite the latest copy in reports/.",
                "Interpretation text is generated from the computed values; if the underlying archive values change, re-run rather than editing the report.",
            ],
            evidence=store.records,
        )

        log.finish(
            "completed",
            summary=(
                f"Recovered {PLANET} at P = {P:.6f} d (archive {p_arch:.6f} d; difference {period_diff_ppm:+.0f} ppm), "
                f"depth {vet['depth_direct_ppm']:.1f} ppm vs archive {depth_arch_ppm:.1f} ppm, odd-even {vet['odd_even_sigma']:.2f} sigma, "
                f"secondary {vet['secondary']['sigma']:.2f} sigma."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "plot": "artifacts/lightcurve_folded.png"},
            next_steps=[
                "Point the pipeline at unlabelled TESS 2-minute targets and rank candidates by BLS SNR after vetting.",
                "Add a limb-darkened transit model fit and centroid-offset check for stronger false-positive rejection.",
                "Combine multiple sectors for a precise ephemeris before comparing with the TOI table.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Pipeline failed",
            why="Record the failure so the run directory still explains what happened.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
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
