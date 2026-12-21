"""Unit tests for the time-standard audit pipeline.

The numerical machinery is tested on synthetic data (no network): time-scale
offsets, mission-offset round trips, catalogue epochs, the linear sky-plane
shift formula, synthetic asteroid detections with a known rate (direct
predictions and a wrapped-RA Horizons-style grid), Fink and Horizons parsing,
transit-epoch cycle arithmetic and the residual CSV.  Optional tests re-parse
the cached real Fink/Horizons responses when they are present under
``data/cache/time_audit/``.
"""
from __future__ import annotations

import glob
import importlib.util as _ilu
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

_spec = _ilu.spec_from_file_location("time_audit_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["time_audit_pipeline"] = pl
_spec.loader.exec_module(pl)

from astroscout_core import time_audit as ta  # noqa: E402

CACHE = ROOT / "data" / "cache" / "time_audit"
SYNTH_RATE_DEG_DAY = 0.6
SYNTH_TAI_OFFSET_S = 37.0


# --------------------------------------------------------------------------- time-scale offsets
def test_reference_epoch_offsets():
    """TAI-UTC = 37.0 s, TT-UTC = 69.184 s and TDB-TT within +/-2 ms at the reference epoch."""
    jd = ta.reference_utc_jd()
    off = ta.scale_offsets_seconds(jd)
    assert off["TAI_minus_UTC_s"] == pytest.approx(37.0, abs=1e-3)
    assert off["TT_minus_UTC_s"] == pytest.approx(69.184, abs=1e-3)
    assert off["TDB_minus_UTC_s"] == pytest.approx(69.184, abs=1e-2)
    assert abs(off["TDB_minus_TT_s"]) < 0.002
    # TAI-UTC = TT-UTC - 32.184 s exactly (to astropy's JD rounding noise)
    assert off["TT_minus_UTC_s"] - off["TAI_minus_UTC_s"] == pytest.approx(32.184, abs=1e-4)
    # TCB is offset from TT by ~24.45 s at 2026, so TCB-UTC is ~93.634 s (not ~69.186 s)
    assert off["TCB_minus_UTC_s"] == pytest.approx(93.634, abs=1e-2)
    assert off["TCB_minus_UTC_s"] - off["TT_minus_UTC_s"] == pytest.approx(24.450, abs=1e-2)
    # scalar helper and the TAI->UTC round trip
    assert ta.tai_minus_utc_seconds(jd) == pytest.approx(37.0, abs=1e-3)
    assert (jd - ta.tai_to_utc_jd(jd + 37.0 / 86400.0)) * 86400.0 == pytest.approx(0.0, abs=1e-3)
    assert (ta.utc_to_tdb_jd(jd) - jd) * 86400.0 == pytest.approx(off["TDB_minus_UTC_s"], abs=1e-3)


def test_audit_table_structure_and_pipeline_wrapper():
    audit = pl.time_scale_audit()
    names = [r["name"] for r in audit["rows"]]
    assert names == ["UTC", "TAI", "TT", "TDB", "TCB", "BTJD", "BKJD", "MJD", "J2016.0", "J1991.25"]
    for row in audit["rows"]:
        assert set(row) == {"name", "used_by", "definition", "offset_or_epoch", "notes"}
    off = audit["offsets"]
    assert off["TAI_minus_UTC_s"] == pytest.approx(37.0, abs=1e-3)
    assert off["TT_minus_UTC_s"] == pytest.approx(69.184, abs=1e-3)
    assert abs(off["TDB_minus_TT_s"]) < 0.002
    bars = audit["offset_bars"]
    assert [b["label"] for b in bars] == ["TAI − UTC", "TT − UTC", "TDB − UTC", "TCB − UTC"]
    assert bars[0]["seconds"] == pytest.approx(37.0, abs=1e-3)
    ep = audit["epoch_constants"]
    assert ep["btjd_offset_days"] == 2457000.0
    assert ep["bkjd_offset_days"] == 2454833.0
    assert ep["mjd_offset_days"] == 2400000.5
    assert ep["btjd_minus_bkjd_days"] == 2167.0


def test_tdb_minus_tt_within_two_ms_across_the_year():
    jd0 = ta.reference_utc_jd()
    for dt in (0.0, 45.0, 91.0, 182.0, 273.0, 365.0):
        off = ta.scale_offsets_seconds(jd0 + dt)
        assert abs(off["TDB_minus_TT_s"]) < 0.002
        assert off["TAI_minus_UTC_s"] == pytest.approx(37.0, abs=1e-3)


# --------------------------------------------------------------------------- mission offset round trips
def test_btjd_bkjd_mjd_round_trips():
    bjds = np.array([2458325.5041, 2454954.358572, 2457389.0, 2451545.0])
    btjd = ta.bjd_to_btjd(bjds)
    bkjd = ta.bjd_to_bkjd(bjds)
    mjd = ta.jd_to_mjd(bjds)
    assert np.allclose(btjd, bjds - 2457000.0, atol=1e-9)
    assert np.allclose(bkjd, bjds - 2454833.0, atol=1e-9)
    assert np.allclose(mjd, bjds - 2400000.5, atol=1e-9)
    assert np.allclose(ta.btjd_to_bjd(btjd), bjds, atol=1e-9)
    assert np.allclose(ta.bkjd_to_bjd(bkjd), bjds, atol=1e-9)
    assert np.allclose(ta.mjd_to_jd(mjd), bjds, atol=1e-9)
    # scalar round trips and the mission-offset difference
    assert ta.btjd_to_bjd(ta.bjd_to_btjd(2458325.5041)) == pytest.approx(2458325.5041, abs=1e-9)
    assert ta.bkjd_to_bjd(ta.bjd_to_bkjd(2454954.358572)) == pytest.approx(2454954.358572, abs=1e-9)
    assert ta.mjd_to_jd(ta.jd_to_mjd(2461355.5)) == pytest.approx(2461355.5, abs=1e-9)
    assert ta.BTJD_OFFSET - ta.BKJD_OFFSET == 2167.0
    # the two archive epochs used in the epoch audit
    assert pl.convert_bjd_epoch(2458325.5041, pl.BTJD_OFFSET) == pytest.approx(1325.5041, abs=1e-9)
    assert pl.convert_bjd_epoch(2454954.358572, pl.BKJD_OFFSET) == pytest.approx(121.358572, abs=1e-9)
    # using the Kepler constant for TESS gives an epoch 2167 d later than the correct BTJD value
    assert pl.convert_bjd_epoch(2458325.5041, pl.BKJD_OFFSET) - pl.convert_bjd_epoch(2458325.5041, pl.BTJD_OFFSET) == pytest.approx(2167.0)


# --------------------------------------------------------------------------- catalogue epochs / baseline
def test_catalogue_epochs_and_baseline():
    """J2016.0 = JD 2457389.0 and J1991.25 = JD 2448349.0625 (J2000.0 + Julian years of 365.25 d).

    These are the values returned by ``time_audit.julian_year_to_jd`` (J2000.0 = JD 2451545.0 +
    16 * 365.25 = JD 2457389.0; 2457389.0 - 2448349.0625 = 9039.9375 d = 24.75 * 365.25 d), and
    they agree with the core audit-table note text and with Gaia DR3 documentation
    (J2016.0 = JD 2457389.0 TCB).  The tests pin the computed/standard values.
    """
    assert ta.julian_year_to_jd(2016.0) == pytest.approx(2457389.0, abs=1e-9)
    assert ta.julian_year_to_jd(1991.25) == pytest.approx(2448349.0625, abs=1e-9)
    assert ta.julian_year_to_jd(2016.0) - ta.julian_year_to_jd(1991.25) == pytest.approx(9039.9375, abs=1e-9)
    assert ta.hip_gaia_baseline_years() == pytest.approx(24.75, abs=1e-12)
    assert ta.jd_to_julian_year(2457389.0) == pytest.approx(2016.0, abs=1e-12)
    assert ta.jd_to_julian_year(2448349.0625) == pytest.approx(1991.25, abs=1e-12)
    b = pl.gaia_hipparcos_baseline()
    assert b["gaia_epoch_jd"] == pytest.approx(2457389.0, abs=1e-9)
    assert b["hipparcos_epoch_jd"] == pytest.approx(2448349.0625, abs=1e-9)
    assert b["baseline_years"] == pytest.approx(24.75, abs=1e-12)
    assert b["baseline_days"] == pytest.approx(9039.9375, abs=1e-9)
    assert b["baseline_consistent"] is True
    assert b["gaia_time_scale"] == "TCB"


# --------------------------------------------------------------------------- linear shift formula
def test_shift_arcsec_for_time_offset():
    assert ta.shift_arcsec_for_time_offset(37.0, 90.0) == pytest.approx(0.925, rel=1e-12)
    assert ta.shift_arcsec_for_time_offset(69.184, 90.0) == pytest.approx(1.7296, rel=1e-12)
    assert ta.shift_arcsec_for_time_offset(0.0, 90.0) == 0.0
    assert ta.shift_arcsec_for_time_offset(37.0, 0.0) == 0.0
    assert ta.shift_arcsec_for_time_offset(74.0, 45.0) == pytest.approx(2.0 * ta.shift_arcsec_for_time_offset(37.0, 45.0))
    # 0.3 deg/day = 45 arcsec/h -> 0.4625 arcsec in 37 s
    assert ta.shift_arcsec_for_time_offset(37.0, 45.0) == pytest.approx(0.4625, rel=1e-12)
    illus = pl.gaia_sso_illustration()
    assert illus["offset_seconds"] == pytest.approx(69.184)
    assert illus["shift_arcsec"] == pytest.approx(1.7296, rel=1e-9)
    assert illus["tai_shift_arcsec"] == pytest.approx(0.925, rel=1e-9)
    assert illus["offset_seconds_for_0.05_arcsec"] == pytest.approx(2.0, rel=1e-9)
    assert illus["rate_for_0.05_arcsec_deg_per_day"] == pytest.approx(0.6 * 0.05 / 1.7296, rel=1e-6)
    rows = pl.shift_examples()
    assert len(rows) == 8
    for r in rows:
        assert r["shift_arcsec"] == pytest.approx(ta.shift_arcsec_for_time_offset(r["offset_seconds"], r["rate_arcsec_per_hour"]))


# --------------------------------------------------------------------------- synthetic asteroid residuals
def _synthetic_asteroid(n=8, ra0=100.0, dec0=10.0, rate_deg_day=SYNTH_RATE_DEG_DAY, rate_dec_deg_day=0.0,
                        jd0=2461355.5, span_days=5.0):
    """Noiseless asteroid with a constant sky-plane rate and TAI-stamped Fink-like epochs.

    The observed position is the true position at the true UTC epoch; the Fink
    timestamp is MJD(TAI) = MJD(UTC) + 37 s/86400.  ``predict(jd)`` is an exact
    ephemeris as a function of JD on the same (UTC) clock Horizons uses.
    """
    mjd_utc_true = jd0 - 2400000.5 + np.linspace(0.0, span_days, n)
    jd_utc_true = mjd_utc_true + 2400000.5
    mjd_tai = mjd_utc_true + SYNTH_TAI_OFFSET_S / 86400.0
    jd_tai = mjd_tai + 2400000.5
    dra_dt = rate_deg_day / np.cos(np.radians(dec0))  # deg/day in RA so the on-sky rate is rate_deg_day
    ra_obs = ra0 + dra_dt * (jd_utc_true - jd0)
    dec_obs = dec0 + rate_dec_deg_day * (jd_utc_true - jd0)

    def predict(jd):
        jd = np.asarray(jd, dtype=float)
        return ra0 + dra_dt * (jd - jd0), dec0 + rate_dec_deg_day * (jd - jd0)

    return {"mjd_tai": mjd_tai, "jd_tai": jd_tai, "jd_utc_true": jd_utc_true,
            "ra_obs": ra_obs, "dec_obs": dec_obs, "predict": predict}


def test_synthetic_tai_utc_residual_improvement():
    """Predictions at UTC vs TAI-shifted epochs: corrected residual is smaller and matches expectation."""
    s = _synthetic_asteroid(rate_dec_deg_day=0.0)
    epochs = pl.fink_epoch_table(s["mjd_tai"])
    assert np.allclose(epochs["jd_utc"], s["jd_utc_true"], atol=1e-8)
    assert np.allclose(epochs["tai_minus_utc_s"], 37.0, atol=1e-3)
    # uncorrected: JD(TAI) fed to the ephemeris as if it were UTC (37 s late)
    ra_u, dec_u = s["predict"](s["jd_tai"])
    # corrected: TAI -> UTC first
    ra_c, dec_c = s["predict"](epochs["jd_utc"])
    res_u = pl.compute_angular_residuals(s["ra_obs"], s["dec_obs"], ra_u, dec_u)
    res_c = pl.compute_angular_residuals(s["ra_obs"], s["dec_obs"], ra_c, dec_c)
    shift = pl.compute_angular_residuals(ra_u, dec_u, ra_c, dec_c)
    expected = ta.shift_arcsec_for_time_offset(SYNTH_TAI_OFFSET_S, SYNTH_RATE_DEG_DAY * 3600.0 / 24.0)
    assert expected == pytest.approx(0.925, rel=1e-12)
    assert res_u["summary"]["median_arcsec"] == pytest.approx(expected, rel=2e-3)
    assert res_u["summary"]["rms_arcsec"] == pytest.approx(expected, rel=2e-3)
    assert res_c["summary"]["median_arcsec"] < 1e-3
    assert res_c["summary"]["max_arcsec"] < 1e-3
    assert shift["summary"]["median_arcsec"] == pytest.approx(expected, rel=2e-3)
    comp = pl.compare_uncorrected_corrected(res_u, res_c, shift["summary"]["median_arcsec"])
    assert comp["corrected_is_better"] is True
    assert comp["fraction_detections_improved"] == 1.0
    assert comp["median_improvement_arcsec"] == pytest.approx(expected, rel=2e-3)
    assert comp["median_ratio_corrected_over_uncorrected"] < 1e-3
    assert comp["predicted_rate_deg_per_day"] == pytest.approx(SYNTH_RATE_DEG_DAY, rel=2e-3)
    # the uncorrected residual is west/east along the track depending on the sign of the motion
    assert abs(res_u["summary"]["median_dra_cosdec_arcsec"]) == pytest.approx(expected, rel=2e-3)


def test_synthetic_grid_interpolation_handles_ra_wrap_and_improves_residual():
    """Horizons-style grid interpolation: RA crossing 360 -> 0 deg, linear track, corrected residual tiny."""
    s = _synthetic_asteroid(n=6, ra0=359.8, dec0=5.0, rate_deg_day=SYNTH_RATE_DEG_DAY, span_days=5.0)
    grid_jd = np.arange(s["jd_tai"].min() - 0.25, s["jd_tai"].max() + 0.25 + 1e-9, 0.02)
    ra_grid, dec_grid = s["predict"](grid_jd)
    ra_grid_wrapped = ra_grid % 360.0
    assert ra_grid_wrapped.min() < 1.0 and ra_grid_wrapped.max() > 359.0  # the grid really wraps
    grid = {"jd": grid_jd, "ra_deg": ra_grid_wrapped, "dec_deg": dec_grid}
    epochs = pl.fink_epoch_table(s["mjd_tai"])
    pred_u = pl.interpolate_horizons_grid(grid, s["jd_tai"])
    pred_c = pl.interpolate_horizons_grid(grid, epochs["jd_utc"])
    assert pred_u["inside"].all() and pred_c["inside"].all()
    res_u = pl.compute_angular_residuals(s["ra_obs"], s["dec_obs"], pred_u["ra_deg"], pred_u["dec_deg"])
    res_c = pl.compute_angular_residuals(s["ra_obs"], s["dec_obs"], pred_c["ra_deg"], pred_c["dec_deg"])
    expected = ta.shift_arcsec_for_time_offset(SYNTH_TAI_OFFSET_S, SYNTH_RATE_DEG_DAY * 3600.0 / 24.0)
    assert res_c["summary"]["median_arcsec"] < 1e-3  # linear interpolation of a linear track is exact
    assert res_u["summary"]["median_arcsec"] == pytest.approx(expected, rel=2e-3)
    assert res_c["summary"]["median_arcsec"] < res_u["summary"]["median_arcsec"] / 100.0
    # an epoch outside the grid span is flagged, not extrapolated
    oob = pl.interpolate_horizons_grid(grid, [grid_jd[0] - 1.0, s["jd_tai"][0]])
    assert oob["inside"].tolist() == [False, True]
    assert np.isnan(oob["ra_deg"][0]) and np.isfinite(oob["ra_deg"][1])


def test_residuals_to_csv_columns_and_format():
    rows = [{"designation": "TEST 1", "dia_source_id": "123456789012345678", "band": "r",
             "mjd_tai": 61355.1, "jd_tai_naive": 2461355.6, "jd_utc": 2461355.599571759,
             "ra_deg": 10.5, "dec_deg": -5.25, "flux_njy": 1500.0, "flux_err_njy": 30.0,
             "sep_arcsec_uncorrected": 0.5, "sep_arcsec_corrected": 0.1, "ignored_extra": 1}]
    text = pl.residuals_to_csv(rows)
    lines = text.strip().splitlines()
    assert lines[0] == ",".join(pl.RESIDUAL_CSV_COLUMNS)
    assert len(lines) == 2
    assert "0.5000000000" in lines[1] and "0.1000000000" in lines[1]
    assert "123456789012345678" in lines[1]  # 64-bit diaSourceId preserved as text


# --------------------------------------------------------------------------- Fink parsing
def _fink_record(mjd_tai, ra, dec, band="r", flux=1000.0, flux_err=20.0, sid=123456789012345678):
    return {"r:midpointMjdTai": mjd_tai, "r:ra": ra, "r:dec": dec, "r:band": band,
            "r:psfFlux": flux, "r:psfFluxErr": flux_err, "r:diaSourceId": sid, "r:designation": "TEST 1",
            "r:apFlux": flux * 1.1, "r:apFluxErr": flux_err, "f:sso_name": "TEST 1",
            "r:ephRa": ra + 1e-5, "r:ephDec": dec + 1e-5, "r:ephOffset": 0.05}


def test_fink_parse_synthetic_records():
    recs = [
        _fink_record(61355.20, 10.5, -5.25, band="z", flux=2000.0, flux_err=50.0, sid=111),
        _fink_record(61355.10, 10.6, -5.20, band="i", flux=1500.0, flux_err=30.0, sid=222),
        {"r:midpointMjdTai": None, "r:ra": 10.0, "r:dec": 0.0, "r:band": "r"},          # dropped: no time
        _fink_record(float("nan"), 10.0, 0.0, band="r", sid=333),                        # dropped: NaN time
        _fink_record(61355.30, float("nan"), -5.1, band="r", flux=-5.0, flux_err=0.0, sid=444),  # kept, invalid astrometry/photometry
    ]
    lc = pl.parse_fink_sso_detections(recs)
    s = lc["summary"]
    assert lc["prefix"] == "r:"
    assert s["n_rows"] == 3 and s["n_skipped_no_time"] == 2 and s["n_input"] == 5
    assert s["n_valid_astrometry"] == 2 and s["n_valid_photometry"] == 2
    assert s["flux_kind"] == "psf" and s["flux_column"] == "r:psfFlux"
    assert s["designation"] == "TEST 1" and s["fink_sso_name"] == "TEST 1"
    assert s["bands"] == {"i": 1, "r": 1, "z": 1}
    assert s["prefixes"] == ["f", "r"]
    # sorted ascending in time, finite-time rows only
    assert np.all(np.diff(lc["mjd_tai"]) >= 0)
    assert lc["mjd_tai"].tolist() == pytest.approx([61355.10, 61355.20, 61355.30])
    assert lc["band"].tolist() == ["i", "z", "r"]
    # 64-bit diaSourceId values are preserved as strings
    assert lc["dia_source_id"] == ["222", "111", "444"]
    assert lc["astrom_valid"].tolist() == [True, True, False]
    assert lc["phot_valid"].tolist() == [True, True, False]
    # MJD(TAI) -> JD(TAI) naive and JD(UTC) via astropy (37 s earlier)
    assert np.allclose(lc["jd_tai"], lc["mjd_tai"] + 2400000.5, atol=1e-9)
    assert np.allclose((lc["jd_tai"] - lc["jd_utc"]) * 86400.0, 37.0, atol=1e-3)
    assert np.allclose(lc["tai_minus_utc_s"], 37.0, atol=1e-3)
    assert np.allclose((lc["jd_tdb"] - lc["jd_utc"]) * 86400.0, 69.184, atol=1e-2)
    # photometry: psfFlux preferred over apFlux; AB magnitude conversion
    assert lc["flux"][0] == pytest.approx(1500.0)
    assert lc["mag"][0] == pytest.approx(pl.flux_to_ab_mag(1500.0), abs=1e-9)
    assert lc["mag"][0] == pytest.approx(-2.5 * np.log10(1500.0) + 31.4, abs=1e-9)
    assert np.isnan(lc["mag"][2]) and not lc["phot_valid"][2]  # negative flux -> NaN magnitude, invalid photometry
    assert lc["flux"][2] == pytest.approx(-5.0)
    # Fink's own ephemeris columns are parsed
    assert lc["has_ephemeris_columns"] is True
    assert lc["eph_offset"].tolist() == pytest.approx([0.05, 0.05, 0.05])
    # non-list payload is rejected
    with pytest.raises(ValueError):
        pl.parse_fink_sso_detections({"error": "not a list"})


def test_fink_parse_detects_alternate_prefix_and_apflux_fallback():
    recs = [
        {"g:midpointMjdTai": 61355.2, "g:ra": 10.5, "g:dec": -5.25, "g:band": "g",
         "g:apFlux": 900.0, "g:apFluxErr": 30.0, "g:diaSourceId": 1, "g:designation": "TEST 2"},
        {"g:midpointMjdTai": 61355.1, "g:ra": 10.6, "g:dec": -5.20, "g:band": "g",
         "g:apFlux": 800.0, "g:apFluxErr": 25.0, "g:diaSourceId": 2, "g:designation": "TEST 2"},
    ]
    lc = pl.parse_fink_sso_detections(recs)
    assert lc["prefix"] == "g:"
    assert lc["flux_kind"] == "ap" and lc["summary"]["flux_column"] == "g:apFlux"
    assert lc["summary"]["n_rows"] == 2 and lc["summary"]["n_valid_photometry"] == 2
    assert lc["has_ephemeris_columns"] is False
    assert lc["mjd_tai"].tolist() == pytest.approx([61355.1, 61355.2])


def test_fink_ephemeris_comparison_synthetic():
    recs = [_fink_record(61355.1 + 0.1 * i, 10.0 + 0.001 * i, -5.0, band="r") for i in range(4)]
    lc = pl.parse_fink_sso_detections(recs)
    # Horizons predictions equal to Fink's ephemeris + 0.1 arcsec offset in RA*cos(dec)
    off_deg = 0.1 / 3600.0 / np.cos(np.radians(lc["dec"]))
    hp_c = {"ra_deg": lc["eph_ra"] + off_deg, "dec_deg": lc["eph_dec"]}
    hp_u = {"ra_deg": lc["eph_ra"] + 10 * off_deg, "dec_deg": lc["eph_dec"]}
    cmp_ = pl.fink_ephemeris_comparison(lc, hp_c, hp_u)
    assert cmp_["available"] is True
    assert cmp_["fink_ephemeris_vs_horizons_corrected"]["median_arcsec"] == pytest.approx(0.1, rel=1e-3)
    assert cmp_["fink_ephemeris_vs_horizons_uncorrected"]["median_arcsec"] == pytest.approx(1.0, rel=1e-3)
    assert cmp_["fink_eph_offset_reported_median_arcsec"] == pytest.approx(0.05)
    assert pl.fink_ephemeris_comparison({"has_ephemeris_columns": False}, hp_c, hp_u) == {"available": False}


# --------------------------------------------------------------------------- Horizons parsing
_FAKE_HORIZONS = {
    "result": (
        "*******************************************************************************\n"
        " Date__(UT)__HR:MN:SC.fff, , , R.A._(ICRF), DEC__(ICRF),             delta,     deldot,\n"
        "*******************************************************************************\n"
        "$$SOE\n"
        " 2026-Nov-11 04:07:07.536, , , 02 28 42.987870, -05 39 14.88865,  1.82012100614546,  8.0439612,\n"
        " 2026-Nov-12 04:04:46.272, , , 02 27 58.967104, -05 40 27.30563,  1.82487099854347,  8.4887904,\n"
        "$$EOE\n"
        "*******************************************************************************\n"
    )
}


def test_horizons_result_parsing_synthetic():
    recs = pl.horizons_result_to_records(_FAKE_HORIZONS)
    assert len(recs) == 2
    hp = pl.parse_horizons_records(recs)
    assert hp["n"] == 2 and hp["jd_scale"] == "UTC"
    assert hp["ra_key"] == "R.A._(ICRF)" and hp["dec_key"] == "DEC__(ICRF)"
    # HMS -> degrees (x15) and DMS -> degrees
    ra_expected = (2.0 + 28.0 / 60.0 + 42.987870 / 3600.0) * 15.0
    dec_expected = -(5.0 + 39.0 / 60.0 + 14.88865 / 3600.0)
    assert hp["ra_deg"][0] == pytest.approx(ra_expected, abs=1e-9)
    assert hp["dec_deg"][0] == pytest.approx(dec_expected, abs=1e-9)
    assert hp["ra_deg"][1] == pytest.approx((2 + 27 / 60 + 58.967104 / 3600) * 15.0, abs=1e-9)
    assert hp["delta_au"][0] == pytest.approx(1.82012100614546, abs=1e-12)
    assert hp["deltadot_km_s"][0] == pytest.approx(8.0439612, abs=1e-9)
    # JD(UTC) of the echoed Horizons date agrees with astropy's UTC JD
    from astropy.time import Time
    assert hp["jd"][0] == pytest.approx(Time("2026-11-11T04:07:07.536", scale="utc").jd, abs=1e-8)
    assert hp["jd"][1] == pytest.approx(Time("2026-11-12T04:04:46.272", scale="utc").jd, abs=1e-8)
    assert hp["jd"][1] - hp["jd"][0] == pytest.approx(0.9983649999, abs=1e-6)  # 1 day minus 2m21.264s
    assert hp["jd_utc"][0] == hp["jd"][0] and np.isnan(hp["jd_tdb"][0])
    with pytest.raises(ValueError):
        pl.horizons_result_to_records({"result": "no ephemeris here"})


def test_format_tlist():
    assert pl.format_tlist([2461355.5, 2461356.5]) == "'2461355.50000000 2461356.50000000'"
    assert pl.format_tlist([2461355.123456789], decimals=8) == "'2461355.12345679'"


# --------------------------------------------------------------------------- transit epoch arithmetic
def test_transit_epoch_audit_pi_men_c():
    a = pl.transit_epoch_audit(
        planet="pi Men c", mission="TESS", archive_pl_tranmid_bjd=2458325.5041, archive_pl_orbper_d=6.267823,
        offset_days=pl.BTJD_OFFSET, wrong_offset_days=pl.BKJD_OFFSET, measured_epoch=3719.8117451949215,
        run_cycle=384, run_predicted_epoch=3732.34813200002, run_reported_diff_hours=0.005845667680027589,
        run_measured_period_d=6.26831518729262)
    assert a["converted_epoch"] == pytest.approx(1325.5041, abs=1e-9)
    assert a["nearest_cycle"] == 382
    assert a["predicted_epoch_nearest_cycle"] == pytest.approx(3719.812486, abs=1e-9)
    assert a["measured_minus_predicted_days"] == pytest.approx(-0.000740805, abs=1e-6)
    assert a["measured_minus_predicted_seconds"] == pytest.approx(-64.006, abs=0.01)
    assert a["measured_minus_predicted_hours"] == pytest.approx(-0.017779, abs=1e-5)
    # wrong mission offset: wrong converted epoch is +2167 d later, giving +1.666 d = +39.98 h phase error
    assert a["wrong_minus_correct_epoch_days"] == pytest.approx(2167.0)
    assert a["wrong_converted_epoch"] == pytest.approx(3492.5041, abs=1e-9)
    assert a["wrong_offset_phase_error_days"] == pytest.approx(1.666017, abs=1e-5)
    assert a["wrong_offset_phase_error_hours"] == pytest.approx(39.984, abs=0.01)
    # raw BJD compared directly with BTJD
    assert a["raw_bjd_minus_measured_epoch_days"] == pytest.approx(2454605.692355, abs=1e-4)
    # reconciliation of the reference TESS run's stored t0_diff_hours
    assert a["run_cycle"] == 384
    assert a["run_predicted_epoch_equals_archive_ephemeris"] is True
    assert a["measured_minus_run_predicted_phase_archive_period_seconds"] == pytest.approx(-64.006, abs=0.01)
    assert a["phase_with_measured_period_hours"] == pytest.approx(0.00584566768, abs=1e-9)
    assert a["run_reported_diff_reproduced"] is True
    assert a["run_cycle"] - a["nearest_cycle"] == 2


def test_transit_epoch_audit_hat_p_7_b():
    a = pl.transit_epoch_audit(
        planet="HAT-P-7 b", mission="Kepler", archive_pl_tranmid_bjd=2454954.358572, archive_pl_orbper_d=2.20474,
        offset_days=pl.BKJD_OFFSET, wrong_offset_days=pl.BTJD_OFFSET, measured_epoch=174.2741571750841,
        run_cycle=44, run_predicted_epoch=218.36713200017198, run_reported_diff_hours=-0.021546160415670812,
        run_measured_period_d=2.2046038534201946, koi_epoch=121.3585417, koi_period_d=2.204735417)
    assert a["converted_epoch"] == pytest.approx(121.358572, abs=1e-9)
    assert a["run_predicted_epoch"] == pytest.approx(218.367132, abs=1e-9)  # 44 cycles
    assert a["run_predicted_epoch_equals_archive_ephemeris"] is True
    assert a["nearest_cycle"] == 24
    assert a["predicted_epoch_nearest_cycle"] == pytest.approx(174.272332, abs=1e-9)
    assert a["measured_minus_predicted_days"] == pytest.approx(0.001825175, abs=1e-8)
    assert a["measured_minus_predicted_seconds"] == pytest.approx(157.695, abs=0.01)
    assert a["measured_minus_predicted_hours"] == pytest.approx(0.043804, abs=1e-5)
    # wrong mission offset: wrong converted epoch is -2167 d earlier, giving -0.2576 d = -6.18 h phase error
    assert a["wrong_minus_correct_epoch_days"] == pytest.approx(-2167.0)
    assert a["wrong_converted_epoch"] == pytest.approx(-2045.641428, abs=1e-6)
    assert a["wrong_offset_phase_error_days"] == pytest.approx(-0.2575948, abs=1e-6)
    assert a["wrong_offset_phase_error_hours"] == pytest.approx(-6.1823, abs=0.01)
    assert a["raw_bjd_minus_measured_epoch_days"] == pytest.approx(2454780.084415, abs=1e-4)
    # KOI ephemeris
    assert a["koi_nearest_cycle"] == 24
    assert a["koi_predicted_epoch"] == pytest.approx(174.272191708, abs=1e-9)
    assert a["measured_minus_koi_predicted_seconds"] == pytest.approx(169.816, abs=0.01)
    # reconciliation of the reference Kepler run's stored t0_diff_hours
    assert a["phase_with_measured_period_hours"] == pytest.approx(-0.0215461604, abs=1e-9)
    assert a["run_reported_diff_reproduced"] is True
    assert a["run_cycle"] - a["nearest_cycle"] == 20


def test_cycle_arithmetic_and_phase_residual_helpers():
    c = pl.cycle_arithmetic(1325.5041, 6.267823, 3719.8117451949215)
    assert c["cycle"] == 382
    assert c["predicted_epoch"] == pytest.approx(3719.812486, abs=1e-9)
    assert c["measured_minus_predicted_days"] == pytest.approx(-0.000740805, abs=1e-6)
    assert c["measured_minus_predicted_hours"] == pytest.approx(-0.0177793, abs=1e-6)
    assert c["measured_minus_predicted_seconds"] == pytest.approx(-64.0056, abs=1e-3)
    # phase wrapping is periodic and uses the supplied period
    assert pl.phase_residual_days(174.274157, 218.367132, 2.20474) == pytest.approx(0.001825, abs=1e-9)
    assert pl.phase_residual_days(174.274157, 218.367132, 2.2046038534201946) == pytest.approx(-0.000897932, abs=1e-8)
    assert pl.phase_residual_days(10.0, 10.0 + 7 * 3.3, 3.3) == pytest.approx(0.0, abs=1e-9)
    # nearest cycle for a target exactly one period later
    c2 = pl.cycle_arithmetic(100.0, 2.5, 110.1)
    assert c2["cycle"] == 4 and c2["predicted_epoch"] == pytest.approx(110.0)


def test_parse_sbdb_summary_synthetic():
    payload = {
        "object": {"fullname": "582227 (2015 QM18)", "des": "582227", "orbit_class": {"name": "Main-belt Asteroid"}},
        "orbit": {"orbit_id": "23", "n_obs_used": "198", "rms": "0.58", "data_arc": "6733",
                  "first_obs": "2005-12-27", "last_obs": "2024-06-03", "moid": "0.12"},
    }
    s = pl.parse_sbdb_summary(payload)
    assert s["fullname"] == "582227 (2015 QM18)" and s["orbit_class"] == "Main-belt Asteroid"
    assert s["orbit_id"] == "23" and s["n_obs_used"] == 198
    assert s["rms_arcsec"] == pytest.approx(0.58) and s["data_arc_days"] == pytest.approx(6733.0)
    assert s["last_obs"] == "2024-06-03"
    with pytest.raises(ValueError):
        pl.parse_sbdb_summary({"orbit": {}})


# --------------------------------------------------------------------------- plotting smoke tests
def test_plotting_helpers_smoke(tmp_path):
    audit = pl.time_scale_audit()
    p1 = tmp_path / "time_offsets.png"
    pl.make_time_offsets_plot(p1, audit)
    assert p1.exists() and p1.stat().st_size > 20_000

    s = _synthetic_asteroid(n=6, ra0=359.8, dec0=5.0)
    epochs = pl.fink_epoch_table(s["mjd_tai"])
    ra_u, dec_u = s["predict"](s["jd_tai"])
    ra_c, dec_c = s["predict"](epochs["jd_utc"])
    res_u = pl.compute_angular_residuals(s["ra_obs"], s["dec_obs"], ra_u, dec_u)
    res_c = pl.compute_angular_residuals(s["ra_obs"], s["dec_obs"], ra_c, dec_c)
    comp = pl.compare_uncorrected_corrected(res_u, res_c)
    obj = {"name": "SYNTH", "mjd_tai": s["mjd_tai"], "sep_uncorrected": res_u["sep_arcsec"],
           "sep_corrected": res_c["sep_arcsec"], "residuals_uncorrected": res_u,
           "residuals_corrected": res_c, "comparison": comp}
    p2 = tmp_path / "residuals.png"
    pl.make_rubin_residuals_plot(p2, [obj])
    assert p2.exists() and p2.stat().st_size > 20_000
    with pytest.raises(ValueError):
        pl.make_rubin_residuals_plot(tmp_path / "empty.png", [])


# --------------------------------------------------------------------------- optional cached real data
def test_cached_real_fink_payload_if_present():
    hits = sorted(glob.glob(str(CACHE / "fink_sso_*.bin")))
    if not hits:
        pytest.skip("no cached Fink SSO response available")
    payload = json.loads(Path(hits[0]).read_bytes().decode("utf-8"))
    lc = pl.parse_fink_sso_detections(payload)
    assert lc["prefix"] == "r:"
    assert lc["summary"]["n_valid_astrometry"] >= 5
    assert np.allclose(lc["tai_minus_utc_s"], 37.0, atol=1e-3)
    assert np.all(np.diff(lc["mjd_tai"]) >= 0)


def test_cached_real_horizons_payload_if_present():
    hits = sorted(glob.glob(str(CACHE / "horizons_*_utc_b0.bin")))
    if not hits:
        pytest.skip("no cached Horizons response available")
    payload = json.loads(Path(hits[0]).read_bytes().decode("utf-8"))
    hp = pl.parse_horizons_records(pl.horizons_result_to_records(payload))
    assert hp["n"] >= 5 and hp["jd_scale"] == "UTC"
    assert np.isfinite(hp["ra_deg"]).all() and np.isfinite(hp["dec_deg"]).all()
    assert (hp["ra_deg"] >= 0).all() and (hp["ra_deg"] < 360).all()


def test_cached_real_residual_improvement_if_present():
    """Regression test on cached real 2003 BU55 data: the 37 s TAI->UTC correction reduces the median residual."""
    def _load(pattern):
        files = sorted(glob.glob(str(CACHE / pattern)))
        if not files:
            return None
        return [json.loads(Path(f).read_bytes().decode("utf-8")) for f in files]

    fink = _load("fink_sso_2003_BU55.bin")
    utc = _load("horizons_2003_BU55_utc_b*.bin")
    naive = _load("horizons_2003_BU55_naive_b*.bin")
    if not fink or not utc or not naive or len(utc) != len(naive):
        pytest.skip("cached 2003 BU55 Fink/Horizons responses not available")
    lc = pl.parse_fink_sso_detections(fink[0])
    hp_u = pl.parse_horizons_records([r for payload in utc for r in pl.horizons_result_to_records(payload)])
    hp_n = pl.parse_horizons_records([r for payload in naive for r in pl.horizons_result_to_records(payload)])
    assert hp_u["n"] == hp_n["n"] == lc["summary"]["n_rows"]
    res_u = pl.compute_angular_residuals(lc["ra"], lc["dec"], hp_n["ra_deg"], hp_n["dec_deg"])
    res_c = pl.compute_angular_residuals(lc["ra"], lc["dec"], hp_u["ra_deg"], hp_u["dec_deg"])
    assert res_c["summary"]["median_arcsec"] < res_u["summary"]["median_arcsec"]
    assert res_c["summary"]["median_arcsec"] < 0.1
    assert res_u["summary"]["median_arcsec"] == pytest.approx(0.14, abs=0.03)
