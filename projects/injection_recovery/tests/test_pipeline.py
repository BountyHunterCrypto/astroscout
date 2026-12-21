"""Unit tests for the injection-recovery sensitivity pipeline.

Synthetic light curves verify the numerical machinery (BLS search, transit
injection, recovery criterion, completeness interpolation, radius conversion,
cleaning, deterministic seeding, plotting) without network access; an optional
test uses the cached real TESS FITS light curve when present.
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

_spec = _ilu.spec_from_file_location("injection_recovery_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["injection_recovery_pipeline"] = pl
_spec.loader.exec_module(pl)


def _synthetic_lightcurve(period=3.3, t0=0.5, duration=0.1, depth=0.0, noise=2e-4,
                          baseline=20.0, cadence=2.0 / 1440.0, seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, baseline, cadence)
    f = 1.0 + rng.normal(0.0, noise, t.size)
    if depth:
        f = pl.inject_box_transit(t, f, period, duration, depth, t0)
    e = np.full(t.size, noise)
    return t, f, e


# --------------------------------------------------------------------------- (a) BLS recovery
def test_bls_recovers_strong_injected_transit():
    period, t0, duration, depth = 3.3, 0.5, 0.10, 0.001
    t, f, e = _synthetic_lightcurve(period=period, t0=t0, duration=duration, depth=depth,
                                    noise=2e-4, baseline=20.0)
    res = pl.search_bls(t, f, e, min_period=2.9, max_period=3.7,
                        durations=np.array([0.08, 0.10, 0.12, 0.15]))
    assert abs(res["period"] - period) / period < 0.005
    assert abs(res["depth"] - depth) / depth < 0.25
    assert res["snr"] > 10
    assert res["top_peaks"][0]["period"] == pytest.approx(res["period"])
    # best ephemeris should be near the injected epoch (modulo the period)
    phase_offset = abs(((res["transit_time"] - t0 + period / 2) % period) - period / 2)
    assert phase_offset < 0.05
    assert pl.is_recovered(res["period"], res["depth"], period, depth)


def test_bls_recovers_injected_transit_via_fixed_grid_helpers():
    period, t0, duration, depth = 3.3, 0.5, 0.10, 0.001
    t, f, e = _synthetic_lightcurve(period=period, t0=t0, duration=duration, depth=depth)
    durs = np.array([0.08, 0.10, 0.12, 0.15])
    periods = pl.compute_bls_periods(t, durs, 2.9, 3.7, frequency_factor=1.0)
    assert periods.size > 10
    res = pl.bls_power(t, f, e, periods, durs)
    assert abs(res["period"] - period) / period < 0.005
    assert abs(res["depth_ppm"] - 1000.0) / 1000.0 < 0.25
    assert res["snr"] == pytest.approx(res["depth"] / res["depth_err"])


# --------------------------------------------------------------------------- (b) completeness interpolation
def test_completeness_table_and_interpolation_on_synthetic_table():
    depths = [100.0, 200.0, 300.0, 400.0]
    recovered_counts = {100.0: 0, 200.0: 2, 300.0: 7, 400.0: 10}
    rows = []
    for d in depths:
        for i in range(10):
            rows.append({
                "depth_inj_ppm": d,
                "t0": float(i),
                "P_rec": 6.267823,
                "depth_rec_ppm": d,
                "snr": 10.0,
                "recovered": i < recovered_counts[d],
            })
    table = pl.completeness_table(rows, depths)
    assert [r["n"] for r in table] == [10, 10, 10, 10]
    assert [r["n_recovered"] for r in table] == [0, 2, 7, 10]
    assert [r["completeness"] for r in table] == pytest.approx([0.0, 0.2, 0.7, 1.0])
    # binomial errors: 0 at p in {0, 1}; sqrt(p(1-p)/n) otherwise
    assert table[0]["completeness_err"] == 0.0
    assert table[1]["completeness_err"] == pytest.approx(np.sqrt(0.2 * 0.8 / 10))
    assert table[2]["completeness_err"] == pytest.approx(np.sqrt(0.7 * 0.3 / 10))
    assert table[3]["completeness_err"] == 0.0

    comp = [r["completeness"] for r in table]
    th50 = pl.interpolate_completeness(depths, comp, 0.50)
    assert th50["reached"] is True
    assert th50["depth_ppm"] == pytest.approx(260.0)  # 200 + (0.5-0.2)/(0.7-0.2)*100
    assert th50["bracket_ppm"] == [200.0, 300.0]
    assert th50["censored"] is None
    th90 = pl.interpolate_completeness(depths, comp, 0.90)
    assert th90["reached"] is True
    assert th90["depth_ppm"] == pytest.approx(300.0 + (0.9 - 0.7) / (1.0 - 0.7) * 100.0)
    assert th90["lower_limit_ppm"] is None
    assert th90["censored"] is None

    # never reached -> lower limit only
    never = pl.interpolate_completeness([100.0, 200.0, 300.0], [0.0, 0.1, 0.3], 0.50)
    assert never["reached"] is False
    assert never["depth_ppm"] is None
    assert never["lower_limit_ppm"] == 300.0
    assert never["censored"] == "above_grid_max"

    # already above target at the shallowest depth tested -> threshold is an upper bound
    shallow = pl.interpolate_completeness([100.0, 200.0, 300.0], [0.6, 0.9, 1.0], 0.50)
    assert shallow["reached"] is True
    assert shallow["depth_ppm"] == 100.0
    assert shallow["censored"] == "shallowest_grid_point"

    # interpolation at an arbitrary depth (clamped at the ends)
    assert pl.completeness_at_depth(depths, comp, 250.0) == pytest.approx(0.45)
    assert pl.completeness_at_depth(depths, comp, 50.0) == pytest.approx(0.0)
    assert pl.completeness_at_depth(depths, comp, 999.0) == pytest.approx(1.0)


def test_binomial_error_edge_cases():
    assert pl.binomial_error(0.0, 10) == 0.0
    assert pl.binomial_error(1.0, 10) == 0.0
    assert pl.binomial_error(0.5, 4) == pytest.approx(0.25)
    assert np.isnan(pl.binomial_error(0.5, 0))


# --------------------------------------------------------------------------- (c) depth -> radius
def test_depth_to_radius_conversion():
    out = pl.depth_to_radius(0.01, 1.0)  # Rp/R* = 0.1 around a 1 R_sun star
    assert out["rp_over_rs"] == pytest.approx(0.1)
    assert out["rp_rearth"] == pytest.approx(10.9076, rel=1e-3)

    # pi Men c-like: 270 ppm around a 1.19 R_sun star
    out2 = pl.depth_to_radius(270e-6, 1.19)
    expected = np.sqrt(270e-6) * 1.19 * 109.076
    assert out2["rp_over_rs"] == pytest.approx(np.sqrt(270e-6))
    assert out2["rp_rearth"] == pytest.approx(expected, rel=1e-9)
    assert out2["rp_rearth"] == pytest.approx(2.1328, abs=2e-3)

    # round trip
    assert pl.radius_to_depth_ppm(out2["rp_rearth"], 1.19) == pytest.approx(270.0, rel=1e-9)

    bad = pl.depth_to_radius(float("nan"), 1.0)
    assert np.isnan(bad["rp_rearth"])
    assert np.isnan(pl.depth_to_radius(-0.001, 1.0)["rp_rearth"])
    assert np.isnan(pl.depth_to_radius(0.01, 0.0)["rp_rearth"])


# --------------------------------------------------------------------------- (d) cleaning
def test_clean_lightcurve_removes_bad_quality_and_nan_cadences():
    rng = np.random.default_rng(1)
    t = np.arange(0.0, 10.0, 2.0 / 1440.0)
    n = t.size
    f = np.ones(n) * 1000.0 + rng.normal(0.0, 0.5, n)
    e = np.ones(n) * 0.5
    q = np.zeros(n, dtype=int)
    f[100] = 5000.0      # 5-sigma outlier (clipped)
    q[200] = 16          # bad quality flag
    f[300] = np.nan      # NaN flux
    e[400] = np.nan      # NaN error
    f[500] = -5.0        # non-positive flux
    e[600] = 0.0         # non-positive error
    out = pl.clean_lightcurve(t, f, e, q)
    assert out["n_raw"] == n
    assert out["n_after_quality"] == n - 5
    assert out["n_clean"] == n - 6
    assert out["n_clipped"] == 1
    assert np.median(out["flux"]) == pytest.approx(1.0, abs=0.01)
    assert np.all(np.isfinite(out["flux"])) and np.all(np.isfinite(out["err"]))
    assert np.all(out["err"] > 0)
    assert np.all(np.diff(out["time_rel_days"]) >= 0)
    assert out["time_rel_days"][0] == pytest.approx(0.0)
    assert out["cadence_minutes"] == pytest.approx(2.0, abs=0.01)
    # the clipped outlier cadence is really gone: flux range is narrow
    assert out["flux"].max() < 1.02


# --------------------------------------------------------------------------- (e) deterministic injection
def test_injection_sequence_is_deterministic_for_fixed_seed():
    period = 6.267823
    depths = [50.0, 270.0, 600.0]
    seq_a = pl.draw_injection_epochs(42, depths, 10, period)
    seq_b = pl.draw_injection_epochs(42, depths, 10, period)
    seq_c = pl.draw_injection_epochs(43, depths, 10, period)
    assert len(seq_a) == 30
    assert seq_a == seq_b
    assert seq_a != seq_c
    assert [s["depth_inj_ppm"] for s in seq_a] == [d for d in depths for _ in range(10)]
    t0s = np.array([s["t0"] for s in seq_a])
    assert np.all(t0s >= 0.0) and np.all(t0s < period)
    # epochs differ across injections (not injected at the same phase every time)
    assert len(np.unique(t0s)) == 30


def test_inject_box_transit_does_not_mutate_and_only_dips_in_transit():
    rng = np.random.default_rng(7)
    t = np.arange(0.0, 20.0, 2.0 / 1440.0)
    f = 1.0 + rng.normal(0.0, 1e-4, t.size)
    f_orig = f.copy()
    period, duration, depth, t0 = 6.267823, 0.123708, 270e-6, 2.1
    f_inj = pl.inject_box_transit(t, f, period, duration, depth, t0)
    assert np.array_equal(f, f_orig)  # input untouched
    assert f_inj is not f
    diff = f_orig - f_inj
    in_tr = np.abs(pl.transit_phase(t, period, t0)) < duration / (2.0 * period)
    assert in_tr.sum() == pl.n_in_transit_cadences(t, period, duration, t0)
    assert in_tr.sum() > 50
    assert np.allclose(diff[in_tr], depth)
    assert np.allclose(diff[~in_tr], 0.0)


# --------------------------------------------------------------------------- full driver + plot
# --------------------------------------------------------------------------- planet masking / planet-removed calibration
def test_mask_planet_transits_removes_cadences_near_transit_times():
    period, t0, duration, depth = 3.3, 0.5, 0.10, 0.001
    t, f, e = _synthetic_lightcurve(period=period, t0=t0, duration=duration, depth=depth,
                                    noise=2e-4, baseline=20.0)
    out = pl.mask_planet_transits(t, f, e, period, t0, duration, margin_factor=1.5)
    cadence = float(np.median(np.diff(t)))
    half_window = duration / 2.0 + 1.5 * cadence
    phase_days = pl.transit_phase(t, period, t0) * period
    expected_mask = np.abs(phase_days) <= half_window

    assert np.array_equal(out["mask"], expected_mask)
    assert out["n_before"] == t.size
    assert out["n_masked"] == int(expected_mask.sum())
    assert out["n_after"] == t.size - out["n_masked"]
    assert out["time"].size == out["flux"].size == out["err"].size == out["n_after"]

    # every cadence inside the transit core is removed; nothing outside the padded window is removed
    core = np.abs(phase_days) <= duration / 2.0
    assert core.sum() > 50
    assert np.all(out["mask"][core])
    assert not np.any(out["mask"][np.abs(phase_days) > half_window + 1e-12])

    # no kept cadence lies within the window, and kept cadences keep their original flux and error
    kept_phase_days = np.abs(pl.transit_phase(out["time"], period, t0) * period)
    assert np.all(kept_phase_days > half_window)
    assert np.array_equal(out["flux"], f[~expected_mask])
    assert np.array_equal(out["err"], e[~expected_mask])

    # mask statistics and rule
    assert out["cadence_days"] == pytest.approx(cadence)
    assert out["margin_factor"] == 1.5
    assert out["margin_days"] == pytest.approx(1.5 * cadence)
    assert out["half_window_days"] == pytest.approx(half_window)
    assert out["window_days"] == pytest.approx(2.0 * half_window)
    assert out["mask_fraction"] == pytest.approx(out["n_masked"] / t.size)
    assert out["mask_percent"] == pytest.approx(100.0 * out["n_masked"] / t.size)
    assert out["n_transits_in_span"] == 6  # t0 = 0.5 d, P = 3.3 d, baseline 20 d -> 0.5, 3.8, 7.1, 10.4, 13.7, 17.0
    assert 0.02 < out["mask_fraction"] < 0.05
    assert out["scatter_ppm_after"] < out["scatter_ppm_before"]  # removing the 1000 ppm dips lowers the RMS
    assert out["baseline_after_days"] == pytest.approx(t.max() - t.min())


def test_bls_helpers_ignore_nan_masked_cadences_and_masking_removes_planet():
    period, t0, duration, depth = 3.3, 0.5, 0.10, 0.001
    t, f, e = _synthetic_lightcurve(period=period, t0=t0, duration=duration, depth=depth,
                                    noise=2e-4, baseline=20.0)
    durs = np.array([0.08, 0.10, 0.12, 0.15])
    out = pl.mask_planet_transits(t, f, e, period, t0, duration, margin_factor=1.5)

    # the strong 1000 ppm planet is recovered before masking ...
    res_full = pl.search_bls(t, f, e, min_period=2.9, max_period=3.7, durations=durs)
    assert abs(res_full["period"] - period) / period < 0.005
    assert abs(res_full["depth"] - depth) / depth < 0.25
    assert res_full["snr"] > 30

    # ... and is gone after masking its transits out
    res_removed = pl.search_bls(out["time"], out["flux"], out["err"], min_period=2.9, max_period=3.7, durations=durs)
    assert res_removed["snr"] < 10
    assert abs(res_removed["depth"] - depth) / depth > 0.5

    # NaN-masked arrays passed directly to the BLS helpers give the same answer as pre-filtered arrays
    f_nan = f.copy()
    e_nan = e.copy()
    f_nan[out["mask"]] = np.nan
    e_nan[out["mask"]] = np.nan
    periods = pl.compute_bls_periods(out["time"], durs, 2.9, 3.7, frequency_factor=1.0)
    res_filtered = pl.bls_power(out["time"], out["flux"], out["err"], periods, durs)
    res_nan = pl.bls_power(t, f_nan, e_nan, periods, durs)
    assert res_nan["period"] == pytest.approx(res_filtered["period"], rel=1e-12)
    assert res_nan["depth"] == pytest.approx(res_filtered["depth"], rel=1e-12)
    assert res_nan["snr"] == pytest.approx(res_filtered["snr"], rel=1e-12)
    search_nan = pl.search_bls(t, f_nan, e_nan, min_period=2.9, max_period=3.7, durations=durs)
    assert search_nan["period"] == pytest.approx(res_removed["period"], rel=1e-12)
    assert search_nan["depth"] == pytest.approx(res_removed["depth"], rel=1e-12)


def test_planet_removed_driver_returns_completeness_table():
    period, t0, duration, planet_depth = 3.3, 0.5, 0.10, 0.001
    t, f, e = _synthetic_lightcurve(period=period, t0=t0, duration=duration, depth=planet_depth,
                                    noise=2e-4, baseline=20.0)
    masked = pl.mask_planet_transits(t, f, e, period, t0, duration, margin_factor=1.5)
    durs = np.array([0.08, 0.10, 0.12, 0.15])
    periods = pl.compute_bls_periods(masked["time"], durs, 2.9, 3.7, frequency_factor=1.0)
    depths = [300.0, 900.0]
    ir = pl.run_injection_recovery(masked["time"], masked["flux"], masked["err"], depths_ppm=depths,
                                   n_injections=2, period=period, duration=duration, seed=7,
                                   periods=periods, durations=durs)
    assert len(ir["rows"]) == 4
    for r in ir["rows"]:
        assert set(r) == {"depth_inj_ppm", "t0", "P_rec", "depth_rec_ppm", "snr", "recovered"}
        assert r["recovered"] is True  # 300 ppm and 900 ppm are strong in the planet-removed synthetic curve
    table = pl.completeness_table(ir["rows"], depths, stellar_radius_rsun=1.0)
    assert [r["depth_inj_ppm"] for r in table] == depths
    assert [r["n"] for r in table] == [2, 2]
    assert [r["n_recovered"] for r in table] == [2, 2]
    assert [r["completeness"] for r in table] == [1.0, 1.0]
    assert table[0]["rp_rearth"] == pytest.approx(np.sqrt(300e-6) * 109.076)
    # deterministic for a fixed seed
    ir2 = pl.run_injection_recovery(masked["time"], masked["flux"], masked["err"], depths_ppm=depths,
                                    n_injections=2, period=period, duration=duration, seed=7,
                                    periods=periods, durations=durs)
    assert ir == ir2
    # injecting into the planet-removed arrays does not reintroduce masked cadences and does not mutate inputs
    f_inj = pl.inject_box_transit(masked["time"], masked["flux"], period, duration, 300e-6, ir["rows"][0]["t0"])
    assert np.all(np.isfinite(f_inj))
    assert f_inj.size == masked["n_after"]
    assert np.array_equal(masked["flux"], f[~masked["mask"]])


def test_injection_recovery_driver_and_completeness_on_synthetic_data():
    period, duration = 3.3, 0.10
    t, f, e = _synthetic_lightcurve(period=period, duration=duration, depth=0.0, noise=2e-4, baseline=20.0)
    durs = np.array([0.08, 0.10, 0.12, 0.15])
    periods = pl.compute_bls_periods(t, durs, 2.9, 3.7, frequency_factor=1.0)
    depths = [200.0, 1200.0]
    ir1 = pl.run_injection_recovery(t, f, e, depths_ppm=depths, n_injections=2, period=period,
                                    duration=duration, seed=7, periods=periods, durations=durs)
    ir2 = pl.run_injection_recovery(t, f, e, depths_ppm=depths, n_injections=2, period=period,
                                    duration=duration, seed=7, periods=periods, durations=durs)
    assert ir1 == ir2  # deterministic
    assert len(ir1["rows"]) == 4
    for r in ir1["rows"]:
        assert set(r) == {"depth_inj_ppm", "t0", "P_rec", "depth_rec_ppm", "snr", "recovered"}
        assert r["recovered"] is True  # both 200 ppm and 1200 ppm are strong in this synthetic curve
    table = pl.completeness_table(ir1["rows"], depths, stellar_radius_rsun=1.0)
    assert [r["completeness"] for r in table] == [1.0, 1.0]
    assert [r["n"] for r in table] == [2, 2]
    assert table[0]["rp_rearth"] == pytest.approx(np.sqrt(200e-6) * 109.076)

    # CSV serialisation has the expected header and one line per injection
    csv_bytes = pl.rows_to_csv_bytes(ir1["rows"], ["depth_inj_ppm", "t0", "P_rec", "depth_rec_ppm", "snr", "recovered"])
    lines = csv_bytes.decode("utf-8").splitlines()
    assert lines[0] == "depth_inj_ppm,t0,P_rec,depth_rec_ppm,snr,recovered"
    assert len(lines) == 5


def test_make_completeness_plot_writes_png(tmp_path):
    depths = [100.0, 200.0, 300.0, 400.0]
    comp = [0.0, 0.2, 0.8, 1.0]
    err = [pl.binomial_error(c, 10) for c in comp]
    th50 = pl.interpolate_completeness(depths, comp, 0.5)
    th90 = pl.interpolate_completeness(depths, comp, 0.9)
    for th in (th50, th90):
        if th["reached"]:
            th["rp_rearth"] = pl.depth_to_radius(th["depth_ppm"] / 1e6, 1.19)["rp_rearth"]
    out = tmp_path / "completeness_curve.png"
    pl.make_completeness_plot(out, depths, comp, err, real_depth_ppm=270.0,
                              thresholds={"50": th50, "90": th90}, stellar_radius_rsun=1.19,
                              title="test completeness")
    assert out.exists() and out.stat().st_size > 5000


def test_make_completeness_comparison_plot_writes_png(tmp_path):
    depths = [100.0, 200.0, 300.0, 400.0]
    comp_present = [0.0, 0.2, 0.8, 1.0]
    comp_removed = [0.6, 0.9, 1.0, 1.0]  # 50% threshold is censored at the shallowest depth tested
    err_present = [pl.binomial_error(c, 10) for c in comp_present]
    err_removed = [pl.binomial_error(c, 10) for c in comp_removed]

    def _thresholds(comp):
        out = {}
        for key, target in (("50", 0.5), ("90", 0.9)):
            th = pl.interpolate_completeness(depths, comp, target)
            if th["reached"]:
                th["rp_rearth"] = pl.depth_to_radius(th["depth_ppm"] / 1e6, 1.19)["rp_rearth"]
            else:
                th["lower_limit_rp_rearth"] = pl.depth_to_radius(th["lower_limit_ppm"] / 1e6, 1.19)["rp_rearth"]
            out[key] = th
        return out

    th_present = _thresholds(comp_present)
    th_removed = _thresholds(comp_removed)
    assert th_removed["50"]["censored"] == "shallowest_grid_point"
    out = tmp_path / "completeness_curve.png"
    pl.make_completeness_comparison_plot(
        out, depths, comp_present, err_present, comp_removed, err_removed, real_depth_ppm=270.0,
        thresholds_present=th_present, thresholds_removed=th_removed, stellar_radius_rsun=1.19,
        title="test comparison", present_title="Planet present", removed_title="Planet removed",
    )
    assert out.exists() and out.stat().st_size > 5000


# --------------------------------------------------------------------------- (f) optional cached real data
def test_parse_real_cached_tess_lightcurve_if_present():
    hits = sorted(glob.glob(str(ROOT / "data" / "cache" / "injection_recovery" / "injection_tess_spoc_lc_s*.bin")))
    if not hits:
        pytest.skip("no cached TESS light curve available for injection_recovery")
    content = Path(hits[0]).read_bytes()
    lc = pl.parse_tess_lightcurve(content)
    assert lc["meta"]["TICID"] == 261136679
    assert len(lc["time"]) > 1000
    assert lc["meta"]["CROWDSAP"] > 0.9
    cleaned = pl.clean_lightcurve(lc["time"], lc["flux"], lc["err"], lc["quality"])
    assert cleaned["n_clean"] > 10000
    assert cleaned["n_clean"] <= cleaned["n_after_quality"] <= cleaned["n_raw"]
    assert 0.9 < float(np.median(cleaned["flux"])) < 1.1
