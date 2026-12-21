"""Unit tests for the Rubin/LSST Solar System object pipeline (`rubin_asteroids`).

Synthetic tests verify the numerical and parsing machinery without network
access: nJy→AB magnitude conversion, H-G phase-curve fitting (single-band and
joint multi-band), astrometric residual computation, Fink/SBDB/MPC/Horizons
parsing, SSoFT target selection and plotting.  Optional tests use the real
cached responses under ``data/cache/rubin_asteroids/`` when present.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Load this project's pipeline.py under a unique module name so that running
# several AstroScout project test suites in one pytest session cannot collide
# on the generic module name "pipeline".
_spec = importlib.util.spec_from_file_location("rubin_asteroids_pipeline", PROJECT_DIR / "pipeline.py")
pl = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(pl)

CACHE_DIR = ROOT / "data" / "cache" / "rubin_asteroids"


# --------------------------------------------------------------------------- flux → magnitude
def test_flux_to_ab_mag_and_error():
    mag = pl.flux_to_ab_mag([1.0, 10.0, 100.0])
    assert mag[0] == pytest.approx(31.4)
    assert mag[1] == pytest.approx(28.9)
    assert mag[2] == pytest.approx(26.4)
    # AB: 3631 Jy = 3.631e12 nJy -> ~0 mag
    assert pl.flux_to_ab_mag(3.631e12) == pytest.approx(0.0, abs=0.01)
    m, e = pl.flux_to_ab_mag(np.array([1000.0]), np.array([10.0]))
    assert m[0] == pytest.approx(31.4 - 2.5 * 3.0)
    assert e[0] == pytest.approx((2.5 / np.log(10.0)) * 10.0 / 1000.0)
    assert pl.flux_to_ab_mag(1000.0, 10.0)[0] == pytest.approx(23.9)


def test_flux_to_ab_mag_invalid_inputs():
    mag, err = pl.flux_to_ab_mag([0.0, -5.0, np.nan, np.inf, 100.0], [1.0, 1.0, 1.0, 1.0, 0.0])
    assert np.isnan(mag[:4]).all()
    assert np.isfinite(mag[4])
    assert np.isnan(err[:4]).all()
    assert err[4] == 0.0


def test_reduced_magnitude():
    red = pl.reduced_magnitude(20.0, 3.0, 2.0)
    assert red == pytest.approx(20.0 - 5.0 * np.log10(6.0))
    bad = pl.reduced_magnitude([20.0, 20.0], [3.0, 0.0], [2.0, 2.0])
    assert np.isfinite(bad[0]) and np.isnan(bad[1])


# --------------------------------------------------------------------------- H-G phase curve
def test_hg_phase_functions_basic():
    assert pl.hg_phi1(0.0) == pytest.approx(1.0)
    assert pl.hg_phi2(0.0) == pytest.approx(1.0)
    a = np.array([0.0, 5.0, 15.0, 30.0])
    p1, p2 = pl.hg_phi1(a), pl.hg_phi2(a)
    assert np.all(np.diff(p1) < 0) and np.all(np.diff(p2) < 0)
    assert np.all(p2[1:] > p1[1:])  # for alpha > 0, Phi2 is the broader (opposition-surge) component
    # phase term is zero at alpha=0 for any G, and brighter (more negative) for larger G at large alpha
    assert pl.hg_phase_term(0.0, 0.3) == pytest.approx(0.0, abs=1e-12)
    assert pl.hg_phase_term(25.0, 0.6) < pl.hg_phase_term(25.0, 0.0)


def test_fit_hg_recovers_synthetic_curve():
    rng = np.random.default_rng(7)
    h0, g0, sigma = 14.2, 0.15, 0.01
    alpha = rng.uniform(10.0, 25.0, 90)
    y = h0 + pl.hg_phase_term(alpha, g0) + rng.normal(0.0, sigma, alpha.size)
    fit = pl.fit_hg(alpha, y, np.full(alpha.size, sigma))
    assert fit["ok"] is True
    assert fit["n"] == 90
    assert fit["H"] == pytest.approx(h0, abs=0.03)
    assert fit["G"] == pytest.approx(g0, abs=0.03)
    assert fit["G_range_1sigma"][0] <= fit["G"] <= fit["G_range_1sigma"][1]
    assert fit["rms_mag"] < 0.02
    assert 0.4 < fit["chi2red"] < 2.0
    assert fit["alpha_span_deg"] == pytest.approx(alpha.max() - alpha.min())


def test_fit_hg_boundary_and_insufficient_cases():
    rng = np.random.default_rng(11)
    alpha = np.linspace(8.0, 20.0, 60)
    y0 = 15.0 + pl.hg_phase_term(alpha, 0.0) + rng.normal(0.0, 0.005, alpha.size)
    fit0 = pl.fit_hg(alpha, y0, np.full(alpha.size, 0.005))
    assert fit0["ok"] is True
    assert fit0["G"] == pytest.approx(0.0)
    assert fit0["G_boundary"] is True
    assert fit0["H"] == pytest.approx(15.0, abs=0.01)

    one = pl.fit_hg([12.0], [14.0], [0.01])
    assert one["ok"] is False and "at least 2" in one["reason"]
    flat = pl.fit_hg([12.0, 12.0, 12.0], [14.0, 14.1, 13.9], [0.01, 0.01, 0.01])
    assert flat["ok"] is False and "phase-angle" in flat["reason"]
    # non-finite / zero-error points are ignored
    noisy = pl.fit_hg([10.0, 12.0, 15.0, np.nan], [14.0, 14.3, 14.8, 99.0], [0.01, 0.01, 0.0, 0.01])
    assert noisy["ok"] is True and noisy["n"] == 2


def test_fit_hg_multiband_shared_g():
    rng = np.random.default_rng(3)
    h_true = {"g": 15.2, "r": 14.6, "i": 14.4}
    g0, sigma = 0.25, 0.008
    bands, alphas, mreds = [], [], []
    for b, h in h_true.items():
        a = rng.uniform(8.0, 22.0, 30)
        bands += [b] * a.size
        alphas.append(a)
        mreds.append(h + pl.hg_phase_term(a, g0) + rng.normal(0.0, sigma, a.size))
    alpha = np.concatenate(alphas)
    mred = np.concatenate(mreds)
    joint = pl.fit_hg_multiband(bands, alpha, mred, np.full(alpha.size, sigma))
    assert joint["ok"] is True
    assert joint["G"] == pytest.approx(g0, abs=0.03)
    assert set(joint["H_by_band"]) == {"g", "r", "i"}
    for b, h in h_true.items():
        assert joint["H_by_band"][b]["H"] == pytest.approx(h, abs=0.02)
        assert joint["H_by_band"][b]["n"] == 30
    assert joint["dof"] == alpha.size - 3 - 1
    assert joint["rms_mag"] < 0.015
    # a single band with only two points still gets an H, with a larger formal error
    bands2 = list(bands) + ["z", "z"]
    alpha2 = np.concatenate([alpha, [12.0, 18.0]])
    mred2 = np.concatenate([mred, [15.0 + pl.hg_phase_term(12.0, g0), 15.0 + pl.hg_phase_term(18.0, g0)]])
    joint2 = pl.fit_hg_multiband(bands2, alpha2, mred2, np.full(alpha2.size, sigma))
    assert joint2["H_by_band"]["z"]["n"] == 2
    assert joint2["H_by_band"]["z"]["H_err"] > joint2["H_by_band"]["r"]["H_err"]


def test_phase_coverage_ok():
    assert pl.phase_coverage_ok(5, 10.0, 15.5) is True
    assert pl.phase_coverage_ok(4, 10.0, 25.0) is False
    assert pl.phase_coverage_ok(50, 10.0, 14.9) is False
    assert pl.phase_coverage_ok(50, 10.0, 15.0) is False  # must span MORE than 5 deg
    assert pl.phase_coverage_ok(10, float("nan"), 20.0) is False
    assert pl.phase_coverage_ok(None, 10.0, 20.0) is False


# --------------------------------------------------------------------------- residuals
def test_compute_residuals_sign_and_summary():
    ra0, dec0 = 150.0, 2.0
    cosd = np.cos(np.radians(dec0))
    ra_obs = np.array([ra0 + 0.5 / (3600.0 * cosd), ra0, ra0 - 0.2 / (3600.0 * cosd)])
    dec_obs = np.array([dec0 - 0.3 / 3600.0, dec0 + 0.1 / 3600.0, dec0])
    ra_pred = np.full(3, ra0)
    dec_pred = np.full(3, dec0)
    res = pl.compute_residuals(ra_obs, dec_obs, ra_pred, dec_pred)
    assert res["dra_cosdec_arcsec"][0] == pytest.approx(0.5, abs=1e-4)
    assert res["ddec_arcsec"][0] == pytest.approx(-0.3, abs=1e-4)
    assert res["sep_arcsec"][0] == pytest.approx(np.hypot(0.5, 0.3), abs=2e-3)
    assert res["sep_arcsec"][1] == pytest.approx(0.1, abs=1e-4)
    s = res["summary"]
    assert s["n"] == 3
    assert s["median_arcsec"] == pytest.approx(float(np.median(res["sep_arcsec"])))
    assert s["rms_arcsec"] == pytest.approx(float(np.sqrt(np.mean(res["sep_arcsec"] ** 2))))
    assert s["max_arcsec"] == pytest.approx(float(np.max(res["sep_arcsec"])))
    assert s["median_dra_cosdec_arcsec"] == pytest.approx(0.0, abs=1e-4)  # median(+0.5, 0, -0.2) = 0
    assert s["median_ddec_arcsec"] == pytest.approx(0.0, abs=1e-4)
    # non-finite entries are dropped from the summary
    res2 = pl.compute_residuals([ra0, np.nan, ra0], [dec0, dec0, dec0], [ra0, ra0, ra0], [dec0, dec0, dec0])
    assert res2["summary"]["n"] == 2
    assert res2["summary"]["max_arcsec"] == pytest.approx(0.0, abs=1e-9)
    # RA wrap-around near 0/360 is handled: 359.999 deg and 0.001 deg are 0.002 deg = 7.2 arcsec apart
    res3 = pl.compute_residuals([0.001], [0.0], [359.999], [0.0])
    assert res3["sep_arcsec"][0] == pytest.approx(0.002 * 3600.0, abs=1e-3)
    assert res3["dra_cosdec_arcsec"][0] == pytest.approx(0.002 * 3600.0, abs=1e-3)


def test_sexagesimal_and_time_helpers():
    assert pl.sexagesimal_to_deg("18 37 02.38") == pytest.approx(18 + 37 / 60 + 2.38 / 3600)
    assert pl.sexagesimal_to_deg("-34 46 44.3") == pytest.approx(-(34 + 46 / 60 + 44.3 / 3600))
    assert pl.sexagesimal_to_deg("18:37:02.38") == pytest.approx(18 + 37 / 60 + 2.38 / 3600)
    assert pl.date_to_jd("2000-Jan-01 12:00:00.000") == pytest.approx(2451545.0, abs=1e-9)
    assert pl.date_to_jd("2026-Apr-04 23:59:19.788") == pytest.approx(2461135.4995346, abs=1e-5)
    assert pl.mjd_to_date_str(61135) == "2026-04-05"
    assert pl.mjd_to_date_str(0) == "1858-11-17"
    assert pl.mjd_to_date_str(51544) == "2000-01-01"
    # TAI MJD -> JD UTC subtracts 37 s
    jd_utc = pl.tai_mjd_to_jd_utc(61135.0)
    assert jd_utc == pytest.approx(2461135.5 - 37.0 / 86400.0, abs=1e-9)


# --------------------------------------------------------------------------- Fink SSO parsing
def _det(mjd, band, psf, psf_err, ra, dec, **extra):
    d = {
        "r:midpointMjdTai": mjd, "r:band": band, "r:psfFlux": psf, "r:psfFluxErr": psf_err,
        "r:apFlux": psf * 0.9 if psf is not None else None, "r:apFluxErr": psf_err * 1.2 if psf_err is not None else None,
        "r:ra": ra, "r:dec": dec, "r:raErr": 1e-5, "r:decErr": 2e-5, "r:designation": "2099 AB1",
        "r:diaSourceId": 170000000000000001, "r:visit": 42, "r:psfFlux_flag": False, "r:apFlux_flag": False,
        "r:snr": 50.0, "r:phaseAngle": 15.0, "r:helioRange": 3.0, "r:topoRange": 2.4,
        "r:ephRa": ra, "r:ephDec": dec, "r:ephOffset": 0.05, "f:sso_name": "2099 AB1",
    }
    d.update(extra)
    return d


def test_parse_fink_sso_synthetic():
    # deliberately out of time order; the 'r:' prefix is a schema prefix, not the band
    dets = [
        _det(61200.5, "g", 20000.0, 500.0, 151.0, 2.5, **{"r:phaseAngle": 18.0}),
        _det(61200.1, "i", 45000.0, 900.0, 150.9, 2.4, **{"r:phaseAngle": 17.5}),
        _det(61201.2, "r", 30000.0, 300.0, 151.2, 2.6, **{"r:phaseAngle": 18.5}),
    ]
    lc = pl.parse_fink_sso(dets)
    assert lc["prefix"] == "r:"
    assert lc["flux_kind"] == "psf"
    assert lc["flux_column"] == "r:psfFlux"
    assert lc["n_rows"] == 3 and lc["n_valid_photometry"] == 3 and lc["n_valid_astrometry"] == 3
    # sorted by midpointMjdTai
    assert lc["mjd"].tolist() == [61200.1, 61200.5, 61201.2]
    assert lc["band"].tolist() == ["i", "g", "r"]
    assert lc["band_counts"] == {"g": 1, "i": 1, "r": 1}
    assert lc["prefixes"] == ["f", "r"]
    assert lc["designation"] == "2099 AB1" and lc["sso_name_fink"] == "2099 AB1"
    assert lc["has_ephemeris_columns"] is True
    # magnitudes and errors
    expected_mag = -2.5 * np.log10(45000.0) + 31.4
    assert lc["mag"][0] == pytest.approx(expected_mag)
    assert lc["mag_err"][0] == pytest.approx((2.5 / np.log(10.0)) * 900.0 / 45000.0)
    assert lc["ra_err_arcsec"][0] == pytest.approx(0.036)
    assert lc["dec_err_arcsec"][0] == pytest.approx(0.072)
    assert lc["jd_utc"][0] == pytest.approx(61200.1 + 2400000.5 - 37.0 / 86400.0, abs=1e-9)
    assert lc["jd_tai"][0] == pytest.approx(61200.1 + 2400000.5, abs=1e-9)
    s = pl.lightcurve_summary(lc)
    assert s["n_detections"] == 3 and s["n_bands"] == 3
    assert s["arc_days"] == pytest.approx(1.1)
    assert s["phase_min_deg"] == pytest.approx(17.5) and s["phase_max_deg"] == pytest.approx(18.5)


def test_parse_fink_sso_falls_back_to_apflux_and_detects_prefix():
    dets = []
    for mjd, flux in [(61210.0, 5000.0), (61211.0, -10.0), (61212.0, 7000.0)]:
        dets.append({
            "x:midpointMjdTai": mjd, "x:band": "Z", "x:apFlux": flux, "x:apFluxErr": 100.0,
            "x:ra": 10.0, "x:dec": -5.0, "x:designation": "2099 CD2",
        })
    lc = pl.parse_fink_sso(dets)
    assert lc["prefix"] == "x:"
    assert lc["flux_kind"] == "ap"
    assert lc["flux_column"] == "x:apFlux" and lc["flux_err_column"] == "x:apFluxErr"
    assert lc["phot_valid"].tolist() == [True, False, True]
    assert np.isnan(lc["mag"][1]) and np.isfinite(lc["mag"][0])
    assert lc["band"].tolist() == ["z", "z", "z"]
    assert lc["has_ephemeris_columns"] is False
    assert lc["phase_angle"] is None and lc["eph_offset"] is None
    # rows without a finite midpoint time are dropped and counted
    lc2 = pl.parse_fink_sso(dets + [{"x:midpointMjdTai": None, "x:band": "z"}])
    assert lc2["n_rows"] == 3 and lc2["n_skipped_no_time"] == 1
    with pytest.raises(ValueError):
        pl.parse_fink_sso({"not": "a list"})


# --------------------------------------------------------------------------- SBDB / MPC / SSoFT / Horizons parsing
def test_parse_sbdb():
    payload = {
        "object": {"fullname": "174505 (2003 BU55)", "des": "174505", "spkid": "20174505", "kind": "an",
                   "orbit_class": {"code": "MBA", "name": "Main-belt Asteroid"}, "neo": False, "pha": False},
        "orbit": {"orbit_id": "47", "elements": [{"name": "a", "value": "3.17"}, {"name": "e", "value": "0.26"},
                                                 {"name": "i", "value": "14.8"}, {"name": "q", "value": "2.35"}],
                  "n_obs_used": 1916, "rms": "0.54", "data_arc": "9690", "first_obs": "1999-09-08",
                  "last_obs": "2026-03-20", "moid": "0.5"},
        "phys_par": [{"name": "H", "value": "14.35"}, {"name": "diameter", "value": "4.636"}, {"name": "albedo", "value": "0.226"}],
        "ca_data": [{"jd": "1"}, {"jd": "2"}],
    }
    s = pl.parse_sbdb(payload)
    assert s["fullname"] == "174505 (2003 BU55)" and s["des"] == "174505"
    assert s["orbit_class"] == "Main-belt Asteroid" and s["orbit_class_code"] == "MBA"
    assert s["H"] == pytest.approx(14.35) and s["diameter_km"] == pytest.approx(4.636)
    assert s["albedo"] == pytest.approx(0.226)
    assert s["a_au"] == pytest.approx(3.17) and s["e"] == pytest.approx(0.26) and s["i_deg"] == pytest.approx(14.8)
    assert s["n_obs_used"] == 1916 and s["rms_arcsec"] == pytest.approx(0.54)
    assert s["first_obs"] == "1999-09-08" and s["n_close_approaches"] == 2
    with pytest.raises(ValueError):
        pl.parse_sbdb({"error": "not found"})
    # missing physical parameters are tolerated
    s2 = pl.parse_sbdb({"object": {"fullname": "X (2000 AB)", "des": "999999"}, "orbit": {}, "phys_par": []})
    assert s2["H"] is None and s2["diameter_km"] is None and s2["a_au"] is None


def test_mpc_packed_number_and_provisional_stem():
    assert pl.mpc_packed_number(174505) == "H4505"
    assert pl.mpc_packed_number(470000) == "l0000"
    assert pl.mpc_packed_number(249834) == "O9834"
    assert pl.mpc_packed_number(252444) == "P2444"
    assert pl.mpc_packed_number(12345) == "12345"
    assert pl.mpc_packed_number(833837) is None  # extended '~' packing not implemented
    assert pl.provisional_stem("2003 BU55") == "K03B"
    assert pl.provisional_stem("2006 KC102") == "K06K"
    assert pl.provisional_stem("2010 LD94") == "K10L"
    assert pl.provisional_stem("1999 XX1") == "J99X"
    assert pl.provisional_stem("Ceres") is None
    assert pl.provisional_stem(None) is None


def test_parse_mpc_obs80():
    lines = [
        "H4505K03B55U  C1999 09 08.34436 23 06 28.96 +04 56 25.4          17.6  ai1543704",
        "H4505        1C2026 05 14.17176309 59 50.442+03 07 00.16         19.85GV     G96",
        "H4505        1C2026 05 15.17176309 59 50.442+03 07 00.16         19.85GV     X05",
    ]
    lines = [ln.ljust(80) for ln in lines]
    assert all(len(ln) == 80 for ln in lines)
    out = pl.parse_mpc_obs80(lines, packed_number="H4505", provisional_stem="K03B")
    assert out["n_lines"] == 3 and out["n_parsed_dates"] == 3
    assert out["n_packed_number_match"] == 3
    assert out["n_provisional_stem_match"] == 1
    assert out["n_X05"] == 1
    assert out["n_observatories"] == 3
    assert out["first_calendar_date"] == "1999-09-08"
    assert out["last_calendar_date"] == "2026-05-15"
    assert out["first_date"] == "1999 09 08.34436"
    assert out["first_jd"] == pytest.approx(2451429.84436, abs=1e-4)  # 1999-09-08.34436
    assert out["sample_first_line"].startswith("H4505K03B55U")
    assert out["top_observatories"][0][1] >= 1
    # empty input is handled
    empty = pl.parse_mpc_obs80([])
    assert empty["n_lines"] == 0 and empty["first_date"] is None and empty["n_X05"] == 0


def test_parse_ssoft_schema():
    schema = {
        "sso_name": {"type": "str", "description": "name"},
        "sso_number": {"type": "int", "description": "number"},
        "H_r": {"type": "double", "description": "H in r"},
        "G_r": {"type": "double", "description": "G in r"},
        "err_H_r": {"type": "double", "description": "err"},
        "n_obs": {"type": "int", "description": "count"},
        "min_phase": {"type": "double", "description": "min phase"},
        "max_phase": {"type": "double", "description": "max phase"},
        "chi2red": {"type": "double", "description": "chi2"},
        "mean_astrometry": {"type": "double", "description": "astrometry"},
        "version": {"type": "str", "description": "version"},
    }
    info = pl.parse_ssoft_schema(schema)
    assert info["n_columns"] == 11
    assert info["groups"]["H"] == ["H_r"]
    assert info["groups"]["G"] == ["G_r"]
    assert info["groups"]["n_obs"] == ["n_obs"]
    assert "chi2red" in info["groups"]["fit_quality"]
    assert info["groups"]["astrometry"] == ["mean_astrometry"]
    assert info["columns"][0] == {"name": "sso_name", "type": "str", "description": "name"}
    with pytest.raises(ValueError):
        pl.parse_ssoft_schema(["not", "a", "dict"])


def test_select_ssoft_targets():
    def row(name, num, hr, nobs, pmin, pmax, jd):
        return {"sso_name": name, "sso_number": num, "H_r": hr, "n_obs": nobs, "min_phase": pmin, "max_phase": pmax, "last_jd": jd}

    rows = [
        row("A", 100001.0, 14.0, 100.0, 10.0, 20.0, 2461200.0),   # eligible
        row("B", 100002.0, 15.0, 60.0, 10.0, 16.0, 2461300.0),    # eligible, most recent
        row("C", None, 14.5, 200.0, 5.0, 25.0, 2461400.0),        # not numbered
        row("D", 100004.0, None, 200.0, 5.0, 25.0, 2461400.0),    # no H_r
        row("D2", 100005.0, 14.5, 10.0, 5.0, 25.0, 2461400.0),    # too few observations
        row("E", 100006.0, 14.5, 80.0, 10.0, 13.0, 2461400.0),    # phase span too small
        row("F", 100007.0, 16.0, 80.0, 10.0, 18.0, 2461250.0),    # eligible
    ]
    selected, stats = pl.select_ssoft_targets(rows, n_targets=3, min_obs=50, min_phase_span_deg=5.0)
    assert [s["sso_name"] for s in selected] == ["B", "F", "A"]
    assert all(isinstance(s["sso_number"], int) for s in selected)
    assert selected[0]["sso_number"] == 100002
    assert selected[0]["phase_span"] == pytest.approx(6.0)
    assert stats["n_rows"] == 7 and stats["n_with_name"] == 7 and stats["n_with_H_r"] == 6
    assert stats["n_numbered"] == 5 and stats["n_with_n_obs_ge_min"] == 4
    assert stats["n_with_phase_span_ge_min"] == 3 and stats["n_eligible"] == 3 and stats["n_selected"] == 3
    assert stats["criteria"]["min_n_obs"] == 50
    selected2, _ = pl.select_ssoft_targets(rows, n_targets=10)
    assert len(selected2) == 3  # fewer eligible rows than requested


def test_parse_horizons_json_and_records():
    payload = {"result": (
        "header stuff\n"
        " Date__(UT)__HR:MN:SC.fff, , , R.A._(ICRF), DEC__(ICRF),             delta,     deldot,     S-T-O,\n"
        "**************************************************************************************************\n"
        "$$SOE\n"
        " 2026-Apr-04 23:59:19.788, ,m, 09 59 48.86, +03 24 55.0,  2.45289345639950, 12.6487037,   12.5139,\n"
        " 2026-May-29 00:48:12.387, ,m, 10 07 35.87, -02 23 47.6,  3.01257321150425, 19.8499826,   18.9829,\n"
        "$$EOE\n"
        "Column meaning ..."
    )}
    recs = pl.parse_horizons_json(payload)
    assert len(recs) == 2
    assert recs[0]["R.A._(ICRF)"] == "09 59 48.86"
    hp = pl.parse_horizons_records(recs)
    assert hp["n"] == 2
    assert hp["ra_key"] == "R.A._(ICRF)" and hp["dec_key"] == "DEC__(ICRF)"
    assert hp["delta_key"] == "delta" and hp["alpha_key"] == "S-T-O"
    # RA is HMS hours -> degrees (x15); Dec is degrees (sign-aware)
    assert hp["ra_deg"][0] == pytest.approx(15.0 * (9 + 59 / 60 + 48.86 / 3600), abs=1e-6)
    assert hp["dec_deg"][0] == pytest.approx(3 + 24 / 60 + 55.0 / 3600, abs=1e-6)
    assert hp["dec_deg"][1] == pytest.approx(-(2 + 23 / 60 + 47.6 / 3600), abs=1e-6)
    assert hp["delta_au"][0] == pytest.approx(2.45289345639950, abs=1e-12)
    assert hp["alpha_deg"][1] == pytest.approx(18.9829)
    assert hp["jd_utc"][0] == pytest.approx(2461135.4995346, abs=1e-5)
    assert hp["date_str"][0] == "2026-Apr-04 23:59:19.788"
    # an observer table with a different header spelling (e.g. 'alpha') is still parsed
    alt = [{"Date__(UT)__HR:MN": "2026-Apr-04 23:59", "R.A._(ICRF)": "09 59 48.86", "DEC__(ICRF)": "+03 24 55.0",
            "delta": "2.45", "alpha": "12.5"}]
    hp_alt = pl.parse_horizons_records(alt)
    assert hp_alt["alpha_key"] == "alpha" and hp_alt["alpha_deg"][0] == pytest.approx(12.5)
    assert np.isnan(hp_alt["jd_utc"][0])
    assert pl.parse_horizons_records([])["n"] == 0
    with pytest.raises(ValueError):
        pl.parse_horizons_json({"result": "no ephemeris here"})


# --------------------------------------------------------------------------- plotting
def _fake_target(name, number, with_fit, seed=0):
    rng = np.random.default_rng(seed)
    bands = np.array(["r"] * 24 + ["g"] * 16 + ["i"] * 14, dtype=object)
    n = bands.size
    mjd = 61135.0 + np.sort(rng.uniform(0.0, 45.0, n))
    alpha = 12.0 + 6.0 * (mjd - mjd.min()) / 45.0 + rng.normal(0.0, 0.2, n)
    r_helio = np.full(n, 3.0)
    delta = np.full(n, 2.5)
    h_map = {"r": 14.0, "g": 14.7, "i": 13.8}
    sigma = 0.01
    m_red_true = np.array([h_map[b] for b in bands]) + pl.hg_phase_term(alpha, 0.15)
    mag_red = m_red_true + rng.normal(0.0, sigma, n)
    mag = mag_red + 5.0 * np.log10(r_helio * delta)
    flux = 10 ** ((31.4 - mag) / 2.5)
    flux_err = flux * sigma / (2.5 / np.log(10.0))
    phot_valid = np.ones(n, dtype=bool)
    if with_fit:
        joint = pl.fit_hg_multiband(bands, alpha, mag_red, np.full(n, sigma))
        per_band = {b: pl.fit_hg(alpha[bands == b], mag_red[bands == b], np.full(int((bands == b).sum()), sigma)) for b in ("g", "r", "i")}
        pc = {"attempted": True, "reason": None, "joint": joint, "per_band": per_band, "reference_band": "r",
              "ssoft_H_ref": 14.01, "ssoft_G_ref": 0.15, "ssoft_err_H_ref": 0.1}
    else:
        pc = {"attempted": False, "reason": "fit not attempted: insufficient phase-angle coverage — 2 valid detection(s) spanning 1.00 deg", "joint": None,
              "per_band": {}, "reference_band": "r", "ssoft_H_ref": 14.5, "ssoft_G_ref": None, "ssoft_err_H_ref": None}
    sep = np.abs(rng.normal(0.05, 0.03, n))
    return {
        "name": name, "number": number, "mjd": mjd, "mag": mag, "mag_err": flux_err * (2.5 / np.log(10.0)) / flux,
        "band": bands, "phot_valid": phot_valid, "alpha": alpha, "m_red": pl.reduced_magnitude(mag, r_helio, delta),
        "resid_mjd": mjd, "sep": sep, "dra": rng.normal(0.0, 0.05, n), "ddec": rng.normal(0.0, 0.04, n),
        "resid_summary": pl.compute_residuals(np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n))["summary"] | {"median_arcsec": float(np.median(sep)), "rms_arcsec": float(np.sqrt(np.mean(sep ** 2))), "max_arcsec": float(sep.max()), "n": n},
        "phase_curve": pc,
    }


def test_make_summary_plot(tmp_path):
    targets = [_fake_target("2099 AB1", 100001, True, seed=1), _fake_target("2099 CD2", 100002, False, seed=2)]
    out = tmp_path / "summary.png"
    pl.make_summary_plot(out, targets, title="synthetic test figure", dpi=80)
    assert out.exists() and out.stat().st_size > 10_000
    # a target without residual points must still render
    t3 = _fake_target("2099 EF3", 100003, False, seed=3)
    t3["sep"] = np.array([]); t3["dra"] = np.array([]); t3["ddec"] = np.array([]); t3["resid_mjd"] = np.array([])
    out2 = tmp_path / "summary_noresid.png"
    pl.make_summary_plot(out2, [t3], title=None, dpi=60)
    assert out2.exists() and out2.stat().st_size > 5_000
    with pytest.raises(ValueError):
        pl.make_summary_plot(tmp_path / "empty.png", [])


# --------------------------------------------------------------------------- optional cached real data
def test_cached_real_fink_sso_if_present():
    hits = sorted(CACHE_DIR.glob("fink_sso_*.bin"))
    if not hits:
        pytest.skip("no cached Fink SSO light curve available")
    dets = json.loads(hits[0].read_text(encoding="utf-8"))
    lc = pl.parse_fink_sso(dets)
    assert lc["n_rows"] >= 10
    assert lc["prefix"] == "r:"
    assert lc["flux_kind"] == "psf"
    assert set(lc["band_counts"]).issubset(set("ugrizy"))
    assert lc["has_ephemeris_columns"] is True
    assert lc["designation"] and lc["sso_name_fink"]
    assert np.isfinite(lc["mag"][lc["phot_valid"]]).all()
    assert (lc["mag"][lc["phot_valid"]] > 5).all() and (lc["mag"][lc["phot_valid"]] < 30).all()
    s = pl.lightcurve_summary(lc)
    assert s["n_detections"] == lc["n_rows"] and s["arc_days"] > 0
    assert s["phase_max_deg"] > s["phase_min_deg"]


def test_cached_real_ssoft_table_if_present():
    hits = sorted(CACHE_DIR.glob("fink_ssoft_table_selected_columns.bin"))
    if not hits:
        pytest.skip("no cached SSoFT table available")
    rows = json.loads(hits[0].read_text(encoding="utf-8"))
    assert len(rows) > 1000
    selected, stats = pl.select_ssoft_targets(rows, n_targets=5)
    assert len(selected) == 5
    assert all(s["sso_name"] and isinstance(s["sso_number"], int) and s["H_r"] is not None for s in selected)
    assert stats["n_eligible"] >= 5
    jds = [s["last_jd"] for s in selected]
    assert jds == sorted(jds, reverse=True)


def test_cached_real_horizons_if_present():
    hits = sorted(CACHE_DIR.glob("horizons_*_tlist_0.bin"))
    if not hits:
        pytest.skip("no cached Horizons response available")
    payload = json.loads(hits[0].read_text(encoding="utf-8"))
    recs = pl.parse_horizons_json(payload)
    hp = pl.parse_horizons_records(recs)
    assert hp["n"] >= 10
    assert np.isfinite(hp["ra_deg"]).all() and ((hp["ra_deg"] >= 0) & (hp["ra_deg"] < 360)).all()
    assert np.isfinite(hp["dec_deg"]).all() and ((hp["dec_deg"] > -90) & (hp["dec_deg"] < 90)).all()
    assert np.isfinite(hp["delta_au"]).all() and (hp["delta_au"] > 0.01).all()
    assert np.isfinite(hp["alpha_deg"]).all() and ((hp["alpha_deg"] > 0) & (hp["alpha_deg"] < 90)).all()
    assert np.isfinite(hp["jd_utc"]).all()
