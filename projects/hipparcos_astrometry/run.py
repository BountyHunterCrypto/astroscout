#!/usr/bin/env python
"""Hipparcos-Gaia proper-motion anomaly screening of known exoplanet hosts.

For a sample of 15 bright, well-known exoplanet hosts (hot Jupiters, warm and
cool giants, directly imaged companions, evolved stars) this pipeline:

1. selects the hosts from the NASA Exoplanet Archive (pscomppars);
2. queries Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) for J1991.25
   positions, proper motions, parallaxes and their formal errors;
3. links each HIP star to Gaia DR3 via gaiadr3.hipparcos2_best_neighbour, with
   a cone-search fallback at the propagated Hipparcos position for stars
   missing from the best-neighbour table;
4. retrieves Gaia DR3 astrometry (J2016.0);
5. computes the 24.75-yr long-baseline proper motion mu_HG, three anomaly
   significances (Gaia-Hipparcos pm difference; mu_HG vs Gaia; mu_HG vs
   Hipparcos), position-space residuals and screening flags;
6. interprets every host alongside its known planets (reflex acceleration and
   velocity scales), writes a plot, report, results and evidence register.

Everything is logged with astronomer-facing explanations and recorded as
evidence with exact query URLs, raw responses and SHA-256 hashes.

Usage:
    python projects/hipparcos_astrometry/run.py [--offline] [--run-id RUNID] [--no-console]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import (  # noqa: E402
    EvidenceStore, HttpClient, ReportBuilder, RunLogger, explain, fmt_num, md_table,
    new_run_dir, new_run_id, slugify, to_jsonable, write_json,
)
from astroscout_core import crossmatch as cm  # noqa: E402
from astroscout_core.provenance import source  # noqa: E402

import pipeline as pl  # noqa: E402

PROJECT = "hipparcos_astrometry"
TITLE = "Hipparcos-Gaia proper-motion anomaly screening of known exoplanet hosts"

# Curated sample (order defines the tables).  All 15 hosts are present in the
# NEA pscomppars query below; the set spans hot Jupiters, warm/cool giants,
# eccentric giants, directly imaged companions and evolved hosts.
SAMPLE_HOSTS = [
    "51 Peg", "ups And", "tau Boo", "55 Cnc", "HD 209458", "HD 189733",
    "gam Cep", "iot Dra", "HD 39091", "HD 80606", "HD 206893", "bet Pic",
    "HR 8799", "eps Eri", "HD 62509",
]

NEA_ADQL = (
    "select hostname, pl_name, ra, dec, pl_orbper, pl_orbeccen, pl_rade, pl_bmasse, pl_orbsmax, "
    "sy_vmag, sy_pnum, discoverymethod, st_mass from pscomppars "
    "where sy_vmag < 9.5 and discoverymethod in ('Radial Velocity','Imaging') order by sy_vmag asc"
)
HIP_COLUMNS = "HIP,RArad,DErad,e_RArad,e_DErad,Plx,e_Plx,pmRA,e_pmRA,pmDE,e_pmDE,Hpmag,B-V"
GAIA_COLUMNS = ("source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, pmra, pmra_error, "
                "pmdec, pmdec_error, ruwe, phot_g_mean_mag, radial_velocity")
HIP_CONE_RADIUS_ARCSEC = 60.0
GAIA_FALLBACK_RADIUS_ARCSEC = 5.0
GAIA_FALLBACK_ACCEPT_ARCSEC = 2.0

SPECIAL_NOTES = {
    "tau Boo": (
        "tau Boo b is one of the most massive hot Jupiters known, so its astrometric reflex velocity is the "
        "largest among the hot-Jupiter hosts in this sample; the huge anomaly is naturally explained by this "
        "known planet rather than by a new companion."
    ),
    "gam Cep": (
        "gamma Cephei is a known binary with a low-mass stellar companion; the planet alone cannot explain the "
        "~45 mas/yr proper-motion difference, so the stellar companion and/or Hipparcos systematics for this "
        "bright star (Hp = 3.38, G = 2.94) are the more plausible drivers. This is not evidence for the planet."
    ),
    "HR 8799": (
        "HR 8799 is a bright gamma Doradus variable with a debris disk; the anomaly is small in absolute terms "
        "(~0.4 mas/yr) and of the same order as the reflex scale of the innermost imaged planet e, so a planetary "
        "origin is plausible but not decisive; the cone-search fallback link and RUWE = 1.47 warrant caution."
    ),
    "HD 206893": (
        "HD 206893 hosts a directly imaged brown dwarf/planet (b, ~20 Mjup at ~11 au) and planet c (~11 Mjup at "
        "~3.7 au); their reflex velocities are comparable to the observed sub-mas/yr discrepancy between the "
        "long-baseline proper motion and Gaia's Dec proper motion."
    ),
    "HD 39091": (
        "pi Men (HD 39091) b is a ~12 Mjup super-Jupiter at ~3.1 au (P ~ 5.7 yr); its reflex velocity is comparable "
        "to the observed ~1-2 mas/yr proper-motion differences, so the anomaly is consistent with the known planet "
        "(the system also hosts smaller planets c and d)."
    ),
    "bet Pic": (
        "beta Pictoris hosts directly imaged giant planets (b at ~10 au with P ~ 24 yr, c at ~2.7 au with P ~ 3.3 yr) "
        "and a debris disk; their reflex velocities are comparable to the observed ~0.9 mas/yr mu_HG minus Hipparcos "
        "discrepancy, although RUWE = 3.07 limits the Gaia astrometry."
    ),
    "eps Eri": (
        "epsilon Eridani b (~1 Mjup at ~3.5 au, P ~ 7.3 yr) has a reflex velocity comparable to the observed "
        "~1.5 mas/yr proper-motion difference; the star also has a debris disk and RUWE = 2.72, so a planetary "
        "interpretation is plausible but not unique."
    ),
    "ups And": (
        "ups And hosts three known planets; c (P ~ 241 d) is mostly averaged out over the ~3-yr catalogue windows "
        "while d (P ~ 3.5 yr) could contribute, but RUWE = 7.25 means the Gaia single-star solution is very poor, "
        "so the ~4 sigma flag is not robust."
    ),
    "HD 80606": (
        "HD 80606 b is a massive eccentric giant (P ~ 111 d, e ~ 0.93); for this V ~ 9.1 star the Hipparcos "
        "proper-motion errors (6.7 and 4.3 mas/yr) are too large to detect its expected reflex motion."
    ),
    "iot Dra": (
        "iot Dra b (P ~ 1.4 yr) is averaged out within the multi-year Hipparcos and Gaia windows; the long-period "
        "planet c (P ~ 68 yr at ~19 au) induces only a small reflex velocity, consistent with the low significance."
    ),
    "51 Peg": (
        "51 Peg b (P ~ 4.23 d, ~0.6 Mjup) gives a reflex velocity of order 1 mas/yr; the sub-mas/yr Dec difference "
        "(~2.7 sigma) is consistent with a partially averaged hot-Jupiter wobble but lies below the flag threshold."
    ),
    "55 Cnc": (
        "55 Cnc d (P ~ 13.1 yr, ~3.9 Mjup) gives a reflex velocity of order 1 mas/yr; the observed sub-mas/yr "
        "difference is consistent with it but not significant."
    ),
    "HD 209458": (
        "HD 209458 b is a hot Jupiter with a small expected astrometric wobble; the ~2 sigma result is consistent "
        "with noise plus a small averaged wobble."
    ),
    "HD 189733": (
        "HD 189733 b is a hot Jupiter with a reflex velocity of a few mas/yr; the ~1.5 mas/yr Gaia-Hipparcos "
        "proper-motion difference is consistent with a partially averaged wobble, and the borderline 3.96 sigma "
        "result (metric b: a 0.09 mas/yr offset measured with Gaia's very small error) sits just below the 4 sigma "
        "flag cut."
    ),
    "HD 62509": (
        "Pollux (HD 62509) is too bright (V = 1.13) to have a Gaia DR3 five-parameter astrometric solution; no "
        "Hipparcos-Gaia proper-motion anomaly can be computed from these catalogues."
    ),
}


# --------------------------------------------------------------------------- small helpers
def _f(x, spec: str = ".2f") -> str:
    if x is None:
        return "n/a"
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if not math.isfinite(v):
        return "n/a"
    return format(v, spec)


def _r(x, nd: int = 3):
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    return round(v, nd)


SHORT_CLASS = {
    "hot Jupiter / ultra-short-period": "hot Jupiter",
    "warm giant": "warm giant",
    "cool giant": "cool giant",
    "long-period companion": "long-period",
    "direct-imaging / long-period companion": "direct imaging",
}


def _short_class(p: dict) -> str:
    return SHORT_CLASS.get(p.get("class", ""), p.get("class", ""))


def _planet_brief(p: dict) -> str:
    bits = [_short_class(p)]
    if p.get("mass_mjup") is not None:
        bits.append(f"{_f(p['mass_mjup'], '.2f')} Mjup")
    if p.get("k_amp") is not None:
        bits.append(f"K={_f(p['k_amp'], '.2f')} mas/yr")
    return f"{p['pl_name']} ({', '.join(bits)})"


def _interpret_host(h: dict) -> dict:
    """Astronomer-facing interpretation of one host's PMa result."""
    pma = h["pma"]
    gaia = h["gaia"]
    metrics = pma["metrics"]
    # the metric with the largest 2D significance drives the flag / screening
    driver = pma["flag_metric"]
    amp_max = metrics[driver]["pm_amplitude"]

    k_planets = [p for p in h["planets"] if p.get("k_amp") is not None]
    if k_planets:
        p_k = max(k_planets, key=lambda p: p["k_amp"])
        k_max = p_k["k_amp"]
        two_k = 2.0 * k_max
        ratio = amp_max / two_k if two_k > 0 else float("inf")
    else:
        p_k, k_max, two_k, ratio = None, 0.0, 0.0, float("inf")

    if pma["flagged"]:
        fm = pma["flag_metric"]
        status = (
            f"ACCELERATION CANDIDATE: max 2D significance {pma['chi2_max']:.2f} sigma ({fm}; "
            f"z_RA = {metrics[fm]['z_ra']:+.1f}, z_Dec = {metrics[fm]['z_dec']:+.1f}); "
            f"component |z| max = {pma['z_abs_max']:.1f} sigma."
        )
    else:
        status = f"Not flagged: max 2D significance {pma['chi2_max']:.2f} sigma (threshold 4.0 sigma)."

    if p_k is None:
        comparison = "No companion reflex estimate available."
        assessment = "no companion context"
    elif ratio > 3.0:
        if pma["flagged"]:
            comparison = (
                f"The proper-motion difference driving the flag ({amp_max:.2f} mas/yr, metric {driver}) is "
                f"~{ratio:.0f}x the 2K = {two_k:.2f} mas/yr reflex scale of {p_k['pl_name']} (K = {k_max:.2f} mas/yr), "
                f"so the known planet alone cannot explain it: a stellar companion and/or catalogue systematics "
                f"likely dominate."
            )
            assessment = "exceeds known-planet reflex scale"
        else:
            comparison = (
                f"The point-estimate proper-motion difference ({amp_max:.2f} mas/yr, metric {driver}) is ~{ratio:.0f}x "
                f"the 2K = {two_k:.2f} mas/yr scale of {p_k['pl_name']}, but it is not statistically significant "
                f"(max {pma['chi2_max']:.2f} sigma), so it reflects measurement noise (large Hipparcos errors) rather "
                f"than evidence for another companion."
            )
            assessment = "not significant (noise-dominated)"
    elif ratio >= 0.1:
        comparison = (
            f"The proper-motion difference driving the result ({amp_max:.2f} mas/yr, metric {driver}) is within a "
            f"factor of {max(ratio, 1.0 / ratio):.1f} of the 2K = {two_k:.2f} mas/yr reflex scale expected from "
            f"{p_k['pl_name']} (K = {k_max:.2f} mas/yr, P = {_f(p_k.get('pl_orbper'), '.4g')} d), i.e. consistent "
            f"in order of magnitude with the known companion."
        )
        assessment = "consistent with known companion scale"
    else:
        comparison = (
            f"The proper-motion difference driving the result ({amp_max:.2f} mas/yr, metric {driver}) is well below "
            f"(factor > 10) the 2K = {two_k:.2f} mas/yr reflex scale of {p_k['pl_name']}; the companion's wobble is "
            f"largely averaged out over the catalogue windows or the star is not accelerating at that level."
        )
        assessment = "below known-planet reflex scale"

    caveats: list[str] = []
    ruwe = gaia.get("ruwe")
    if ruwe is not None and ruwe > 1.4:
        caveats.append(
            f"Gaia RUWE = {ruwe:.2f} > 1.4: the five-parameter single-star solution is a poor fit, so the formal "
            f"Gaia errors are likely underestimated and the significance should be treated with caution."
        )
    if h.get("gaia_link", {}).get("via") == "cone_fallback":
        caveats.append("Gaia link is a cone-search fallback (no hipparcos2_best_neighbour row).")

    note = SPECIAL_NOTES.get(h["host"], "")
    known = "; ".join(_planet_brief(p) for p in h["planets"])
    text = " ".join(x for x in [status, f"Known companions: {known}.", comparison, note, " ".join(caveats)] if x)
    return {
        "host": h["host"],
        "flagged": bool(pma["flagged"]),
        "strong": bool(pma["strong"]),
        "chi2_max": pma["chi2_max"],
        "flag_metric": pma["flag_metric"],
        "driver_metric": driver,
        "ruwe": ruwe,
        "via": h.get("gaia_link", {}).get("via"),
        "known_planets": known,
        "k_max_masyr": k_max,
        "k_max_planet": p_k["pl_name"] if p_k else None,
        "two_k_masyr": two_k,
        "observed_pm_diff_masyr": amp_max,
        "ratio_to_2k": ratio if math.isfinite(ratio) else None,
        "assessment": assessment + (" (RUWE > 1.4 caution)" if (ruwe is not None and ruwe > 1.4) else ""),
        "caveats": caveats,
        "note": note,
        "text": text,
    }


# --------------------------------------------------------------------------- main run
def run(run_id: str | None = None, offline: bool = False, console: bool = True) -> Path:
    run_id = run_id or new_run_id()
    run_dir = new_run_dir(PROJECT, run_id)
    log = RunLogger(PROJECT, TITLE, run_dir, console=console)
    store = EvidenceStore(PROJECT, run_dir, logger=log)
    client = HttpClient(project=PROJECT, offline=offline)

    log.begin(
        "Do known exoplanet hosts show significant proper-motion anomalies between the Hipparcos-2 epoch (J1991.25) "
        "and Gaia DR3 (J2016.0), and are the flagged accelerations consistent with the known planets?",
        description=(
            "We pair Hipparcos-2 astrometry (van Leeuwen 2007, VizieR I/311/hip2) with Gaia DR3 via "
            "gaiadr3.hipparcos2_best_neighbour for a curated sample of 15 bright, well-known exoplanet hosts spanning "
            "hot Jupiters, warm/cool giants, eccentric giants, directly imaged companions and evolved stars. For each "
            "star we measure the 24.75-yr long-baseline proper motion mu_HG from the two positions, compare it with "
            "the Hipparcos and Gaia proper motions with full uncertainty propagation, compute 1D and 2D anomaly "
            "significances, flag acceleration candidates, and interpret them alongside the known planets. This is a "
            "simplified, transparent version of the Hipparcos-Gaia Catalog of Accelerations (HGCA; Brandt 2021) "
            "methodology: a screening and interpretation exercise, not a search for new planets."
        ),
        targets={"n_hosts": len(SAMPLE_HOSTS), "hosts": SAMPLE_HOSTS,
                 "epochs": {"Hipparcos-2": pl.EPOCH_HIP, "Gaia DR3": pl.EPOCH_GAIA, "baseline_yr": pl.DELTA_T_YR}},
        data_sources=[
            "NASA Exoplanet Archive TAP (pscomppars)",
            "VizieR I/311/hip2 (Hipparcos-2, van Leeuwen 2007) via the Harvard mirror ASU TSV service",
            "Gaia DR3 TAP: gaiadr3.hipparcos2_best_neighbour and gaiadr3.gaia_source",
        ],
        astronomer_context=(
            "Hipparcos and Gaia measured positions and proper motions 24.75 years apart. If a star is orbited by a "
            "massive companion, its reflex motion makes the instantaneous proper motion change between the two "
            "epochs, so the long-baseline proper motion mu_HG (from the position difference divided by 24.75 yr) "
            "differs from the catalogue proper motions. Massive long-period planets, brown dwarfs and stellar "
            "companions produce detectable anomalies; hot Jupiters mostly produce small, rapidly oscillating "
            "wobbles that are largely averaged out over the multi-year catalogue windows (though the most massive "
            "hot Jupiters, e.g. tau Boo b, can still produce large anomalies). A significant anomaly is therefore a "
            "sign of acceleration, not proof of a planet: it can also come from a stellar companion, or from "
            "poor astrometry for very bright, variable or crowded stars."
        ),
        explanation_keys=["proper_motion_anomaly", "gaia_hipparcos_link", "gaia_astrometry", "ruwe", "crossmatch_radius"],
    )

    try:
        # ================================================================== 1. NEA host sample
        nea_rows, nea_resp = cm.exoplanet_archive_tap(
            client, NEA_ADQL, timeout=120, cache_key="nea_pscomppars_rv_imaging_hosts_v2"
        )
        by_host: dict[str, list[dict]] = {}
        for r in nea_rows:
            by_host.setdefault(r["hostname"], []).append(r)
        missing = [h for h in SAMPLE_HOSTS if h not in by_host]
        if missing:
            raise RuntimeError(f"Hosts missing from the NASA Exoplanet Archive response: {missing}")

        hosts: list[dict] = []
        sample_table: list[dict] = []
        for host in SAMPLE_HOSTS:
            rows_h = sorted(by_host[host], key=lambda r: (r.get("pl_orbper") is None, r.get("pl_orbper") or 0.0))
            r0 = rows_h[0]
            planets = []
            for p in rows_h:
                planets.append({
                    "pl_name": p.get("pl_name"),
                    "pl_orbper": p.get("pl_orbper"),
                    "pl_orbeccen": p.get("pl_orbeccen"),
                    "pl_rade": p.get("pl_rade"),
                    "pl_bmasse": p.get("pl_bmasse"),
                    "pl_orbsmax": p.get("pl_orbsmax"),
                    "discoverymethod": p.get("discoverymethod"),
                    "class": pl.classify_planet(p.get("pl_orbper"), p.get("discoverymethod")),
                })
            h = {
                "host": host,
                "ra": float(r0["ra"]), "dec": float(r0["dec"]),
                "vmag": r0.get("sy_vmag"), "sy_pnum": r0.get("sy_pnum"),
                "discoverymethod": r0.get("discoverymethod"), "st_mass": r0.get("st_mass"),
                "planets": planets,
                "hip": None, "hip_n_rows": 0, "hip_error": None,
                "gaia_link": None, "gaia": None, "gaia_error": None, "pma": None, "interpretation": None,
            }
            hosts.append(h)
            sample_table.append({
                "host": host, "V (mag)": _f(r0.get("sy_vmag"), ".2f"), "NEA method": r0.get("discoverymethod"),
                "NEA sy_pnum": r0.get("sy_pnum"), "rows returned": len(rows_h),
                "planets in pscomppars": "; ".join(
                    f"{p['pl_name']} ({_short_class(p)}, P={_f(p['pl_orbper'], '.4g')} d, "
                    f"{_f(pl.earth_masses_to_jupiter(p['pl_bmasse']), '.2f')} Mjup)"
                    for p in planets
                ),
            })

        ev_nea = store.add(
            f"NASA Exoplanet Archive pscomppars returns {len(nea_rows)} confirmed-planet rows for {len(by_host)} distinct "
            f"hosts with sy_vmag < 9.5 and discoverymethod in (Radial Velocity, Imaging); all {len(SAMPLE_HOSTS)} "
            f"pre-selected hosts are present, with V from {_f(min(h['vmag'] for h in hosts), '.2f')} to "
            f"{_f(max(h['vmag'] for h in hosts), '.2f')} mag.",
            "exoplanet_archive", response=nea_resp,
            query={"table": "pscomppars", "ADQL": NEA_ADQL},
            excerpt=json.dumps(to_jsonable({h: [p["pl_name"] for p in by_host[h]] for h in SAMPLE_HOSTS})),
            interpretation=(
                "This query defines the host sample and the known-planet context for the interpretation. pscomppars "
                "holds one literature-composite row per confirmed planet, giving host coordinates (used to query "
                "Hipparcos-2), V magnitudes, planet names, orbital periods, eccentricities, minimum masses "
                "(pl_bmasse, Earth masses), semi-major axes and host stellar masses. The latter quantities let us "
                "estimate the reflex acceleration and velocity each known companion should induce."
            ),
            caveats=(
                "pscomppars is a continuously updated literature composite; values change over time and the retrieval "
                "timestamp is recorded. pl_bmasse is a minimum mass (m sin i) for RV planets and a model-dependent "
                "mass for imaging companions. pscomppars may return fewer rows than sy_pnum (e.g. 55 Cnc has sy_pnum = 7 "
                "but only 5 composite rows). The literal brightest-first ordering of the query is dominated by evolved "
                "stars, so we select a pre-specified, curated subset of 15 hosts from the returned rows to span "
                "companion types (hot Jupiters, cool/long-period giants, directly imaged companions, evolved stars)."
            ),
            tags=["exoplanet", "sample", "NASA Exoplanet Archive"],
            links=["https://exoplanetarchive.ipac.caltech.edu/"],
        )

        log.step(
            "select_host_sample",
            "Select the exoplanet host sample and known-planet context from the NASA Exoplanet Archive",
            why=(
                "Before measuring accelerations we establish which stars to analyse and what is already known about "
                "their planetary systems. The archive supplies (a) accurate sky coordinates for the Hipparcos-2 cone "
                "searches, (b) the names, periods, masses and separations of the known planets needed to judge whether "
                "a detected acceleration is consistent with them, and (c) a reproducible, citable sample definition."
            ),
            how=(
                "One TAP/ADQL query to pscomppars for all confirmed planets with sy_vmag < 9.5 discovered by Radial "
                "Velocity or Imaging, ordered by V magnitude. From the returned rows we take the 15 pre-specified "
                "hosts (SAMPLE_HOSTS in run.py) and sort their planets by orbital period."
            ),
            inputs={"ADQL": NEA_ADQL, "selected_hosts": SAMPLE_HOSTS},
            result={
                "n_rows_returned": len(nea_rows),
                "n_distinct_hosts_in_response": len(by_host),
                "n_hosts_selected": len(hosts),
                "sample": sample_table,
            },
            interpretation=(
                "The sample spans hot Jupiters (51 Peg, tau Boo, HD 209458, HD 189733), multi-planet systems with "
                "long-period giants (ups And, 55 Cnc, HD 39091/pi Men), cool giants (gam Cep, iot Dra), the eccentric "
                "warm Jupiter HD 80606 b, directly imaged companions (bet Pic, HR 8799, HD 206893), the nearby "
                "debris-disk star eps Eri and the bright evolved hosts HD 62509 (Pollux). This range is deliberate: "
                "hot Jupiters should mostly produce small or rapidly averaged anomalies, whereas massive long-period "
                "companions should produce sustained accelerations."
            ),
            caveats=[
                "The sample is curated from the query result, not the literal first 15 rows by V magnitude (which are dominated by evolved stars); four hosts have V > 7 (HD 209458, HD 189733, HD 206893, HD 80606) because they are key hot-Jupiter / eccentric / imaging systems.",
                "Archive masses are m sin i for RV planets (lower limits) and model-dependent for imaging companions; eccentricities and semi-major axes are literature composites.",
                "Some hosts are known binaries or have debris disks/activity (e.g. gam Cep, bet Pic, HR 8799, eps Eri), so a companion-driven anomaly need not be planetary.",
                "All 15 hosts are in Hipparcos-2, but membership in Gaia DR3 is checked below and cannot be assumed for very bright stars.",
            ],
            evidence=[ev_nea],
            explanation_keys=["proper_motion_anomaly", "caveats_general"],
            links=["https://exoplanetarchive.ipac.caltech.edu/"],
        )

        # ================================================================== 2. Hipparcos-2 cone searches
        ev_hip = []
        hip_table: list[dict] = []
        for h in hosts:
            host = h["host"]
            params = {
                "-source": "I/311/hip2",
                "-c": f"{h['ra']:.6f} {h['dec']:+.6f}",
                "-c.rs": f"{HIP_CONE_RADIUS_ARCSEC:g}",
                "-out": HIP_COLUMNS,
                "-out.max": "10",
            }
            key = "vizier_hip2_" + slugify(host.lower())
            try:
                _raw_rows, resp = cm.vizier_asu(client, params, timeout=60, cache_key=key)
            except Exception as exc:  # noqa: BLE001 - one flaky host must not kill the run
                h["hip_error"] = f"{type(exc).__name__}: {exc}"
                log.debug(f"Hipparcos-2 query failed for {host}: {h['hip_error']}")
                hip_table.append({"host": host, "HIP": "query failed", "status": h["hip_error"][:80]})
                continue

            parsed = pl.parse_vizier_tsv(resp.text)
            match = pl.select_hip_match(parsed, h["ra"], h["dec"])
            data_lines = [ln.strip() for ln in resp.text.splitlines()
                          if ln.strip() and not ln.lstrip().startswith("#")][3:]
            excerpt = " | ".join(data_lines)[:700] if data_lines else resp.text[:500]

            if match is None:
                h["hip_n_rows"] = len(parsed)
                ev = store.add(
                    f"Hipparcos-2 (VizieR I/311/hip2) cone search of radius {HIP_CONE_RADIUS_ARCSEC:g} arcsec around "
                    f"{host} (RA {h['ra']:.5f}, Dec {h['dec']:+.5f} deg) returns no valid astrometric source.",
                    "hip2_catalog", response=resp, query=params, excerpt=excerpt,
                    interpretation=(
                        "An empty cone search records that this bright exoplanet host has no counterpart in the "
                        "Hipparcos-2 catalogue, so no 24.75-yr Hipparcos-Gaia baseline can be formed and the host is "
                        "excluded from the PMa analysis."
                    ),
                    caveats="The absence is within the 60 arcsec cone only; Hipparcos-2 is complete only to its survey limiting magnitude and bright-star handling.",
                    tags=["Hipparcos-2", "VizieR", "no-match", host],
                )
                ev_hip.append(ev)
                hip_table.append({"host": host, "HIP": "no match", "status": "empty cone"})
                continue

            row = match["row"]
            h["hip"] = row
            h["hip_n_rows"] = len(parsed)
            h["sep_raw_arcsec"] = match["sep_raw_arcsec"]
            h["sep_propagated_arcsec"] = match["sep_propagated_arcsec"]
            ev = store.add(
                f"Hipparcos-2 (van Leeuwen 2007, VizieR I/311/hip2) cone search of radius {HIP_CONE_RADIUS_ARCSEC:g} "
                f"arcsec around {host} returns {len(parsed)} source(s); the nearest after propagating to J2016.0 is "
                f"HIP {row['hip']}: RA = {row['ra']:.7f} deg, Dec = {row['dec']:+.7f} deg (ICRS, J1991.25), "
                f"Plx = {_f(row['parallax'], '.2f')} +/- {_f(row['e_parallax'], '.2f')} mas, "
                f"pmRA* = {_f(row['pmra'], '.2f')} +/- {_f(row['e_pmra'], '.2f')} mas/yr, "
                f"pmDE = {_f(row['pmdec'], '.2f')} +/- {_f(row['e_pmdec'], '.2f')} mas/yr, Hp = {_f(row['hpmag'], '.3f')} mag; "
                f"separation from the NEA position {match['sep_raw_arcsec']:.2f} arcsec (raw) / "
                f"{match['sep_propagated_arcsec']:.2f} arcsec (after 24.75-yr propagation).",
                "hip2_catalog", response=resp, query=params, excerpt=excerpt,
                interpretation=(
                    "This is the first astrometric epoch of the analysis. The Hipparcos-2 position at J1991.25 and the "
                    "Gaia DR3 position at J2016.0 define the 24.75-yr position difference and hence mu_HG; the Hipparcos "
                    "proper motion is the 1991.25 instantaneous reference, and the formal position and proper-motion "
                    "errors (e_RArad, e_DErad, e_pmRA, e_pmDE) are propagated into every significance below. The small "
                    "propagated separation confirms the cone-search match is the same star as the NEA target."
                ),
                caveats=(
                    "Hipparcos-2 formal errors are known to underestimate the true astrometric uncertainty (Brandt 2021 "
                    "inflates them); no inflation is applied here. Values come from the single-star five-parameter "
                    "solution and can be biased for bright stars, binaries or variables. The 60 arcsec cone is generous "
                    "on purpose to accommodate 25 yr of proper motion and epoch differences between the NEA coordinates "
                    "and J1991.25; the nearest propagated match is selected and its separation reported. RA/Dec errors "
                    "are the catalogue's e_RArad/e_DErad in mas."
                ),
                tags=["Hipparcos-2", "astrometry", "VizieR", host],
            )
            ev_hip.append(ev)
            hip_table.append({
                "host": host, "HIP": row["hip"], "n rows": len(parsed),
                "sep raw (arcsec)": _r(match["sep_raw_arcsec"], 2),
                "sep propagated (arcsec)": _r(match["sep_propagated_arcsec"], 2),
                "Plx (mas)": _r(row["parallax"], 2),
                "pmRA* +/- (mas/yr)": f"{_f(row['pmra'], '.2f')} +/- {_f(row['e_pmra'], '.2f')}",
                "pmDE +/- (mas/yr)": f"{_f(row['pmdec'], '.2f')} +/- {_f(row['e_pmdec'], '.2f')}",
                "Hp (mag)": _r(row["hpmag"], 3),
            })

        matched_hip = [h for h in hosts if h.get("hip") is not None]
        failed_hip = [h["host"] for h in hosts if h.get("hip_error")]
        if len(matched_hip) < 8:
            raise RuntimeError(f"Only {len(matched_hip)} hosts matched in Hipparcos-2; at least 8 are required")
        if len(matched_hip) < len(hosts):
            log.note(
                "Hosts without a usable Hipparcos-2 match: "
                + ", ".join(h["host"] for h in hosts if h.get("hip") is None)
                + ". They are excluded from the PMa analysis."
            )

        log.step(
            "query_hipparcos",
            "Query Hipparcos-2 (VizieR I/311/hip2) for each host: J1991.25 positions, proper motions, parallaxes and errors",
            why=(
                "Hipparcos-2 supplies the 1991.25 epoch that anchors the 24.75-yr baseline. Its position is differenced "
                "with Gaia's J2016.0 position to measure mu_HG, its proper motion is the historical instantaneous "
                "reference for the anomaly, and its formal position and proper-motion errors determine how significant "
                "any difference is. The parallax also sets the physical scale (mas per AU) used to estimate the reflex "
                "motion expected from each known planet."
            ),
            how=(
                "For each host, a VizieR ASU TSV cone search (Harvard mirror, radius 60 arcsec) on I/311/hip2 around "
                "the NEA coordinates, requesting HIP, RArad, DErad, e_RArad, e_DErad, Plx, e_Plx, pmRA, e_pmRA, pmDE, "
                "e_pmDE, Hpmag, B-V. VizieR's units and dashed separator rows are skipped; among the returned stars the "
                "one closest to the target after propagating each candidate from J1991.25 to J2016.0 with its own "
                "proper motion is selected. One evidence item (raw TSV) is stored per host query."
            ),
            inputs={"source": "I/311/hip2 (Hipparcos-2, van Leeuwen 2007)", "cone_radius_arcsec": HIP_CONE_RADIUS_ARCSEC,
                    "columns": HIP_COLUMNS, "n_hosts": len(hosts)},
            result={
                "n_hosts_queried": len(hosts),
                "n_matched_in_hipparcos": len(matched_hip),
                "n_query_failures": len(failed_hip),
                "failed_hosts": failed_hip,
                "table": hip_table,
            },
            interpretation=(
                f"{len(matched_hip)} of {len(hosts)} hosts have a Hipparcos-2 counterpart, each within "
                f"{max(h['sep_propagated_arcsec'] for h in matched_hip if h['host'] != 'HD 62509'):.2f} arcsec of the "
                "NEA position after proper-motion propagation (HD 62509, Pollux, has a larger 9.6 arcsec offset because "
                "the NEA coordinates for this V = 1.1 star are less precise, but the HIP match is unambiguous). Hipparcos "
                "proper-motion errors range from ~0.1 mas/yr for bright, well-observed stars to ~6.7 mas/yr for the "
                "faint V = 9.1 host HD 80606, so sensitivity varies strongly across the sample."
            ),
            caveats=[
                "Hipparcos-2 formal errors are not inflated; Brandt (2021) applies an error inflation because the formal errors underestimate the true scatter.",
                "The cone radius of 60 arcsec is wide to accommodate high proper motion (up to ~1 arcsec/yr) and epoch differences; the nearest propagated match is selected and both raw and propagated separations are reported for every host.",
                "Hipparcos positions and proper motions can be biased for very bright stars (V < ~4) and for unresolved binaries; this affects several hosts here (e.g. gam Cep, bet Pic, ups And).",
                "HD 80606 has two Hipparcos sources within 60 arcsec; the nearest propagated match (HIP 45982) is used.",
            ],
            evidence=ev_hip,
            explanation_keys=["proper_motion_anomaly", "crossmatch_radius"],
        )

        # ================================================================== 3. Gaia best-neighbour link
        hip_nums = sorted({h["hip"]["hip"] for h in matched_hip})
        bn_adql = (
            "SELECT source_id, original_ext_source_id, angular_distance, number_of_neighbours, xm_flag "
            f"FROM gaiadr3.hipparcos2_best_neighbour WHERE original_ext_source_id IN ({','.join(map(str, hip_nums))})"
        )
        bn_rows, bn_resp = cm.gaia_tap(client, bn_adql, timeout=240, cache_key="gaia_dr3_hipparcos2_best_neighbour_v1")
        bn_by_hip = {int(r["original_ext_source_id"]): r for r in bn_rows}
        for h in matched_hip:
            hip_num = h["hip"]["hip"]
            if hip_num in bn_by_hip:
                b = bn_by_hip[hip_num]
                h["gaia_link"] = {
                    "source_id": int(b["source_id"]), "via": "hipparcos2_best_neighbour",
                    "angular_distance_arcsec": b.get("angular_distance"),
                    "number_of_neighbours": b.get("number_of_neighbours"), "xm_flag": b.get("xm_flag"),
                }
        linked_bn = [h for h in matched_hip if h.get("gaia_link")]
        unlinked = [h for h in matched_hip if not h.get("gaia_link")]
        ev_bn = store.add(
            f"Gaia DR3 gaiadr3.hipparcos2_best_neighbour returns {len(bn_rows)} rows for {len(hip_nums)} Hipparcos-2 "
            f"stars ({len(linked_bn)} of {len(hosts)} hosts linked canonically); no best-neighbour row exists for "
            f"{', '.join(h['host'] + ' (HIP ' + str(h['hip']['hip']) + ')' for h in unlinked) or 'none'}.",
            "gaia_archive", response=bn_resp,
            query={"table": "gaiadr3.hipparcos2_best_neighbour", "ADQL": bn_adql},
            excerpt=json.dumps(to_jsonable(bn_rows[:5])),
            interpretation=(
                "hipparcos2_best_neighbour is the canonical Gaia DR3 cross-match between Hipparcos-2 (HIP numbers, "
                "original_ext_source_id) and Gaia DR3 source_id. A row gives the Gaia source whose astrometry is paired "
                "with Hipparcos; angular_distance is the separation at the cross-match epoch, number_of_neighbours is "
                "the number of Gaia sources associated with that HIP star and xm_flag is the cross-match quality bitmask. "
                "All returned rows have number_of_neighbours = 1, i.e. no ambiguity in the canonical links."
            ),
            caveats=(
                "The best-neighbour table only contains stars that passed the Gaia cross-match quality cuts, so a missing "
                "row does not prove the star is absent from Gaia DR3. angular_distance is not the 24.75-yr position "
                "difference; it is computed at the Gaia reference epoch from the Hipparcos position propagated with the "
                "Hipparcos proper motion, so it does not by itself measure the anomaly. xm_flag values are not interpreted "
                "in detail here."
            ),
            tags=["Gaia DR3", "cross-match", "Hipparcos-2"],
        )

        log.step(
            "link_gaia_best_neighbour",
            "Link Hipparcos-2 stars to Gaia DR3 via gaiadr3.hipparcos2_best_neighbour",
            why=(
                "The two catalogues use different identifiers (HIP number vs Gaia source_id) and different epochs. The "
                "official Gaia DR3 best-neighbour table provides the canonical, quality-controlled link so that the "
                "Hipparcos and Gaia astrometry refer to the same physical star. Checking the link explicitly, and "
                "recording which hosts lack one, prevents silent mismatches."
            ),
            how=(
                "One Gaia TAP/ADQL query on gaiadr3.hipparcos2_best_neighbour selecting source_id, "
                "original_ext_source_id, angular_distance, number_of_neighbours and xm_flag for the 15 HIP numbers "
                "IN (...). The query is kept small by using the indexed original_ext_source_id column."
            ),
            inputs={"table": "gaiadr3.hipparcos2_best_neighbour", "ADQL": bn_adql, "hip_numbers": hip_nums},
            result={
                "n_hip_queried": len(hip_nums),
                "n_best_neighbour_rows": len(bn_rows),
                "linked_canonically": [
                    {"host": h["host"], "HIP": h["hip"]["hip"], "gaia_source_id": h["gaia_link"]["source_id"],
                     "angular_distance_arcsec": _r(h["gaia_link"]["angular_distance_arcsec"], 4),
                     "number_of_neighbours": h["gaia_link"]["number_of_neighbours"], "xm_flag": h["gaia_link"]["xm_flag"]}
                    for h in linked_bn
                ],
                "missing_from_best_neighbour": [
                    {"host": h["host"], "HIP": h["hip"]["hip"], "Hp": _r(h["hip"]["hpmag"], 2)} for h in unlinked
                ],
            },
            interpretation=(
                f"{len(linked_bn)} of {len(hip_nums)} Hipparcos-2 stars have a canonical Gaia DR3 best-neighbour link, "
                f"with cross-match separations of {min(h['gaia_link']['angular_distance_arcsec'] for h in linked_bn):.4f} "
                f"to {max(h['gaia_link']['angular_distance_arcsec'] for h in linked_bn):.3f} arcsec. Four hosts "
                f"({', '.join(h['host'] for h in unlinked)}) have no best-neighbour row; they include the very bright "
                "giant HD 62509 (V = 1.13, likely too bright for a DR3 five-parameter solution) and three stars with "
                "strong acceleration signatures or high RUWE (gam Cep, HR 8799, eps Eri). A cone-search fallback is "
                "attempted for them next."
            ),
            caveats=[
                "The best-neighbour table has quality cuts: a missing row can mean the star is absent from Gaia DR3, lacks a five-parameter solution, or failed the cross-match criteria.",
                "angular_distance is the catalogue cross-match separation, not the 24.75-yr position offset used in the PMa; it is reported for transparency only.",
                "Gaia DR3 astrometry of very bright stars (G < ~3-4) is notoriously difficult; missing or poor solutions for such hosts are expected.",
            ],
            evidence=[ev_bn],
            explanation_keys=["gaia_hipparcos_link", "crossmatch_radius"],
        )

        # ================================================================== 4. Gaia cone-search fallback
        ev_fallback = []
        fallback_table: list[dict] = []
        for h in unlinked:
            host = h["host"]
            hiprow = h["hip"]
            ra_p, dec_p = pl.propagate_position(
                hiprow["ra"], hiprow["dec"], hiprow["pmra"], hiprow["pmdec"], pl.DELTA_T_YR
            )
            rad_deg = GAIA_FALLBACK_RADIUS_ARCSEC / 3600.0
            adql = (
                f"SELECT {GAIA_COLUMNS} FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
                f"CIRCLE('ICRS', {ra_p:.6f}, {dec_p:.6f}, {rad_deg:.6f}))"
            )
            key = "gaia_cone_" + slugify(host.lower())
            try:
                rows, resp = cm.gaia_tap(client, adql, timeout=240, cache_key=key)
            except Exception as exc:  # noqa: BLE001
                h["gaia_error"] = f"{type(exc).__name__}: {exc}"
                fallback_table.append({"host": host, "HIP": hiprow["hip"], "cone rows": "query failed", "accepted": "no"})
                continue

            candidates = []
            for r in rows:
                if r.get("pmra") is None or r.get("pmdec") is None or r.get("parallax") is None:
                    continue
                sep = pl.angular_separation_arcsec(ra_p, dec_p, r["ra"], r["dec"])
                candidates.append((float(sep), r))
            candidates.sort(key=lambda t: t[0])
            n5 = len(candidates)
            nearest_sep = candidates[0][0] if candidates else None
            accepted = bool(candidates and nearest_sep <= GAIA_FALLBACK_ACCEPT_ARCSEC)

            if accepted:
                sep, r = candidates[0]
                h["gaia_link"] = {
                    "source_id": int(r["source_id"]), "via": "cone_fallback",
                    "angular_distance_arcsec": sep, "number_of_neighbours": None, "xm_flag": None,
                }
                claim = (
                    f"No hipparcos2_best_neighbour row for {host} (HIP {hiprow['hip']}); a Gaia DR3 gaia_source cone "
                    f"search (radius {GAIA_FALLBACK_RADIUS_ARCSEC:g} arcsec) at the Hipparcos position propagated to "
                    f"J2016.0 (RA {ra_p:.5f}, Dec {dec_p:+.5f} deg) returns {len(rows)} source(s), {n5} with a "
                    f"five-parameter solution. The nearest is Gaia DR3 {int(r['source_id'])} at {sep:.3f} arcsec "
                    f"(G = {_f(r.get('phot_g_mean_mag'), '.2f')}, RUWE = {_f(r.get('ruwe'), '.2f')}); accepted as a "
                    f"fallback link (acceptance radius {GAIA_FALLBACK_ACCEPT_ARCSEC:g} arcsec)."
                )
                interpretation = (
                    "The star is missing from the official best-neighbour table, so the link is established by a "
                    "positional cone search at the Hipparcos position propagated to the Gaia epoch. A unique "
                    "five-parameter Gaia source within 2 arcsec of the propagated position identifies the counterpart; "
                    "the Hipparcos-Gaia proper-motion difference of the linked source is itself part of the anomaly "
                    "signal, so proper-motion agreement is reported but not required for acceptance. The match "
                    "separation, magnitude and RUWE are recorded so the reader can judge the identification."
                )
                caveats = (
                    "Fallback links are not quality-controlled by the Gaia cross-match team. The acceptance radius is "
                    "2 arcsec at the propagated position; chance alignments are unlikely for these bright stars but "
                    "cannot be excluded from position alone. For gam Cep the 1.04 arcsec offset is consistent with its "
                    "large proper-motion anomaly (an accelerating star is displaced from a constant-pm extrapolation)."
                )
                excerpt = json.dumps(to_jsonable(r))
            else:
                nearest = candidates[0][1] if candidates else (rows[0] if rows else {})
                if candidates:
                    claim = (
                        f"No hipparcos2_best_neighbour row for {host} (HIP {hiprow['hip']}); a Gaia DR3 gaia_source cone "
                        f"search (radius {GAIA_FALLBACK_RADIUS_ARCSEC:g} arcsec) at the propagated Hipparcos position "
                        f"(RA {ra_p:.5f}, Dec {dec_p:+.5f} deg) returns {len(rows)} source(s), {n5} with a five-parameter "
                        f"solution, but the nearest is {nearest_sep:.2f} arcsec away (G = "
                        f"{_f(nearest.get('phot_g_mean_mag'), '.2f')}), outside the {GAIA_FALLBACK_ACCEPT_ARCSEC:g} arcsec "
                        f"acceptance radius; no Gaia link is adopted."
                    )
                else:
                    claim = (
                        f"No hipparcos2_best_neighbour row for {host} (HIP {hiprow['hip']}); a Gaia DR3 gaia_source cone "
                        f"search (radius {GAIA_FALLBACK_RADIUS_ARCSEC:g} arcsec) at the propagated Hipparcos position "
                        f"(RA {ra_p:.5f}, Dec {dec_p:+.5f} deg) returns {len(rows)} source(s), none with a five-parameter "
                        f"astrometric solution; no Gaia link is adopted."
                    )
                interpretation = (
                    "The host has no canonical best-neighbour link and no acceptable five-parameter Gaia DR3 source "
                    "within 2 arcsec of the propagated Hipparcos position. The star is therefore excluded from the "
                    "Hipparcos-Gaia proper-motion anomaly analysis; this is expected for very bright stars (G < ~3) "
                    "for which Gaia DR3 does not publish a five-parameter solution."
                )
                caveats = (
                    "A null result within a 5 arcsec cone does not rule out a Gaia source with a larger position offset "
                    "(e.g. very high proper motion) or a six-parameter/astrometric-poor solution; the Gaia archive was "
                    "not searched by name."
                )
                excerpt = json.dumps(to_jsonable(rows[:2]))

            ev = store.add(
                claim, "gaia_archive", response=resp,
                query={"table": "gaiadr3.gaia_source", "ADQL": adql, "purpose": "cone-search fallback for missing best-neighbour"},
                excerpt=excerpt, interpretation=interpretation, caveats=caveats,
                tags=["Gaia DR3", "astrometry", "fallback cone search", host],
            )
            ev_fallback.append(ev)
            fallback_table.append({
                "host": host, "HIP": hiprow["hip"], "propagated RA, Dec": f"{ra_p:.5f}, {dec_p:+.5f}",
                "cone rows": len(rows), "5-param candidates": n5,
                "nearest sep (arcsec)": _r(nearest_sep, 3) if nearest_sep is not None else "none",
                "accepted": "YES -> " + str(h["gaia_link"]["source_id"]) if accepted else "no",
            })

        linked_fallback = [h for h in unlinked if h.get("gaia_link")]
        log.step(
            "fallback_gaia_cone_search",
            "Cone-search Gaia DR3 at the propagated Hipparcos position for hosts missing from the best-neighbour table",
            why=(
                "Four hosts have no canonical best-neighbour row, yet a Hipparcos-Gaia comparison is still possible if "
                "Gaia DR3 contains a five-parameter astrometric solution for the star. Propagating the Hipparcos "
                "position to J2016.0 with the Hipparcos proper motion and searching a small 5 arcsec cone tests for a "
                "unique counterpart without relying on name resolution. Accepting only sources within 2 arcsec keeps "
                "the link conservative; hosts with no acceptable source are honestly recorded as unmatched."
            ),
            how=(
                "For each unlinked host, propagate the Hipparcos-2 position from J1991.25 to J2016.0 using its Hipparcos "
                "proper motion, then run a Gaia TAP ADQL CONTAINS(POINT(...), CIRCLE(...)) query of radius 5 arcsec on "
                "gaiadr3.gaia_source. Keep sources with non-null pmra, pmdec and parallax; take the nearest and accept "
                "it if its separation is <= 2 arcsec."
            ),
            inputs={"hosts": [h["host"] for h in unlinked], "cone_radius_arcsec": GAIA_FALLBACK_RADIUS_ARCSEC,
                    "accept_radius_arcsec": GAIA_FALLBACK_ACCEPT_ARCSEC, "epoch_propagated_to": pl.EPOCH_GAIA},
            result={"fallback_queries": fallback_table,
                    "accepted_fallback_links": [h["host"] for h in linked_fallback],
                    "still_unmatched": [h["host"] for h in unlinked if not h.get("gaia_link")]},
            interpretation=(
                f"Cone-search fallbacks recover Gaia DR3 five-parameter astrometry for {len(linked_fallback)} of "
                f"{len(unlinked)} hosts ({', '.join(h['host'] for h in linked_fallback) or 'none'}). "
                + (f"{', '.join(h['host'] for h in unlinked if not h.get('gaia_link'))} remains unmatched: "
                   f"{'; '.join(h['host'] + ' ' + (h.get('gaia_error') or 'has no five-parameter Gaia DR3 source within 2 arcsec of the propagated position') for h in unlinked if not h.get('gaia_link'))}. "
                   if any(not h.get("gaia_link") for h in unlinked) else "")
                + "The fallback hosts include high-RUWE / bright stars whose Gaia solutions should be treated with care."
            ),
            caveats=[
                "Fallback links are positional and are not vetted by the Gaia cross-match team; the separation, magnitude and RUWE of each accepted source are recorded in the evidence.",
                "The proper-motion difference is not used to accept or reject a fallback link because it is part of the signal being measured; a chance alignment would still be expected to show inconsistent proper motion.",
                "For very bright stars Gaia DR3 may simply lack a five-parameter solution; no link is forced.",
            ],
            evidence=ev_fallback,
            explanation_keys=["gaia_hipparcos_link", "crossmatch_radius", "gaia_astrometry"],
        )

        # ================================================================== 5. Gaia DR3 astrometry
        linked = [h for h in matched_hip if h.get("gaia_link")]
        sids = sorted({h["gaia_link"]["source_id"] for h in linked})
        src_adql = f"SELECT {GAIA_COLUMNS} FROM gaiadr3.gaia_source WHERE source_id IN ({','.join(map(str, sids))})"
        src_rows, src_resp = cm.gaia_tap(client, src_adql, timeout=240, cache_key="gaia_dr3_gaia_source_astrometry_v1")
        src_by_id = {int(r["source_id"]): r for r in src_rows}
        ev_src = store.add(
            f"Gaia DR3 gaiadr3.gaia_source returns five-parameter astrometry, photometry and quality indicators for "
            f"{len(src_rows)} of {len(sids)} linked sources (epoch J2016.0): positions, parallaxes, proper motions "
            f"and their errors, RUWE, G magnitude and radial velocities where available.",
            "gaia_archive", response=src_resp,
            query={"table": "gaiadr3.gaia_source", "ADQL": src_adql},
            excerpt=json.dumps(to_jsonable(src_rows[:2])),
            interpretation=(
                "These rows provide the second astrometric epoch: the Gaia DR3 position at J2016.0 (differenced with "
                "Hipparcos to give mu_HG) and Gaia's instantaneous proper motion and formal errors (the modern "
                "reference for the anomaly). RUWE indicates whether the five-parameter single-star model fits the "
                "Gaia observations well (RUWE ~ 1) or poorly (RUWE > 1.4, often an unresolved companion, crowding or "
                "bright-star systematics)."
            ),
            caveats=(
                "Gaia DR3 covers 34 months of data around J2016.0; the published proper motion is an average over that "
                "window, not a true instantaneous value, and position and proper motion are correlated. Formal errors "
                "are not inflated for high-RUWE sources here. Some linked sources have no radial velocity and some "
                "may lack a five-parameter solution (pmra/pmdec/parallax null); those are excluded from the PMa."
            ),
            tags=["Gaia DR3", "astrometry", "RUWE"],
        )

        for h in linked:
            sid = h["gaia_link"]["source_id"]
            raw = src_by_id.get(sid)
            if raw is None or raw.get("pmra") is None or raw.get("pmdec") is None or raw.get("parallax") is None:
                h["gaia_error"] = "no five-parameter Gaia DR3 solution in gaia_source response"
                continue
            h["gaia"] = pl.normalise_gaia_row(raw)

        measured = [h for h in hosts if h.get("hip") is not None and h.get("gaia") is not None]
        gaia_table = []
        for h in linked:
            g = h.get("gaia")
            gaia_table.append({
                "host": h["host"], "HIP": h["hip"]["hip"], "Gaia source_id": h["gaia_link"]["source_id"],
                "link": h["gaia_link"]["via"],
                "sep (arcsec)": _r(h["gaia_link"]["angular_distance_arcsec"], 3),
                "G (mag)": _r(g["gmag"], 2) if g else "n/a",
                "Plx (mas)": _r(g["parallax"], 2) if g else "n/a",
                "pmRA* +/- (mas/yr)": f"{_f(g['pmra'], '.2f')} +/- {_f(g['e_pmra'], '.2f')}" if g else "n/a",
                "pmDE +/- (mas/yr)": f"{_f(g['pmdec'], '.2f')} +/- {_f(g['e_pmdec'], '.2f')}" if g else "n/a",
                "RUWE": _r(g["ruwe"], 2) if g else "n/a",
            })

        high_ruwe = [h for h in measured if h["gaia"].get("ruwe") is not None and h["gaia"]["ruwe"] > 1.4]
        log.step(
            "query_gaia_astrometry",
            "Retrieve Gaia DR3 five-parameter astrometry and quality indicators for all linked sources",
            why=(
                "Gaia's J2016.0 position is the endpoint of the 24.75-yr baseline, and Gaia's proper motion with its "
                "sub-mas/yr errors is the most precise instantaneous motion available. The Gaia position and "
                "proper-motion errors are propagated into mu_HG and into every anomaly significance, while RUWE and G "
                "magnitude tell us whether the astrometric solution is trustworthy for each star."
            ),
            how=(
                "One Gaia TAP/ADQL query on gaiadr3.gaia_source selecting source_id, ra, dec, ra_error, dec_error, "
                "parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, phot_g_mean_mag and "
                "radial_velocity for all linked source_ids IN (...)."
            ),
            inputs={"table": "gaiadr3.gaia_source", "ADQL": src_adql, "source_ids": sids},
            result={
                "n_sources_requested": len(sids),
                "n_rows_returned": len(src_rows),
                "n_hosts_with_gaia_astrometry": len(measured),
                "high_ruwe_hosts": [{"host": h["host"], "RUWE": _r(h["gaia"]["ruwe"], 2)} for h in high_ruwe],
                "table": gaia_table,
            },
            interpretation=(
                f"Gaia DR3 astrometry is available for {len(measured)} of {len(hosts)} hosts. Gaia's proper-motion "
                f"errors (typically 0.01-0.3 mas/yr) are one to two orders of magnitude smaller than Hipparcos's, so "
                f"comparisons involving mu_HG and Gaia are dominated by the Hipparcos position errors (divided by "
                f"24.75 yr) and by Gaia systematics. {len(high_ruwe)} measured hosts have RUWE > 1.4 "
                f"({', '.join(h['host'] + ' ' + _f(h['gaia']['ruwe'], '.2f') for h in high_ruwe)}): their five-parameter "
                "single-star solutions fit poorly, so formal Gaia errors are likely underestimated and their "
                "significances must be read with caution."
            ),
            caveats=[
                "RUWE > 1.4 is a warning flag, not proof of a companion: bright-star saturation, crowding and variability can also inflate it. All high-RUWE hosts here are bright (G ~ 2.9-6.6).",
                "Gaia DR3 proper motions average over 34 months; for companions with periods of a few years the measured pm can differ from the instantaneous value.",
                "Position and proper-motion errors are used as published, without inflating them by RUWE or adding systematics floors; this makes significances for high-RUWE stars optimistic.",
            ],
            evidence=[ev_bn, ev_src],
            explanation_keys=["gaia_astrometry", "ruwe", "astrometric_excess_noise"],
        )

        # ================================================================== 6. compute PMa
        for h in measured:
            for p in h["planets"]:
                m_jup = pl.earth_masses_to_jupiter(p.get("pl_bmasse"))
                p["mass_mjup"] = m_jup
                p["k_amp"] = pl.astrometric_velocity_amplitude(
                    m_jup, p.get("pl_orbper"), p.get("pl_orbsmax"), h["hip"]["parallax"], h.get("st_mass"),
                    p.get("pl_orbeccen") or 0.0,
                )
                p["a_char"] = pl.companion_reflex_acceleration(
                    m_jup, p.get("pl_orbper"), p.get("pl_orbsmax"), h["hip"]["parallax"], h.get("st_mass")
                )
            h["pma"] = pl.compute_pma(h["hip"], h["gaia"])

        pma_table = []
        pma_rows = []
        for h in measured:
            p = h["pma"]
            g = h["gaia"]
            ma, mb, mc = p["metrics"]["gaia_minus_hip"], p["metrics"]["hg_minus_gaia"], p["metrics"]["hg_minus_hip"]
            pma_table.append({
                "host": h["host"], "HIP": h["hip"]["hip"], "Gaia source_id": g["source_id"], "RUWE": _r(g["ruwe"], 2),
                "mu_Hip RA*,Dec": f"{_f(p['mu_hip_ra'], '.2f')}, {_f(p['mu_hip_dec'], '.2f')}",
                "mu_Gaia RA*,Dec": f"{_f(p['mu_gaia_ra'], '.2f')}, {_f(p['mu_gaia_dec'], '.2f')}",
                "mu_HG RA*,Dec": f"{_f(p['mu_hg_ra'], '.2f')}, {_f(p['mu_hg_dec'], '.2f')}",
                "dmu(G-H) RA*,Dec": f"{ma['dmu_ra']:+.2f}, {ma['dmu_dec']:+.2f}",
                "z(G-H) RA*,Dec": f"{_f(ma['z_ra'], '+.1f')}, {_f(ma['z_dec'], '+.1f')}",
                "chi2 (a)": _r(ma["chi2_2d"], 1), "chi2 (b)": _r(mb["chi2_2d"], 1), "chi2 (c)": _r(mc["chi2_2d"], 1),
                "max chi2": _r(p["chi2_max"], 1), "flag": "YES" if p["flagged"] else "no",
            })
            pma_rows.append({
                "host": h["host"], "hip": h["hip"]["hip"], "gaia_source_id": g["source_id"],
                "link": h["gaia_link"]["via"], "ruwe": g["ruwe"], "gmag": g["gmag"],
                "delta_ra_star_mas": p["delta_ra_star_mas"], "delta_dec_mas": p["delta_dec_mas"],
                "mu_hip_ra": p["mu_hip_ra"], "mu_hip_dec": p["mu_hip_dec"],
                "e_mu_hip_ra": p["e_mu_hip_ra"], "e_mu_hip_dec": p["e_mu_hip_dec"],
                "mu_gaia_ra": p["mu_gaia_ra"], "mu_gaia_dec": p["mu_gaia_dec"],
                "e_mu_gaia_ra": p["e_mu_gaia_ra"], "e_mu_gaia_dec": p["e_mu_gaia_dec"],
                "mu_hg_ra": p["mu_hg_ra"], "mu_hg_dec": p["mu_hg_dec"],
                "e_mu_hg_ra": p["e_mu_hg_ra"], "e_mu_hg_dec": p["e_mu_hg_dec"],
                "dmu_a_ra": ma["dmu_ra"], "dmu_a_dec": ma["dmu_dec"],
                "z_a_ra": ma["z_ra"], "z_a_dec": ma["z_dec"], "chi2_a": ma["chi2_2d"],
                "dmu_b_ra": mb["dmu_ra"], "dmu_b_dec": mb["dmu_dec"],
                "z_b_ra": mb["z_ra"], "z_b_dec": mb["z_dec"], "chi2_b": mb["chi2_2d"],
                "dmu_c_ra": mc["dmu_ra"], "dmu_c_dec": mc["dmu_dec"],
                "z_c_ra": mc["z_ra"], "z_c_dec": mc["z_dec"], "chi2_c": mc["chi2_2d"],
                "chi2_max": p["chi2_max"], "z_abs_max": p["z_abs_max"], "flag_metric": p["flag_metric"],
                "flagged": p["flagged"], "strong": p["strong"],
            })

        flagged_hosts = [h for h in measured if h["pma"]["flagged"]]
        strong_hosts = [h for h in measured if h["pma"]["strong"]]
        no_gaia = [h for h in hosts if h.get("gaia") is None]

        log.step(
            "compute_proper_motion_anomaly",
            "Compute mu_HG, proper-motion anomaly significances and acceleration flags for every matched host",
            why=(
                "The position difference between J1991.25 and J2016.0 divided by 24.75 yr gives the long-baseline proper "
                "motion mu_HG, which averages over the whole baseline. Gaia's and Hipparcos's own proper motions are "
                "short-window (instantaneous) measurements. If the star is accelerating, these three proper motions "
                "disagree. Propagating the catalogue errors into each difference yields significances that tell us "
                "which stars are genuinely accelerating rather than just noisy."
            ),
            how=(
                "For each host: (1) rotate the Gaia-minus-Hipparcos position difference into tangent-plane offsets "
                "Delta alpha* = Delta alpha cos(dec_mean), Delta delta (mas); (2) mu_HG = Delta position / 24.75 yr, "
                "with sigma(mu_HG) = sqrt(sigma_pos,H^2 + sigma_pos,G^2)/24.75 using the Hipparcos e_RArad/e_DErad and "
                "Gaia ra_error/dec_error; (3) metric (a) dmu = mu_G - mu_H, sigma = sqrt(sigma_muG^2 + sigma_muH^2); "
                "metric (b) dmu = mu_HG - mu_G, sigma = sqrt(sigma_muHG^2 + sigma_muG^2); metric (c) dmu = mu_HG - mu_H, "
                "sigma = sqrt(sigma_muHG^2 + sigma_muH^2); (4) per-component z = dmu/sigma and 2D chi = sqrt(z_RA^2 + "
                "z_Dec^2); (5) position-space residuals Delta pos - mu_cat * 24.75 yr in mas; (6) flag a host when any "
                "2D chi >= 4.0 or any single component |z| >= 4.0 (strong tier: >= 5.0)."
            ),
            inputs={"epochs": {"Hipparcos": pl.EPOCH_HIP, "Gaia": pl.EPOCH_GAIA}, "baseline_yr": pl.DELTA_T_YR,
                    "thresholds": {"chi2_2d_flag": pl.CHI2_FLAG_THRESHOLD, "component_flag": pl.COMPONENT_FLAG_THRESHOLD,
                                   "chi2_2d_strong": pl.CHI2_STRONG_THRESHOLD},
                    "n_hosts_measured": len(measured)},
            result={
                "n_hosts_measured": len(measured),
                "n_flagged": len(flagged_hosts),
                "flagged_hosts": [h["host"] for h in flagged_hosts],
                "n_strong": len(strong_hosts),
                "strong_hosts": [h["host"] for h in strong_hosts],
                "table": pma_table,
                "hosts_without_gaia_astrometry": [
                    {"host": h["host"], "reason": h.get("gaia_error") or "no Gaia DR3 link"} for h in no_gaia
                ],
            },
            interpretation=(
                f"{len(measured)} hosts have both Hipparcos-2 and Gaia DR3 astrometry and enter the PMa analysis. "
                f"With a 4.0 sigma threshold (2D or single component), {len(flagged_hosts)} of {len(measured)} hosts are "
                f"flagged as acceleration candidates: "
                + ", ".join(f"{h['host']} ({h['pma']['chi2_max']:.1f} sigma, {h['pma']['flag_metric']})" for h in flagged_hosts)
                + ". "
                + (f"{len(strong_hosts)} reach the strong tier (>= 5 sigma): "
                   + ", ".join(h["host"] for h in strong_hosts) + ". " if strong_hosts else "")
                + "The largest anomalies are tau Boo and gam Cep (both > 100 sigma), followed by HD 206893 (~21 sigma), "
                "HD 39091/pi Men (~9 sigma), eps Eri (~7 sigma), HR 8799 (~7 sigma) and bet Pic (~6 sigma); ups And is "
                "flagged only marginally (~4.3 sigma) and has RUWE = 7.25. The sample was deliberately chosen to include "
                "massive long-period companions, so a high flag rate is expected; it is not a measurement of the "
                "intrinsic acceleration frequency among exoplanet hosts."
            ),
            caveats=[
                "This is a simplified PMa, not the full HGCA: catalogue position/proper-motion covariances are ignored, errors are not inflated, and the Hipparcos scan-law re-reduction is not used. In particular Hipparcos position and proper motion are correlated, so sigma(mu_HG) and the (c) significances are approximate.",
                "Three metrics are computed per star and a host is flagged if any reaches 4 sigma; with ~14 stars and 3 correlated tests, 1-2 false positives at ~4 sigma are expected from Gaussian noise alone. The strong tier (>= 5 sigma) and the physical interpretation matter more than the 4 sigma cut.",
                "Formal Gaia errors are not inflated for high-RUWE stars; ups And (RUWE = 7.25) and other RUWE > 1.4 hosts have optimistic significances.",
                "Significances are statistical only: Hipparcos/Gaia systematics for bright stars, binarity, variability and debris disks can all produce real proper-motion differences that are not planets.",
                "The catalogue proper motions are averages over the Hipparcos (~3 yr) and Gaia (34 month) windows, not true instantaneous values, so short-period companions are partly or wholly averaged out.",
            ],
            evidence=store.records,
            explanation_keys=["proper_motion_anomaly", "gaia_astrometry", "gaia_hipparcos_link", "ruwe"],
        )

        # ================================================================== 7. interpret alongside known planets
        interpretations = []
        for h in measured:
            it = _interpret_host(h)
            h["interpretation"] = it
            interpretations.append(it)

        flagged_table = []
        for h in measured:
            if not h["pma"]["flagged"]:
                continue
            it = h["interpretation"]
            p = h["pma"]
            fm = p["flag_metric"]
            flagged_table.append({
                "host": h["host"],
                "chi2 max": _r(p["chi2_max"], 1),
                "driver": fm,
                "z RA, Dec": f"{_f(p['metrics'][fm]['z_ra'], '+.1f')}, {_f(p['metrics'][fm]['z_dec'], '+.1f')}",
                "RUWE": _r(h["gaia"]["ruwe"], 2),
                "link": h["gaia_link"]["via"],
                "known planets": it["known_planets"],
                "K_max (mas/yr)": _r(it["k_max_masyr"], 2),
                "2K_max (mas/yr)": _r(it["two_k_masyr"], 2),
                "pm diff of driver (mas/yr)": _r(it["observed_pm_diff_masyr"], 2),
                "ratio obs/2K": _r(it["ratio_to_2k"], 2),
                "assessment": it["assessment"],
            })
        unflagged_summary = [
            {"host": h["host"], "chi2 max": _r(h["pma"]["chi2_max"], 1), "flag metric": h["pma"]["flag_metric"],
             "RUWE": _r(h["gaia"]["ruwe"], 2), "assessment": h["interpretation"]["assessment"]}
            for h in measured if not h["pma"]["flagged"]
        ]

        log.step(
            "interpret_with_known_planets",
            "Compare the acceleration candidates with their known planets and label them honestly",
            why=(
                "A proper-motion anomaly measures acceleration of the star, not the presence of a planet. Before "
                "calling anything a planet signal we ask: do the known planets in the system have enough mass and a "
                "long enough period to produce the observed proper-motion change? For each planet we estimate its "
                "reflex velocity semi-amplitude K (mas/yr) and characteristic acceleration (mas/yr^2) from the NEA "
                "period, minimum mass, semi-major axis, eccentricity and host mass/parallax, and compare 2K with the "
                "observed proper-motion difference. This separates anomalies that are consistent with known massive "
                "companions from ones that require a stellar companion or catalogue systematics."
            ),
            how=(
                "For every planet: K = (2 pi/P) a_* / sqrt(1 - e^2) converted to mas/yr with the Hipparcos parallax, "
                "with a_* = a (m_p/M_*)/(1 + m_p/M_*); a_char = (m_p/M_*)(2 pi/P)^2 a converted to mas/yr^2. The "
                "largest observed proper-motion difference among metrics (a)-(c) is compared with 2K of the planet "
                "with the largest K. Ratios within a factor of 10 (0.1-10) are called 'consistent in order of "
                "magnitude'; ratios > 10 mean the known planet cannot explain the anomaly; RUWE > 1.4 adds a caution."
            ),
            inputs={"n_measured": len(measured), "n_flagged": len(flagged_hosts)},
            result={"flagged_table": flagged_table, "unflagged_summary": unflagged_summary},
            interpretation=(
                "The flagged hosts split into three groups. (1) Anomalies consistent in order of magnitude with known "
                "massive companions: tau Boo (massive hot Jupiter tau Boo b with K ~ 9 mas/yr), HD 206893 (imaged "
                "brown dwarf/planet b and planet c), HD 39091/pi Men (super-Jupiter b at ~5.7 yr), bet Pic (imaged "
                "giants b and c), eps Eri (planet b at ~7.3 yr, though RUWE = 2.72) and HR 8799 (imaged planet e, "
                "small absolute amplitude, fallback link). (2) gam Cep: the ~45 mas/yr proper-motion difference is far "
                "too large for planet b (K ~ 2.5 mas/yr); gam Cep is a known binary, so the stellar companion and/or "
                "Hipparcos systematics for this bright star are the likely cause. (3) ups And: flagged at ~4.3 sigma "
                "but RUWE = 7.25 makes the Gaia solution unreliable, so the flag is not robust. None of the flags is a "
                "new planet detection: each is an 'acceleration candidate consistent with a massive companion', and "
                "the known-planet comparison is what gives it meaning."
            ),
            caveats=[
                "K and a_char assume circular orbits (except for the sqrt(1-e^2) factor in K), edge-on inclinations and m_p = m sin i for RV planets; they are order-of-magnitude scales, not orbit fits.",
                "For planets with periods much shorter than the ~3-yr Hipparcos/Gaia windows, the instantaneous wobble averages out, so a large K does not imply a large PMa (e.g. ups And c, iot Dra b, the hot Jupiters).",
                "Conversely, a companion's orbital phase at the two epochs can suppress or enhance the observed proper-motion difference; a non-detection does not exclude a planet.",
                "A significant anomaly cannot distinguish a planet from a brown dwarf or stellar companion; external information (imaging, RV, Gaia NSS orbits) is required.",
            ],
            evidence=store.records,
            explanation_keys=["proper_motion_anomaly", "ruwe", "caveats_general"],
        )

        # ================================================================== 8. plot + CSV artifacts
        plot_path = run_dir / "artifacts" / "hipparcos_gaia_pma.png"
        plot_rows = []
        for h in measured:
            p = h["pma"]
            plot_rows.append({
                "host": h["host"], "metrics": p["metrics"], "chi2_max": p["chi2_max"],
                "flagged": p["flagged"], "strong": p["strong"],
                "mu_hg_ra": p["mu_hg_ra"], "mu_hg_dec": p["mu_hg_dec"],
                "e_mu_hg_ra": p["e_mu_hg_ra"], "e_mu_hg_dec": p["e_mu_hg_dec"],
                "mu_gaia_ra": p["mu_gaia_ra"], "mu_gaia_dec": p["mu_gaia_dec"],
                "e_mu_gaia_ra": p["e_mu_gaia_ra"], "e_mu_gaia_dec": p["e_mu_gaia_dec"],
            })
        pl.make_pma_plot(
            str(plot_path), plot_rows,
            title=(f"Hipparcos-Gaia proper-motion anomaly: {len(measured)} known exoplanet hosts "
                   f"({len(flagged_hosts)} flagged at 4 sigma)"),
        )
        csv_path = run_dir / "artifacts" / "hipparcos_gaia_pma.csv"
        if pma_rows:
            with open(csv_path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=list(pma_rows[0].keys()))
                writer.writeheader()
                for row in pma_rows:
                    writer.writerow({k: ("" if v is None else v) for k, v in row.items()})

        log.step(
            "make_artifacts",
            "Plot the per-host anomaly significance and mu_HG vs Gaia proper motion, and write the results table",
            why=(
                "A table of significances is hard to absorb at a glance. The bar chart ranks every host by the three "
                "2D anomaly significances against the flag and strong thresholds, while the two lower panels plot the "
                "long-baseline proper motion mu_HG against Gaia's instantaneous proper motion: points off the 1:1 line "
                "are the accelerating stars. The CSV makes the numbers easy to reuse."
            ),
            how=(
                "pipeline.make_pma_plot draws grouped horizontal bars for metrics (a), (b), (c) sorted by maximum "
                "significance with threshold lines at 4 and 5 sigma, plus mu_HG vs mu_G for RA* and Dec with error "
                "bars and the 1:1 line (flagged hosts in red, top six labelled). All per-host metrics are also written "
                "to a CSV table."
            ),
            inputs={"n_hosts": len(plot_rows), "thresholds_sigma": [pl.CHI2_FLAG_THRESHOLD, pl.CHI2_STRONG_THRESHOLD]},
            outputs={"plot": "artifacts/hipparcos_gaia_pma.png", "table": "artifacts/hipparcos_gaia_pma.csv"},
            result={"flagged_hosts": [h["host"] for h in flagged_hosts],
                    "top_by_chi2": [{"host": r["host"], "chi2_max": _r(r["chi2_max"], 1)} for r in sorted(plot_rows, key=lambda r: r["chi2_max"], reverse=True)[:5]]},
            interpretation=(
                "The bar chart shows a clear separation between the strongly accelerating hosts (tau Boo, gam Cep, "
                "HD 206893, HD 39091, eps Eri, HR 8799, bet Pic) and the quiet or marginally anomalous hosts. The "
                "mu_HG vs mu_G panels show that the strongest anomalies are small offsets from the 1:1 line on top of "
                "large space motions of hundreds of mas/yr, which is why propagating the errors correctly is essential."
            ),
            caveats=[
                "Error bars on mu_HG (from ~0.1-5 mas position errors divided by 24.75 yr) are often smaller than the plot symbols; the dominant uncertainty in mu_HG vs mu_G is Gaia's proper-motion error.",
                "Flagged hosts are coloured red regardless of RUWE; ups And (RUWE = 7.25) should be regarded as a weak, systematics-limited flag.",
            ],
            evidence=[ev_nea, ev_bn, ev_src],
            explanation_keys=["proper_motion_anomaly", "gaia_astrometry"],
        )

        # ================================================================== 9. report
        findings_headers = [
            "Host", "HIP", "Gaia DR3 source_id", "ΔT (yr)", "mu_Hip RA*, Dec (mas/yr)", "mu_Gaia RA*, Dec (mas/yr)",
            "mu_HG RA*, Dec (mas/yr)", "chi2 (a)/(b)/(c)", "PMa max (σ)", "RUWE", "Flag", "Known planets",
        ]
        findings_rows = []
        for h in hosts:
            if h.get("pma") is not None:
                p = h["pma"]
                ma, mb, mc = p["metrics"]["gaia_minus_hip"], p["metrics"]["hg_minus_gaia"], p["metrics"]["hg_minus_hip"]
                findings_rows.append([
                    h["host"], h["hip"]["hip"], h["gaia"]["source_id"], f"{pl.DELTA_T_YR:.2f}",
                    f"{p['mu_hip_ra']:.2f}, {p['mu_hip_dec']:.2f}",
                    f"{p['mu_gaia_ra']:.2f}, {p['mu_gaia_dec']:.2f}",
                    f"{p['mu_hg_ra']:.2f}, {p['mu_hg_dec']:.2f}",
                    f"{ma['chi2_2d']:.1f} / {mb['chi2_2d']:.1f} / {mc['chi2_2d']:.1f}",
                    f"{p['chi2_max']:.1f}", f"{h['gaia']['ruwe']:.2f}",
                    "**YES**" if p["flagged"] else "no",
                    "; ".join(pl_name["pl_name"] for pl_name in h["planets"]),
                ])
            else:
                findings_rows.append([
                    h["host"], h["hip"]["hip"] if h.get("hip") else "not in Hipparcos", "no Gaia astrometry", f"{pl.DELTA_T_YR:.2f}",
                    "n/a", "n/a", "n/a", "n/a", "n/a", "n/a", "not measured",
                    "; ".join(pl_name["pl_name"] for pl_name in h["planets"]),
                ])

        sample_rows = [[r["host"], r["V (mag)"], r["NEA method"], r["rows returned"], r["planets in pscomppars"]] for r in sample_table]
        hip_rows_md = [[r["host"], r["HIP"], r.get("n rows", ""), r.get("sep raw (arcsec)", ""), r.get("sep propagated (arcsec)", ""),
                        r.get("Plx (mas)", ""), r.get("pmRA* +/- (mas/yr)", ""), r.get("pmDE +/- (mas/yr)", ""), r.get("Hp (mag)", "")]
                       for r in hip_table]
        gaia_rows_md = [[r["host"], r["HIP"], r["Gaia source_id"], r["link"], r["sep (arcsec)"], r["G (mag)"], r["Plx (mas)"],
                         r["pmRA* +/- (mas/yr)"], r["pmDE +/- (mas/yr)"], r["RUWE"]] for r in gaia_table]
        flagged_rows_md = [[r["host"], r["chi2 max"], r["driver"], r["z RA, Dec"], r["RUWE"], r["link"], r["known planets"],
                            r["K_max (mas/yr)"], r["pm diff of driver (mas/yr)"], r["assessment"]] for r in flagged_table]

        rep = ReportBuilder(PROJECT, TITLE, run_dir, log, store)
        rep.summary(
            f"We paired Hipparcos-2 (J1991.25) with Gaia DR3 (J2016.0) astrometry for **{len(hosts)} bright, "
            f"well-known exoplanet hosts**. **{len(matched_hip)}** have a Hipparcos-2 counterpart and **{len(measured)}** "
            f"have a usable Gaia DR3 five-parameter solution, giving a **{pl.DELTA_T_YR:.2f}-yr** baseline. Using the "
            f"simplified proper-motion-anomaly statistics defined below (flag threshold: 2D chi >= {pl.CHI2_FLAG_THRESHOLD:g}σ "
            f"or any component >= {pl.COMPONENT_FLAG_THRESHOLD:g}σ), **{len(flagged_hosts)} of {len(measured)} hosts are "
            f"flagged as acceleration candidates**: "
            + ", ".join(f"**{h['host']}** ({h['pma']['chi2_max']:.1f}σ)" for h in sorted(flagged_hosts, key=lambda x: x["pma"]["chi2_max"], reverse=True))
            + f". {len(strong_hosts)} reach the strong tier (>= {pl.CHI2_STRONG_THRESHOLD:g}σ). The strongest anomalies "
            f"are tau Boo (consistent with its massive hot Jupiter, K ~ 9 mas/yr) and gam Cep (far too large for its "
            f"planet; a known stellar binary companion and/or bright-star systematics are more plausible). HD 206893, "
            f"HD 39091/pi Men, bet Pic, eps Eri and HR 8799 show anomalies consistent in order of magnitude with their "
            f"known massive long-period or imaged companions; ups And is flagged only marginally and has RUWE = 7.25. "
            f"Hot-Jupiter hosts with lower-mass planets (51 Peg, HD 209458, HD 189733, 55 Cnc, HD 80606) and iot Dra "
            f"are not flagged (HD 189733 is borderline at ~4.0σ). **No new planet or companion is discovered here: every "
            f"flag is a screening result, and a high significance can also come from a stellar companion or catalogue "
            f"systematics.**"
        )
        rep.findings_table(findings_headers, findings_rows)

        rep.section("Sample and known planets (NASA Exoplanet Archive)", md_table(
            ["Host", "V (mag)", "NEA discovery method", "pscomppars rows", "Known planets (P, mass, class)"], sample_rows,
            max_col=400)
            + f"\n\nThe sample is a curated 15-host subset of the {len(nea_rows)} rows returned by one `pscomppars` TAP "
            f"query (`sy_vmag < 9.5`, Radial Velocity or Imaging, ordered by V); all 15 hosts are present in the response. "
            f"Evidence: {ev_nea.link_md()} (raw JSON response). The query deliberately spans hot Jupiters, multi-planet "
            f"systems with long-period giants, eccentric giants, directly imaged companions, debris-disk stars and "
            f"evolved hosts.")

        rep.section("Hipparcos-2 astrometry (VizieR I/311/hip2, epoch J1991.25)", md_table(
            ["Host", "HIP", "rows in cone", "sep raw (arcsec)", "sep propagated (arcsec)", "Plx (mas)",
             "pmRA* ± (mas/yr)", "pmDE ± (mas/yr)", "Hp (mag)"], hip_rows_md)
            + f"\n\nEach host was queried separately with a {HIP_CONE_RADIUS_ARCSEC:g} arcsec cone on the Harvard VizieR "
            f"mirror; raw TSV responses are stored as individual evidence items ({ev_hip[0].id} … {ev_hip[-1].id}). "
            f"The 'sep propagated' column is the separation between the NEA position and the Hipparcos position "
            f"propagated to J2016.0 with the Hipparcos proper motion; the small values confirm the identifications "
            f"(HD 62509, Pollux, is the exception at 9.6 arcsec, but its HIP match is unambiguous).")

        rep.section("Gaia DR3 link and astrometry (epoch J2016.0)", md_table(
            ["Host", "HIP", "Gaia DR3 source_id", "link method", "sep (arcsec)", "G (mag)", "Plx (mas)",
             "pmRA* ± (mas/yr)", "pmDE ± (mas/yr)", "RUWE"], gaia_rows_md)
            + f"\n\nThe canonical link is `gaiadr3.hipparcos2_best_neighbour` ({ev_bn.link_md()}), which returned "
            f"{len(bn_rows)} of {len(hip_nums)} HIP stars. Hosts missing from that table were cone-searched at the "
            f"propagated Hipparcos position ({ev_fallback[0].id if ev_fallback else 'n/a'} … "
            f"{ev_fallback[-1].id if ev_fallback else 'n/a'}); {', '.join(h['host'] for h in linked_fallback)} yielded a "
            f"unique five-parameter source within 2 arcsec and "
            f"{', '.join(h['host'] for h in unlinked if not h.get('gaia_link')) or 'no host'} had none. "
            f"Gaia astrometry for all linked sources comes from one `gaia_source` query ({ev_src.link_md()}).")

        rep.section("Method: proper-motion anomaly statistics", (
            "For a star with Hipparcos-2 position at J1991.25 and Gaia DR3 position at J2016.0 (baseline "
            f"ΔT = {pl.DELTA_T_YR:.2f} yr):\n\n"
            "- Tangent-plane position difference: `Δα* = (α_G − α_H) cos δ_mean`, `Δδ = δ_G − δ_H` (mas).\n"
            "- Long-baseline proper motion: `μ_HG = Δposition / ΔT` (mas/yr), with "
            "`σ(μ_HG) = sqrt(σ_pos,H² + σ_pos,G²) / ΔT` using Hipparcos `e_RArad/e_DErad` and Gaia `ra_error/dec_error`.\n"
            "- **(a) Gaia − Hipparcos proper-motion difference:** `dμ = μ_G − μ_H`, `σ = sqrt(σ_μG² + σ_μH²)` per component.\n"
            "- **(b) Long-baseline vs Gaia:** `dμ = μ_HG − μ_G`, `σ = sqrt(σ_μHG² + σ_μG²)` per component. In position "
            "space this is the residual `Δposition − μ_G ΔT`.\n"
            "- **(c) Long-baseline vs Hipparcos:** `dμ = μ_HG − μ_H`, `σ = sqrt(σ_μHG² + σ_μH²)` per component. In position "
            "space this is the residual `Δposition − μ_H ΔT`, i.e. the consistency check of the observed position "
            "difference with the Hipparcos proper motion propagated over 24.75 yr.\n"
            "- Per component `z = dμ/σ`; 2D significance `χ_2D = sqrt(z_RA² + z_Dec²)`.\n"
            f"- **Flag:** any of (a), (b), (c) with χ_2D >= {pl.CHI2_FLAG_THRESHOLD:g} or any single component |z| >= "
            f"{pl.COMPONENT_FLAG_THRESHOLD:g}; **strong tier** χ_2D >= {pl.CHI2_STRONG_THRESHOLD:g}. Because a constant "
            "acceleration `a` gives `μ_G − μ_H = a ΔT`, `μ_HG − μ_G = −a ΔT/2` and `μ_HG − μ_H = +a ΔT/2`, metric (a) has "
            "twice the signal of (b)/(c), while (b) has much smaller noise when Gaia's proper-motion error is small."
            "\n\n" + explain("proper_motion_anomaly").markdown()))

        rep.section("Proper-motion anomaly results for all measured hosts", md_table(findings_headers, findings_rows)
                    + "\n\nValues are in mas/yr for proper motions and σ for significances; χ_2D columns are metrics "
                      "(a) Gaia−Hipparcos, (b) μ_HG−Gaia, (c) μ_HG−Hipparcos. HD 62509 has no Gaia DR3 five-parameter "
                      "solution and is therefore not measured. The full numeric table (including dμ, z per component, "
                      "errors and position residuals) is in `artifacts/hipparcos_gaia_pma.csv` and `results.json`.")

        rep.section("Acceleration candidates and comparison with known planets", md_table(
            ["Host", "max χ_2D (σ)", "driver", "z RA, Dec", "RUWE", "link", "known planets", "K_max (mas/yr)",
             "pm diff of driver (mas/yr)", "assessment"], flagged_rows_md, max_col=400)
            + "\n\n**Per-host interpretation (all measured hosts).**\n\n"
            + "\n".join(f"- **{it['host']}** — {it['text']}" for it in interpretations)
            + "\n\n" + explain("ruwe").markdown())

        rep.section("Interpretation for astronomers", (
            f"- **What was measured.** {len(measured)} of {len(hosts)} hosts have both Hipparcos-2 and Gaia DR3 "
            f"astrometry over a {pl.DELTA_T_YR:.2f}-yr baseline. {len(flagged_hosts)} are flagged as acceleration "
            f"candidates at the 4σ level and {len(strong_hosts)} at the 5σ level; the sample was chosen to include "
            f"massive long-period and imaged companions, so this flag rate is not an unbiased occurrence rate.\n"
            "- **Anomalies consistent with known massive companions.** tau Boo shows a >100σ anomaly that is naturally "
            "explained by its ~5.9 Mjup hot Jupiter (the largest astrometric reflex velocity in the sample, K ~ 9 mas/yr; "
            "the orbital wobble does not fully average out of the Hipparcos and Gaia windows). HD 206893 (~21σ) hosts "
            "an imaged brown dwarf/planet at ~11 au and a ~11 Mjup planet at ~3.7 au whose reflex velocities match the "
            "observed ~0.6 mas/yr discrepancy between μ_HG and Gaia's Dec proper motion. HD 39091/pi Men (~9σ) has a "
            "~12 Mjup super-Jupiter at ~3.1 au (K ~ 2 mas/yr), consistent with its 1-2 mas/yr proper-motion differences. "
            "bet Pic (~6σ) and eps Eri (~7σ) have anomalies of the same order as the reflex motion expected from their "
            "known giant planets/debris-disk systems, though both are bright stars with high RUWE (3.07 and 2.72). "
            "HR 8799 (~7σ) has a small (~0.4 mas/yr) anomaly comparable to the reflex scale of imaged planet e, but its "
            "cone-search fallback link and RUWE = 1.47 make this less secure.\n"
            "- **Anomalies that should not be attributed to the planet.** gam Cep's ~45 mas/yr proper-motion difference "
            "(>100σ) is roughly an order of magnitude larger than the reflex motion of planet b (K ~ 2.5 mas/yr). gamma "
            "Cephei is a known binary with a low-mass stellar companion, and its Hipparcos/Gaia astrometry is for a very "
            "bright star (G = 2.94, RUWE = 3.21) absent from the best-neighbour table; the stellar companion and/or "
            "catalogue systematics are the plausible drivers. ups And is flagged only marginally (~4.3σ) and its Gaia "
            "RUWE = 7.25 indicates a very poor single-star fit, so the flag is not robust; its known planets c and d "
            "could contribute astrometric noise but the formal significance is unreliable.\n"
            "- **Hot Jupiters and shorter-period giants are mostly not flagged.** 51 Peg (~2.7σ), HD 209458 (~1.9σ), "
            "55 Cnc (~1.3σ), HD 80606 (~2.2σ) and iot Dra (~3.0σ) are below threshold; HD 189733 (~4.0σ) is borderline. "
            "This matches expectations: hot Jupiters mostly induce small, rapidly oscillating reflex motions that "
            "average out over multi-year catalogue windows (except for the most massive ones such as tau Boo b), "
            "planets with P << 3 yr are averaged out, and HD 80606's Hipparcos errors are too large for its expected "
            "signal. A non-detection is not evidence against a planet.\n"
            "- **What would come next.** A full HGCA-style analysis (Brandt 2021) with the Hipparcos-Gaia covariance "
            "matrix, error inflation and scan-law re-reduction; checking Gaia DR3 non-single-star orbital solutions; "
            "and for the flagged stars with modest amplitudes, dedicated RV or imaging follow-up to separate planetary, "
            "brown-dwarf, stellar and systematics contributions."
        ))

        rep.limitations([
            "Simplified PMa, not the full HGCA (Brandt 2021): catalogue positions and proper motions are combined without their full covariance matrices, Hipparcos error inflation, or scan-law re-reduction. In particular the Hipparcos position–proper-motion correlation is ignored, so σ(μ_HG) and the (c) significances are approximate.",
            "Gaia DR3 proper motions average over 34 months and Hipparcos over ~3 years; they are not true instantaneous values, and short-period companions are partly or wholly averaged out.",
            "Formal Gaia and Hipparcos errors are used as published; high-RUWE hosts (ups And 7.25, gam Cep 3.21, bet Pic 3.07, eps Eri 2.72, iot Dra 2.68) have likely underestimated uncertainties and optimistic significances.",
            "Four hosts (gam Cep, HR 8799, eps Eri, HD 62509) lack a canonical hipparcos2_best_neighbour row; three were linked by a positional cone-search fallback at the propagated Hipparcos position, which is not vetted by the Gaia cross-match team, and HD 62509 has no Gaia DR3 five-parameter solution at all.",
            "A proper-motion anomaly measures acceleration, not a planet: stellar companions (e.g. gam Cep B), brown dwarfs, debris disks and bright-star or crowding systematics can all produce significant signals. Flags are labelled 'acceleration candidate consistent with a massive companion', never 'planet detection'.",
            "The sample is small (15 hosts), deliberately curated and strongly biased towards bright stars with known massive or long-period companions; the flag rate is not an intrinsic occurrence rate. The brightest hosts are also the ones with the largest Gaia/Hipparcos systematics.",
            "Three correlated tests are applied per star with a 4σ threshold; ~1-2 false positives at ~4σ are expected from noise alone among 14 stars. The 5σ strong tier and the per-host physical interpretation are more reliable than the 4σ boundary.",
            "NASA Exoplanet Archive parameters (masses, periods, eccentricities, semi-major axes, stellar masses) are literature composites and pl_bmasse is m sin i for RV planets; K and a_char estimates assume circular/edge-on orbits and are order-of-magnitude scales only.",
            "No new planet or companion is discovered; all hosts are known exoplanet systems and every flagged acceleration is interpreted alongside the already-known companions.",
        ])
        rep.reproduction([
            "`python projects/hipparcos_astrometry/run.py` from the astroscout root (add `--offline` to reuse the HTTP cache; `--run-id NAME` to name the run).",
            "`python -m pytest projects/hipparcos_astrometry/tests -q` runs the synthetic PMa, epoch-propagation, error-propagation and plotting tests plus an optional cached-real-data test.",
            "`python scripts/verify_evidence.py` re-hashes every stored raw evidence file.",
            "Key outputs: `report.md`, `results.json`, `artifacts/hipparcos_gaia_pma.png`, `artifacts/hipparcos_gaia_pma.csv`, `evidence.md` and `log.md` in this run directory.",
        ])

        hosts_payload = []
        for h in hosts:
            hosts_payload.append({
                "host": h["host"], "nea": {
                    "ra": h["ra"], "dec": h["dec"], "vmag": h["vmag"], "sy_pnum": h["sy_pnum"],
                    "discoverymethod": h["discoverymethod"], "st_mass": h["st_mass"], "planets": h["planets"],
                },
                "hipparcos": (dict(h["hip"], n_rows_in_cone=h["hip_n_rows"],
                                   sep_raw_arcsec=h.get("sep_raw_arcsec"),
                                   sep_propagated_arcsec=h.get("sep_propagated_arcsec"))
                              if h.get("hip") else None),
                "hipparcos_error": h.get("hip_error"),
                "gaia_link": h.get("gaia_link"),
                "gaia": h.get("gaia"),
                "gaia_error": h.get("gaia_error"),
                "pma": h.get("pma"),
                "interpretation": h.get("interpretation"),
            })

        results = {
            "project": PROJECT,
            "run_id": run_id,
            "method": {
                "epochs": {"hipparcos": pl.EPOCH_HIP, "gaia": pl.EPOCH_GAIA},
                "baseline_yr": pl.DELTA_T_YR,
                "thresholds_sigma": {"chi2_2d_flag": pl.CHI2_FLAG_THRESHOLD, "component_flag": pl.COMPONENT_FLAG_THRESHOLD,
                                     "chi2_2d_strong": pl.CHI2_STRONG_THRESHOLD},
                "metrics": {
                    "gaia_minus_hip": "dmu = mu_Gaia - mu_Hip; sigma = sqrt(sigma_muG^2 + sigma_muH^2)",
                    "hg_minus_gaia": "dmu = mu_HG - mu_Gaia; sigma = sqrt(sigma_muHG^2 + sigma_muG^2); position residual = dpos - mu_Gaia*dt",
                    "hg_minus_hip": "dmu = mu_HG - mu_Hip; sigma = sqrt(sigma_muHG^2 + sigma_muH^2); position residual = dpos - mu_Hip*dt",
                    "chi2_2d": "sqrt(z_RA^2 + z_Dec^2)",
                },
                "flag_rule": "any 2D chi >= 4.0 or any component |z| >= 4.0; strong tier chi2 >= 5.0",
                "assumptions": "catalogue formal errors, no covariance or error inflation, simplified HGCA-style PMa",
            },
            "sample_hosts": SAMPLE_HOSTS,
            "nea_query": {"ADQL": NEA_ADQL, "n_rows_returned": len(nea_rows), "n_distinct_hosts": len(by_host)},
            "counts": {
                "n_hosts_sample": len(hosts),
                "n_matched_hipparcos": len(matched_hip),
                "n_linked_gaia_best_neighbour": len(linked_bn),
                "n_linked_gaia_cone_fallback": len(linked_fallback),
                "n_with_gaia_astrometry": len(measured),
                "n_flagged": len(flagged_hosts),
                "n_strong": len(strong_hosts),
                "n_no_gaia": len(no_gaia),
            },
            "flagged_hosts": [
                {"host": h["host"], "chi2_max": h["pma"]["chi2_max"], "flag_metric": h["pma"]["flag_metric"],
                 "strong": h["pma"]["strong"], "ruwe": h["gaia"]["ruwe"], "via": h["gaia_link"]["via"],
                 "assessment": h["interpretation"]["assessment"]}
                for h in sorted(flagged_hosts, key=lambda x: x["pma"]["chi2_max"], reverse=True)
            ],
            "hosts": hosts_payload,
            "pma_table": pma_rows,
            "artifacts": {"pma_plot": "artifacts/hipparcos_gaia_pma.png", "pma_table_csv": "artifacts/hipparcos_gaia_pma.csv"},
            "verdict": "screening_of_known_hosts_acceleration_candidates_no_new_discoveries",
            "evidence_ids": store.ids(),
            "source_keys": ["exoplanet_archive", "hip2_catalog", "vizier", "hipparcos", "gaia_archive", "gaia", "hgca_paper"],
        }
        write_json(run_dir / "results.json", results)
        rep.add_json("counts", results["counts"])
        rep.add_json("flagged_hosts", results["flagged_hosts"])
        rep.add_json("verdict", results["verdict"])
        report_path = rep.write(results=results)

        log.step(
            "write_report",
            "Write the evidence-backed report, machine-readable results and artifacts",
            why=(
                "A screening result is only useful if an astronomer can audit how it was derived. The report embeds "
                "the full evidence register (exact query URLs, retrieval times, byte-exact raw files and SHA-256 "
                "hashes) alongside the findings table, the method, per-host interpretations and the limitations, while "
                "results.json carries every numeric output for reuse."
            ),
            how=(
                "ReportBuilder writes report.md, report.json and copies the report to reports/hipparcos_astrometry.md; "
                "results.json holds the full per-host inputs, PMa metrics and interpretations; artifacts/ holds the "
                "three-panel plot and the CSV table."
            ),
            outputs={"report": "report.md", "evidence": "evidence.md", "log": "log.md", "results": "results.json",
                     "plot": "artifacts/hipparcos_gaia_pma.png", "table": "artifacts/hipparcos_gaia_pma.csv"},
            result={
                "n_hosts_measured": len(measured),
                "n_flagged": len(flagged_hosts),
                "flagged_hosts": [h["host"] for h in flagged_hosts],
                "n_evidence": len(store.records),
            },
            interpretation=(
                f"The run is complete: {len(measured)} hosts measured, {len(flagged_hosts)} flagged as acceleration "
                f"candidates, {len(store.records)} evidence items recorded. The report labels every flag as an "
                f"acceleration candidate consistent with (or exceeding) the known-companion reflex scale and makes no "
                f"new-discovery claim."
            ),
            caveats=[
                "results.json includes all numeric values; report.md embeds the full evidence register so every external number can be traced to raw bytes.",
                "Latest-report copies under reports/ are overwritten by subsequent runs; the run directory is the authoritative record.",
            ],
            evidence=store.records,
            explanation_keys=["evidence_standard", "proper_motion_anomaly"],
        )

        log.finish(
            "completed",
            summary=(
                f"{len(measured)} of {len(hosts)} hosts measured over {pl.DELTA_T_YR:.2f} yr "
                f"({len(matched_hip)} in Hipparcos-2, {len(linked_bn)} canonical + {len(linked_fallback)} fallback Gaia "
                f"links); {len(flagged_hosts)} flagged at 4 sigma: "
                + ", ".join(f"{h['host']} {h['pma']['chi2_max']:.1f}σ" for h in sorted(flagged_hosts, key=lambda x: x["pma"]["chi2_max"], reverse=True))
                + f"; {len(store.records)} evidence items."
            ),
            artifacts={"report": "report.md", "evidence register": "evidence.md", "run log": "log.md",
                       "results": "results.json", "plot": "artifacts/hipparcos_gaia_pma.png",
                       "table": "artifacts/hipparcos_gaia_pma.csv"},
            next_steps=[
                "Compare the flagged hosts with the published HGCA (Brandt 2021) values and with Gaia DR3 non-single-star orbital solutions.",
                "Implement the full HGCA-style analysis with Hipparcos-Gaia covariance matrices and error inflation, and re-evaluate high-RUWE hosts such as ups And and gam Cep.",
                "Extend the sample to a magnitude- and volume-limited set of exoplanet hosts to measure an unbiased acceleration occurrence rate.",
                "For HD 206893, HD 39091, bet Pic, eps Eri and HR 8799, combine the PMa amplitudes with RV and direct-imaging constraints on companion masses and orbital phases.",
            ],
        )
        return report_path

    except Exception as exc:  # noqa: BLE001
        log.step(
            "error", "Pipeline failed",
            why="Record the failure so the run directory still explains what happened and which evidence was already collected.",
            result={"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()[-2000:]},
            level="error",
        )
        try:
            store.save()
        finally:
            log.finish("failed", summary=f"{type(exc).__name__}: {exc}")
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="use only cached HTTP responses")
    ap.add_argument("--run-id", default=None, help="optional run id (default: UTC timestamp)")
    ap.add_argument("--no-console", action="store_true")
    args = ap.parse_args(argv)
    run(args.run_id, offline=args.offline, console=not args.no_console)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
