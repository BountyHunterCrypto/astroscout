"""Legacy Survey DR10 known-object cross-match and imaging triage: pure numerical functions.

Everything here operates on arrays, FITS bytes and plain dictionaries so it can be
unit-tested with synthetic data and reused by the run script.  No network access
and no logging happens in this module; ``run.py`` handles archive queries,
evidence, logging and reporting.

Conventions
-----------
* Legacy Survey cutouts are ``(n_band, ny, nx)`` float32 cubes in **nanomaggies**
  (1 nanomaggy = 3631 Jy).  AB magnitude: ``m = 22.5 - 2.5 log10(flux_nanomaggies)``.
* Pixel coordinates are **0-based** (numpy convention); FITS/WCS conversions use
  the ``origin=0`` convention of :mod:`astropy.wcs`.
* Sky coordinates are ICRS degrees.
* Times are MJD (UTC) unless stated; ``JD = MJD + 2400000.5``.
"""
from __future__ import annotations

import datetime as dt
import io
import math
from typing import Any, Iterable

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import convolve, maximum_filter

NANOMAGGY_ZP_AB = 22.5          # AB magnitude of a 1 nanomaggy source
LS_PIXSCALE_ARCSEC = 0.262      # Legacy Survey DR10 native pixel scale (arcsec/pixel)
MJD_OFFSET = 2400000.5          # JD = MJD + MJD_OFFSET
DEFAULT_PSF_SIGMA_PIX = 2.0     # ~1.33 arcsec FWHM at 0.262 arcsec/pix (typical DR10 seeing)


# =========================================================================== photometry basics
def nanomaggies_to_ab(flux: Any) -> Any:
    """Convert flux in nanomaggies to AB magnitude (NaN for non-positive/non-finite flux)."""
    arr = np.asarray(flux, dtype=float)
    out = np.full(arr.shape, np.nan, dtype=float)
    good = np.isfinite(arr) & (arr > 0)
    out[good] = NANOMAGGY_ZP_AB - 2.5 * np.log10(arr[good])
    return float(out) if out.ndim == 0 else out


def ab_to_nanomaggies(mag: Any) -> Any:
    """Convert AB magnitude to flux in nanomaggies."""
    arr = np.asarray(mag, dtype=float)
    out = 10.0 ** ((NANOMAGGY_ZP_AB - arr) / 2.5)
    return float(out) if out.ndim == 0 else out


def angular_separation_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> Any:
    """Great-circle separation in arcseconds (haversine; stable at small separations)."""
    ra1r, dec1r, ra2r, dec2r = (np.radians(np.asarray(v, dtype=float)) for v in (ra1, dec1, ra2, dec2))
    dra = ra2r - ra1r
    ddec = dec2r - dec1r
    a = np.sin(ddec / 2.0) ** 2 + np.cos(dec1r) * np.cos(dec2r) * np.sin(dra / 2.0) ** 2
    a = np.clip(a, 0.0, 1.0)
    out = np.degrees(2.0 * np.arcsin(np.sqrt(a))) * 3600.0
    return out if out.ndim else float(out)


def wrap_ra_delta(dra_deg: Any) -> Any:
    """Wrap an RA difference into [-180, 180) degrees."""
    out = (np.asarray(dra_deg, dtype=float) + 180.0) % 360.0 - 180.0
    return out if out.ndim else float(out)


def small_angle_separation_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    """Local angular step in degrees between two nearby sky positions (handles the RA = 0 wrap).

    Unlike a great-circle distance, this treats a jump from RA = 359.9 to 0.1 deg as a
    0.2 deg step rather than a 359.8 deg one, which is what is wanted for track motion.
    """
    dra = wrap_ra_delta(float(ra2) - float(ra1)) * math.cos(math.radians(0.5 * (float(dec1) + float(dec2))))
    ddec = float(dec2) - float(dec1)
    return float(math.hypot(dra, ddec))


def track_step_motion_deg(track: list[dict[str, Any]]) -> list[float]:
    """Angular motion in degrees between consecutive track samples."""
    return [small_angle_separation_deg(track[i]["ra_deg"], track[i]["dec_deg"], track[i + 1]["ra_deg"], track[i + 1]["dec_deg"])
            for i in range(len(track) - 1)]


# =========================================================================== cutout FITS + WCS
def parse_cutout_fits(content: bytes) -> dict[str, Any]:
    """Parse a Legacy Survey viewer cutout FITS cube.

    Returns ``{"data": (n_band, ny, nx) float array in nanomaggies, "bands": str,
    "wcs": 2-D celestial astropy WCS, "meta": header summary}``.
    """
    with fits.open(io.BytesIO(content)) as hdul:
        hdu = hdul[0]
        data = np.asarray(hdu.data, dtype=float)
        hdr = hdu.header
        header_copy = hdr.copy()
    if data.ndim == 2:
        data = data[None, :, :]
    if data.ndim != 3:
        raise ValueError(f"unexpected cutout data shape {data.shape}")
    bands = str(header_copy.get("BANDS", "griz")).strip()
    # Build an explicit 2-D celestial WCS from the header keys (the FITS cube is 3-D,
    # so WCS(header).celestial is avoided in favour of copying the 2-D keys directly).
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = [str(header_copy.get("CTYPE1", "RA---TAN")), str(header_copy.get("CTYPE2", "DEC--TAN"))]
    wcs.wcs.crval = [float(header_copy["CRVAL1"]), float(header_copy["CRVAL2"])]
    wcs.wcs.crpix = [float(header_copy.get("CRPIX1", data.shape[2] / 2 + 0.5)),
                     float(header_copy.get("CRPIX2", data.shape[1] / 2 + 0.5))]
    wcs.wcs.cd = [[float(header_copy.get("CD1_1", -LS_PIXSCALE_ARCSEC / 3600.0)),
                   float(header_copy.get("CD1_2", 0.0))],
                  [float(header_copy.get("CD2_1", 0.0)),
                   float(header_copy.get("CD2_2", LS_PIXSCALE_ARCSEC / 3600.0))]]
    wcs.wcs.cunit = ["deg", "deg"]
    wcs.wcs.radesys = str(header_copy.get("RADESYS", "ICRS")).strip() or "ICRS"
    det = abs(float(np.linalg.det(wcs.wcs.cd)))
    pixscale = math.sqrt(det) * 3600.0
    meta = {
        "SURVEY": header_copy.get("SURVEY"),
        "VERSION": header_copy.get("VERSION"),
        "BANDS": bands,
        "NAXIS1": int(header_copy.get("NAXIS1", data.shape[2])),
        "NAXIS2": int(header_copy.get("NAXIS2", data.shape[1])),
        "NAXIS3": int(header_copy.get("NAXIS3", data.shape[0])),
        "CRVAL1": float(header_copy.get("CRVAL1")),
        "CRVAL2": float(header_copy.get("CRVAL2")),
        "CRPIX1": float(header_copy.get("CRPIX1")),
        "CRPIX2": float(header_copy.get("CRPIX2")),
        "CD1_1": float(header_copy.get("CD1_1")),
        "CD1_2": float(header_copy.get("CD1_2", 0.0)),
        "CD2_1": float(header_copy.get("CD2_1", 0.0)),
        "CD2_2": float(header_copy.get("CD2_2")),
        "pixel_scale_arcsec": pixscale,
        "fov_arcsec": [data.shape[2] * pixscale, data.shape[1] * pixscale],
    }
    return {"data": data, "bands": bands, "wcs": wcs, "meta": meta}


def sky_to_pixel(wcs: WCS, ra: float, dec: float) -> tuple[float, float]:
    """ICRS (ra, dec) degrees -> 0-based (x, y) pixel coordinates."""
    x, y = wcs.all_world2pix([[float(ra), float(dec)]], 0)[0]
    return float(x), float(y)


def pixel_to_sky(wcs: WCS, x: float, y: float) -> tuple[float, float]:
    """0-based (x, y) pixel coordinates -> ICRS (ra, dec) degrees."""
    ra, dec = wcs.all_pix2world([[float(x), float(y)]], 0)[0]
    return float(ra), float(dec)


# =========================================================================== noise / depth
def sigma_clipped_stats(image: np.ndarray, *, sigma: float = 3.0, maxiters: int = 5) -> dict[str, float]:
    """Sigma-clipped median and robust (MAD) standard deviation of an image."""
    x = np.asarray(image, dtype=float).ravel()
    x = x[np.isfinite(x)]
    n_raw = int(x.size)
    if n_raw == 0:
        return {"median": float("nan"), "mean": float("nan"), "sigma": float("nan"),
                "n_raw": 0, "n_used": 0, "n_clipped": 0}
    keep = np.ones(x.size, dtype=bool)
    for _ in range(max(1, maxiters)):
        vals = x[keep]
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0:
            break
        new_keep = np.abs(x - med) <= sigma * sig
        if new_keep.sum() == 0 or np.array_equal(new_keep, keep):
            keep = new_keep if new_keep.sum() > 0 else keep
            break
        keep = new_keep
    vals = x[keep]
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med)))
    sig = 1.4826 * mad
    if sig <= 0:  # fall back to the clipped standard deviation (e.g. noise-free synthetic data)
        sig = float(np.std(vals))
    return {"median": med, "mean": float(np.mean(vals)), "sigma": float(sig),
            "n_raw": n_raw, "n_used": int(vals.size), "n_clipped": int(n_raw - vals.size)}


def point_source_depth(image: np.ndarray, *, sky_sigma: float | None = None, sky_median: float | None = None,
                       sigma_psf_pix: float = DEFAULT_PSF_SIGMA_PIX, sigma_clip: float = 3.0,
                       detect_sigma: float = 5.0) -> dict[str, Any]:
    """Estimate the background noise and 5-sigma point-source depth of a cutout image.

    Two depths are returned because they answer different questions:

    * ``depth_pixel_*`` -- 5 sigma *per pixel* (a lower bound on the flux a source
      must have; unrealistically optimistic for a point source whose light is spread
      over the PSF).
    * ``depth_point_*`` -- 5 sigma for the *total flux* of a point source using a
      Gaussian matched filter of width ``sigma_psf_pix``.  For a Gaussian PSF the
      matched-filter noise on the total flux is ``sigma_sky * 2 * s * sqrt(pi)``, so
      ``F_5sigma = 5 * sigma_sky * 2 * s * sqrt(pi)``.  This is the depth used when
      comparing with the predicted asteroid brightness.
    """
    stats = sigma_clipped_stats(image, sigma=sigma_clip)
    med = stats["median"] if sky_median is None else float(sky_median)
    sig = stats["sigma"] if sky_sigma is None else float(sky_sigma)
    s = float(sigma_psf_pix)
    f_pix = detect_sigma * sig
    f_pt = detect_sigma * sig * 2.0 * s * math.sqrt(math.pi)
    return {
        "sky_median_nanomaggies": med,
        "sky_sigma_nanomaggies": sig,
        "sky_stats": stats,
        "sigma_psf_pix": s,
        "detect_sigma": detect_sigma,
        "depth_pixel_nanomaggies": f_pix,
        "depth_pixel_ab": nanomaggies_to_ab(f_pix),
        "depth_point_nanomaggies": f_pt,
        "depth_point_ab": nanomaggies_to_ab(f_pt),
        "depth_5sigma_ab": nanomaggies_to_ab(f_pt),  # headline value = point-source depth
    }


# =========================================================================== source detection
def _gaussian_kernel_2d(sigma_pix: float, truncate: float = 4.0) -> np.ndarray:
    s = float(sigma_pix)
    radius = max(1, int(round(truncate * s)))
    yy, xx = np.mgrid[-radius:radius + 1, -radius:radius + 1]
    return np.exp(-(xx ** 2 + yy ** 2) / (2.0 * s * s))


def detect_sources(image: np.ndarray, *, sigma_psf_pix: float = DEFAULT_PSF_SIGMA_PIX,
                   threshold_sigma: float = 5.0, sky_sigma: float | None = None,
                   sky_median: float | None = None, min_separation_pix: float | None = None,
                   wcs: WCS | None = None, max_sources: int = 40) -> list[dict[str, Any]]:
    """Detect point-like sources in a 2-D cutout image with a Gaussian matched filter.

    Returns a list of detections sorted by decreasing matched-filter SNR, each with
    sub-pixel position (quadratic interpolation of the SNR map), matched-filter flux
    in nanomaggies (unbiased for a Gaussian PSF of width ``sigma_psf_pix``), AB
    magnitude and optional sky coordinates.
    """
    img = np.asarray(image, dtype=float)
    if img.ndim != 2:
        raise ValueError("detect_sources expects a 2-D image")
    if sky_median is None or sky_sigma is None:
        stats = sigma_clipped_stats(img)
        sky_median = stats["median"] if sky_median is None else sky_median
        sky_sigma = stats["sigma"] if sky_sigma is None else sky_sigma
    if not np.isfinite(sky_sigma) or sky_sigma <= 0:
        return []
    if min_separation_pix is None:
        min_separation_pix = max(2.0, 0.75 * sigma_psf_pix)
    finite = np.isfinite(img)
    d = np.where(finite, img - float(sky_median), 0.0)
    kernel = _gaussian_kernel_2d(sigma_psf_pix)
    k1 = float(kernel.sum())
    k2 = float((kernel ** 2).sum())
    amp = convolve(d, kernel, mode="constant", cval=0.0)          # = F * k2 / k1 for a PSF source
    snr = amp / (float(sky_sigma) * math.sqrt(k2))
    margin = int(round(2.0 * sigma_psf_pix))
    work = snr.copy()
    work[:margin, :] = -np.inf
    work[-margin:, :] = -np.inf
    work[:, :margin] = -np.inf
    work[:, -margin:] = -np.inf
    local_max = (maximum_filter(work, size=3, mode="constant", cval=-np.inf) == work) & (work >= threshold_sigma)
    ys, xs = np.nonzero(local_max)
    candidates = sorted(zip(xs.tolist(), ys.tolist()), key=lambda p: -snr[p[1], p[0]])
    accepted: list[tuple[float, float]] = []
    out: list[dict[str, Any]] = []
    for x0, y0 in candidates:
        if any((x0 - ax) ** 2 + (y0 - ay) ** 2 < min_separation_pix ** 2 for ax, ay in accepted):
            continue
        # quadratic refinement on the SNR map
        xr, yr = float(x0), float(y0)
        if 0 < x0 < snr.shape[1] - 1:
            y_m, y_0, y_p = snr[y0, x0 - 1], snr[y0, x0], snr[y0, x0 + 1]
            denom = y_m - 2.0 * y_0 + y_p
            if denom < 0:
                xr = x0 + float(np.clip(0.5 * (y_m - y_p) / denom, -0.5, 0.5))
        if 0 < y0 < snr.shape[0] - 1:
            y_m, y_0, y_p = snr[y0 - 1, x0], snr[y0, x0], snr[y0 + 1, x0]
            denom = y_m - 2.0 * y_0 + y_p
            if denom < 0:
                yr = y0 + float(np.clip(0.5 * (y_m - y_p) / denom, -0.5, 0.5))
        accepted.append((xr, yr))
        flux = float(amp[y0, x0] * k1 / k2)
        rec: dict[str, Any] = {
            "x": xr, "y": yr, "x_int": int(x0), "y_int": int(y0),
            "snr": float(snr[y0, x0]),
            "peak_snr": float(snr[y0, x0]),
            "flux_nanomaggies": flux,
            "mag_ab": nanomaggies_to_ab(flux),
            "peak_value_nanomaggies": float(img[y0, x0]),
        }
        if wcs is not None:
            ra, dec = pixel_to_sky(wcs, xr, yr)
            rec["ra"], rec["dec"] = ra, dec
        out.append(rec)
        if len(out) >= max_sources:
            break
    return out


def aperture_photometry(image: np.ndarray, x: float, y: float, *, r_ap: float = 3.0,
                        r_in: float = 6.0, r_out: float = 9.0, subpix: int = 5) -> dict[str, Any]:
    """Aperture photometry at 0-based (x, y) with a local sky annulus.

    The aperture is integrated with sub-pixel sampling (``subpix`` x ``subpix`` per
    pixel); the sky is the sigma-clipped median of pixels whose centres fall in the
    annulus ``r_in <= r < r_out``; the flux uncertainty is ``sky_sigma * sqrt(n_pix)``.
    """
    img = np.asarray(image, dtype=float)
    ny, nx = img.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    ann = (rr >= r_in) & (rr < r_out) & np.isfinite(img)
    if ann.sum() < 10:
        ann = (rr >= r_in) & (rr < max(r_out, r_in + 4)) & np.isfinite(img)
    sky_stats = sigma_clipped_stats(img[ann]) if ann.sum() > 0 else {"median": 0.0, "sigma": float("nan")}
    sky = float(sky_stats["median"])
    sky_sigma = float(sky_stats["sigma"])
    # sub-pixel aperture integration
    x0 = max(0, int(math.floor(x - r_ap)) - 1)
    x1 = min(nx, int(math.ceil(x + r_ap)) + 2)
    y0 = max(0, int(math.floor(y - r_ap)) - 1)
    y1 = min(ny, int(math.ceil(y + r_ap)) + 2)
    offs = (np.arange(subpix) + 0.5) / subpix - 0.5
    flux = 0.0
    n_pix = 0.0
    for iy in range(y0, y1):
        for ix in range(x0, x1):
            val = img[iy, ix]
            if not np.isfinite(val):
                continue
            sx = ix + offs[None, :]
            sy = iy + offs[:, None]
            inside = ((sx - x) ** 2 + (sy - y) ** 2) <= r_ap ** 2
            frac = float(inside.mean())
            if frac > 0:
                flux += frac * (val - sky)
                n_pix += frac
    flux_err = sky_sigma * math.sqrt(n_pix) if np.isfinite(sky_sigma) else float("nan")
    snr = flux / flux_err if flux_err and flux_err > 0 else float("nan")
    return {
        "x": float(x), "y": float(y), "r_ap_pix": float(r_ap),
        "sky_median_nanomaggies": sky, "sky_sigma_nanomaggies": sky_sigma,
        "n_pix_aperture": float(n_pix),
        "flux_nanomaggies": float(flux), "flux_err_nanomaggies": float(flux_err),
        "snr": float(snr), "mag_ab": nanomaggies_to_ab(flux),
    }


def nearest_source(sources: Iterable[dict[str, Any]], ra: float, dec: float) -> dict[str, Any] | None:
    """Return the source closest to (ra, dec) with its ``sep_arcsec`` added, or None."""
    best = None
    for s in sources:
        if "ra" not in s or "dec" not in s:
            continue
        sep = angular_separation_arcsec(ra, dec, s["ra"], s["dec"])
        if best is None or sep < best["sep_arcsec"]:
            best = {**s, "sep_arcsec": float(sep)}
    return best


# =========================================================================== host / blend analysis
def match_catalog_positions(catalog: Iterable[dict[str, Any]], ra: float, dec: float,
                            radius_arcsec: float = 15.0, *, ra_key: str = "ra", dec_key: str = "dec") -> list[dict[str, Any]]:
    """Filter a catalogue to sources within ``radius_arcsec`` and annotate separations (sorted)."""
    out = []
    for row in catalog:
        try:
            sep = angular_separation_arcsec(ra, dec, float(row[ra_key]), float(row[dec_key]))
        except (TypeError, ValueError, KeyError):
            continue
        if sep <= radius_arcsec:
            out.append({**row, "sep_arcsec": float(sep)})
    out.sort(key=lambda r: r["sep_arcsec"])
    return out


def blend_dilution_analysis(host_flux: float, neighbors: Iterable[dict[str, Any]], *, band: str = "r",
                            max_sep_arcsec: float = 15.0, aperture_radius_arcsec: float | None = None) -> dict[str, Any]:
    """Quantify flux contamination from neighbours and its effect on a transit depth.

    ``neighbors`` are catalogue rows with ``flux_<band>`` (nanomaggies) and ``sep_arcsec``.
    If the photometric aperture collects the host plus contaminating flux ``F_blend``,
    a transit of true fractional depth ``d_true`` on the host is diluted to
    ``d_obs = d_true * F_host / (F_host + F_blend)``.  The required correction factor
    is therefore ``d_true / d_obs = (F_host + F_blend) / F_host``.
    ``aperture_radius_arcsec`` (if given) restricts the blend sum to neighbours inside
    that radius, approximating the photometric aperture of a transit survey.
    """
    key = f"flux_{band}"
    host = float(host_flux) if host_flux is not None and np.isfinite(host_flux) and host_flux > 0 else float("nan")
    rows = []
    for n in neighbors:
        f = n.get(key)
        sep = n.get("sep_arcsec")
        if f is None or sep is None:
            continue
        f = float(f)
        if not np.isfinite(f) or f <= 0 or float(sep) > max_sep_arcsec:
            continue
        if aperture_radius_arcsec is not None and float(sep) > aperture_radius_arcsec:
            continue
        rows.append({"sep_arcsec": float(sep), "flux": f, "ratio_to_host": f / host if host > 0 else float("nan")})
    f_blend = float(sum(r["flux"] for r in rows))
    f_total = host + f_blend if host > 0 else float("nan")
    host_fraction = host / f_total if f_total and f_total > 0 else float("nan")
    return {
        "band": band,
        "host_flux_nanomaggies": host,
        "host_mag_ab": nanomaggies_to_ab(host),
        "n_neighbors": len(rows),
        "blend_flux_nanomaggies": f_blend,
        "blend_flux_fraction": f_blend / f_total if f_total and f_total > 0 else float("nan"),
        "total_flux_nanomaggies": f_total,
        "host_fraction": host_fraction,
        "depth_correction_factor": (1.0 / host_fraction) if host_fraction and host_fraction > 0 else float("nan"),
        "max_sep_arcsec": max_sep_arcsec,
        "aperture_radius_arcsec": aperture_radius_arcsec,
        "neighbors": sorted(rows, key=lambda r: r["sep_arcsec"]),
    }


def compare_host_records(tractor: dict[str, Any], gaia: dict[str, Any] | None, xmatch: dict[str, Any] | None,
                         ref_ra: float, ref_dec: float) -> dict[str, Any]:
    """Compare the NEA position, the Tractor counterpart and the Gaia DR3 source.

    Returns angular separations, magnitude differences and the Tractor quality flags
    that determine whether the Legacy Survey photometry of a bright host is trustworthy.
    """
    out: dict[str, Any] = {"ref_ra": ref_ra, "ref_dec": ref_dec}
    t_ra, t_dec = float(tractor["ra"]), float(tractor["dec"])
    out["sep_nea_tractor_arcsec"] = angular_separation_arcsec(ref_ra, ref_dec, t_ra, t_dec)
    if gaia:
        g_ra, g_dec = float(gaia["ra"]), float(gaia["dec"])
        out["sep_nea_gaia_arcsec"] = angular_separation_arcsec(ref_ra, ref_dec, g_ra, g_dec)
        out["sep_tractor_gaia_arcsec"] = angular_separation_arcsec(t_ra, t_dec, g_ra, g_dec)
        out["gaia_source_id"] = gaia.get("source_id")
        for k in ("phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "pmra", "pmdec", "ruwe",
                  "astrometric_excess_noise", "astrometric_excess_noise_sig", "phot_variable_flag"):
            if k in gaia:
                out[f"gaia_{k}"] = gaia.get(k)
    if xmatch:
        out["x1p5_distance_arcsec"] = xmatch.get("distance")
        out["x1p5_gaia_id"] = xmatch.get("id2")
        out["x1p5_tractor_ls_id"] = xmatch.get("id1")
        if "sep_tractor_gaia_arcsec" in out and xmatch.get("distance") is not None:
            out["x1p5_vs_direct_sep_diff_arcsec"] = float(xmatch["distance"]) - out["sep_tractor_gaia_arcsec"]
    # magnitude comparisons
    if gaia and gaia.get("phot_g_mean_mag") is not None and tractor.get("mag_g") is not None:
        out["tractor_mag_g_minus_gaia_G"] = float(tractor["mag_g"]) - float(gaia["phot_g_mean_mag"])
    # Tractor quality flags relevant for a bright/saturated star
    for k in ("type", "ref_cat", "ref_id", "maskbits", "fitbits", "mjd_min", "mjd_max",
              "mag_g", "mag_r", "mag_i", "mag_z", "flux_g", "flux_r", "flux_i", "flux_z",
              "snr_g", "snr_r", "snr_i", "snr_z", "rchisq_g", "rchisq_r", "rchisq_i", "rchisq_z",
              "fracmasked_g", "fracmasked_r", "fracmasked_i", "fracmasked_z",
              "anymask_g", "anymask_r", "anymask_i", "anymask_z",
              "allmask_g", "allmask_r", "allmask_i", "allmask_z",
              "nobs_g", "nobs_r", "nobs_i", "nobs_z", "psfdepth_g", "psfdepth_r", "psfdepth_i", "psfdepth_z",
              "psfsize_g", "psfsize_r", "psfsize_i", "psfsize_z",
              "gaia_phot_g_mean_mag", "gaia_phot_bp_mean_mag", "gaia_phot_rp_mean_mag"):
        if k in tractor:
            out[f"tractor_{k}"] = tractor.get(k)
    # photometry reliability assessment
    fm = [tractor.get(f"fracmasked_{b}") for b in "griz"]
    fm = [float(v) for v in fm if v is not None]
    rc = [tractor.get(f"rchisq_{b}") for b in "griz"]
    rc = [float(v) for v in rc if v is not None]
    out["tractor_photometry_masked_fraction_max"] = max(fm) if fm else None
    out["tractor_photometry_rchisq_max"] = max(rc) if rc else None
    out["tractor_photometry_suspect"] = bool((max(fm) > 0.5) if fm else False) or bool((max(rc) > 5.0) if rc else False)
    return out


# =========================================================================== asteroid brightness
def hg_phase_function(alpha_deg: Any, G: float = 0.15) -> tuple[Any, Any]:
    """Bowell et al. (1989) HG phase functions Phi1(alpha), Phi2(alpha)."""
    a = np.radians(np.clip(np.asarray(alpha_deg, dtype=float), 0.0, 179.999))
    t = np.tan(a / 2.0)
    phi1 = np.exp(-3.33 * t ** 0.63)
    phi2 = np.exp(-1.87 * t ** 1.22)
    if np.ndim(alpha_deg) == 0:
        return float(phi1), float(phi2)
    return phi1, phi2


def expected_apparent_magnitude(H: float, r_au: float, delta_au: float, alpha_deg: float, G: float = 0.15) -> dict[str, float]:
    """Predicted V-band apparent magnitude of an asteroid from the HG system.

    ``m = H + 5 log10(r * Delta) - 2.5 log10((1 - G) Phi1(alpha) + G Phi2(alpha))``
    with ``r`` heliocentric and ``Delta`` geocentric distance in au and ``alpha`` the
    Sun-target-observer phase angle in degrees.
    """
    phi1, phi2 = hg_phase_function(alpha_deg, G)
    phase_term = (1.0 - G) * phi1 + G * phi2
    m = float(H) + 5.0 * math.log10(float(r_au) * float(delta_au)) - 2.5 * math.log10(phase_term)
    return {"mag_v": m, "phi1": phi1, "phi2": phi2, "phase_integral": phase_term,
            "distance_modulus": 5.0 * math.log10(float(r_au) * float(delta_au)),
            "phase_function_mag": -2.5 * math.log10(phase_term)}


def extract_sbdb_physical(phys_par: Any) -> dict[str, Any]:
    """Extract H, G, diameter, albedo, rotation period from the SBDB ``phys_par`` list."""
    out: dict[str, Any] = {}
    if not isinstance(phys_par, list):
        return out
    mapping = {"H": "H", "G": "G", "diameter": "diameter_km", "albedo": "albedo", "rot_per": "rot_per_h",
               "GM": "gm_km3_s2", "B-V": "bv", "spec_T": "spectral_type", "spec_B": "spectral_type"}
    for item in phys_par:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if name in mapping and mapping[name] not in out:
            try:
                out[mapping[name]] = float(item.get("value"))
            except (TypeError, ValueError):
                out[mapping[name]] = item.get("value")
    return out


# =========================================================================== Horizons / track
_MJD_EPOCH = dt.datetime(1858, 11, 17, tzinfo=dt.timezone.utc)


def utc_string_to_mjd(text: str) -> float:
    """Parse a Horizons UTC label into MJD.

    Accepts e.g. '2018-Aug-28 00:00', '2016-Jan-02 07:26:24' and
    '2014-Sep-30 05:18:20.448' (Horizons adds seconds when the requested start
    time is not on a round minute).
    """
    s = str(text).strip()
    parts = s.split()
    if not parts:
        raise ValueError("empty date string")
    date_part = parts[0]
    time_part = parts[1] if len(parts) > 1 else "00:00:00"
    d = None
    for dfmt in ("%Y-%b-%d", "%Y-%m-%d"):
        try:
            d = dt.datetime.strptime(date_part, dfmt)
            break
        except ValueError:
            continue
    if d is None:
        raise ValueError(f"unrecognised Horizons date string {text!r}")
    tparts = time_part.split(":")
    try:
        hh = float(tparts[0]) if len(tparts) > 0 and tparts[0] else 0.0
        mm = float(tparts[1]) if len(tparts) > 1 and tparts[1] else 0.0
        ss = float(tparts[2]) if len(tparts) > 2 and tparts[2] else 0.0
    except ValueError as exc:
        raise ValueError(f"unrecognised Horizons time in {text!r}") from exc
    base = dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
    return (base - _MJD_EPOCH).total_seconds() / 86400.0 + (hh * 3600.0 + mm * 60.0 + ss) / 86400.0


def horizons_date_key(record: dict[str, Any]) -> str | None:
    """Return the date/time column name of a parsed Horizons CSV row (any precision)."""
    for k in record:
        if str(k).startswith("Date__(UT)") or str(k).startswith("Date__(TDB)") or k in ("Date", "date"):
            return k
    return None


def mjd_to_utc_string(mjd: float, *, seconds: bool = False) -> str:
    """MJD -> 'YYYY-MM-DD HH:MM' (UTC), or with seconds if requested."""
    d = _MJD_EPOCH + dt.timedelta(days=float(mjd))
    return d.strftime("%Y-%m-%d %H:%M:%S" if seconds else "%Y-%m-%d %H:%M")


def mjd_to_jd(mjd: float) -> float:
    return float(mjd) + MJD_OFFSET


def jd_to_mjd(jd: float) -> float:
    return float(jd) - MJD_OFFSET


def _to_float(v: Any) -> float | None:
    try:
        if v is None:
            return None
        s = str(v).strip()
        if not s:
            return None
        return float(s)
    except (TypeError, ValueError):
        return None


def _sexagesimal_to_deg(text: str) -> float:
    s = str(text).strip().replace('"', "").replace("'", "")
    sign = -1.0 if s.startswith("-") else 1.0
    parts = [p for p in s.lstrip("+-").replace(":", " ").split() if p]
    vals = [float(p) for p in parts]
    if not vals:
        raise ValueError(f"cannot parse sexagesimal {text!r}")
    deg = vals[0]
    if len(vals) > 1:
        deg += vals[1] / 60.0
    if len(vals) > 2:
        deg += vals[2] / 3600.0
    return sign * deg


def parse_horizons_rows(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalise Horizons CSV rows into typed records.

    Handles the column names returned for ``QUANTITIES='1,19,20,24'``
    (``R.A._(ICRF)``, ``DEC__(ICRF)``, ``r``, ``delta``, ``S-T-O``) and the
    ``'1,20,24'`` variant without ``r``.  ``S-T-O`` is the Sun-target-observer
    phase angle in degrees; its absolute value is used.
    """
    out: list[dict[str, Any]] = []
    for rec in records:
        dkey = horizons_date_key(rec)
        date = rec.get(dkey) if dkey else None
        if not date:
            continue
        ra_s = rec.get("R.A._(ICRF)") or rec.get("R.A._(ICRF)__DEC")
        dec_s = rec.get("DEC__(ICRF)") or rec.get("DEC__(ICRF)")
        if ra_s is None or dec_s is None:
            continue
        ra = _sexagesimal_to_deg(ra_s)
        dec = _sexagesimal_to_deg(dec_s)
        mjd = utc_string_to_mjd(date)
        alpha = _to_float(rec.get("S-T-O"))
        out.append({
            "date": str(date).strip(),
            "mjd": mjd,
            "jd": mjd_to_jd(mjd),
            "ra_deg": ra,
            "dec_deg": dec,
            "r_au": _to_float(rec.get("r")),
            "delta_au": _to_float(rec.get("delta")),
            "deldot_kms": _to_float(rec.get("deldot")),
            "rdot_kms": _to_float(rec.get("rdot")),
            "phase_angle_deg": abs(alpha) if alpha is not None else None,
        })
    return out


def interpolate_track(track: list[dict[str, Any]], mjd: float) -> dict[str, Any]:
    """Linearly interpolate an ephemeris track (unwrapped RA, Dec) at an arbitrary MJD."""
    if not track:
        raise ValueError("empty track")
    m = np.array([t["mjd"] for t in track], dtype=float)
    ra = np.array([t["ra_deg"] for t in track], dtype=float)
    dec = np.array([t["dec_deg"] for t in track], dtype=float)
    ra_unwrapped = ra[0] + np.concatenate([[0.0], np.cumsum(wrap_ra_delta(np.diff(ra)))])
    in_span = bool(m[0] <= mjd <= m[-1])
    ra_i = float(np.interp(mjd, m, ra_unwrapped)) % 360.0
    dec_i = float(np.interp(mjd, m, dec))
    return {"mjd": float(mjd), "ra_deg": ra_i, "dec_deg": dec_i, "in_span": in_span}


def point_in_brick(ra: float, dec: float, brick: dict[str, Any]) -> bool:
    """True if (ra, dec) lies inside the brick's RA/Dec bounds (handles RA wrap)."""
    ra1, ra2 = float(brick["ra1"]), float(brick["ra2"])
    dec1, dec2 = float(brick["dec1"]), float(brick["dec2"])
    if not (dec1 <= dec <= dec2):
        return False
    if ra1 <= ra2:
        return ra1 <= ra <= ra2
    return ra >= ra1 or ra <= ra2  # brick straddles RA = 0


def find_brick_crossings(track: list[dict[str, Any]], bricks: list[dict[str, Any]], *, nsub: int = 60,
                         t_start: float | None = None, t_stop: float | None = None) -> list[dict[str, Any]]:
    """Find where a linearly interpolated sky track enters successive bricks.

    Each 10-day (or whatever) track segment is subdivided into ``nsub`` linear
    sub-steps; a crossing is recorded whenever the sub-step midpoint falls inside a
    brick different from the previously recorded brick.  Crossings are returned in
    time order with the interpolated MJD, RA and Dec.
    """
    if not track:
        return []
    m = np.array([t["mjd"] for t in track], dtype=float)
    ra = np.array([t["ra_deg"] for t in track], dtype=float)
    dec = np.array([t["dec_deg"] for t in track], dtype=float)
    ra_unwrapped = ra[0] + np.concatenate([[0.0], np.cumsum(wrap_ra_delta(np.diff(ra)))])
    t0 = float(m[0] if t_start is None else t_start)
    t1 = float(m[-1] if t_stop is None else t_stop)
    # pre-index bricks by dec band for speed
    brick_list = []
    for b in bricks:
        brick_list.append((float(b["ra1"]), float(b["ra2"]), float(b["dec1"]), float(b["dec2"]), b))
    crossings: list[dict[str, Any]] = []
    for i in range(len(track) - 1):
        if m[i + 1] < t0 or m[i] > t1:
            continue
        for k in range(nsub):
            fm = (k + 0.5) / nsub
            mm = m[i] + (m[i + 1] - m[i]) * fm
            if mm < t0 or mm > t1:
                continue
            r_unwrapped = float(ra_unwrapped[i] + (ra_unwrapped[i + 1] - ra_unwrapped[i]) * fm)
            r = r_unwrapped % 360.0
            d = float(dec[i] + (dec[i + 1] - dec[i]) * fm)
            for ra1, ra2, dec1, dec2, b in brick_list:
                if not (dec1 <= d <= dec2):
                    continue
                inside = (ra1 <= r <= ra2) if ra1 <= ra2 else (r >= ra1 or r <= ra2)
                if inside:
                    if not crossings or crossings[-1]["brickname"] != b.get("brickname"):
                        # linear interpolation of the crossing epoch to the sub-step midpoint
                        crossings.append({
                            "brickname": b.get("brickname"),
                            "brickid": b.get("brickid"),
                            "segment_index": i,
                            "mjd": float(mm),
                            "ra_deg": r,
                            "ra_unwrapped_deg": r_unwrapped,
                            "dec_deg": d,
                            "ra1": ra1, "ra2": ra2, "dec1": dec1, "dec2": dec2,
                        })
                    break
    return crossings


def select_crossing_subset(crossings: list[dict[str, Any]], n: int = 4,
                           quantiles: tuple[float, ...] = (0.12, 0.37, 0.62, 0.87)) -> list[dict[str, Any]]:
    """Deterministically pick ``n`` crossings spread across the crossing sequence."""
    total = len(crossings)
    if total == 0:
        return []
    if total <= n:
        return list(crossings)
    qs = quantiles if len(quantiles) == n else tuple((i + 0.5) / n for i in range(n))
    idx: list[int] = []
    for q in qs:
        j = int(round(q * (total - 1)))
        while j in idx and j < total - 1:
            j += 1
        while j in idx and j > 0:
            j -= 1
        idx.append(j)
    return [crossings[j] for j in sorted(idx)]


def brick_mjd_coverage(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarise Tractor rows' mjd_min/mjd_max for a brick."""
    if not rows:
        return {"n_rows": 0, "mjd_min": None, "mjd_max": None, "span_days": None}
    r = rows[0]
    n = r.get("n", r.get("n_rows", r.get("count")))
    mn = r.get("mjd_min")
    mx = r.get("mjd_max")
    mn_f = float(mn) if mn is not None else None
    mx_f = float(mx) if mx is not None else None
    return {"n_rows": int(n) if n is not None else None, "mjd_min": mn_f, "mjd_max": mx_f,
            "span_days": (mx_f - mn_f) if (mn_f is not None and mx_f is not None) else None}


def epoch_in_brick_coverage(mjd: float, coverage: dict[str, Any], *, pad_days: float = 0.0) -> bool:
    """True if an epoch falls inside the brick's [mjd_min, mjd_max] coverage."""
    mn, mx = coverage.get("mjd_min"), coverage.get("mjd_max")
    if mn is None or mx is None:
        return False
    return (mn - pad_days) <= mjd <= (mx + pad_days)


def visit_epochs_from_pairs(rows: list[dict[str, Any]], *, brickid: int | None = None,
                            decimals: int = 4) -> list[float]:
    """Distinct contributing-exposure epochs from Tractor ``(mjd_min, mjd_max, n)`` pairs.

    Every distinct value of ``mjd_min`` and ``mjd_max`` among a brick's Tractor rows is
    the mid-time of an exposure that contributed to that brick.  Collecting the unique
    values therefore approximates the list of visit epochs (to ``10**-decimals`` days).
    """
    vals: set[float] = set()
    for r in rows:
        if brickid is not None and r.get("brickid") is not None and int(r["brickid"]) != int(brickid):
            continue
        for key in ("mjd_min", "mjd_max"):
            v = r.get(key)
            if v is None:
                continue
            try:
                fv = float(v)
            except (TypeError, ValueError):
                continue
            if np.isfinite(fv):
                vals.add(round(fv, decimals))
    return sorted(vals)


def cluster_epochs(epochs: Iterable[float], tol_days: float = 0.05) -> list[float]:
    """Merge epoch values that differ by less than ``tol_days`` (same exposure/visit).

    Tractor ``mjd_min``/``mjd_max`` values for different sources in the same exposure
    can differ by ~1e-3 day (sub-pixel header rounding); clustering within 0.05 day
    (~1.2 h) returns one representative (median) epoch per visit.
    """
    vals = sorted(float(e) for e in epochs if e is not None and np.isfinite(float(e)))
    if not vals:
        return []
    clusters: list[list[float]] = [[vals[0]]]
    for v in vals[1:]:
        if v - clusters[-1][-1] <= tol_days:
            clusters[-1].append(v)
        else:
            clusters.append([v])
    return [float(np.median(c)) for c in clusters]


def nearest_epoch(epochs: Iterable[float], mjd: float) -> dict[str, Any]:
    """Return the epoch closest to ``mjd`` and the absolute time difference in days."""
    eps = [float(e) for e in epochs]
    if not eps:
        return {"mjd": None, "abs_dt_days": None}
    best = min(eps, key=lambda e: abs(e - float(mjd)))
    return {"mjd": best, "abs_dt_days": abs(best - float(mjd))}


# =========================================================================== detection verdicts
def detection_verdict(expected_mag: float | None, depth5_mag: float | None, nearest: dict[str, Any] | None, *,
                      search_radius_arcsec: float = 2.0, snr_threshold: float = 5.0,
                      mag_tolerance: float = 1.5) -> dict[str, Any]:
    """Turn expected brightness, survey depth and a nearby source into an honest verdict.

    A source is only called a brightness-consistent *candidate* if it lies within
    ``search_radius_arcsec`` of the prediction, has SNR >= ``snr_threshold`` and is
    not more than ``mag_tolerance`` magnitudes fainter than the predicted asteroid
    magnitude.  Even then a coadd detection is only a candidate (a stationary
    background object is the simpler explanation).  All other nearby sources are
    reported as too faint to be the predicted object, and the run is a non-detection.
    """
    expected_above = None
    if expected_mag is not None and depth5_mag is not None and np.isfinite(expected_mag) and np.isfinite(depth5_mag):
        expected_above = bool(expected_mag < depth5_mag)  # smaller magnitude = brighter
    sep = float(nearest["sep_arcsec"]) if nearest is not None and nearest.get("sep_arcsec") is not None else None
    snr = float(nearest.get("snr", nearest.get("peak_snr"))) if nearest is not None else None
    mag = nearest.get("mag_ab") if nearest is not None else None
    mag = float(mag) if mag is not None and np.isfinite(mag) else None
    within = sep is not None and sep <= search_radius_arcsec
    near_detected = bool(within and snr is not None and snr >= snr_threshold)
    consistent = False
    if near_detected:
        if expected_mag is not None and mag is not None:
            consistent = bool(mag <= float(expected_mag) + mag_tolerance)
        elif expected_above is True:
            consistent = True
    if near_detected and consistent:
        verdict = "candidate_source_near_prediction"
        expl = ("A source within the search radius has a brightness roughly consistent with the predicted asteroid. "
                "In a coadd this is only a candidate: a stationary background source at the same position is the "
                "simpler explanation and single-epoch imaging is required to confirm it.")
    elif near_detected:
        delta = (mag - float(expected_mag)) if (mag is not None and expected_mag is not None) else None
        verdict = "faint_source_near_prediction_not_expected_object"
        expl = ("A source is detected within the search radius but it is "
                + (f"{delta:.1f} mag fainter than the predicted asteroid brightness" if delta is not None
                   else "much fainter than the predicted asteroid")
                + "; it is not consistent with the asteroid and is most likely a background object.")
        if expected_above is False:
            expl = ("A source is detected within the search radius but the asteroid was predicted to be fainter than "
                    "the survey depth; the source is most likely a stationary background object.")
    elif expected_above is False:
        verdict = "non_detection_expected_too_faint"
        expl = ("No source at the predicted position, and the predicted brightness is fainter than the 5-sigma "
                "point-source depth: a non-detection is the expected outcome.")
    elif expected_above is True:
        verdict = "non_detection_below_expected_brightness"
        expl = ("No source at the predicted position even though the asteroid was predicted to be brighter than "
                "the 5-sigma depth. This is expected for a moving object in a median coadd (transient/moving "
                "sources are rejected) or if no contributing exposure coincides with the crossing epoch.")
    else:
        verdict = "no_source_near_prediction"
        expl = "No source within the search radius; expected brightness could not be compared with the depth."
    return {
        "verdict": verdict,
        "explanation": expl,
        "source_within_search_radius": bool(near_detected),
        "consistent_with_asteroid_brightness": bool(consistent),
        "candidate_detection": bool(near_detected and consistent),
        "expected_above_depth": expected_above,
        "expected_mag": float(expected_mag) if expected_mag is not None and np.isfinite(expected_mag) else None,
        "depth5_mag": float(depth5_mag) if depth5_mag is not None and np.isfinite(depth5_mag) else None,
        "nearest_sep_arcsec": sep,
        "nearest_snr": snr,
        "nearest_mag_ab": mag,
    }


# =========================================================================== plotting
def make_wasp39_plot(path, cutout: dict[str, Any], *, host_xy: tuple[float, float], host_label: str = "Tractor host",
                     tractor_sources: list[dict[str, Any]] | None = None, gaia_xy: tuple[float, float] | None = None,
                     title: str = "WASP-39 in Legacy Survey DR10") -> None:
    """Two-panel figure: griz RGB composite and r-band cutout with catalogue overlays."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    data = np.asarray(cutout["data"], dtype=float)
    bands = cutout["bands"]
    wcs = cutout["wcs"]
    meta = cutout["meta"]
    bidx = {b: i for i, b in enumerate(bands)}

    def norm_band(name: str) -> np.ndarray:
        if name not in bidx:
            return np.zeros_like(data[0])
        im = data[bidx[name]]
        finite = np.isfinite(im)
        vals = im[finite]
        lo, hi = np.percentile(vals, [5, 99.7])
        lo = max(lo, 0.0)
        if hi <= lo:
            hi = lo + 1.0
        return np.clip((im - lo) / (hi - lo), 0.0, 1.0) ** 0.5

    rgb = np.dstack([norm_band("i"), norm_band("r"), norm_band("g")])  # i->R, r->G, g->B
    ny, nx = data.shape[1], data.shape[2]
    pixscale = meta.get("pixel_scale_arcsec", LS_PIXSCALE_ARCSEC)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 6.4))
    ax = axes[0]
    ax.imshow(rgb, origin="lower", interpolation="nearest")
    ax.set_title("griz RGB (i→R, r→G, g→B), asinh-like stretch")
    ax.set_xlabel("x pixel (0-based)")
    ax.set_ylabel("y pixel (0-based)")
    ax = axes[1]
    r_img = data[bidx.get("r", 0)]
    finite = np.isfinite(r_img)
    lo, hi = np.percentile(r_img[finite], [5, 99.5])
    ax.imshow(np.arcsinh(np.clip((r_img - lo) / max(hi - lo, 1e-6) * 10.0, 0, None)), origin="lower",
              cmap="gray_r", interpolation="nearest")
    ax.set_title("r band (nanomaggies, arcsinh stretch)")
    ax.set_xlabel("x pixel (0-based)")
    ax.set_ylabel("y pixel (0-based)")
    # overlays on both panels
    for a in axes:
        for s in (tractor_sources or []):
            sx, sy = sky_to_pixel(wcs, float(s["ra"]), float(s["dec"]))
            if -1 <= sx <= nx and -1 <= sy <= ny:
                is_host = abs(sx - host_xy[0]) < 0.6 and abs(sy - host_xy[1]) < 0.6
                if not is_host:
                    a.plot(sx, sy, "s", ms=9, mfc="none", mec="#00e5ff", mew=1.3)
                    a.text(sx + 2.5, sy + 2.0, f"{s.get('sep_arcsec', 0):.1f}\"", color="#00e5ff", fontsize=8)
        a.plot(host_xy[0], host_xy[1], "+", ms=14, color="#ff3b30", mew=2.0, label=host_label)
        a.add_patch(Circle(host_xy, 15.0 / pixscale, fill=False, ls="--", lw=1.0, ec="#ffd60a"))
        if gaia_xy is not None:
            a.plot(gaia_xy[0], gaia_xy[1], "x", ms=10, color="#34c759", mew=1.6, label="Gaia DR3 position")
    axes[1].legend(loc="upper right", fontsize=8, framealpha=0.7)
    fig.suptitle(title, fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def make_asteroid_plot(path, track: list[dict[str, Any]], crossings: list[dict[str, Any]],
                       selected: list[dict[str, Any]], stamps: list[dict[str, Any]], *,
                       title: str = "(433) Eros vs Legacy Survey DR10 bricks") -> None:
    """Left: sky track with brick crossings and selected bricks. Right: cutout stamps.

    ``stamps`` is a list of dicts with keys ``image`` (2-D r-band array), ``brickname``,
    ``mjd``, ``expected_mag``, ``depth_ab``, ``verdict``, ``search_radius_pix``,
    ``label`` (e.g. 'mjd_min' / 'crossing' / 'mjd_max') and ``snr_center``.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    fig = plt.figure(figsize=(14, 8.2))
    gs = fig.add_gridspec(2, 4, width_ratios=[1.9, 1, 1, 1], hspace=0.42, wspace=0.32)
    ax = fig.add_subplot(gs[:, 0])
    ra = np.array([t["ra_deg"] for t in track], dtype=float)
    dec = np.array([t["dec_deg"] for t in track], dtype=float)
    # unwrap RA around the selected window for a continuous line
    ra_un = ra[0] + np.concatenate([[0.0], np.cumsum(wrap_ra_delta(np.diff(ra)))])
    sc = ax.scatter(ra_un, dec, c=[t["mjd"] for t in track], s=9, cmap="viridis", zorder=2)
    ax.plot(ra_un, dec, "-", color="#888888", lw=0.6, zorder=1)
    cb = fig.colorbar(sc, ax=ax, pad=0.015, fraction=0.045)
    cb.set_label("MJD (UTC)")
    # use the unwrapped RA stored by find_brick_crossings so crossings sit on the right loop of the track
    cx_u = np.array([c.get("ra_unwrapped_deg", c["ra_deg"]) for c in crossings], dtype=float)
    cy = np.array([c["dec_deg"] for c in crossings], dtype=float)
    ax.scatter(cx_u, cy, s=5, color="#ff9500", alpha=0.7, label=f"brick crossings (n={len(crossings)})", zorder=3)
    label_offsets = [(8, 10), (8, -16), (-64, 14), (-64, -18), (8, 22), (-64, 26)]
    for i, c in enumerate(selected):
        sx = float(c.get("ra_unwrapped_deg", c["ra_deg"]))
        ax.scatter([sx], [c["dec_deg"]], marker="*", s=170, color="#ff2d55", edgecolor="black", linewidth=0.6, zorder=4)
        ax.annotate(f"#{i + 1} {c['brickname']}", (sx, c["dec_deg"]), textcoords="offset points",
                    xytext=label_offsets[i % len(label_offsets)], fontsize=8, color="#b00020")
    ax.set_xlabel("RA (deg, unwrapped near the track; RA increases to the left)")
    ax.set_ylabel("Dec (deg)")
    ax.invert_xaxis()
    ax.set_title("(433) Eros track 2014-2019 (Horizons, 10 d steps)\nand DR10 bricks crossed in the matched apparition window")
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.25)
    # stamps: up to 4 panels (one per stamp), laid out in the right-hand columns
    n = max(1, len(stamps))
    cols = 3
    for i, st in enumerate(stamps[:6]):
        r, cidx = divmod(i, cols)
        a = fig.add_subplot(gs[r, 1 + cidx])
        im = np.asarray(st["image"], dtype=float)
        finite = np.isfinite(im)
        if finite.sum() > 0:
            lo, hi = np.percentile(im[finite], [5, 99.5])
            disp = np.arcsinh(np.clip((im - lo) / max(hi - lo, 1e-6) * 8.0, 0, None))
            a.imshow(disp, origin="lower", cmap="gray_r", interpolation="nearest")
        ny, nx = im.shape
        a.plot(nx / 2 - 0.5, ny / 2 - 0.5, "+", color="#ff2d55", ms=13, mew=1.8)
        a.add_patch(Circle((nx / 2 - 0.5, ny / 2 - 0.5), st.get("search_radius_pix", 2.0 / LS_PIXSCALE_ARCSEC),
                           fill=False, ls="--", ec="#00e5ff", lw=1.0))
        a.set_xticks([])
        a.set_yticks([])
        ttl = f"{st['brickname']} [{st.get('label', '')}]\nMJD {st['mjd']:.2f}"
        a.set_title(ttl, fontsize=8)
        sub = (f"exp {st['expected_mag']:.1f} vs depth {st['depth_ab']:.1f}\n"
               if st.get("expected_mag") is not None and st.get("depth_ab") is not None else "")
        sub += st.get("short_verdict", "")
        a.set_xlabel(sub, fontsize=7.2)
    fig.suptitle(title, fontsize=12)
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
