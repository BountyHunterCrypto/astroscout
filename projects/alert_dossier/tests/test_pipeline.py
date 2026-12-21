"""Unit tests for the alert-to-dossier pipeline and HTTP API.

Everything here runs without network access: Fink alert parsing on synthetic
records (all key-prefix variants), TAI -> UTC/TDB time normalisation via
astroscout_core.time_audit, nearest-source matching, dossier assembly and the
JSON-safe summary, link builders, parameter validation, MAST summaries, and the
local HTTP API (started on an ephemeral port in a thread, with the archive
query functions patched to synthetic data).  Optional tests read the cached
real Fink alert and the latest run's results.json when present.
"""
from __future__ import annotations

import glob
import importlib.util as _ilu
import json
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

# run.py does ``import pipeline as pl``: register our pipeline module under that name first.
_spec = _ilu.spec_from_file_location("pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["pipeline"] = pl
sys.modules["alert_dossier_pipeline"] = pl
_spec.loader.exec_module(pl)

_rspec = _ilu.spec_from_file_location("alert_dossier_run", PROJECT_DIR / "run.py")
run = _ilu.module_from_spec(_rspec)
sys.modules["alert_dossier_run"] = run
_rspec.loader.exec_module(run)

from astroscout_core import time_audit as ta  # noqa: E402


# =========================================================================== synthetic fixtures
def _synthetic_alert_rf() -> dict:
    """Fink-style alert with r: (diaSource) and f: (Fink) prefixed keys."""
    return {
        "f:clf_cats_class": 11,
        "f:clf_cats_score": 0.7855969,
        "f:clf_earlySNIa_score": -1.0,
        "f:clf_snnSnVsOthers_score": 0.76589745,
        "f:clf_elephant_kstest_science": None,
        "f:fink_broker_version": "5.0rc0",
        "f:fink_science_version": "9.7.0",
        "f:lsst_schema_version": "lsst.v11_2",
        "f:xm_gaiadr3_DR3Name": "Fail",
        "f:xm_simbad_otype": "Fail",
        "f:xm_tns_fullname": None,
        "r:apFlux": 11926.153,
        "r:apFluxErr": 9327.586,
        "r:band": "i",
        "r:dec": 1.2995094105,
        "r:decErr": 1.73598e-05,
        "r:diaObjectId": 171369954607628332,
        "r:diaSourceId": 171369954921152518,
        "r:exposureTime": 30.0,
        "r:midpointMjdTai": 61395.3592153359,
        "r:psfFlux": 30216.494,
        "r:psfFluxErr": 4043.5833,
        "r:ra": 137.3145254741,
        "r:raErr": 1.56135e-05,
        "r:reliability": 0.9999578,
        "r:reliabilityVersion": "0.3",
        "r:snr": 7.1841574,
        "r:ssObjectId": 0,
        "r:visit": 2026122000541,
    }


def _synthetic_alert_i() -> dict:
    """Alternative export: i:-prefixed position/time, bare ids, no snr key, non-zero ssObjectId."""
    return {
        "diaObjectId": "999000111222333444",
        "diaSourceId": 999000111222333445,
        "i:ra": 210.5,
        "i:dec": -12.25,
        "i:midpointMjdTai": 60000.0,
        "i:band": "r",
        "i:psfFlux": 1000.0,
        "i:psfFluxErr": 100.0,
        "i:ssObjectId": 555001,
        "tags": ["is_sso", "extragalactic_new_candidate"],
    }


def _tn(mjd_tai: float = 61395.3592153359) -> dict:
    return pl.normalise_alert_time(mjd_tai)


def _gaia_row(ra: float, dec: float, **kw) -> dict:
    row = {"source_id": 123456789, "ra": ra, "dec": dec, "parallax": 1.0885, "parallax_error": 0.15655,
           "pmra": -2.6366, "pmdec": 7.9902, "ruwe": 0.9807, "phot_g_mean_mag": 18.2007, "bp_rp": 1.9998}
    row.update(kw)
    return row


def _ls_row(ra: float, dec: float, ls_id: int = 10995470819133845, **kw) -> dict:
    row = {"brickid": 338117, "brickname": "1373p012", "objid": 2453, "ls_id": ls_id, "ra": ra, "dec": dec,
           "type": "PSF", "mag_g": 22.006, "mag_r": 20.624, "mag_i": 19.753, "mag_z": 19.375, "flux_r": 5.63,
           "mjd_min": 58146.23, "mjd_max": 59310.06}
    row.update(kw)
    return row


GAIA_PROPS = ("parallax", "parallax_error", "pmra", "pmdec", "ruwe", "phot_g_mean_mag", "bp_rp")
LS_PROPS = ("brickname", "objid", "type", "mag_g", "mag_r", "mag_i", "mag_z", "flux_r", "mjd_min", "mjd_max")
NEA_PROPS = ("hostname", "pl_orbper", "pl_trandep", "pl_trandur", "pl_rade", "sy_vmag", "discoverymethod")


def _synthetic_services(ra: float = 137.3145254741, dec: float = 1.2995094105, radius: float = 15.0,
                        *, gaia_rows=None, ls_rows=None, nea_rows=None, mast_rows=None) -> list[dict]:
    """Four service records built through the same pipeline functions run.py uses."""
    gaia_rows = [_gaia_row(ra - 0.000004, dec - 0.000011)] if gaia_rows is None else gaia_rows
    ls_rows = [_ls_row(ra + 0.000012, dec + 0.000004)] if ls_rows is None else ls_rows
    nea_rows = [] if nea_rows is None else nea_rows
    mast_rows = [{"obs_id": "tess-s0008-1-4", "obs_collection": "TESS", "instrument_name": "Photometer",
                  "target_name": "TESS FFI", "t_exptime": 1425.6, "proposal_id": "N/A", "dataproduct_type": "image",
                  "s_ra": ra + 0.1, "s_dec": dec + 0.02, "t_min": 58516.0, "t_max": 58541.0}] if mast_rows is None else mast_rows

    svc_g = pl.build_cone_service(service="gaia_archive", records=gaia_rows, ra=ra, dec=dec, radius_arcsec=radius,
                                  id_field="source_id", props_fields=GAIA_PROPS, base_link=pl.gaia_archive_url())
    svc_g["evidence_ids"] = ["EV-ALERT-0002"]
    svc_l = pl.build_cone_service(service="datalab", records=ls_rows, ra=ra, dec=dec, radius_arcsec=radius,
                                  id_field="ls_id", props_fields=LS_PROPS,
                                  base_link=pl.legacysurvey_viewer_url(ra, dec),
                                  link_fn=lambda m: pl.legacysurvey_viewer_url(m["ra"], m["dec"]))
    svc_l["evidence_ids"] = ["EV-ALERT-0003"]
    svc_n = pl.build_cone_service(service="exoplanet_archive", records=nea_rows, ra=ra, dec=dec, radius_arcsec=radius,
                                  id_field="pl_name", props_fields=NEA_PROPS, base_link=pl.nea_overview_url(),
                                  link_fn=lambda m: pl.nea_overview_url(m["id"]))
    svc_n["evidence_ids"] = ["EV-ALERT-0004"]
    summary = pl.summarise_mast(mast_rows, ra, dec)
    matches = pl.match_records(mast_rows, ra, dec, id_field="obs_id", ra_field="s_ra", dec_field="s_dec",
                               props_fields=("obs_collection", "instrument_name", "target_name", "t_exptime"),
                               radius_arcsec=None, link_fn=lambda m: pl.mast_portal_url())
    svc_m = pl.assemble_service(service="mast", status="ok" if mast_rows else "empty", n_results=len(mast_rows),
                                matches=matches, radius_arcsec=radius, link=pl.mast_portal_url(),
                                query={"service": "Mast.Caom.Cone"}, extra={"mast": summary, "service_used": "Mast.Caom.Cone"})
    svc_m["n_matches"] = len(mast_rows)
    svc_m["evidence_ids"] = ["EV-ALERT-0005"]
    for svc in (svc_l, svc_n):
        if svc["status"] == "empty":
            svc["negative"] = pl.negative_spec(svc["service"], svc["radius_arcsec"])
    return [svc_g, svc_l, svc_n, svc_m]


# =========================================================================== Fink alert parsing
def test_parse_fink_alert_prefixed_record():
    alert = pl.parse_fink_alert(_synthetic_alert_rf(), source_tag="extragalactic_new_candidate")
    assert alert["dia_object_id"] == 171369954607628332
    assert alert["dia_source_id"] == 171369954921152518
    assert alert["ra"] == pytest.approx(137.3145254741)
    assert alert["dec"] == pytest.approx(1.2995094105)
    assert alert["midpoint_mjd_tai"] == pytest.approx(61395.3592153359)
    assert alert["band"] == "i"
    assert alert["psf_flux_njy"] == pytest.approx(30216.494)
    assert alert["psf_flux_err_njy"] == pytest.approx(4043.5833)
    assert alert["snr"] == pytest.approx(7.1841574)
    assert "provided" in alert["snr_definition"]
    assert alert["psf_ab_mag"] == pytest.approx(20.1994, abs=1e-3)
    assert alert["psf_ab_mag_err"] == pytest.approx(0.1453, abs=1e-3)
    # SSO: ssObjectId = 0 means no Solar System object association
    assert alert["ss_object_id"] == 0
    assert alert["has_sso_association"] is False
    # classifier scores and labels are separated; -1.0 is flagged as not available
    assert alert["classification_scores"] == pytest.approx({"cats": 0.7855969, "earlySNIa": -1.0, "snnSnVsOthers": 0.76589745})
    assert alert["classification_labels"] == {"cats": 11}
    assert alert["classifiers"]["cats"]["class"] == 11
    assert alert["scores_not_available"] == ["earlySNIa"]
    assert "elephant_kstest" not in alert["classifiers"]          # null classifier fields are dropped
    # broker cross-match annotations: non-null f:xm_* only, prefix stripped
    assert alert["broker_crossmatches"] == {"gaiadr3_DR3Name": "Fail", "simbad_otype": "Fail"}
    assert alert["source_tag"] == "extragalactic_new_candidate"
    assert alert["tags"] == []
    assert alert["schema_prefixes"] == ["f", "r"]
    assert alert["field_keys"]["ra"] == "r:ra"
    assert alert["field_keys"]["diaObjectId"] == "r:diaObjectId"
    assert alert["fink_versions"] == {"broker": "5.0rc0", "science": "9.7.0", "lsst_schema": "lsst.v11_2"}
    assert alert["visit"] == 2026122000541
    assert alert["detector"] is None
    assert json.dumps(alert)                                       # JSON-safe


def test_parse_fink_alert_alternative_prefixes_and_computed_snr():
    alert = pl.parse_fink_alert(_synthetic_alert_i())
    # i:-prefixed position/time and bare identifiers are picked up
    assert alert["dia_object_id"] == 999000111222333444            # numeric string -> int
    assert alert["dia_source_id"] == 999000111222333445
    assert alert["ra"] == pytest.approx(210.5)
    assert alert["dec"] == pytest.approx(-12.25)
    assert alert["midpoint_mjd_tai"] == pytest.approx(60000.0)
    assert alert["band"] == "r"
    # no snr key -> computed from psfFlux / psfFluxErr
    assert alert["snr"] == pytest.approx(10.0)
    assert "computed" in alert["snr_definition"]
    assert alert["field_keys"]["ra"] == "i:ra"
    # non-zero ssObjectId -> Solar System association present
    assert alert["ss_object_id"] == 555001
    assert alert["has_sso_association"] is True
    assert alert["tags"] == ["is_sso", "extragalactic_new_candidate"]
    assert alert["schema_prefixes"] == ["i"]
    assert alert["source_tag"] is None


def test_parse_fink_alert_bare_keys_and_bad_rows():
    bare = {"diaObjectId": 1, "diaSourceId": 2, "ra": 10.0, "dec": -5.0, "midpointMjdTai": 60500.5,
            "band": "g", "psfFlux": 5000.0, "psfFluxErr": 250.0}
    alert = pl.parse_fink_alert(bare)
    assert alert["ra"] == 10.0 and alert["dec"] == -5.0
    assert alert["snr"] == pytest.approx(20.0)
    assert alert["field_keys"]["ra"] == "ra"
    assert alert["classification_scores"] == {}
    with pytest.raises(ValueError):
        pl.parse_fink_alert({"r:band": "i", "r:midpointMjdTai": 60000.0})       # no position
    with pytest.raises(ValueError):
        pl.parse_fink_alert({"r:ra": 10.0, "r:dec": 2.0})                        # no epoch
    with pytest.raises(ValueError):
        pl.parse_fink_alert({"r:ra": 10.0, "r:dec": 200.0, "r:midpointMjdTai": 60000.0})  # dec out of range
    with pytest.raises(ValueError):
        pl.parse_fink_alert("not a dict")  # type: ignore[arg-type]


def test_select_first_alert_and_document_parsing():
    row = _synthetic_alert_rf()
    assert pl.select_first_alert([row, {"r:ra": 1.0}]) is row
    assert pl.select_first_alert(row) is row
    assert pl.select_first_alert({"results": [row]}) is row
    assert pl.select_first_alert(json.dumps([row])) == row
    with pytest.raises(ValueError):
        pl.select_first_alert([])
    with pytest.raises(ValueError):
        pl.select_first_alert({"foo": "bar"})
    alert = pl.parse_alert_document(json.dumps([row]), source_tag="early_snia_candidate")
    assert alert["dia_source_id"] == 171369954921152518
    assert alert["source_tag"] == "early_snia_candidate"


def test_flux_njy_to_ab_mag():
    # 3631 Jy = 3.631e12 nJy is the AB zero point (0 mag)
    assert pl.flux_njy_to_ab_mag(3.631e12) == pytest.approx(0.0, abs=0.01)
    assert pl.flux_njy_to_ab_mag(1.0) == pytest.approx(31.4, abs=1e-9)
    assert pl.flux_njy_to_ab_mag(30216.494) == pytest.approx(20.1994, abs=1e-3)
    assert pl.flux_njy_to_ab_mag(0.0) is None
    assert pl.flux_njy_to_ab_mag(-5.0) is None
    assert pl.flux_njy_to_ab_mag(None) is None
    assert pl.flux_njy_to_ab_mag_err(1000.0, 100.0) == pytest.approx(0.10857, abs=1e-4)
    assert pl.flux_njy_to_ab_mag_err(1000.0, 0.0) is None


# =========================================================================== time normalisation
def test_time_normalisation_tai_to_utc_37s():
    # MJD 60000.0 on the TAI scale: 2023-02-25 00:00:00 TAI = 2023-02-24 23:59:23 UTC
    tn = pl.normalise_alert_time(60000.0)
    assert tn["mjd_tai"] == pytest.approx(60000.0)
    assert tn["tai_jd"] == pytest.approx(2460000.5)
    assert tn["tai_minus_utc_s"] == pytest.approx(37.0, abs=1e-3)
    assert tn["utc_minus_tai_s"] == pytest.approx(-37.0, abs=1e-3)
    assert tn["mjd_tai_minus_mjd_utc"] * 86400.0 == pytest.approx(37.0, abs=1e-3)
    assert tn["utc_iso"] == "2023-02-24 23:59:23.000"
    # TDB runs ahead of UTC by TT-UTC plus the periodic TDB-TT term (~69.184 s)
    assert tn["tt_minus_utc_s"] == pytest.approx(69.184, abs=1e-3)
    assert tn["tdb_minus_utc_s"] == pytest.approx(69.184, abs=0.005)
    assert tn["tdb_minus_tt_ms"] == pytest.approx((tn["tdb_minus_utc_s"] - tn["tt_minus_utc_s"]) * 1000.0, abs=1e-3)
    assert tn["tdb_jd"] > tn["utc_jd"]
    assert tn["tdb_iso"].startswith("2023-02-25 00:00:32")
    # cross-check against the core helpers directly
    assert tn["utc_jd"] == pytest.approx(ta.tai_to_utc_jd(2460000.5), abs=1e-9)
    assert tn["tdb_jd"] == pytest.approx(ta.utc_to_tdb_jd(tn["utc_jd"]), abs=1e-9)


def test_time_normalisation_reference_alert_epoch():
    tn = pl.normalise_alert_time(61395.3592153359)
    assert tn["tai_minus_utc_s"] == pytest.approx(37.0, abs=1e-3)
    assert tn["tdb_minus_utc_s"] == pytest.approx(69.184, abs=0.005)
    assert tn["utc_iso"] == "2026-12-21 08:36:39.205"
    assert tn["tdb_iso"] == "2026-12-21 08:37:48.389"
    assert tn["utc_mjd"] == pytest.approx(tn["utc_jd"] - 2400000.5)
    rows = pl.time_table_rows(tn)
    labels = [r[0] for r in rows]
    assert "MJD (TAI)" in labels and "UTC (ISO)" in labels and "JD (TDB)" in labels
    assert tn["utc_iso"] in json.dumps(tn)
    with pytest.raises(ValueError):
        pl.normalise_alert_time(None)
    with pytest.raises(ValueError):
        pl.normalise_alert_time(float("nan"))


def test_gaia_epoch_propagation():
    ra, dec = 137.3145254741, 1.2995094105
    nearest = {"id": "3843602001678679936", "ra": 137.3145070573506, "dec": 1.2994699279378186,
               "separation_arcsec": 0.1568,
               "properties": {"pmra": -2.6366282866285866, "pmdec": 7.990183682220886}}
    ep = pl.gaia_epoch_propagation(_tn(), nearest, ra, dec)
    assert ep is not None
    assert ep["gaia_epoch_year"] == 2016.0
    assert ep["dt_yr"] == pytest.approx(10.9702, abs=1e-3)
    assert ep["displacement_mas"] == pytest.approx(92.30, abs=0.2)      # 8.414 mas/yr * 10.970 yr
    # the star's proper motion carries it toward the alert position at the alert epoch
    assert ep["separation_at_alert_epoch_arcsec"] == pytest.approx(0.1097, abs=2e-3)
    assert ep["separation_at_alert_epoch_arcsec"] < nearest["separation_arcsec"]
    # no alert time or no proper motion -> no propagation
    assert pl.gaia_epoch_propagation(None, nearest, ra, dec) is None
    assert pl.gaia_epoch_propagation(_tn(), {"ra": ra, "dec": dec, "properties": {}}, ra, dec) is None


# =========================================================================== matching / services
def test_match_records_filters_sorts_and_breaks_ties():
    ra, dec = 150.0, 2.0
    rows = [
        {"id": "far", "ra": ra, "dec": dec + 0.01, "mag": 20.0},          # 36 arcsec away -> outside 15 arcsec
        {"id": "b", "ra": ra, "dec": dec + 0.001, "mag": 19.0},           # 3.6 arcsec
        {"id": "a", "ra": ra, "dec": dec + 0.001, "mag": 18.0},           # same position as b -> tie broken by id
        {"id": "near", "ra": ra + 0.0005, "dec": dec, "mag": 17.0},       # 1.8 arcsec
        {"id": "nopos", "ra": None, "dec": dec, "mag": 16.0},
    ]
    matches = pl.match_records(rows, ra, dec, id_field="id", props_fields=("mag",), radius_arcsec=15.0)
    assert [m["id"] for m in matches] == ["near", "a", "b"]
    assert matches[0]["separation_arcsec"] == pytest.approx(1.7989, abs=1e-3)   # 0.0005 deg RA * cos(2 deg), rounded to 4 dp
    assert matches[1]["properties"] == {"mag": 18.0}
    assert matches[2]["separation_arcsec"] == pytest.approx(3.6, abs=1e-3)
    # radius=None keeps everything with a position, still sorted nearest-first
    allm = pl.match_records(rows, ra, dec, id_field="id", props_fields=("mag",), radius_arcsec=None)
    assert [m["id"] for m in allm] == ["near", "a", "b", "far"]
    # max_matches truncates after sorting
    assert len(pl.match_records(rows, ra, dec, id_field="id", props_fields=("mag",), radius_arcsec=15.0, max_matches=1)) == 1
    # nearest_match returns the single closest
    near = pl.nearest_match(rows, ra, dec, id_field="id", props_fields=("mag",), radius_arcsec=15.0)
    assert near["id"] == "near"
    # link builder is applied per match
    linked = pl.match_records(rows, ra, dec, id_field="id", props_fields=("mag",), radius_arcsec=15.0,
                              link_fn=lambda m: f"https://example.invalid/{m['id']}")
    assert linked[0]["link"] == "https://example.invalid/near"


def test_build_cone_service_statuses():
    ra, dec = 137.3145, 1.2995
    inside = _gaia_row(ra, dec + 0.0001)          # 0.36 arcsec
    outside = _gaia_row(ra, dec + 0.01)           # 36 arcsec
    ok = pl.build_cone_service(service="gaia_archive", records=[outside, inside], ra=ra, dec=dec, radius_arcsec=15.0,
                               id_field="source_id", props_fields=GAIA_PROPS, base_link=pl.gaia_archive_url())
    assert ok["status"] == "ok"
    assert ok["n_results"] == 2 and ok["n_matches"] == 1 and len(ok["matches"]) == 1
    assert ok["nearest"]["id"] == str(inside["source_id"])
    assert ok["nearest"]["separation_arcsec"] == pytest.approx(0.36, abs=1e-3)
    assert ok["link"] == pl.gaia_archive_url()

    rows_only_outside = pl.build_cone_service(service="datalab", records=[_ls_row(ra, dec + 0.01)], ra=ra, dec=dec,
                                              radius_arcsec=15.0, id_field="ls_id", props_fields=LS_PROPS,
                                              base_link=pl.legacysurvey_viewer_url(ra, dec))
    assert rows_only_outside["status"] == "empty" and rows_only_outside["n_results"] == 1 and rows_only_outside["n_matches"] == 0
    assert rows_only_outside["nearest"] is None

    empty = pl.build_cone_service(service="exoplanet_archive", records=[], ra=ra, dec=dec, radius_arcsec=15.0,
                                  id_field="pl_name", props_fields=NEA_PROPS, base_link=pl.nea_overview_url())
    assert empty["status"] == "empty" and empty["n_results"] == 0 and empty["negative"] is None
    failed = pl.failed_service("mast", error="boom", radius_arcsec=15.0, link=pl.mast_portal_url())
    assert failed["status"] == "failed" and failed["error"] == "boom" and failed["negative"] is None


def test_negative_specs_format_question_with_radius():
    for svc in pl.NEGATIVE_SERVICES:
        spec = pl.negative_spec(svc, 20.0)
        assert "20 arcsec" in spec["question"]
        assert spec["completeness_note"] and spec["caveats"] and spec["tags"]
        assert spec["catalogue"]
    assert "Gaia DR3" in pl.negative_spec("gaia_archive", 15.0)["completeness_note"]
    assert "20,000 deg^2" in pl.negative_spec("datalab", 15.0)["completeness_note"]
    assert "confirmed planets" in pl.negative_spec("exoplanet_archive", 15.0)["completeness_note"]


def test_summarise_mast_counts_and_nearest():
    ra, dec = 137.3145, 1.2995
    rows = [
        {"obs_id": "sw1", "obs_collection": "SWIFT", "s_ra": ra + 0.5, "s_dec": dec, "instrument_name": "UVOT"},
        {"obs_id": "t1", "obs_collection": "TESS", "s_ra": ra + 0.2, "s_dec": dec, "instrument_name": "Photometer"},
        {"obs_id": "sw2", "obs_collection": "SWIFT", "s_ra": ra + 0.01, "s_dec": dec, "instrument_name": "XRT"},
        {"obs_id": "t1", "obs_collection": "TESS", "s_ra": ra + 0.2, "s_dec": dec, "instrument_name": "Photometer"},
        {"obs_id": "g1", "obs_collection": "GALEX", "s_ra": None, "s_dec": None, "instrument_name": "FUV"},
    ]
    s = pl.summarise_mast(rows, ra, dec)
    assert s["n_observations"] == 5 and s["n_collections"] == 3
    # sorted by count desc, then name
    assert s["by_collection"] == [["SWIFT", 2], ["TESS", 2], ["GALEX", 1]]
    assert s["nearest"]["obs_id"] == "sw2"
    assert s["nearest"]["separation_arcsec"] == pytest.approx(35.991, abs=0.01)    # 0.01 deg RA * cos(dec)
    # examples are distinct obs_ids, nearest first (36", 720", 1800"); rows without s_ra/s_dec sort last
    assert [e["obs_id"] for e in s["examples"]] == ["sw2", "t1", "sw1", "g1"]
    payload = {"status": "COMPLETE", "data": rows, "fields": [{"name": "obs_id"}]}
    parsed, fields = pl.parse_mast_cone(payload)
    assert len(parsed) == 5 and fields == ["obs_id"]
    assert pl.parse_mast_cone(None) == ([], [])
    assert pl.summarise_mast([], ra, dec)["n_observations"] == 0


# =========================================================================== link builders / validation
def test_link_builders():
    assert pl.fink_portal_url() == "https://lsst.fink-portal.org/"
    assert pl.gaia_archive_url() == "https://gea.esac.esa.int/archive/"
    assert pl.gaia_archive_url(123) == "https://gea.esac.esa.int/archive/"
    assert pl.legacysurvey_viewer_url(137.3145254741, 1.2995094105) == \
        "https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10"
    assert pl.nea_overview_url() == "https://exoplanetarchive.ipac.caltech.edu/"
    assert pl.nea_overview_url("WASP-39 b") == "https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b"
    assert pl.mast_portal_url() == "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html"
    links = pl.alert_links(137.3145254741, 1.2995094105, nearest_nea="pi Men c")
    assert set(links) == {"fink_portal", "gaia_archive", "legacysurvey_viewer", "exoplanet_archive", "nea_overview", "mast_portal"}
    assert links["fink_portal"] == "https://lsst.fink-portal.org/"
    assert links["legacysurvey_viewer"].startswith("https://www.legacysurvey.org/viewer?ra=137.3145255&dec=1.2995094&layer=ls-dr10")
    assert links["nea_overview"].endswith("/overview/pi%20Men%20c")
    assert pl.alert_links(10.0, -5.0)["nea_overview"] == "https://exoplanetarchive.ipac.caltech.edu/"


def test_validate_position_and_parse_dossier_params():
    assert pl.validate_position("137.3", "1.3", "20") == (137.3, 1.3, 20.0)
    assert pl.validate_position(0, -90, None) == (0.0, -90.0, 15.0)
    assert pl.validate_position(359.999, 90, 1.0)[2] == 1.0
    for bad in [(None, 1.0, 15.0), (10.0, None, 15.0), ("abc", 1.0, 15.0), (360.0, 0.0, 15.0), (-0.1, 0.0, 15.0),
                (10.0, 90.5, 15.0), (10.0, -91.0, 15.0), (10.0, 0.0, 0.0), (10.0, 0.0, -5.0), (10.0, 0.0, 500.0),
                (10.0, 0.0, "xyz"), (float("nan"), 0.0, 15.0), (10.0, float("inf"), 15.0)]:
        with pytest.raises(ValueError):
            pl.validate_position(*bad)
    # parse_qs-shaped parameters (values are lists); radius optional -> default 15
    assert pl.parse_dossier_params({"ra": ["150.0"], "dec": ["2.0"]}) == (150.0, 2.0, 15.0)
    assert pl.parse_dossier_params({"ra": ["150.0"], "dec": ["-2.0"], "radius": ["25"]}) == (150.0, -2.0, 25.0)
    for bad_qs in [{}, {"ra": ["10"]}, {"dec": ["10"]}, {"ra": [""], "dec": ["1"]}, {"ra": ["x"], "dec": ["1"]},
                   {"ra": ["10"], "dec": ["1"], "radius": [""]}, {"ra": ["10"], "dec": ["1"], "radius": ["0"]},
                   {"ra": ["10"], "dec": ["1"], "radius": ["999"]}, {"ra": ["370"], "dec": ["1"]}]:
        with pytest.raises(ValueError):
            pl.parse_dossier_params(bad_qs)


def test_box_bounds_wraps_and_clamps():
    box = pl.box_bounds(0.001, 0.0, 30.0)
    assert box["ra_wraps"] is True
    assert len(box["ra_segments"]) == 2
    (lo1, hi1), (lo2, hi2) = box["ra_segments"]
    assert lo1 == 0.0 and hi2 == 360.0
    assert lo2 > 359.9 and hi1 < 0.1
    assert box["dec_lo"] == pytest.approx(-30.0 / 3600.0) and box["dec_hi"] == pytest.approx(30.0 / 3600.0)
    # high declination: RA margin grows as 1/cos(dec)
    box2 = pl.box_bounds(100.0, 60.0, 10.0)
    assert box2["ra_wraps"] is False
    assert box2["ra_margin_deg"] == pytest.approx((10.0 / 3600.0) / 0.5, rel=1e-3)
    box3 = pl.box_bounds(100.0, 89.999, 10.0)
    assert box3["dec_hi"] == 90.0 and box3["ra_margin_deg"] <= 180.0
    assert pl.gaia_radius_arcsec(15.0) == 15.0
    assert pl.gaia_radius_arcsec(300.0) == pl.GAIA_MAX_RADIUS_ARCSEC == 72.0
    assert pl.gaia_radius_arcsec(0.1) == pl.MIN_RADIUS_ARCSEC


def test_coordinate_and_slug_helpers():
    assert pl.format_ra_hms(0.0) == "00h00m00.00s"
    assert pl.format_ra_hms(137.3145254741) == "09h09m15.49s"
    assert pl.format_dec_dms(1.2995094105) == "+01d17m58.2s"
    assert pl.format_dec_dms(-1.2995094105) == "-01d17m58.2s"
    assert pl.position_slug(137.3145254741, 1.2995094105, 15.0) == "137p314525_1p299509_15"
    assert pl.position_slug(1.5, -2.25, 20.0) == "1p500000_m2p250000_20"
    t = pl.make_target(137.3145254741, 1.2995094105, 15.0)
    assert t["label"] == "RA 137.314525, Dec +1.299509 (ICRS)"
    assert t["frame"] == "ICRS" and t["radius_arcsec"] == 15.0


# =========================================================================== dossier assembly / summary
def test_assemble_dossier_with_negatives_and_json_summary():
    ra, dec, radius = 137.3145254741, 1.2995094105, 15.0
    alert = pl.parse_fink_alert(_synthetic_alert_rf(), source_tag="extragalactic_new_candidate")
    tn = _tn(alert["midpoint_mjd_tai"])
    # Gaia and MAST have matches; the only Legacy source is 36 arcsec away and the NEA cone is empty
    services = _synthetic_services(ra, dec, radius, ls_rows=[_ls_row(ra + 0.01, dec)])
    # attach synthetic negative ids as run.py does after NegativeStore.add
    services[1]["negative_id"] = "NEG-ALERT-0001"
    services[2]["negative_id"] = "NEG-ALERT-0002"
    target = pl.make_target(ra, dec, radius)
    dossier = pl.assemble_dossier(target, services, alert=alert, time_norm=tn)

    assert dossier["mode"] == "alert"
    assert [s["service"] for s in dossier["services"]] == ["gaia_archive", "datalab", "exoplanet_archive", "mast"]
    counts = dossier["counts"]
    assert counts == {"ok": 2, "empty": 2, "failed": 0, "total": 4}
    assert [n["service"] for n in dossier["negatives"]] == ["datalab", "exoplanet_archive"]
    assert dossier["negatives"][0]["question"] == "Is there a Legacy Survey DR10 Tractor source within 15 arcsec of the search centre?"
    assert dossier["negatives"][1]["question"] == "Is the search centre within 15 arcsec of a known confirmed exoplanet host star?"
    assert dossier["negatives"][0]["negative_id"] == "NEG-ALERT-0001"
    assert dossier["negative_ids"] == ["NEG-ALERT-0001", "NEG-ALERT-0002"]
    assert dossier["evidence_ids"] == ["EV-ALERT-0002", "EV-ALERT-0003", "EV-ALERT-0004", "EV-ALERT-0005"]
    # Gaia nearest (the empty Legacy service contributes no nearest match)
    assert [m["service"] for m in dossier["nearest_matches"]] == ["gaia_archive", "mast"]
    assert dossier["nearest_matches"][0]["id"] == "123456789"
    assert dossier["links"]["fink_portal"] == "https://lsst.fink-portal.org/"
    assert dossier["links"]["legacysurvey_viewer"].startswith("https://www.legacysurvey.org/viewer?ra=137.3145255")
    # SSO absent -> explicit "not queried" item (not a negative)
    nq = {x["item"]: x["reason"] for x in dossier["not_queried"]}
    assert "solar_system_crossmatch" in nq and "no ssObjectId" in nq["solar_system_crossmatch"]
    assert "other_fink_alerts" in nq
    assert any("probabilistic" in c for c in dossier["caveats"])
    assert any("no classification or discovery claim" in c for c in dossier["caveats"])

    summary = pl.dossier_summary_text(dossier)
    assert "Alert dossier for RA 137.314525, Dec +1.299509 (ICRS), 15 arcsec cone." in summary
    assert "Gaia DR3: 1 source(s) within 15 arcsec" in summary
    assert "Legacy Survey DR10: no Tractor source within 15 arcsec (1 row(s) in the search box; negative evidence)" in summary
    assert "no confirmed planet host within 15 arcsec" in summary
    assert "2 non-detection(s)" in summary

    payload = pl.json_safe_summary(dossier)
    text = json.dumps(payload)                        # must be JSON-serialisable as-is
    assert len(text) > 500
    assert payload["service"] == "alert_dossier" and payload["status"] == "ok"
    assert payload["mode"] == "alert"
    assert payload["alert"]["dia_source_id"] == 171369954921152518
    assert payload["time_normalisation"]["tai_minus_utc_s"] == pytest.approx(37.0, abs=1e-3)
    assert set(payload["services"]) == {"gaia_archive", "datalab", "exoplanet_archive", "mast"}
    assert payload["services"]["datalab"]["status"] == "empty" and payload["services"]["datalab"]["n_results"] == 1
    assert payload["services"]["exoplanet_archive"]["status"] == "empty"
    assert payload["services"]["exoplanet_archive"]["negative"] is True
    assert payload["services"]["gaia_archive"]["nearest"]["id"] == "123456789"
    assert payload["services"]["mast"]["by_collection"] == [["TESS", 1]]
    assert payload["negative_count"] == 2 and len(payload["negatives"]) == 2
    assert payload["negatives"][0]["completeness_note"] and "negative_id" not in payload["negatives"][0]
    assert payload["links"] == dossier["links"]
    assert payload["caveats"] == dossier["caveats"]
    assert payload["summary"] == summary
    # table rendering
    table = pl.dossier_table_markdown(dossier)
    assert "Gaia DR3 (gaiadr3.gaia_source)" in table and "NASA Exoplanet Archive (pscomppars)" in table
    assert "non-detection recorded as negative evidence (NEG-ALERT-0001)" in table


def test_assemble_dossier_position_mode_and_failed_service():
    ra, dec, radius = 150.0, 2.0, 20.0
    services = _synthetic_services(ra, dec, radius, gaia_rows=[], ls_rows=[], mast_rows=[])
    services[2] = pl.failed_service("exoplanet_archive", error="TAP timeout", radius_arcsec=radius, link=pl.nea_overview_url())
    for svc in services:
        if svc["status"] == "empty" and svc["service"] in pl.NEGATIVE_SERVICES:
            svc["negative"] = pl.negative_spec(svc["service"], radius)
    dossier = pl.assemble_dossier(pl.make_target(ra, dec, radius), services)
    assert dossier["mode"] == "position" and dossier["alert"] is None and dossier["time_normalisation"] is None
    assert dossier["counts"] == {"ok": 0, "empty": 3, "failed": 1, "total": 4}
    assert [n["service"] for n in dossier["negatives"]] == ["gaia_archive", "datalab"]
    # a failed service is never a negative record
    assert all(n["service"] != "exoplanet_archive" for n in dossier["negatives"])
    assert any("failed" in c and "NOT treated as non-detections" in c for c in dossier["caveats"])
    nq = {x["item"] for x in dossier["not_queried"]}
    assert {"solar_system_crossmatch", "alert_time_normalisation", "other_fink_alerts"} <= nq
    payload = pl.json_safe_summary(dossier)
    assert payload["alert"] is None and payload["time_normalisation"] is None
    assert payload["services"]["gaia_archive"]["negative"] is True
    assert payload["services"]["exoplanet_archive"]["status"] == "failed"
    assert "query failed" in payload["summary"]
    assert "no alert metadata" in payload["summary"]
    # failed service record for results.json carries no error text (keeps results deterministic)
    failed_result = pl.service_result(services[2])
    assert failed_result["status"] == "failed" and "error" not in failed_result
    assert "TAP timeout" not in json.dumps(failed_result)


def test_service_result_is_json_safe_and_keeps_mast_summary():
    ra, dec, radius = 137.3145254741, 1.2995094105, 15.0
    services = _synthetic_services(ra, dec, radius)
    res = pl.service_result(services[3])
    assert res["n_observations"] == 1
    assert res["by_collection"] == [["TESS", 1]]
    assert res["service_used"] == "Mast.Caom.Cone"
    assert res["examples"][0]["obs_id"] == "tess-s0008-1-4"
    assert json.dumps(res)
    gaia_res = pl.service_result(services[0])
    assert gaia_res["nearest"]["properties"]["ruwe"] == pytest.approx(0.9807)


def test_build_results_shape_is_deterministic():
    ra, dec, radius = 137.3145254741, 1.2995094105, 15.0
    alert = pl.parse_fink_alert(_synthetic_alert_rf(), source_tag="extragalactic_new_candidate")
    tn = _tn(alert["midpoint_mjd_tai"])
    services = _synthetic_services(ra, dec, radius)
    services[2]["negative_id"] = "NEG-ALERT-0001"
    dossier = pl.assemble_dossier(pl.make_target(ra, dec, radius), services, alert=alert, time_norm=tn)
    r1 = run._build_results(dossier, "run-a", ["fink_lsst", "astropy", "gaia_archive", "datalab", "exoplanet_archive", "mast", "fink_lsst"],
                            evidence_ids=["EV-ALERT-0001", "EV-ALERT-0002", "EV-ALERT-0003"])
    r2 = run._build_results(dossier, "run-b", ["mast", "astropy", "fink_lsst", "gaia_archive", "datalab", "exoplanet_archive"],
                            evidence_ids=["EV-ALERT-0001", "EV-ALERT-0002", "EV-ALERT-0003"])
    assert r1["verdict"] == "alert_dossier_built"
    assert r1["source_keys"] == ["astropy", "datalab", "exoplanet_archive", "fink_lsst", "gaia_archive", "mast"]   # deduplicated + sorted
    assert r1["evidence_ids"] == ["EV-ALERT-0001", "EV-ALERT-0002", "EV-ALERT-0003"]
    assert r1["alert"] == alert and r1["time_normalisation"] == tn
    assert set(r1["services"]) == {"gaia_archive", "datalab", "exoplanet_archive", "mast"}
    assert r1["n_negatives"] == len(r1["negatives"]) == 1
    assert "negative_id" not in r1["negatives"][0]          # ids live in the separate negative_ids list
    assert r1["negatives"][0]["service"] == "exoplanet_archive"
    assert r1["negative_ids"] == ["NEG-ALERT-0001"]
    assert r1["source_keys"] == sorted(r1["source_keys"])
    assert r1["artifacts"]["report"] == "report.md"
    # everything except the ignored run_id is identical between the two calls
    r1.pop("run_id"); r2.pop("run_id")
    assert json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True)
    # results.json carries no retrieval/generation timestamps; the only keys replay ignores are the
    # deterministic time-scale offsets (e.g. tai_minus_utc_s), which are identical on every replay anyway
    def keys(node):
        if isinstance(node, dict):
            for k, v in node.items():
                yield k
                yield from keys(v)
        elif isinstance(node, list):
            for v in node:
                yield from keys(v)
    all_keys = set(keys(r1))
    assert not [k for k in all_keys if any(s in k for s in ("retrieved_at", "generated_at", "timestamp", "elapsed"))]
    ignored = {k for k in all_keys if "_utc" in k}
    assert ignored <= {"tai_minus_utc_s", "tt_minus_utc_s", "tdb_minus_utc_s", "mjd_tai_minus_mjd_utc"}


def test_broker_gaia_annotation_note_and_mjd_range_text():
    alert = pl.parse_fink_alert(_synthetic_alert_rf())          # f:xm_gaiadr3_DR3Name = "Fail"
    services = _synthetic_services()
    gaia_ok, gaia_empty = services[0], dict(services[0], status="empty", nearest=None)
    note = run._broker_gaia_annotation_note(alert, gaia_ok)
    assert "'Fail'" in note and "independent Gaia DR3 cone search" in note and "123456789" in note
    assert "consistent with the empty Gaia DR3 cone search" in run._broker_gaia_annotation_note(alert, gaia_empty)
    assert run._broker_gaia_annotation_note(None, gaia_ok) == ""
    no_ann = dict(alert, broker_crossmatches={})
    assert run._broker_gaia_annotation_note(no_ann, gaia_ok) == ""
    assert run._mjd_range_text({"mjd_min": 58146.2327, "mjd_max": 58923.1878}) == "58146.2-58923.2"
    assert run._mjd_range_text({}) == "n/a"


# =========================================================================== HTTP API
class _FakeResponse:
    def __init__(self, payload: bytes = b"{}", status_code: int = 200, content_type: str = "application/json"):
        self.content = payload
        self.status_code = status_code
        self.headers = {"content-type": content_type}
        self.text = payload.decode("utf-8", errors="replace")
        self.ok = 200 <= status_code < 400
        self.url = "https://example.invalid/fake"
        self.request_url = self.url
        self.retrieved_at = "2026-12-21T00:00:00Z"
        self.from_cache = False
        self.stale_reason = None
        self.content_type = content_type


@pytest.fixture
def api_server(monkeypatch):
    """Start the real HTTP handler on an ephemeral port with the four archive queries patched."""
    ra0, dec0 = 150.0, 2.0
    gaia_rows = [_gaia_row(ra0 + 0.00002, dec0, source_id=999000111)]
    ls_rows = [
        _ls_row(ra0 + 0.00003, dec0 + 0.00002, ls_id=777000111),
        _ls_row(ra0 + 0.01, dec0, ls_id=777000222, type="EXP"),          # 36 arcsec away -> outside the cone
    ]
    mast_payload = {
        "status": "COMPLETE",
        "fields": [{"name": "obs_id"}, {"name": "obs_collection"}],
        "data": [
            {"obs_id": "tess-s0001", "obs_collection": "TESS", "instrument_name": "Photometer", "target_name": "TESS FFI",
             "t_exptime": 1425.6, "proposal_id": "N/A", "dataproduct_type": "image", "s_ra": ra0 + 0.2, "s_dec": dec0,
             "t_min": 58000.0, "t_max": 58027.0},
            {"obs_id": "hst-1", "obs_collection": "HST", "instrument_name": "ACS", "target_name": "ANY", "t_exptime": 600.0,
             "proposal_id": "1234", "dataproduct_type": "image", "s_ra": ra0, "s_dec": dec0, "t_min": 59000.0, "t_max": 59000.1},
        ],
    }
    calls = {"gaia": 0, "datalab": 0, "nea": 0, "mast": 0}

    def fake_gaia(client, adql, **kw):
        calls["gaia"] += 1
        assert "gaiadr3.gaia_source" in adql and "CIRCLE('ICRS', 150.0000000, 2.0000000" in adql
        return gaia_rows, _FakeResponse()

    def fake_datalab(client, adql, **kw):
        calls["datalab"] += 1
        assert "ls_dr10.tractor" in adql and "ra between" in adql
        return ls_rows, _FakeResponse(b"<VOTABLE/>", content_type="application/x-votable+xml")

    def fake_nea(client, adql, **kw):
        calls["nea"] += 1
        assert "pscomppars" in adql
        return [], _FakeResponse(b"[]")

    def fake_mast(client, request, **kw):
        calls["mast"] += 1
        assert request["service"] == "Mast.Caom.Cone"
        return mast_payload, _FakeResponse()

    monkeypatch.setattr(run, "HttpClient", lambda *a, **kw: object())
    monkeypatch.setattr(run.cm, "gaia_tap", fake_gaia)
    monkeypatch.setattr(run.cm, "datalab_tap", fake_datalab)
    monkeypatch.setattr(run.cm, "exoplanet_archive_tap", fake_nea)
    monkeypatch.setattr(run.cm, "mast_query", fake_mast)

    server = run.make_server(0, quiet=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        yield {"base": base, "calls": calls, "ra": ra0, "dec": dec0, "port": server.server_address[1]}
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def _get_json(url: str) -> tuple[int, dict]:
    req = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def test_api_server_uses_ephemeral_port(api_server):
    assert api_server["port"] != 0
    assert api_server["port"] != 80


def test_api_health(api_server):
    status, payload = _get_json(api_server["base"] + "/health")
    assert status == 200
    assert payload["status"] == "ok"
    assert payload["service"] == "alert_dossier"
    assert "/dossier?ra=<deg>&dec=<deg>&radius=<arcsec>" in payload["endpoints"]
    assert api_server["calls"] == {"gaia": 0, "datalab": 0, "nea": 0, "mast": 0}


def test_api_dossier_ok(api_server):
    url = f"{api_server['base']}/dossier?ra={api_server['ra']}&dec={api_server['dec']}&radius=15"
    status, payload = _get_json(url)
    assert status == 200
    assert payload["service"] == "alert_dossier" and payload["status"] == "ok"
    assert payload["mode"] == "position"
    assert payload["alert"] is None and payload["time_normalisation"] is None
    assert payload["target"]["ra"] == 150.0 and payload["target"]["dec"] == 2.0 and payload["target"]["radius_arcsec"] == 15.0
    assert set(payload["services"]) == {"gaia_archive", "datalab", "exoplanet_archive", "mast"}
    gaia = payload["services"]["gaia_archive"]
    assert gaia["status"] == "ok" and gaia["n_results"] == 1 and gaia["n_matches"] == 1
    assert gaia["nearest"]["id"] == "999000111"
    assert gaia["nearest"]["separation_arcsec"] == pytest.approx(0.072, abs=2e-3)
    ls = payload["services"]["datalab"]
    assert ls["status"] == "ok" and ls["n_results"] == 2 and ls["n_matches"] == 1
    assert ls["nearest"]["id"] == "777000111"
    assert ls["link"] == "https://www.legacysurvey.org/viewer?ra=150.0000300&dec=2.0000200&layer=ls-dr10"
    nea = payload["services"]["exoplanet_archive"]
    assert nea["status"] == "empty" and nea["negative"] is True
    assert "exoplanet host star" in nea["negative_question"] and nea["negative_completeness_note"]
    mast = payload["services"]["mast"]
    assert mast["status"] == "ok" and mast["n_results"] == 2 and mast["n_matches"] == 2
    assert mast["by_collection"] == [["HST", 1], ["TESS", 1]]
    assert mast["nearest"]["id"] == "hst-1"
    # summary + links + caveats + negatives, the same as the pipeline would produce for a CLI run
    assert payload["service_counts"] == {"ok": 3, "empty": 1, "failed": 0, "total": 4}
    assert payload["negative_count"] == 1 and len(payload["negatives"]) == 1
    assert payload["negatives"][0]["service"] == "exoplanet_archive"
    assert "15 arcsec" in payload["negatives"][0]["question"]
    assert payload["links"]["fink_portal"] == "https://lsst.fink-portal.org/"
    assert payload["links"]["legacysurvey_viewer"] == "https://www.legacysurvey.org/viewer?ra=150.0000000&dec=2.0000000&layer=ls-dr10"
    assert payload["links"]["gaia_archive"] == "https://gea.esac.esa.int/archive/"
    assert payload["links"]["mast_portal"] == "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html"
    assert payload["links"]["nea_overview"] == "https://exoplanetarchive.ipac.caltech.edu/"
    caveats = " ".join(payload["caveats"])
    assert "probabilistic" in caveats and "no classification or discovery claim" in caveats
    assert "Position-only mode" in caveats
    assert any(x["item"] == "solar_system_crossmatch" for x in payload["not_queried"])
    assert "Position dossier for RA 150.000000, Dec +2.000000 (ICRS), 15 arcsec cone (no alert metadata)." in payload["summary"]
    assert "Gaia DR3: 1 source(s) within 15 arcsec, nearest source_id 999000111" in payload["summary"]
    assert "MAST: 2 observation(s) overlap the 15 arcsec cone (HST 1, TESS 1)" in payload["summary"]
    assert api_server["calls"] == {"gaia": 1, "datalab": 1, "nea": 1, "mast": 1}


def test_api_dossier_default_radius(api_server):
    status, payload = _get_json(f"{api_server['base']}/dossier?ra={api_server['ra']}&dec={api_server['dec']}")
    assert status == 200
    assert payload["target"]["radius_arcsec"] == pl.DEFAULT_RADIUS_ARCSEC == 15.0


@pytest.mark.parametrize("query", [
    "",                                              # missing ra and dec
    "ra=150",                                        # missing dec
    "dec=2",                                         # missing ra
    "ra=&dec=2",                                     # empty ra
    "ra=abc&dec=2",                                  # non-numeric ra
    "ra=150&dec=xyz",                                # non-numeric dec
    "ra=360&dec=2",                                  # ra out of range
    "ra=-1&dec=2",                                   # ra out of range
    "ra=150&dec=95",                                 # dec out of range
    "ra=150&dec=-91",                                # dec out of range
    "ra=nan&dec=2",                                  # non-finite
    "ra=150&dec=2&radius=0",                         # radius too small
    "ra=150&dec=2&radius=-5",                        # negative radius
    "ra=150&dec=2&radius=500",                       # radius above the cap
    "ra=150&dec=2&radius=abc",                       # non-numeric radius
    "ra=150&dec=2&radius=",                          # empty radius
])
def test_api_dossier_bad_params_return_400(api_server, query):
    status, payload = _get_json(f"{api_server['base']}/dossier?{query}")
    assert status == 400, (query, payload)
    assert payload["status"] == "error" and payload["error"]
    # bad parameters never reach the archive queries
    assert api_server["calls"] == {"gaia": 0, "datalab": 0, "nea": 0, "mast": 0}


def test_api_unknown_path_returns_404(api_server):
    status, payload = _get_json(api_server["base"] + "/nope")
    assert status == 404
    assert payload["status"] == "error" and "unknown path" in payload["error"]


def test_api_builder_failure_returns_502():
    def boom(ra, dec, radius):
        raise RuntimeError("upstream archive unavailable")

    server = run.make_server(0, quiet=True, builder=boom)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        status, payload = _get_json(f"http://127.0.0.1:{server.server_address[1]}/dossier?ra=10&dec=20&radius=15")
        assert status == 502
        assert payload["status"] == "error" and "upstream archive unavailable" in payload["error"]
        status_h, payload_h = _get_json(f"http://127.0.0.1:{server.server_address[1]}/health")
        assert status_h == 200 and payload_h["status"] == "ok"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


# =========================================================================== optional cached real data
def test_parse_cached_real_fink_alert_if_present():
    hits = sorted(glob.glob(str(ROOT / "data" / "cache" / "alert_dossier" / "fink_tag_*_n1.bin")))
    if not hits:
        pytest.skip("no cached real Fink alert available")
    payload = json.loads(Path(hits[0]).read_bytes().decode("utf-8"))
    alert = pl.parse_alert_document(payload)
    assert isinstance(alert["dia_object_id"], int) and alert["dia_object_id"] > 0
    assert isinstance(alert["dia_source_id"], int) and alert["dia_source_id"] > 0
    assert 0.0 <= alert["ra"] < 360.0 and -90.0 <= alert["dec"] <= 90.0
    assert alert["midpoint_mjd_tai"] > 60000.0            # Rubin-era alert (2025+)
    assert alert["band"] in ("u", "g", "r", "i", "z", "y")
    assert alert["psf_flux_njy"] is not None and alert["psf_ab_mag"] is not None
    assert alert["snr"] is not None and alert["snr"] > 0
    assert alert["field_keys"]["ra"] is not None and ":" in (alert["field_keys"]["ra"] or "")
    assert alert["classifiers"]                              # Fink f:clf_* fields parsed
    tn = pl.normalise_alert_time(alert["midpoint_mjd_tai"])
    assert tn["tai_minus_utc_s"] == pytest.approx(37.0, abs=1e-3)
    assert tn["utc_jd"] < tn["tai_jd"] < tn["tdb_jd"]


def test_latest_real_run_results_if_present():
    hits = sorted(glob.glob(str(ROOT / "runs" / "alert_dossier" / "*" / "results.json")))
    if not hits:
        pytest.skip("no alert_dossier run available")
    results = json.loads(Path(hits[-1]).read_text(encoding="utf-8"))
    assert results["project"] == "alert_dossier"
    assert results["verdict"] == "alert_dossier_built"
    assert set(results["services"]) == {"gaia_archive", "datalab", "exoplanet_archive", "mast"}
    for name, svc in results["services"].items():
        assert svc["status"] in ("ok", "empty", "failed"), name
        if svc["status"] == "empty":
            assert svc["negative"] is True and svc["negative_id"]
        if svc["status"] == "ok" and name != "mast":
            assert svc["nearest"]["separation_arcsec"] <= svc["radius_arcsec"] + 1e-6
    assert results["n_negatives"] == len(results["negatives"]) == len(results["negative_ids"])
    assert results["links"]["fink_portal"] == "https://lsst.fink-portal.org/"
    if results["mode"] in ("alert", "alert-json"):
        assert results["alert"]["dia_source_id"] > 0
        tn = results["time_normalisation"]
        assert tn["tai_minus_utc_s"] == pytest.approx(37.0, abs=1e-3)
        assert tn["utc_jd"] < tn["tai_jd"] < tn["tdb_jd"]
    assert all("error" not in svc for svc in results["services"].values())
