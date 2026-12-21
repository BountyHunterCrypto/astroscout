"""Injection-recovery calibration pipeline: pure numerical functions (no network, no logging).

Everything here operates on arrays so it can be unit-tested with synthetic data
and reused by the run script.  The run script (``run.py``) handles archive
queries, evidence, logging and reporting.

The experiment: inject synthetic box transits of known depth at a fixed period
and duration into a *copy* of the cleaned real light curve, re-run the identical
Box Least Squares (BLS) search, and measure how often each depth is recovered.
The resulting completeness curve calibrates what a BLS detection (e.g. SNR 62
for pi Men c) actually means in terms of detectable transit depth and planet
radius.
"""
from __future__ import annotations

import csv
import io
from typing import Any, Callable, Iterable, Sequence

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

RSUN_IN_REARTH = 109.076  # 1 R_sun in R_earth (IAU nominal solar radius / equatorial Earth radius)
DEFAULT_DURATIONS = np.array([0.08, 0.10, 0.12, 0.15, 0.18])  # days (1.9 h - 4.3 h)
DEFAULT_MIN_PERIOD = 5.5
DEFAULT_MAX_PERIOD = 7.0
PERIOD_TOL = 0.01   # relative period tolerance for a recovery
DEPTH_TOL = 0.25    # relative depth tolerance for a recovery


# --------------------------------------------------------------------------- FITS parsing
def parse_tess_lightcurve(content: bytes) -> dict[str, Any]:
    """Parse a TESS SPOC ``*_lc.fits`` light curve into arrays + metadata."""
    with fits.open(io.BytesIO(content)) as hdul:
        hdu = hdul[1]
        data = hdu.data
        hdr = hdu.header
        primary = hdul[0].header
        time = np.asarray(data["TIME"], dtype=float)
        flux = np.asarray(data["PDCSAP_FLUX"], dtype=float)
        err = np.asarray(data["PDCSAP_FLUX_ERR"], dtype=float)
        sap = np.asarray(data["SAP_FLUX"], dtype=float) if "SAP_FLUX" in data.names else np.full_like(flux, np.nan)
        quality = np.asarray(data["QUALITY"], dtype=np.int64)
        meta = {
            "TICID": _h(hdr, primary, "TICID"),
            "SECTOR": _h(hdr, primary, "SECTOR"),
            "CAMERA": _h(hdr, primary, "CAMERA"),
            "CCD": _h(hdr, primary, "CCD"),
            "TESSMAG": _h(hdr, primary, "TESSMAG"),
            "TEFF": _h(hdr, primary, "TEFF"),
            "RADIUS": _h(hdr, primary, "RADIUS"),
            "RA_OBJ": _h(hdr, primary, "RA_OBJ"),
            "DEC_OBJ": _h(hdr, primary, "DEC_OBJ"),
            "CROWDSAP": _h(hdr, primary, "CROWDSAP"),
            "FLFRCSAP": _h(hdr, primary, "FLFRCSAP"),
            "TIMEDEL": _h(hdr, primary, "TIMEDEL"),
            "TSTART": _h(hdr, primary, "TSTART"),
            "TSTOP": _h(hdr, primary, "TSTOP"),
            "EXPOSURE": _h(hdr, primary, "EXPOSURE"),
            "OBJECT": _h(hdr, primary, "OBJECT"),
            "ORIGIN": _h(hdr, primary, "ORIGIN"),
            "CREATOR": _h(hdr, primary, "CREATOR"),
            "PROCVER": _h(primary, primary, "PROCVER"),
            "DATA_REL": _h(primary, primary, "DATA_REL"),
        }
    return {"time": time, "flux": flux, "err": err, "sap": sap, "quality": quality, "meta": meta}


def _h(primary: fits.Header, fallback: fits.Header, key: str) -> Any:
    if key in primary:
        return primary[key]
    if key in fallback:
        return fallback[key]
    return None


# --------------------------------------------------------------------------- cleaning
def clean_lightcurve(time: np.ndarray, flux: np.ndarray, err: np.ndarray, quality: np.ndarray,
                     *, sigma_clip: float = 5.0) -> dict[str, Any]:
    """Quality-filter, normalise and sigma-clip a light curve.

    Keeps ``QUALITY == 0`` cadences with finite time, finite positive flux and
    finite positive error; normalises flux and error by the median flux; rejects
    residuals beyond ``sigma_clip`` robust standard deviations (MAD-based);
    sorts in time.  Returns normalised flux (median 1), normalised flux error,
    time in days relative to the first kept cadence, and diagnostics.
    """
    time = np.asarray(time, float)
    flux = np.asarray(flux, float)
    err = np.asarray(err, float)
    quality = np.asarray(quality)
    n_raw = int(time.size)

    good = (quality == 0) & np.isfinite(time) & np.isfinite(flux) & np.isfinite(err) & (err > 0) & (flux > 0)
    n_quality = int(good.sum())

    t = time[good]
    f = flux[good]
    e = err[good]
    med = float(np.median(f))
    fn = f / med
    en = e / med

    # robust outlier rejection on the normalised flux
    resid = fn - 1.0
    mad = 1.4826 * float(np.median(np.abs(resid - np.median(resid))))
    if mad > 0:
        keep = np.abs(resid - np.median(resid)) < sigma_clip * mad
    else:
        keep = np.ones_like(fn, dtype=bool)
    t, fn, en = t[keep], fn[keep], en[keep]

    # sort by time
    order = np.argsort(t, kind="mergesort")
    t, fn, en = t[order], fn[order], en[order]
    t_rel = t - t[0] if t.size else t

    # binned scatter diagnostics (per-cadence and 1-hour binned)
    scatter_ppm = float(np.std(fn - 1.0) * 1e6) if fn.size else float("nan")
    cadence_min = float(np.median(np.diff(t_rel)) * 24 * 60) if t_rel.size > 2 else float("nan")
    binned_1h_ppm = _binned_scatter_ppm(t_rel, fn, 1.0 / 24.0)

    return {
        "time_btjd": t,
        "time_rel_days": t_rel,
        "flux": fn,
        "err": en,
        "median_raw_flux": med,
        "n_raw": n_raw,
        "n_after_quality": n_quality,
        "n_clean": int(t.size),
        "n_clipped": int(n_quality - t.size),
        "baseline_days": float(t_rel[-1] - t_rel[0]) if t_rel.size else float("nan"),
        "cadence_minutes": cadence_min,
        "scatter_ppm_per_cadence": scatter_ppm,
        "scatter_ppm_1h_binned": binned_1h_ppm,
        "sigma_clip": sigma_clip,
    }


def _binned_scatter_ppm(t: np.ndarray, f: np.ndarray, binsize: float) -> float:
    if t.size < 10:
        return float("nan")
    idx = np.floor((t - t[0]) / binsize).astype(int)
    vals = []
    for b in np.unique(idx):
        m = idx == b
        if m.sum() >= 2:
            vals.append(np.mean(f[m]))
    if len(vals) < 3:
        return float("nan")
    return float(np.std(vals) * 1e6)


# --------------------------------------------------------------------------- BLS search
def compute_bls_periods(time: np.ndarray, durations: np.ndarray, min_period: float = DEFAULT_MIN_PERIOD,
                        max_period: float = DEFAULT_MAX_PERIOD, frequency_factor: float = 1.0) -> np.ndarray:
    """Frequency grid for a BLS search (``BoxLeastSquares.autoperiod``).

    ``autoperiod`` depends only on the timestamps, the trial durations and the
    period range, not on the flux values, so the grid can be computed once and
    reused for every injection.
    """
    t = np.asarray(time, float)
    t = t[np.isfinite(t)]
    if t.size < 2:
        raise ValueError("compute_bls_periods needs at least two finite timestamps")
    durs = np.asarray(durations, float)
    baseline = float(t.max() - t.min())
    hi = float(min(max_period, baseline / 2.0)) if baseline > 0 else float(max_period)
    hi = max(hi, float(min_period) * 1.000001)
    probe = BoxLeastSquares(t, np.zeros_like(t), np.ones_like(t))
    return np.asarray(
        probe.autoperiod(durs, minimum_period=float(min_period), maximum_period=hi,
                         frequency_factor=frequency_factor),
        dtype=float,
    )


def _finite_cadences(time: np.ndarray, flux: np.ndarray | None = None,
                     err: np.ndarray | None = None) -> tuple[np.ndarray, ...]:
    """Drop non-finite cadences (NaN-masked gaps) and non-positive errors before BLS."""
    t = np.asarray(time, float)
    good = np.isfinite(t)
    if flux is not None:
        y = np.asarray(flux, float)
        good &= np.isfinite(y)
    if err is not None:
        dy = np.asarray(err, float)
        good &= np.isfinite(dy) & (dy > 0)
    if flux is None and err is None:
        return (t[good],)
    if flux is None:
        return (t[good], np.asarray(err, float)[good])
    if err is None:
        return (t[good], np.asarray(flux, float)[good])
    return (t[good], np.asarray(flux, float)[good], np.asarray(err, float)[good])


def bls_power(time: np.ndarray, flux: np.ndarray, err: np.ndarray, periods: np.ndarray,
              durations: np.ndarray, *, return_result: bool = False) -> dict[str, Any]:
    """Evaluate the BLS likelihood power on a fixed (periods, durations) grid.

    Returns the best solution: period, transit time, duration, box depth and its
    analytic error, BLS power and depth SNR (depth / depth_err).  Non-finite
    cadences (e.g. NaN-masked gaps) and non-positive errors are ignored.
    """
    t, y, dy = _finite_cadences(time, flux, err)
    if t.size < 2:
        raise ValueError("bls_power needs at least two finite cadences")
    per = np.asarray(periods, float)
    durs = np.asarray(durations, float)
    bls = BoxLeastSquares(t, y, dy)
    result = bls.power(per, durs, objective="likelihood")
    power = np.asarray(result.power, float)
    best = int(np.argmax(power))
    depth = float(result.depth[best])
    depth_err = float(result.depth_err[best])
    snr = float(depth / depth_err) if depth_err > 0 else float("nan")
    out: dict[str, Any] = {
        "period": float(result.period[best]),
        "transit_time": float(result.transit_time[best]),
        "duration_days": float(result.duration[best]),
        "depth": depth,
        "depth_err": depth_err,
        "depth_ppm": depth * 1e6,
        "depth_err_ppm": depth_err * 1e6,
        "power": float(power[best]),
        "snr": snr,
        "snr_depth": snr,
        "n_periods_searched": int(per.size),
        "period_range_days": [float(per.min()), float(per.max())],
        "durations_days": [float(x) for x in durs],
    }
    if return_result:
        out["bls_object"] = bls
        out["bls_result"] = result
    return out


def top_bls_peaks(result: Any, power: np.ndarray, *, n_peaks: int = 5,
                  suppress_frac: float = 0.02) -> list[dict[str, float]]:
    """Distinct highest BLS peaks: suppress periods within ``suppress_frac`` of a stronger peak."""
    order = np.argsort(power)[::-1]
    peaks: list[dict[str, float]] = []
    for i in order:
        p = float(result.period[i])
        if any(abs(p - pk["period"]) / pk["period"] < suppress_frac for pk in peaks):
            continue
        peaks.append({
            "period": p,
            "power": float(power[i]),
            "duration": float(result.duration[i]),
            "transit_time": float(result.transit_time[i]),
            "depth": float(result.depth[i]),
        })
        if len(peaks) >= n_peaks:
            break
    return peaks


def search_bls(time: np.ndarray, flux: np.ndarray, err: np.ndarray, *,
               min_period: float = DEFAULT_MIN_PERIOD, max_period: float = DEFAULT_MAX_PERIOD,
               durations: np.ndarray | None = None, frequency_factor: float = 1.0,
               n_peaks: int = 5) -> dict[str, Any]:
    """Run a local BLS search and return the best solution + top distinct peaks.

    The returned dict contains ``bls_object`` (an astropy ``BoxLeastSquares``
    instance) for follow-up statistics such as the period-alias check; pop it
    before serialising the result.
    """
    t, y, dy = _finite_cadences(time, flux, err)
    durs = DEFAULT_DURATIONS if durations is None else np.asarray(durations, float)
    periods = compute_bls_periods(t, durs, min_period, max_period, frequency_factor)
    out = bls_power(t, y, dy, periods, durs, return_result=True)
    result = out.pop("bls_result")
    bls = out.pop("bls_object")
    out["top_peaks"] = top_bls_peaks(result, np.asarray(result.power, float), n_peaks=n_peaks)
    out["baseline_days"] = float(t.max() - t.min())
    out["bls_object"] = bls
    return out


def period_alias_check(bls: BoxLeastSquares, period: float, duration: float, t0: float) -> dict[str, Any]:
    """Compare the BLS solution with its P/2 and 2P harmonics."""
    out: dict[str, Any] = {}
    for label, mult in (("P_over_2", 0.5), ("P", 1.0), ("P_times_2", 2.0)):
        p = period * mult
        stats = bls.compute_stats(p, duration, t0)
        dep = np.asarray(stats["depth"], dtype=float).ravel()
        dep_err = dep[1] if dep.size > 1 else float("nan")
        out[label] = {
            "period_days": float(p),
            "depth_ppm": float(dep[0] * 1e6),
            "depth_err_ppm": float(dep_err * 1e6),
            "depth_snr": float(dep[0] / dep_err) if dep_err and dep_err > 0 else float("nan"),
            "harmonic_delta_log_likelihood": float(np.asarray(stats["harmonic_delta_log_likelihood"]).ravel()[0]),
            "n_transits": int(len(np.asarray(stats["transit_times"]).ravel())),
        }
    return out


# --------------------------------------------------------------------------- injection
def transit_phase(time: np.ndarray, period: float, t0: float) -> np.ndarray:
    """Phase in [-0.5, 0.5) measured from mid-transit (0 = transit centre)."""
    return ((np.asarray(time, float) - t0) / period + 0.5) % 1.0 - 0.5


def inject_box_transit(time: np.ndarray, flux: np.ndarray, period: float, duration: float,
                       depth: float, t0: float) -> np.ndarray:
    """Return a COPY of ``flux`` with a periodic box transit subtracted.

    A cadence is in transit when its phase lies within +/- duration/2 of
    mid-transit ``t0`` (same convention as BLS).  ``depth`` is the fractional
    flux drop (e.g. 270 ppm = 270e-6).  The input array is never modified.
    """
    t = np.asarray(time, float)
    f = np.asarray(flux, float)
    phase = transit_phase(t, period, t0)
    in_transit = np.abs(phase) < duration / (2.0 * period)
    out = f.copy()
    out[in_transit] -= float(depth)
    return out


def n_in_transit_cadences(time: np.ndarray, period: float, duration: float, t0: float) -> int:
    """Number of cadences falling inside the injected box transit train."""
    phase = transit_phase(time, period, t0)
    return int(np.sum(np.abs(phase) < duration / (2.0 * period)))


def mask_planet_transits(time: np.ndarray, flux: np.ndarray, err: np.ndarray, period: float, t0: float,
                         duration: float, *, margin_factor: float = 1.5) -> dict[str, Any]:
    """Remove cadences within ``+/- (duration/2 + margin_factor * cadence)`` of predicted mid-transit times.

    Used to build a *planet-removed* copy of the cleaned light curve: the known
    planet's transits (at the baseline BLS ephemeris ``period``, ``t0``) are cut
    out of the arrays entirely, so later synthetic injections are the only
    periodic transit signal at that period and never land in masked gaps.  The
    returned dict contains the kept arrays (``time``, ``flux``, ``err``), the
    boolean ``mask`` on the input arrays, and mask statistics.
    """
    t = np.asarray(time, float)
    f = np.asarray(flux, float)
    dy = np.asarray(err, float)
    if t.size < 3:
        raise ValueError("mask_planet_transits needs at least three cadences")
    cadence = float(np.median(np.diff(t)))
    margin = float(margin_factor) * cadence
    half_window = float(duration) / 2.0 + margin
    phase_days = transit_phase(t, period, t0) * float(period)
    mask = np.abs(phase_days) <= half_window
    kept = ~mask
    n_epoch_min = int(np.ceil((float(t.min()) - float(t0)) / float(period)))
    n_epoch_max = int(np.floor((float(t.max()) - float(t0)) / float(period)))
    n_epochs = max(0, n_epoch_max - n_epoch_min + 1)
    n_masked = int(mask.sum())
    return {
        "time": t[kept],
        "flux": f[kept],
        "err": dy[kept],
        "mask": mask,
        "rule": (f"remove cadences with |phase x period| <= duration/2 + {float(margin_factor):g} x cadence "
                 f"= {half_window:.6f} d around the baseline BLS mid-transit times"),
        "period_days": float(period),
        "t0_days": float(t0),
        "duration_days": float(duration),
        "cadence_days": cadence,
        "margin_factor": float(margin_factor),
        "margin_days": margin,
        "half_window_days": half_window,
        "window_days": 2.0 * half_window,
        "n_transits_in_span": int(n_epochs),
        "n_before": int(t.size),
        "n_masked": n_masked,
        "n_after": int(kept.sum()),
        "mask_fraction": float(n_masked / t.size),
        "mask_percent": float(100.0 * n_masked / t.size),
        "baseline_before_days": float(t.max() - t.min()),
        "baseline_after_days": float(t[kept].max() - t[kept].min()) if kept.any() else float("nan"),
        "scatter_ppm_before": float(np.std(f - 1.0) * 1e6),
        "scatter_ppm_after": float(np.std(f[kept] - 1.0) * 1e6) if kept.any() else float("nan"),
    }


def draw_injection_epochs(seed: int, depths_ppm: Sequence[float], n_injections: int,
                          period: float) -> list[dict[str, float]]:
    """Deterministic injection sequence for a fixed seed.

    For each depth (in the order given) draw ``n_injections`` mid-transit epochs
    uniform in ``[0, period)`` from a single ``numpy.random.default_rng(seed)``
    stream.  The same seed always produces the same sequence.
    """
    rng = np.random.default_rng(int(seed))
    out: list[dict[str, float]] = []
    for depth in depths_ppm:
        for _ in range(int(n_injections)):
            out.append({"depth_inj_ppm": float(depth), "t0": float(rng.uniform(0.0, float(period)))})
    return out


def is_recovered(period_rec: float, depth_rec: float, period_inj: float, depth_inj: float, *,
                 period_tol: float = PERIOD_TOL, depth_tol: float = DEPTH_TOL) -> bool:
    """Recovery criterion: period within ``period_tol`` (relative) AND depth within ``depth_tol`` (relative).

    ``depth_rec`` and ``depth_inj`` must be in the same units (both fractional or both ppm).
    """
    if not (np.isfinite(period_rec) and np.isfinite(depth_rec)) or depth_inj <= 0 or period_inj <= 0:
        return False
    period_ok = abs(float(period_rec) - float(period_inj)) / float(period_inj) < period_tol
    depth_ok = abs(float(depth_rec) - float(depth_inj)) / float(depth_inj) < depth_tol
    return bool(period_ok and depth_ok)


def run_injection_recovery(time: np.ndarray, flux: np.ndarray, err: np.ndarray, *,
                           depths_ppm: Sequence[float], n_injections: int, period: float,
                           duration: float, seed: int = 42,
                           periods: np.ndarray | None = None, durations: np.ndarray | None = None,
                           min_period: float = DEFAULT_MIN_PERIOD, max_period: float = DEFAULT_MAX_PERIOD,
                           frequency_factor: float = 1.0, period_tol: float = PERIOD_TOL,
                           depth_tol: float = DEPTH_TOL,
                           progress: Callable[[int, int], None] | None = None) -> dict[str, Any]:
    """Inject box transits depth-by-depth and measure BLS recovery.

    For each injection a box transit of the given depth, duration and period
    ``period`` is subtracted from a copy of ``flux`` at a random epoch ``t0``;
    the identical BLS search (same period grid, same durations, likelihood
    objective) is re-run and the best period and box depth are compared with
    the injected values using :func:`is_recovered`.
    """
    t, f, dy = _finite_cadences(time, flux, err)
    durs = DEFAULT_DURATIONS if durations is None else np.asarray(durations, float)
    if periods is None:
        periods = compute_bls_periods(t, durs, min_period, max_period, frequency_factor)
    per = np.asarray(periods, float)
    seq = draw_injection_epochs(seed, depths_ppm, n_injections, period)
    rows: list[dict[str, Any]] = []
    n_total = len(seq)
    for i, item in enumerate(seq):
        depth_inj = item["depth_inj_ppm"] / 1e6
        t0 = item["t0"]
        f_inj = inject_box_transit(t, f, period, duration, depth_inj, t0)
        res = bls_power(t, f_inj, dy, per, durs)
        recovered = is_recovered(res["period"], res["depth"], period, depth_inj,
                                 period_tol=period_tol, depth_tol=depth_tol)
        rows.append({
            "depth_inj_ppm": float(item["depth_inj_ppm"]),
            "t0": float(t0),
            "P_rec": float(res["period"]),
            "depth_rec_ppm": float(res["depth_ppm"]),
            "snr": float(res["snr"]),
            "recovered": bool(recovered),
        })
        if progress is not None:
            progress(i + 1, n_total)
    return {
        "rows": rows,
        "depths_ppm": [float(d) for d in depths_ppm],
        "n_injections": int(n_injections),
        "period_days": float(period),
        "duration_days": float(duration),
        "seed": int(seed),
        "period_tol": float(period_tol),
        "depth_tol": float(depth_tol),
        "n_periods_searched": int(per.size),
        "period_grid_days": [float(per.min()), float(per.max())],
        "durations_days": [float(x) for x in durs],
    }


def run_period_probe(time: np.ndarray, flux: np.ndarray, err: np.ndarray, *,
                     probe_periods: Sequence[float], depths_ppm: Sequence[float], n_injections: int,
                     duration: float, seed: int = 42, durations: np.ndarray | None = None,
                     half_width_frac: float = 0.10, frequency_factor: float = 1.0,
                     period_tol: float = PERIOD_TOL, depth_tol: float = DEPTH_TOL,
                     progress: Callable[[int, int], None] | None = None) -> dict[str, Any]:
    """Small period-dependence probe: completeness at several injected periods.

    For each trial period a local BLS grid ``P*(1 +/- half_width_frac)`` is
    built once and reused for all injections at that period.  Each injection
    draws its epoch from a fresh ``default_rng(seed)`` stream in a fixed order
    (period outer, depth middle, injection inner).
    """
    t, f, dy = _finite_cadences(time, flux, err)
    durs = DEFAULT_DURATIONS if durations is None else np.asarray(durations, float)
    baseline = float(t.max() - t.min())
    rng = np.random.default_rng(int(seed))
    rows: list[dict[str, Any]] = []
    grids: dict[float, list[float]] = {}
    n_total = len(probe_periods) * len(depths_ppm) * int(n_injections)
    done = 0
    for p_inj in probe_periods:
        p_inj = float(p_inj)
        lo = p_inj * (1.0 - half_width_frac)
        hi = min(p_inj * (1.0 + half_width_frac), baseline / 2.0)
        per = compute_bls_periods(t, durs, lo, hi, frequency_factor)
        grids[p_inj] = [float(per.min()), float(per.max())]
        for d_ppm in depths_ppm:
            d_ppm = float(d_ppm)
            for _ in range(int(n_injections)):
                t0 = float(rng.uniform(0.0, p_inj))
                depth = d_ppm / 1e6
                f_inj = inject_box_transit(t, f, p_inj, duration, depth, t0)
                res = bls_power(t, f_inj, dy, per, durs)
                recovered = is_recovered(res["period"], res["depth"], p_inj, depth,
                                         period_tol=period_tol, depth_tol=depth_tol)
                rows.append({
                    "period_inj_days": p_inj,
                    "depth_inj_ppm": d_ppm,
                    "t0": t0,
                    "P_rec": float(res["period"]),
                    "depth_rec_ppm": float(res["depth_ppm"]),
                    "snr": float(res["snr"]),
                    "recovered": bool(recovered),
                })
                done += 1
                if progress is not None:
                    progress(done, n_total)
    summary: list[dict[str, Any]] = []
    for p_inj in probe_periods:
        p_inj = float(p_inj)
        for d_ppm in depths_ppm:
            d_ppm = float(d_ppm)
            sub = [r for r in rows if r["period_inj_days"] == p_inj and r["depth_inj_ppm"] == d_ppm]
            n = len(sub)
            k = sum(1 for r in sub if r["recovered"])
            p = k / n if n else float("nan")
            summary.append({
                "period_inj_days": p_inj,
                "depth_inj_ppm": d_ppm,
                "n": int(n),
                "n_recovered": int(k),
                "completeness": float(p),
                "completeness_err": binomial_error(p, n),
            })
    return {
        "probe_periods_days": [float(p) for p in probe_periods],
        "depths_ppm": [float(d) for d in depths_ppm],
        "n_injections": int(n_injections),
        "duration_days": float(duration),
        "seed": int(seed),
        "half_width_frac": float(half_width_frac),
        "period_grids_days": {f"{k:.6f}": v for k, v in grids.items()},
        "rows": rows,
        "summary": summary,
    }


# --------------------------------------------------------------------------- completeness statistics
def binomial_error(p: float, n: int) -> float:
    """Binomial standard error sqrt(p(1-p)/n); 0 when p is exactly 0 or 1."""
    if n is None or n <= 0 or not np.isfinite(p):
        return float("nan")
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(np.sqrt(p * (1.0 - p) / n))


def completeness_table(rows: Iterable[dict[str, Any]], depths_ppm: Sequence[float],
                       stellar_radius_rsun: float | None = None) -> list[dict[str, Any]]:
    """Per-depth completeness, binomial error, radius and diagnostics from injection rows."""
    rows = list(rows)
    table: list[dict[str, Any]] = []
    for d in depths_ppm:
        d = float(d)
        sub = [r for r in rows if abs(float(r["depth_inj_ppm"]) - d) < 1e-6]
        n = len(sub)
        k = sum(1 for r in sub if bool(r["recovered"]))
        p = (k / n) if n else float("nan")
        err = binomial_error(p, n) if n else float("nan")
        rec_depths = [float(r["depth_rec_ppm"]) for r in sub]
        snrs = [float(r["snr"]) for r in sub]
        entry: dict[str, Any] = {
            "depth_inj_ppm": d,
            "n": int(n),
            "n_recovered": int(k),
            "completeness": float(p),
            "completeness_err": float(err),
            "mean_depth_rec_ppm": float(np.mean(rec_depths)) if rec_depths else None,
            "median_depth_rec_ppm": float(np.median(rec_depths)) if rec_depths else None,
            "mean_snr": float(np.mean(snrs)) if snrs else None,
        }
        if stellar_radius_rsun is not None:
            rad = depth_to_radius(d / 1e6, stellar_radius_rsun)
            entry["rp_over_rs"] = rad["rp_over_rs"]
            entry["rp_rearth"] = rad["rp_rearth"]
        table.append(entry)
    return table


def interpolate_completeness(depths_ppm: Sequence[float], completeness: Sequence[float],
                             target: float = 0.5) -> dict[str, Any]:
    """Depth at which completeness first reaches ``target`` (linear interpolation on the grid).

    Returns ``reached=False`` with ``depth_ppm=None`` and ``lower_limit_ppm`` =
    deepest depth tested when the target is never reached.  ``censored`` records
    edge cases: ``"shallowest_grid_point"`` means completeness is already at or
    above the target at the shallowest depth tested (so ``depth_ppm`` is an
    upper bound on the true threshold), ``"above_grid_max"`` means the target is
    never reached, and ``None`` means a normal in-grid interpolation.
    """
    d = np.asarray(depths_ppm, float)
    c = np.asarray(completeness, float)
    target = float(target)
    if d.size == 0 or d.size != c.size:
        return {"target": target, "reached": False, "depth_ppm": None, "lower_limit_ppm": None,
                "bracket_ppm": None, "censored": "empty_grid",
                "note": "empty or mismatched completeness grid"}
    order = np.argsort(d)
    d = d[order]
    c = c[order]
    if c[0] >= target:
        return {
            "target": target, "reached": True, "depth_ppm": float(d[0]), "lower_limit_ppm": None,
            "bracket_ppm": [float(d[0]), float(d[0])], "censored": "shallowest_grid_point",
            "note": (f"completeness ({c[0]:.2f}) is already at or above {target:.2f} at the shallowest depth "
                     f"tested ({d[0]:.0f} ppm); the true threshold may be shallower"),
        }
    for i in range(1, d.size):
        if c[i] >= target:
            c0, c1 = float(c[i - 1]), float(c[i])
            if c1 == c0:
                depth = float(d[i])
            else:
                depth = float(d[i - 1] + (target - c0) * (d[i] - d[i - 1]) / (c1 - c0))
            return {
                "target": target, "reached": True, "depth_ppm": depth, "lower_limit_ppm": None,
                "bracket_ppm": [float(d[i - 1]), float(d[i])], "censored": None,
                "note": (f"linear interpolation between completeness {c0:.2f} at {d[i - 1]:.0f} ppm and "
                         f"{c1:.2f} at {d[i]:.0f} ppm"),
            }
    return {
        "target": target, "reached": False, "depth_ppm": None, "lower_limit_ppm": float(d[-1]),
        "bracket_ppm": None, "censored": "above_grid_max",
        "note": (f"target {target:.2f} not reached: completeness is {c[-1]:.2f} at the deepest depth tested "
                 f"({d[-1]:.0f} ppm), so only a lower limit is reported"),
    }


def completeness_at_depth(depths_ppm: Sequence[float], completeness: Sequence[float],
                          depth_ppm: float) -> float:
    """Completeness interpolated (clamped) at an arbitrary depth in ppm."""
    d = np.asarray(depths_ppm, float)
    c = np.asarray(completeness, float)
    order = np.argsort(d)
    return float(np.interp(float(depth_ppm), d[order], c[order]))


# --------------------------------------------------------------------------- radius conversion
def depth_to_radius(depth: float, stellar_radius_rsun: float,
                    *, rsun_in_rearth: float = RSUN_IN_REARTH) -> dict[str, float]:
    """Convert a fractional transit depth to Rp/R* and Rp in Earth radii.

    Rp/R* = sqrt(depth) and Rp = R* * sqrt(depth), with R* in solar radii and
    1 R_sun = 109.076 R_earth.  Ignores limb darkening and dilution, so it is a
    box-depth radius estimate.
    """
    if depth is None or stellar_radius_rsun is None:
        return {"rp_over_rs": float("nan"), "rp_rearth": float("nan")}
    depth = float(depth)
    stellar_radius_rsun = float(stellar_radius_rsun)
    if not np.isfinite(depth) or depth <= 0 or not np.isfinite(stellar_radius_rsun) or stellar_radius_rsun <= 0:
        return {"rp_over_rs": float("nan"), "rp_rearth": float("nan")}
    ratio = float(np.sqrt(depth))
    return {"rp_over_rs": ratio, "rp_rearth": ratio * stellar_radius_rsun * rsun_in_rearth}


def radius_to_depth_ppm(rp_rearth: float, stellar_radius_rsun: float,
                        *, rsun_in_rearth: float = RSUN_IN_REARTH) -> float:
    """Inverse of :func:`depth_to_radius`: depth in ppm for a planet radius in R_earth."""
    scale = float(stellar_radius_rsun) * rsun_in_rearth
    return float((float(rp_rearth) / scale) ** 2 * 1e6)


# --------------------------------------------------------------------------- CSV serialisation
def rows_to_csv_bytes(rows: Iterable[dict[str, Any]], columns: Sequence[str]) -> bytes:
    """Serialise result rows to UTF-8 CSV bytes (LF line endings, fixed column order)."""
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(columns), extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({c: r[c] for c in columns})
    return buf.getvalue().encode("utf-8")


# --------------------------------------------------------------------------- plotting
def _threshold_annotation(th: dict[str, Any], key: str, stellar_radius_rsun: float) -> tuple[str, float | None]:
    """Annotation text (and depth to mark with a dotted line, if any) for a completeness threshold."""
    if th.get("reached") and th.get("depth_ppm") is not None:
        depth = float(th["depth_ppm"])
        rp = th.get("rp_rearth")
        if rp is None:
            rp = depth_to_radius(depth / 1e6, stellar_radius_rsun)["rp_rearth"]
        if th.get("censored") == "shallowest_grid_point":
            return (f"{key}% completeness: <= {depth:.0f} ppm  ->  Rp <= {rp:.2f} R_earth\n"
                    f"   (already reached at shallowest depth tested)"), depth
        return f"{key}% completeness: {depth:.0f} ppm  ->  Rp = {rp:.2f} R_earth", depth
    lim = th.get("lower_limit_ppm")
    rp_lim = th.get("lower_limit_rp_rearth")
    if rp_lim is None and lim is not None:
        rp_lim = depth_to_radius(float(lim) / 1e6, stellar_radius_rsun)["rp_rearth"]
    s = f"{key}% completeness: not reached"
    if lim is not None:
        s += f" (> {float(lim):.0f} ppm"
        if rp_lim is not None:
            s += f"; Rp > {float(rp_lim):.2f} R_earth"
        s += ")"
    return s, None


def _draw_completeness_panel(ax, depths_ppm: Sequence[float], completeness: Sequence[float],
                             completeness_err: Sequence[float], *, real_depth_ppm: float,
                             thresholds: dict[str, dict[str, Any]], stellar_radius_rsun: float,
                             curve_color: str, real_depth_label: str | None = None,
                             panel_title: str | None = None, annot_loc: str = "upper left") -> None:
    """Draw one completeness curve with error bars, 50%/90% lines, threshold markers and annotation box."""
    d = np.asarray(depths_ppm, float)
    c = np.asarray(completeness, float)
    e = np.asarray(completeness_err, float)
    ax.errorbar(d, c, yerr=e, fmt="o-", color=curve_color, ecolor=curve_color, elinewidth=1.4,
                capsize=3.5, lw=1.9, ms=6.5, zorder=4, label="Injection-recovery completeness (binomial SE error bars)")
    ax.axhline(0.5, color="#c97b1a", ls="--", lw=1.2, zorder=1, label="50% completeness")
    ax.axhline(0.9, color="#b03a2e", ls="--", lw=1.2, zorder=1, label="90% completeness")
    ax.axvline(float(real_depth_ppm), color="#2e7d32", ls="-.", lw=1.7, zorder=2,
               label=real_depth_label or f"Real planet depth ({real_depth_ppm:.0f} ppm)")

    lines: list[str] = []
    for key, color in (("50", "#c97b1a"), ("90", "#b03a2e")):
        th = thresholds.get(key)
        if not th:
            continue
        text, depth = _threshold_annotation(th, key, stellar_radius_rsun)
        lines.append(text)
        if depth is not None:
            ax.axvline(depth, color=color, ls=":", lw=1.5, zorder=2)

    if lines:
        if annot_loc == "lower right":
            xy, ha, va = (0.975, 0.03), "right", "bottom"
        else:
            xy, ha, va = (0.025, 0.975), "left", "top"
        ax.text(xy[0], xy[1], "\n".join(lines), transform=ax.transAxes, fontsize=8.8, va=va, ha=ha,
                zorder=6, bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#b0b0b0", alpha=0.92))

    ax.set_xlim(0.0, float(d.max()) * 1.08)
    ax.set_ylim(-0.04, 1.06)
    ax.set_xlabel("Injected transit depth (ppm)")
    if panel_title:
        ax.set_title(panel_title, fontsize=10.8)
    ax.grid(True, alpha=0.28, lw=0.7)


def _add_radius_top_axis(ax, depths_ppm: Sequence[float], stellar_radius_rsun: float, *,
                         short_label: bool = False):
    """Secondary top x-axis showing the planet radius Rp (R_earth) corresponding to each depth."""
    scale = float(stellar_radius_rsun) * RSUN_IN_REARTH

    def ppm_to_rearth(ppm):
        return np.sqrt(np.clip(np.asarray(ppm, float), 0.0, None) / 1e6) * scale

    def rearth_to_ppm(rp):
        return (np.asarray(rp, float) / scale) ** 2 * 1e6

    d = np.asarray(depths_ppm, float)
    secax = ax.secondary_xaxis("top", functions=(ppm_to_rearth, rearth_to_ppm))
    rp_hi = float(ppm_to_rearth(d.max() * 1.08))
    rp_ticks = np.arange(1.0, np.floor(rp_hi * 2.0) / 2.0 + 0.01, 0.5)
    if rp_ticks.size:
        secax.set_xticks(rp_ticks)
    if short_label:
        secax.set_xlabel(f"Planet radius Rp (R_earth), R* = {stellar_radius_rsun:.2f} R_sun", fontsize=9)
    else:
        secax.set_xlabel(f"Planet radius Rp (R_earth) for R* = {stellar_radius_rsun:.2f} R_sun  [Rp/R* = sqrt(depth)]")
    return secax


def make_completeness_plot(path, depths_ppm: Sequence[float], completeness: Sequence[float],
                           completeness_err: Sequence[float], *,
                           real_depth_ppm: float, thresholds: dict[str, dict[str, Any]],
                           stellar_radius_rsun: float, title: str = "Injection-recovery completeness",
                           real_depth_label: str | None = None) -> None:
    """Single-panel completeness vs injected depth with binomial error bars, 50%/90% lines and a Rp top axis."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10.5, 6.4))
    _draw_completeness_panel(ax, depths_ppm, completeness, completeness_err, real_depth_ppm=real_depth_ppm,
                             thresholds=thresholds, stellar_radius_rsun=stellar_radius_rsun, curve_color="#1f4e79",
                             real_depth_label=real_depth_label, annot_loc="upper left")
    ax.set_ylabel("Completeness (fraction of injections recovered)")
    ax.set_title(title, fontsize=11.5)
    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.92)
    _add_radius_top_axis(ax, depths_ppm, stellar_radius_rsun)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def make_completeness_comparison_plot(path, depths_ppm: Sequence[float], completeness_present: Sequence[float],
                                      err_present: Sequence[float], completeness_removed: Sequence[float],
                                      err_removed: Sequence[float], *, real_depth_ppm: float,
                                      thresholds_present: dict[str, dict[str, Any]],
                                      thresholds_removed: dict[str, dict[str, Any]],
                                      stellar_radius_rsun: float, title: str = "Injection-recovery completeness",
                                      real_depth_label: str | None = None,
                                      present_title: str = "Planet present",
                                      removed_title: str = "Planet removed (planet-free sensitivity)") -> None:
    """Two-panel comparison: planet-present and planet-removed completeness curves with a shared legend."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(14.2, 6.4), sharey=True)
    _draw_completeness_panel(axes[0], depths_ppm, completeness_present, err_present, real_depth_ppm=real_depth_ppm,
                             thresholds=thresholds_present, stellar_radius_rsun=stellar_radius_rsun,
                             curve_color="#1f4e79", real_depth_label=real_depth_label,
                             panel_title=present_title, annot_loc="upper left")
    _draw_completeness_panel(axes[1], depths_ppm, completeness_removed, err_removed, real_depth_ppm=real_depth_ppm,
                             thresholds=thresholds_removed, stellar_radius_rsun=stellar_radius_rsun,
                             curve_color="#6a3d9a", real_depth_label=real_depth_label,
                             panel_title=removed_title, annot_loc="lower right")
    axes[0].set_ylabel("Completeness (fraction of injections recovered)")
    for ax in axes:
        _add_radius_top_axis(ax, depths_ppm, stellar_radius_rsun, short_label=True)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.suptitle(title, fontsize=12.5, y=0.995)
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=9, frameon=False)
    fig.tight_layout(rect=(0.0, 0.075, 1.0, 0.955))
    fig.savefig(path, dpi=140)
    plt.close(fig)
