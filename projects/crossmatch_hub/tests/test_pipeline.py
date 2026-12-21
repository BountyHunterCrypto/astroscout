"""Unit tests for the AstroScout crossmatch hub.

Everything here runs without network access: coordinate/separation math, link
builders, synthetic catalogue matching, dossier assembly, archive parsers, the
generic ledger extractor/renderer, CLI argument parsing and failure-evidence
recording are all tested with synthetic or mocked data.  One optional test reads
the cached real demo results when present.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("crossmatch_hub_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["crossmatch_hub_pipeline"] = pl
_spec.loader.exec_module(pl)
# hub run.py does `import pipeline as pl`; make sure it resolves to THIS project's pipeline even when
# the whole test-suite runs in one process after another project's tests registered a 'pipeline' module
sys.modules["pipeline"] = pl
sys.modules.pop("run", None)
import run as hub  # noqa: E402
from astroscout_core import EvidenceStore, HttpResponse  # noqa: E402

WASP_RA, WASP_DEC = 217.3266477, -3.4444994
GAIA_RA, GAIA_DEC = 217.32664509187305, -3.4444993012145813
EROS_RA, EROS_DEC = 276.377125, -25.0783611


# =========================================================================== coordinate & radius helpers
def test_separation_math_basic_and_cos_dec():
    assert pl.sep_arcsec(10.0, 20.0, 10.0, 20.0) == pytest.approx(0.0, abs=1e-9)
    # 1 arcsec of RA at the equator is 1 arcsec on the sky
    assert pl.sep_arcsec(10.0, 0.0, 10.0 + 1.0 / 3600.0, 0.0) == pytest.approx(1.0, rel=1e-3)
    # at Dec = 60 deg the same RA offset is only 0.5 arcsec
    assert pl.sep_arcsec(10.0, 60.0, 10.0 + 1.0 / 3600.0, 60.0) == pytest.approx(0.5, rel=5e-3)
    # 1 deg in Dec is 3600 arcsec
    assert pl.sep_arcsec(0.0, 0.0, 0.0, 1.0) == pytest.approx(3600.0, rel=1e-6)
    # symmetric
    a = pl.sep_arcsec(WASP_RA, WASP_DEC, GAIA_RA, GAIA_DEC)
    b = pl.sep_arcsec(GAIA_RA, GAIA_DEC, WASP_RA, WASP_DEC)
    assert a == pytest.approx(b, rel=1e-9)
    # WASP-39 archive position vs its Gaia DR3 counterpart is ~0.0094 arcsec
    assert a == pytest.approx(0.0094, abs=0.001)
    # unusable input
    assert pl.sep_arcsec(None, 1.0, 2.0, 3.0) is None
    assert pl.sep_arcsec("x", 1.0, 2.0, 3.0) is None


def test_separation_matches_astropy_skycoord():
    skycoord = pytest.importorskip("astropy.coordinates")
    import astropy.units as u

    c1 = skycoord.SkyCoord(WASP_RA * u.deg, WASP_DEC * u.deg)
    c2 = skycoord.SkyCoord(EROS_RA * u.deg, EROS_DEC * u.deg)
    expected = c1.separation(c2).arcsec
    assert pl.sep_arcsec(WASP_RA, WASP_DEC, EROS_RA, EROS_DEC) == pytest.approx(expected, rel=1e-6)


def test_coordinate_formatting():
    assert pl.format_ra_hms(WASP_RA) == "14h29m18.40s"
    assert pl.format_dec_dms(WASP_DEC) == "-03d26m40.2s"
    assert pl.format_sexagesimal(WASP_RA, WASP_DEC) == "14:29:18.40 -03:26:40.2"
    assert pl.format_dec_dms(0.0) == "+00d00m00.0s"
    assert pl.format_dec_dms(25.0783611) == "+25d04m42.1s"
    assert pl.format_ra_hms(276.377125) == "18h25m30.51s"
    # RA wraps at 360 deg -> 0h
    assert pl.format_ra_hms(359.999999) == "00h00m00.00s"
    assert "217.326648" in pl.format_coords(WASP_RA, WASP_DEC)
    assert pl.format_sep(0.0094) == "0.01"
    assert pl.format_sep(None) == "n/a"


def test_radius_clamping_and_service_radii():
    assert pl.clamp_radius(None) == pl.DEFAULT_RADIUS_ARCSEC
    assert pl.clamp_radius(-5) == pl.DEFAULT_RADIUS_ARCSEC
    assert pl.clamp_radius(0.01) == pl.MIN_RADIUS_ARCSEC
    assert pl.clamp_radius(1000) == pl.MAX_RADIUS_ARCSEC
    assert pl.clamp_radius("30") == 30.0
    assert pl.gaia_radius_arcsec(20.0) == 20.0
    assert pl.gaia_radius_arcsec(60.0) == pl.GAIA_MAX_RADIUS_ARCSEC
    assert pl.fink_radius_arcsec(5.0) == pl.FINK_MIN_RADIUS_ARCSEC
    assert pl.fink_radius_arcsec(90.0) == 90.0
    assert pl.fink_radius_arcsec(99999.0) == pl.FINK_MAX_RADIUS_ARCSEC


def test_box_bounds_contains_cone_and_handles_wrap():
    b = pl.box_bounds(WASP_RA, WASP_DEC, 20.0)
    assert b["radius_deg"] == pytest.approx(20.0 / 3600.0)
    assert b["ra_margin_deg"] == pytest.approx((20.0 / 3600.0) / __import__("math").cos(__import__("math").radians(WASP_DEC)))
    assert b["ra_segments"] == [(b["ra_lo"], b["ra_hi"])]
    assert b["dec_lo"] == pytest.approx(WASP_DEC - 20.0 / 3600.0)
    assert b["dec_hi"] == pytest.approx(WASP_DEC + 20.0 / 3600.0)
    assert b["ra_wraps"] is False
    # a cone edge point is inside the box
    edge_dec = WASP_DEC + 20.0 / 3600.0
    assert b["dec_lo"] <= edge_dec <= b["dec_hi"]

    wrap = pl.box_bounds(0.001, 0.0, 20.0)
    assert wrap["ra_wraps"] is True
    assert len(wrap["ra_segments"]) == 2
    assert wrap["ra_segments"][0][0] == 0.0
    assert wrap["ra_segments"][1][1] == 360.0

    pole = pl.box_bounds(10.0, 89.999, 60.0)
    assert pole["dec_hi"] == 90.0
    assert pole["ra_margin_deg"] <= 180.0


# =========================================================================== link builders
def test_link_builders():
    assert pl.nea_overview_url("WASP-39 b") == "https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b"
    assert pl.gaia_archive_url() == "https://gea.esac.esa.int/archive/"
    assert pl.vizier_hip_url() == "https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2"
    assert pl.vizier_hip_url(1234) == "https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2&HIP=1234"
    assert pl.legacysurvey_viewer_url(WASP_RA, WASP_DEC) == (
        "https://www.legacysurvey.org/viewer?ra=217.3266477&dec=-3.4444994&layer=ls-dr10&zoom=15")
    assert pl.fink_portal_url() == "https://lsst.fink-portal.org/"
    assert pl.sbdb_url("433 Eros") == "https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=433%20Eros"
    assert pl.mpc_url("433") == "https://www.minorplanetcenter.net/db_search/show_object?object_id=433"
    assert pl.mast_portal_url() == "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html"
    assert pl.horizons_url() == "https://ssd.jpl.nasa.gov/horizons/"
    assert pl.desi_dr1_url() == "https://data.desi.lbl.gov/public/dr1/"
    assert all(u.startswith("https://") for u in (
        pl.nea_overview_url("x"), pl.gaia_archive_url(), pl.vizier_hip_url(), pl.legacysurvey_viewer_url(1, 2),
        pl.fink_portal_url(), pl.sbdb_url("x"), pl.mpc_url("x"), pl.mast_portal_url(), pl.horizons_url(), pl.desi_dr1_url()))


# =========================================================================== matching & service records
def _synthetic_catalogue():
    """Three sources at 0, 5 and 25 arcsec north of the origin, plus one unusable row."""
    return [
        {"id": "near", "ra": 10.0, "dec": 5.0 / 3600.0, "mag": 15.0, "type": "PSF"},
        {"id": "far", "ra": 10.0, "dec": 25.0 / 3600.0, "mag": 18.0, "type": "REX"},
        {"id": "exact", "ra": 10.0, "dec": 0.0, "mag": 12.0, "type": "PSF"},
        {"id": "bad", "ra": None, "dec": 0.0, "mag": 20.0, "type": "PSF"},
    ]


def test_match_records_filters_sorts_and_links():
    rows = _synthetic_catalogue()
    m = pl.match_records(rows, 10.0, 0.0, id_field="id", props_fields=("mag", "type"), radius_arcsec=20.0,
                         link_fn=lambda x: f"https://example.test/{x['id']}")
    assert [x["id"] for x in m] == ["exact", "near"]
    assert m[0]["separation_arcsec"] == pytest.approx(0.0, abs=1e-6)
    assert m[1]["separation_arcsec"] == pytest.approx(5.0, abs=1e-2)
    assert m[0]["properties"] == {"mag": 12.0, "type": "PSF"}
    assert m[0]["link"] == "https://example.test/exact"
    assert m[0]["name"] == "exact"

    # max_matches caps the list but not the ordering
    top1 = pl.match_records(rows, 10.0, 0.0, id_field="id", props_fields=("mag",), radius_arcsec=20.0, max_matches=1)
    assert [x["id"] for x in top1] == ["exact"]

    # without a radius cut the 25 arcsec source is included and sorted last
    allm = pl.match_records(rows, 10.0, 0.0, id_field="id", props_fields=("mag",), radius_arcsec=None)
    assert [x["id"] for x in allm] == ["exact", "near", "far"]
    assert allm[-1]["separation_arcsec"] == pytest.approx(25.0, abs=1e-2)

    # name_field gives a separate display name
    named = pl.match_records([{"id": "1", "name": "Ceres", "ra": 10.0, "dec": 0.0}], 10.0, 0.0, id_field="id",
                             props_fields=(), name_field="name")
    assert named[0]["id"] == "1" and named[0]["name"] == "Ceres"


def test_build_cone_service_statuses_and_counts():
    rows = _synthetic_catalogue()
    svc = pl.build_cone_service(service="gaia_archive", records=rows, ra=10.0, dec=0.0, radius_arcsec=20.0, id_field="id",
                                props_fields=("mag", "type"), base_link=pl.gaia_archive_url(),
                                link_fn=lambda m: f"https://example.test/{m['id']}")
    assert svc["status"] == "ok"
    assert svc["n_results"] == 4 and svc["n_matches"] == 2
    assert svc["nearest"]["id"] == "exact"
    assert svc["link"] == "https://example.test/exact"
    assert svc["radius_arcsec"] == 20.0
    assert svc["evidence_ids"] == []
    assert svc["source_key"] == "gaia_archive"

    empty = pl.build_cone_service(service="hip2_catalog", records=[], ra=10.0, dec=0.0, radius_arcsec=20.0,
                                  id_field="HIP", props_fields=("Hpmag",), base_link=pl.vizier_hip_url())
    assert empty["status"] == "empty" and empty["n_results"] == 0 and empty["nearest"] is None
    assert empty["link"] == pl.vizier_hip_url()

    # cone centre 2 arcsec east of the origin with a 1 arcsec radius: all synthetic rows are outside
    outside = pl.build_cone_service(service="datalab", records=rows, ra=10.0 + 2.0 / 3600.0, dec=0.0, radius_arcsec=1.0,
                                    id_field="id", props_fields=("mag",), base_link="https://example.test/viewer")
    assert outside["status"] == "empty" and outside["n_results"] == 4 and outside["n_matches"] == 0
    assert outside["link"] == "https://example.test/viewer"

    failed = pl.failed_service("mast", error="timeout", link="https://example.test/mast")
    assert failed["status"] == "failed" and failed["error"] == "timeout" and failed["nearest"] is None
    nq = pl.not_queried_service("desi", notes=pl.DESI_NOT_QUERIED_NOTE, link=pl.desi_dr1_url())
    assert nq["status"] == "not_queried" and "spectroscopic" in nq["notes"]
    assert pl.SERVICE_LABELS["desi"] == "DESI DR1"


def test_normalise_fink_rows_prefixed_and_plain():
    rows = [
        {"r:diaObjectId": 12345, "r:ra": 150.0, "r:dec": 2.0, "r:band": "r", "r:psfFlux": 1000.5, "r:midpointMjdTai": 61000.2,
         "f:main_label_classifier": 1, "f:is_sso": False},
        {"oid": "abc", "ra": 150.001, "dec": 2.001, "mag": 19.5},
        {"no_ra": True},
    ]
    norm = pl.normalise_fink_rows(rows)
    assert len(norm) == 3
    assert norm[0]["id"] == "12345" and norm[0]["ra"] == 150.0
    assert norm[0]["properties"]["band"] == "r"
    assert norm[0]["properties"]["psfFlux"] == 1000.5
    assert norm[0]["properties"]["classifier"] == 1
    assert norm[1]["id"] == "abc" and norm[1]["properties"]["mag"] == 19.5
    m = pl.match_records(norm, 150.0, 2.0, id_field="id", props_fields=None, radius_arcsec=60.0)
    assert [x["id"] for x in m] == ["12345", "abc"]
    assert m[1]["separation_arcsec"] > 4.0


def test_summarise_mast_counts_and_nearest():
    rows = [
        {"obs_id": "tess-1", "obs_collection": "TESS", "s_ra": 217.32665, "s_dec": -3.44450, "instrument_name": "Photometer", "t_exptime": 120.0},
        {"obs_id": "tess-1", "obs_collection": "TESS", "s_ra": 217.32665, "s_dec": -3.44450, "instrument_name": "Photometer", "t_exptime": 120.0},
        {"obs_id": "hst-1", "obs_collection": "HST", "s_ra": 217.32666, "s_dec": -3.44451, "instrument_name": "WFC3", "t_exptime": 900.0},
        {"obs_id": "hst-2", "obs_collection": "HST", "s_ra": 217.32670, "s_dec": -3.44440, "instrument_name": "STIS", "t_exptime": 600.0},
        {"obs_id": "jwst-1", "obs_collection": "JWST", "s_ra": 217.32660, "s_dec": -3.44460, "instrument_name": "NIRSpec", "t_exptime": 1200.0},
        {"obs_id": "unknown-pos", "obs_collection": "GALEX", "s_ra": None, "s_dec": None},
    ]
    s = pl.summarise_mast(rows, WASP_RA, WASP_DEC)
    assert s["n_observations"] == 6 and s["n_collections"] == 4
    assert s["by_collection"][0] == ["HST", 2] and s["by_collection"][1] == ["TESS", 2]
    assert dict(s["by_collection"])["JWST"] == 1 and dict(s["by_collection"])["GALEX"] == 1
    assert s["nearest"]["obs_id"] in {"tess-1", "jwst-1", "hst-1"}
    assert s["nearest"]["separation_arcsec"] is not None and s["nearest"]["separation_arcsec"] < 0.1
    ids = [e["obs_id"] for e in s["examples"]]
    assert len(ids) == len(set(ids))  # duplicate obs_id collapsed
    assert "unknown-pos" not in ids[:3]  # rows without position sort last
    assert pl.summarise_mast([], 0.0, 0.0) == {"n_observations": 0, "n_collections": 0, "by_collection": [], "nearest": None, "examples": []}
    records, fields = pl.parse_mast_cone({"fields": [{"name": "obs_id"}, {"name": "s_ra"}], "data": [{"obs_id": "a", "s_ra": 1.0}]})
    assert fields == ["obs_id", "s_ra"] and records == [{"obs_id": "a", "s_ra": 1.0}]
    assert pl.parse_mast_cone(None) == ([], [])


def test_sbdb_mpc_horizons_and_fink_sso_parsers():
    payload = {
        "object": {"des": "433", "shortname": "433 Eros", "fullname": "433 Eros (A898 PA)", "kind": "an",
                   "orbit_class": {"name": "Amor", "code": "AMO"}, "neo": True, "pha": False, "orbit_id": "659"},
        "orbit": {"epoch": "2461200.5", "elements": [{"name": "e", "value": "0.223"}, {"name": "a", "value": "1.46"},
                                                     {"name": "i", "value": "10.8"}, {"name": "per", "value": "643"}]},
        "phys_par": [{"name": "H", "value": "10.40"}, {"name": "diameter", "value": "16.84"}, {"name": "albedo", "value": "0.25"},
                     {"name": "rot_per", "value": "5.27"}, {"name": "spec_B", "value": "S"}],
    }
    s = pl.parse_sbdb_summary(payload)
    assert s["designation"] == "433" and s["shortname"] == "433 Eros" and s["orbit_class"] == "Amor"
    assert s["neo"] is True and s["pha"] is False
    assert s["elements"]["a"] == "1.46" and s["physical"]["H"] == "10.40" and s["physical"]["diameter"] == "16.84"
    assert pl.parse_sbdb_summary(None)["designation"] is None

    line1 = "00433         A1893 10 29.4132  06 08 59.32 +53 39 04.2                 HA053802"
    line2 = "00433        0C2026 09 19.03879215 11 44.232-24 08 04.16         13.74oVES080W68"
    mpc = pl.parse_mpc_summary([line1, line2])
    assert mpc["n_observations"] == 2
    assert mpc["first_date"] == "1893 10 29.4132" and mpc["last_date"] == "2026 09 19.038792"
    assert mpc["first_observatory"] == "802" and mpc["last_observatory"] == "W68"
    assert len(mpc["excerpt_lines"]) == 2
    assert pl.parse_mpc_summary([])["n_observations"] == 0

    ra, dec = pl.horizons_position_deg({"R.A._(ICRF)": "18 25 30.51", "DEC__(ICRF)": "-25 04 42.1"})
    assert ra == pytest.approx(EROS_RA, abs=1e-5)
    assert dec == pytest.approx(EROS_DEC, abs=1e-5)
    assert pl.horizons_position_deg({"R.A._(ICRF)": "bad", "DEC__(ICRF)": "bad"}) == (None, None)
    assert pl.horizons_position_deg(None) == (None, None)
    hrows = [
        {"Date__(UT)__HR:MN": "2026-Dec-01 00:00", "R.A._(ICRF)": "18 25 30.51", "DEC__(ICRF)": "-25 04 42.1",
         "delta": "2.58689075145468", "deldot": "9.8973961", "S-T-O": "14.8585"},
        {"Date__(UT)__HR:MN": "2026-Dec-02 00:00", "R.A._(ICRF)": "18 28 06.03", "DEC__(ICRF)": "-25 00 06.2",
         "delta": "2.59256479088301", "deldot": "9.7507988", "S-T-O": "14.6324"},
    ]
    norm = pl.normalise_horizons_rows(hrows)
    assert len(norm) == 2
    assert norm[0]["properties"]["delta_au"] == pytest.approx(2.58689, abs=1e-4)
    assert norm[0]["properties"]["sto_angle_deg"] == pytest.approx(14.8585, abs=1e-3)
    assert norm[1]["properties"]["date_ut"] == "2026-Dec-02 00:00"
    # Eros moves ~0.59 deg/day on the sky at this epoch (2.6 deg in RA, foreshortened by cos(dec) ~ 0.9)
    sep = pl.sep_arcsec(norm[0]["ra"], norm[0]["dec"], norm[1]["ra"], norm[1]["dec"])
    assert sep == pytest.approx(2131.5, abs=15.0)

    fs = pl.summarise_fink_sso([
        {"r:midpointMjdTai": 61000.1, "r:band": "r"},
        {"r:midpointMjdTai": 61005.5, "r:band": "g"},
        {"r:midpointMjdTai": 61002.0, "r:band": "r"},
    ])
    assert fs["n_detections"] == 3 and fs["mjd_min"] == 61000.1 and fs["mjd_max"] == 61005.5 and fs["bands"] == ["g", "r"]
    assert pl.summarise_fink_sso([])["n_detections"] == 0


# =========================================================================== dossier assembly
def _exoplanet_dossier():
    nea_rows = [{"pl_name": "WASP-39 b", "hostname": "WASP-39", "ra": WASP_RA, "dec": WASP_DEC, "pl_orbper": 4.0552941,
                 "pl_trandep": 2.34348052, "pl_trandur": 2.8032, "pl_rade": 14.336311, "discoverymethod": "Transit", "sy_vmag": 12.095}]
    gaia_rows = [{"source_id": 3643098875168270592, "ra": GAIA_RA, "dec": GAIA_DEC, "parallax": 4.643, "parallax_error": 0.014,
                  "pmra": -19.04, "pmdec": 0.437, "ruwe": 1.059, "phot_g_mean_mag": 11.881, "bp_rp": 0.964}]
    ls_rows = [{"ls_id": 10995442468783549, "ra": 217.326645, "dec": -3.444499, "type": "PSF", "mag_r": 12.01, "mag_g": 12.6,
                "mag_i": 11.8, "mag_z": 11.6, "ref_cat": "GE", "brickname": "2174m035"}]
    mast_rows = [
        {"obs_id": "hst-1", "obs_collection": "HST", "s_ra": 217.32666, "s_dec": -3.44451, "instrument_name": "WFC3", "t_exptime": 900.0, "target_name": "WASP-39"},
        {"obs_id": "jwst-1", "obs_collection": "JWST", "s_ra": 217.32660, "s_dec": -3.44460, "instrument_name": "NIRSpec", "t_exptime": 1200.0, "target_name": "WASP-39"},
        {"obs_id": "tess-1", "obs_collection": "TESS", "s_ra": 217.32665, "s_dec": -3.44450, "instrument_name": "Photometer", "t_exptime": 120.0, "target_name": "TESS FFI"},
    ]
    services = [
        pl.build_cone_service(service="exoplanet_archive", records=nea_rows, ra=WASP_RA, dec=WASP_DEC, radius_arcsec=20.0,
                              id_field="pl_name", props_fields=("hostname", "pl_orbper", "pl_trandep", "pl_rade"),
                              link_fn=lambda m: pl.nea_overview_url(m["id"]), base_link="https://exoplanetarchive.ipac.caltech.edu/"),
        pl.build_cone_service(service="gaia_archive", records=gaia_rows, ra=WASP_RA, dec=WASP_DEC, radius_arcsec=20.0,
                              id_field="source_id", props_fields=("phot_g_mean_mag", "ruwe", "parallax"), base_link=pl.gaia_archive_url()),
        pl.empty_service("hip2_catalog", radius_arcsec=20.0, link=pl.vizier_hip_url(), query={"-source": "I/311/hip2"}),
        pl.build_cone_service(service="datalab", records=ls_rows, ra=WASP_RA, dec=WASP_DEC, radius_arcsec=20.0, id_field="ls_id",
                              props_fields=("type", "mag_r", "mag_g", "ref_cat"), base_link=pl.legacysurvey_viewer_url(WASP_RA, WASP_DEC),
                              link_fn=lambda m: pl.legacysurvey_viewer_url(m["ra"], m["dec"])),
        pl.empty_service("fink_lsst", radius_arcsec=60.0, link=pl.fink_portal_url()),
        pl.build_cone_service(service="mast", records=mast_rows, ra=WASP_RA, dec=WASP_DEC, radius_arcsec=20.0, id_field="obs_id",
                              ra_field="s_ra", dec_field="s_dec", props_fields=("obs_collection", "instrument_name"),
                              base_link=pl.mast_portal_url(), extra={"mast": pl.summarise_mast(mast_rows, WASP_RA, WASP_DEC)}),
        pl.not_queried_service("desi", notes=pl.DESI_NOT_QUERIED_NOTE, link=pl.desi_dr1_url()),
    ]
    target = {"name": "WASP-39 b", "host": "WASP-39", "kind": "exoplanet_host", "ra": WASP_RA, "dec": WASP_DEC, "radius_arcsec": 20.0}
    return pl.assemble_dossier(target, services)


def test_assemble_dossier_exoplanet_counts_order_and_table():
    d = _exoplanet_dossier()
    assert d["counts"] == {"ok": 4, "empty": 2, "failed": 0, "not_queried": 1, "total": 7}
    assert [s["service"] for s in d["services"]] == [
        "exoplanet_archive", "gaia_archive", "hip2_catalog", "datalab", "fink_lsst", "mast", "desi"]
    assert [m["service"] for m in d["nearest_matches"]] == ["exoplanet_archive", "gaia_archive", "datalab", "mast"]
    table = pl.dossier_table_markdown(d)
    assert "WASP-39 b" in table and "Gaia DR3" in table and "DESI DR1" in table
    assert "not_queried" in table and "empty" in table and "ok" in table
    assert "Hipparcos-2" in table
    gaia = next(s for s in d["services"] if s["service"] == "gaia_archive")
    assert gaia["nearest"]["separation_arcsec"] < 0.05
    assert "phot_g_mean_mag=11.88" in pl.service_property_line(gaia)
    nea = next(s for s in d["services"] if s["service"] == "exoplanet_archive")
    assert nea["link"] == "https://exoplanetarchive.ipac.caltech.edu/overview/WASP-39%20b"
    mast = next(s for s in d["services"] if s["service"] == "mast")
    assert "HST 1" in pl.service_property_line(mast) and mast["n_results"] == 3

    notes = "\n".join(pl.cross_archive_notes(d))
    assert "consistent with being the same host star" in notes
    assert "Gaia DR3 and Legacy Survey DR10 agree" in notes
    assert "Empty responses" in notes
    assert "Not queried" in notes
    assert "DESI DR1 is a spectroscopic survey" in notes
    assert "not proof of physical association" in notes


def test_assemble_dossier_asteroid_and_notes():
    sbdb_summary = pl.parse_sbdb_summary({
        "object": {"des": "433", "shortname": "433 Eros", "fullname": "433 Eros (A898 PA)", "orbit_class": {"name": "Amor", "code": "AMO"}, "neo": True, "pha": False},
        "orbit": {"epoch": "2461200.5", "elements": [{"name": "a", "value": "1.46"}, {"name": "e", "value": "0.223"}, {"name": "i", "value": "10.8"}, {"name": "per", "value": "643"}]},
        "phys_par": [{"name": "H", "value": "10.40"}, {"name": "diameter", "value": "16.84"}],
    })
    sbdb = pl.assemble_service(
        service="jpl_sbdb", status="ok", n_results=1, link=pl.sbdb_url("433"),
        matches=[{"id": "433", "name": "433 Eros", "ra": None, "dec": None, "separation_arcsec": None,
                  "properties": {"orbit_class": "Amor", "neo": True, "pha": False, "H": "10.40", "diameter_km": "16.84"}, "link": pl.sbdb_url("433")}],
        extra={"sbdb": sbdb_summary})
    hrows = pl.normalise_horizons_rows([{"Date__(UT)__HR:MN": "2026-Dec-01 00:00", "R.A._(ICRF)": "18 25 30.51", "DEC__(ICRF)": "-25 04 42.1",
                                         "delta": "2.58689", "deldot": "9.897", "S-T-O": "14.8585"}])
    hmatches = pl.match_records(hrows, EROS_RA, EROS_DEC, id_field="id", props_fields=None, radius_arcsec=None, link_fn=lambda m: pl.horizons_url())
    horizons = pl.assemble_service(service="jpl_horizons", status="ok", n_results=1, matches=hmatches, link=pl.horizons_url())
    mpc = pl.assemble_service(service="mpc", status="ok", n_results=21303, matches=[], link=pl.mpc_url("433"),
                              properties_line="21,303 OBS80 lines; 1893 10 29.4132 -> 2026 09 19.038792",
                              extra={"mpc": pl.parse_mpc_summary(["00433         A1893 10 29.4132  06 08 59.32 +53 39 04.2                 HA053802"])})
    fink_sso = pl.empty_service("fink_sso", link=pl.fink_portal_url(), query={"n_or_d": "Eros"},
                                extra={"attempts": [{"designation": "433", "status": "failed"}, {"designation": "Eros", "status": "empty"}]})
    services = [sbdb, horizons, mpc, fink_sso] + _exoplanet_dossier()["services"]
    target = {"name": "433 Eros", "designation": "433", "kind": "asteroid", "ra": EROS_RA, "dec": EROS_DEC, "radius_arcsec": 20.0,
              "epoch": "2026-12-01T00:00 UTC"}
    d = pl.assemble_dossier(target, services)
    assert d["counts"]["failed"] == 0 and d["counts"]["not_queried"] == 1
    assert d["counts"]["ok"] >= 7
    svc = {s["service"]: s for s in d["services"]}
    assert svc["jpl_horizons"]["nearest"]["separation_arcsec"] == pytest.approx(0.0, abs=1e-6)
    assert svc["jpl_horizons"]["nearest"]["ra"] == pytest.approx(EROS_RA, abs=1e-5)
    assert svc["jpl_sbdb"]["nearest"]["separation_arcsec"] is None
    notes = "\n".join(pl.cross_archive_notes(d))
    assert "Horizons-predicted position" in notes
    assert "field context" in notes
    assert "no Rubin/LSST detections" in notes
    assert "433 Eros" in notes and "Amor-class" in notes


def test_mast_observation_semantics_and_glance():
    """MAST rows are observations whose footprint overlaps the cone, even when their field centre is far away."""
    rows = [
        {"obs_id": "tess-ffi-1", "obs_collection": "TESS", "s_ra": 271.5, "s_dec": -29.0, "instrument_name": "Photometer", "target_name": "TESS FFI"},
        {"obs_id": "ps1-1", "obs_collection": "PS1", "s_ra": EROS_RA - 0.02, "s_dec": EROS_DEC - 0.02, "instrument_name": "GPC1", "target_name": "skycell"},
        {"obs_id": "ps1-2", "obs_collection": "PS1", "s_ra": EROS_RA - 0.02, "s_dec": EROS_DEC - 0.02, "instrument_name": "GPC1", "target_name": "skycell"},
    ]
    summary = pl.summarise_mast(rows, EROS_RA, EROS_DEC)
    matches = pl.match_records(rows, EROS_RA, EROS_DEC, id_field="obs_id", ra_field="s_ra", dec_field="s_dec",
                               props_fields=("obs_collection", "instrument_name"), radius_arcsec=None, max_matches=10)
    assert [m["id"] for m in matches] == ["ps1-1", "ps1-2", "tess-ffi-1"]  # nearest field centre first, none dropped
    assert matches[0]["separation_arcsec"] > 20.0  # field centre lies outside the 20 arcsec cone
    mast = pl.assemble_service(service="mast", status="ok", n_results=3, matches=matches, radius_arcsec=20.0,
                               link=pl.mast_portal_url(), extra={"mast": summary})
    mast["n_matches"] = 3
    assert mast["status"] == "ok" and mast["n_results"] == 3 and mast["nearest"]["id"] == "ps1-1"
    d = pl.assemble_dossier({"name": "433 Eros", "kind": "asteroid", "ra": EROS_RA, "dec": EROS_DEC, "radius_arcsec": 20.0,
                             "epoch": "2026-12-01T00:00 UTC"},
                            [mast, pl.not_queried_service("desi", notes=pl.DESI_NOT_QUERIED_NOTE)])
    notes = "\n".join(pl.cross_archive_notes(d))
    assert "MAST CAOM lists 3 observation(s)" in notes and "not positional counterparts" in notes
    assert "MAST →" not in notes  # MAST observations are not listed as positional counterparts
    txt = hub._interpret_service(mast, "433 Eros")
    assert "3 MAST CAOM observation(s)" in txt and "field centre" in txt and "not detections of a new source" in txt
    assert "MAST 3 obs (PS1 2/TESS 1)" in hub._glance(d)
    empty_txt = hub._interpret_service(pl.empty_service("mast", radius_arcsec=20.0, link=pl.mast_portal_url()), "x")
    assert "No MAST CAOM observations overlap" in empty_txt


def test_failed_service_and_desi_interpretation_texts():
    failed = pl.failed_service("datalab", error="RuntimeError: JDBC pool timeout", radius_arcsec=20.0, link="https://example.test")
    txt = hub._interpret_service(failed, "WASP-39 b")
    assert "failed" in txt and "JDBC pool timeout" in txt
    nq = pl.not_queried_service("desi", notes=pl.DESI_NOT_QUERIED_NOTE, link=pl.desi_dr1_url())
    assert "not queried" in hub._interpret_service(nq, "x").lower()
    empty_hip = pl.empty_service("hip2_catalog", radius_arcsec=20.0, link=pl.vizier_hip_url())
    assert "Hipparcos" in hub._interpret_service(empty_hip, "WASP-39 b")


# =========================================================================== master candidate ledger
def _fake_tess_results():
    return {
        "project": "tess_exoplanets",
        "run_id": "20261221T081224Z",
        "target": {"planet": "pi Men c", "host": "HD 39091", "tic": 261136679, "toi": "144.01", "sector": 89},
        "bls": {"period": 6.268315, "depth_ppm": 270.9, "snr_depth": 62.2, "power": 1234.5},
        "vetting": {"odd_even_sigma": 2.18, "secondary": {"depth_ppm": 14.7, "sigma": 3.08}},
        "comparison_with_archive": {"period_diff_ppm": 79.0, "depth_ratio_measured_over_archive": 1.012},
        "checks": [
            {"check": "Period alias (P/2 vs P vs 2P)", "value": "depth SNR: P/2=10, P=62", "verdict": "P preferred"},
            {"check": "Odd vs even transit depth", "value": "diff=-19.1 ppm (2.18 sigma)", "verdict": "consistent"},
        ],
        "verdict": "recovered_known_planet",
        "evidence_ids": ["EV-TESS-0001", "EV-TESS-0002", "EV-TESS-0003", "EV-TESS-0004"],
    }


def test_extract_object_names_from_varied_shapes():
    assert pl.extract_object_names(_fake_tess_results()) == ["pi Men c", "HD 39091"]
    assert pl.extract_object_names({"target": "433 Eros"}) == ["433 Eros"]
    assert pl.extract_object_names({"targets": [{"name": "Ceres"}, {"name": "433 Eros"}]}) == ["Ceres", "433 Eros"]
    assert pl.extract_object_names({"object": {"shortname": "433 Eros", "designation": "433"}}) == ["433 Eros"]
    assert pl.extract_object_names({"target_name": "WASP-39 b", "planet": "WASP-39 b"}) == ["WASP-39 b"]
    assert pl.extract_object_names({"verdict": "ok"}) == []
    assert pl.extract_object_names({}) == []
    # list of asteroid targets with sso_name
    assert pl.extract_object_names({"targets": [{"sso_name": "2006 KC102", "sso_number": 470000}, {"sso_name": "2015 QM18"}]}) == ["2006 KC102", "2015 QM18"]
    # targets keyed by role (DESI-style dict of dicts)
    assert pl.extract_object_names({"targets": {"qso": {"role": "qso", "TARGETID": 1}, "star": {"role": "star", "TARGETID": 2}}}) == ["qso", "star"]
    # flagged hosts are listed before the full host sample
    assert pl.extract_object_names({"sample_hosts": ["51 Peg", "HD 1"], "flagged_hosts": [{"host": "gam Cep", "chi2_max": 111.0}]}) == ["gam Cep", "51 Peg", "HD 1"]
    # query strings inside container dicts are not treated as names
    assert pl.extract_object_names({"hosts": {"nea_query": "select hostname from pscomppars", "sample": [{"hostname": "51 Peg"}]}}) == ["51 Peg"]


def test_extract_metrics_generic_and_breadth_first():
    res = _fake_tess_results()
    res["n_targets"] = 3
    res["bls"]["depth_ppm"] = 270.9
    res["lightcurve"] = {"header": {"RADIUS": 1.1489}}
    res["archive"] = {"planet": {"pl_rade": 2.107}}
    mets = {m["metric"]: m for m in pl.extract_metrics(res)}
    assert mets["period"]["value"] == pytest.approx(6.268315) and mets["period"]["path"] == "bls.period"
    assert mets["depth"]["value"] == pytest.approx(270.9) and mets["depth"]["path"] == "bls.depth_ppm"
    # planet radius (pl_rade) is preferred over the stellar radius in the light-curve header
    assert mets["radius"]["value"] == pytest.approx(2.107) and mets["radius"]["path"] == "archive.planet.pl_rade"
    assert mets["snr"]["value"] == pytest.approx(62.2) and mets["snr"]["path"] == "bls.snr_depth"
    assert mets["n_targets"]["value"] == 3
    assert "power" not in mets  # not a selected metric
    assert "odd_even_sigma" not in mets

    other = {"fit": {"chi2red": 1.23}, "residuals": {"rms": 0.012}, "gaia": {"ruwe": 1.8}, "desi": {"best_z": 0.51},
             "n_asteroids": 12, "radius_rearth": 2.1, "lists": [{"period": 999.0}]}
    m2 = {m["metric"]: m for m in pl.extract_metrics(other)}
    assert m2["chi2"]["value"] == pytest.approx(1.23)
    assert m2["residuals"]["value"] == pytest.approx(0.012)
    assert m2["ruwe"]["value"] == pytest.approx(1.8)
    assert m2["redshift"]["value"] == pytest.approx(0.51)
    assert m2["n_targets"]["value"] == 12
    assert m2["radius"]["value"] == pytest.approx(2.1)
    assert "period" not in m2  # lists are not descended into
    assert pl.extract_metrics({}) == []
    assert pl.extract_metrics({"bls": {"period": "not a number"}}) == []
    # bools are not treated as numbers
    assert pl.extract_metrics({"ruwe_flag": True}) == []

    # shape seen in real projects: host-screening summary + SSO residual stats
    gaia_like = {"hosts": {"summary": {"n_hosts_requested": 16, "n_ruwe_flagged": 7, "ruwe_flagged_hosts": ["a", "b"]}},
                 "sso": {"residual_stats": {"rms_sep_arcsec": 0.349}}}
    m3 = {m["metric"]: m for m in pl.extract_metrics(gaia_like)}
    assert m3["n_hosts"]["value"] == 16
    assert m3["n_flagged"]["value"] == 7 and m3["n_flagged"]["path"] == "hosts.summary.n_ruwe_flagged"
    assert "ruwe" not in m3  # a count of flagged hosts is not an RUWE value
    assert m3["residuals"]["value"] == pytest.approx(0.349)
    rubin_like = {"selection": {"criteria": {"n_targets": 5}}, "aggregate": {"n_detections_total": 437, "max_residual_arcsec_worst": 0.269}}
    m4 = {m["metric"]: m for m in pl.extract_metrics(rubin_like)}
    assert m4["n_targets"]["value"] == 5 and m4["n_detections"]["value"] == 437
    assert m4["residuals"]["value"] == pytest.approx(0.269)


def test_extract_checks_varied_shapes():
    c = pl.extract_checks(_fake_tess_results())
    assert len(c) == 2 and c[0]["check"].startswith("Period alias") and c[0]["verdict"] == "P preferred"
    c2 = pl.extract_checks({"checks": {"odd_even": {"value": "2.1 sigma", "verdict": "ok"}}})
    assert c2 == [{"check": "odd_even", "value": "2.1 sigma", "verdict": "ok"}]
    c3 = pl.extract_checks({"checks": [["SNR", "62", "good"]]})
    assert c3 == [{"check": "SNR", "value": "62", "verdict": "good"}]
    assert pl.extract_checks({}) == []
    assert pl.extract_checks({"checks": None}) == []


def test_extract_ledger_entry_shapes():
    e = pl.extract_ledger_entry("tess_exoplanets", "20261221T081224Z", _fake_tess_results())
    assert e["project"] == "tess_exoplanets" and e["run_id"] == "20261221T081224Z"
    assert e["verdict"] == "recovered_known_planet"
    assert e["objects"] == ["pi Men c", "HD 39091"]
    assert e["evidence_count"] == 4
    assert e["n_checks"] == 2
    assert e["links"] == {
        "report": "runs/tess_exoplanets/20261221T081224Z/report.md",
        "evidence": "runs/tess_exoplanets/20261221T081224Z/evidence.md",
        "log": "runs/tess_exoplanets/20261221T081224Z/log.md",
        "results": "runs/tess_exoplanets/20261221T081224Z/results.json",
    }
    # minimal / differently shaped project
    e2 = pl.extract_ledger_entry("desi_spectra", "20260101T000000Z", {"verdict": "redshift_fit", "target": "DESI tile 1",
                                                                     "n_targets": 500, "evidence_count": 7, "best_z": 0.51})
    assert e2["objects"] == ["DESI tile 1"] and e2["evidence_count"] == 7 and e2["n_checks"] == 0
    assert {m["metric"] for m in e2["metrics"]} >= {"n_targets", "redshift"}
    # empty / broken results
    e3 = pl.extract_ledger_entry("broken_project", "20260101T000000Z", None, evidence_count=0)
    assert e3["verdict"] == "n/a" and e3["objects"] == [] and e3["metrics"] == [] and e3["evidence_count"] == 0
    e4 = pl.extract_ledger_entry("weird_project", "20260101T000000Z", {"verdict": {"nested": "value"}, "status": "ignored"})
    assert "nested" in e4["verdict"]
    e5 = pl.extract_ledger_entry("num_project", "20260101T000000Z", {"verdict": 3})
    assert e5["verdict"] == "3"
    # verdict nested one level down (e.g. a sub-analysis verdict) is used when there is no top-level verdict
    e6 = pl.extract_ledger_entry("desi_like", "20260101T000000Z", {"exoplanet_hosts": {"verdict": "no_known_exoplanet_host_in_tile", "n_planets": 0}})
    assert e6["verdict"] == "no_known_exoplanet_host_in_tile (exoplanet_hosts.verdict)"
    # several nested verdicts are combined (unique values, with paths), per-target duplicates collapsed
    e6b = pl.extract_ledger_entry("desi_like", "20260101T000000Z", {
        "targets": {"qso": {"verdict": "consistent"}, "star": {"verdict": "consistent"}},
        "exoplanet_hosts": {"verdict": "no_known_exoplanet_host_in_tile"}})
    assert e6b["verdict"] == "no_known_exoplanet_host_in_tile (exoplanet_hosts.verdict); consistent (targets.qso.verdict)"
    # top-level verdict wins over nested ones
    e7 = pl.extract_ledger_entry("top", "20260101T000000Z", {"verdict": "top_level", "sub": {"verdict": "nested"}})
    assert e7["verdict"] == "top_level"


def test_scan_run_results_picks_latest_readable_and_excludes_hub(tmp_path):
    runs = tmp_path / "runs"

    def put(project, run_id, payload, evidence_count=None):
        d = runs / project / run_id
        d.mkdir(parents=True)
        if payload is not None:
            (d / "results.json").write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
        if evidence_count is not None:
            (d / "evidence.json").write_text(json.dumps({"count": evidence_count, "records": []}), encoding="utf-8")
        return d

    put("tess_exoplanets", "20260101T000000Z", {"verdict": "old", "evidence_ids": ["a"]})
    put("tess_exoplanets", "20260102T000000Z", {"verdict": "new", "target": {"planet": "pi Men c"}, "evidence_ids": ["a", "b", "c"]})
    put("crossmatch_hub", "20260103T000000Z", {"verdict": "hub_should_be_excluded", "evidence_ids": ["x"]})
    put("smoke", "test", {"verdict": "smoke_should_be_excluded"})
    put("gaia_astrometry", "20251231T000000Z", {"verdict": "gaia_ok", "n_targets": 4, "ruwe": 1.2}, evidence_count=9)
    put("gaia_astrometry", "20260105T000000Z", "{not valid json")
    put("jwst_followup", "20260101T000000Z", {"verdict": "spectrum_analysed", "target": {"name": "WASP-39 b"}, "chi2": 1.1})
    put("_orchestrator", "20260101T000000Z", {"verdict": "orchestrator_should_be_excluded"})
    (runs / "empty_project" / "20260101T000000Z").mkdir(parents=True)  # no results.json -> ignored

    found = pl.scan_run_results(runs)
    by = {f["project"]: f for f in found}
    assert sorted(by) == ["gaia_astrometry", "jwst_followup", "tess_exoplanets"]
    assert "crossmatch_hub" not in by and "smoke" not in by and "empty_project" not in by
    assert by["tess_exoplanets"]["run_id"] == "20260102T000000Z"
    assert by["tess_exoplanets"]["results"]["verdict"] == "new"
    assert by["tess_exoplanets"]["evidence_count"] == 3
    # newest gaia run is unreadable -> falls back to previous readable run and records a note
    assert by["gaia_astrometry"]["run_id"] == "20251231T000000Z"
    assert by["gaia_astrometry"]["evidence_count"] == 9  # from evidence.json
    assert by["gaia_astrometry"]["skipped_runs"] and "20260105T000000Z" in by["gaia_astrometry"]["skipped_runs"][0]
    assert by["jwst_followup"]["evidence_count"] == 0

    assert pl.scan_run_results(tmp_path / "does_not_exist") == []


def test_build_and_render_ledger(tmp_path):
    runs = tmp_path / "runs"
    for project, run_id, payload in [
        ("tess_exoplanets", "20260102T000000Z", _fake_tess_results()),
        ("gaia_astrometry", "20251231T000000Z", {"verdict": "astrometry_checked", "target": {"name": "HD 39091"}, "n_targets": 4, "ruwe": 1.2, "evidence_ids": ["e1", "e2"]}),
        ("jwst_followup", "20260101T000000Z", {"verdict": "spectrum_analysed", "target": {"name": "WASP-39 b"}, "chi2red": 1.1, "checks": [{"check": "CO2 feature", "value": "4.3 micron", "verdict": "detected"}]}),
    ]:
        d = runs / project / run_id
        d.mkdir(parents=True)
        (d / "results.json").write_text(json.dumps(payload), encoding="utf-8")
    found = pl.scan_run_results(runs)
    entries = [pl.extract_ledger_entry(f["project"], f["run_id"], f["results"], evidence_count=f["evidence_count"]) for f in found]
    expected = ["tess_exoplanets", "gaia_astrometry", "jwst_followup", "kepler_exoplanets", "crossmatch_hub"]
    ledger = pl.build_ledger(entries, expected_projects=expected, generated_at="2026-12-21T00:00:00Z",
                             skipped_runs={"gaia_astrometry": ["20260105T000000Z: bad json"]})
    assert ledger["n_projects_with_results"] == 3
    assert ledger["projects_without_results"] == ["kepler_exoplanets"]
    assert [e["project"] for e in ledger["projects"]] == ["gaia_astrometry", "jwst_followup", "tess_exoplanets"]
    assert "crossmatch_hub" not in [e["project"] for e in ledger["projects"]]

    md = pl.render_ledger_markdown(ledger, link_prefix="../")
    assert md.startswith("# AstroScout master candidate ledger")
    assert "../runs/tess_exoplanets/20260102T000000Z/report.md" in md
    assert "../runs/tess_exoplanets/20260102T000000Z/evidence.md" in md
    assert "../runs/tess_exoplanets/20260102T000000Z/log.md" in md
    assert "recovered_known_planet" in md and "pi Men c" in md and "HD 39091" in md
    assert "kepler_exoplanets" in md and "no results yet" in md
    assert "20260105T000000Z: bad json" in md
    assert "CO2 feature" in md and "astrometry_checked" in md
    assert "period = 6.2683" in md and "bls.period" in md
    assert "../runs/gaia_astrometry/20251231T000000Z/report.md" in md

    md_run = pl.render_ledger_markdown(ledger, link_prefix="../../../")
    assert "../../../runs/jwst_followup/20260101T000000Z/report.md" in md_run

    empty = pl.build_ledger([], expected_projects=["tess_exoplanets"], generated_at="2026-12-21T00:00:00Z")
    md_empty = pl.render_ledger_markdown(empty)
    assert "_No project results found yet._" in md_empty and "tess_exoplanets" in md_empty
    assert empty["n_projects_with_results"] == 0


def test_count_evidence_and_discover_projects(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    (run / "evidence.json").write_text(json.dumps({"count": 5, "records": [{}, {}, {}, {}, {}]}), encoding="utf-8")
    assert pl.count_evidence(run, {}) == 5
    assert pl.count_evidence(run, {"evidence_count": 2}) == 2
    assert pl.count_evidence(run, {"evidence_ids": ["a", "b", "c"]}) == 3
    assert pl.count_evidence(None, {}) == 0
    assert pl.count_evidence(tmp_path / "missing", {}) == 0

    projects = tmp_path / "projects"
    for name in ("tess_exoplanets", "crossmatch_hub", "my_new_project"):
        (projects / name).mkdir(parents=True)
        (projects / name / "run.py").write_text("# stub", encoding="utf-8")
    (projects / "__pycache__").mkdir()
    runs = tmp_path / "runs"
    (runs / "smoke" / "test").mkdir(parents=True)
    (runs / "extra_project" / "r1").mkdir(parents=True)
    names = pl.discover_projects(projects, runs)
    assert "tess_exoplanets" in names and "my_new_project" in names and "extra_project" in names
    assert "crossmatch_hub" not in names and "smoke" not in names and "__pycache__" not in names
    assert "kepler_exoplanets" in names  # known project with no directory yet


# =========================================================================== failure evidence
def test_record_failure_creates_evidence_with_and_without_raw_response(tmp_path):
    store = EvidenceStore(hub.PROJECT, tmp_path / "run")
    resp = HttpResponse(
        method="GET", request_url="https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json",
        url="https://api.lsst.fink-portal.org/api/v1/sso?n_or_d=433&output-format=json", status_code=400,
        content=b'{"status": "error", "text": "We have found 0 packed designation in the aliases for the object 433 according to quaero."}',
        headers={"content-type": "application/json"}, retrieved_at="2026-12-21T00:00:00Z", sha256="deadbeef",
    )
    rec = hub._record_failure(
        store, claim="Fink /api/v1/sso query for n_or_d='433' failed", source_key="fink_sso",
        query_url="https://api.lsst.fink-portal.org/api/v1/sso", query={"n_or_d": "433"}, error="RuntimeError: HTTP 400",
        response=resp, interpretation="resolver rejected the designation", tags=["fink", "sso"],
    )
    assert rec.source_key == "fink_sso" and rec.status_code == 400 and rec.from_cache is False
    assert "failed" in rec.tags and "fink" in rec.tags
    assert "Query failed: RuntimeError: HTTP 400" in rec.caveats
    assert "packed designation" in rec.excerpt
    assert rec.raw_file and Path(rec.raw_file).exists()
    assert rec.query_url == resp.url

    rec2 = hub._record_failure(store, claim="Gaia TAP timed out", source_key="gaia_archive",
                               query_url="https://gea.esac.esa.int/tap-server/tap/sync", query={"QUERY": "select 1"},
                               error="HttpError: timeout")
    assert rec2.raw_file is None and rec2.status_code is None
    assert rec2.query_url == "https://gea.esac.esa.int/tap-server/tap/sync"
    assert "timeout" in rec2.caveats and rec2.excerpt == "HttpError: timeout"
    assert len(store.records) == 2
    payload = store.save()
    assert payload["count"] == 2 and (tmp_path / "run" / "evidence.md").exists()


# =========================================================================== CLI parsing
def test_cli_parser_subcommands_and_defaults():
    ap = hub.build_parser()
    a = ap.parse_args(["cone", "--ra", "217.3266477", "--dec", "-3.4444994", "--radius", "30"])
    assert a.command == "cone" and a.ra == pytest.approx(217.3266477) and a.dec == pytest.approx(-3.4444994)
    assert a.radius == 30.0 and a.offline is False and a.asteroid is None and a.run_id is None

    a = ap.parse_args(["cone", "--ra", "10", "--dec", "20", "--asteroid", "433"])
    assert a.radius == pl.DEFAULT_RADIUS_ARCSEC and a.asteroid == "433"

    a = ap.parse_args(["dossier", "--name", "WASP-39 b"])
    assert a.command == "dossier" and a.name == "WASP-39 b" and a.radius == pl.DEFAULT_RADIUS_ARCSEC

    a = ap.parse_args(["ledger", "--offline", "--run-id", "myrun", "--no-console"])
    assert a.command == "ledger" and a.offline is True and a.run_id == "myrun" and a.no_console is True

    a = ap.parse_args(["demo"])
    assert a.command == "demo" and a.offline is False

    with pytest.raises(SystemExit):
        ap.parse_args(["cone", "--ra", "10"])  # missing --dec
    with pytest.raises(SystemExit):
        ap.parse_args(["dossier"])  # missing --name
    with pytest.raises(SystemExit):
        ap.parse_args(["cone", "--ra", "abc", "--dec", "1"])


def test_cli_main_dispatches_with_default_demo_and_validates(monkeypatch):
    calls: dict[str, dict] = {}

    def fake(name):
        def _fn(**kw):
            calls[name] = kw
            return Path("run")
        return _fn

    monkeypatch.setattr(hub, "run_demo", fake("demo"))
    monkeypatch.setattr(hub, "run_cone", fake("cone"))
    monkeypatch.setattr(hub, "run_dossier", fake("dossier"))
    monkeypatch.setattr(hub, "run_ledger", fake("ledger"))

    assert hub.main([]) == 0
    assert calls["demo"] == {"run_id": None, "offline": False, "console": True}

    calls.clear()
    assert hub.main(["--offline", "--no-console", "--run-id", "r1"]) == 0
    assert calls["demo"] == {"run_id": "r1", "offline": True, "console": False}

    calls.clear()
    assert hub.main(["cone", "--ra", "217.3266477", "--dec", "-3.4444994", "--radius", "25", "--label", "test"]) == 0
    assert calls["cone"] == {"ra": 217.3266477, "dec": -3.4444994, "radius_arcsec": 25.0, "asteroid": None, "label": "test",
                             "run_id": None, "offline": False, "console": True}

    calls.clear()
    assert hub.main(["cone", "--ra", "10", "--dec", "20", "--asteroid", "Ceres"]) == 0
    assert calls["cone"]["asteroid"] == "Ceres" and calls["cone"]["radius_arcsec"] == pl.DEFAULT_RADIUS_ARCSEC

    calls.clear()
    assert hub.main(["dossier", "--name", "Ceres", "--radius", "15"]) == 0
    assert calls["dossier"] == {"name": "Ceres", "radius_arcsec": 15.0, "run_id": None, "offline": False, "console": True}

    calls.clear()
    assert hub.main(["ledger"]) == 0
    assert calls["ledger"] == {"run_id": None, "offline": False, "console": True}

    # invalid coordinates / radius are rejected by argparse (SystemExit), not dispatched
    with pytest.raises(SystemExit):
        hub.main(["cone", "--ra", "10", "--dec", "95"])
    with pytest.raises(SystemExit):
        hub.main(["cone", "--ra", "370", "--dec", "10"])
    with pytest.raises(SystemExit):
        hub.main(["cone", "--ra", "10", "--dec", "10", "--radius", "-3"])


# =========================================================================== optional cached real data
def test_cached_real_demo_results_if_present():
    """Optional regression check against the cached real demo run (skips if no demo run exists)."""
    runs_dir = ROOT / "runs" / "crossmatch_hub"
    if not runs_dir.is_dir():
        pytest.skip("no cached crossmatch_hub run available")
    demo = None
    for rj in sorted(runs_dir.glob("*/results.json"), reverse=True):
        try:
            payload = json.loads(rj.read_text(encoding="utf-8"))
        except Exception:
            continue
        if payload.get("mode") == "demo" and payload.get("dossiers"):
            demo = payload
            break
    if demo is None:
        pytest.skip("no cached demo run available")
    d1 = next(d for d in demo["dossiers"] if "WASP-39" in str(d["target"].get("name")))
    s1 = {s["service"]: s for s in d1["services"]}
    assert s1["exoplanet_archive"]["status"] == "ok" and s1["exoplanet_archive"]["nearest"]["id"] == "WASP-39 b"
    assert s1["gaia_archive"]["status"] == "ok" and str(s1["gaia_archive"]["nearest"]["id"]) == "3643098875168270592"
    assert s1["gaia_archive"]["nearest"]["separation_arcsec"] < 0.05
    assert s1["gaia_archive"]["nearest"]["properties"]["ruwe"] == pytest.approx(1.059, abs=0.01)
    assert s1["hip2_catalog"]["status"] == "empty"
    assert s1["desi"]["status"] == "not_queried"
    assert s1["mast"]["n_results"] > 0 and "by_collection" in s1["mast"]["mast"]
    d2 = next(d for d in demo["dossiers"] if d["target"].get("kind") == "asteroid")
    s2 = {s["service"]: s for s in d2["services"]}
    assert s2["jpl_sbdb"]["status"] == "ok" and "Eros" in str(s2["jpl_sbdb"]["nearest"]["name"])
    assert s2["jpl_horizons"]["status"] == "ok" and s2["jpl_horizons"]["nearest"]["separation_arcsec"] == pytest.approx(0.0, abs=0.05)
    assert s2["mpc"]["status"] == "ok" and s2["mpc"]["n_results"] > 1000
    assert s2["fink_sso"]["status"] in ("empty", "ok", "failed")
    assert demo.get("ledger", {}).get("projects") is not None
