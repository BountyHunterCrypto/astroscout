"""Kepler transit-search pipeline: pure numerical functions (no network, no logging).

Everything here operates on arrays so it can be unit-tested with synthetic data
and reused by the run script.  The run script (`run.py`) handles archive
queries, evidence, logging and reporting.

Kepler-specific notes
---------------------
* Times in Kepler light curves are BKJD = BJD - 2454833 (days).
* ``PDCSAP_FLUX`` is the pre-search data conditioning product (systematics
  removed, crowding-corrected using ``CROWDSAP``); ``SAP_FLUX`` is the raw
  simple-aperture photometry; ``SAP_QUALITY`` is the 20+ bit quality bitmask.
* Long-cadence samples integrate 29.4 minutes, which smears ingress/egress and
  slightly dilutes short transit depths.
* Transits of a hot Jupiter such as HAT-P-7 b are ~6000 ppm deep, i.e. tens of
  times the per-cadence scatter.  A symmetric 5-sigma clip would therefore
  remove the transits themselves, so the cleaner rejects only *positive*
  outliers by default and uses robust (MAD-based) scatter diagnostics.
"""
from __future__ import annotations

import io
from typing import Any

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

RSUN_IN_REARTH = 109.076  # 1 R_sun in R_earth (IAU nominal solar radius / equatorial Earth radius)


# --------------------------------------------------------------------------- FITS parsing
def parse_kepler_lightcurve(content: bytes) -> dict[str, Any]:
    """Parse a Kepler long-cadence ``*_llc.fits`` light curve into arrays + metadata.

    HDU 0 is the primary header (KEPLERID, QUARTER, TEFF, RADIUS, KEPMAG, ...);
    HDU 1 is the LIGHTCURVE binary table (TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR,
    SAP_FLUX, SAP_QUALITY, ...) whose header also carries CROWDSAP, FLFRCSAP
    and TIMEDEL.  Header keywords are looked up in HDU 1 first, then HDU 0.
    """
    with fits.open(io.BytesIO(content)) as hdul:
        hdu = hdul[1]
        data = hdu.data
        hdr = hdu.header
        primary = hdul[0].header
        time = np.asarray(data["TIME"], dtype=float)
        flux = np.asarray(data["PDCSAP_FLUX"], dtype=float)
        err = np.asarray(data["PDCSAP_FLUX_ERR"], dtype=float)
        sap = np.asarray(data["SAP_FLUX"], dtype=float)
        quality = np.asarray(data["SAP_QUALITY"], dtype=np.int64)
        meta = {
            "KEPLERID": _h(hdr, primary, "KEPLERID"),
            "QUARTER": _h(hdr, primary, "QUARTER"),
            "CHANNEL": _h(hdr, primary, "CHANNEL"),
            "MODULE": _h(hdr, primary, "MODULE"),
            "OUTPUT": _h(hdr, primary, "OUTPUT"),
            "TEFF": _h(hdr, primary, "TEFF"),
            "LOGG": _h(hdr, primary, "LOGG"),
            "RADIUS": _h(hdr, primary, "RADIUS"),
            "KEPMAG": _h(hdr, primary, "KEPMAG"),
            "RA_OBJ": _h(hdr, primary, "RA_OBJ"),
            "DEC_OBJ": _h(hdr, primary, "DEC_OBJ"),
            "CROWDSAP": _h(hdr, primary, "CROWDSAP"),
            "FLFRCSAP": _h(hdr, primary, "FLFRCSAP"),
            "TIMEDEL": _h(hdr, primary, "TIMEDEL"),
            "TSTART": _h(hdr, primary, "TSTART"),
            "TSTOP": _h(hdr, primary, "TSTOP"),
            "EXPOSURE": _h(hdr, primary, "EXPOSURE"),
            "OBJECT": _h(hdr, primary, "OBJECT"),
            "OBSMODE": _h(hdr, primary, "OBSMODE"),
            "DATA_REL": _h(hdr, primary, "DATA_REL"),
            "ORIGIN": _h(hdr, primary, "ORIGIN"),
            "PROCVER": _h(hdr, primary, "PROCVER"),
        }
    return {"time": time, "flux": flux, "err": err, "sap": sap, "quality": quality, "meta": meta}


def _h(hdr: fits.Header, fallback: fits.Header, key: str) -> Any:
    if key in hdr:
        return hdr[key]
    if key in fallback:
        return fallback[key]
    return None


# --------------------------------------------------------------------------- cleaning
def _robust_std(x: np.ndarray) -> float:
    """MAD-based standard deviation estimate (1.4826 * median absolute deviation)."""
    x = np.asarray(x, dtype=float)
    if x.size == 0:
        return float("nan")
    med = float(np.median(x))
    return float(1.4826 * np.median(np.abs(x - med)))


def clean_lightcurve(time: np.ndarray, flux: np.ndarray, err: np.ndarray, quality: np.ndarray,
                     *, sigma_clip: float = 5.0, clip_positive_only: bool = True) -> dict[str, Any]:
    """Quality-filter, normalise and outlier-clip a light curve.

    Steps: keep ``SAP_QUALITY == 0``, finite time and finite positive flux/error;
    divide flux and error by the median flux; reject outliers beyond
    ``sigma_clip`` robust sigma from the median.  With
    ``clip_positive_only=True`` (default) only *upward* outliers (flares, cosmic
    rays) are rejected, so deep negative dips (real transits of hot Jupiters)
    survive the cut.  The scatter diagnostics use the MAD-based robust sigma for
    the same reason.

    Returns normalised flux (median 1), normalised flux error, absolute time
    (BKJD for Kepler), time in days relative to the first kept cadence, and
    diagnostics.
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
    center = float(np.median(resid))
    mad = float(1.4826 * np.median(np.abs(resid - center)))
    if mad > 0:
        if clip_positive_only:
            keep = (resid - center) < sigma_clip * mad
        else:
            keep = np.abs(resid - center) < sigma_clip * mad
    else:
        keep = np.ones_like(fn, dtype=bool)
    t, fn, en = t[keep], fn[keep], en[keep]

    # sort by time
    order = np.argsort(t)
    t, fn, en = t[order], fn[order], en[order]
    t_rel = t - t[0]

    # binned scatter diagnostics (per-cadence and 1-hour binned), robust
    scatter_ppm = _robust_std(fn - 1.0) * 1e6
    rms_ppm = float(np.std(fn - 1.0) * 1e6)
    cadence_min = float(np.median(np.diff(t_rel)) * 24 * 60) if t_rel.size > 2 else float("nan")
    binned_1h_ppm = _binned_scatter_ppm(t_rel, fn, 1.0 / 24.0)

    return {
        "time_bkjd": t,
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
        "rms_ppm_per_cadence": rms_ppm,
        "scatter_ppm_1h_binned": binned_1h_ppm,
        "sigma_clip": sigma_clip,
        "clip_positive_only": bool(clip_positive_only),
    }


def _binned_scatter_ppm(t: np.ndarray, f: np.ndarray, binsize: float) -> float:
    """Robust scatter (ppm) of flux averaged in time bins of ``binsize`` days."""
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
    return _robust_std(np.asarray(vals) - 1.0) * 1e6


# --------------------------------------------------------------------------- BLS search
def search_bls(time: np.ndarray, flux: np.ndarray, err: np.ndarray, *, min_period: float = 0.5,
               max_period: float | None = None, durations: np.ndarray | None = None,
               frequency_factor: float = 1.0, refine: bool = True,
               refine_half_width_fraction: float = 0.005, refine_n_periods: int = 4001,
               refine_duration_step: float = 0.01) -> dict[str, Any]:
    """Run a Box Least Squares search and return the best transit parameters + top peaks.

    The blind search uses the coarse trial-duration grid (default 0.05-0.35 d).
    Because the BLS box depth and period are biased when the nearest trial
    duration is wider than the true transit, an optional second pass zooms in
    on a narrow period window (+/-0.5% around the coarse peak) with a dense
    duration grid (0.01 d steps) and adopts the refined solution if it improves
    the likelihood power.  ``top_peaks`` always comes from the coarse search so
    the alias structure of the blind search stays visible.
    """
    t = np.asarray(time, float)
    y = np.asarray(flux, float)
    dy = np.asarray(err, float)
    baseline = float(t.max() - t.min())
    if max_period is None:
        max_period = max(min_period * 2.5, min(15.0, baseline / 2.2))
    max_period = float(min(max_period, baseline / 2.0))
    if durations is None:
        durations = np.array([0.05, 0.08, 0.12, 0.18, 0.25, 0.35])
        durations = durations[durations < 0.5 * min_period * 2]
    durations = np.asarray(durations, float)

    bls = BoxLeastSquares(t, y, dy)
    periods = bls.autoperiod(durations, minimum_period=min_period, maximum_period=max_period,
                             frequency_factor=frequency_factor)
    result = bls.power(periods, durations, objective="likelihood")
    power = np.asarray(result.power, float)
    best = int(np.argmax(power))
    period = float(result.period[best])
    t0 = float(result.transit_time[best])
    duration = float(result.duration[best])
    depth = float(result.depth[best])
    depth_err = float(result.depth_err[best])
    power_best = float(power[best])

    # Top distinct peaks: sort by power (ties broken by shorter period so the first
    # peak is always the argmax solution), suppress periods within 2% of a stronger peak
    order = np.lexsort((np.asarray(result.period, float), -power))
    peaks: list[dict[str, float]] = []
    for i in order:
        p = float(result.period[i])
        if any(abs(p - pk["period"]) / pk["period"] < 0.02 for pk in peaks):
            continue
        peaks.append({"period": p, "power": float(power[i]), "duration": float(result.duration[i]),
                      "transit_time": float(result.transit_time[i]), "depth": float(result.depth[i])})
        if len(peaks) >= 5:
            break

    # Local refinement: fine period grid around the coarse peak, dense durations
    refinement: dict[str, Any] = {
        "applied": False,
        "coarse_period_days": period,
        "coarse_duration_days": duration,
        "coarse_depth_ppm": depth * 1e6,
        "coarse_power": power_best,
    }
    if refine:
        lo = max(min_period, period * (1.0 - refine_half_width_fraction))
        hi = min(max_period, period * (1.0 + refine_half_width_fraction))
        fine_periods = np.linspace(lo, hi, int(refine_n_periods))
        dmin, dmax = float(np.min(durations)), float(np.max(durations))
        n_d = int(round((dmax - dmin) / refine_duration_step)) + 1
        fine_durations = np.linspace(dmin, dmax, max(n_d, 2))
        fine = bls.power(fine_periods, fine_durations, objective="likelihood")
        fpower = np.asarray(fine.power, float)
        fb = int(np.argmax(fpower))
        refinement.update({
            "fine_period_range_days": [float(lo), float(hi)],
            "n_fine_periods": int(fine_periods.size),
            "n_fine_durations": int(fine_durations.size),
            "fine_duration_step_days": float(refine_duration_step),
            "fine_power": float(fpower[fb]),
        })
        if fpower[fb] >= power_best:
            period = float(fine.period[fb])
            t0 = float(fine.transit_time[fb])
            duration = float(fine.duration[fb])
            depth = float(fine.depth[fb])
            depth_err = float(fine.depth_err[fb])
            power_best = float(fpower[fb])
            refinement["applied"] = True
        refinement.update({
            "refined_period_days": period,
            "refined_duration_days": duration,
            "refined_depth_ppm": depth * 1e6,
        })

    stats = bls.compute_stats(period, duration, t0)

    # depth SNR from the BLS statistics (depth / depth_err at the best ephemeris)
    st_depth = np.asarray(stats["depth"], dtype=float).ravel()
    snr_depth = float(st_depth[0] / st_depth[1]) if st_depth.size > 1 and st_depth[1] > 0 else float("nan")

    return {
        "period": period,
        "transit_time": t0,
        "duration_days": duration,
        "depth": depth,
        "depth_err": depth_err,
        "depth_ppm": depth * 1e6,
        "depth_err_ppm": depth_err * 1e6,
        "power": power_best,
        "snr_depth": float(snr_depth),
        "n_periods_searched": int(periods.size),
        "period_range_days": [float(periods.min()), float(periods.max())],
        "durations_days": [float(x) for x in durations],
        "refinement": refinement,
        "top_peaks": peaks,
        "baseline_days": baseline,
        "bls_object": bls,
    }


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


# --------------------------------------------------------------------------- vetting
def phase_fold(time: np.ndarray, period: float, t0: float) -> np.ndarray:
    """Phase in [-0.5, 0.5) measured from mid-transit (0 = transit centre)."""
    phase = ((time - t0) / period + 0.5) % 1.0 - 0.5
    return phase


def classify_secondary(sec_depth_ppm: float, sec_sigma: float, primary_depth_ppm: float, *,
                       eb_sigma_threshold: float = 5.0, eb_depth_ratio_threshold: float = 0.10) -> dict[str, Any]:
    """Ratio-aware secondary-eclipse verdict.

    A stellar eclipsing binary produces a secondary eclipse that is a large
    fraction of the primary depth; a planet produces at most a shallow
    occultation (planet-to-star flux ratio, tens to hundreds of ppm in the
    optical).  We therefore only call the signal eclipsing-binary-like when the
    secondary is both significant (``|sigma| >= 5``) *and* deeper than 10% of
    the primary depth.  A significant but shallow dip is reported as a possible
    planetary occultation (or systematics), never as a stellar companion.
    """
    ratio = float(sec_depth_ppm) / float(primary_depth_ppm) if primary_depth_ppm else float("nan")
    if abs(sec_sigma) >= eb_sigma_threshold and ratio > eb_depth_ratio_threshold:
        verdict = "deep secondary (comparable to primary): eclipsing binary likely"
        short = "deep secondary: eclipsing binary likely"
        eb_like = True
    elif abs(sec_sigma) >= 3.0:
        verdict = (f"shallow dip ({ratio * 100:.1f}% of the primary depth, {sec_sigma:.2f} sigma): not a stellar "
                   f"eclipsing binary (which would show a secondary >10% of the primary depth); could be a planetary "
                   f"occultation or residual systematics")
        short = f"shallow dip ({ratio * 100:.1f}% of primary, {sec_sigma:.2f} sigma): not a stellar eclipsing binary"
        eb_like = False
    else:
        verdict = "no significant secondary eclipse"
        short = "no significant secondary"
        eb_like = False
    return {"ratio_to_primary": ratio, "is_eb_like": bool(eb_like), "verdict": verdict, "verdict_short": short}


def vet_candidate(time: np.ndarray, flux: np.ndarray, err: np.ndarray, period: float, t0: float,
                  duration: float, *, odd_even_window: float = 0.5) -> dict[str, Any]:
    """Odd-even depth test, secondary-eclipse check and a direct depth measurement.

    ``odd_even_window`` is the fraction of the transit duration (centred on
    mid-transit) used for the odd-even test.  The default 0.5 uses the central
    flat-bottom half of the transit: in gapped data the ingress/egress sampling
    differs between odd and even transits, which biases a full-box mean by a
    few percent of the depth, whereas the flat bottom is insensitive to it.
    The direct depth and the secondary-eclipse window use the full duration.
    """
    t = np.asarray(time, float)
    f = np.asarray(flux, float)
    e = np.asarray(err, float)

    phase = phase_fold(t, period, t0)
    in_tr = np.abs(phase) < duration / (2.0 * period)
    out_tr = np.abs(phase) > 1.5 * duration / period

    # per-transit numbering (nearest transit epoch)
    n_epoch = np.round((t - t0) / period).astype(int)

    base = float(np.median(f[out_tr])) if out_tr.sum() > 10 else 1.0
    depth_all = base - float(np.mean(f[in_tr])) if in_tr.sum() > 0 else float("nan")
    depth_err = float(np.sqrt(np.sum(e[in_tr] ** 2)) / in_tr.sum()) if in_tr.sum() > 0 else float("nan")

    # odd / even on the central flat-bottom window
    in_oe = np.abs(phase) < (odd_even_window * duration) / (2.0 * period)
    odd = in_oe & (n_epoch % 2 != 0)
    even = in_oe & (n_epoch % 2 == 0)
    d_odd = base - float(np.mean(f[odd])) if odd.sum() > 0 else float("nan")
    d_even = base - float(np.mean(f[even])) if even.sum() > 0 else float("nan")
    e_odd = float(np.sqrt(np.sum(e[odd] ** 2)) / odd.sum()) if odd.sum() > 0 else float("nan")
    e_even = float(np.sqrt(np.sum(e[even] ** 2)) / even.sum()) if even.sum() > 0 else float("nan")
    diff = d_odd - d_even
    diff_err = float(np.sqrt(e_odd ** 2 + e_even ** 2)) if np.isfinite(e_odd) and np.isfinite(e_even) else float("nan")
    odd_even_sigma = abs(diff) / diff_err if diff_err and diff_err > 0 else float("nan")

    # secondary eclipse at phase 0.5
    phase_sec = ((t - t0) / period) % 1.0 - 0.5
    in_sec = np.abs(phase_sec) < duration / (2.0 * period)
    d_sec = base - float(np.mean(f[in_sec])) if in_sec.sum() > 0 else float("nan")
    e_sec = float(np.sqrt(np.sum(e[in_sec] ** 2)) / in_sec.sum()) if in_sec.sum() > 0 else float("nan")
    sec_sigma = d_sec / e_sec if e_sec and e_sec > 0 else float("nan")

    # per-transit depths
    per_transit = []
    for n in sorted(set(n_epoch[in_tr].tolist())):
        m = in_tr & (n_epoch == n)
        if m.sum() > 0:
            per_transit.append({"epoch": int(n), "n_points": int(m.sum()),
                                "depth_ppm": float((base - np.mean(f[m])) * 1e6)})

    return {
        "n_in_transit": int(in_tr.sum()),
        "n_out_of_transit": int(out_tr.sum()),
        "n_transits_covered": len(per_transit),
        "depth_direct_ppm": float(depth_all * 1e6),
        "depth_direct_err_ppm": float(depth_err * 1e6),
        "depth_snr_direct": float(depth_all / depth_err) if depth_err and depth_err > 0 else float("nan"),
        "odd_even_window_fraction": float(odd_even_window),
        "odd": {"n": int(odd.sum()), "depth_ppm": float(d_odd * 1e6), "err_ppm": float(e_odd * 1e6)},
        "even": {"n": int(even.sum()), "depth_ppm": float(d_even * 1e6), "err_ppm": float(e_even * 1e6)},
        "odd_minus_even_ppm": float(diff * 1e6),
        "odd_even_sigma": float(odd_even_sigma),
        "secondary": {"n": int(in_sec.sum()), "depth_ppm": float(d_sec * 1e6), "err_ppm": float(e_sec * 1e6),
                      "sigma": float(sec_sigma)},
        "per_transit": per_transit,
        "in_transit_mask": in_tr,
        "phase": phase,
    }


def depth_to_radius(depth: float, stellar_radius_rsun: float) -> dict[str, float]:
    """Convert a fractional transit depth to Rp/R* and Rp in Earth radii."""
    if depth is None or not np.isfinite(depth) or depth <= 0:
        return {"rp_over_rs": float("nan"), "rp_rearth": float("nan")}
    ratio = float(np.sqrt(depth))
    return {"rp_over_rs": ratio, "rp_rearth": ratio * stellar_radius_rsun * RSUN_IN_REARTH}


# --------------------------------------------------------------------------- plotting
def make_folded_plot(path, time: np.ndarray, flux: np.ndarray, period: float, t0: float, duration: float,
                     depth: float, title: str = "Kepler transit recovery", n_bins: int = 120) -> None:
    """Two-panel plot: full light curve with transit markers, and phase-folded light curve.

    ``time`` is in days (relative or absolute; ``t0`` must be in the same system).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = np.asarray(time, float)
    f = np.asarray(flux, float)
    phase = phase_fold(t, period, t0) * period  # in days from mid-transit
    order = np.argsort(phase)
    ph_s, f_s = phase[order], f[order]

    # binned phase curve
    edges = np.linspace(ph_s.min(), ph_s.max(), n_bins + 1)
    idx = np.digitize(ph_s, edges) - 1
    bx, by = [], []
    for b in range(n_bins):
        m = idx == b
        if m.sum() >= 3:
            bx.append(np.mean(ph_s[m]))
            by.append(np.mean(f_s[m]))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), gridspec_kw={"height_ratios": [1, 1.3]})
    ax1.plot(t, f, ".", ms=1.8, color="#3b6ea5", alpha=0.5)
    ax1.set_xlabel("Time since first kept cadence (days)")
    ax1.set_ylabel("Normalised PDCSAP flux")
    ax1.set_title(title)
    # mark predicted transit times
    n_lo = int(np.floor((t.min() - t0) / period))
    n_hi = int(np.ceil((t.max() - t0) / period))
    for n in range(n_lo, n_hi + 1):
        tc = t0 + n * period
        if t.min() <= tc <= t.max():
            ax1.axvspan(tc - duration / 2, tc + duration / 2, color="#d1495b", alpha=0.25, lw=0)
    ax1.set_ylim(np.percentile(f, 0.2) - 0.002, np.percentile(f, 99.8) + 0.002)

    ax2.plot(ph_s * 24, f_s, ".", ms=2.2, color="#9fb8d6", alpha=0.45, label="Kepler long cadence (29.4 min)")
    if bx:
        ax2.plot(np.array(bx) * 24, by, "o", ms=3.5, color="#1f3b5c", label=f"binned ({n_bins} bins)")
    # box model
    half = duration / 2.0
    model_x = np.array([ph_s.min(), -half, -half, half, half, ph_s.max()]) * 24
    model_y = np.array([1.0, 1.0, 1.0 - depth, 1.0 - depth, 1.0, 1.0])
    ax2.plot(model_x, model_y, "-", color="#d1495b", lw=2,
             label=f"BLS box: P={period:.4f} d, depth={depth * 1e6:.0f} ppm")
    xlim = max(4.0, duration * 24.0 * 1.6)
    ax2.set_xlim(-xlim, xlim)
    ax2.set_xlabel("Time from mid-transit (hours)")
    ax2.set_ylabel("Normalised flux")
    ax2.legend(loc="lower right", fontsize=8)
    ax2.set_title("Phase-folded light curve (zoom on the transit)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
