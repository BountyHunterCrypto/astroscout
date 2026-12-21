"""Host catalog pipeline: pure functions for the cross-facility exoplanet-host dossier.

Nothing in this module performs network I/O or logging.  Everything here can be
unit-tested with synthetic catalogues: deterministic sample selection, angular
separation matching, nearest-match selection, Hipparcos-2 / Gaia NSS row
cleaning, the Legacy Survey DR10 blend/dilution calculation, MAST collection
counts, dossier-row assembly and deterministic CSV/JSON export helpers.

The run script (``run.py``) performs the archive queries, records evidence and
negative-evidence records, and writes the report.
"""
from __future__ import annotations

import csv
import io
import json
import math
from typing import Any, Iterable, Sequence
from urllib.parse import quote

from astroscout_core.config import slugify
from astroscout_core.util import angular_sep_arcsec, to_jsonable

# =========================================================================== constants
#: NASA Exoplanet Archive TAP query defining the parent sample (bright hosts with a
#: tabulated transit depth).  Kept as one string so the report and results can quote it.
SAMPLE_ADQL = (
    "select hostname, pl_name, ra, dec, pl_orbper, pl_trandep, pl_trandur, pl_rade, st_rad, st_teff, sy_vmag, "
    "discoverymethod, disc_facility from pscomppars where pl_trandep is not null and sy_vmag is not null and "
    "sy_vmag < 11.5 order by sy_vmag asc"
)

DEFAULT_LIMIT = 10
V_MAG_LIMIT = 11.5
DISCOVERY_METHOD_FILTER = "Transit"

GAIA_RADIUS_ARCSEC = 3.0
GAIA_RADIUS_DEG = 0.001
GAIA_COLUMNS = (
    "source_id, ra, dec, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe, "
    "astrometric_excess_noise, astrometric_excess_noise_sig, phot_g_mean_mag, bp_rp, non_single_star, radial_velocity"
)
NSS_COLUMNS = "source_id, nss_solution_type, period, eccentricity, mass_ratio, significance"

HIP2_RADIUS_ARCSEC = 30.0
HIP2_OUT_COLUMNS = "HIP,RArad,DErad,Plx,pmRA,pmDE,Hpmag"
HIP2_OUT_MAX = 5

LEGACY_RADIUS_ARCSEC = 15.0
LEGACY_BOX_HALF_DEG = 0.006
LEGACY_COLUMNS = (
    "brickid, brickname, objid, ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, flux_g, flux_r, flux_i, flux_z, "
    "fracmasked_r, rchisq_r, psfdepth_r, mjd_min, mjd_max"
)
LEGACY_ROW_CAP = 500

MAST_RADIUS_ARCSEC = 10.8
MAST_RADIUS_DEG = 0.003
MAST_COLUMNS = "obs_collection,target_name,obs_id,instrument_name,proposal_id,t_exptime,s_ra,s_dec,dataproduct_type,dataURL"

FINK_RADIUS_ARCSEC = 60.0
FINK_N = 20

RUWE_FLAG_THRESHOLD = 1.4
EXCESS_NOISE_SIG_FLAG = 5.0
SATURATED_FRACMASKED_THRESHOLD = 0.5

SERVICE_ORDER: list[str] = ["gaia", "nss", "hip2", "legacy", "mast", "fink"]

#: CSV column order (scalar / summary columns).  ``legacy_neighbours`` and
#: ``nss_solutions`` are nested detail kept only in the JSON export.
CSV_COLUMNS: list[str] = [
    "hostname", "planet", "ra", "dec", "sy_vmag",
    "pl_orbper_d", "pl_trandep_pct", "pl_trandep_ppm", "pl_trandur_h", "pl_rade_rearth", "st_rad_rsun", "st_teff_k",
    "discoverymethod", "disc_facility", "host_planets_transiting",
    "gaia_status", "gaia_source_id", "gaia_sep_arcsec", "gaia_g", "parallax", "parallax_error", "pmra", "pmdec", "bp_rp",
    "ruwe", "excess_noise", "excess_noise_sig", "ruwe_flag", "excess_noise_flag", "gaia_non_single_star", "gaia_n_in_cone",
    "nss_status", "nss_solution", "nss_solution_types", "nss_period_d", "nss_eccentricity", "nss_mass_ratio", "nss_significance",
    "hip_status", "hip_id", "hip_sep_arcsec", "hip_plx", "hip_pmra", "hip_pmdec", "hip_hpmag", "hip_n_in_cone",
    "legacy_status", "legacy_ls_id", "legacy_sep_arcsec", "legacy_mag_r", "legacy_type", "legacy_n_box_rows",
    "legacy_n_within_15arcsec", "legacy_n_neighbours", "legacy_blend_fraction_r", "legacy_dilution_factor_r",
    "legacy_dilution_correction_ppm", "legacy_corrected_depth_ppm", "legacy_fracmasked_r", "legacy_rchisq_r",
    "legacy_psfdepth_r", "legacy_saturated", "legacy_blend_reliable",
    "mast_status", "mast_service", "mast_n_observations", "mast_counts_by_collection",
    "fink_status", "fink_n_alerts",
    "n_negatives", "negative_ids", "service_status", "links", "evidence_ids",
]


# =========================================================================== small helpers
def _finite(v: Any) -> float | None:
    """Return *v* as a finite float, or None (handles None, NaN, inf and numeric strings)."""
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _round(v: Any, ndigits: int = 4) -> float | None:
    f = _finite(v)
    return round(f, ndigits) if f is not None else None


def _int_or_none(v: Any) -> int | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        return int(f) if math.isfinite(f) else None


#: Public aliases used by run.py.
finite_num = _finite
int_or_none = _int_or_none


def host_slug(hostname: Any) -> str:
    """Filesystem/cache-key-safe slug for a host name (e.g. ``HD 39091`` -> ``HD_39091``)."""
    return slugify(str(hostname), 40)


def sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> float | None:
    """Great-circle separation in arcseconds between two ICRS positions in degrees (None if unusable)."""
    vals = [_finite(ra1), _finite(dec1), _finite(ra2), _finite(dec2)]
    if any(v is None for v in vals):
        return None
    return float(angular_sep_arcsec(vals[0], vals[1], vals[2], vals[3]))


# =========================================================================== sample selection
def select_host_sample(rows: Sequence[dict[str, Any]] | None, limit: int = DEFAULT_LIMIT,
                       discovery_method: str | None = DISCOVERY_METHOD_FILTER) -> list[dict[str, Any]]:
    """Select the deterministic host sample from NASA Exoplanet Archive ``pscomppars`` rows.

    Rules (in order):
    1. keep rows with a host name, usable RA/Dec and V magnitude, and -- when
       *discovery_method* is given -- that discovery method (``Transit``), so the
       sample really is a sample of *transiting* exoplanet hosts;
    2. de-duplicate by host name: one representative planet per host, namely the
       confirmed transiting planet with the largest catalogue transit depth
       (``pl_trandep``), ties broken by ``pl_name`` ascending;
    3. sort hosts by V magnitude ascending, ties broken by host name ascending;
    4. take the first *limit* hosts.

    Each returned row is a copy of the representative archive row plus
    ``host_planets`` (all transiting planets of that host in the query result,
    sorted by name) and ``n_planets_in_sample_query``.
    """
    by_host: dict[str, list[dict[str, Any]]] = {}
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        host = r.get("hostname")
        if host is None or str(host).strip() == "":
            continue
        if _finite(r.get("sy_vmag")) is None or _finite(r.get("ra")) is None or _finite(r.get("dec")) is None:
            continue
        if _finite(r.get("pl_trandep")) is None:      # mirrors the SQL "pl_trandep is not null" filter
            continue
        if discovery_method is not None and str(r.get("discoverymethod") or "") != discovery_method:
            continue
        by_host.setdefault(str(host), []).append(r)

    reps: list[dict[str, Any]] = []
    for host, hrows in by_host.items():
        # deepest transit first, then pl_name ascending (deterministic representative)
        ordered = sorted(
            hrows,
            key=lambda r: (-(_finite(r.get("pl_trandep")) if _finite(r.get("pl_trandep")) is not None else float("-inf")),
                           str(r.get("pl_name") or "")),
        )
        rep = dict(ordered[0])
        rep["host_planets"] = sorted(str(x.get("pl_name") or "") for x in hrows)
        rep["n_planets_in_sample_query"] = len(hrows)
        reps.append(rep)

    reps.sort(key=lambda r: (_finite(r.get("sy_vmag")), str(r["hostname"])))
    try:
        n = int(limit)
    except (TypeError, ValueError):
        n = DEFAULT_LIMIT
    if n <= 0:
        return []
    return reps[:n]


# =========================================================================== ADQL / query builders
def _num_literal(v: Any) -> str:
    """Deterministic numeric literal for ADQL (no scientific notation, full precision)."""
    f = float(v)
    s = repr(f)
    if "e" in s or "E" in s:
        s = f"{f:.10f}".rstrip("0").rstrip(".")
    return s


def gaia_cone_adql(ra: float, dec: float, radius_deg: float = GAIA_RADIUS_DEG) -> str:
    """ADQL cone query on ``gaiadr3.gaia_source`` (default radius 0.001 deg = 3.6 arcsec, filtered to 3.0 arcsec in Python)."""
    return (
        f"SELECT {GAIA_COLUMNS} FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
        f"CIRCLE('ICRS', {_num_literal(ra)}, {_num_literal(dec)}, {_num_literal(radius_deg)}))"
    )


def nss_adql(source_ids: Iterable[Any]) -> str:
    """ADQL query on ``gaiadr3.nss_two_body_orbit`` for a set of Gaia source_ids (sorted, unique)."""
    ids = sorted({int(x) for x in source_ids})
    return f"SELECT {NSS_COLUMNS} FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({','.join(str(i) for i in ids)})"


def hip2_params(ra: float, dec: float, radius_arcsec: float = HIP2_RADIUS_ARCSEC) -> dict[str, str]:
    """VizieR ASU parameters for the Hipparcos-2 cone search (Harvard mirror)."""
    return {
        "-source": "I/311/hip2",
        "-c": f"{_num_literal(ra)} {_num_literal(dec)}",
        "-c.rs": f"{float(radius_arcsec):g}",
        "-out": HIP2_OUT_COLUMNS,
        "-out.max": str(HIP2_OUT_MAX),
    }


def legacy_box_adql(ra: float, dec: float, half_deg: float = LEGACY_BOX_HALF_DEG,
                    row_cap: int = LEGACY_ROW_CAP) -> str:
    """ADQL RA/Dec box query on ``ls_dr10.tractor``.

    The box is +/- *half_deg* (0.006 deg = 21.6 arcsec) in both RA and Dec -- larger
    than the 15 arcsec matching radius even in RA at any declination -- and the
    RA condition is split into two segments when it crosses RA = 0/360.
    """
    ra = float(ra)
    dec = float(dec)
    half = float(half_deg)
    lo, hi = ra - half, ra + half
    if lo < 0.0:
        ra_cond = f"(ra between 0.0 and {hi:.6f}) or (ra between {lo + 360.0:.6f} and 360.0)"
    elif hi >= 360.0:
        ra_cond = f"(ra between {lo:.6f} and 360.0) or (ra between 0.0 and {hi - 360.0:.6f})"
    else:
        ra_cond = f"ra between {lo:.6f} and {hi:.6f}"
    dec_lo = max(-90.0, dec - half)
    dec_hi = min(90.0, dec + half)
    return (
        f"select top {int(row_cap)} {LEGACY_COLUMNS} from ls_dr10.tractor where ({ra_cond}) and "
        f"dec between {dec_lo:.6f} and {dec_hi:.6f}"
    )


def mast_cone_request(ra: float, dec: float, radius_deg: float = MAST_RADIUS_DEG) -> dict[str, Any]:
    """MAST CAOM cone request (footprint overlap with a circle of radius_deg)."""
    return {"service": "Mast.Caom.Cone", "format": "json",
            "params": {"ra": float(ra), "dec": float(dec), "radius": float(radius_deg)}}


def mast_filtered_request(ra: float, dec: float, radius_deg: float = MAST_RADIUS_DEG) -> dict[str, Any]:
    """MAST CAOM filtered request used as the fallback when ``Mast.Caom.Cone`` fails.

    Filters on the observation field centre (s_ra, s_dec) inside a box of
    +/- radius_deg in Dec and +/- radius_deg / cos(dec) in RA.
    """
    ra = float(ra)
    dec = float(dec)
    margin = float(radius_deg) / max(abs(math.cos(math.radians(dec))), 0.01)
    return {
        "service": "Mast.Caom.Filtered", "format": "json",
        "params": {
            "columns": MAST_COLUMNS,
            "filters": [
                {"paramName": "s_ra", "values": [{"min": ra - margin, "max": ra + margin}]},
                {"paramName": "s_dec", "values": [{"min": dec - float(radius_deg), "max": dec + float(radius_deg)}]},
            ],
        },
    }


# =========================================================================== matching
def rank_by_separation(rows: Sequence[dict[str, Any]] | None, ra: float, dec: float, *,
                       ra_field: str = "ra", dec_field: str = "dec", id_field: str | None = None,
                       radius_arcsec: float | None = None) -> list[dict[str, Any]]:
    """Compute separations for catalogue rows, filter to *radius_arcsec* and sort nearest-first.

    Returns ``[{row, separation_arcsec, index}]`` sorted by
    ``(separation_arcsec, str(row[id_field]), index)`` -- deterministic even when
    two rows have identical separations.  Rows without usable coordinates are skipped.
    """
    out: list[dict[str, Any]] = []
    for i, row in enumerate(rows or []):
        if not isinstance(row, dict):
            continue
        sep = sep_arcsec(ra, dec, row.get(ra_field), row.get(dec_field))
        if sep is None:
            continue
        if radius_arcsec is not None and sep > float(radius_arcsec) + 1e-9:
            continue
        out.append({"row": row, "separation_arcsec": sep, "index": i})
    out.sort(key=lambda c: (c["separation_arcsec"],
                            str(c["row"].get(id_field)) if id_field else "",
                            c["index"]))
    return out


def nearest_match(rows: Sequence[dict[str, Any]] | None, ra: float, dec: float, *,
                  ra_field: str = "ra", dec_field: str = "dec", id_field: str | None = None,
                  radius_arcsec: float | None = None) -> dict[str, Any] | None:
    """Return the nearest row within *radius_arcsec* as ``{row, separation_arcsec, index}``, or None."""
    ranked = rank_by_separation(rows, ra, dec, ra_field=ra_field, dec_field=dec_field, id_field=id_field,
                                radius_arcsec=radius_arcsec)
    return ranked[0] if ranked else None


# =========================================================================== catalogue-specific cleaning
def clean_hip2_rows(rows: Sequence[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Clean rows parsed from a VizieR ASU TSV response for Hipparcos-2 (I/311/hip2).

    VizieR TSV responses contain a units line and a dashed separator line, which
    the generic TSV parser turns into pseudo-rows (HIP=None / '------').  This
    function keeps only rows with a numeric HIP identifier and finite RA/Dec and
    coerces the numeric columns to floats (None when missing).
    """
    out: list[dict[str, Any]] = []
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        hip_raw = r.get("HIP")
        hip = None
        if isinstance(hip_raw, str):
            s = hip_raw.strip()
            if s and not set(s) <= {"-", "."}:
                try:
                    hip = int(float(s))
                except ValueError:
                    hip = None
        elif hip_raw is not None and not isinstance(hip_raw, bool):
            hip = _int_or_none(hip_raw)
        if hip is None:
            continue
        rec: dict[str, Any] = {"HIP": hip}
        for k in ("RArad", "DErad", "Plx", "pmRA", "pmDE", "Hpmag"):
            rec[k] = _finite(r.get(k))
        if rec["RArad"] is None or rec["DErad"] is None:
            continue
        out.append(rec)
    return out


def summarise_nss(rows: Sequence[dict[str, Any]] | None, source_id: Any) -> list[dict[str, Any]]:
    """Compact summaries of ``gaiadr3.nss_two_body_orbit`` rows belonging to *source_id*.

    Sorted by (nss_solution_type, period, significance) so the output is deterministic.
    """
    sid = _int_or_none(source_id)
    out: list[dict[str, Any]] = []
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        row_sid = _int_or_none(r.get("source_id"))
        if sid is not None and row_sid != sid:
            continue
        out.append({
            "source_id": row_sid,
            "nss_solution_type": r.get("nss_solution_type"),
            "period_d": _finite(r.get("period")),
            "eccentricity": _finite(r.get("eccentricity")),
            "mass_ratio": _finite(r.get("mass_ratio")),
            "significance": _finite(r.get("significance")),
        })
    out.sort(key=lambda s: (str(s.get("nss_solution_type") or ""),
                            s["period_d"] if s["period_d"] is not None else float("inf"),
                            s["significance"] if s["significance"] is not None else float("inf")))
    return out


# =========================================================================== blend / dilution
def blend_fraction(neighbour_fluxes: Iterable[float], counterpart_flux: float) -> float | None:
    """Blend fraction from r-band fluxes: neighbour flux / (counterpart + neighbour flux).

    Negative fluxes (noise in Tractor for faint sources) are clipped to zero before
    summing: a source cannot contribute negative light.  Returns None when the
    counterpart has no positive flux or the total is non-positive (undefined fraction).
    """
    cp = _finite(counterpart_flux)
    if cp is None or cp <= 0.0:
        return None
    nb = 0.0
    for f in neighbour_fluxes:
        ff = _finite(f)
        if ff is not None and ff > 0.0:
            nb += ff
    total = cp + nb
    if total <= 0.0:
        return None
    return nb / total


def dilution_factor(blend_frac: float | None) -> float | None:
    """Dilution factor 1/(1 - blend_fraction) for 0 <= blend_fraction < 1, else None.

    The observed transit depth is diluted by the fraction of light belonging to the
    host: d_obs = d_true * (1 - blend_fraction) = d_true / dilution_factor, so the
    undiluted depth is d_true = d_obs * dilution_factor.
    """
    bf = _finite(blend_frac)
    if bf is None or bf < 0.0 or bf >= 1.0:
        return None
    return 1.0 / (1.0 - bf)


def dilution_correction_ppm(archive_depth_ppm: float | None, blend_frac: float | None) -> dict[str, float | None]:
    """Depth correction for a blended aperture.

    With ``D = dilution_factor = 1/(1 - bf)`` and archive depth ``d`` (ppm):
      * ``correction_ppm = d * (D - 1)``  -- the extra depth hidden by the blend,
      * ``corrected_depth_ppm = d * D``   -- the undiluted (astrophysical) depth.
    Returns None values when the blend fraction or depth is undefined.
    """
    d = _finite(archive_depth_ppm)
    fac = dilution_factor(blend_frac)
    if d is None or fac is None:
        return {"dilution_factor_r": fac, "dilution_correction_ppm": None, "corrected_depth_ppm": None}
    return {"dilution_factor_r": fac, "dilution_correction_ppm": d * (fac - 1.0), "corrected_depth_ppm": d * fac}


def _legacy_source_summary(r: dict[str, Any]) -> dict[str, Any]:
    return {
        "ls_id": _int_or_none(r.get("ls_id")),
        "ra": _finite(r.get("ra")),
        "dec": _finite(r.get("dec")),
        "type": r.get("type"),
        "mag_g": _finite(r.get("mag_g")),
        "mag_r": _finite(r.get("mag_r")),
        "mag_i": _finite(r.get("mag_i")),
        "mag_z": _finite(r.get("mag_z")),
        "flux_r": _finite(r.get("flux_r")),
        "fracmasked_r": _finite(r.get("fracmasked_r")),
        "rchisq_r": _finite(r.get("rchisq_r")),
        "psfdepth_r": _finite(r.get("psfdepth_r")),
        "brickid": _int_or_none(r.get("brickid")),
        "brickname": r.get("brickname"),
        "objid": _int_or_none(r.get("objid")),
        "mjd_min": _finite(r.get("mjd_min")),
        "mjd_max": _finite(r.get("mjd_max")),
    }


def blend_analysis(rows: Sequence[dict[str, Any]] | None, ra: float, dec: float, *,
                   radius_arcsec: float = LEGACY_RADIUS_ARCSEC, flux_field: str = "flux_r",
                   archive_depth_ppm: float | None = None,
                   counterpart_index: int | None = None) -> dict[str, Any]:
    """Legacy Survey DR10 blend fraction, dilution factor and transit-depth correction.

    * Rows are filtered to *radius_arcsec* (15 arcsec) of (ra, dec) and ranked by separation.
    * The counterpart is the nearest source inside the radius (or the row at
      *counterpart_index* when given).
    * Fluxes are Tractor ``flux_r`` in nanomaggies; negative / non-finite fluxes are
      clipped to zero (they contribute no light) and counted in ``n_nonpositive_flux``.
    * ``blend_fraction_r = sum(flux_r of neighbours within 15 arcsec) / sum(all flux_r within 15 arcsec)``.
    * ``dilution_factor_r = 1 / (1 - blend_fraction_r)``; ``dilution_correction_ppm =
      archive_depth_ppm * (dilution_factor_r - 1)``; ``corrected_depth_ppm = archive_depth_ppm * dilution_factor_r``.
    * A counterpart with ``fracmasked_r > 0.5`` or ``psfdepth_r <= 0`` is flagged
      ``saturated`` (bright-star saturation / bleed); the numbers are still computed
      but ``blend_reliable`` is False because Tractor fluxes of saturated cores are unreliable.
    """
    ranked = rank_by_separation(rows, ra, dec, ra_field="ra", dec_field="dec", id_field="ls_id",
                                radius_arcsec=radius_arcsec)
    if not ranked:
        return {
            "n_within_radius": 0, "n_neighbours": 0, "counterpart": None, "counterpart_sep_arcsec": None,
            "total_flux_r": 0.0, "counterpart_flux_r": None, "blend_flux_r": 0.0, "n_nonpositive_flux": 0,
            "blend_fraction_r": None, "dilution_factor_r": None, "dilution_correction_ppm": None,
            "corrected_depth_ppm": None, "archive_depth_ppm": _finite(archive_depth_ppm),
            "counterpart_fracmasked_r": None, "counterpart_rchisq_r": None, "counterpart_psfdepth_r": None,
            "saturated": False, "blend_reliable": False, "neighbours": [],
        }

    cp_cand = ranked[0]
    if counterpart_index is not None:
        for c in ranked:
            if c["index"] == counterpart_index:
                cp_cand = c
                break
    cp_row = cp_cand["row"]

    def _clipped(r: dict[str, Any]) -> float:
        v = _finite(r.get(flux_field))
        return v if (v is not None and v > 0.0) else 0.0

    def _is_nonpositive(r: dict[str, Any]) -> bool:
        v = _finite(r.get(flux_field))
        return v is None or v <= 0.0

    cp_flux = _clipped(cp_row)
    neighbour_cands = [c for c in ranked if c["index"] != cp_cand["index"]]
    blend_flux = sum(_clipped(c["row"]) for c in neighbour_cands)
    total = cp_flux + blend_flux
    n_nonpos = sum(1 for c in ranked if _is_nonpositive(c["row"]))

    bf = blend_fraction([_clipped(c["row"]) for c in neighbour_cands], cp_flux)
    corr = dilution_correction_ppm(archive_depth_ppm, bf)

    fracmasked = _finite(cp_row.get("fracmasked_r"))
    rchisq = _finite(cp_row.get("rchisq_r"))
    psfdepth = _finite(cp_row.get("psfdepth_r"))
    saturated = bool((fracmasked is not None and fracmasked > SATURATED_FRACMASKED_THRESHOLD)
                     or (psfdepth is not None and psfdepth <= 0.0))
    reliable = bool(bf is not None and not saturated)

    neighbours = []
    for c in neighbour_cands:
        r = c["row"]
        neighbours.append({
            "ls_id": _int_or_none(r.get("ls_id")),
            "separation_arcsec": round(c["separation_arcsec"], 4),
            "mag_r": _finite(r.get("mag_r")),
            "flux_r": _finite(r.get(flux_field)),
            "fracmasked_r": _finite(r.get("fracmasked_r")),
            "type": r.get("type"),
        })

    return {
        "n_within_radius": len(ranked),
        "n_neighbours": len(neighbour_cands),
        "counterpart": _legacy_source_summary(cp_row),
        "counterpart_sep_arcsec": cp_cand["separation_arcsec"],
        "total_flux_r": total,
        "counterpart_flux_r": cp_flux,
        "blend_flux_r": blend_flux,
        "n_nonpositive_flux": n_nonpos,
        "blend_fraction_r": bf,
        "dilution_factor_r": corr["dilution_factor_r"],
        "dilution_correction_ppm": corr["dilution_correction_ppm"],
        "corrected_depth_ppm": corr["corrected_depth_ppm"],
        "archive_depth_ppm": _finite(archive_depth_ppm),
        "counterpart_fracmasked_r": fracmasked,
        "counterpart_rchisq_r": rchisq,
        "counterpart_psfdepth_r": psfdepth,
        "saturated": saturated,
        "blend_reliable": reliable,
        "neighbours": neighbours,
    }


# =========================================================================== MAST helpers
def parse_mast_payload(payload: Any) -> list[dict[str, Any]]:
    """Extract observation rows from a MAST CAOM JSON payload (Cone or Filtered)."""
    if not isinstance(payload, dict):
        return []
    data = payload.get("data")
    if isinstance(data, dict):
        data = [data]
    return [r for r in (data or []) if isinstance(r, dict)]


def mast_counts(rows: Sequence[dict[str, Any]] | None) -> dict[str, int]:
    """Count MAST observations by ``obs_collection``, sorted by count descending then name."""
    counts: dict[str, int] = {}
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        key = str(r.get("obs_collection") or "unknown")
        counts[key] = counts.get(key, 0) + 1
    return {k: int(v) for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))}


# =========================================================================== links
def nea_overview_url(pl_name: Any) -> str:
    return f"https://exoplanetarchive.ipac.caltech.edu/overview/{quote(str(pl_name), safe='')}"


def gaia_archive_url(source_id: Any = None) -> str:
    return "https://gea.esac.esa.int/archive/"


def vizier_hip_url(hip: Any = None) -> str:
    base = "https://vizier.cds.unistra.fr/viz-bin/VizieR-5?-source=I/311/hip2"
    if hip is None or str(hip).strip() == "":
        return base
    return f"{base}&HIP={quote(str(hip), safe='')}"


def legacy_viewer_url(ra: Any, dec: Any, layer: str = "ls-dr10", zoom: int = 15) -> str:
    r = _finite(ra)
    d = _finite(dec)
    if r is None or d is None:
        return "https://www.legacysurvey.org/viewer"
    return (f"https://www.legacysurvey.org/viewer?ra={r:.7f}&dec={d:.7f}"
            f"&layer={quote(layer)}&zoom={int(zoom)}")


def mast_portal_url() -> str:
    return "https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html"


def fink_portal_url() -> str:
    return "https://lsst.fink-portal.org/"


def build_links(host: dict[str, Any], *, gaia: dict[str, Any] | None = None, hip: dict[str, Any] | None = None,
                legacy: dict[str, Any] | None = None) -> dict[str, str]:
    """Archive landing/viewer links for one host dossier (fixed key order)."""
    ra, dec = host.get("ra"), host.get("dec")
    hip_id = (hip or {}).get("hip_id")
    links = {
        "exoplanet_archive": nea_overview_url(host.get("pl_name") or host.get("hostname") or ""),
        "gaia_archive": gaia_archive_url((gaia or {}).get("source_id")),
        "hip2_vizier": vizier_hip_url(hip_id),
        "legacy_viewer": legacy_viewer_url(ra, dec),
        "mast_portal": mast_portal_url(),
    }
    return links


# =========================================================================== dossier row assembly
def assemble_dossier_row(host: dict[str, Any], *, gaia: dict[str, Any] | None = None,
                         nss: dict[str, Any] | None = None, hip: dict[str, Any] | None = None,
                         legacy: dict[str, Any] | None = None, mast: dict[str, Any] | None = None,
                         fink: dict[str, Any] | None = None, negative_ids: Sequence[str] | None = None,
                         evidence_ids: Sequence[str] | None = None) -> dict[str, Any]:
    """Assemble one host dossier row from the representative NEA row and per-service result dicts.

    All nested values are plain JSON-safe Python types; non-finite numbers become None.
    """
    g = gaia or {}
    n = nss or {}
    h = hip or {}
    l = legacy or {}
    m = mast or {}
    f = fink or {}
    blend = l.get("blend") or {}

    depth_pct = _finite(host.get("pl_trandep"))
    depth_ppm = depth_pct * 1e4 if depth_pct is not None else None

    row: dict[str, Any] = {
        "hostname": str(host.get("hostname") or ""),
        "planet": str(host.get("pl_name") or ""),
        "ra": _finite(host.get("ra")),
        "dec": _finite(host.get("dec")),
        "sy_vmag": _finite(host.get("sy_vmag")),
        "pl_orbper_d": _finite(host.get("pl_orbper")),
        "pl_trandep_pct": depth_pct,
        "pl_trandep_ppm": depth_ppm,
        "pl_trandur_h": _finite(host.get("pl_trandur")),
        "pl_rade_rearth": _finite(host.get("pl_rade")),
        "st_rad_rsun": _finite(host.get("st_rad")),
        "st_teff_k": _finite(host.get("st_teff")),
        "discoverymethod": host.get("discoverymethod"),
        "disc_facility": host.get("disc_facility"),
        "host_planets_transiting": list(host.get("host_planets") or [str(host.get("pl_name") or "")]),

        "gaia_status": g.get("status", "not_queried"),
        "gaia_source_id": g.get("source_id"),
        "gaia_sep_arcsec": _round(g.get("separation_arcsec"), 4),
        "gaia_g": _finite(g.get("phot_g_mean_mag")),
        "parallax": _finite(g.get("parallax")),
        "parallax_error": _finite(g.get("parallax_error")),
        "pmra": _finite(g.get("pmra")),
        "pmdec": _finite(g.get("pmdec")),
        "bp_rp": _finite(g.get("bp_rp")),
        "ruwe": _finite(g.get("ruwe")),
        "excess_noise": _finite(g.get("astrometric_excess_noise")),
        "excess_noise_sig": _finite(g.get("astrometric_excess_noise_sig")),
        "ruwe_flag": bool(g.get("ruwe_flag", False)),
        "excess_noise_flag": bool(g.get("excess_noise_flag", False)),
        "gaia_non_single_star": g.get("non_single_star"),
        "gaia_n_in_cone": g.get("n_in_cone"),

        "nss_status": n.get("status", "not_queried"),
        "nss_solution": bool(n.get("nss_solution", False)),
        "nss_solution_types": list(n.get("solution_types") or []),
        "nss_period_d": _finite(n.get("period_d")),
        "nss_eccentricity": _finite(n.get("eccentricity")),
        "nss_mass_ratio": _finite(n.get("mass_ratio")),
        "nss_significance": _finite(n.get("significance")),
        "nss_solutions": list(n.get("solutions") or []),

        "hip_status": h.get("status", "not_queried"),
        "hip_id": _int_or_none(h.get("hip_id")),
        "hip_sep_arcsec": _round(h.get("separation_arcsec"), 4),
        "hip_plx": _finite(h.get("plx")),
        "hip_pmra": _finite(h.get("pmra")),
        "hip_pmdec": _finite(h.get("pmdec")),
        "hip_hpmag": _finite(h.get("hpmag")),
        "hip_n_in_cone": h.get("n_in_cone"),

        "legacy_status": l.get("status", "not_queried"),
        "legacy_ls_id": _int_or_none(l.get("ls_id")),
        "legacy_sep_arcsec": _round(l.get("separation_arcsec"), 4),
        "legacy_mag_r": _finite(l.get("mag_r")),
        "legacy_type": l.get("type"),
        "legacy_n_box_rows": l.get("n_box_rows"),
        "legacy_n_within_15arcsec": blend.get("n_within_radius"),
        "legacy_n_neighbours": blend.get("n_neighbours"),
        "legacy_blend_fraction_r": _finite(blend.get("blend_fraction_r")),
        "legacy_dilution_factor_r": _finite(blend.get("dilution_factor_r")),
        "legacy_dilution_correction_ppm": _finite(blend.get("dilution_correction_ppm")),
        "legacy_corrected_depth_ppm": _finite(blend.get("corrected_depth_ppm")),
        "legacy_fracmasked_r": _finite(blend.get("counterpart_fracmasked_r")),
        "legacy_rchisq_r": _finite(blend.get("counterpart_rchisq_r")),
        "legacy_psfdepth_r": _finite(blend.get("counterpart_psfdepth_r")),
        "legacy_saturated": bool(blend.get("saturated", False)),
        "legacy_blend_reliable": bool(blend.get("blend_reliable", False)),
        "legacy_neighbours": list(blend.get("neighbours") or []),

        "mast_status": m.get("status", "not_queried"),
        "mast_service": m.get("service_used"),
        "mast_n_observations": m.get("n_observations"),
        "mast_counts_by_collection": dict(m.get("counts_by_collection") or {}),

        "fink_status": f.get("status", "not_queried"),
        "fink_n_alerts": f.get("n_alerts"),
    }

    neg = [str(x) for x in (negative_ids or [])]
    row["n_negatives"] = len(neg)
    row["negative_ids"] = neg
    row["service_status"] = {
        "gaia": row["gaia_status"], "nss": row["nss_status"], "hip2": row["hip_status"],
        "legacy": row["legacy_status"], "mast": row["mast_status"], "fink": row["fink_status"],
    }
    row["links"] = build_links(host, gaia=g, hip=h, legacy=l)
    row["evidence_ids"] = [str(x) for x in (evidence_ids or [])]
    return row


# =========================================================================== export helpers
def _csv_cell(v: Any) -> str:
    """Deterministic CSV cell: None -> '', bool -> true/false, nested -> compact sorted JSON, float -> repr."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (dict, list, tuple)):
        return json.dumps(to_jsonable(v), sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if isinstance(v, float):
        return repr(float(v)) if math.isfinite(v) else ""
    return str(v)


def dossier_to_csv(rows: Sequence[dict[str, Any]], columns: Sequence[str] | None = None) -> str:
    """Render dossier rows as deterministic CSV text (``\\n`` line endings, fixed column order)."""
    cols = list(columns or CSV_COLUMNS)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(cols)
    for r in rows:
        writer.writerow([_csv_cell(r.get(c)) for c in cols])
    return buf.getvalue()


def dossier_to_json(rows: Sequence[dict[str, Any]]) -> str:
    """Render dossier rows as deterministic pretty-printed JSON text."""
    return json.dumps(to_jsonable(list(rows)), indent=2, ensure_ascii=False) + "\n"
