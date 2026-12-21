"""JWST WASP-39 b transmission-spectrum pipeline: pure numerical/parsing functions.

No network, no logging here: everything operates on strings/arrays so it can be
unit-tested with synthetic spectra and reused by ``run.py`` (which handles the
archive queries, evidence, logging and reporting).

Conventions
-----------
* Wavelengths are in microns (um).
* Transit depths are absolute ``(Rp/Rs)^2`` (not ppm, not percent), matching the
  Zenodo 6959427 README.  A helper converts to ppm by multiplying by 1e6.
* Band metrics compare an inverse-variance weighted mean depth inside a band
  with the inverse-variance weighted mean of two adjacent continuum windows.
"""
from __future__ import annotations

import io
import re
import zipfile
from typing import Any

import numpy as np

# --------------------------------------------------------------------------- defaults
CO2_BAND = (4.20, 4.40)          # micron: CO2 fundamental asymmetric stretch
CO2_BLUE_CONT = (3.90, 4.10)     # blue continuum window
CO2_RED_CONT = (4.50, 4.70)      # red continuum window
CO2_FIT_WINDOW = (3.70, 4.90)    # model-comparison window around the CO2 band
FULL_WINDOW = (3.00, 5.60)       # full PRISM range on the FIREFLY grid

# Negative control bands (both fully covered by every reduction)
CONTROL_LONG_BAND = (4.95, 5.15)
CONTROL_LONG_BLUE = (4.75, 4.90)
CONTROL_LONG_RED = (5.18, 5.28)
CONTROL_FLAT_BAND = (3.50, 3.70)
CONTROL_FLAT_BLUE = (3.30, 3.45)
CONTROL_FLAT_RED = (3.75, 3.90)


# --------------------------------------------------------------------------- parsing helpers
def _split_tokens(line: str) -> list[str]:
    return line.split("\t") if "\t" in line else line.split()


def _all_floats(tokens: list[str]) -> bool:
    if not tokens:
        return False
    try:
        for t in tokens:
            float(t)
        return True
    except ValueError:
        return False


def _parse_float_rows(text: str) -> tuple[list[str], list[list[float]], list[str]]:
    """Split a text table into (comment_lines, numeric_rows, header_tokens).

    Lines starting with '#' are comments (and may carry column names, as in the
    TIBERIUS file).  The first non-comment line that is not purely numeric is
    taken as the column header.
    """
    comments: list[str] = []
    rows: list[list[float]] = []
    header: list[str] = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("#"):
            comments.append(s)
            continue
        tokens = _split_tokens(s)
        if _all_floats(tokens):
            rows.append([float(t) for t in tokens])
        elif not header:
            header = tokens
    return comments, rows, header


# --------------------------------------------------------------------------- spectrum parsing
def parse_reduction(text: str, name: str = "") -> dict[str, Any]:
    """Parse one published transmission-spectrum reduction.

    Supports the four formats present in Zenodo 6959427:
      * EUREKA  : ECSV-style header (comments + column names), columns
                  wavelength, bin_width, tr_depth, tr_depth_errneg/errpos, ...
      * FIREFLY : whitespace table, header wv_center transit_depth wv_wdth tran_unc
      * TIBERIUS: comment header, columns wavelength, (Rp/Rs)^2, sigma, bad-pixel flag
      * TSHIRT  : tab-separated table, header wave / depth / depth err

    Returns a dict with ``wavelength``, ``depth``, ``err`` (all absolute
    (Rp/Rs)^2, microns), the kept-point count, coverage, bad-pixel count and the
    detected format.
    """
    comments, rows, header = _parse_float_rows(text)
    if not rows:
        raise ValueError(f"{name or 'spectrum'}: no numeric rows found")
    ncols = max(len(r) for r in rows)
    # keep only rectangular rows
    rows = [r for r in rows if len(r) == ncols]
    arr = np.asarray(rows, dtype=float)
    names = [h.strip().lower() for h in header]
    comment_text = " ".join(comments).lower()

    fmt = "unknown"
    bad_col: int | None = None
    width_col: int | None = None
    wave = arr[:, 0]
    if names and "tr_depth" in names:
        fmt = "eureka_ecsv"
        wave = arr[:, names.index("wavelength")] if "wavelength" in names else arr[:, 0]
        depth = arr[:, names.index("tr_depth")]
        if "tr_depth_errneg" in names and "tr_depth_errpos" in names:
            en = arr[:, names.index("tr_depth_errneg")]
            ep = arr[:, names.index("tr_depth_errpos")]
            err = 0.5 * (en + ep)          # symmetrise the asymmetric ECSV errors
        else:
            err = arr[:, 2]
        if "bin_width" in names:
            width_col = names.index("bin_width")
    elif names and ("wv_center" in names or "transit_depth" in names):
        fmt = "firefly"
        wave = arr[:, names.index("wv_center")] if "wv_center" in names else arr[:, 0]
        depth = arr[:, names.index("transit_depth")] if "transit_depth" in names else arr[:, 1]
        err_col = next((i for i, n in enumerate(names) if "unc" in n or "err" in n), 3)
        err = arr[:, err_col]
        if "wv_wdth" in names:
            width_col = names.index("wv_wdth")
    elif names and names[0] in ("wave", "wavelength", "wl"):
        fmt = "tshirt" if ncols == 3 else "column_table"
        depth = arr[:, 1]
        err = arr[:, 2]
    else:
        # headerless (comment-only header), e.g. TIBERIUS
        depth = arr[:, 1]
        err = arr[:, 2]
        if ncols >= 4 and ("bad pixel" in comment_text or "bad_pixel" in comment_text or "flag" in comment_text):
            fmt = "tiberius"
            bad_col = 3
        else:
            fmt = "whitespace_3col"

    n_rows = int(arr.shape[0])
    good = np.isfinite(wave) & np.isfinite(depth) & np.isfinite(err) & (err > 0)
    n_nonfinite = int((~good).sum())
    wave, depth, err = wave[good], depth[good], err[good]
    width = arr[good, width_col] if width_col is not None else None
    n_bad = 0
    if bad_col is not None:
        bad = arr[good, bad_col] != 0
        n_bad = int(bad.sum())
        wave, depth, err = wave[~bad], depth[~bad], err[~bad]
        if width is not None:
            width = width[~bad]

    order = np.argsort(wave)
    wave, depth, err = wave[order], depth[order], err[order]
    if width is not None:
        width = width[order]
    if wave.size == 0:
        raise ValueError(f"{name or 'spectrum'}: no valid points after cleaning")

    return {
        "name": name,
        "format": fmt,
        "wavelength": wave,
        "depth": depth,
        "err": err,
        "bin_width": width,
        "n_points": int(wave.size),
        "n_rows": n_rows,
        "n_bad_flagged": n_bad,
        "n_nonfinite_dropped": n_nonfinite,
        "wave_min": float(wave.min()),
        "wave_max": float(wave.max()),
        "columns": header,
        "comment_header": comments[:12],
    }


# --------------------------------------------------------------------------- model parsing
def parse_model(text: str, name: str = "") -> dict[str, Any]:
    """Parse a two-column model spectrum (wavelength [um], depth (Rp/Rs)^2).

    Comment lines (starting with '#') are kept in ``header_lines`` and scanned
    for metadata such as the published Chi_sq/N, the wavelength-unit label and
    the model description.
    """
    comments, rows, _ = _parse_float_rows(text)
    rows = [r for r in rows if len(r) >= 2]
    if not rows:
        raise ValueError(f"{name or 'model'}: no numeric rows found")
    arr = np.asarray([r[:2] for r in rows], dtype=float)
    good = np.isfinite(arr[:, 0]) & np.isfinite(arr[:, 1])
    arr = arr[good]
    order = np.argsort(arr[:, 0])
    wave, depth = arr[order, 0], arr[order, 1]
    header_text = " ".join(comments)

    meta: dict[str, Any] = {}
    m = re.search(r"Chi_sq/N\s*=\s*([0-9.]+)", header_text)
    if m:
        meta["chi2_per_point"] = float(m.group(1))
    m = re.search(r"Chi_sq/\(N-#\)\s*=\s*([0-9.]+)", header_text)
    if m:
        meta["chi2_per_dof"] = float(m.group(1))
    m = re.search(r"Chi_square\s*\(per point\)\s*:\s*([0-9.]+)", header_text)
    if m:
        meta["chi2_per_point"] = float(m.group(1))
    m = re.search(r"Total chi\s*:\s*([0-9.]+)", header_text)
    if m:
        meta["total_chi2"] = float(m.group(1))
    if "wl [um]" in header_text.lower() or "wavelength (um)" in header_text.lower():
        meta["unit_label"] = "micron"
    elif "wavelength (angstrom)" in header_text.lower():
        meta["unit_label"] = "Angstrom (label only; values are on the micron grid)"
    if comments:
        meta["description"] = comments[0].lstrip("#").strip()

    return {
        "name": name,
        "wavelength": wave,
        "depth": depth,
        "n_points": int(wave.size),
        "wave_min": float(wave.min()),
        "wave_max": float(wave.max()),
        "header_lines": comments,
        "meta": meta,
    }


# --------------------------------------------------------------------------- zip handling
def zip_inventory(content: bytes) -> list[dict[str, Any]]:
    """List every entry in a zip archive, flagging macOS resource-fork junk."""
    out: list[dict[str, Any]] = []
    with zipfile.ZipFile(io.BytesIO(content)) as zf:
        for info in zf.infolist():
            name = info.filename
            base = name.rstrip("/").split("/")[-1]
            ignored = (
                info.is_dir()
                or name.startswith("__MACOSX/")
                or "/__MACOSX/" in name
                or base == ".DS_Store"
                or base.startswith("._")
            )
            out.append({"name": name, "size": int(info.file_size), "ignored": bool(ignored)})
    return out


def read_zenodo_zip(content: bytes, prefix: str = "ZENODO/") -> dict[str, bytes]:
    """Return {relative_path: bytes} for the real files in the Zenodo archive.

    Directory entries, ``__MACOSX/`` resource forks, ``._*`` AppleDouble files
    and ``.DS_Store`` files are ignored.  The leading ``ZENODO/`` prefix is
    stripped from the returned keys.
    """
    files: dict[str, bytes] = {}
    with zipfile.ZipFile(io.BytesIO(content)) as zf:
        for info in zf.infolist():
            name = info.filename
            if info.is_dir():
                continue
            base = name.split("/")[-1]
            if name.startswith("__MACOSX/") or "/__MACOSX/" in name or base == ".DS_Store" or base.startswith("._"):
                continue
            key = name[len(prefix):] if name.startswith(prefix) else name
            files[key] = zf.read(info)
    return files


# --------------------------------------------------------------------------- spectrum maths
def interpolate_spectrum(w_src: np.ndarray, y_src: np.ndarray, e_src: np.ndarray,
                         w_dst: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Linearly interpolate a spectrum (and its errors) onto ``w_dst``.

    Returns ``(y, e, valid)``; values outside the source wavelength range are
    NaN and ``valid`` is False there (no silent edge extrapolation).
    """
    w_src = np.asarray(w_src, float)
    y_src = np.asarray(y_src, float)
    e_src = np.asarray(e_src, float)
    w_dst = np.asarray(w_dst, float)
    order = np.argsort(w_src)
    w_src, y_src, e_src = w_src[order], y_src[order], e_src[order]
    valid = (w_dst >= w_src.min()) & (w_dst <= w_src.max())
    y = np.interp(w_dst, w_src, y_src)
    e = np.interp(w_dst, w_src, e_src)
    y = np.where(valid, y, np.nan)
    e = np.where(valid, e, np.nan)
    return y, e, valid


def combine_spectra(spectra: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
                    grid: np.ndarray) -> dict[str, Any]:
    """Inverse-variance weighted mean of several reductions on a common grid.

    Each reduction is interpolated onto ``grid`` (points outside its coverage
    are dropped).  Two uncertainties are returned:

    * ``err_formal``     -- sqrt(1 / sum(1/sigma_i^2)), the textbook error that
                            treats the reductions as independent measurements;
    * ``err_correlated`` -- the inverse-variance weighted mean of the individual
                            sigmas, i.e. no 1/sqrt(N) improvement.  The four
                            reductions analyse the *same* JWST observation, so
                            their noise is correlated and this is the honest,
                            conservative choice used for combined metrics.

    ``scatter`` is the standard deviation across reductions at each grid point
    and ``n_used`` the number of reductions covering that point.
    """
    names = list(spectra)
    grid = np.asarray(grid, float)
    Y = np.full((len(names), grid.size), np.nan)
    E = np.full((len(names), grid.size), np.nan)
    for i, name in enumerate(names):
        w, y, e = spectra[name]
        yi, ei, _ = interpolate_spectrum(w, y, e, grid)
        Y[i], E[i] = yi, ei
    valid = np.isfinite(Y) & np.isfinite(E) & (E > 0)
    W = np.where(valid, 1.0 / np.where(valid, E, 1.0) ** 2, 0.0)
    sumW = np.sum(W, axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        depth = np.sum(np.where(valid, W * Y, 0.0), axis=0) / sumW
        err_formal = np.sqrt(1.0 / sumW)
        err_correlated = np.sum(np.where(valid, W * E, 0.0), axis=0) / sumW
        scatter = np.full(grid.size, np.nan)
        for j in range(grid.size):
            vals = Y[valid[:, j], j]
            if vals.size >= 2:
                scatter[j] = float(np.std(vals, ddof=1))
    n_used = np.sum(valid, axis=0).astype(int)
    ok = sumW > 0
    depth = np.where(ok, depth, np.nan)
    err_formal = np.where(ok, err_formal, np.nan)
    err_correlated = np.where(ok, err_correlated, np.nan)
    return {
        "wavelength": grid,
        "depth": depth,
        "err_formal": err_formal,
        "err_correlated": err_correlated,
        "scatter": scatter,
        "n_used": n_used,
        "members": names,
    }


def band_mean(w: np.ndarray, y: np.ndarray, e: np.ndarray, lo: float, hi: float) -> tuple[float, float, int]:
    """Inverse-variance weighted mean depth inside [lo, hi] micron."""
    w = np.asarray(w, float)
    y = np.asarray(y, float)
    e = np.asarray(e, float)
    m = np.isfinite(w) & np.isfinite(y) & np.isfinite(e) & (e > 0) & (w >= lo) & (w <= hi)
    n = int(m.sum())
    if n == 0:
        raise ValueError(f"no valid data points in window {lo:.3f}-{hi:.3f} um")
    wt = 1.0 / e[m] ** 2
    mean = float(np.sum(wt * y[m]) / np.sum(wt))
    err = float(np.sqrt(1.0 / np.sum(wt)))
    return mean, err, n


def band_depth_metric(w: np.ndarray, y: np.ndarray, e: np.ndarray,
                      band: tuple[float, float] = CO2_BAND,
                      blue: tuple[float, float] = CO2_BLUE_CONT,
                      red: tuple[float, float] = CO2_RED_CONT) -> dict[str, Any]:
    """Band depth minus the weighted mean of two adjacent continuum windows.

    Delta = <depth>_band - <depth>_continuum, where the continuum is the
    inverse-variance weighted combination of the blue and red windows (weighted
    by their mean errors, NOT by number of points).  The uncertainty is the
    quadrature sum of the band and continuum errors.  Everything is returned in
    absolute (Rp/Rs)^2 and in ppm, with sigma = Delta / sigma_Delta.
    """
    b, be, nb = band_mean(w, y, e, *band)
    c1, c1e, n1 = band_mean(w, y, e, *blue)
    c2, c2e, n2 = band_mean(w, y, e, *red)
    w1, w2 = 1.0 / c1e ** 2, 1.0 / c2e ** 2
    cont = (w1 * c1 + w2 * c2) / (w1 + w2)
    cont_err = float(np.sqrt(1.0 / (w1 + w2)))
    delta = b - cont
    delta_err = float(np.sqrt(be ** 2 + cont_err ** 2))
    return {
        "band_window": list(band),
        "blue_window": list(blue),
        "red_window": list(red),
        "band_depth": b,
        "band_err": be,
        "n_band": nb,
        "blue_depth": c1,
        "blue_err": c1e,
        "n_blue": n1,
        "red_depth": c2,
        "red_err": c2e,
        "n_red": n2,
        "continuum_depth": float(cont),
        "continuum_err": cont_err,
        "delta": float(delta),
        "delta_err": delta_err,
        "delta_ppm": float(delta * 1e6),
        "delta_err_ppm": float(delta_err * 1e6),
        "band_depth_ppm": float(b * 1e6),
        "continuum_depth_ppm": float(cont * 1e6),
        "sigma": float(delta / delta_err) if delta_err > 0 else float("nan"),
        "n_points_used": int(nb + n1 + n2),
    }


# --------------------------------------------------------------------------- model comparison
def model_chi2(w_data: np.ndarray, y_data: np.ndarray, e_data: np.ndarray,
               w_model: np.ndarray, y_model: np.ndarray,
               window: tuple[float, float] | None = None, k: int = 0) -> dict[str, Any]:
    """Chi-square of a model spectrum against data, optionally inside a window.

    The model is linearly interpolated onto the data wavelengths; data outside
    the model coverage are excluded.  ``k`` is the number of free parameters
    fitted to the data (0 here: the published model spectra are used as-is).
    BIC = chi2 + k ln(N).
    """
    w = np.asarray(w_data, float)
    y = np.asarray(y_data, float)
    e = np.asarray(e_data, float)
    ym, _, valid = interpolate_spectrum(w_model, y_model, np.ones_like(np.asarray(w_model, float)), w)
    mask = valid & np.isfinite(w) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    if window is not None:
        mask &= (w >= window[0]) & (w <= window[1])
    n = int(mask.sum())
    if n == 0:
        raise ValueError(f"no data points in model-comparison window {window}")
    resid = y[mask] - ym[mask]
    chi2 = float(np.sum((resid / e[mask]) ** 2))
    bic = float(chi2 + k * np.log(n))
    return {
        "n_points": n,
        "k": int(k),
        "window": list(window) if window is not None else None,
        "chi2": chi2,
        "chi2_red": float(chi2 / max(1, n - k)),
        "bic": bic,
        "rms_ppm": float(np.sqrt(np.mean(resid ** 2)) * 1e6),
        "mean_resid_ppm": float(np.mean(resid) * 1e6),
        "residuals": resid,
        "mask": mask,
    }


def compare_models(w_data: np.ndarray, y_data: np.ndarray, e_data: np.ndarray,
                   models: dict[str, tuple[np.ndarray, np.ndarray]],
                   window: tuple[float, float] | None = None,
                   reference: str = "full", k: int = 0) -> dict[str, Any]:
    """Compare several model spectra against one dataset.

    Returns chi2, chi2_red, BIC, Delta chi2 = chi2(model) - chi2(reference) and
    the equivalent Gaussian significance sqrt(max(0, Delta chi2)) for equal-k
    models (Delta chi2 ~ chi2_1 under the null for nested hypotheses).  Delta
    BIC is reported as well; with the same k it equals Delta chi2.
    """
    if reference not in models:
        raise KeyError(f"reference model {reference!r} not in models")
    per_model: dict[str, Any] = {}
    for key, (wm, ym) in models.items():
        res = model_chi2(w_data, y_data, e_data, wm, ym, window=window, k=k)
        per_model[key] = {kk: vv for kk, vv in res.items() if kk not in ("residuals", "mask")}
    ref = per_model[reference]
    for key, res in per_model.items():
        dchi2 = res["chi2"] - ref["chi2"]
        res["delta_chi2_vs_ref"] = float(dchi2)
        res["delta_bic_vs_ref"] = float(res["bic"] - ref["bic"])
        res["sigma_equiv_vs_ref"] = float(np.sqrt(max(0.0, dchi2)))
        res["preferred_over_ref"] = bool(res["bic"] < ref["bic"])
    return {
        "reference": reference,
        "window": list(window) if window is not None else None,
        "n_points": int(ref["n_points"]),
        "k": int(k),
        "models": per_model,
    }


def constant_offset_chi2(w_data: np.ndarray, y_data: np.ndarray, e_data: np.ndarray,
                         w_model: np.ndarray, y_model: np.ndarray) -> dict[str, float]:
    """Chi2 before/after adding the best-fit constant offset to a model.

    Used to check the PHOENIX model, whose tabulated spectrum sits ~570 ppm
    above the FIREFLY data while its header quotes a chi2 that assumes a
    vertical zero-point match.
    """
    ym, _, valid = interpolate_spectrum(w_model, y_model, np.ones_like(np.asarray(w_model, float)),
                                        np.asarray(w_data, float))
    m = valid & np.isfinite(y_data) & np.isfinite(e_data) & (e_data > 0)
    y = np.asarray(y_data, float)[m]
    e = np.asarray(e_data, float)[m]
    r = y - ym[m]
    chi2_raw = float(np.sum((r / e) ** 2))
    wt = 1.0 / e ** 2
    offset = float(np.sum(wt * r) / np.sum(wt))
    chi2_offset = float(np.sum(((r - offset) / e) ** 2))
    n = int(m.sum())
    return {
        "n_points": n,
        "offset": offset,
        "offset_ppm": float(offset * 1e6),
        "chi2_raw": chi2_raw,
        "chi2_red_raw": float(chi2_raw / n),
        "chi2_offset_corrected": chi2_offset,
        "chi2_red_offset_corrected": float(chi2_offset / n),
    }


# --------------------------------------------------------------------------- plotting
def make_transmission_plot(path, grid: np.ndarray, combined_depth: np.ndarray, combined_err: np.ndarray,
                           reductions: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
                           models: dict[str, tuple[np.ndarray, np.ndarray]],
                           *, band: tuple[float, float] = CO2_BAND,
                           chi2_full: float | None = None, chi2_noco2: float | None = None,
                           n_window: int | None = None,
                           fit_window: tuple[float, float] = CO2_FIT_WINDOW,
                           title: str = "WASP-39 b transmission spectrum: 4.3 $\\mu$m CO$_2$ band",
                           full_key: str = "full", noco2_key: str = "no_co2") -> None:
    """Two-panel figure: spectrum + models (top), residuals (bottom).

    Depths are plotted in ppm (absolute transit depth = (Rp/Rs)^2 x 1e6).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator

    wl = np.asarray(grid, float)
    y = np.asarray(combined_depth, float) * 1e6
    e = np.asarray(combined_err, float) * 1e6
    xlo = max(float(np.nanmin(wl)) - 0.03, 3.0)
    xhi = min(float(np.nanmax(wl)) + 0.03, 5.30)

    fig, (ax, axr) = plt.subplots(2, 1, figsize=(10.5, 7.2), sharex=True,
                                  gridspec_kw={"height_ratios": [2.5, 1.0], "hspace": 0.06})

    wf, yf = models[full_key]
    wn, yn = models[noco2_key]

    # individual reductions (faint, no error bars to keep the figure readable)
    colors = {"EUREKA": "#1b9e77", "FIREFLY": "#d95f02", "TIBERIUS": "#7570b3", "TSHIRT": "#e7298a"}
    for name, (w, yy, ee) in reductions.items():
        w_arr = np.asarray(w, float)
        ax.plot(w_arr, np.asarray(yy) * 1e6, "o", ms=2.6, alpha=0.38,
                color=colors.get(name, "#888888"), label=f"{name} reduction", mew=0)
        model_at_red, _, _ = interpolate_spectrum(wf, yf, np.ones_like(np.asarray(wf, float)), w_arr)
        axr.plot(w_arr, (np.asarray(yy, float) - model_at_red) * 1e6,
                 ".", ms=2.2, alpha=0.22, color=colors.get(name, "#888888"), mew=0)

    # combined spectrum
    ax.errorbar(wl, y, yerr=e, fmt="o", ms=3.6, color="#111111", ecolor="#444444",
                elinewidth=0.9, capsize=1.8, label="Combined reduction (weighted mean)", zorder=5)

    # model curves on a fine grid
    fine = np.linspace(max(xlo, float(np.nanmin(wl))), min(xhi, float(np.nanmax(wl))), 600)
    yf_i, _, _ = interpolate_spectrum(wf, yf, np.ones_like(np.asarray(wf, float)), fine)
    yn_i, _, _ = interpolate_spectrum(wn, yn, np.ones_like(np.asarray(wn, float)), fine)
    ax.plot(fine, yf_i * 1e6, "-", lw=2.1, color="#b2182b", label="ScCHIMERA full model", zorder=6)
    ax.plot(fine, yn_i * 1e6, "--", lw=2.0, color="#2166ac", label="ScCHIMERA no-CO$_2$ model", zorder=6)

    # CO2 band shading
    ax.axvspan(band[0], band[1], color="#f4a582", alpha=0.28, lw=0, zorder=0)
    axr.axvspan(band[0], band[1], color="#f4a582", alpha=0.28, lw=0, zorder=0)
    ax.axvline(band[0], color="#b2182b", lw=0.8, ls=":", alpha=0.7)
    ax.axvline(band[1], color="#b2182b", lw=0.8, ls=":", alpha=0.7)

    # chi2 annotation
    if chi2_full is not None and chi2_noco2 is not None:
        dchi2 = chi2_noco2 - chi2_full
        sig = float(np.sqrt(max(0.0, dchi2)))
        ntxt = f", N={n_window}" if n_window else ""
        txt = (f"$\\chi^2_{{\\rm full}}$ = {chi2_full:.1f}\n"
               f"$\\chi^2_{{\\rm no\\ CO_2}}$ = {chi2_noco2:.1f}\n"
               f"$\\Delta\\chi^2$ = {dchi2:.1f} ($\\approx${sig:.1f}$\\sigma$)\n"
               f"{fit_window[0]:.1f}–{fit_window[1]:.1f} $\\mu$m{ntxt}")
        ax.text(0.015, 0.975, txt, transform=ax.transAxes, va="top", ha="left", fontsize=8.8,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#999999", alpha=0.92), zorder=10)
        ax.text(0.5 * (band[0] + band[1]), 0.965, "CO$_2$\n4.2–4.4 $\\mu$m", transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=8.5, color="#8c2d04", zorder=10)

    # residuals relative to the full model (combined + FIREFLY)
    model_at_grid, _, _ = interpolate_spectrum(wf, yf, np.ones_like(np.asarray(wf, float)), wl)
    res_full = (np.asarray(combined_depth, float) - model_at_grid) * 1e6
    axr.errorbar(wl, res_full, yerr=e, fmt="o", ms=3.0, color="#111111", ecolor="#555555",
                 elinewidth=0.8, capsize=1.5, label="data − full model", zorder=5)
    noco2_at_grid, _, _ = interpolate_spectrum(wn, yn, np.ones_like(np.asarray(wn, float)), wl)
    res_noco2 = (np.asarray(combined_depth, float) - noco2_at_grid) * 1e6
    axr.plot(wl, res_noco2, "s", ms=3.0, mfc="none", mec="#2166ac", mew=1.0, alpha=0.85,
             label="data − no-CO$_2$ model", zorder=4)
    axr.axhline(0.0, color="#333333", lw=0.8)

    ax.set_ylabel("Transit depth $(R_p/R_*)^2$ [ppm]")
    ax.set_title(title, fontsize=11.5)
    ax.legend(loc="lower right", fontsize=7.8, ncol=2, frameon=True, framealpha=0.92)
    ax.yaxis.set_major_locator(MultipleLocator(200))
    ax.grid(alpha=0.18, lw=0.5)

    axr.set_xlabel("Wavelength [$\\mu$m]")
    axr.set_ylabel("Residual [ppm]")
    axr.legend(loc="upper right", fontsize=7.6, ncol=2, frameon=True, framealpha=0.9)
    axr.grid(alpha=0.18, lw=0.5)
    axr.set_xlim(xlo, xhi)

    fig.subplots_adjust(left=0.085, right=0.985, top=0.935, bottom=0.085, hspace=0.06)
    fig.savefig(path, dpi=160)
    plt.close(fig)
