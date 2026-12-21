"""Unit tests for the Legacy Survey DR10 known-object cross-match / triage pipeline.

Synthetic FITS cutouts, Gaussian sources, catalogue rows and Horizons tables verify
the numerical machinery without network access; optional tests use the cached real
responses when they are present (they skip otherwise).
"""
from __future__ import annotations

import io
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from astropy.io import fits

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("legacysurvey_asteroids_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["legacysurvey_asteroids_pipeline"] = pl
_spec.loader.exec_module(pl)

CACHE = ROOT / "data" / "cache" / "legacysurvey_asteroids"


# --------------------------------------------------------------------------- helpers
def synthetic_cutout_bytes(size: int = 64, *, crval=(150.0, 2.0), pixscale_arcsec: float = 0.262,
                           data: np.ndarray | None = None) -> bytes:
    """Build a small FITS cube with the same WCS header keys as a Legacy Survey cutout."""
    if data is None:
        data = np.zeros((4, size, size), dtype=np.float32)
    hdr = fits.Header()
    hdr["SURVEY"] = "LegacySurvey"
    hdr["VERSION"] = "DR10"
    hdr["BANDS"] = "griz"
    hdr["CTYPE1"] = "RA---TAN"
    hdr["CTYPE2"] = "DEC--TAN"
    hdr["CRVAL1"] = crval[0]
    hdr["CRVAL2"] = crval[1]
    hdr["CRPIX1"] = size / 2.0 + 0.5
    hdr["CRPIX2"] = size / 2.0 + 0.5
    cd = pixscale_arcsec / 3600.0
    hdr["CD1_1"] = -cd
    hdr["CD1_2"] = 0.0
    hdr["CD2_1"] = 0.0
    hdr["CD2_2"] = cd
    hdr["IMAGEW"] = size
    hdr["IMAGEH"] = size
    buf = io.BytesIO()
    fits.PrimaryHDU(data=data.astype(np.float32), header=hdr).writeto(buf)
    return buf.getvalue()


def add_gaussian(image: np.ndarray, x0: float, y0: float, total_flux: float, sigma: float) -> None:
    """Add a 2-D Gaussian of given total flux and width (pixels) to ``image`` in place."""
    ny, nx = image.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    g = np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2.0 * sigma ** 2))
    g *= total_flux / g.sum()
    image += g


# --------------------------------------------------------------------------- photometry / geometry
def test_nanomaggies_to_ab_and_back():
    assert pl.nanomaggies_to_ab(1.0) == pytest.approx(22.5)
    assert pl.nanomaggies_to_ab(10.0) == pytest.approx(20.0)
    assert pl.nanomaggies_to_ab(0.01) == pytest.approx(27.5)
    assert pl.ab_to_nanomaggies(22.5) == pytest.approx(1.0)
    assert pl.ab_to_nanomaggies(20.0) == pytest.approx(10.0)
    for mag in (12.0, 18.5, 24.0):
        assert pl.nanomaggies_to_ab(pl.ab_to_nanomaggies(mag)) == pytest.approx(mag)
    assert math.isnan(pl.nanomaggies_to_ab(0.0))
    assert math.isnan(pl.nanomaggies_to_ab(-3.0))
    arr = pl.nanomaggies_to_ab(np.array([1.0, 10.0, -1.0]))
    assert arr[0] == pytest.approx(22.5) and arr[1] == pytest.approx(20.0) and np.isnan(arr[2])


def test_angular_separation_math():
    # 1 degree along RA at the equator is 3600 arcsec; at dec=60 it is foreshortened by cos(60)
    assert pl.angular_separation_arcsec(10.0, 0.0, 11.0, 0.0) == pytest.approx(3600.0, rel=1e-9)
    assert pl.angular_separation_arcsec(10.0, 60.0, 11.0, 60.0) == pytest.approx(1800.0, rel=1e-3)
    assert pl.angular_separation_arcsec(10.0, 5.0, 10.0, 6.0) == pytest.approx(3600.0, rel=1e-9)
    # small offset: 0.001 deg in RA at dec=0 -> 3.6 arcsec
    assert pl.angular_separation_arcsec(217.3266477, -3.4444994, 217.3276477, -3.4444994) == pytest.approx(
        3.6 * math.cos(math.radians(-3.4445)), rel=1e-4)
    # zero separation
    assert pl.angular_separation_arcsec(217.3266, -3.4445, 217.3266, -3.4445) == pytest.approx(0.0, abs=1e-9)
    # symmetry
    a = pl.angular_separation_arcsec(10.0, 20.0, 11.5, 21.0)
    b = pl.angular_separation_arcsec(11.5, 21.0, 10.0, 20.0)
    assert a == pytest.approx(b)


def test_wrap_ra_delta():
    assert pl.wrap_ra_delta(2.0) == pytest.approx(2.0)
    assert pl.wrap_ra_delta(359.0 - 1.0) == pytest.approx(-2.0)
    assert pl.wrap_ra_delta(1.0 - 359.0) == pytest.approx(2.0)
    assert pl.wrap_ra_delta(-190.0) == pytest.approx(170.0)


def test_small_angle_step_handles_ra_wrap():
    # a step across RA = 0 h of +0.3 deg in RA at Dec 0 is a 0.3 deg step, not 359.7 deg
    assert pl.small_angle_separation_deg(359.9, 0.0, 0.2, 0.0) == pytest.approx(0.3, abs=1e-6)
    assert pl.small_angle_separation_deg(10.0, 0.0, 10.0, 1.0) == pytest.approx(1.0, abs=1e-9)
    # 23.7 deg -> 0.1 deg is a genuine 23.6 deg step across the RA origin (Eros moves fast near Earth)
    track = [{"ra_deg": 23.7, "dec_deg": 5.0}, {"ra_deg": 0.1, "dec_deg": 8.0}, {"ra_deg": 0.5, "dec_deg": 11.0}]
    steps = pl.track_step_motion_deg(track)
    assert len(steps) == 2
    assert 23.0 < steps[0] < 24.0
    assert 2.5 < steps[1] < 3.5


# --------------------------------------------------------------------------- cutout FITS + WCS
def test_parse_cutout_fits_wcs_roundtrip():
    size = 64
    data = np.zeros((4, size, size), dtype=np.float32)
    data[1] = 3.0  # r band constant
    content = synthetic_cutout_bytes(size=size, crval=(217.3266477, -3.4444994), data=data)
    cut = pl.parse_cutout_fits(content)
    assert cut["data"].shape == (4, size, size)
    assert cut["bands"] == "griz"
    assert cut["meta"]["VERSION"] == "DR10"
    assert cut["meta"]["SURVEY"] == "LegacySurvey"
    assert cut["meta"]["pixel_scale_arcsec"] == pytest.approx(0.262, rel=1e-6)
    assert cut["meta"]["fov_arcsec"][0] == pytest.approx(64 * 0.262, rel=1e-6)
    wcs = cut["wcs"]
    # the FITS reference pixel is the array centre: 1-based (32.5, 32.5) = 0-based (31.5, 31.5)
    x, y = pl.sky_to_pixel(wcs, 217.3266477, -3.4444994)
    assert x == pytest.approx(31.5, abs=1e-6)
    assert y == pytest.approx(31.5, abs=1e-6)
    # east is to the left (CD1_1 < 0): +1 pixel in x = -0.262 arcsec in RA
    ra_p, dec_p = pl.pixel_to_sky(wcs, 32.5, 31.5)
    dra_arcsec = (ra_p - 217.3266477) * 3600.0 * math.cos(math.radians(-3.4444994))
    assert dra_arcsec == pytest.approx(-0.262, rel=1e-3)
    assert dec_p == pytest.approx(-3.4444994, abs=1e-6)
    # round trip through an off-centre, non-integer pixel
    ra, dec = pl.pixel_to_sky(wcs, 12.34, 47.89)
    x2, y2 = pl.sky_to_pixel(wcs, ra, dec)
    assert x2 == pytest.approx(12.34, abs=1e-4)
    assert y2 == pytest.approx(47.89, abs=1e-4)
    # north is up (CD2_2 > 0)
    _, dec_n = pl.pixel_to_sky(wcs, 31.5, 41.5)
    assert dec_n > -3.4444994


def test_parse_cutout_rejects_garbage():
    with pytest.raises(Exception):
        pl.parse_cutout_fits(b"<html>not a fits file</html>")


# --------------------------------------------------------------------------- detection
def test_detect_sources_gaussian():
    rng = np.random.default_rng(7)
    size = 64
    sky_sigma = 0.002
    img = rng.normal(0.0, sky_sigma, (size, size))
    x0, y0, flux0, s0 = 40.3, 21.7, 0.40, 2.0
    add_gaussian(img, x0, y0, flux0, s0)
    det = pl.detect_sources(img, sigma_psf_pix=2.0, threshold_sigma=5.0)
    assert len(det) >= 1
    best = det[0]
    assert abs(best["x"] - x0) < 0.3
    assert abs(best["y"] - y0) < 0.3
    assert best["flux_nanomaggies"] == pytest.approx(flux0, rel=0.12)
    assert best["mag_ab"] == pytest.approx(pl.nanomaggies_to_ab(flux0), abs=0.15)
    # expected matched-filter SNR = F / (2 s sqrt(pi) sigma) = 0.40 / (4*1.772*0.002) ~ 28.2
    assert best["snr"] == pytest.approx(28.2, rel=0.25)
    assert best["snr"] > 15


def test_detect_sources_noise_only_has_no_five_sigma_peaks():
    rng = np.random.default_rng(11)
    img = rng.normal(0.0, 0.005, (64, 64))
    det = pl.detect_sources(img, sigma_psf_pix=2.0, threshold_sigma=5.0)
    assert all(d["snr"] >= 5.0 for d in det)
    assert len(det) <= 1  # a 5-sigma matched-filter peak is very rare in pure noise


def test_detect_sources_resolves_two_sources_and_orders_by_snr():
    rng = np.random.default_rng(3)
    img = rng.normal(0.0, 0.002, (64, 64))
    # 12 pixels apart (~3.1 arcsec): well separated relative to the 2-pixel matched filter
    add_gaussian(img, 18.0, 30.0, 0.25, 2.0)
    add_gaussian(img, 30.0, 30.0, 0.80, 2.0)
    det = pl.detect_sources(img, sigma_psf_pix=2.0, threshold_sigma=5.0)
    assert len(det) == 2
    assert det[0]["snr"] > det[1]["snr"]
    xs = sorted([det[0]["x"], det[1]["x"]])
    assert abs(xs[0] - 18.0) < 0.4 and abs(xs[1] - 30.0) < 0.4
    fluxes = sorted([det[0]["flux_nanomaggies"], det[1]["flux_nanomaggies"]])
    assert fluxes[0] == pytest.approx(0.25, rel=0.2)
    assert fluxes[1] == pytest.approx(0.80, rel=0.15)


def test_detect_sources_with_wcs_returns_sky_coordinates():
    rng = np.random.default_rng(5)
    size = 64
    img = rng.normal(0.0, 0.002, (size, size))
    add_gaussian(img, 44.0, 18.0, 0.5, 2.0)
    cut = pl.parse_cutout_fits(synthetic_cutout_bytes(size=size, data=np.stack([img] * 4)))
    det = pl.detect_sources(cut["data"][0], wcs=cut["wcs"])
    assert len(det) == 1
    ra_exp, dec_exp = pl.pixel_to_sky(cut["wcs"], 44.0, 18.0)
    assert det[0]["ra"] == pytest.approx(ra_exp, abs=1e-4)
    assert det[0]["dec"] == pytest.approx(dec_exp, abs=1e-4)


def test_point_source_depth_formula():
    rng = np.random.default_rng(1)
    img = rng.normal(0.0, 0.01, (64, 64))
    dep = pl.point_source_depth(img, sigma_psf_pix=2.0)
    assert dep["sky_sigma_nanomaggies"] == pytest.approx(0.01, rel=0.05)
    expected_flux = 5.0 * dep["sky_sigma_nanomaggies"] * 2.0 * 2.0 * math.sqrt(math.pi)
    assert dep["depth_point_nanomaggies"] == pytest.approx(expected_flux)
    assert dep["depth_point_ab"] == pytest.approx(22.5 - 2.5 * math.log10(expected_flux))
    assert dep["depth_5sigma_ab"] == pytest.approx(dep["depth_point_ab"])
    # the per-pixel 5-sigma limit is optimistic (deeper, numerically larger magnitude) because a
    # point source's light is spread over many pixels; the point-source depth is the honest limit
    assert dep["depth_pixel_ab"] > dep["depth_point_ab"]
    # a source injected at the 5-sigma point-source depth should be detected near threshold
    img2 = rng.normal(0.0, 0.01, (64, 64))
    add_gaussian(img2, 32.0, 32.0, expected_flux, 2.0)
    det = pl.detect_sources(img2, sigma_psf_pix=2.0, threshold_sigma=5.0, sky_sigma=0.01, sky_median=0.0)
    assert len(det) >= 1 and 4.0 <= det[0]["snr"] <= 7.0  # 5-sigma injected + noise realisation


def test_aperture_photometry_recovers_flux():
    rng = np.random.default_rng(9)
    img = rng.normal(0.02, 0.003, (64, 64))
    add_gaussian(img, 30.0, 33.0, 1.5, 2.0)
    ap = pl.aperture_photometry(img, 30.0, 33.0, r_ap=6.0, r_in=10.0, r_out=14.0)
    assert ap["flux_nanomaggies"] == pytest.approx(1.5, rel=0.12)
    assert ap["sky_median_nanomaggies"] == pytest.approx(0.02, abs=0.002)
    assert ap["snr"] > 15
    assert ap["mag_ab"] == pytest.approx(pl.nanomaggies_to_ab(ap["flux_nanomaggies"]))


# --------------------------------------------------------------------------- host / blends
def test_blend_dilution_analysis():
    neighbors = [
        {"sep_arcsec": 7.0, "flux_r": 10.0, "flux_g": 5.0},
        {"sep_arcsec": 14.0, "flux_r": 5.0, "flux_g": 1.0},
        {"sep_arcsec": 20.0, "flux_r": 100.0, "flux_g": 100.0},  # outside max_sep -> ignored
    ]
    out = pl.blend_dilution_analysis(1000.0, neighbors, band="r", max_sep_arcsec=15.0)
    assert out["n_neighbors"] == 2
    assert out["blend_flux_nanomaggies"] == pytest.approx(15.0)
    assert out["host_fraction"] == pytest.approx(1000.0 / 1015.0)
    assert out["blend_flux_fraction"] == pytest.approx(15.0 / 1015.0)
    assert out["depth_correction_factor"] == pytest.approx(1.015)
    # a 10-arcsec photometric aperture only includes the 7-arcsec neighbour
    out10 = pl.blend_dilution_analysis(1000.0, neighbors, band="r", max_sep_arcsec=15.0, aperture_radius_arcsec=10.0)
    assert out10["n_neighbors"] == 1
    assert out10["blend_flux_nanomaggies"] == pytest.approx(10.0)
    # no neighbours -> no dilution
    none = pl.blend_dilution_analysis(500.0, [], band="r")
    assert none["n_neighbors"] == 0 and none["host_fraction"] == pytest.approx(1.0)
    assert none["depth_correction_factor"] == pytest.approx(1.0)


def test_compare_host_records_flags_and_separations():
    tractor = {
        "ra": 217.3266451, "dec": -3.4444993, "mag_g": 12.489, "flux_r": 15704.0, "type": "PSF",
        "fracmasked_g": 0.90, "fracmasked_r": 0.96, "fracmasked_i": 0.97, "fracmasked_z": 0.96,
        "rchisq_g": 121.0, "rchisq_r": 28.7, "rchisq_i": 27.6, "rchisq_z": 23.6,
        "ref_cat": "GE", "ref_id": 3643098875168270592, "ls_id": 10995442468783549,
    }
    gaia = {"source_id": 3643098875168270592, "ra": 217.3266451, "dec": -3.4444993, "phot_g_mean_mag": 11.881,
            "ruwe": 1.06, "parallax": 4.643}
    xmatch = {"id1": 10995442468783549, "id2": 3643098875168270592, "distance": 2.0e-10}
    out = pl.compare_host_records(tractor, gaia, xmatch, 217.3266477, -3.4444994)
    assert out["sep_nea_tractor_arcsec"] < 0.05
    assert out["sep_tractor_gaia_arcsec"] < 1e-6
    assert out["x1p5_distance_arcsec"] == pytest.approx(2.0e-10)
    assert out["tractor_mag_g_minus_gaia_G"] == pytest.approx(12.489 - 11.881)
    assert out["tractor_photometry_suspect"] is True
    assert out["tractor_photometry_masked_fraction_max"] == pytest.approx(0.97)
    # a clean, unmasked star should not be flagged
    clean = {**tractor, "fracmasked_g": 0.01, "fracmasked_r": 0.01, "fracmasked_i": 0.01, "fracmasked_z": 0.01,
             "rchisq_g": 1.0, "rchisq_r": 1.0, "rchisq_i": 1.0, "rchisq_z": 1.0}
    assert pl.compare_host_records(clean, gaia, None, 217.3266477, -3.4444994)["tractor_photometry_suspect"] is False


def test_match_catalog_positions_filters_and_sorts():
    cat = [
        {"ra": 10.01, "dec": 0.0, "name": "far"},       # 36 arcsec away -> outside 10 arcsec
        {"ra": 10.002, "dec": 0.0, "name": "near"},     # 7.2 arcsec
        {"ra": 10.0005, "dec": 0.0, "name": "nearest"}, # 1.8 arcsec
    ]
    out = pl.match_catalog_positions(cat, 10.0, 0.0, radius_arcsec=10.0)
    assert [r["name"] for r in out] == ["nearest", "near"]
    assert out[0]["sep_arcsec"] == pytest.approx(1.8, rel=1e-3)
    assert out[1]["sep_arcsec"] == pytest.approx(7.2, rel=1e-3)


# --------------------------------------------------------------------------- asteroid H-G
def test_hg_expected_magnitude():
    # at zero phase angle the phase integral is 1 and m = H + 5 log10(r * Delta)
    out0 = pl.expected_apparent_magnitude(10.0, 1.5, 2.0, 0.0, G=0.15)
    assert out0["phase_integral"] == pytest.approx(1.0)
    assert out0["mag_v"] == pytest.approx(10.0 + 5.0 * math.log10(3.0))
    # hand-computed check at alpha = 30 deg, G = 0.15
    alpha = 30.0
    t = math.tan(math.radians(alpha) / 2.0)
    phi1, phi2 = math.exp(-3.33 * t ** 0.63), math.exp(-1.87 * t ** 1.22)
    expected = 10.4 + 5.0 * math.log10(1.6 * 2.2) - 2.5 * math.log10(0.85 * phi1 + 0.15 * phi2)
    out = pl.expected_apparent_magnitude(10.4, 1.6, 2.2, alpha, G=0.15)
    assert out["mag_v"] == pytest.approx(expected, rel=1e-12)
    assert out["phi1"] == pytest.approx(phi1) and out["phi2"] == pytest.approx(phi2)
    # Eros-like epoch from the cached Horizons query: H=10.4, G=0.46, r=1.5246, Delta=2.3314, alpha=17.14
    eros = pl.expected_apparent_magnitude(10.4, 1.5246, 2.3314, 17.14, G=0.46)
    assert eros["mag_v"] == pytest.approx(13.75, abs=0.03)
    eros015 = pl.expected_apparent_magnitude(10.4, 1.5246, 2.3314, 17.14, G=0.15)
    assert eros015["mag_v"] > eros["mag_v"]  # lower G is fainter at this phase angle
    # fainter at larger phase angle and at larger distances
    mags = [pl.expected_apparent_magnitude(10.4, 1.6, 2.2, a, G=0.15)["mag_v"] for a in (0.0, 20.0, 40.0, 70.0)]
    assert mags == sorted(mags)
    assert pl.expected_apparent_magnitude(10.4, 1.6, 2.2, 20.0)["mag_v"] < pl.expected_apparent_magnitude(10.4, 2.6, 2.2, 20.0)["mag_v"]


def test_extract_sbdb_physical():
    phys = [
        {"name": "H", "value": "10.40"}, {"name": "G", "value": "0.46"},
        {"name": "diameter", "value": "16.84", "units": "km"}, {"name": "albedo", "value": "0.25"},
        {"name": "rot_per", "value": "5.27"}, {"name": "spec_T", "value": "S"},
    ]
    out = pl.extract_sbdb_physical(phys)
    assert out["H"] == pytest.approx(10.40)
    assert out["G"] == pytest.approx(0.46)
    assert out["diameter_km"] == pytest.approx(16.84)
    assert out["albedo"] == pytest.approx(0.25)
    assert out["rot_per_h"] == pytest.approx(5.27)
    assert out["spectral_type"] == "S"
    assert pl.extract_sbdb_physical(None) == {}


# --------------------------------------------------------------------------- Horizons / track / bricks
def test_parse_horizons_rows_both_formats():
    rows = [
        {"Date__(UT)__HR:MN": "2016-Jan-01 00:00", "col1": "", "R.A._(ICRF)": "16 45 50.00",
         "DEC__(ICRF)": "-28 54 00.0", "delta": "2.33", "deldot": "-1.7", "S-T-O": "17.1", "col8": ""},
        {"Date__(UT)__HR:MN:SS": "2016-Jan-02 07:26:24", "col1": "", "R.A._(ICRF)": "16 49 55.30",
         "DEC__(ICRF)": "-29 00 13.2", "r": "1.5246", "delta": "2.3314", "S-T-O": "-17.14"},
    ]
    out = pl.parse_horizons_rows(rows)
    assert len(out) == 2
    assert out[0]["ra_deg"] == pytest.approx(16.0 + 45 / 60 + 50 / 3600, abs=1e-9)
    assert out[0]["dec_deg"] == pytest.approx(-(28 + 54 / 60), abs=1e-9)
    assert out[0]["r_au"] is None
    assert out[0]["delta_au"] == pytest.approx(2.33)
    assert out[0]["phase_angle_deg"] == pytest.approx(17.1)
    assert out[0]["mjd"] == pytest.approx(pl.utc_string_to_mjd("2016-Jan-01 00:00"))
    assert out[1]["r_au"] == pytest.approx(1.5246)
    assert out[1]["phase_angle_deg"] == pytest.approx(17.14)  # sign removed
    assert out[1]["mjd"] - out[0]["mjd"] == pytest.approx(1.0 + 7 / 24 + 26 / 1440 + 24 / 86400, abs=1e-6)


def test_mjd_jd_roundtrip_and_formatting():
    assert pl.mjd_to_jd(57389.3125) == pytest.approx(2457389.8125)
    assert pl.jd_to_mjd(2457389.8125) == pytest.approx(57389.3125)
    assert pl.mjd_to_utc_string(57389.3125) == "2016-01-02 07:30"
    assert pl.mjd_to_utc_string(57389.3125, seconds=True) == "2016-01-02 07:30:00"
    assert pl.utc_string_to_mjd("2016-01-02 07:30") == pytest.approx(57389.3125, abs=1e-9)


def test_interpolate_track_handles_ra_wrap():
    track = [
        {"mjd": 100.0, "ra_deg": 359.0, "dec_deg": 10.0},
        {"mjd": 101.0, "ra_deg": 1.0, "dec_deg": 12.0},
    ]
    mid = pl.interpolate_track(track, 100.5)
    assert mid["ra_deg"] == pytest.approx(0.0, abs=1e-9)
    assert mid["dec_deg"] == pytest.approx(11.0)
    assert mid["in_span"] is True
    q = pl.interpolate_track(track, 100.25)
    assert q["ra_deg"] == pytest.approx(359.5, abs=1e-9)
    assert q["dec_deg"] == pytest.approx(10.5)
    assert pl.interpolate_track(track, 99.0)["in_span"] is False


def test_point_in_brick_and_crossings():
    bricks = [
        {"brickname": "b1", "brickid": 1, "ra1": 10.0, "ra2": 10.25, "dec1": 0.0, "dec2": 0.25},
        {"brickname": "b2", "brickid": 2, "ra1": 10.25, "ra2": 10.5, "dec1": 0.0, "dec2": 0.25},
        {"brickname": "bw", "brickid": 3, "ra1": 359.875, "ra2": 0.125, "dec1": 0.0, "dec2": 0.25},
    ]
    assert pl.point_in_brick(10.1, 0.1, bricks[0]) is True
    assert pl.point_in_brick(10.3, 0.1, bricks[0]) is False
    assert pl.point_in_brick(0.05, 0.1, bricks[2]) is True  # RA wrap brick
    assert pl.point_in_brick(359.95, 0.1, bricks[2]) is True
    assert pl.point_in_brick(180.0, 0.1, bricks[2]) is False
    # track moves 0.5 deg/day from RA 9.95 (outside) to 10.45: enters b1 at RA 10.0 (t=100.1)
    # and b2 at RA 10.25 (t=100.6)
    track = [{"mjd": 100.0, "ra_deg": 9.95, "dec_deg": 0.1}, {"mjd": 101.0, "ra_deg": 10.45, "dec_deg": 0.1}]
    crossings = pl.find_brick_crossings(track, bricks, nsub=50, t_start=100.0, t_stop=101.0)
    assert [c["brickname"] for c in crossings] == ["b1", "b2"]
    assert crossings[0]["mjd"] == pytest.approx(100.1, abs=0.03)
    assert crossings[1]["mjd"] == pytest.approx(100.6, abs=0.03)
    assert 10.0 <= crossings[0]["ra_deg"] <= 10.25
    assert 10.25 <= crossings[1]["ra_deg"] <= 10.5
    # restricting the time window removes the second crossing
    only_b1 = pl.find_brick_crossings(track, bricks, nsub=50, t_start=100.0, t_stop=100.4)
    assert [c["brickname"] for c in only_b1] == ["b1"]


def test_select_crossing_subset_is_deterministic_and_spread():
    crossings = [{"brickname": f"b{i}", "mjd": float(i)} for i in range(30)]
    sel = pl.select_crossing_subset(crossings, n=4, quantiles=(0.03, 0.34, 0.66, 0.97))
    assert [c["brickname"] for c in sel] == ["b1", "b10", "b19", "b28"]
    assert sel == pl.select_crossing_subset(crossings, n=4, quantiles=(0.03, 0.34, 0.66, 0.97))
    assert len(pl.select_crossing_subset(crossings[:3], n=4)) == 3
    assert pl.select_crossing_subset([], n=4) == []


def test_brick_mjd_coverage_and_visit_epochs():
    cov = pl.brick_mjd_coverage([{"mjd_min": 100.0, "mjd_max": 500.0, "n": 1234}])
    assert cov == {"n_rows": 1234, "mjd_min": 100.0, "mjd_max": 500.0, "span_days": 400.0}
    assert pl.epoch_in_brick_coverage(300.0, cov) is True
    assert pl.epoch_in_brick_coverage(99.0, cov) is False
    assert pl.epoch_in_brick_coverage(99.5, cov, pad_days=1.0) is True
    pairs = [
        {"brickid": 7, "mjd_min": 100.00001, "mjd_max": 500.00002, "n": 50},
        {"brickid": 7, "mjd_min": 100.0, "mjd_max": 300.0, "n": 5},
        {"brickid": 8, "mjd_min": 999.0, "mjd_max": 1000.0, "n": 1},
    ]
    epochs = pl.visit_epochs_from_pairs(pairs, brickid=7)
    assert epochs == [100.0, 300.0, 500.0]
    near = pl.nearest_epoch(epochs, 302.5)
    assert near["mjd"] == pytest.approx(300.0)
    assert near["abs_dt_days"] == pytest.approx(2.5)
    assert pl.nearest_epoch([], 1.0)["mjd"] is None
    # sub-pixel rounding differences within one exposure collapse to a single visit
    raw = pl.visit_epochs_from_pairs(
        [{"mjd_min": 56930.2211, "mjd_max": 58452.1945}, {"mjd_min": 56930.2224, "mjd_max": 58452.1932},
         {"mjd_min": 57017.1181, "mjd_max": 58452.1945}])
    clustered = pl.cluster_epochs(raw, tol_days=0.05)
    assert len(clustered) == 3  # 56930.22, 57017.12, 58452.19
    assert clustered[0] == pytest.approx(56930.2218, abs=1e-3)
    assert clustered[1] == pytest.approx(57017.1181, abs=1e-3)
    assert clustered[2] == pytest.approx(58452.1945, abs=1e-3)


# --------------------------------------------------------------------------- verdict logic
def test_detection_verdict_cases():
    # asteroid predicted fainter than the depth, nothing nearby -> non-detection expected
    v = pl.detection_verdict(25.5, 24.8, None)
    assert v["verdict"] == "non_detection_expected_too_faint"
    assert v["expected_above_depth"] is False and v["candidate_detection"] is False
    # asteroid predicted much brighter than the depth, nothing within 2 arcsec -> non-detection
    v = pl.detection_verdict(13.8, 25.1, {"sep_arcsec": 6.0, "snr": 7.2, "mag_ab": 25.1})
    assert v["verdict"] == "non_detection_below_expected_brightness"
    assert v["expected_above_depth"] is True and v["candidate_detection"] is False
    assert v["nearest_sep_arcsec"] == pytest.approx(6.0)
    # faint source 0.9 arcsec away when the asteroid should be 13.9 mag -> not the asteroid
    v = pl.detection_verdict(13.9, 25.3, {"sep_arcsec": 0.93, "snr": 6.3, "mag_ab": 25.09})
    assert v["verdict"] == "faint_source_near_prediction_not_expected_object"
    assert v["source_within_search_radius"] is True and v["candidate_detection"] is False
    # source within 2 arcsec of comparable brightness -> candidate only
    v = pl.detection_verdict(21.0, 25.0, {"sep_arcsec": 0.8, "snr": 20.0, "mag_ab": 21.4})
    assert v["verdict"] == "candidate_source_near_prediction"
    assert v["candidate_detection"] is True
    # low-SNR bump is not a detection
    v = pl.detection_verdict(21.0, 25.0, {"sep_arcsec": 0.8, "snr": 3.0, "mag_ab": 21.4})
    assert v["verdict"] == "non_detection_below_expected_brightness"


def test_nearest_source():
    srcs = [{"ra": 10.0, "dec": 0.0, "name": "a"}, {"ra": 10.001, "dec": 0.0, "name": "b"}]
    near = pl.nearest_source(srcs, 10.0008, 0.0)
    assert near["name"] == "b"
    assert near["sep_arcsec"] == pytest.approx(0.72, rel=1e-3)
    assert pl.nearest_source([], 0.0, 0.0) is None


# --------------------------------------------------------------------------- optional cached real data
def test_real_cached_wasp39_cutout_if_present():
    p = CACHE / "legacy_cutout_wasp39_size128.bin"
    if not p.exists():
        pytest.skip("no cached WASP-39 cutout")
    cut = pl.parse_cutout_fits(p.read_bytes())
    assert cut["data"].shape == (4, 128, 128)
    assert cut["bands"] == "griz"
    assert cut["meta"]["VERSION"] == "DR10"
    assert cut["meta"]["SURVEY"] == "LegacySurvey"
    assert cut["meta"]["pixel_scale_arcsec"] == pytest.approx(0.262, rel=1e-3)
    x, y = pl.sky_to_pixel(cut["wcs"], 217.326645091873, -3.444499301214581)
    assert abs(x - 63.5) < 1.0 and abs(y - 63.5) < 1.0
    dep = pl.point_source_depth(cut["data"][1])
    assert 23.0 < dep["depth_point_ab"] < 27.0


def test_real_cached_tractor_host_if_present():
    p = CACHE / "datalab_tractor_wasp39_box_full.bin"
    if not p.exists():
        pytest.skip("no cached Tractor VOTable")
    from astroscout_core.crossmatch import parse_votable
    rows, err = parse_votable(p.read_text(encoding="utf-8"))
    assert err is None
    near = pl.match_catalog_positions(rows, 217.3266477, -3.4444994, radius_arcsec=15.0)
    assert len(near) >= 1
    host = near[0]
    assert host["ls_id"] == 10995442468783549
    assert host["brickname"] == "2174m035"
    assert host["sep_arcsec"] < 0.1
    assert host["ref_cat"] == "GE"
    assert host["ref_id"] == 3643098875168270592
    assert host["fracmasked_r"] > 0.5  # saturated/masked core


def test_real_cached_horizons_track_if_present():
    p = CACHE / "horizons_433_track_2014_2019_10d.bin"
    if not p.exists():
        pytest.skip("no cached Horizons track")
    payload = json.loads(p.read_text(encoding="utf-8"))
    result = payload["result"]
    assert "$$SOE" in result and "$$EOE" in result
    head, rest = result.split("$$SOE", 1)
    body, _ = rest.split("$$EOE", 1)
    header_line = [ln for ln in head.splitlines() if "JDTDB" in ln or "Date__(UT)" in ln][-1].strip()
    headers = [h.strip() for h in header_line.split(",")]
    records = []
    for ln in body.strip().splitlines():
        parts = [p.strip() for p in ln.split(",")]
        records.append({headers[i]: parts[i] for i in range(min(len(headers), len(parts)))})
    track = pl.parse_horizons_rows(records)
    assert len(track) == 220
    assert track[0]["mjd"] == pytest.approx(pl.utc_string_to_mjd("2014-Jan-01 00:00"))
    assert track[-1]["mjd"] == pytest.approx(pl.utc_string_to_mjd("2019-Dec-31 00:00"))
    assert all(0.0 <= t["ra_deg"] < 360.0 for t in track)
    assert max(t["dec_deg"] for t in track) > 60.0  # the 2018 northern excursion
