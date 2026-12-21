"""Unit tests for the Kepler transit-search pipeline.

Synthetic transit injections verify the numerical machinery without network
access; an optional test uses the cached real Kepler FITS light curve when present.
"""
from __future__ import annotations

import glob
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

_spec = _ilu.spec_from_file_location("kepler_exoplanets_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["kepler_exoplanets_pipeline"] = pl
_spec.loader.exec_module(pl)

KEPLER_CADENCE_DAYS = 29.4 / 1440.0


def _synthetic_lightcurve(period=2.20474, t0=0.3, duration=0.162, depth=0.006, noise=1e-4, baseline=60.0,
                          cadence=KEPLER_CADENCE_DAYS, seed=42):
    """Kepler-like long-cadence light curve with box transits injected."""
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, baseline, cadence)
    f = 1.0 + rng.normal(0.0, noise, t.size)
    phase = ((t - t0) / period + 0.5) % 1.0 - 0.5
    in_tr = np.abs(phase) < duration / (2.0 * period)
    f[in_tr] -= depth
    e = np.full(t.size, noise)
    return t, f, e


def test_bls_recovers_injected_transit():
    t, f, e = _synthetic_lightcurve(period=2.20474, depth=0.006)
    res = pl.search_bls(t, f, e, min_period=0.5, max_period=10.0)
    assert abs(res["period"] - 2.20474) / 2.20474 < 0.002
    assert abs(res["depth"] - 0.006) / 0.006 < 0.2
    assert res["snr_depth"] > 20
    assert res["refinement"]["applied"] is True
    assert res["top_peaks"][0]["period"] == pytest.approx(res["refinement"]["coarse_period_days"])
    # the recovered duration should be close to the injected 0.162 d
    assert abs(res["duration_days"] - 0.162) < 0.03


def test_period_alias_check_prefers_true_period():
    t, f, e = _synthetic_lightcurve(period=2.20474, depth=0.006)
    res = pl.search_bls(t, f, e, min_period=0.5, max_period=10.0)
    bls = res["bls_object"]
    alias = pl.period_alias_check(bls, res["period"], res["duration_days"], res["transit_time"])
    assert alias["P"]["depth_snr"] > alias["P_over_2"]["depth_snr"]
    assert alias["P"]["depth_snr"] > alias["P_times_2"]["depth_snr"]
    assert alias["P_over_2"]["n_transits"] > alias["P"]["n_transits"] > alias["P_times_2"]["n_transits"]


def test_vet_candidate_clean_planet():
    t, f, e = _synthetic_lightcurve(period=2.20474, depth=0.006)
    res = pl.search_bls(t, f, e, min_period=0.5, max_period=10.0)
    vet = pl.vet_candidate(t, f, e, res["period"], res["transit_time"], res["duration_days"])
    assert abs(vet["depth_direct_ppm"] - 6000) < 600
    assert vet["n_transits_covered"] > 15
    assert vet["odd_even_sigma"] < 3.0
    assert abs(vet["secondary"]["sigma"]) < 3.5
    cls = pl.classify_secondary(vet["secondary"]["depth_ppm"], vet["secondary"]["sigma"], vet["depth_direct_ppm"])
    assert cls["is_eb_like"] is False


def test_odd_even_detects_alternating_depths():
    t, f, e = _synthetic_lightcurve(period=3.3, t0=0.5, duration=0.1, depth=0.001, noise=1.5e-4, baseline=40.0)
    # make even-numbered transits deeper -> an eclipsing-binary-like odd/even difference
    n_epoch = np.round((t - 0.5) / 3.3).astype(int)
    phase = ((t - 0.5) / 3.3 + 0.5) % 1.0 - 0.5
    in_tr = np.abs(phase) < 0.1 / (2 * 3.3)
    f[in_tr & (n_epoch % 2 == 0)] -= 0.0008
    vet = pl.vet_candidate(t, f, e, 3.3, 0.5, 0.1)
    assert vet["odd_even_sigma"] > 4.0
    assert vet["even"]["depth_ppm"] > vet["odd"]["depth_ppm"]


def test_secondary_eclipse_detected_for_deep_secondary():
    t, f, e = _synthetic_lightcurve(period=3.3, t0=0.5, duration=0.1, depth=0.001, noise=1.5e-4, baseline=40.0)
    phase_sec = ((t - 0.5) / 3.3) % 1.0 - 0.5
    in_sec = np.abs(phase_sec) < 0.1 / (2 * 3.3)
    f[in_sec] -= 0.0005  # a deep secondary, comparable to a stellar binary
    vet = pl.vet_candidate(t, f, e, 3.3, 0.5, 0.1)
    assert vet["secondary"]["sigma"] > 5.0
    assert vet["secondary"]["depth_ppm"] > 0.1 * vet["depth_direct_ppm"]
    cls = pl.classify_secondary(vet["secondary"]["depth_ppm"], vet["secondary"]["sigma"], vet["depth_direct_ppm"])
    assert cls["is_eb_like"] is True
    assert "eclipsing binary" in cls["verdict"]


def test_classify_secondary_is_ratio_aware():
    # shallow but highly significant dip, as expected for a planetary occultation
    shallow = pl.classify_secondary(50.0, 20.0, 6000.0)
    assert shallow["is_eb_like"] is False
    assert "not a stellar eclipsing binary" in shallow["verdict"]
    assert "planetary" in shallow["verdict"]
    assert shallow["ratio_to_primary"] == pytest.approx(50.0 / 6000.0)
    # no significant dip
    none = pl.classify_secondary(5.0, 1.0, 6000.0)
    assert none["is_eb_like"] is False
    assert "no significant secondary" in none["verdict"]
    # deep and significant -> eclipsing-binary-like
    deep = pl.classify_secondary(1500.0, 12.0, 6000.0)
    assert deep["is_eb_like"] is True
    # deep ratio but below the 5-sigma significance threshold -> not called an EB
    low_sig = pl.classify_secondary(3000.0, 4.0, 6000.0)
    assert low_sig["is_eb_like"] is False


def test_depth_to_radius_conversion():
    out = pl.depth_to_radius(0.01, 1.0)  # Rp/R* = 0.1 around a 1 R_sun star
    assert out["rp_over_rs"] == pytest.approx(0.1)
    assert out["rp_rearth"] == pytest.approx(10.9076, rel=1e-3)
    # HAT-P-7 b-like: 6000 ppm around a 2 R_sun star
    hatp7 = pl.depth_to_radius(0.006, 2.0)
    assert hatp7["rp_over_rs"] == pytest.approx(np.sqrt(0.006))
    assert hatp7["rp_rearth"] == pytest.approx(np.sqrt(0.006) * 2.0 * 109.076, rel=1e-6)
    bad = pl.depth_to_radius(float("nan"), 1.0)
    assert np.isnan(bad["rp_rearth"])


def test_clean_lightcurve_removes_bad_quality_and_outliers():
    t = np.arange(0.0, 10.0, KEPLER_CADENCE_DAYS)
    f = np.ones_like(t) * 1000.0 + np.random.default_rng(1).normal(0, 0.5, t.size)
    f[100] = 5000.0  # positive outlier (flare / cosmic ray)
    e = np.ones_like(t) * 0.5
    q = np.zeros_like(t, dtype=int)
    q[200] = 16
    f[300] = np.nan
    out = pl.clean_lightcurve(t, f, e, q)
    assert out["n_raw"] == t.size
    assert out["n_after_quality"] == t.size - 2
    assert out["n_clean"] == t.size - 3
    assert out["n_clipped"] == 1
    assert np.median(out["flux"]) == pytest.approx(1.0, abs=0.01)
    assert out["clip_positive_only"] is True
    assert out["scatter_ppm_per_cadence"] == pytest.approx(500.0, rel=0.25)


def test_clean_lightcurve_preserves_deep_negative_transits():
    # A 6000 ppm hot-Jupiter transit is ~60 robust sigma: a symmetric clip would delete it.
    t = np.arange(0.0, 12.0, KEPLER_CADENCE_DAYS)
    f = np.ones_like(t) * 1000.0 + np.random.default_rng(2).normal(0, 0.1, t.size)  # 100 ppm scatter
    e = np.ones_like(t) * 0.1
    q = np.zeros_like(t, dtype=int)
    dip = (t > 5.0) & (t < 5.162)
    f[dip] -= 6.0  # 6000 ppm dip
    n_dip = int(dip.sum())
    assert n_dip >= 5
    asymmetric = pl.clean_lightcurve(t, f, e, q)  # default: positive outliers only
    assert asymmetric["n_clean"] == t.size
    assert asymmetric["n_clipped"] == 0
    assert np.min(asymmetric["flux"]) < 0.995
    # the robust scatter is not inflated by the transit
    assert asymmetric["scatter_ppm_per_cadence"] < 300.0
    symmetric = pl.clean_lightcurve(t, f, e, q, clip_positive_only=False)
    assert symmetric["n_clean"] == t.size - n_dip


def test_parse_real_cached_kepler_lightcurve_if_present():
    hits = []
    for path in glob.glob(str(ROOT / "data" / "cache" / "kepler_exoplanets" / "*.bin")):
        with open(path, "rb") as fh:
            if fh.read(6) == b"SIMPLE":
                hits.append(path)
    if not hits:
        pytest.skip("no cached Kepler light curve available")
    content = Path(hits[0]).read_bytes()
    lc = pl.parse_kepler_lightcurve(content)
    assert lc["meta"]["KEPLERID"] == 10666592
    assert 1 <= int(lc["meta"]["QUARTER"]) <= 17
    assert len(lc["time"]) > 1000
    assert lc["meta"]["CROWDSAP"] > 0.99
    assert lc["meta"]["RADIUS"] == pytest.approx(1.991, abs=0.05)
    assert len(lc["flux"]) == len(lc["time"]) == len(lc["quality"])
