"""DESI DR1 spectroscopic verification pipeline: pure numerical/parsing functions.

Everything here operates on arrays/bytes so it can be unit-tested with synthetic
spectra and reused by the run script.  The run script (`run.py`) handles archive
queries, HTTP Range reads, evidence, logging and reporting.

No network access and no logging happen in this module.
"""
from __future__ import annotations

import io
import warnings
from typing import Any

import numpy as np
from astropy.io import fits

C_KMS = 299792.458  # speed of light in km/s

CAMERAS = ("B", "R", "Z")

# Approximate DESI DR1 camera coverage (Angstrom) for a single exposure/coadd.
CAMERA_WAVELENGTH_RANGE = {
    "B": (3600.0, 5800.0),
    "R": (5760.0, 7620.0),
    "Z": (7520.0, 9824.0),
}

# Rest-frame optical/UV emission lines (Angstrom) used to verify QSO/GALAXY redshifts.
EMISSION_LINES: list[tuple[str, float]] = [
    ("Ly-alpha 1216", 1215.67),
    ("C IV 1549", 1549.48),
    ("C III] 1909", 1908.73),
    ("Mg II 2798", 2798.75),
    ("[O II] 3727", 3727.09),
    ("H-delta 4102", 4102.89),
    ("H-gamma 4342", 4341.68),
    ("H-beta 4863", 4862.68),
    ("[O III] 4960", 4960.29),
    ("[O III] 5008", 5008.24),
    ("H-alpha 6565", 6564.61),
    ("[N II] 6585", 6585.27),
    ("[S II] 6718", 6718.29),
    ("[S II] 6733", 6732.67),
]

# Rest-frame stellar absorption features (Angstrom) expected in a STAR at z ~ 0.
ABSORPTION_LINES: list[tuple[str, float]] = [
    ("Ca II K 3934", 3934.80),
    ("Ca II H 3969", 3969.60),
    ("G band 4304", 4304.40),
    ("H-beta 4863", 4862.68),
    ("Mg I 5175", 5175.00),
    ("Na D 5892", 5892.50),
    ("H-alpha 6565", 6564.61),
    ("Ca II 8542", 8542.09),
    ("Ca II 8662", 8662.14),
]

# Diagnostic line families per spectral type.
QSO_DIAGNOSTIC_LINES = {"Ly-alpha 1216", "C IV 1549", "C III] 1909", "Mg II 2798"}
GALAXY_DIAGNOSTIC_LINES = {"[O II] 3727", "H-beta 4863", "[O III] 5008", "H-alpha 6565"}

# DESI emission-line pipeline (emlinefit) prefixes in emline-*.fits.
EMLINE_PREFIXES = {
    "OII": "[O II] 3727",
    "HDELTA": "H-delta 4102",
    "HGAMMA": "H-gamma 4342",
    "HBETA": "H-beta 4863",
    "OIII": "[O III] 5008",
    "HALPHA": "H-alpha 6565",
}

# Flux unit of the DESI coadd spectra.
FLUX_UNIT = "1e-17 erg/s/cm2/A"


# =========================================================================== FITS parsing
def _clean(v: Any) -> Any:
    """Convert numpy/FITS values to plain Python objects (NaN -> None)."""
    if isinstance(v, bytes):
        return v.decode("utf-8", errors="replace").strip()
    if isinstance(v, np.generic):
        v = v.item()
    if isinstance(v, float) and (v != v):
        return None
    return v


def parse_redrock_fits(content: bytes) -> dict[str, Any]:
    """Parse a DESI ``redrock-*.fits`` file (REDSHIFTS + FIBERMAP HDUs)."""
    with fits.open(io.BytesIO(content), memmap=False) as hdul:
        hdu_names = [h.name for h in hdul]
        primary = hdul[0].header
        meta = {
            "RRVER": primary.get("RRVER"),
            "SPGRP": primary.get("SPGRP"),
            "SPGRPVAL": primary.get("SPGRPVAL"),
            "TEMPLATES": [primary.get(f"TEMNAM{i:02d}") for i in range(10) if f"TEMNAM{i:02d}" in primary],
        }
        rhdu = hdul["REDSHIFTS"]
        cols = [c.name for c in rhdu.columns]
        records: list[dict[str, Any]] = []
        for row in rhdu.data:
            rec: dict[str, Any] = {}
            for c in cols:
                if c == "COEFF":
                    rec[c] = [float(x) for x in np.asarray(row[c], dtype=float)]
                else:
                    rec[c] = _clean(row[c])
            records.append(rec)
        fibermap: list[dict[str, Any]] = []
        if "FIBERMAP" in hdu_names:
            fm = hdul["FIBERMAP"].data
            fm_cols = [c for c in ("TARGETID", "TARGET_RA", "TARGET_DEC", "OBJTYPE", "COADD_FIBERSTATUS", "COADD_NUMEXP")
                       if c in [x.name for x in hdul["FIBERMAP"].columns]]
            for row in fm:
                fibermap.append({c: _clean(row[c]) for c in fm_cols})
    return {
        "records": records,
        "fibermap": fibermap,
        "meta": meta,
        "hdu_names": hdu_names,
        "redshifts_columns": cols,
        "n_rows": len(records),
    }


def summarise_emline_row(row: dict[str, Any]) -> dict[str, Any]:
    """Extract the per-line flux/SNR/EW summary from one EMLINEFIT row."""
    out: dict[str, Any] = {
        "TARGETID": row.get("TARGETID"),
        "Z": row.get("Z"),
        "ZWARN": row.get("ZWARN"),
        "SPECTYPE": row.get("SPECTYPE"),
        "DELTACHI2": row.get("DELTACHI2"),
        "TARGET_RA": row.get("TARGET_RA"),
        "TARGET_DEC": row.get("TARGET_DEC"),
        "OBJTYPE": row.get("OBJTYPE"),
        "lines": {},
    }
    for prefix, label in EMLINE_PREFIXES.items():
        flux = row.get(f"{prefix}_FLUX")
        ivar = row.get(f"{prefix}_FLUX_IVAR")
        snr = None
        if flux is not None and ivar is not None and ivar > 0:
            snr = float(flux) * float(np.sqrt(ivar))
        out["lines"][label] = {
            "flux": flux,
            "flux_ivar": ivar,
            "snr": snr,
            "ew": row.get(f"{prefix}_EW"),
            "sigma": row.get(f"{prefix}_SIGMA"),
            "ndof": row.get(f"{prefix}_NDOF"),
        }
    return out


def parse_emline_fits(content: bytes) -> dict[str, Any]:
    """Parse a DESI ``emline-*.fits`` file (EMLINEFIT HDU)."""
    with fits.open(io.BytesIO(content), memmap=False) as hdul:
        hdu_names = [h.name for h in hdul]
        ehdu = hdul["EMLINEFIT"]
        cols = [c.name for c in ehdu.columns]
        records = []
        for row in ehdu.data:
            raw = {c: _clean(row[c]) for c in cols}
            records.append(summarise_emline_row(raw))
    return {"records": records, "hdu_names": hdu_names, "columns": cols, "n_rows": len(records)}


def parse_tile_qa_fits(content: bytes) -> dict[str, Any]:
    """Parse a DESI ``tile-qa-*.fits`` file (FIBERQA + PETALQA HDUs)."""
    with fits.open(io.BytesIO(content), memmap=False) as hdul:
        hdu_names = [h.name for h in hdul]
        petalqa: list[dict[str, Any]] = []
        if "PETALQA" in hdu_names:
            pcols = [c.name for c in hdul["PETALQA"].columns]
            for row in hdul["PETALQA"].data:
                petalqa.append({c: _clean(row[c]) for c in pcols})
        fiberqa: dict[int, dict[str, Any]] = {}
        fiberqa_cols: list[str] = []
        n_fiberqa = 0
        if "FIBERQA" in hdu_names:
            fcols = [c.name for c in hdul["FIBERQA"].columns]
            fiberqa_cols = fcols
            keep = [c for c in ("TARGETID", "PETAL_LOC", "TARGET_RA", "TARGET_DEC", "QAFIBERSTATUS", "EFFTIME_SPEC",
                                "Z", "SPECTYPE", "DELTACHI2", "TSNR2_LRG") if c in fcols]
            for row in hdul["FIBERQA"].data:
                n_fiberqa += 1
                tid = _clean(row["TARGETID"])
                fiberqa[int(tid)] = {c: _clean(row[c]) for c in keep}
    return {
        "hdu_names": hdu_names,
        "petalqa": petalqa,
        "fiberqa_by_targetid": fiberqa,
        "fiberqa_columns": fiberqa_cols,
        "n_fiberqa": n_fiberqa,
    }


def select_representative_targets(redrock_records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Pick one high-confidence QSO, GALAXY and STAR whose key lines fall in DESI coverage.

    Selection is deterministic: ZWARN == 0, the requested SPECTYPE, redshift range
    chosen so the diagnostic lines are inside 3600-9824 A, then the largest
    DELTACHI2 (Redrock delta chi-square improvement over the best alternative).
    Returns a mapping role -> {"role", "row", **redrock record}.
    """
    out: dict[str, dict[str, Any]] = {}
    specs = {
        "qso": {
            "SPECTYPE": "QSO",
            # C IV 1549 (z > 1.32) and Mg II 2798 (z < 2.51) both in DESI coverage.
            "z_range": (1.33, 2.50),
        },
        "galaxy": {
            "SPECTYPE": "GALAXY",
            # [O II] 3727, H-beta, [O III] 5008, H-alpha, [N II], [S II] all in coverage.
            "z_range": (0.10, 0.45),
        },
        "star": {
            "SPECTYPE": "STAR",
            # Stars have z ~ 0 (small radial velocity).
            "z_range": (-0.005, 0.005),
        },
    }
    for role, cfg in specs.items():
        cands = []
        for i, rec in enumerate(redrock_records):
            if rec.get("SPECTYPE") != cfg["SPECTYPE"]:
                continue
            if int(rec.get("ZWARN", 1)) != 0:
                continue
            z = float(rec.get("Z", float("nan")))
            if not (cfg["z_range"][0] <= z <= cfg["z_range"][1]):
                continue
            dc = rec.get("DELTACHI2")
            if dc is None or not np.isfinite(float(dc)):
                continue
            cands.append((float(dc), -i, i, rec))
        if not cands:
            raise RuntimeError(f"No high-confidence {cfg['SPECTYPE']} found in the requested redshift range")
        cands.sort(reverse=True)
        dc, _, i, rec = cands[0]
        out[role] = {"role": role, "row": int(i), **rec}
    return out


# =========================================================================== camera combining
def combine_cameras(cameras: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Combine B/R/Z camera arrays into one wavelength-sorted spectrum.

    Parameters
    ----------
    cameras : dict
        Mapping camera name ("B", "R", "Z") -> dict with arrays ``wavelength``,
        ``flux``, ``ivar``, ``mask`` (1-D, same length per camera).

    Returns
    -------
    dict with arrays sorted by wavelength:
        wavelength : observed wavelength (A)
        flux       : flux density (1e-17 erg/s/cm2/A)
        ivar       : inverse variance
        mask       : integer FITS mask bitmask (0 = clean)
        camera     : camera letter per pixel
        good       : boolean, True where pixel is usable
                     (finite wavelength/flux/ivar, ivar > 0, mask == 0)
        bad_reason : string label per pixel ("ok", "mask", "ivar<=0", "non-finite")
    """
    waves, fluxes, ivars, masks, cams, reasons = [], [], [], [], [], []
    for cam in CAMERAS:
        if cam not in cameras:
            continue
        d = cameras[cam]
        w = np.asarray(d["wavelength"], dtype=float).ravel()
        f = np.asarray(d["flux"], dtype=float).ravel()
        iv = np.asarray(d["ivar"], dtype=float).ravel()
        m = np.asarray(d["mask"]).ravel()
        n = w.size
        if not (f.size == iv.size == m.size == n):
            raise ValueError(f"camera {cam}: array length mismatch ({n}, {f.size}, {iv.size}, {m.size})")
        reason = np.full(n, "ok", dtype=object)
        nonfinite = ~(np.isfinite(w) & np.isfinite(f) & np.isfinite(iv))
        reason[nonfinite] = "non-finite"
        bad_ivar = (~nonfinite) & (iv <= 0)
        reason[bad_ivar] = "ivar<=0"
        bad_mask = (~nonfinite) & (~bad_ivar) & (m != 0)
        reason[bad_mask] = "mask"
        waves.append(w)
        fluxes.append(f)
        ivars.append(iv)
        masks.append(m.astype(np.int64))
        cams.append(np.full(n, cam, dtype="<U1"))
        reasons.append(reason)
    if not waves:
        raise ValueError("combine_cameras: no cameras supplied")
    w = np.concatenate(waves)
    f = np.concatenate(fluxes)
    iv = np.concatenate(ivars)
    m = np.concatenate(masks)
    cam_arr = np.concatenate(cams)
    reason_arr = np.concatenate(reasons)
    good = reason_arr == "ok"
    # sort by wavelength; ties broken by camera order B, R, Z
    cam_order = np.array([CAMERAS.index(c) if c in CAMERAS else 99 for c in cam_arr])
    order = np.lexsort((cam_order, w))
    return {
        "wavelength": w[order],
        "flux": f[order],
        "ivar": iv[order],
        "mask": m[order],
        "camera": cam_arr[order],
        "good": good[order],
        "bad_reason": reason_arr[order],
    }


# =========================================================================== continuum
def _sliding_median(values: np.ndarray, valid: np.ndarray, half: int) -> np.ndarray:
    """Running median over +/- half pixels, ignoring invalid pixels."""
    n = values.size
    padded = np.pad(np.where(valid, values, np.nan), half, mode="constant", constant_values=np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(padded, 2 * half + 1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = np.nanmedian(windows, axis=1)
    return med


def estimate_continuum(wavelength: np.ndarray, flux: np.ndarray, good: np.ndarray | None = None, *,
                       window_A: float = 121.0, sigma: float = 3.0, n_iter: int = 4) -> np.ndarray:
    """Estimate a smooth pseudo-continuum with an iteratively sigma-clipped running median.

    Parameters
    ----------
    wavelength, flux : 1-D arrays (any order; sorted internally)
    good : boolean mask of pixels allowed in the continuum (e.g. mask==0 & ivar>0)
    window_A : full width of the running-median window in Angstrom
    sigma : clipping threshold in robust standard deviations (1.4826 * MAD)
    n_iter : maximum number of clipping iterations

    Returns
    -------
    continuum array on the same (original) ordering as the input; NaN only if
    no finite continuum can be estimated.
    """
    w = np.asarray(wavelength, dtype=float)
    f = np.asarray(flux, dtype=float)
    n = w.size
    if good is None:
        good = np.ones(n, dtype=bool)
    good = np.asarray(good, dtype=bool) & np.isfinite(f) & np.isfinite(w)
    if n == 0:
        return np.full(0, np.nan)
    if good.sum() < 10:
        return np.full(n, np.nan)

    order = np.argsort(w, kind="mergesort")
    ws, fs, gs = w[order], f[order], good[order]
    diffs = np.diff(ws[np.isfinite(ws)])
    dlam = float(np.median(diffs[diffs > 0])) if np.any(diffs > 0) else 1.0
    half = max(4, int(round(0.5 * window_A / dlam)))
    half = min(half, max(4, n // 4))

    valid = gs.copy()
    cont = np.full(n, np.nan)
    for _ in range(max(1, n_iter)):
        med = _sliding_median(fs, valid, half)
        finite = np.isfinite(med)
        if finite.sum() < 2:
            break
        # interpolate over gaps where the window had no valid pixels
        cont = np.interp(ws, ws[finite], med[finite]) if not finite.all() else med
        resid = fs - cont
        rv = resid[valid]
        if rv.size < 5:
            break
        center = float(np.median(rv))
        scale = 1.4826 * float(np.median(np.abs(rv - center)))
        if not np.isfinite(scale) or scale <= 0:
            scale = float(np.std(rv))
        if not np.isfinite(scale) or scale <= 0:
            break
        new_valid = gs & (np.abs(resid - center) <= sigma * scale)
        if new_valid.sum() < max(10, int(0.2 * gs.sum())):
            break
        if np.array_equal(new_valid, valid):
            break
        valid = new_valid

    out = np.full(n, np.nan)
    out[order] = cont
    return out


# =========================================================================== line analysis
def observed_wavelength(rest_wavelength_A: Any, z: float) -> Any:
    """Shift a rest-frame wavelength (A) to observed wavelength: lambda_obs = lambda_rest * (1 + z)."""
    return np.asarray(rest_wavelength_A, dtype=float) * (1.0 + float(z)) if not np.isscalar(rest_wavelength_A) \
        else float(rest_wavelength_A) * (1.0 + float(z))


def velocity_window(wavelength: np.ndarray, center_A: float, v_kms: float = 500.0) -> np.ndarray:
    """Boolean mask of pixels within +/- v_kms of center_A (relativistic-free Doppler approximation)."""
    w = np.asarray(wavelength, dtype=float)
    return np.abs(C_KMS * (w - center_A) / center_A) <= v_kms


def estimate_fwhm_kms(wavelength: np.ndarray, residual: np.ndarray, good: np.ndarray, center_A: float, *,
                      v_search_kms: float = 6000.0, smooth_pix: int = 3) -> float | None:
    """Rough FWHM (km/s) of an emission line above the continuum, or None if no positive peak."""
    w = np.asarray(wavelength, dtype=float)
    r = np.asarray(residual, dtype=float)
    g = np.asarray(good, dtype=bool) & np.isfinite(r)
    sel = g & (np.abs(C_KMS * (w - center_A) / center_A) <= v_search_kms)
    if sel.sum() < 7:
        return None
    dv = C_KMS * (w[sel] - center_A) / center_A
    y = r[sel]
    order = np.argsort(dv)
    dv, y = dv[order], y[order]
    k = max(1, int(smooth_pix))
    if y.size >= k:
        kernel = np.ones(k) / k
        ys = np.convolve(np.pad(y, (k // 2, k - 1 - k // 2), mode="edge"), kernel, mode="valid")
    else:
        ys = y
    ip = int(np.argmax(ys))
    peak = float(ys[ip])
    if peak <= 0 or ip == 0 or ip == ys.size - 1:
        return None
    half = peak / 2.0

    def _cross(i_in: int, i_out: int) -> float:
        # linear interpolation between ys[i_in] >= half and ys[i_out] < half
        y0, y1 = float(ys[i_in]), float(ys[i_out])
        if y0 == y1:
            return float(dv[i_out])
        frac = (y0 - half) / (y0 - y1)
        return float(dv[i_in] + frac * (dv[i_out] - dv[i_in]))

    left = None
    for i in range(ip, 0, -1):
        if ys[i - 1] < half:
            left = _cross(i, i - 1)
            break
    right = None
    for i in range(ip, ys.size - 1):
        if ys[i + 1] < half:
            right = _cross(i, i + 1)
            break
    if left is None or right is None or right <= left:
        return None
    return float(right - left)


def measure_line(wavelength: np.ndarray, flux: np.ndarray, ivar: np.ndarray, good: np.ndarray,
                 continuum: np.ndarray, center_A: float, *, v_kms: float = 500.0,
                 name: str | None = None, rest_A: float | None = None, kind: str = "emission",
                 with_fwhm: bool = False) -> dict[str, Any]:
    """Measure a line's significance in a +/- v_kms window around center_A.

    The significance is an inverse-variance matched filter with flat signal
    weights over the velocity window:
        SNR = sum(ivar * resid) / sqrt(sum(ivar)),   resid = flux - continuum
    so positive SNR means emission and negative SNR means absorption.

    The integrated line flux is the *unweighted* sum of the residual over the
    window times the local pixel width, ``sum(resid) * dlambda`` (1e-17
    erg/s/cm2 for DESI coadd fluxes), with error
    ``sqrt(sum(1/ivar)) * dlambda``.  Inverse-variance weighting is deliberately
    not used for the flux: in DESI coadds the inverse variance is much larger in
    the faint continuum than at the peak of a bright line, so an ivar-weighted
    mean would strongly bias the integrated flux low.  ``amplitude`` is the mean
    residual over the window (line_flux / window width in Angstrom).
    """
    w = np.asarray(wavelength, dtype=float)
    f = np.asarray(flux, dtype=float)
    iv = np.asarray(ivar, dtype=float)
    g = np.asarray(good, dtype=bool)
    c = np.asarray(continuum, dtype=float)
    finite_w = w[np.isfinite(w)]
    wmin = float(finite_w.min()) if finite_w.size else float("nan")
    wmax = float(finite_w.max()) if finite_w.size else float("nan")
    in_range = bool(np.isfinite(wmin) and wmin <= center_A <= wmax)
    base: dict[str, Any] = {
        "name": name, "rest_A": rest_A, "obs_A": float(center_A), "kind": kind,
        "in_range": in_range, "n_pix": 0, "coverage_fraction": 0.0,
        "snr": None, "amplitude": None, "amplitude_err": None,
        "line_flux": None, "line_flux_err": None, "cont_local": None, "ew_A": None,
        "fwhm_kms": None, "status": "outside_coverage",
    }
    if not in_range:
        return base
    win = velocity_window(w, center_A, v_kms) & g & np.isfinite(f) & np.isfinite(iv) & (iv > 0) & np.isfinite(c)
    n_pix = int(win.sum())
    # expected number of pixels in the window from the local pixel spacing
    diffs = np.diff(np.sort(finite_w))
    diffs = diffs[diffs > 0]
    dlam = float(np.median(diffs)) if diffs.size else 1.0
    expected = max(1.0, (2.0 * v_kms / C_KMS) * center_A / dlam)
    base["n_pix"] = n_pix
    base["coverage_fraction"] = float(min(1.0, n_pix / expected))
    if n_pix == 0:
        base["status"] = "no_good_pixels"
        return base
    resid = f - c
    wt = iv[win]
    r = resid[win]
    sum_w = float(wt.sum())
    snr = float(np.sum(wt * r)) / np.sqrt(sum_w)
    # local pixel width in Angstrom (pixels in the window are contiguous in wavelength)
    w_win = w[win]
    dlam_local = float(np.median(np.diff(np.sort(w_win)))) if n_pix > 1 else dlam
    if not np.isfinite(dlam_local) or dlam_local <= 0:
        dlam_local = dlam
    width_A = float(n_pix * dlam_local)
    line_flux = float(np.sum(r) * dlam_local)
    line_flux_err = float(np.sqrt(np.sum(1.0 / wt)) * dlam_local)
    amp = line_flux / width_A if width_A > 0 else 0.0
    amp_err = line_flux_err / width_A if width_A > 0 else 0.0
    cont_local = float(np.median(c[win]))
    base.update({
        "snr": snr,
        "amplitude": float(amp),
        "amplitude_err": float(amp_err),
        "line_flux": line_flux,
        "line_flux_err": line_flux_err,
        "cont_local": cont_local,
        "ew_A": float(line_flux / cont_local) if cont_local not in (0.0,) and np.isfinite(cont_local) else None,
        "status": "measured",
    })
    if with_fwhm:
        base["fwhm_kms"] = estimate_fwhm_kms(w, resid, g, center_A)
    return base


def analyze_emission_lines(wavelength: np.ndarray, flux: np.ndarray, ivar: np.ndarray, good: np.ndarray,
                           continuum: np.ndarray, z: float, *, v_kms: float = 500.0,
                           lines: list[tuple[str, float]] | None = None) -> list[dict[str, Any]]:
    """Measure every standard emission line at its observed wavelength (1+z)*lambda_rest."""
    lines = lines or EMISSION_LINES
    out = []
    for name, rest in lines:
        obs = observed_wavelength(rest, z)
        res = measure_line(wavelength, flux, ivar, good, continuum, obs, v_kms=v_kms, name=name, rest_A=rest,
                           kind="emission", with_fwhm=True)
        out.append(res)
    return out


def analyze_absorption_lines(wavelength: np.ndarray, flux: np.ndarray, ivar: np.ndarray, good: np.ndarray,
                             continuum: np.ndarray, z: float, *, v_kms: float = 500.0,
                             lines: list[tuple[str, float]] | None = None) -> list[dict[str, Any]]:
    """Measure stellar absorption features at their observed wavelengths (1+z)*lambda_rest.

    Adds ``depth_snr`` (= -snr, positive for absorption) and ``depth_fraction``
    (= -amplitude / local continuum, positive for absorption) to each result.
    """
    lines = lines or ABSORPTION_LINES
    out = []
    for name, rest in lines:
        obs = observed_wavelength(rest, z)
        res = measure_line(wavelength, flux, ivar, good, continuum, obs, v_kms=v_kms, name=name, rest_A=rest,
                           kind="absorption", with_fwhm=False)
        if res["snr"] is not None:
            res["depth_snr"] = float(-res["snr"])
            res["depth_fraction"] = float(-res["amplitude"] / res["cont_local"]) if res["cont_local"] else None
        else:
            res["depth_snr"] = None
            res["depth_fraction"] = None
        out.append(res)
    return out


# =========================================================================== radial velocity
def measure_radial_velocity(wavelength: np.ndarray, flux: np.ndarray, ivar: np.ndarray, good: np.ndarray,
                            continuum: np.ndarray, *, lines: list[tuple[str, float]] | None = None,
                            v_min: float = -400.0, v_max: float = 400.0, dv: float = 5.0,
                            sigma_kms: float = 60.0) -> dict[str, Any]:
    """Estimate a stellar radial velocity by matched-filter cross-correlation of absorption lines.

    For each trial velocity v the model absorption template is a sum of
    Gaussians (width sigma_kms in velocity space) centred on
    ``lambda_rest * (1 + v/c)`` for every absorption line inside the spectral
    coverage.  The data are ``y = 1 - flux/continuum`` (positive for absorption)
    with weights ``ivar * continuum^2`` so that ``weight * y`` has unit variance.
    The velocity with the largest matched-filter SNR is returned, refined by a
    parabola through the peak and its two neighbours.  The uncertainty is the
    Fisher error of the template amplitude with respect to velocity.
    """
    lines = lines or ABSORPTION_LINES
    w = np.asarray(wavelength, dtype=float)
    f = np.asarray(flux, dtype=float)
    iv = np.asarray(ivar, dtype=float)
    g = np.asarray(good, dtype=bool)
    c = np.asarray(continuum, dtype=float)
    sel = g & np.isfinite(w) & np.isfinite(f) & np.isfinite(iv) & (iv > 0) & np.isfinite(c) & (c > 0)
    out: dict[str, Any] = {"rv_kms": None, "rv_err_kms": None, "peak_score": None, "n_lines_used": 0,
                           "lines_used": [], "z_rv": None, "v_grid": [v_min, v_max, dv]}
    if sel.sum() < 50:
        return out
    ws, fs, ivs, cs = w[sel], f[sel], iv[sel], c[sel]
    order = np.argsort(ws)
    ws, fs, ivs, cs = ws[order], fs[order], ivs[order], cs[order]
    y = 1.0 - fs / cs
    wgt = ivs * cs ** 2
    wmin, wmax = float(ws[0]), float(ws[-1])
    # Only use lines that are comfortably inside the coverage for all trial velocities.
    max_shift = 1.0 + (max(abs(v_min), abs(v_max)) + 5.0 * sigma_kms) / C_KMS
    used = [(n, r) for n, r in lines if wmin <= r <= wmax / max_shift and wmax >= r * (1.0 - 500.0 / C_KMS)]
    used = [(n, r) for n, r in used if r * max_shift <= wmax and r * (1.0 - 400.0 / C_KMS) >= wmin]
    if not used:
        return out
    out["n_lines_used"] = len(used)
    out["lines_used"] = [n for n, _ in used]

    def _template(v_kms: float) -> np.ndarray:
        t = np.zeros_like(ws)
        for _, rest in used:
            obs = rest * (1.0 + v_kms / C_KMS)
            sig_lam = rest * sigma_kms / C_KMS
            t += np.exp(-0.5 * ((ws - obs) / sig_lam) ** 2)
        return t

    grid = np.arange(v_min, v_max + 0.5 * dv, dv)
    scores = np.empty(grid.size)
    wy = wgt * y
    for i, v in enumerate(grid):
        t = _template(float(v))
        denom = np.sqrt(np.sum(wgt * t * t))
        scores[i] = np.sum(wy * t) / denom if denom > 0 else 0.0
    ibest = int(np.argmax(scores))
    best_v = float(grid[ibest])
    best_s = float(scores[ibest])
    if 0 < ibest < grid.size - 1:
        y0, y1, y2 = scores[ibest - 1], scores[ibest], scores[ibest + 1]
        denom = (y0 - 2.0 * y1 + y2)
        if denom != 0:
            delta = 0.5 * (y0 - y2) / denom
            if abs(delta) <= 1.0:
                best_v = float(grid[ibest] + delta * dv)
    # Fisher uncertainty on v from the template derivative
    h = max(1.0, dv / 2.0)
    dt = (_template(best_v + h) - _template(best_v - h)) / (2.0 * h)
    fisher = float(np.sum(wgt * dt * dt))
    rv_err = float(1.0 / np.sqrt(fisher)) if fisher > 0 else None
    out.update({
        "rv_kms": best_v,
        "rv_err_kms": rv_err,
        "peak_score": best_s,
        "z_rv": best_v / C_KMS,
    })
    return out


# =========================================================================== classification sanity
def sanity_check_classification(spectype: str, z: float, emission_lines: list[dict[str, Any]],
                                absorption_lines: list[dict[str, Any]] | None = None, *,
                                radial_velocity: dict[str, Any] | None = None,
                                snr_threshold: float = 5.0) -> dict[str, Any]:
    """Compare the observed line content with the Redrock SPECTYPE and redshift.

    This is a *sanity check*, not a re-fit: it asks whether the expected lines
    for the claimed spectral type are present at the claimed redshift, and
    whether lines of another class dominate.
    """
    spec = str(spectype).strip().upper()
    em_in = [l for l in emission_lines if l.get("in_range") and l.get("snr") is not None]
    em_det = [l for l in em_in if float(l["snr"]) >= snr_threshold]
    em_strong_abs = [l for l in em_in if float(l["snr"]) <= -snr_threshold]
    max_em_snr = max((float(l["snr"]) for l in em_in), default=None)
    em_outside = [l["name"] for l in emission_lines if not l.get("in_range")]
    abs_in = [l for l in (absorption_lines or []) if l.get("in_range") and l.get("depth_snr") is not None]
    abs_det = [l for l in abs_in if float(l["depth_snr"]) >= snr_threshold]
    max_abs_snr = max((float(l["depth_snr"]) for l in abs_in), default=None)

    def _row(l: dict[str, Any], key: str = "snr") -> dict[str, Any]:
        return {"name": l["name"], "obs_A": round(float(l["obs_A"]), 2), "snr": round(float(l[key]), 2),
                "line_flux": l.get("line_flux"), "fwhm_kms": l.get("fwhm_kms")}

    checks: list[dict[str, str]] = []
    notes: list[str] = []
    verdict = "inconclusive"

    if spec == "QSO":
        diag_det = [l for l in em_det if l["name"] in QSO_DIAGNOSTIC_LINES]
        diag_in = [l for l in em_in if l["name"] in QSO_DIAGNOSTIC_LINES]
        broad = [l for l in diag_det if l.get("fwhm_kms") is not None and float(l["fwhm_kms"]) >= 1000.0]
        checks.append({
            "check": "Broad UV/optical QSO lines (Ly-alpha, C IV, C III], Mg II) in coverage",
            "value": ", ".join(f"{l['name']} SNR={float(l['snr']):.1f}" for l in diag_in) or "none in coverage",
            "verdict": "detected" if diag_det else "not detected",
        })
        if diag_in:
            checks.append({
                "check": "Line width of detected QSO diagnostic lines (broad-line test)",
                "value": ", ".join(f"{l['name']} FWHM~{float(l['fwhm_kms']):.0f} km/s"
                                   for l in diag_det if l.get("fwhm_kms") is not None) or "no FWHM measured",
                "verdict": "broad (>=1000 km/s)" if broad else "narrow or unresolved in this crude estimate",
            })
        if diag_det:
            verdict = "consistent"
            fwhms = [float(l["fwhm_kms"]) for l in diag_det if l.get("fwhm_kms") is not None]
            notes.append(f"{len(diag_det)} QSO diagnostic line(s) detected at the Redrock redshift "
                         f"({', '.join(l['name'] for l in diag_det)})"
                         + (f"; the broadest measured line width is FWHM ~{max(fwhms):.0f} km/s." if fwhms else "."))
        elif em_det:
            verdict = "partially consistent"
            notes.append("Emission lines detected at the Redrock redshift, but none of the broad QSO diagnostics "
                         f"({', '.join(sorted(QSO_DIAGNOSTIC_LINES))}) are significantly detected; could be a "
                         "narrow-line AGN/galaxy or a weak-line QSO.")
        elif em_in:
            verdict = "inconsistent"
            notes.append("No significant emission line is detected at the Redrock redshift in the DESI coverage, "
                         "which is unexpected for a QSO with strong rest-frame UV lines in range.")
        else:
            verdict = "inconclusive"
            notes.append("No QSO diagnostic line falls inside the DESI wavelength coverage at this redshift.")
        if abs_det:
            checks.append({
                "check": "Stellar absorption features",
                "value": ", ".join(f"{l['name']} depth SNR={float(l['depth_snr']):.1f}" for l in abs_det),
                "verdict": "absorption present (host-galaxy starlight or misclassification?)",
            })

    elif spec == "GALAXY":
        diag_det = [l for l in em_det if l["name"] in GALAXY_DIAGNOSTIC_LINES]
        diag_in = [l for l in em_in if l["name"] in GALAXY_DIAGNOSTIC_LINES]
        checks.append({
            "check": "Nebular emission lines ([O II], H-beta, [O III], H-alpha) in coverage",
            "value": ", ".join(f"{l['name']} SNR={float(l['snr']):.1f}" for l in diag_in) or "none in coverage",
            "verdict": "detected" if diag_det else "not detected",
        })
        if em_det:
            verdict = "consistent"
            notes.append(f"{len(em_det)} emission line(s) detected at the Redrock redshift "
                         f"({', '.join(l['name'] for l in em_det)}).")
        elif em_in:
            verdict = "inconclusive"
            notes.append("No emission line reaches SNR>=5 at the Redrock redshift; this is consistent with a "
                         "passive/weak-line galaxy but does not independently confirm the redshift.")
        else:
            verdict = "inconclusive"
            notes.append("No diagnostic emission line falls inside the DESI wavelength coverage at this redshift.")
        # line-ratio diagnostic when the key lines are measured
        by_name = {l["name"]: l for l in em_in}
        if "H-alpha 6565" in by_name and "[N II] 6585" in by_name and by_name["H-alpha 6565"]["line_flux"]:
            ha = float(by_name["H-alpha 6565"]["line_flux"])
            nii = float(by_name["[N II] 6585"]["line_flux"])
            oiii = float(by_name["[O III] 5008"]["line_flux"]) if "[O III] 5008" in by_name and by_name["[O III] 5008"]["line_flux"] is not None else None
            hb = float(by_name["H-beta 4863"]["line_flux"]) if "H-beta 4863" in by_name and by_name["H-beta 4863"]["line_flux"] is not None else None
            if ha != 0:
                ratio_nii_ha = nii / ha
                ratio_oiii_hb = (oiii / hb) if (oiii is not None and hb not in (None, 0)) else None
                checks.append({
                    "check": "Line ratios [N II]/H-alpha and [O III]/H-beta (BPT-style, integrated over +/-500 km/s)",
                    "value": f"[N II]/H-alpha = {ratio_nii_ha:.2f}" + (f", [O III]/H-beta = {ratio_oiii_hb:.2f}" if ratio_oiii_hb is not None else ""),
                    "verdict": "star-forming-like (low [N II]/H-alpha)" if ratio_nii_ha < 0.6 else "AGN/composite-like (high [N II]/H-alpha)",
                })

    elif spec == "STAR":
        checks.append({
            "check": "Stellar absorption features (Ca II H&K, G band, Mg I, Na D) in coverage",
            "value": ", ".join(f"{l['name']} depth SNR={float(l['depth_snr']):.1f}" for l in abs_in) or "none in coverage",
            "verdict": "detected" if abs_det else "not detected",
        })
        checks.append({
            "check": "Strong nebular emission lines at the star's redshift",
            "value": (", ".join(f"{l['name']} SNR={float(l['snr']):.1f}" for l in em_det) if em_det
                      else f"none (max emission SNR = {max_em_snr:.1f})" if max_em_snr is not None else "no lines in coverage"),
            "verdict": "no strong emission" if not em_det else "emission present",
        })
        checks.append({
            "check": "Redshift consistent with a Galactic star (|z| < 0.005)",
            "value": f"z = {float(z):+.6f}",
            "verdict": "consistent" if abs(float(z)) < 0.005 else "unexpectedly large redshift for a star",
        })
        if radial_velocity and radial_velocity.get("rv_kms") is not None:
            rv = float(radial_velocity["rv_kms"])
            err = radial_velocity.get("rv_err_kms")
            z_rv = rv / C_KMS
            checks.append({
                "check": "Radial velocity from absorption-line matched filter vs Redrock z",
                "value": f"RV = {rv:+.1f}" + (f" +/- {err:.1f}" if err else "") + f" km/s (z_RV = {z_rv:+.6f}) vs z_Redrock = {float(z):+.6f}",
                "verdict": "consistent" if abs(float(z) - z_rv) <= 0.0015 else "tension (>450 km/s)",
            })
            if abs(float(z) - z_rv) > 0.0015:
                notes.append(f"Redrock z implies {float(z) * C_KMS:+.0f} km/s while the absorption-line RV is {rv:+.0f} km/s.")
        if abs_det and not em_det:
            verdict = "consistent"
            notes.append(f"{len(abs_det)} absorption feature(s) detected at z~0 with no significant emission lines, "
                         "as expected for a star.")
        elif abs_det and em_det:
            verdict = "partially consistent"
            notes.append("Absorption features are present but strong emission lines are also detected; possible "
                         "chromospheric/active star, emission-line object or composite spectrum.")
        elif em_det:
            verdict = "inconsistent"
            notes.append("Strong emission lines detected with no significant stellar absorption; the spectrum looks "
                         "more like an emission-line galaxy/QSO than a plain star.")
        else:
            verdict = "inconclusive"
            notes.append("Neither absorption features nor emission lines reach the detection threshold.")
    else:
        notes.append(f"Unrecognised SPECTYPE {spectype!r}; no sanity-check rules applied.")
        checks.append({"check": "SPECTYPE recognised", "value": str(spectype), "verdict": "unknown"})

    return {
        "spectype": spec,
        "z": float(z),
        "verdict": verdict,
        "snr_threshold": float(snr_threshold),
        "n_emission_in_coverage": len(em_in),
        "n_emission_detected": len(em_det),
        "emission_detected": [_row(l) for l in em_det],
        "emission_outside_coverage": em_outside,
        "max_emission_snr": max_em_snr,
        "strong_absorption_in_emission_windows": [_row(l) for l in em_strong_abs],
        "n_absorption_in_coverage": len(abs_in),
        "n_absorption_detected": len(abs_det),
        "absorption_detected": [_row(l, "depth_snr") for l in abs_det],
        "max_absorption_depth_snr": max_abs_snr,
        "checks": checks,
        "notes": " ".join(notes),
    }


# =========================================================================== spectrum statistics / CSV
def spectrum_stats(wavelength: np.ndarray, flux: np.ndarray, ivar: np.ndarray, good: np.ndarray,
                   camera: np.ndarray | None = None) -> dict[str, Any]:
    """Basic coverage / quality statistics of a combined spectrum."""
    w = np.asarray(wavelength, dtype=float)
    g = np.asarray(good, dtype=bool)
    out: dict[str, Any] = {
        "n_pixels": int(w.size),
        "n_good": int(g.sum()),
        "n_bad": int((~g).sum()),
        "wavelength_min_A": float(np.nanmin(w)) if w.size else None,
        "wavelength_max_A": float(np.nanmax(w)) if w.size else None,
        "good_fraction": float(g.mean()) if w.size else 0.0,
    }
    if camera is not None:
        cam = np.asarray(camera)
        out["per_camera"] = {
            c: {"n_pixels": int((cam == c).sum()), "n_good": int(((cam == c) & g).sum()),
                "wavelength_min_A": float(np.nanmin(w[cam == c])) if (cam == c).any() else None,
                "wavelength_max_A": float(np.nanmax(w[cam == c])) if (cam == c).any() else None}
            for c in CAMERAS if (cam == c).any()
        }
    return out


def spectrum_to_csv(wavelength: np.ndarray, flux: np.ndarray, ivar: np.ndarray, mask: np.ndarray,
                    camera: np.ndarray, targetid: int | str) -> bytes:
    """Serialise a combined spectrum to CSV bytes (wavelength_A, flux, ivar, mask, camera, TARGETID)."""
    w = np.asarray(wavelength, dtype=float)
    f = np.asarray(flux, dtype=float)
    iv = np.asarray(ivar, dtype=float)
    m = np.asarray(mask)
    cam = np.asarray(camera)
    lines = ["wavelength_A,flux,ivar,mask,camera,TARGETID"]
    for i in range(w.size):
        lines.append(f"{w[i]:.6f},{f[i]:.8g},{iv[i]:.8g},{int(m[i])},{cam[i]},{int(targetid)}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def spectrum_from_csv(content: bytes) -> dict[str, Any]:
    """Parse CSV bytes produced by :func:`spectrum_to_csv` back into arrays (for tests/plots)."""
    text = content.decode("utf-8") if isinstance(content, (bytes, bytearray)) else str(content)
    rows = [ln.split(",") for ln in text.strip().splitlines()[1:] if ln.strip()]
    w = np.array([float(r[0]) for r in rows])
    f = np.array([float(r[1]) for r in rows])
    iv = np.array([float(r[2]) for r in rows])
    m = np.array([int(r[3]) for r in rows])
    cam = np.array([r[4] for r in rows])
    tid = int(rows[0][5]) if rows else None
    return {"wavelength": w, "flux": f, "ivar": iv, "mask": m, "camera": cam, "targetid": tid}


# =========================================================================== plotting
def make_spectrum_plot(path: Any, spectra: list[dict[str, Any]], *, title: str | None = None) -> None:
    """Plot flux vs observed wavelength with continuum and expected line positions.

    ``spectra`` is a list of dicts with keys:
        targetid, spectype, z, zerr, wavelength, flux, continuum, good,
        emission (list of measure_line results), absorption (optional list),
        verdict, label (optional).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = max(1, len(spectra))
    fig, axes = plt.subplots(n, 1, figsize=(15.0, 4.3 * n), squeeze=False)
    fig.suptitle(title or "DESI DR1 spectra: Redrock redshift/type verification", fontsize=12.5, y=0.995)
    for k, sp in enumerate(spectra):
        ax = axes[k, 0]
        w = np.asarray(sp["wavelength"], dtype=float)
        f = np.asarray(sp["flux"], dtype=float)
        c = np.asarray(sp["continuum"], dtype=float)
        g = np.asarray(sp["good"], dtype=bool)
        em = sp.get("emission") or []
        ab = sp.get("absorption") or []
        if (~g).any():
            ax.plot(w[~g], f[~g], ".", ms=2.0, color="#c8c8c8", alpha=0.7, label="masked/bad pixel")
        ax.plot(w[g], f[g], "-", lw=0.75, color="#3d5a80", alpha=0.85, label="flux (B+R+Z)")
        ax.plot(w, c, "-", lw=1.3, color="#e07a1f", alpha=0.95, label="continuum (clipped running median)")
        y_good = f[g & np.isfinite(f)]
        if y_good.size > 10:
            lo, hi = np.percentile(y_good, [0.5, 99.5])
            span = max(hi - lo, 1e-6)
            ylo, yhi = lo - 0.12 * span, hi + 0.30 * span
            ax.set_ylim(ylo, yhi)
        else:
            ylo, yhi = ax.get_ylim()
        for ln in em:
            if not ln.get("in_range"):
                continue
            x = float(ln["obs_A"])
            snr = ln.get("snr")
            det = snr is not None and float(snr) >= 5.0
            # in a stellar panel the Balmer lines are shown as absorption features below;
            # skip their duplicate (negative-SNR) emission markers
            if ab and snr is not None and float(snr) <= -5.0:
                continue
            ax.axvline(x, color="#c1121f" if det else "#9a8c98", ls="--", lw=1.0 if det else 0.7, alpha=0.85)
            label = ln["name"].replace(" 1216", "").replace(" 1549", "").replace(" 1909", "").replace(" 2798", "")
            label = label.replace(" 3727", "").replace(" 4102", "").replace(" 4342", "").replace(" 4863", "")
            label = label.replace(" 4960", "").replace(" 5008", "").replace(" 6565", "").replace(" 6585", "")
            label = label.replace(" 6718", "").replace(" 6733", "")
            if snr is not None:
                label = f"{label}\n{float(snr):+.0f}σ"
            ax.text(x, yhi - 0.02 * (yhi - ylo), label, rotation=90, ha="center", va="top", fontsize=6.6,
                    color="#9d0208" if det else "#6c757d", clip_on=True)
        for ln in ab:
            if not ln.get("in_range"):
                continue
            x = float(ln["obs_A"])
            dsnr = ln.get("depth_snr")
            det = dsnr is not None and float(dsnr) >= 5.0
            ax.axvline(x, color="#2a9d8f" if det else "#8ab8b0", ls=":", lw=1.1 if det else 0.7, alpha=0.9)
            label = ln["name"].replace(" 3934", "").replace(" 3969", "").replace(" 4304", "").replace(" 4863", "")
            label = label.replace(" 5175", "").replace(" 5892", "").replace(" 6565", "").replace(" 8542", "").replace(" 8662", "")
            if dsnr is not None:
                label = f"{label}\n{float(dsnr):+.0f}σ"
            ax.text(x, ylo + 0.02 * (yhi - ylo), label, rotation=90, ha="center", va="bottom", fontsize=6.6,
                    color="#1b7a6e" if det else "#6c757d", clip_on=True)
        ax.set_xlim(3600.0, 9824.0)
        ax.set_xlabel("Observed wavelength (Å)")
        ax.set_ylabel("Flux (10$^{-17}$ erg s$^{-1}$ cm$^{-2}$ Å$^{-1}$)")
        zerr = sp.get("zerr")
        ztxt = f"{float(sp['z']):.4f}" + (f" ± {float(zerr):.4g}" if zerr is not None else "")
        head = sp.get("label") or f"TARGETID {sp['targetid']}"
        ax.set_title(f"{head} · Redrock {sp['spectype']} · z = {ztxt} · line check: {sp.get('verdict', 'n/a')}",
                     fontsize=10.5, loc="left")
        ax.legend(loc="upper right", fontsize=7.2, framealpha=0.85)
        ax.grid(alpha=0.15)
    fig.tight_layout(rect=(0, 0, 1, 0.985 if n > 1 else 0.97))
    fig.savefig(path, dpi=130)
    plt.close(fig)
