"""Unit tests for the JWST WASP-39 b CO2 transmission-spectrum pipeline.

Synthetic spectra (with and without an injected Gaussian CO2 bump) verify the
numerical machinery without network access; an optional test uses the cached
real Zenodo archive when it is present in data/cache/jwst_followup/.
"""
from __future__ import annotations

import glob
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for _p in (str(PROJECT_DIR), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("jwst_followup_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["jwst_followup_pipeline"] = pl
_spec.loader.exec_module(pl)

CONTINUUM_LEVEL = 0.0213


# --------------------------------------------------------------------------- synthetic helpers
def _gaussian_bump(w, center=4.30, sigma=0.09, amp=1.2e-3):
    return amp * np.exp(-0.5 * ((w - center) / sigma) ** 2)


def _synthetic_spectrum(seed=0, amp=1.2e-3, noise=1.0e-4, n=120, lo=3.0, hi=5.5,
                        center=4.30, sigma=0.09):
    rng = np.random.default_rng(seed)
    w = np.linspace(lo, hi, n)
    true = CONTINUUM_LEVEL + _gaussian_bump(w, center, sigma, amp)
    y = true + rng.normal(0.0, noise, n)
    e = np.full(n, noise)
    return w, y, e


# --------------------------------------------------------------------------- parser tests
def test_parse_eureka_ecsv_format():
    text = (
        "# %ECSV 1.0\n"
        "# ---\n"
        "# datatype:\n"
        "# - {name: wavelength, datatype: float64}\n"
        "# - {name: bin_width, datatype: float64}\n"
        "# - {name: tr_depth, datatype: float64}\n"
        "# - {name: tr_depth_errneg, datatype: float64}\n"
        "# - {name: tr_depth_errpos, datatype: float64}\n"
        "# schema: astropy-2.0\n"
        "wavelength bin_width tr_depth tr_depth_errneg tr_depth_errpos ecl_depth ecl_depth_errneg ecl_depth_errpos\n"
        "3.10 0.02 0.0210 0.00008 0.00012 nan nan nan\n"
        "3.20 0.02 0.0212 0.00010 0.00010 nan nan nan\n"
        "3.30 0.02 0.0214 0.00009 0.00011 nan nan nan\n"
    )
    out = pl.parse_reduction(text, name="EUREKA")
    assert out["format"] == "eureka_ecsv"
    assert out["n_points"] == 3
    np.testing.assert_allclose(out["wavelength"], [3.1, 3.2, 3.3])
    np.testing.assert_allclose(out["depth"], [0.0210, 0.0212, 0.0214])
    np.testing.assert_allclose(out["err"], [0.00010, 0.00010, 0.00010])  # symmetrised asymmetric errors
    assert out["wave_min"] == pytest.approx(3.1)
    assert out["wave_max"] == pytest.approx(3.3)


def test_parse_firefly_format():
    text = (
        "wv_center transit_depth wv_wdth tran_unc\n"
        "3.0139 0.02168 0.02639 7.585e-05\n"
        "3.0401 0.02170 0.02617 7.368e-05\n"
        "5.5476 0.02131 0.32738 2.085e-04\n"
    )
    out = pl.parse_reduction(text, name="FIREFLY")
    assert out["format"] == "firefly"
    assert out["n_points"] == 3
    np.testing.assert_allclose(out["wavelength"], [3.0139, 3.0401, 5.5476])
    np.testing.assert_allclose(out["depth"], [0.02168, 0.02170, 0.02131])
    np.testing.assert_allclose(out["err"], [7.585e-05, 7.368e-05, 2.085e-04])
    np.testing.assert_allclose(out["bin_width"], [0.02639, 0.02617, 0.32738])


def test_parse_tiberius_format_excludes_bad_pixel_flags():
    text = (
        "# Wavelength (um), (Rp/Rs)^2, sigma((Rp/Rs)^2), Bad pixel column? \n"
        "3.000667 0.021309 0.000094 0 \n"
        "3.013890 0.021338 0.000098 1 \n"
        "3.027057 0.021568 0.000097 0 \n"
        "3.040171 0.021504 0.000097 0 \n"
    )
    out = pl.parse_reduction(text, name="TIBERIUS")
    assert out["format"] == "tiberius"
    assert out["n_points"] == 3
    assert out["n_bad_flagged"] == 1
    assert out["n_rows"] == 4
    np.testing.assert_allclose(out["wavelength"], [3.000667, 3.027057, 3.040171])


def test_parse_tshirt_tab_separated_format():
    text = (
        "wave\tdepth\tdepth err\n"
        "3.017\t0.021611142\t7.09E-05\n"
        "3.068\t0.021493965\t7.36E-05\n"
    )
    out = pl.parse_reduction(text, name="TSHIRT")
    assert out["format"] == "tshirt"
    assert out["n_points"] == 2
    np.testing.assert_allclose(out["wavelength"], [3.017, 3.068])
    np.testing.assert_allclose(out["depth"], [0.021611142, 0.021493965])
    np.testing.assert_allclose(out["err"], [7.09e-05, 7.36e-05])


def test_parse_model_with_header_metadata():
    text = (
        "# redist=full, Metallicity = 10 solar , C/O= 0.35, log(K_cld)=-2.15 cm2/g , Chi_sq/N = 1.29\n"
        "# wl [um]           Depth  \n"
        "3.0138621609 2.1613844968e-02\n"
        "3.0401438965 2.1611278657e-02\n"
        "3.0662108222 2.1577705893e-02\n"
    )
    out = pl.parse_model(text, name="ScCHIMERA_MODEL")
    assert out["n_points"] == 3
    assert out["meta"]["chi2_per_point"] == pytest.approx(1.29)
    assert out["meta"]["unit_label"] == "micron"
    assert "redist=full" in out["meta"]["description"]
    np.testing.assert_allclose(out["wavelength"], [3.0138621609, 3.0401438965, 3.0662108222])


def test_parse_phoenix_style_model_header():
    text = (
        " #Transit Spectrum (binned to PRISM Firefly obs)\n"
        " #Chi_square (per point):1.3158494393693982\n"
        " #Total chi:122.37399786135404\n"
        " #Wavelength (Angstrom), Transit Depth (Rp/Rs)^2\n"
        "3.0138621609 0.02169\n"
        "3.0401438965 0.02167\n"
    )
    out = pl.parse_model(text, name="PHOENIX_MODEL")
    assert out["n_points"] == 2
    assert out["meta"]["chi2_per_point"] == pytest.approx(1.3158494393693982)
    assert out["meta"]["total_chi2"] == pytest.approx(122.37399786135404)
    assert "Angstrom" in out["meta"]["unit_label"]


def test_read_zenodo_zip_ignores_macos_junk():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("ZENODO/", "")
        zf.writestr("ZENODO/README", "units are microns and (Rp/Rs)^2")
        zf.writestr("ZENODO/.DS_Store", "junk")
        zf.writestr("__MACOSX/ZENODO/._README", "junk")
        zf.writestr("ZENODO/TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt", "1 2 3\n")
        zf.writestr("ZENODO/MODEL_FITS/.DS_Store", "junk")
        zf.writestr("ZENODO/MODEL_FITS/ScCHIMERA_MODEL.txt", "3.0 0.0213\n")
    content = buf.getvalue()
    kept = pl.read_zenodo_zip(content)
    assert set(kept) == {"README", "TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt",
                         "MODEL_FITS/ScCHIMERA_MODEL.txt"}
    assert kept["README"].startswith(b"units are microns")
    inv = pl.zip_inventory(content)
    ignored = {e["name"] for e in inv if e["ignored"]}
    assert "__MACOSX/ZENODO/._README" in ignored
    assert "ZENODO/.DS_Store" in ignored
    assert "ZENODO/MODEL_FITS/ScCHIMERA_MODEL.txt" not in ignored


# --------------------------------------------------------------------------- band-metric tests
def test_band_metric_recovers_injected_gaussian_co2_bump():
    w, y, e = _synthetic_spectrum(seed=1, amp=1.2e-3, noise=1.0e-4)
    res = pl.band_depth_metric(w, y, e)
    assert 800.0 < res["delta_ppm"] < 1150.0
    assert res["delta_err_ppm"] > 0
    assert res["sigma"] > 8.0
    assert res["sigma"] == pytest.approx(res["delta_ppm"] / res["delta_err_ppm"])
    assert res["n_band"] >= 5 and res["n_blue"] >= 5 and res["n_red"] >= 5
    # noise-free version: the measured excess is the band mean of the Gaussian minus its tails
    w2 = np.linspace(3.0, 5.5, 251)
    y2 = CONTINUUM_LEVEL + _gaussian_bump(w2, amp=1.2e-3, sigma=0.09)
    res2 = pl.band_depth_metric(w2, y2, np.full_like(w2, 1e-4))
    assert 950.0 < res2["delta_ppm"] < 1150.0
    assert res2["band_depth_ppm"] > res2["continuum_depth_ppm"]


def test_band_metric_is_null_without_a_bump():
    w, y, e = _synthetic_spectrum(seed=3, amp=0.0, noise=1.0e-4)
    res = pl.band_depth_metric(w, y, e)
    assert abs(res["sigma"]) < 3.0
    assert abs(res["delta_ppm"]) < 3.0 * res["delta_err_ppm"]
    # exact flat spectrum gives exactly zero
    flat = pl.band_depth_metric(w, np.full_like(w, CONTINUUM_LEVEL), e)
    assert flat["delta_ppm"] == pytest.approx(0.0, abs=1e-9)
    assert flat["sigma"] == pytest.approx(0.0, abs=1e-9)


def test_band_metric_negative_controls_are_null_for_a_realistic_spectrum():
    w, y, e = _synthetic_spectrum(seed=7, amp=1.2e-3, noise=1.0e-4)
    long_ctrl = pl.band_depth_metric(w, y, e, pl.CONTROL_LONG_BAND, pl.CONTROL_LONG_BLUE, pl.CONTROL_LONG_RED)
    flat_ctrl = pl.band_depth_metric(w, y, e, pl.CONTROL_FLAT_BAND, pl.CONTROL_FLAT_BLUE, pl.CONTROL_FLAT_RED)
    co2 = pl.band_depth_metric(w, y, e)
    assert abs(long_ctrl["sigma"]) < 3.0
    assert abs(flat_ctrl["sigma"]) < 3.0
    assert co2["sigma"] > 8.0
    assert abs(long_ctrl["delta_ppm"]) < 0.1 * co2["delta_ppm"]


def test_band_metric_raises_when_a_window_is_uncovered():
    w = np.linspace(3.0, 3.8, 40)
    y = np.full_like(w, CONTINUUM_LEVEL)
    e = np.full_like(w, 1e-4)
    with pytest.raises(ValueError):
        pl.band_depth_metric(w, y, e)


# --------------------------------------------------------------------------- interpolation / combination
def test_interpolate_spectrum_does_not_extrapolate():
    w_src = np.array([4.0, 4.5, 5.0])
    y_src = np.array([1.0, 2.0, 3.0])
    e_src = np.array([0.1, 0.2, 0.3])
    y, e, valid = pl.interpolate_spectrum(w_src, y_src, e_src, np.array([3.5, 4.25, 4.75, 5.5]))
    np.testing.assert_array_equal(valid, [False, True, True, False])
    assert np.isnan(y[0]) and np.isnan(y[-1])
    assert y[1] == pytest.approx(1.5)
    assert y[2] == pytest.approx(2.5)
    assert e[1] == pytest.approx(0.15)
    assert e[2] == pytest.approx(0.25)


def test_combine_spectra_weighted_mean_and_correlated_error():
    grid = np.array([4.0, 4.5])
    a = (np.array([3.0, 5.0]), np.full(2, 0.0210), np.full(2, 1.0e-4))
    b = (np.array([3.0, 5.0]), np.full(2, 0.0220), np.full(2, 2.0e-4))
    out = pl.combine_spectra({"A": a, "B": b}, grid)
    np.testing.assert_allclose(out["depth"], [0.0212, 0.0212])
    np.testing.assert_allclose(out["err_formal"], np.sqrt(1.0 / 1.25e8))
    np.testing.assert_allclose(out["err_correlated"], 1.2e-4)
    assert np.all(out["err_formal"] < out["err_correlated"])
    np.testing.assert_array_equal(out["n_used"], [2, 2])
    np.testing.assert_allclose(out["scatter"], [np.std([0.0210, 0.0220], ddof=1)] * 2)


def test_combine_spectra_drops_points_outside_a_reduction_coverage():
    grid = np.array([4.0, 4.5])
    a = (np.array([3.0, 5.0]), np.full(2, 0.0210), np.full(2, 1.0e-4))
    b = (np.array([4.4, 4.6]), np.full(2, 0.0220), np.full(2, 2.0e-4))
    out = pl.combine_spectra({"A": a, "B": b}, grid)
    np.testing.assert_array_equal(out["n_used"], [1, 2])
    assert out["depth"][0] == pytest.approx(0.0210)
    assert out["depth"][1] == pytest.approx(0.0212)


# --------------------------------------------------------------------------- chi2 / BIC tests
def test_chi2_comparison_prefers_model_with_co2_bump():
    w, y, e = _synthetic_spectrum(seed=5, amp=1.2e-3, noise=6.0e-5, n=140)
    wm = np.linspace(3.0, 5.5, 80)
    full = (wm, CONTINUUM_LEVEL + _gaussian_bump(wm, amp=1.2e-3, sigma=0.09))
    noco2 = (wm, np.full_like(wm, CONTINUUM_LEVEL))
    cmp = pl.compare_models(w, y, e, {"full": full, "no_co2": noco2}, window=pl.CO2_FIT_WINDOW, reference="full")
    cf = cmp["models"]["full"]
    cn = cmp["models"]["no_co2"]
    assert cf["delta_chi2_vs_ref"] == pytest.approx(0.0)
    assert cf["chi2"] < cn["chi2"]
    assert cn["delta_chi2_vs_ref"] > 50.0
    assert cn["sigma_equiv_vs_ref"] > 7.0
    assert cn["sigma_equiv_vs_ref"] == pytest.approx(np.sqrt(cn["delta_chi2_vs_ref"]))
    assert cf["bic"] < cn["bic"]
    assert cn["delta_bic_vs_ref"] == pytest.approx(cn["delta_chi2_vs_ref"])  # same k
    assert cn["preferred_over_ref"] is False
    assert cmp["n_points"] == int(np.sum((w >= pl.CO2_FIT_WINDOW[0]) & (w <= pl.CO2_FIT_WINDOW[1])))


def test_chi2_comparison_prefers_no_co2_model_when_no_bump_is_injected():
    w, y, e = _synthetic_spectrum(seed=6, amp=0.0, noise=6.0e-5, n=140)
    wm = np.linspace(3.0, 5.5, 80)
    full = (wm, CONTINUUM_LEVEL + _gaussian_bump(wm, amp=1.2e-3, sigma=0.09))
    noco2 = (wm, np.full_like(wm, CONTINUUM_LEVEL))
    cmp = pl.compare_models(w, y, e, {"full": full, "no_co2": noco2}, window=pl.CO2_FIT_WINDOW, reference="full")
    cn = cmp["models"]["no_co2"]
    assert cn["chi2"] < cmp["models"]["full"]["chi2"]
    assert cn["delta_chi2_vs_ref"] < 0.0
    assert cn["preferred_over_ref"] is True
    assert cn["sigma_equiv_vs_ref"] == 0.0  # clipped at zero for a disfavoured model


def test_model_chi2_formula_and_bic_penalty():
    w = np.array([4.0, 4.1, 4.2, 4.3])
    y = np.array([0.020, 0.021, 0.022, 0.023])
    e = np.array([0.001, 0.001, 0.001, 0.001])
    # constant model 0.019 -> residuals 1, 2, 3, 4 sigma -> chi2 = 1 + 4 + 9 + 16 = 30
    wm = np.array([3.0, 5.0])
    ym = np.array([0.019, 0.019])
    res0 = pl.model_chi2(w, y, e, wm, ym, window=None, k=0)
    assert res0["n_points"] == 4
    assert res0["chi2"] == pytest.approx(30.0)
    assert res0["chi2_red"] == pytest.approx(7.5)
    assert res0["bic"] == pytest.approx(30.0)
    res2 = pl.model_chi2(w, y, e, wm, ym, window=None, k=2)
    assert res2["bic"] == pytest.approx(30.0 + 2.0 * np.log(4.0))
    assert res2["chi2_red"] == pytest.approx(15.0)
    # window keeps only 4.2 and 4.3 -> 2 points, 2 squared residuals of 3 and 4 sigma
    resw = pl.model_chi2(w, y, e, wm, ym, window=(4.15, 4.4), k=0)
    assert resw["n_points"] == 2
    assert resw["chi2"] == pytest.approx(3.0 ** 2 + 4.0 ** 2)


def test_compare_models_different_k_changes_bic_not_delta_chi2():
    w = np.array([4.0, 4.1, 4.2, 4.3, 4.4, 4.5])
    e = np.full(6, 0.001)
    y = np.full(6, 0.021)
    wm = np.array([3.0, 5.0])
    models = {"full": (wm, np.array([0.021, 0.021])), "flat": (wm, np.array([0.022, 0.022]))}
    c0 = pl.compare_models(w, y, e, models, window=None, reference="full", k=0)
    c3 = pl.compare_models(w, y, e, models, window=None, reference="full", k=3)
    assert c0["models"]["flat"]["delta_chi2_vs_ref"] == pytest.approx(c3["models"]["flat"]["delta_chi2_vs_ref"])
    # BIC difference between two equal-k models is independent of k
    assert c0["models"]["flat"]["delta_bic_vs_ref"] == pytest.approx(c3["models"]["flat"]["delta_bic_vs_ref"])
    assert c3["models"]["full"]["bic"] - c0["models"]["full"]["bic"] == pytest.approx(3.0 * np.log(6.0))


def test_constant_offset_chi2_recovers_offset():
    w = np.linspace(4.0, 5.0, 11)
    e = np.full_like(w, 1e-4)
    y = CONTINUUM_LEVEL + np.zeros_like(w)
    model = (w, y + 5e-4)  # model sits 500 ppm above the data
    out = pl.constant_offset_chi2(w, y, e, *model)
    assert out["offset_ppm"] == pytest.approx(-500.0, abs=1e-6)
    assert out["chi2_raw"] == pytest.approx(275.0)  # 11 points x (500/100)^2
    assert out["chi2_offset_corrected"] == pytest.approx(0.0, abs=1e-6)


# --------------------------------------------------------------------------- plotting
def test_make_transmission_plot_writes_png(tmp_path):
    w, y, e = _synthetic_spectrum(seed=2, amp=1.2e-3, noise=1.0e-4, n=95)
    wm = np.linspace(3.0, 5.5, 120)
    full = (wm, CONTINUUM_LEVEL + _gaussian_bump(wm, amp=1.2e-3, sigma=0.09))
    noco2 = (wm, np.full_like(wm, CONTINUUM_LEVEL))
    out = tmp_path / "plot.png"
    pl.make_transmission_plot(
        out, w, y, e, {"FIREFLY": (w, y, e)}, {"full": full, "no_co2": noco2},
        chi2_full=50.0, chi2_noco2=900.0, n_window=45,
    )
    assert out.exists()
    assert out.stat().st_size > 10_000


# --------------------------------------------------------------------------- optional real-data test
def test_cached_real_zenodo_data_if_present():
    hits = glob.glob(str(ROOT / "data" / "cache" / "jwst_followup" / "zenodo_6959427_zip.bin"))
    if not hits:
        pytest.skip("no cached Zenodo 6959427 archive available")
    content = Path(hits[0]).read_bytes()
    assert len(content) == 375091
    assert hashlib.md5(content).hexdigest() == "578368eb0c86014462f109d1e8699693"
    files = pl.read_zenodo_zip(content)
    assert "README" in files
    assert all(f"TRANSMISSION_SPECTRA_DATA/{f}" in files for f in [
        "EUREKA_REDUCTION.txt", "FIREFLY_REDUCTION.txt", "TIBERIUS_REDUCTION.txt", "TSHIRT_REDUCTION.txt"])
    spectra = {
        "EUREKA": pl.parse_reduction(files["TRANSMISSION_SPECTRA_DATA/EUREKA_REDUCTION.txt"].decode(), "EUREKA"),
        "FIREFLY": pl.parse_reduction(files["TRANSMISSION_SPECTRA_DATA/FIREFLY_REDUCTION.txt"].decode(), "FIREFLY"),
        "TIBERIUS": pl.parse_reduction(files["TRANSMISSION_SPECTRA_DATA/TIBERIUS_REDUCTION.txt"].decode(), "TIBERIUS"),
        "TSHIRT": pl.parse_reduction(files["TRANSMISSION_SPECTRA_DATA/TSHIRT_REDUCTION.txt"].decode(), "TSHIRT"),
    }
    assert spectra["EUREKA"]["n_points"] == 94
    assert spectra["FIREFLY"]["n_points"] == 95
    assert spectra["TIBERIUS"]["n_points"] == 225 and spectra["TIBERIUS"]["n_bad_flagged"] == 18
    assert spectra["TSHIRT"]["n_points"] == 67
    for s in spectra.values():
        assert s["wave_min"] < 3.1 and s["wave_max"] > 5.25
    ff = spectra["FIREFLY"]
    co2 = pl.band_depth_metric(ff["wavelength"], ff["depth"], ff["err"])
    assert 900.0 < co2["delta_ppm"] < 1150.0
    assert co2["sigma"] > 10.0

    full = pl.parse_model(files["MODEL_FITS/ScCHIMERA_MODEL.txt"].decode(), "ScCHIMERA_MODEL")
    noco2 = pl.parse_model(files["MODEL_FITS/ScCHIMERA_MODEL_noCO2.txt"].decode(), "ScCHIMERA_MODEL_noCO2")
    cmp_win = pl.compare_models(ff["wavelength"], ff["depth"], ff["err"],
                                {"ScCHIMERA_MODEL": (full["wavelength"], full["depth"]),
                                 "ScCHIMERA_MODEL_noCO2": (noco2["wavelength"], noco2["depth"])},
                                window=pl.CO2_FIT_WINDOW, reference="ScCHIMERA_MODEL")
    assert cmp_win["n_points"] == 51
    assert cmp_win["models"]["ScCHIMERA_MODEL_noCO2"]["chi2"] > cmp_win["models"]["ScCHIMERA_MODEL"]["chi2"]
    assert cmp_win["models"]["ScCHIMERA_MODEL_noCO2"]["delta_chi2_vs_ref"] > 500.0
    cmp_full = pl.model_chi2(ff["wavelength"], ff["depth"], ff["err"], full["wavelength"], full["depth"],
                             window=pl.FULL_WINDOW)
    assert cmp_full["n_points"] == 95
    assert cmp_full["chi2_red"] == pytest.approx(1.29, abs=0.02)  # matches the published header Chi_sq/N = 1.29
