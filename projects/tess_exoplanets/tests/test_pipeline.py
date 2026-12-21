"""Unit tests for the TESS transit-search pipeline.

Synthetic transit injections verify the numerical machinery without network
access; an optional test uses the cached real FITS light curve when present.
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

_spec = _ilu.spec_from_file_location("tess_exoplanets_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["tess_exoplanets_pipeline"] = pl
_spec.loader.exec_module(pl)


def _synthetic_lightcurve(period=3.3, t0=0.5, duration=0.1, depth=0.001, noise=2e-4, baseline=27.0, cadence=2.0 / 1440.0, seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, baseline, cadence)
    f = 1.0 + rng.normal(0.0, noise, t.size)
    phase = ((t - t0) / period + 0.5) % 1.0 - 0.5
    in_tr = np.abs(phase) < duration / (2.0 * period)
    f[in_tr] -= depth
    e = np.full(t.size, noise)
    return t, f, e


def test_bls_recovers_injected_transit():
    t, f, e = _synthetic_lightcurve(period=3.3, depth=0.001)
    res = pl.search_bls(t, f, e, min_period=0.5, max_period=10.0)
    assert abs(res["period"] - 3.3) / 3.3 < 0.005
    assert abs(res["depth"] - 0.001) / 0.001 < 0.25
    assert res["snr_depth"] > 10
    assert res["top_peaks"][0]["period"] == pytest.approx(res["period"])


def test_vet_candidate_clean_planet():
    t, f, e = _synthetic_lightcurve(period=3.3, depth=0.001)
    res = pl.search_bls(t, f, e, min_period=0.5, max_period=10.0)
    vet = pl.vet_candidate(t, f, e, res["period"], res["transit_time"], res["duration_days"])
    # The BLS duration is quantised to the trial grid, so the mean-flux depth over the
    # BLS window can be diluted by a wider box; the BLS depth itself should be close.
    assert abs(res["depth"] - 0.001) / 0.001 < 0.25
    assert abs(vet["depth_direct_ppm"] - 1000) < 300
    assert vet["odd_even_sigma"] < 3.0
    assert abs(vet["secondary"]["sigma"]) < 3.5


def test_odd_even_detects_alternating_depths():
    t, f, e = _synthetic_lightcurve(period=3.3, depth=0.001, noise=1.5e-4, baseline=40.0)
    # make even-numbered transits deeper -> an eclipsing-binary-like odd/even difference
    n_epoch = np.round((t - 0.5) / 3.3).astype(int)
    phase = ((t - 0.5) / 3.3 + 0.5) % 1.0 - 0.5
    in_tr = np.abs(phase) < 0.1 / (2 * 3.3)
    f[in_tr & (n_epoch % 2 == 0)] -= 0.0008
    vet = pl.vet_candidate(t, f, e, 3.3, 0.5, 0.1)
    assert vet["odd_even_sigma"] > 4.0
    assert vet["even"]["depth_ppm"] > vet["odd"]["depth_ppm"]


def test_secondary_eclipse_detected_for_deep_secondary():
    t, f, e = _synthetic_lightcurve(period=3.3, depth=0.001, noise=1.5e-4, baseline=40.0)
    phase = ((t - 0.5) / 3.3) % 1.0 - 0.5
    in_sec = np.abs(phase) < 0.1 / (2 * 3.3)
    f[in_sec] -= 0.0005  # a deep secondary, comparable to a stellar binary
    vet = pl.vet_candidate(t, f, e, 3.3, 0.5, 0.1)
    assert vet["secondary"]["sigma"] > 5.0
    assert vet["secondary"]["depth_ppm"] > 0.1 * vet["depth_direct_ppm"]


def test_depth_to_radius_conversion():
    out = pl.depth_to_radius(0.01, 1.0)  # Rp/R* = 0.1 around a 1 R_sun star
    assert out["rp_over_rs"] == pytest.approx(0.1)
    assert out["rp_rearth"] == pytest.approx(10.9076, rel=1e-3)
    bad = pl.depth_to_radius(float("nan"), 1.0)
    assert np.isnan(bad["rp_rearth"])


def test_clean_lightcurve_removes_bad_quality_and_outliers():
    t = np.arange(0.0, 10.0, 2.0 / 1440.0)
    f = np.ones_like(t) * 1000.0 + np.random.default_rng(1).normal(0, 0.5, t.size)
    f[100] = 5000.0  # outlier
    e = np.ones_like(t) * 0.5
    q = np.zeros_like(t, dtype=int)
    q[200] = 16
    f[300] = np.nan
    out = pl.clean_lightcurve(t, f, e, q)
    assert out["n_raw"] == t.size
    assert out["n_clean"] == t.size - 3
    assert np.median(out["flux"]) == pytest.approx(1.0, abs=0.01)
    assert out["n_clipped"] == 1


def test_parse_real_cached_tess_lightcurve_if_present():
    hits = glob.glob(str(ROOT / "data" / "cache" / "tess_exoplanets" / "tess_spoc_lc_s*.bin"))
    if not hits:
        pytest.skip("no cached TESS light curve available")
    content = Path(hits[0]).read_bytes()
    lc = pl.parse_tess_lightcurve(content)
    assert lc["meta"]["TICID"] == 261136679
    assert len(lc["time"]) > 1000
    assert lc["meta"]["CROWDSAP"] > 0.9
