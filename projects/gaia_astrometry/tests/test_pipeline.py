"""Unit tests for the Gaia astrometry pipeline.

Synthetic tests cover Gaia record parsing, RUWE / excess-noise flagging, NSS
solution summarising, Horizons and SSO parsing, epoch/phase conversions,
astrometric prediction, (O-C) residuals and plotting without network access.
Optional tests use the cached real responses when the pipeline has been run.
"""
from __future__ import annotations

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

import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("gaia_astrometry_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["gaia_astrometry_pipeline"] = pl
_spec.loader.exec_module(pl)

CACHE_DIR = ROOT / "data" / "cache" / "gaia_astrometry"


# --------------------------------------------------------------------------- Gaia source parsing
def test_parse_gaia_source_preserves_large_source_id_and_types():
    rec = {
        "source_id": 704967037090946688,
        "ra": "133.146760620834",
        "dec": 28.329783000362703,
        "parallax": 79.44818,
        "parallax_error": 0.0429,
        "pmra": -485.68,
        "pmdec": -233.52,
        "ruwe": "0.8584381",
        "astrometric_excess_noise": 0.1936,
        "astrometric_excess_noise_sig": 50.69,
        "phot_g_mean_mag": 5.733,
        "bp_rp": 0.9,
        "non_single_star": 0,
        "astrometric_params_solved": 31,
        "radial_velocity": None,
    }
    out = pl.parse_gaia_source(rec)
    assert out["source_id"] == 704967037090946688
    assert isinstance(out["source_id"], int)
    assert out["ra"] == pytest.approx(133.146760620834)
    assert out["ruwe"] == pytest.approx(0.8584381)
    assert out["radial_velocity"] is None
    assert out["astrometric_solution"] == "5-parameter"

    out6 = pl.parse_gaia_source({"source_id": 1, "astrometric_params_solved": 95, "ruwe": None})
    assert out6["astrometric_solution"] == "6-parameter (pseudocolour)"
    assert out6["ruwe"] is None
    assert pl.astrometric_solution_label(None) == "unknown"


def test_select_nearest_source_and_separation():
    ra0, dec0 = 150.0, 0.0
    cands = [
        {"source_id": 11, "ra": ra0 + 10.0 / 3600.0, "dec": dec0, "phot_g_mean_mag": 9.0},
        {"source_id": 22, "ra": ra0, "dec": dec0 + 1.0 / 3600.0, "phot_g_mean_mag": 8.0},
        {"source_id": 33, "ra": None, "dec": dec0},
    ]
    best = pl.select_nearest_source(cands, ra0, dec0)
    assert best["source_id"] == 22
    assert best["separation_arcsec"] == pytest.approx(1.0, abs=1e-6)
    assert best["n_candidates"] == 2
    assert pl.select_nearest_source([], ra0, dec0) is None


# --------------------------------------------------------------------------- flagging
def test_flag_astrometry_ruwe_and_excess_noise():
    both = pl.flag_astrometry({"ruwe": 1.5, "astrometric_excess_noise": 0.5, "astrometric_excess_noise_sig": 6.0})
    assert both["ruwe_flag"] is True and both["excess_noise_flag"] is True and both["any_flag"] is True
    assert both["flags"] == ["RUWE>1.4", "excess_noise_sig>5"]

    # thresholds are strict inequalities
    edge = pl.flag_astrometry({"ruwe": 1.4, "astrometric_excess_noise": 0.2, "astrometric_excess_noise_sig": 5.0})
    assert edge["ruwe_flag"] is False and edge["excess_noise_flag"] is False and edge["any_flag"] is False
    assert edge["flags"] == []

    # a large significance with zero excess noise is not a flag
    zero_exn = pl.flag_astrometry({"ruwe": 0.99, "astrometric_excess_noise": 0.0, "astrometric_excess_noise_sig": 99.0})
    assert zero_exn["excess_noise_flag"] is False

    missing = pl.flag_astrometry({"ruwe": None, "astrometric_excess_noise": None, "astrometric_excess_noise_sig": None})
    assert missing["ruwe_flag"] is False and missing["excess_noise_flag"] is False

    custom = pl.flag_astrometry({"ruwe": 1.3, "astrometric_excess_noise": 0.4, "astrometric_excess_noise_sig": 4.0},
                                ruwe_threshold=1.2, excess_noise_sig_threshold=3.0)
    assert custom["ruwe_flag"] is True and custom["excess_noise_flag"] is True


# --------------------------------------------------------------------------- NEA host sample
def test_parse_host_sample_groups_planets_per_host():
    rows = [
        {"hostname": "51 Peg", "pl_name": "51 Peg b", "ra": 344.3675, "dec": 20.7691, "sy_vmag": 5.45,
         "sy_pnum": 1, "sy_pmra": 207.4, "sy_pmdec": 62.1, "sy_plx": 64.6, "sy_dist": 15.5,
         "pl_orbper": 4.23, "pl_rade": 14.1, "pl_bmasse": 193.88, "discoverymethod": "Radial Velocity"},
        {"hostname": "HD 142", "pl_name": "HD 142 b", "ra": 0.0, "dec": -49.0, "sy_vmag": 5.7, "sy_pnum": 2,
         "sy_pmra": 1.0, "sy_pmdec": 2.0, "sy_plx": 12.0, "sy_dist": 25.0,
         "pl_orbper": 350.0, "pl_rade": 13.0, "pl_bmasse": 82.64, "discoverymethod": "Radial Velocity"},
        {"hostname": "HD 142", "pl_name": "HD 142 c", "ra": 0.0, "dec": -49.0, "sy_vmag": 5.7, "sy_pnum": 2,
         "sy_pmra": 1.0, "sy_pmdec": 2.0, "sy_plx": 12.0, "sy_dist": 25.0,
         "pl_orbper": 600.0, "pl_rade": None, "pl_bmasse": None, "discoverymethod": "Radial Velocity"},
    ]
    hosts = pl.parse_host_sample(rows)
    assert len(hosts) == 2
    by = {h["hostname"]: h for h in hosts}
    assert by["51 Peg"]["n_planet_rows"] == 1
    assert by["51 Peg"]["planets"][0]["pl_bmasse_jup"] == pytest.approx(193.88 / 317.828, rel=1e-6)
    assert by["HD 142"]["n_planet_rows"] == 2
    assert by["HD 142"]["planet_names"] == ["HD 142 b", "HD 142 c"]
    assert by["HD 142"]["min_period_days"] == 350.0 and by["HD 142"]["max_period_days"] == 600.0
    assert by["HD 142"]["max_planet_mass_jup"] == pytest.approx(82.64 / 317.828, rel=1e-6)
    assert by["HD 142"]["discovery_methods"] == ["Radial Velocity"]


# --------------------------------------------------------------------------- NSS / Hipparcos
def test_decode_nss_flags():
    assert pl.decode_nss_flags(192) == ["RV available (bit 6)", "RV used for perspective-acceleration correction (bit 7)"]
    assert pl.decode_nss_flags(64) == ["RV available (bit 6)"]
    assert pl.decode_nss_flags(0) == []
    assert pl.decode_nss_flags(None) == []
    assert pl.decode_nss_flags(1) == ["flag bit 0 set"]


def test_summarise_nss_and_acceleration():
    rows = [
        {"source_id": 637329067477530368, "nss_solution_type": "OrbitalTargetedSearchValidated",
         "period": 850.8379, "period_error": 112.527, "eccentricity": 0.3693, "eccentricity_error": 0.1499,
         "semi_amplitude_primary": None, "mass_ratio": None, "significance": 12.1195, "flags": 192,
         "goodness_of_fit": -0.4627, "efficiency": 0.2750, "inclination": None, "arg_periastron": None,
         "astrometric_n_obs_al": 411, "astrometric_n_good_obs_al": 411, "rv_n_obs_primary": None},
        {"source_id": 5, "nss_solution_type": "SB1", "period": 10.0, "flags": 64, "significance": 3.0},
    ]
    out = pl.summarise_nss(rows)
    first = out[0]
    assert first["source_id"] == 637329067477530368
    assert first["period_days"] == pytest.approx(850.8379)
    assert first["eccentricity"] == pytest.approx(0.3693)
    assert first["significance"] == pytest.approx(12.1195)
    assert first["flags_decoded"] == ["RV available (bit 6)", "RV used for perspective-acceleration correction (bit 7)"]
    assert first["cycles_in_dr3_baseline"] == pytest.approx(1038.0 / 850.8379)
    assert first["is_astrometric_orbit"] is True and first["is_targeted_search"] is True and first["validated"] is True
    assert first["mass_ratio"] is None and first["semi_amplitude_primary"] is None
    assert out[1]["is_astrometric_orbit"] is False and out[1]["validated"] is False
    assert out[1]["eccentricity"] is None

    acc = pl.summarise_acceleration([
        {"source_id": 9, "nss_solution_type": "Acceleration7", "significance": 22.7, "flags": 64,
         "goodness_of_fit": 7.5, "accel_ra": 0.3, "accel_dec": 0.4, "astrometric_n_obs_al": 560,
         "astrometric_n_good_obs_al": 539},
    ])
    assert acc[0]["accel_magnitude"] == pytest.approx(0.5)
    assert acc[0]["flags_decoded"] == ["RV available (bit 6)"]


def test_parse_hipparcos_links():
    links = pl.parse_hipparcos_links([
        {"source_id": 2835207319109249920, "original_ext_source_id": 113357, "angular_distance": 0.0057,
         "number_of_neighbours": 1, "xm_flag": 8},
        {"source_id": 4792774797545800832, "original_ext_source_id": 27321, "angular_distance": 0.0064,
         "number_of_neighbours": 1, "xm_flag": 8},
    ])
    assert set(links) == {2835207319109249920, 4792774797545800832}
    assert links[2835207319109249920]["hip_number"] == 113357
    assert links[4792774797545800832]["angular_distance_arcsec"] == pytest.approx(0.0064)


# --------------------------------------------------------------------------- time / phase helpers
def test_horizons_date_parsing():
    assert pl.parse_horizons_date_to_jd("2014-Sep-20 00:00") == pytest.approx(2456920.5, abs=1e-9)
    assert pl.parse_horizons_date_to_jd("2014-Oct-19 08:19:31.814") == pytest.approx(
        2456949.5 + (8 * 3600 + 19 * 60 + 31.814) / 86400.0, abs=1e-8)
    assert pl.parse_horizons_date_to_jd('"2017-Feb-10 00:00"') == pytest.approx(2457794.5, abs=1e-9)
    with pytest.raises(ValueError):
        pl.parse_horizons_date_to_jd("not a date")


def test_sso_epoch_conversion_and_julian_year():
    assert pl.sso_epoch_utc_to_jd(1752.3468963123976) == pytest.approx(2456949.846896312, abs=1e-9)
    arr = pl.sso_epoch_utc_to_jd(np.array([0.0, 2365.889560436689]))
    assert arr[0] == pytest.approx(2455197.5) and arr[1] == pytest.approx(2457563.3895604367, abs=1e-9)
    assert pl.julian_year_to_jd(2000.0) == pytest.approx(2451545.0)
    assert pl.julian_year_to_jd(2016.0) == pytest.approx(2451545.0 + 16 * 365.25)
    assert pl.jd_to_julian_year(2451545.0 + 16 * 365.25) == pytest.approx(2016.0)
    assert pl.jd_to_julian_year(pl.julian_year_to_jd(2016.89)) == pytest.approx(2016.89)


def test_orbit_phase_logic():
    period, t0 = 100.0, 2457000.0
    assert pl.orbit_phase(t0, period, t0) == pytest.approx(0.0)
    assert pl.orbit_phase(t0 + 1.25 * period, period, t0) == pytest.approx(0.25)
    assert pl.orbit_phase(t0 - 0.1 * period, period, t0) == pytest.approx(0.9)
    phases = pl.orbit_phase(np.array([t0, t0 + 0.5 * period, t0 + 1.999 * period]), period, t0)
    assert phases == pytest.approx([0.0, 0.5, 0.999])
    with pytest.raises(ValueError):
        pl.orbit_phase(t0, 0.0, t0)


# --------------------------------------------------------------------------- Horizons / SSO parsing
def test_parse_horizons_ephemeris_units_and_sorting():
    records = [
        {"Date__(UT)__HR:MN": "2014-Sep-21 00:00", "R.A._(ICRF)": "18 15 42.29", "DEC__(ICRF)": "-22 32 35.0",
         "delta": "1.37139748825524"},
        {"Date__(UT)__HR:MN": "2014-Sep-20 00:00", "R.A._(ICRF)": "18 14 21.04", "DEC__(ICRF)": "-22 38 03.7",
         "delta": "1.36079947783776"},
        {"Date__(UT)__HR:MN": "2014-Sep-22 00:00", "R.A._(ICRF)": "bad", "DEC__(ICRF)": "-22 27 00.0",
         "delta": "1.382"},
    ]
    eph = pl.parse_horizons_ephemeris(records)
    assert eph["n_records"] == 3 and eph["n_used"] == 2
    assert eph["jd"][0] == pytest.approx(2456920.5)
    assert eph["jd"][1] == pytest.approx(2456921.5)
    assert eph["ra_deg"][0] == pytest.approx(15.0 * (18 + 14 / 60 + 21.04 / 3600), abs=1e-9)
    assert eph["dec_deg"][0] == pytest.approx(-(22 + 38 / 60 + 3.7 / 3600), abs=1e-9)
    assert eph["delta_au"][0] == pytest.approx(1.36079947783776)
    assert pl.parse_horizons_ra_hours("00 01 00") == pytest.approx(0.25)
    assert pl.sexagesimal_to_deg("-00 30 00") == pytest.approx(-0.5)


def test_parse_sso_observations_filters_and_sorts():
    rows = [
        {"number_mp": 433, "denomination": "eros", "epoch_utc": 1791.3, "ra": 304.25, "dec": -15.15, "g_mag": 14.2,
         "x_gaia_geocentric": 0.008, "y_gaia_geocentric": 0.004, "z_gaia_geocentric": 0.002,
         "ra_error_random": 400.0, "dec_error_random": 450.0, "ra_error_systematic": 1.4,
         "dec_error_systematic": 1.7},
        {"number_mp": 433, "denomination": "eros", "epoch_utc": 1752.3, "ra": 284.97, "dec": -19.99, "g_mag": None,
         "x_gaia_geocentric": 0.0078, "y_gaia_geocentric": 0.0044, "z_gaia_geocentric": 0.0026,
         "ra_error_random": 391.0, "dec_error_random": 471.0, "ra_error_systematic": 1.47,
         "dec_error_systematic": 1.77},
        {"number_mp": 433, "denomination": "eros", "epoch_utc": 1800.0, "ra": 310.0, "dec": None, "g_mag": 14.0},
    ]
    obs = pl.parse_sso_observations(rows)
    assert obs["n_records"] == 3 and obs["n_used"] == 2 and obs["n_dropped"] == 1
    assert obs["number_mp"] == 433 and obs["denomination"] == "eros"
    assert obs["jd_utc"][0] == pytest.approx(2456949.8, abs=1e-9)
    assert obs["jd_utc"][1] == pytest.approx(2456988.8, abs=1e-9)
    assert np.isnan(obs["g_mag"][0]) and obs["g_mag"][1] == pytest.approx(14.2)
    assert obs["ra_error_random_mas"][0] == pytest.approx(391.0)
    assert obs["x_gaia_au"][1] == pytest.approx(0.008)


# --------------------------------------------------------------------------- prediction & residuals
def _synthetic_ephemeris(n_days: int = 80, wrap: bool = True):
    """Smooth analytic sky path used as a stand-in for a Horizons ephemeris."""
    t = 2457000.0 + np.arange(n_days, dtype=float)
    dt = t - t[0]
    ra_unwrapped = 300.0 + 2.0 * dt + 0.02 * dt ** 2
    dec = 20.0 - 0.1 * dt + 0.0005 * dt ** 2
    delta = 1.5 + 0.002 * dt
    ra = (ra_unwrapped % 360.0) if wrap else ra_unwrapped
    return {"jd": t, "ra_deg": ra, "dec_deg": dec, "delta_au": delta}, ra_unwrapped, dec, delta


def test_predict_geocentric_interpolates_and_handles_ra_wrap():
    ephem, ra_true, dec_true, delta_true = _synthetic_ephemeris()
    # the RA path crosses 360 deg, so this also checks unwrapping
    assert np.any(np.diff(ephem["ra_deg"]) < -180.0)
    t_eval = ephem["jd"][5:-5] + 0.37
    dt = t_eval - ephem["jd"][0]
    ra_pred, dec_pred, delta_pred = pl.predict_geocentric(ephem, t_eval)
    assert np.allclose(ra_pred, (300.0 + 2.0 * dt + 0.02 * dt ** 2) % 360.0, atol=1e-9)
    assert np.allclose(dec_pred, 20.0 - 0.1 * dt + 0.0005 * dt ** 2, atol=1e-9)
    assert np.allclose(delta_pred, 1.5 + 0.002 * dt, atol=1e-9)
    # exact grid points are reproduced too
    ra_grid, dec_grid, _ = pl.predict_geocentric(ephem, ephem["jd"])
    assert np.allclose(ra_grid, ephem["ra_deg"], atol=1e-9)
    assert np.allclose(dec_grid, ephem["dec_deg"], atol=1e-9)
    # extrapolation outside the grid must raise rather than return nonsense
    with pytest.raises(ValueError):
        pl.predict_geocentric(ephem, [ephem["jd"][0] - 10.0])
    with pytest.raises(ValueError):
        pl.predict_geocentric(ephem, [ephem["jd"][-1] + 10.0])


def test_gaia_parallax_shift_magnitude_and_sign():
    ra2, dec2 = pl.gaia_parallax_shift(0.0, 0.0, 1.5, 0.0, 0.01, 0.0)
    expected_shift = np.degrees(np.arctan(0.01 / 1.5)) * 3600.0  # ~1375 arcsec
    sep = pl.angular_sep_arcsec(0.0, 0.0, ra2, dec2)
    assert sep == pytest.approx(expected_shift, rel=1e-6)
    assert ra2 % 360.0 == pytest.approx((360.0 - np.degrees(np.arctan(0.01 / 1.5))) % 360.0, abs=1e-9)
    assert dec2 == pytest.approx(0.0, abs=1e-12)
    # zero Gaia offset leaves the direction unchanged
    ra0, dec0 = pl.gaia_parallax_shift(123.4, -21.5, 1.5, 0.0, 0.0, 0.0)
    assert ra0 == pytest.approx(123.4) and dec0 == pytest.approx(-21.5)
    # vectorised call returns the same answer
    ra_v, dec_v = pl.gaia_parallax_shift(np.array([0.0, 0.0]), np.array([0.0, 0.0]), np.array([1.5, 1.5]),
                                         np.array([0.0, 0.0]), np.array([0.01, 0.0]), np.array([0.0, 0.0]))
    assert ra_v[0] == pytest.approx(ra2) and ra_v[1] == pytest.approx(0.0)


def test_predict_gaia_positions_and_residuals():
    ephem, _, _, _ = _synthetic_ephemeris()
    jd = ephem["jd"][10:30:2] + 0.25
    n = jd.size
    zeros = np.zeros(n)
    obs_geo = {"jd_utc": jd, "x_gaia_au": zeros, "y_gaia_au": zeros, "z_gaia_au": zeros}
    pred_geo = pl.predict_gaia_positions(ephem, obs_geo, include_light_time=True)
    ra_geo, dec_geo, _ = pl.predict_geocentric(ephem, jd)
    assert np.allclose(pred_geo["ra_deg"], ra_geo) and np.allclose(pred_geo["dec_deg"], dec_geo)
    assert np.allclose(pred_geo["light_time_correction_days"], 0.0)

    # add Gaia's L2 offset: predicted direction must shift by ~0.01/1.5 rad ~ 1146 arcsec
    r = np.array([0.008, 0.004, 0.002])
    obs = {"jd_utc": jd, "x_gaia_au": np.full(n, r[0]), "y_gaia_au": np.full(n, r[1]),
           "z_gaia_au": np.full(n, r[2])}
    pred = pl.predict_gaia_positions(ephem, obs, include_light_time=True)
    pred_nolt = pl.predict_gaia_positions(ephem, obs, include_light_time=False)
    shift = pl.angular_sep_arcsec(pred["ra_geocentric_deg"], pred["dec_geocentric_deg"], pred["ra_deg"], pred["dec_deg"])
    # |r_Gaia| = 0.0092 au at ~1.5-1.7 au gives a shift of order 1000 arcsec (varies with the angle to the line of sight)
    assert np.all(shift > 200.0) and np.all(shift < 1500.0)
    assert np.all(shift < np.degrees(np.arctan(0.01 / 1.5)) * 3600.0 * 1.05)
    # light-time correction is a few seconds at L2 and non-zero
    lt = pred["light_time_correction_days"] * 86400.0
    assert np.all(np.abs(lt) < 6.0) and np.any(np.abs(lt) > 0.5)
    assert not np.allclose(pred["ra_deg"], pred_nolt["ra_deg"], atol=1e-7)

    # residuals of the prediction against itself are zero
    zero = pl.compute_residuals({"ra_deg": pred["ra_deg"], "dec_deg": pred["dec_deg"]}, pred)
    assert zero["stats"]["n"] == n
    assert zero["stats"]["median_sep_arcsec"] == pytest.approx(0.0, abs=1e-9)
    assert zero["stats"]["max_sep_arcsec"] == pytest.approx(0.0, abs=1e-9)

    # inject a known offset: +0.2 arcsec in RA*cos(dec), -0.3 arcsec in Dec
    dec_true = pred["dec_deg"]
    ra_obs = pred["ra_deg"] + 0.2 / (3600.0 * np.cos(np.radians(dec_true)))
    dec_obs = dec_true - 0.3 / 3600.0
    res = pl.compute_residuals({"ra_deg": ra_obs, "dec_deg": dec_obs}, pred)
    assert np.allclose(res["dra_cosdec_arcsec"], 0.2, atol=1e-6)
    assert np.allclose(res["ddec_arcsec"], -0.3, atol=1e-6)
    assert np.allclose(res["sep_arcsec"], np.hypot(0.2, 0.3), atol=1e-3)
    st = res["stats"]
    assert st["median_sep_arcsec"] == pytest.approx(np.hypot(0.2, 0.3), abs=1e-3)
    assert st["rms_sep_arcsec"] == pytest.approx(np.hypot(0.2, 0.3), abs=1e-3)
    assert st["mean_dra_cosdec_arcsec"] == pytest.approx(0.2, abs=1e-6)
    assert st["mean_ddec_arcsec"] == pytest.approx(-0.3, abs=1e-6)


def test_compute_residuals_handles_ra_wraparound():
    pred = {"ra_deg": np.array([359.9999, 0.0001]), "dec_deg": np.array([0.0, 0.0])}
    obs = {"ra_deg": np.array([0.0001, 359.9999]), "dec_deg": np.array([0.0, 0.0])}
    res = pl.compute_residuals(obs, pred)
    expected = 0.0002 * 3600.0  # 0.72 arcsec, not -1296000 arcsec
    assert np.allclose(res["dra_cosdec_arcsec"], [expected, -expected], atol=1e-6)
    assert np.allclose(res["sep_arcsec"], expected, atol=1e-6)


# --------------------------------------------------------------------------- plotting
def test_plot_functions_write_png(tmp_path):
    hosts = [
        {"hostname": "ups And", "ruwe": 7.25, "astrometric_excess_noise_mas": 1.21,
         "astrometric_excess_noise_sig": 2365.0, "nss_types": [], "flagged": True},
        {"hostname": "HD 81040", "ruwe": 1.60, "astrometric_excess_noise_mas": 0.25,
         "astrometric_excess_noise_sig": 55.0, "nss_types": ["OrbitalTargetedSearchValidated"], "flagged": True},
        {"hostname": "HD 142", "ruwe": 0.84, "astrometric_excess_noise_mas": 0.2,
         "astrometric_excess_noise_sig": 158.0, "nss_types": ["OrbitalTargetedSearch"], "flagged": False},
        {"hostname": "51 Peg", "ruwe": 1.06, "astrometric_excess_noise_mas": 0.44,
         "astrometric_excess_noise_sig": 277.0, "nss_types": [], "flagged": False},
    ]
    p1 = tmp_path / "hosts.png"
    pl.make_host_indicators_plot(p1, hosts)
    assert p1.exists() and p1.stat().st_size > 5000

    rng = np.random.default_rng(7)
    jd = 2456949.8 + np.sort(rng.uniform(0.0, 900.0, 40))
    dra = rng.normal(0.0, 0.2, 40)
    ddec = rng.normal(0.0, 0.2, 40)
    sep = np.hypot(dra, ddec)
    p2 = tmp_path / "sso.png"
    pl.make_sso_residuals_plot(p2, jd, dra, ddec, sep, asteroid_label="(433) Eros")
    assert p2.exists() and p2.stat().st_size > 5000


# --------------------------------------------------------------------------- optional cached real data
def _cached_json(name: str):
    p = CACHE_DIR / name
    if not p.exists():
        pytest.skip(f"cached response {name} not available (run the pipeline first)")
    return json.loads(p.read_text(encoding="utf-8"))


def test_cached_real_nea_host_sample_if_present():
    rows = _cached_json("nea_host_sample_final_v1.bin")
    hosts = pl.parse_host_sample(rows)
    names = {h["hostname"] for h in hosts}
    assert len(hosts) == 16
    assert {"51 Peg", "ups And", "tau Boo", "55 Cnc", "HD 209458", "HD 189733", "gam Cep", "iot Dra",
            "HD 39091", "HD 80606", "HD 206893", "bet Pic", "HR 8799", "HD 142", "HD 81040", "HD 162020"} <= names
    assert len(rows) == 33  # 16 hosts; HD 142, 55 Cnc, ups And, bet Pic, iot Dra, HD 206893, HD 39091 and HR 8799 have multiple rows


def test_cached_real_gaia_cone_51_peg_if_present():
    payload = _cached_json("gaia_cone_full_51_Peg.bin")
    rows = pl.parse_tap_json(payload)
    best = pl.select_nearest_source(rows, 344.3675399, 20.7690958)
    assert best is not None
    assert best["source_id"] == 2835207319109249920
    assert best["separation_arcsec"] < 0.5
    assert 1.0 < best["ruwe"] < 1.1
    flags = pl.flag_astrometry(best)
    assert flags["ruwe_flag"] is False and flags["excess_noise_flag"] is True


def test_cached_real_eros_sso_observations_if_present():
    payload = _cached_json("gaia_sso_eros_433_observations_final.bin")
    rows = pl.parse_tap_json(payload)
    obs = pl.parse_sso_observations(rows)
    assert obs["number_mp"] == 433 and obs["denomination"] == "eros"
    assert obs["n_records"] == 128 and obs["n_used"] == 128
    assert 2456949.0 < obs["jd_utc"].min() < 2456951.0
    assert 2457874.0 < obs["jd_utc"].max() < 2457877.0
    assert np.all(np.diff(obs["jd_utc"]) >= 0.0)
    assert np.all(np.abs(obs["x_gaia_au"]) < 0.02)
    assert np.all(np.abs(obs["y_gaia_au"]) < 0.02)
    assert np.all(np.abs(obs["z_gaia_au"]) < 0.02)
