"""Unit tests for the Hipparcos-Gaia proper-motion anomaly pipeline.

Synthetic stars with known positions, proper motions and injected constant
accelerations verify the numerical machinery without network access.  An
optional test parses the real cached VizieR / Gaia responses when present.
"""
from __future__ import annotations

import glob
import json
import math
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

_spec = _ilu.spec_from_file_location("hipparcos_astrometry_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["hipparcos_astrometry_pipeline"] = pl
_spec.loader.exec_module(pl)


# --------------------------------------------------------------------------- helpers
def make_star(ra=100.0, dec=20.0, pm=(50.0, -30.0), *, e_pm_hip=(0.5, 0.5), e_pm_gaia=(0.05, 0.05),
              e_pos_hip=(0.5, 0.5), e_pos_gaia=(0.05, 0.05), acceleration=(0.0, 0.0),
              dt=pl.DELTA_T_YR):
    """Build synthetic (hip, gaia) dicts in the internal schema.

    A constant acceleration ``acceleration`` (mas/yr^2, in RA* and Dec) adds
    0.5 * a * dt^2 to the Gaia-minus-Hipparcos position offset and a * dt to
    the Gaia proper motion relative to the Hipparcos proper motion.
    """
    a_ra, a_dec = acceleration
    dra_star_mas = pm[0] * dt + 0.5 * a_ra * dt ** 2
    ddec_mas = pm[1] * dt + 0.5 * a_dec * dt ** 2
    dec_g = dec + ddec_mas / pl.MAS_PER_DEG
    ra_g = ra + dra_star_mas / pl.MAS_PER_DEG / math.cos(math.radians(0.5 * (dec + dec_g)))
    hip = {
        "hip": 1, "ra": ra, "dec": dec,
        "e_ra": e_pos_hip[0], "e_dec": e_pos_hip[1],
        "parallax": 50.0, "e_parallax": 0.5,
        "pmra": pm[0], "e_pmra": e_pm_hip[0],
        "pmdec": pm[1], "e_pmdec": e_pm_hip[1],
        "hpmag": 5.0, "bv": 0.6,
    }
    gaia = {
        "source_id": 123456789, "ra": ra_g, "dec": dec_g,
        "e_ra": e_pos_gaia[0], "e_dec": e_pos_gaia[1],
        "parallax": 50.0, "e_parallax": 0.05,
        "pmra": pm[0] + a_ra * dt, "e_pmra": e_pm_gaia[0],
        "pmdec": pm[1] + a_dec * dt, "e_pmdec": e_pm_gaia[1],
        "ruwe": 1.0, "gmag": 4.8, "radial_velocity": 0.0,
    }
    return hip, gaia


# --------------------------------------------------------------------------- parsing
def test_parse_vizier_tsv_skips_units_and_dashes():
    text = (
        "#\n#   VizieR Astronomical Server\n"
        "HIP\tRArad\tDErad\tPlx\tpmRA\tpmDE\n"
        " \tdeg\tdeg\tmas\tmas/yr\tmas/yr\n"
        "------\t------------\t------------\t-------\t--------\t--------\n"
        "113357\t344.36604474\t+20.76868422\t64.07\t207.25\t60.34\n"
        "999999\t\t\t\t\t\n"
    )
    rows = pl.parse_vizier_tsv(text)
    assert len(rows) == 2
    r = rows[0]
    assert r["HIP"] == 113357 and isinstance(r["HIP"], int)
    assert r["RArad"] == pytest.approx(344.36604474)
    assert r["DErad"] == pytest.approx(20.76868422)
    assert r["Plx"] == pytest.approx(64.07)
    # blank cells become None; select_hip_match() ignores such rows
    assert rows[1]["HIP"] == 999999 and rows[1]["RArad"] is None
    assert pl.parse_vizier_tsv("no data here") == []


def test_parse_gaia_tap_json():
    payload = {
        "metadata": [{"name": "source_id"}, {"name": "pmra"}, {"name": "pmdec"}, {"name": "ruwe"}],
        "data": [[2835207319109249920, 207.3277, 61.1642, None]],
    }
    rows = pl.parse_gaia_tap_json(payload)
    assert len(rows) == 1
    assert rows[0]["source_id"] == 2835207319109249920
    assert rows[0]["pmra"] == pytest.approx(207.3277)
    assert rows[0]["ruwe"] is None


def test_normalise_rows():
    hip = pl.normalise_hip_row({"HIP": 113357, "RArad": 344.366, "DErad": 20.768, "e_RArad": 0.29,
                                "e_DErad": 0.16, "Plx": 64.07, "e_Plx": 0.38, "pmRA": 207.25,
                                "e_pmRA": 0.31, "pmDE": 60.34, "e_pmDE": 0.30, "Hpmag": 5.58, "B-V": 0.66})
    assert hip["hip"] == 113357 and hip["e_ra"] == pytest.approx(0.29)
    assert hip["pmra"] == pytest.approx(207.25) and hip["bv"] == pytest.approx(0.66)
    gaia = pl.normalise_gaia_row({"source_id": 42, "ra": 344.367, "dec": 20.769, "ra_error": 0.05,
                                  "dec_error": 0.06, "parallax": 64.4, "parallax_error": 0.08,
                                  "pmra": 207.33, "pmra_error": 0.09, "pmdec": 61.16,
                                  "pmdec_error": 0.07, "ruwe": 1.06, "phot_g_mean_mag": 5.28,
                                  "radial_velocity": -33.3})
    assert gaia["source_id"] == 42 and gaia["e_ra"] == pytest.approx(0.05)
    assert gaia["pmdec"] == pytest.approx(61.16) and gaia["ruwe"] == pytest.approx(1.06)


# --------------------------------------------------------------------------- epoch propagation / geometry
def test_propagate_position_basic_and_cos_dec():
    ra, dec = pl.propagate_position(0.0, 0.0, 1000.0, 500.0, 10.0)
    assert ra == pytest.approx(10.0 / 3600.0, rel=1e-12)
    assert dec == pytest.approx(5.0 / 3600.0, rel=1e-12)
    # at dec = 60 deg, cos(dec) = 0.5 so the RA displacement doubles
    ra2, dec2 = pl.propagate_position(10.0, 60.0, 1000.0, 0.0, 10.0)
    assert ra2 - 10.0 == pytest.approx(20.0 / 3600.0, rel=1e-12)
    assert dec2 == pytest.approx(60.0, abs=1e-12)


def test_propagate_position_wraps_ra():
    ra, dec = pl.propagate_position(359.999, 0.0, 1000.0, 0.0, 10.0)
    assert 0.0 <= ra < 360.0
    # 359.999 deg + 10 arcsec = 360.001777... deg -> wraps to 0.001777... deg
    assert ra == pytest.approx(0.0017777778, abs=1e-9)


def test_tangent_plane_offset_roundtrip():
    ra0, dec0 = 100.0, 20.0
    pmra, pmdec = 207.25, 60.34
    dt = pl.DELTA_T_YR
    ra1, dec1 = pl.propagate_position(ra0, dec0, pmra, pmdec, dt)
    dra, ddec = pl.tangent_plane_offset(ra0, dec0, ra1, dec1)
    # propagate uses cos(dec0), tangent_plane_offset uses cos(dec_mean): agree to ~1e-6
    assert dra == pytest.approx(pmra * dt, rel=1e-5)
    assert ddec == pytest.approx(pmdec * dt, rel=1e-9)
    # RA wrap: reference at 359.9999 deg, target at 0.0001 deg
    dra_w, ddec_w = pl.tangent_plane_offset(359.9999, 0.0, 0.0001, 0.0)
    assert dra_w == pytest.approx(0.0002 * 3.6e6, rel=1e-6)
    assert ddec_w == pytest.approx(0.0, abs=1e-6)


def test_angular_separation():
    sep = pl.angular_separation_arcsec(100.0, 20.0, 100.0 + 1.0 / 3600.0 / math.cos(math.radians(20.0)), 20.0)
    assert sep == pytest.approx(1.0, rel=1e-6)


def test_select_hip_match_prefers_propagated_position():
    records = [
        {"HIP": 1.0, "RArad": 100.0, "DErad": 20.0, "pmRA": 0.0, "pmDE": 0.0, "Plx": 10.0},
        {"HIP": 2.0, "RArad": 100.0, "DErad": 20.0, "pmRA": 1000.0, "pmDE": 0.0, "Plx": 10.0},
    ]
    # target position equals HIP 2 propagated by 24.75 yr at 1000 mas/yr
    ra_t, dec_t = pl.propagate_position(100.0, 20.0, 1000.0, 0.0, pl.DELTA_T_YR)
    match = pl.select_hip_match(records, ra_t, dec_t)
    assert match is not None
    assert match["row"]["hip"] == 2
    assert match["sep_propagated_arcsec"] < 0.01
    assert pl.select_hip_match([], 100.0, 20.0) is None


# --------------------------------------------------------------------------- PMa: no anomaly
def test_no_anomaly_gives_low_significance():
    hip, gaia = make_star(acceleration=(0.0, 0.0))
    pma = pl.compute_pma(hip, gaia)
    # the position offset is the linear proper-motion displacement over 24.75 yr
    assert pma["delta_ra_star_mas"] == pytest.approx(50.0 * pl.DELTA_T_YR, rel=1e-9)
    assert pma["delta_dec_mas"] == pytest.approx(-30.0 * pl.DELTA_T_YR, rel=1e-9)
    assert pma["mu_hg_ra"] == pytest.approx(50.0, abs=1e-9)
    assert pma["mu_hg_dec"] == pytest.approx(-30.0, abs=1e-9)
    for key in pl.METRIC_KEYS:
        m = pma["metrics"][key]
        assert abs(m["dmu_ra"]) < 1e-9 and abs(m["dmu_dec"]) < 1e-9
        assert m["chi2_2d"] < 1e-6
    assert pma["flagged"] is False
    assert pma["strong"] is False
    assert pma["chi2_max"] < 1e-5
    assert pma["flag_metric"] in pl.METRIC_KEYS


def test_small_measurement_noise_is_not_flagged():
    rng = np.random.default_rng(7)
    # 1-sigma scatter in the pm difference, far below the 4-sigma flag threshold
    hip, gaia = make_star(e_pm_hip=(0.5, 0.5), e_pm_gaia=(0.05, 0.05))
    hip["pmra"] += rng.normal(0.0, 0.5)
    hip["pmdec"] += rng.normal(0.0, 0.5)
    gaia["pmra"] += rng.normal(0.0, 0.05)
    gaia["pmdec"] += rng.normal(0.0, 0.05)
    # positions stay consistent with the *original* pm; add no acceleration
    pma = pl.compute_pma(hip, gaia)
    assert pma["chi2_max"] < 4.0
    assert pma["flagged"] is False


# --------------------------------------------------------------------------- PMa: injected acceleration
def test_injected_acceleration_gives_high_significance():
    a_ra, a_dec = 0.8, -0.6          # mas/yr^2
    dt = pl.DELTA_T_YR
    hip, gaia = make_star(acceleration=(a_ra, a_dec))
    pma = pl.compute_pma(hip, gaia)

    ma = pma["metrics"]["gaia_minus_hip"]
    mb = pma["metrics"]["hg_minus_gaia"]
    mc = pma["metrics"]["hg_minus_hip"]

    # constant acceleration: mu_G - mu_H = a*T; mu_HG - mu_G = -a*T/2; mu_HG - mu_H = +a*T/2
    assert ma["dmu_ra"] == pytest.approx(a_ra * dt, rel=1e-9)
    assert ma["dmu_dec"] == pytest.approx(a_dec * dt, rel=1e-9)
    assert mb["dmu_ra"] == pytest.approx(-0.5 * a_ra * dt, rel=1e-6)
    assert mb["dmu_dec"] == pytest.approx(-0.5 * a_dec * dt, rel=1e-6)
    assert mc["dmu_ra"] == pytest.approx(0.5 * a_ra * dt, rel=1e-6)
    assert mc["dmu_dec"] == pytest.approx(0.5 * a_dec * dt, rel=1e-6)

    # position-space residuals: +0.5*a*T^2 vs Hipparcos, -0.5*a*T^2 vs Gaia
    assert pma["residual_hip"]["residual_ra_mas"] == pytest.approx(0.5 * a_ra * dt ** 2, rel=1e-6)
    assert pma["residual_hip"]["residual_dec_mas"] == pytest.approx(0.5 * a_dec * dt ** 2, rel=1e-6)
    assert pma["residual_gaia"]["residual_ra_mas"] == pytest.approx(-0.5 * a_ra * dt ** 2, rel=1e-6)
    assert pma["residual_gaia"]["residual_dec_mas"] == pytest.approx(-0.5 * a_dec * dt ** 2, rel=1e-6)

    # all three metrics detect the acceleration with the expected sign pattern
    assert ma["z_ra"] > 10 and ma["z_dec"] < -10
    assert mb["z_ra"] < -5 and mb["z_dec"] > 5
    assert mc["z_ra"] > 5 and mc["z_dec"] < -5
    for key in pl.METRIC_KEYS:
        assert pma["metrics"][key]["chi2_2d"] > 5.0
    assert pma["flagged"] is True
    assert pma["strong"] is True
    # With Gaia's much smaller pm errors, metric (b) has the largest 2D significance.
    assert pma["flag_metric"] == "hg_minus_gaia"
    assert len(pma["flag_reasons"]) >= 1


def test_recovered_acceleration_from_mu_hg_minus_hip():
    a_ra, a_dec = 1.5, 2.0
    dt = pl.DELTA_T_YR
    hip, gaia = make_star(acceleration=(a_ra, a_dec))
    pma = pl.compute_pma(hip, gaia)
    # mu_HG - mu_H = 0.5 * a * T  =>  a = 2 * (mu_HG - mu_H) / T
    assert 2.0 * (pma["mu_hg_ra"] - hip["pmra"]) / dt == pytest.approx(a_ra, rel=1e-6)
    assert 2.0 * (pma["mu_hg_dec"] - hip["pmdec"]) / dt == pytest.approx(a_dec, rel=1e-6)
    # mu_G - mu_H = a * T  =>  a = (mu_G - mu_H) / T
    assert (gaia["pmra"] - hip["pmra"]) / dt == pytest.approx(a_ra, rel=1e-9)
    assert (gaia["pmdec"] - hip["pmdec"]) / dt == pytest.approx(a_dec, rel=1e-9)


# --------------------------------------------------------------------------- error propagation
def test_error_propagation_is_exact():
    # Gaia-Hipparcos pm difference of exactly 2 sigma in RA only, no position offset
    e_h, e_g = 0.3, 0.1
    sigma_a = math.hypot(e_h, e_g)
    delta = 2.0 * sigma_a
    hip, gaia = make_star(pm=(50.0, -30.0), e_pm_hip=(e_h, 0.4), e_pm_gaia=(e_g, 0.07),
                          e_pos_hip=(0.5, 0.6), e_pos_gaia=(0.05, 0.06), acceleration=(0.0, 0.0))
    gaia["pmra"] = hip["pmra"] + delta
    pma = pl.compute_pma(hip, gaia)

    ma = pma["metrics"]["gaia_minus_hip"]
    assert ma["sigma_ra"] == pytest.approx(sigma_a, rel=1e-12)
    assert ma["sigma_dec"] == pytest.approx(math.hypot(0.4, 0.07), rel=1e-12)
    assert ma["z_ra"] == pytest.approx(2.0, rel=1e-9)
    assert ma["z_dec"] == pytest.approx(0.0, abs=1e-12)
    assert ma["chi2_2d"] == pytest.approx(2.0, rel=1e-9)

    # long-baseline proper-motion uncertainty from the position errors only
    dt = pl.DELTA_T_YR
    e_hg_ra = math.hypot(0.5, 0.05) / dt
    e_hg_dec = math.hypot(0.6, 0.06) / dt
    assert pma["e_mu_hg_ra"] == pytest.approx(e_hg_ra, rel=1e-12)
    assert pma["e_mu_hg_dec"] == pytest.approx(e_hg_dec, rel=1e-12)

    # metric (b): mu_HG - mu_G = -delta, sigma = sqrt(e_hg^2 + e_g^2)
    mb = pma["metrics"]["hg_minus_gaia"]
    assert mb["sigma_ra"] == pytest.approx(math.hypot(e_hg_ra, e_g), rel=1e-12)
    assert mb["z_ra"] == pytest.approx(-delta / math.hypot(e_hg_ra, e_g), rel=1e-8)
    # metric (c): mu_HG - mu_H = 0, sigma = sqrt(e_hg^2 + e_h^2)
    mc = pma["metrics"]["hg_minus_hip"]
    assert mc["sigma_ra"] == pytest.approx(math.hypot(e_hg_ra, e_h), rel=1e-12)
    assert mc["z_ra"] == pytest.approx(0.0, abs=1e-7)

    # the position-space residual vs Gaia equals the pm difference times dt
    rg = pma["residual_gaia"]
    assert rg["residual_ra_mas"] == pytest.approx(-delta * dt, rel=1e-8)
    assert rg["sigma_ra_mas"] == pytest.approx(math.hypot(math.hypot(0.5, 0.05), e_g * dt), rel=1e-12)
    assert rg["z_ra"] == pytest.approx(mb["z_ra"], rel=1e-8)


def test_assumed_position_errors_when_missing():
    hip, gaia = make_star()
    hip["e_ra"] = None
    hip["e_dec"] = None
    gaia["e_ra"] = None
    gaia["e_dec"] = None
    pma = pl.compute_pma(hip, gaia)
    assert pma["assumptions"]["position_errors_assumed"] is True
    assert pma["pos_err_hip_ra_mas"] == pytest.approx(pl.DEFAULT_HIP_POS_ERR_MAS)
    assert pma["pos_err_gaia_dec_mas"] == pytest.approx(pl.DEFAULT_GAIA_POS_ERR_MAS)
    expected = math.hypot(pl.DEFAULT_HIP_POS_ERR_MAS, pl.DEFAULT_GAIA_POS_ERR_MAS) / pl.DELTA_T_YR
    assert pma["e_mu_hg_ra"] == pytest.approx(expected, rel=1e-12)
    # provided position errors are used as-is
    hip2, gaia2 = make_star()
    pma2 = pl.compute_pma(hip2, gaia2)
    assert pma2["assumptions"]["position_errors_assumed"] is False


def test_missing_gaia_proper_motion_raises():
    hip, gaia = make_star()
    gaia["pmra"] = None
    with pytest.raises(ValueError):
        pl.compute_pma(hip, gaia)


def test_missing_hipparcos_pm_error_gives_nan_not_flag():
    hip, gaia = make_star(acceleration=(0.0, 0.0))
    hip["e_pmra"] = None
    hip["e_pmdec"] = None
    pma = pl.compute_pma(hip, gaia)
    assert math.isnan(pma["metrics"]["gaia_minus_hip"]["z_ra"])
    assert math.isnan(pma["metrics"]["gaia_minus_hip"]["chi2_2d"])
    # metrics (a) and (c) involve the Hipparcos pm error and are NaN; metric (b)
    # only needs the long-baseline and Gaia errors, so it stays finite (zero here).
    assert pma["metrics"]["hg_minus_gaia"]["chi2_2d"] == pytest.approx(0.0, abs=1e-6)
    assert pma["flagged"] is False


def test_flag_threshold_boundary():
    # Constant acceleration in RA only, with comparable error terms so metric (a)
    # is the largest of the three: sigma_a = sqrt(0.5^2 + 0.5^2) = 0.7071 mas/yr,
    # sigma_b = sigma_c = sqrt(e_mu_hg^2 + 0.5^2) with e_mu_hg = sqrt(2)/24.75.
    e_pm = 0.5
    e_pos = 1.0
    sigma_a = math.hypot(e_pm, e_pm)
    e_mu_hg = math.hypot(e_pos, e_pos) / pl.DELTA_T_YR
    sigma_b = math.hypot(e_mu_hg, e_pm)

    def chi2s(target_chi2_a: float):
        a_ra = target_chi2_a * sigma_a / pl.DELTA_T_YR
        hip, gaia = make_star(pm=(10.0, 5.0), e_pm_hip=(e_pm, e_pm), e_pm_gaia=(e_pm, e_pm),
                              e_pos_hip=(e_pos, e_pos), e_pos_gaia=(e_pos, e_pos),
                              acceleration=(a_ra, 0.0))
        return pl.compute_pma(hip, gaia)

    below = chi2s(3.9)
    assert below["metrics"]["gaia_minus_hip"]["chi2_2d"] == pytest.approx(3.9, rel=1e-7)
    assert below["metrics"]["hg_minus_gaia"]["chi2_2d"] == pytest.approx(0.5 * 3.9 * sigma_a / sigma_b, rel=1e-7)
    assert below["metrics"]["hg_minus_gaia"]["chi2_2d"] < 4.0
    assert below["chi2_max"] == pytest.approx(3.9, rel=1e-7)
    assert below["flagged"] is False

    above = chi2s(4.1)
    assert above["metrics"]["gaia_minus_hip"]["chi2_2d"] == pytest.approx(4.1, rel=1e-7)
    assert above["chi2_max"] == pytest.approx(4.1, rel=1e-7)
    assert above["flagged"] is True
    assert above["flag_metric"] == "gaia_minus_hip"
    assert any("gaia_minus_hip" in r for r in above["flag_reasons"])


# --------------------------------------------------------------------------- companion context
def test_companion_reflex_scaling():
    assert pl.earth_masses_to_jupiter(317.83) == pytest.approx(1.0, rel=1e-9)
    assert pl.earth_masses_to_jupiter(None) is None
    assert pl.kepler_semi_major_axis_au(365.25, 1.0) == pytest.approx(1.0, rel=1e-12)
    assert pl.kepler_semi_major_axis_au(365.25 * 4.0, 1.0) == pytest.approx(4.0 ** (2.0 / 3.0), rel=1e-12)

    m_jup, p_days, plx, m_star = 1.0, 3652.5, 100.0, 1.0
    a_au = pl.kepler_semi_major_axis_au(p_days, m_star)
    a_char = pl.companion_reflex_acceleration(m_jup, p_days, None, plx, m_star)
    k_amp = pl.astrometric_velocity_amplitude(m_jup, p_days, None, plx, m_star)
    p_yr = p_days / 365.25
    assert a_char == pytest.approx((1.0 / pl.MJUP_PER_MSUN) * (2 * math.pi / p_yr) ** 2 * a_au * plx, rel=1e-9)
    assert k_amp == pytest.approx((2 * math.pi / p_yr) * a_au * (1.0 / pl.MJUP_PER_MSUN) / (1 + 1.0 / pl.MJUP_PER_MSUN) * plx, rel=1e-9)
    # circular-orbit relation: a_char = K * (2 pi / P)
    assert a_char == pytest.approx(k_amp * (2 * math.pi / p_yr), rel=1e-3)
    # explicitly supplied semi-major axis overrides Kepler
    assert pl.companion_reflex_acceleration(m_jup, p_days, 2.0 * a_au, plx, m_star) == pytest.approx(2.0 * a_char, rel=1e-9)
    assert pl.companion_reflex_acceleration(None, p_days, None, plx, m_star) is None


def test_classify_planet():
    assert "hot Jupiter" in pl.classify_planet(3.5)
    assert "warm" in pl.classify_planet(50.0)
    assert "cool" in pl.classify_planet(1000.0)
    assert "long-period" in pl.classify_planet(20000.0)
    assert "direct-imaging" in pl.classify_planet(None, "Imaging")
    assert "direct-imaging" in pl.classify_planet(5000.0, "Imaging")


# --------------------------------------------------------------------------- plotting
def test_make_pma_plot_writes_png(tmp_path):
    rows = []
    for host, acc in (("Star A", (0.0, 0.0)), ("Star B", (0.5, -0.4))):
        hip, gaia = make_star(acceleration=acc)
        pma = pl.compute_pma(hip, gaia)
        rows.append({"host": host, "metrics": pma["metrics"], "chi2_max": pma["chi2_max"],
                     "flagged": pma["flagged"], "mu_hg_ra": pma["mu_hg_ra"], "mu_hg_dec": pma["mu_hg_dec"],
                     "e_mu_hg_ra": pma["e_mu_hg_ra"], "e_mu_hg_dec": pma["e_mu_hg_dec"],
                     "mu_gaia_ra": pma["mu_gaia_ra"], "mu_gaia_dec": pma["mu_gaia_dec"],
                     "e_mu_gaia_ra": pma["e_mu_gaia_ra"], "e_mu_gaia_dec": pma["e_mu_gaia_dec"]})
    out = tmp_path / "pma.png"
    pl.make_pma_plot(str(out), rows)
    assert out.exists() and out.stat().st_size > 5000


# --------------------------------------------------------------------------- optional real cached data
def test_cached_real_responses_if_present():
    cache = ROOT / "data" / "cache" / "hipparcos_astrometry"
    tsv_hits = glob.glob(str(cache / "vizier_hip2_*.bin"))
    gaia_hit = cache / "gaia_dr3_gaia_source_astrometry_v1.bin"
    if not tsv_hits or not gaia_hit.exists():
        pytest.skip("no cached Hipparcos-2 / Gaia responses available")
    rows = pl.parse_vizier_tsv(Path(tsv_hits[0]).read_text(encoding="utf-8", errors="replace"))
    assert len(rows) >= 1
    assert isinstance(rows[0]["HIP"], (int, float))
    assert 0.0 <= rows[0]["RArad"] < 360.0 and -90.0 <= rows[0]["DErad"] <= 90.0
    payload = json.loads(gaia_hit.read_text(encoding="utf-8"))
    gaia_rows = pl.parse_gaia_tap_json(payload)
    assert len(gaia_rows) >= 8
    valid = [r for r in gaia_rows if r.get("pmra") is not None and r.get("pmdec") is not None]
    assert len(valid) >= 8
    hip = pl.normalise_hip_row(rows[0])
    gaia = pl.normalise_gaia_row(valid[0])
    pma = pl.compute_pma(hip, gaia)
    assert "metrics" in pma and math.isfinite(pma["chi2_max"])
