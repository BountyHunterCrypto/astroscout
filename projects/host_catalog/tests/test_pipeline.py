"""Unit tests for the host-catalog pipeline.

Synthetic catalogues verify the pure numerical machinery (sample selection,
nearest-match selection, separation math, blend fraction & dilution factor,
row assembly, CSV/JSON export) and the NegativeStore semantics without network
access; optional tests use cached real archive responses when present.
"""
from __future__ import annotations

import csv
import importlib.util as _ilu
import io
import json
import math
import sys
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

_spec = _ilu.spec_from_file_location("host_catalog_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["host_catalog_pipeline"] = pl
_spec.loader.exec_module(pl)

from astroscout_core.negatives import NegativeStore  # noqa: E402


# --------------------------------------------------------------------------- fixtures
def _nea_row(hostname, pl_name, ra, dec, vmag, depth, method="Transit", orbper=5.0):
    return {
        "hostname": hostname, "pl_name": pl_name, "ra": ra, "dec": dec, "pl_orbper": orbper,
        "pl_trandep": depth, "pl_trandur": 3.0, "pl_rade": 10.0, "st_rad": 1.0, "st_teff": 5800.0,
        "sy_vmag": vmag, "discoverymethod": method, "disc_facility": "Transiting Exoplanet Survey Satellite (TESS)",
    }


def _nea_rows():
    return [
        _nea_row("HD 1", "HD 1 b", 10.0, 20.0, 6.0, 0.02),
        _nea_row("HD 1", "HD 1 c", 10.0, 20.0, 6.0, 0.05),          # deeper transit -> representative for HD 1
        _nea_row("RV Host", "RV Host b", 11.0, 21.0, 5.5, 0.03, method="Radial Velocity"),  # excluded (not Transit)
        _nea_row("HD 2", "HD 2 b", 12.0, -5.0, 6.0, 0.01),
        _nea_row("HD 2", "HD 2 a", 12.0, -5.0, 6.0, 0.01),          # tie on depth -> pl_name ascending picks "HD 2 a"
        _nea_row("TOI-3", "TOI-3 b", 13.0, 30.0, 5.8, 0.04),
        _nea_row("HD 4", "HD 4 b", 14.0, 40.0, 7.5, 0.02),
        {"hostname": "NoDepth", "pl_name": "NoDepth b", "ra": 15.0, "dec": 0.0, "pl_orbper": 1.0, "pl_trandep": None,
         "pl_trandur": 1.0, "pl_rade": 1.0, "st_rad": 1.0, "st_teff": 5000.0, "sy_vmag": 5.0, "discoverymethod": "Transit",
         "disc_facility": "x"},
    ]


# --------------------------------------------------------------------------- sample selection
def test_select_host_sample_dedups_filters_and_orders():
    sample = pl.select_host_sample(_nea_rows(), limit=10)
    assert [h["hostname"] for h in sample] == ["TOI-3", "HD 1", "HD 2", "HD 4"]
    assert len({h["hostname"] for h in sample}) == len(sample)
    # RV discovery is excluded even though it is the brightest row
    assert "RV Host" not in [h["hostname"] for h in sample]
    # row without a transit depth is excluded
    assert "NoDepth" not in [h["hostname"] for h in sample]


def test_select_host_sample_representative_planet_rules():
    sample = pl.select_host_sample(_nea_rows(), limit=10)
    by_host = {h["hostname"]: h for h in sample}
    # HD 1: deeper transit (c) is representative; both planets listed
    assert by_host["HD 1"]["pl_name"] == "HD 1 c"
    assert by_host["HD 1"]["host_planets"] == ["HD 1 b", "HD 1 c"]
    # HD 2: equal depth -> pl_name ascending picks "HD 2 a"
    assert by_host["HD 2"]["pl_name"] == "HD 2 a"
    # ties in V magnitude broken by hostname ascending: HD 1 before HD 2
    assert [h["hostname"] for h in sample].index("HD 1") < [h["hostname"] for h in sample].index("HD 2")


def test_select_host_sample_limit_and_determinism():
    a = pl.select_host_sample(_nea_rows(), limit=2)
    b = pl.select_host_sample(list(reversed(_nea_rows())), limit=2)
    assert [h["hostname"] for h in a] == ["TOI-3", "HD 1"] == [h["hostname"] for h in b]
    assert pl.select_host_sample(_nea_rows(), limit=0) == []
    assert pl.select_host_sample([], limit=5) == []
    # no discovery-method filter keeps the bright RV host
    unfiltered = pl.select_host_sample(_nea_rows(), limit=10, discovery_method=None)
    assert unfiltered[0]["hostname"] == "RV Host"


# --------------------------------------------------------------------------- separation / nearest match
def test_sep_arcsec_known_values_and_invalid():
    assert pl.sep_arcsec(10.0, 20.0, 10.0, 20.0) == pytest.approx(0.0, abs=1e-9)
    # 1 arcsec in Dec
    assert pl.sep_arcsec(10.0, 20.0, 10.0, 20.0 + 1.0 / 3600.0) == pytest.approx(1.0, rel=1e-5)
    # 1 arcsec in RA at the equator
    assert pl.sep_arcsec(0.0, 0.0, 1.0 / 3600.0, 0.0) == pytest.approx(1.0, rel=1e-5)
    # cos(dec) factor: at dec=60 deg, 1 arcsec of RA is 0.5 arcsec on the sky
    assert pl.sep_arcsec(10.0, 60.0, 10.0 + 1.0 / 3600.0, 60.0) == pytest.approx(0.5, rel=1e-4)
    assert pl.sep_arcsec(None, 0.0, 0.0, 0.0) is None
    assert pl.sep_arcsec(0.0, float("nan"), 0.0, 0.0) is None


def test_nearest_match_picks_closest_within_radius():
    rows = [
        {"id": "far", "ra": 10.0 + 2.0 / 3600.0, "dec": 20.0},     # 2 arcsec
        {"id": "near", "ra": 10.0 + 0.4 / 3600.0, "dec": 20.0},    # 0.4 arcsec
        {"id": "mid", "ra": 10.0, "dec": 20.0 + 1.0 / 3600.0},     # 1 arcsec
        {"id": "bad", "ra": None, "dec": 20.0},
        {"id": "outside", "ra": 10.0, "dec": 20.0 + 5.0 / 3600.0},  # 5 arcsec
    ]
    best = pl.nearest_match(rows, 10.0, 20.0, id_field="id", radius_arcsec=3.0)
    assert best is not None and best["row"]["id"] == "near"
    # 0.4 arcsec of RA at Dec = 20 deg is 0.4 * cos(20 deg) = 0.376 arcsec on the sky
    assert best["separation_arcsec"] == pytest.approx(0.4 * math.cos(math.radians(20.0)), rel=1e-3)
    ranked = pl.rank_by_separation(rows, 10.0, 20.0, id_field="id", radius_arcsec=3.0)
    assert [c["row"]["id"] for c in ranked] == ["near", "mid", "far"]
    # tighter radius excludes the 2 arcsec source
    assert [c["row"]["id"] for c in pl.rank_by_separation(rows, 10.0, 20.0, id_field="id", radius_arcsec=1.5)] == ["near", "mid"]
    assert pl.nearest_match(rows, 10.0, 20.0, id_field="id", radius_arcsec=0.1) is None
    assert pl.nearest_match([], 10.0, 20.0) is None


def test_nearest_match_tie_break_is_deterministic():
    rows = [{"id": "b", "ra": 0.0, "dec": 0.0}, {"id": "a", "ra": 0.0, "dec": 0.0}]
    ranked = pl.rank_by_separation(rows, 0.0, 0.0, id_field="id")
    assert [c["row"]["id"] for c in ranked] == ["a", "b"]
    assert pl.nearest_match(list(reversed(rows)), 0.0, 0.0, id_field="id")["row"]["id"] == "a"


# --------------------------------------------------------------------------- blend fraction & dilution
def test_blend_fraction_and_dilution_math():
    # host flux 90, neighbours 5 + 5 -> total 100, blend fraction 0.10
    bf = pl.blend_fraction([5.0, 5.0], 90.0)
    assert bf == pytest.approx(0.10)
    dil = pl.dilution_factor(bf)
    assert dil == pytest.approx(1.0 / 0.9)
    corr = pl.dilution_correction_ppm(1000.0, bf)
    assert corr["dilution_factor_r"] == pytest.approx(1.0 / 0.9)
    assert corr["dilution_correction_ppm"] == pytest.approx(1000.0 * (1.0 / 0.9 - 1.0))   # 111.11 ppm
    assert corr["corrected_depth_ppm"] == pytest.approx(1000.0 / 0.9)                      # 1111.11 ppm
    # identity: correction = corrected - archive
    assert corr["corrected_depth_ppm"] - 1000.0 == pytest.approx(corr["dilution_correction_ppm"])
    # no neighbours -> zero blend fraction, dilution factor 1, zero correction
    assert pl.blend_fraction([], 50.0) == 0.0
    assert pl.dilution_factor(0.0) == 1.0
    assert pl.dilution_correction_ppm(500.0, 0.0) == {"dilution_factor_r": 1.0, "dilution_correction_ppm": 0.0,
                                                      "corrected_depth_ppm": 500.0}


def test_blend_fraction_handles_negative_zero_and_undefined_fluxes():
    # negative neighbour flux is clipped to zero and cannot lower the blend fraction
    assert pl.blend_fraction([-3.0, 10.0], 90.0) == pytest.approx(0.10)
    # non-positive counterpart flux -> undefined
    assert pl.blend_fraction([10.0], 0.0) is None
    assert pl.blend_fraction([10.0], -5.0) is None
    assert pl.blend_fraction([10.0], None) is None
    assert pl.dilution_factor(None) is None
    assert pl.dilution_factor(1.0) is None
    assert pl.dilution_factor(1.2) is None
    assert pl.dilution_correction_ppm(800.0, None)["dilution_correction_ppm"] is None


def test_blend_analysis_with_synthetic_tractor_rows():
    ra, dec = 100.0, 20.0
    rows = [
        # host (nearest), saturated: fracmasked_r ~ 1, psfdepth_r = 0
        {"ls_id": 1, "ra": ra + 0.1 / 3600.0, "dec": dec, "type": "PSF", "mag_r": 8.0, "flux_r": 90.0,
         "fracmasked_r": 0.99, "rchisq_r": 20.0, "psfdepth_r": 0.0},
        # neighbour at 5 arcsec, flux 5
        {"ls_id": 2, "ra": ra + 5.0 / 3600.0, "dec": dec, "type": "PSF", "mag_r": 16.0, "flux_r": 5.0,
         "fracmasked_r": 0.01, "rchisq_r": 100.0, "psfdepth_r": 500.0},
        # neighbour at 10 arcsec, flux 5
        {"ls_id": 3, "ra": ra, "dec": dec + 10.0 / 3600.0, "type": "PSF", "mag_r": 16.0, "flux_r": 5.0,
         "fracmasked_r": 0.0, "rchisq_r": 100.0, "psfdepth_r": 500.0},
        # negative-flux faint source at 12 arcsec: clipped to zero
        {"ls_id": 4, "ra": ra, "dec": dec - 12.0 / 3600.0, "type": "PSF", "mag_r": None, "flux_r": -0.4,
         "fracmasked_r": 0.0, "rchisq_r": 1.0, "psfdepth_r": 500.0},
        # source outside the 15 arcsec radius: must be ignored
        {"ls_id": 5, "ra": ra + 30.0 / 3600.0, "dec": dec, "type": "PSF", "mag_r": 12.0, "flux_r": 500.0,
         "fracmasked_r": 0.0, "rchisq_r": 10.0, "psfdepth_r": 500.0},
    ]
    out = pl.blend_analysis(rows, ra, dec, radius_arcsec=15.0, archive_depth_ppm=1000.0)
    assert out["n_within_radius"] == 4
    assert out["n_neighbours"] == 3
    assert out["counterpart"]["ls_id"] == 1
    cos20 = math.cos(math.radians(20.0))
    assert out["counterpart_sep_arcsec"] == pytest.approx(0.1 * cos20, rel=1e-3)
    assert out["total_flux_r"] == pytest.approx(100.0)
    assert out["counterpart_flux_r"] == pytest.approx(90.0)
    assert out["blend_flux_r"] == pytest.approx(10.0)
    assert out["n_nonpositive_flux"] == 1
    assert out["blend_fraction_r"] == pytest.approx(0.10)
    assert out["dilution_factor_r"] == pytest.approx(1.0 / 0.9)
    assert out["dilution_correction_ppm"] == pytest.approx(1000.0 * (1.0 / 0.9 - 1.0))
    assert out["corrected_depth_ppm"] == pytest.approx(1000.0 / 0.9)
    assert out["saturated"] is True            # fracmasked_r > 0.5
    assert out["blend_reliable"] is False
    assert [n["ls_id"] for n in out["neighbours"]] == [2, 3, 4]   # sorted by separation
    assert [n["separation_arcsec"] for n in out["neighbours"]] == pytest.approx([5.0 * cos20, 10.0, 12.0], rel=1e-3)
    # JSON-safe: no inf/nan anywhere
    json.dumps(out, allow_nan=False)


def test_blend_analysis_unsaturated_counterpart_is_reliable_and_zero_flux_undefined():
    ra, dec = 50.0, -10.0
    good = [
        {"ls_id": 10, "ra": ra, "dec": dec, "flux_r": 90.0, "fracmasked_r": 0.02, "psfdepth_r": 400.0, "rchisq_r": 5.0},
        {"ls_id": 11, "ra": ra + 6.0 / 3600.0, "dec": dec, "flux_r": 10.0, "fracmasked_r": 0.0, "psfdepth_r": 400.0, "rchisq_r": 5.0},
    ]
    out = pl.blend_analysis(good, ra, dec, archive_depth_ppm=2000.0)
    assert out["blend_fraction_r"] == pytest.approx(0.10)
    assert out["saturated"] is False
    assert out["blend_reliable"] is True

    zero = [
        {"ls_id": 20, "ra": ra, "dec": dec, "flux_r": 0.0, "fracmasked_r": 0.0, "psfdepth_r": 0.0, "rchisq_r": 0.0},
        {"ls_id": 21, "ra": ra + 4.0 / 3600.0, "dec": dec, "flux_r": 0.0, "fracmasked_r": 0.0, "psfdepth_r": 0.0, "rchisq_r": 0.0},
    ]
    out0 = pl.blend_analysis(zero, ra, dec, archive_depth_ppm=2000.0)
    assert out0["n_within_radius"] == 2
    assert out0["counterpart"]["ls_id"] == 20
    assert out0["blend_fraction_r"] is None
    assert out0["dilution_factor_r"] is None
    assert out0["dilution_correction_ppm"] is None
    assert out0["blend_reliable"] is False

    empty = pl.blend_analysis([], ra, dec, archive_depth_ppm=2000.0)
    assert empty["n_within_radius"] == 0 and empty["counterpart"] is None and empty["blend_fraction_r"] is None


# --------------------------------------------------------------------------- catalogue-specific parsing
def test_clean_hip2_rows_drops_units_and_dash_rows():
    raw = [
        {"HIP": None, "RArad": "deg", "DErad": "deg", "Plx": "mas", "pmRA": "mas/yr", "pmDE": "mas/yr", "Hpmag": "mag"},
        {"HIP": "------", "RArad": "------------", "DErad": "------------", "Plx": "-------", "pmRA": "--------",
         "pmDE": "--------", "Hpmag": "-------"},
        {"HIP": 26394.0, "RArad": 84.28663594, "DErad": -80.4716744, "Plx": 54.6, "pmRA": 312.01, "pmDE": 1050.38, "Hpmag": 5.7855},
    ]
    cleaned = pl.clean_hip2_rows(raw)
    assert len(cleaned) == 1
    assert cleaned[0]["HIP"] == 26394 and isinstance(cleaned[0]["HIP"], int)
    assert cleaned[0]["Plx"] == pytest.approx(54.6)
    # a table with only header/separator rows cleans to empty -> negative evidence
    assert pl.clean_hip2_rows(raw[:2]) == []


def test_summarise_nss_filters_by_source_id():
    rows = [
        {"source_id": 111, "nss_solution_type": "SB1", "period": 10.0, "eccentricity": 0.1, "mass_ratio": None, "significance": 12.0},
        {"source_id": 222, "nss_solution_type": "OrbitalTargetedSearchValidated", "period": 3.5, "eccentricity": 0.0,
         "mass_ratio": 0.001, "significance": 30.0},
    ]
    assert pl.summarise_nss(rows, 111) == [{"source_id": 111, "nss_solution_type": "SB1", "period_d": 10.0,
                                            "eccentricity": 0.1, "mass_ratio": None, "significance": 12.0}]
    assert pl.summarise_nss(rows, 222)[0]["nss_solution_type"] == "OrbitalTargetedSearchValidated"
    assert pl.summarise_nss(rows, 333) == []
    assert pl.summarise_nss([], 111) == []


def test_mast_counts_sorted_by_count_then_name():
    rows = [{"obs_collection": "TESS"}, {"obs_collection": "HST"}, {"obs_collection": "TESS"},
            {"obs_collection": "HLSP"}, {"obs_collection": "HST"}, {"obs_collection": "TESS"}, {"obs_collection": None}]
    counts = pl.mast_counts(rows)
    assert counts == {"TESS": 3, "HST": 2, "HLSP": 1, "unknown": 1}
    assert list(counts.keys()) == ["TESS", "HST", "HLSP", "unknown"]
    assert pl.mast_counts([]) == {}


def test_query_builders_are_well_formed():
    adql = pl.gaia_cone_adql(84.2992798, -80.4646041)
    assert "CIRCLE('ICRS', 84.2992798, -80.4646041, 0.001)" in adql and "gaiadr3.gaia_source" in adql
    nss = pl.nss_adql([3, 1, 3, 2])
    assert "IN (1,2,3)" in nss and "nss_two_body_orbit" in nss
    params = pl.hip2_params(10.5, -20.25)
    assert params["-source"] == "I/311/hip2" and params["-c.rs"] == "30" and params["-out.max"] == "5"
    # Legacy box: normal, RA wrap at 0, RA wrap at 360, Dec clamp
    box = pl.legacy_box_adql(100.0, 20.0)
    assert "ra between 99.994000 and 100.006000" in box and "dec between 19.994000 and 20.006000" in box
    assert "ls_dr10.tractor" in box and "top 500" in box
    wrap0 = pl.legacy_box_adql(0.001, 0.0)
    assert "(ra between 0.0 and 0.007000) or (ra between 359.995000 and 360.0)" in wrap0
    wrap360 = pl.legacy_box_adql(359.999, 89.999)
    assert "(ra between 359.993000 and 360.0) or (ra between 0.0 and 0.005000)" in wrap360
    assert "dec between 89.993000 and 90.000000" in wrap360
    # MAST requests
    cone = pl.mast_cone_request(10.0, 20.0)
    assert cone["service"] == "Mast.Caom.Cone" and cone["params"] == {"ra": 10.0, "dec": 20.0, "radius": 0.003}
    filt = pl.mast_filtered_request(10.0, 60.0)
    assert filt["service"] == "Mast.Caom.Filtered"
    ra_filter = filt["params"]["filters"][0]["values"][0]
    assert ra_filter["max"] - 10.0 == pytest.approx(0.003 / 0.5, rel=1e-6)   # 1/cos(60 deg) margin


# --------------------------------------------------------------------------- negative-store semantics
def test_negative_store_requires_zero_results_and_completeness_note(tmp_path):
    ns = NegativeStore("host_catalog", tmp_path)
    kw = dict(
        question="Gaia DR3 NSS two-body/acceleration solution for HD 1 (source_id 1)",
        catalogue="Gaia DR3 non-single-star (nss_two_body_orbit)", source="gaia_archive",
        raw_bytes=b'{"metadata":[],"data":[]}', raw_name="nss.json", query_url="https://example.org/tap?q=1",
        search_center={"ra": 10.0, "dec": 20.0, "frame": "ICRS"}, search_radius_arcsec=3.0,
        epoch_or_date="Gaia DR3 (epoch J2016.0)",
        completeness_note="No NSS solution; absence does not rule out planets.",
        caveats="NSS table completeness and selection function apply.", tags=["gaia", "nss", "negative"],
    )
    # n_results > 0 is rejected: detections belong in the EvidenceStore
    with pytest.raises(ValueError):
        ns.add(n_results=1, **kw)
    # a completeness note is mandatory
    kw_no_note = dict(kw)
    kw_no_note.pop("completeness_note")
    with pytest.raises(ValueError):
        ns.add(**kw_no_note)
    kw_empty_note = dict(kw, completeness_note="")
    with pytest.raises(ValueError):
        ns.add(**kw_empty_note)
    assert ns.records == []            # rejected calls leave no partial records

    rec = ns.add(**kw)
    assert rec.id == "NEG-HOST-0001"
    assert rec.n_results == 0
    assert rec.search_radius_arcsec == 3.0 and rec.search_center["frame"] == "ICRS"
    assert rec.raw_file and Path(rec.raw_file).exists() and "negatives_raw" in rec.raw_file
    assert rec.sha256 and len(rec.sha256) == 64
    assert "hipparcos_vanleeuwen2007" not in rec.citations      # citations come from the source registry
    assert "gaia_dr3_2023" in rec.citations and "gaia_astrometry_lindegren2021" in rec.citations

    payload = ns.save()
    assert payload["count"] == 1
    assert (tmp_path / "negatives.json").exists() and (tmp_path / "negatives.md").exists()
    md = ns.markdown()
    assert "NEG-HOST-0001" in md and "Completeness note" in md and "Results returned:** 0" in md
    assert all(v["ok"] for v in ns.verify())


# --------------------------------------------------------------------------- row assembly + CSV/JSON export
def _synthetic_services():
    host = _nea_row("HD 1", "HD 1 c", 10.0, 20.0, 6.0, 0.05)
    host["host_planets"] = ["HD 1 b", "HD 1 c"]
    gaia = {"status": "ok", "source_id": 1234567890123456789, "separation_arcsec": 0.42123456, "phot_g_mean_mag": 5.9,
            "parallax": 30.1, "parallax_error": 0.02, "pmra": 1.0, "pmdec": -2.0, "bp_rp": 0.6, "ruwe": 1.05,
            "astrometric_excess_noise": 0.1, "astrometric_excess_noise_sig": 12.0, "non_single_star": 0,
            "radial_velocity": 5.0, "ruwe_flag": False, "excess_noise_flag": True, "n_in_cone": 1}
    nss = {"status": "empty", "nss_solution": False, "solutions": [], "solution_types": []}
    hip = {"status": "ok", "hip_id": 42403, "separation_arcsec": 0.98765432, "plx": 28.9, "pmra": -46.32, "pmdec": -148.74,
           "hpmag": 7.0097, "n_in_cone": 1}
    blend = pl.blend_analysis(
        [{"ls_id": 100, "ra": 10.0, "dec": 20.0, "type": "PSF", "mag_r": 8.0, "flux_r": 90.0, "fracmasked_r": 0.99,
          "rchisq_r": 20.0, "psfdepth_r": 0.0},
         {"ls_id": 101, "ra": 10.0 + 5.0 / 3600.0, "dec": 20.0, "type": "PSF", "mag_r": 16.0, "flux_r": 10.0,
          "fracmasked_r": 0.01, "rchisq_r": 50.0, "psfdepth_r": 400.0}],
        10.0, 20.0, archive_depth_ppm=0.05 * 1e4)
    legacy = {"status": "ok", "ls_id": 100, "separation_arcsec": blend["counterpart_sep_arcsec"], "mag_r": 8.0, "type": "PSF",
              "n_box_rows": 2, "blend": blend}
    mast = {"status": "ok", "service_used": "Mast.Caom.Cone", "n_observations": 3,
            "counts_by_collection": {"TESS": 2, "HST": 1}}
    fink = {"status": "not_queried", "n_alerts": None}
    return host, gaia, nss, hip, legacy, mast, fink


def test_assemble_dossier_row_fields_and_links():
    host, gaia, nss, hip, legacy, mast, fink = _synthetic_services()
    row = pl.assemble_dossier_row(host, gaia=gaia, nss=nss, hip=hip, legacy=legacy, mast=mast, fink=fink,
                                  negative_ids=["NEG-HOST-0001"], evidence_ids=["EV-HOST-0001", "EV-HOST-0002"])
    assert row["hostname"] == "HD 1" and row["planet"] == "HD 1 c"
    assert row["pl_trandep_pct"] == pytest.approx(0.05) and row["pl_trandep_ppm"] == pytest.approx(500.0)
    assert row["gaia_source_id"] == 1234567890123456789
    assert row["gaia_sep_arcsec"] == pytest.approx(0.4212, abs=1e-9)       # rounded to 4 decimals
    assert row["hip_sep_arcsec"] == pytest.approx(0.9877, abs=1e-9)
    assert row["ruwe"] == pytest.approx(1.05) and row["ruwe_flag"] is False and row["excess_noise_flag"] is True
    assert row["nss_solution"] is False and row["nss_status"] == "empty"
    assert row["legacy_ls_id"] == 100 and row["legacy_sep_arcsec"] == pytest.approx(0.0, abs=1e-6)
    assert row["legacy_blend_fraction_r"] == pytest.approx(0.10)
    assert row["legacy_dilution_factor_r"] == pytest.approx(1.0 / 0.9)
    assert row["legacy_dilution_correction_ppm"] == pytest.approx(500.0 * (1.0 / 0.9 - 1.0))
    assert row["legacy_saturated"] is True and row["legacy_blend_reliable"] is False
    assert row["mast_counts_by_collection"] == {"TESS": 2, "HST": 1}
    assert row["n_negatives"] == 1 and row["negative_ids"] == ["NEG-HOST-0001"]
    assert row["fink_status"] == "not_queried"
    assert row["service_status"] == {"gaia": "ok", "nss": "empty", "hip2": "ok", "legacy": "ok", "mast": "ok", "fink": "not_queried"}
    assert set(row["links"]) == {"exoplanet_archive", "gaia_archive", "hip2_vizier", "legacy_viewer", "mast_portal"}
    assert "HD%201%20c" in row["links"]["exoplanet_archive"]
    assert "HIP=42403" in row["links"]["hip2_vizier"]
    assert "ra=10.0000000" in row["links"]["legacy_viewer"]
    assert row["evidence_ids"] == ["EV-HOST-0001", "EV-HOST-0002"]
    assert "legacy_neighbours" in row and len(row["legacy_neighbours"]) == 1
    json.dumps(row, allow_nan=False)


def test_assemble_dossier_row_defaults_for_missing_services():
    host = _nea_row("HD 9", "HD 9 b", 1.0, 2.0, 8.0, 0.01)
    row = pl.assemble_dossier_row(host)
    assert row["gaia_status"] == "not_queried" and row["gaia_source_id"] is None and row["ruwe_flag"] is False
    assert row["hip_id"] is None and row["legacy_ls_id"] is None and row["legacy_blend_fraction_r"] is None
    assert row["mast_counts_by_collection"] == {} and row["n_negatives"] == 0
    assert row["nss_solution"] is False and row["service_status"]["fink"] == "not_queried"
    json.dumps(row, allow_nan=False)


def test_csv_and_json_export_roundtrip_and_determinism():
    host, gaia, nss, hip, legacy, mast, fink = _synthetic_services()
    row = pl.assemble_dossier_row(host, gaia=gaia, nss=nss, hip=hip, legacy=legacy, mast=mast, fink=fink,
                                  negative_ids=["NEG-HOST-0001"], evidence_ids=["EV-HOST-0001"])
    csv_text = pl.dossier_to_csv([row])
    assert csv_text == pl.dossier_to_csv([row])                    # deterministic
    assert "\r\n" not in csv_text and csv_text.endswith("\n")
    lines = csv_text.splitlines()
    assert len(lines) == 2
    parsed = list(csv.DictReader(io.StringIO(csv_text)))
    assert list(parsed[0].keys()) == pl.CSV_COLUMNS
    rec = parsed[0]
    assert rec["hostname"] == "HD 1" and rec["planet"] == "HD 1 c"
    assert rec["sy_vmag"] == "6.0" and rec["ruwe_flag"] == "false" and rec["legacy_saturated"] == "true"
    assert rec["n_negatives"] == "1"
    # nested values are compact, key-sorted JSON inside the CSV cell
    assert json.loads(rec["mast_counts_by_collection"]) == {"HST": 1, "TESS": 2}
    assert rec["mast_counts_by_collection"] == '{"HST":1,"TESS":2}'
    assert json.loads(rec["negative_ids"]) == ["NEG-HOST-0001"]
    assert json.loads(rec["links"])["gaia_archive"] == "https://gea.esac.esa.int/archive/"
    # missing values are empty cells, not "None"
    assert rec["fink_n_alerts"] == "" and rec["legacy_type"] == "PSF"
    # nested neighbour detail is JSON-only, not a CSV column
    assert "legacy_neighbours" not in pl.CSV_COLUMNS and "nss_solutions" not in pl.CSV_COLUMNS

    json_text = pl.dossier_to_json([row])
    assert json_text == pl.dossier_to_json([row])
    back = json.loads(json_text)
    assert isinstance(back, list) and len(back) == 1
    assert back[0]["hostname"] == "HD 1" and back[0]["legacy_ls_id"] == 100
    assert back[0]["legacy_neighbours"][0]["ls_id"] == 101
    assert back[0]["pl_trandep_ppm"] == pytest.approx(500.0)
    # every CSV column is present in the JSON row
    assert set(pl.CSV_COLUMNS) <= set(back[0].keys())
    # CSV of two rows keeps row order
    row2 = pl.assemble_dossier_row(_nea_row("HD 2", "HD 2 b", 3.0, 4.0, 7.0, 0.02))
    two = list(csv.DictReader(io.StringIO(pl.dossier_to_csv([row, row2]))))
    assert [r["hostname"] for r in two] == ["HD 1", "HD 2"]


# --------------------------------------------------------------------------- optional cached real data
def _cache_file(cache_key: str) -> Path | None:
    stem = "".join(ch if (ch.isalnum() or ch in "._-") else "_" for ch in cache_key).strip("_.")[:60]
    p = ROOT / "data" / "cache" / "host_catalog" / f"{stem}.bin"
    return p if p.exists() else None


def test_real_cached_sample_selection_if_present():
    p = _cache_file("host_catalog_nea_pscomppars_sample_v1")
    if p is None:
        pytest.skip("no cached NASA Exoplanet Archive sample response available")
    rows = json.loads(p.read_text(encoding="utf-8"))
    assert len(rows) > 100
    sample = pl.select_host_sample(rows, limit=10)
    assert len(sample) == 10
    assert len({h["hostname"] for h in sample}) == 10
    assert all(h["discoverymethod"] == "Transit" for h in sample)
    assert all(h["sy_vmag"] < 11.5 and h["pl_trandep"] is not None for h in sample)
    assert [h["sy_vmag"] for h in sample] == sorted(h["sy_vmag"] for h in sample)
    assert sample[0]["hostname"] == "HD 39091" and sample[0]["pl_name"] == "pi Men c"


def test_real_cached_gaia_and_hip_responses_if_present():
    g = _cache_file("host_catalog_gaia_HD_39091")
    if g is None:
        pytest.skip("no cached Gaia DR3 response available")
    from astroscout_core.crossmatch import parse_json_tap
    payload = json.loads(g.read_text(encoding="utf-8"))
    rows = parse_json_tap(payload)
    assert len(rows) >= 1
    best = pl.nearest_match(rows, 84.2992798, -80.4646041, id_field="source_id", radius_arcsec=3.0)
    assert best is not None and best["separation_arcsec"] < 1.0
    assert int(best["row"]["source_id"]) == 4623036865373793408

    h = _cache_file("host_catalog_hip_HD_39091")
    if h is not None:
        from astroscout_core.crossmatch import parse_tsv
        cleaned = pl.clean_hip2_rows(parse_tsv(h.read_text(encoding="utf-8")))
        assert len(cleaned) == 1 and cleaned[0]["HIP"] == 26394
