"""Unit tests for the DESI DR1 spectroscopic verification pipeline.

Synthetic spectra (with noise, emission/absorption lines, redshift and radial
velocity shifts) verify the numerical machinery without network access.  Optional
tests use the cached real DESI DR1 files and extracted spectra when present.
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

_spec = _ilu.spec_from_file_location("desi_spectra_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["desi_spectra_pipeline"] = pl
_spec.loader.exec_module(pl)


# --------------------------------------------------------------------------- helpers
def _synthetic_spectrum(*, cont=1.0, noise=0.05, seed=0, lines=None, absorption=None, z=0.0, rv_kms=0.0,
                        wmin=3600.0, wmax=9824.0, dlam=0.8, noise_vector=None):
    """Make a flat-continuum synthetic spectrum with Gaussian lines and Gaussian noise."""
    rng = np.random.default_rng(seed)
    w = np.arange(wmin, wmax, dlam, dtype=float)
    model = np.full(w.size, float(cont), dtype=float)
    shift = (1.0 + z) * (1.0 + rv_kms / pl.C_KMS)
    for rest, amp, sigma_A in (lines or []):
        obs = rest * shift
        model += amp * np.exp(-0.5 * ((w - obs) / sigma_A) ** 2)
    for rest, depth, sigma_A in (absorption or []):
        obs = rest * shift
        model -= depth * np.exp(-0.5 * ((w - obs) / sigma_A) ** 2)
    sigma = np.full(w.size, noise * cont, dtype=float)
    eps = rng.normal(0.0, 1.0, w.size) if noise_vector is None else np.asarray(noise_vector, dtype=float)
    flux = model + eps * sigma
    ivar = 1.0 / sigma ** 2
    return w, flux, ivar


def _gaussian_area(amp, sigma_A):
    return amp * sigma_A * np.sqrt(2.0 * np.pi)


# --------------------------------------------------------------------------- redshift / wavelength
def test_observed_wavelength_redshift():
    assert pl.observed_wavelength(2798.75, 1.5) == pytest.approx(6996.875, rel=1e-9)
    assert pl.observed_wavelength(1549.48, 1.803918) == pytest.approx(4344.6, abs=0.2)
    obs = pl.observed_wavelength(np.array([3727.09, 4862.68, 6564.61]), 0.37)
    assert obs == pytest.approx(np.array([3727.09, 4862.68, 6564.61]) * 1.37, rel=1e-9)
    # a QSO at z=1.8 has C IV, C III] and Mg II in DESI coverage but Ly-alpha and H-alpha outside
    z = 1.8
    assert 3600.0 <= pl.observed_wavelength(1549.48, z) <= 9824.0
    assert pl.observed_wavelength(1215.67, z) < 3600.0
    assert pl.observed_wavelength(6564.61, z) > 9824.0


def test_velocity_window_masks():
    w = np.arange(4300.0, 4400.0, 0.8)
    center = 4344.6
    win = pl.velocity_window(w, center, 500.0)
    dv = pl.C_KMS * (w - center) / center
    assert win.sum() > 10
    assert np.max(np.abs(dv[win])) <= 500.0 + 1e-9
    assert np.min(np.abs(dv[~win])) > 500.0


# --------------------------------------------------------------------------- camera combining
def test_combine_cameras_sorts_masks_and_flags_bad_pixels():
    wb = np.arange(3600.0, 5800.0 + 1.0, 2.0)
    wr = np.arange(5760.0, 7620.0 + 1.0, 2.0)
    wz = np.arange(7520.0, 9824.0 + 1.0, 2.0)
    fb = np.linspace(1.0, 2.0, wb.size)
    fr = np.linspace(2.0, 3.0, wr.size)
    fz = np.linspace(3.0, 4.0, wz.size)
    ivb = np.ones(wb.size)
    ivr = np.ones(wr.size)
    ivz = np.ones(wz.size)
    mb = np.zeros(wb.size, dtype=int)
    mr = np.zeros(wr.size, dtype=int)
    mz = np.zeros(wz.size, dtype=int)
    # inject bad pixels
    ivb[5] = 0.0          # ivar<=0
    mb[10] = 4            # masked
    fr[3] = np.nan        # non-finite flux
    mz[7] = 1             # masked
    ivz[9] = -1.0         # negative ivar
    cams = {
        "B": {"wavelength": wb, "flux": fb, "ivar": ivb, "mask": mb},
        "R": {"wavelength": wr, "flux": fr, "ivar": ivr, "mask": mr},
        "Z": {"wavelength": wz, "flux": fz, "ivar": ivz, "mask": mz},
    }
    out = pl.combine_cameras(cams)
    n = wb.size + wr.size + wz.size
    assert out["wavelength"].size == n
    assert np.all(np.diff(out["wavelength"]) >= 0)          # sorted by wavelength
    assert set(np.unique(out["camera"])) == {"B", "R", "Z"}
    # overlap regions keep both cameras
    ov_br = (out["wavelength"] >= 5760.0) & (out["wavelength"] <= 5800.0)
    assert set(np.unique(out["camera"][ov_br])) == {"B", "R"}
    ov_rz = (out["wavelength"] >= 7520.0) & (out["wavelength"] <= 7620.0)
    assert set(np.unique(out["camera"][ov_rz])) == {"R", "Z"}
    # bad pixels are flagged
    assert out["good"].sum() == n - 5
    assert sorted(out["bad_reason"][~out["good"]].tolist()) == ["ivar<=0", "ivar<=0", "mask", "mask", "non-finite"]
    # camera assignment preserved with the sort
    idx = np.where(out["camera"] == "B")[0]
    assert np.allclose(out["wavelength"][idx], wb)
    assert np.isnan(out["flux"][(out["camera"] == "R") & (out["wavelength"] == 5766.0)][0])


def test_combine_cameras_length_mismatch_raises():
    with pytest.raises(ValueError):
        pl.combine_cameras({"B": {"wavelength": np.arange(5.0), "flux": np.arange(4.0), "ivar": np.ones(5), "mask": np.zeros(5)}})


# --------------------------------------------------------------------------- continuum
def test_continuum_recovers_smooth_baseline_and_ignores_emission_lines():
    rng = np.random.default_rng(3)
    w = np.arange(3600.0, 9824.0, 0.8)
    x = (w - 6700.0) / 1000.0
    true_cont = 2.0 + 0.6 * x + 0.15 * x ** 2
    line_centers = [5106.0, 6661.7, 6861.1, 8993.3]
    model = true_cont.copy()
    for c in line_centers:
        model += 6.0 * np.exp(-0.5 * ((w - c) / 1.2) ** 2)
    flux = model + rng.normal(0.0, 0.03, w.size)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good, window_A=121.0, sigma=3.0, n_iter=4)
    assert np.all(np.isfinite(cont))
    rel = np.abs(cont - true_cont) / true_cont
    assert np.median(rel) < 0.01
    assert np.percentile(rel, 95) < 0.03
    # continuum is not inflated at the centres of strong narrow lines
    for c in line_centers:
        i = int(np.argmin(np.abs(w - c)))
        assert abs(cont[i] - true_cont[i]) / true_cont[i] < 0.03


def test_continuum_handles_masked_pixels():
    w = np.arange(4000.0, 6000.0, 1.0)
    flux = np.full(w.size, 5.0)
    flux[100:140] = 1e6  # huge masked artefact
    good = np.ones(w.size, dtype=bool)
    good[100:140] = False
    cont = pl.estimate_continuum(w, flux, good, window_A=101.0)
    assert np.all(np.isfinite(cont))
    assert np.median(np.abs(cont - 5.0)) < 0.05


# --------------------------------------------------------------------------- line detection
def test_galaxy_emission_lines_detected_with_noise_and_classification_consistent():
    z = 0.37
    lines = [
        (3727.09, 5.0, 1.2),   # [O II]
        (4862.68, 2.0, 1.2),   # H-beta
        (5008.24, 6.0, 1.2),   # [O III] 5007
        (6564.61, 4.0, 1.2),   # H-alpha
    ]
    w, flux, ivar = _synthetic_spectrum(noise=0.05, seed=11, lines=lines, z=z)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good)
    em = pl.analyze_emission_lines(w, flux, ivar, good, cont, z)
    by = {l["name"]: l for l in em}
    for name in ("[O II] 3727", "H-beta 4863", "[O III] 5008", "H-alpha 6565"):
        assert by[name]["in_range"]
        assert by[name]["snr"] > 8.0, f"{name} SNR too low: {by[name]['snr']}"
    # lines not injected are consistent with noise
    assert abs(by["[N II] 6585"]["snr"]) < 4.0
    assert abs(by["H-delta 4102"]["snr"]) < 4.0
    # QSO rest-frame lines are outside the DESI coverage for a z=0.37 galaxy
    assert by["C IV 1549"]["in_range"] is False
    assert by["Ly-alpha 1216"]["in_range"] is False
    # integrated line flux of H-alpha is recovered (within 25%)
    expected = _gaussian_area(4.0, 1.2)
    assert by["H-alpha 6565"]["line_flux"] == pytest.approx(expected, rel=0.25)
    assert by["H-alpha 6565"]["line_flux_err"] > 0
    # narrow lines: crude FWHM should be well below 1000 km/s
    assert by["[O II] 3727"]["fwhm_kms"] is not None
    assert by["[O II] 3727"]["fwhm_kms"] < 600.0
    chk = pl.sanity_check_classification("GALAXY", z, em)
    assert chk["verdict"] == "consistent"
    assert chk["n_emission_detected"] >= 4
    assert "C IV 1549" in chk["emission_outside_coverage"]


def test_snr_scales_as_sqrt_of_noise_and_linearly_with_amplitude():
    z = 0.37
    base_lines = [(6564.61, 2.0, 1.2)]
    w, flux_hi, ivar_hi = _synthetic_spectrum(noise=0.05, seed=5, lines=base_lines, z=z)
    # same noise realisation, half the noise -> SNR should double
    rng = np.random.default_rng(5)
    eps = rng.normal(0.0, 1.0, w.size)
    _, flux_lo, ivar_lo = _synthetic_spectrum(noise=0.025, seed=5, lines=base_lines, z=z, noise_vector=eps)
    good = np.ones(w.size, dtype=bool)
    c_hi = pl.estimate_continuum(w, flux_hi, good)
    c_lo = pl.estimate_continuum(w, flux_lo, good)
    obs = pl.observed_wavelength(6564.61, z)
    snr_hi = pl.measure_line(w, flux_hi, ivar_hi, good, c_hi, obs, name="H-alpha")["snr"]
    snr_lo = pl.measure_line(w, flux_lo, ivar_lo, good, c_lo, obs, name="H-alpha")["snr"]
    assert snr_hi > 5
    assert snr_lo / snr_hi == pytest.approx(2.0, rel=0.05)
    # double the line amplitude at fixed noise -> SNR should double
    _, flux_2x, ivar_2x = _synthetic_spectrum(noise=0.05, seed=5, lines=[(6564.61, 4.0, 1.2)], z=z, noise_vector=eps)
    c_2x = pl.estimate_continuum(w, flux_2x, good)
    snr_2x = pl.measure_line(w, flux_2x, ivar_2x, good, c_2x, obs, name="H-alpha")["snr"]
    assert snr_2x / snr_hi == pytest.approx(2.0, rel=0.05)


def test_measure_line_outside_coverage_is_reported_not_detected():
    w, flux, ivar = _synthetic_spectrum(seed=1, lines=[(3727.09, 5.0, 1.2)], z=0.37)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good)
    res = pl.measure_line(w, flux, ivar, good, cont, 15000.0, name="far-red")
    assert res["in_range"] is False
    assert res["snr"] is None
    assert res["status"] == "outside_coverage"


def test_absorption_lines_and_radial_velocity_in_synthetic_star():
    rv_true = 35.0
    z_true = rv_true / pl.C_KMS
    # depths are absolute flux units around continuum = 10 (e.g. 4.5 = 45% deep)
    abs_lines = [
        (3934.80, 4.5, 3934.80 * 60.0 / pl.C_KMS),
        (3969.60, 4.5, 3969.60 * 60.0 / pl.C_KMS),
        (4304.40, 1.0, 4304.40 * 60.0 / pl.C_KMS),
        (4862.68, 2.5, 4862.68 * 60.0 / pl.C_KMS),
        (5175.00, 1.5, 5175.00 * 60.0 / pl.C_KMS),
        (5892.50, 2.5, 5892.50 * 60.0 / pl.C_KMS),
        (6564.61, 2.5, 6564.61 * 60.0 / pl.C_KMS),
        (8542.09, 1.5, 8542.09 * 60.0 / pl.C_KMS),
        (8662.14, 1.5, 8662.14 * 60.0 / pl.C_KMS),
    ]
    w, flux, ivar = _synthetic_spectrum(cont=10.0, noise=0.02, seed=7, absorption=abs_lines, z=0.0, rv_kms=rv_true)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good, window_A=121.0)
    ab = pl.analyze_absorption_lines(w, flux, ivar, good, cont, z_true)
    by = {l["name"]: l for l in ab}
    for name in ("Ca II K 3934", "Ca II H 3969"):
        assert by[name]["depth_snr"] > 10.0, f"{name} depth SNR too low: {by[name]['depth_snr']}"
    for name in ("H-beta 4863", "Na D 5892", "H-alpha 6565", "Mg I 5175", "Ca II 8542"):
        assert by[name]["depth_snr"] > 5.0, f"{name} depth SNR too low: {by[name]['depth_snr']}"
    for name in ("Ca II K 3934", "Ca II H 3969", "H-beta 4863", "Na D 5892", "H-alpha 6565"):
        assert by[name]["depth_fraction"] > 0.03
    rv = pl.measure_radial_velocity(w, flux, ivar, good, cont, v_min=-400.0, v_max=400.0, dv=5.0, sigma_kms=60.0)
    assert rv["rv_kms"] == pytest.approx(rv_true, abs=10.0)
    assert rv["peak_score"] > 10.0
    assert rv["n_lines_used"] == 9
    assert rv["z_rv"] == pytest.approx(rv["rv_kms"] / pl.C_KMS)
    # emission-line analysis at the same redshift finds absorption (negative SNR), no emission detections
    em = pl.analyze_emission_lines(w, flux, ivar, good, cont, z_true)
    ha = next(l for l in em if l["name"] == "H-alpha 6565")
    assert ha["snr"] < -5.0
    chk = pl.sanity_check_classification("STAR", z_true, em, ab, radial_velocity=rv)
    assert chk["verdict"] == "consistent"
    assert chk["n_absorption_detected"] >= 6
    assert chk["n_emission_detected"] == 0


# --------------------------------------------------------------------------- classification sanity
def test_qso_broad_lines_consistent():
    z = 1.8
    lines = [
        (1549.48, 3.0, 12.0),   # broad C IV (sigma ~ 2300 km/s)
        (1908.73, 2.0, 8.0),    # C III]
        (2798.75, 1.5, 10.0),   # Mg II
    ]
    w, flux, ivar = _synthetic_spectrum(noise=0.05, seed=21, lines=lines, z=z)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good)
    em = pl.analyze_emission_lines(w, flux, ivar, good, cont, z)
    by = {l["name"]: l for l in em}
    for name in ("C IV 1549", "C III] 1909", "Mg II 2798"):
        assert by[name]["snr"] > 8.0
    assert by["C IV 1549"]["fwhm_kms"] > 1000.0
    assert by["Ly-alpha 1216"]["in_range"] is False
    chk = pl.sanity_check_classification("QSO", z, em)
    assert chk["verdict"] == "consistent"
    assert chk["n_emission_detected"] >= 3


def test_qso_with_only_narrow_galaxy_lines_is_partially_consistent():
    z = 0.3
    lines = [(4862.68, 4.0, 1.2), (5008.24, 6.0, 1.2), (6564.61, 5.0, 1.2)]
    w, flux, ivar = _synthetic_spectrum(noise=0.05, seed=22, lines=lines, z=z)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good)
    em = pl.analyze_emission_lines(w, flux, ivar, good, cont, z)
    chk = pl.sanity_check_classification("QSO", z, em)
    assert chk["n_emission_detected"] >= 3
    # Mg II 2798 is inside the coverage at z=0.3 but was not injected -> not detected
    assert any(l["name"] == "Mg II 2798" for l in em if l["in_range"])
    assert chk["verdict"] == "partially consistent"


def test_galaxy_without_emission_is_inconclusive_and_star_with_emission_is_not_consistent():
    z = 0.37
    w, flux, ivar = _synthetic_spectrum(noise=0.05, seed=23)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good)
    em = pl.analyze_emission_lines(w, flux, ivar, good, cont, z)
    chk = pl.sanity_check_classification("GALAXY", z, em)
    assert chk["n_emission_detected"] == 0
    assert chk["verdict"] == "inconclusive"

    # STAR with strong emission plus absorption -> partially consistent (not a clean star)
    abs_lines = [(3934.80, 0.4, 0.8), (3969.60, 0.4, 0.8)]
    lines = [(6564.61, 4.0, 1.2)]  # continuum = 1.0, so 0.4 = 40% deep and 4.0 = 4x continuum emission
    w, flux, ivar = _synthetic_spectrum(noise=0.04, seed=24, lines=lines, absorption=abs_lines, z=0.0)
    good = np.ones(w.size, dtype=bool)
    cont = pl.estimate_continuum(w, flux, good)
    em = pl.analyze_emission_lines(w, flux, ivar, good, cont, 0.0)
    ab = pl.analyze_absorption_lines(w, flux, ivar, good, cont, 0.0)
    chk = pl.sanity_check_classification("STAR", 0.0, em, ab)
    assert chk["n_emission_detected"] >= 1
    assert chk["n_absorption_detected"] >= 2
    assert chk["verdict"] == "partially consistent"


def test_unknown_spectype_is_inconclusive():
    chk = pl.sanity_check_classification("WD", 0.0, [])
    assert chk["verdict"] == "inconclusive"


# --------------------------------------------------------------------------- CSV roundtrip
def test_spectrum_csv_roundtrip():
    w = np.array([3600.0, 3600.8, 3601.6, 5760.0])
    f = np.array([1.5, -0.2, 3.25, 0.0])
    iv = np.array([10.0, 0.0, 4.0, 2.0])
    m = np.array([0, 4, 0, 1])
    cam = np.array(["B", "B", "B", "R"])
    raw = pl.spectrum_to_csv(w, f, iv, m, cam, 39627817440251136)
    back = pl.spectrum_from_csv(raw)
    assert back["targetid"] == 39627817440251136
    assert np.allclose(back["wavelength"], w)
    assert np.allclose(back["flux"], f)
    assert np.allclose(back["ivar"], iv)
    assert np.array_equal(back["mask"], m)
    assert list(back["camera"]) == ["B", "B", "B", "R"]
    assert raw.decode().splitlines()[0] == "wavelength_A,flux,ivar,mask,camera,TARGETID"


# --------------------------------------------------------------------------- optional cached real data
def _cached(pattern: str) -> list[str]:
    return sorted(glob.glob(str(ROOT / "data" / "cache" / "desi_spectra" / pattern)))


def test_parse_real_cached_redrock_and_select_targets_if_present():
    hits = _cached("*redrock*.bin")
    if not hits:
        pytest.skip("no cached DESI redrock FITS file available")
    content = Path(hits[0]).read_bytes()
    rr = pl.parse_redrock_fits(content)
    assert rr["n_rows"] == 500
    assert "REDSHIFTS" in rr["hdu_names"]
    for col in ("TARGETID", "Z", "ZERR", "ZWARN", "SPECTYPE", "DELTACHI2"):
        assert col in rr["redshifts_columns"]
    sel = pl.select_representative_targets(rr["records"])
    assert sel["qso"]["SPECTYPE"] == "QSO" and 1.33 <= sel["qso"]["Z"] <= 2.50
    assert sel["galaxy"]["SPECTYPE"] == "GALAXY" and 0.10 <= sel["galaxy"]["Z"] <= 0.45
    assert sel["star"]["SPECTYPE"] == "STAR" and abs(sel["star"]["Z"]) <= 0.005
    for role in ("qso", "galaxy", "star"):
        assert int(sel[role]["ZWARN"]) == 0
        assert float(sel[role]["DELTACHI2"]) > 100.0


def test_parse_real_cached_emline_if_present():
    hits = _cached("*emline*.bin")
    if not hits:
        pytest.skip("no cached DESI emline FITS file available")
    em = pl.parse_emline_fits(Path(hits[0]).read_bytes())
    assert em["n_rows"] == 500
    assert "EMLINEFIT" in em["hdu_names"]
    # at least one row has a fitted, positive H-alpha line
    assert any((r["lines"].get("H-alpha 6565", {}).get("snr") or -1) > 5 for r in em["records"])


def test_real_extracted_spectra_verify_if_present():
    hits = sorted(glob.glob(str(ROOT / "runs" / "desi_spectra" / "*" / "evidence_raw" / "*spectrum_*.csv")))
    rr_hits = _cached("*redrock*.bin")
    if not hits or not rr_hits:
        pytest.skip("no cached real DESI extracted spectra / redrock file available")
    rr = pl.parse_redrock_fits(Path(rr_hits[0]).read_bytes())
    by_tid = {int(r["TARGETID"]): r for r in rr["records"]}
    checked = 0
    for path in hits[-3:]:
        spec = pl.spectrum_from_csv(Path(path).read_bytes())
        assert spec["wavelength"].size > 7000
        assert np.all(np.diff(spec["wavelength"]) >= 0)
        assert set(np.unique(spec["camera"])) == {"B", "R", "Z"}
        rec = by_tid[spec["targetid"]]
        good = (spec["mask"] == 0) & (spec["ivar"] > 0) & np.isfinite(spec["flux"])
        cont = pl.estimate_continuum(spec["wavelength"], spec["flux"], good)
        assert np.isfinite(cont).mean() > 0.99
        em = pl.analyze_emission_lines(spec["wavelength"], spec["flux"], spec["ivar"], good, cont, float(rec["Z"]))
        ab = pl.analyze_absorption_lines(spec["wavelength"], spec["flux"], spec["ivar"], good, cont, float(rec["Z"])) \
            if rec["SPECTYPE"] == "STAR" else []
        rv = pl.measure_radial_velocity(spec["wavelength"], spec["flux"], spec["ivar"], good, cont) \
            if rec["SPECTYPE"] == "STAR" else None
        chk = pl.sanity_check_classification(rec["SPECTYPE"], float(rec["Z"]), em, ab, radial_velocity=rv)
        assert chk["verdict"] == "consistent"
        checked += 1
    assert checked >= 1
