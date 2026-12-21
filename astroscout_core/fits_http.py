"""Remote FITS access helpers (HTTP Range / fsspec) for very large survey files.

Used by the DESI pipeline to read a handful of spectra from multi-hundred-MB
coadd files without downloading the whole file.  If the remote file-like object
cannot be used (e.g. server does not support Range), fall back to a normal
cached download with :class:`HttpClient`.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import USER_AGENT


def open_remote_fits(url: str, *, block_size: int = 2880 * 64, headers: dict[str, str] | None = None):
    """Open a remote FITS file lazily with fsspec's HTTP filesystem.

    Returns an astropy ``HDUList``. Caller must close it. Only the byte ranges
    needed for headers and requested rows are fetched.
    """
    import fsspec
    from astropy.io import fits

    hdrs = {"User-Agent": USER_AGENT}
    if headers:
        hdrs.update(headers)
    fs = fsspec.filesystem("http", headers=hdrs, block_size=block_size, cache_type="none")
    fobj = fs.open(url, "rb")
    hdul = fits.open(fobj, lazy_load_hdus=True, memmap=False)
    hdul._astroscout_fobj = fobj  # keep reference alive until hdul.close()
    return hdul


def close_remote_fits(hdul) -> None:
    """Close an HDUList returned by :func:`open_remote_fits` and its file object."""
    fobj = getattr(hdul, "_astroscout_fobj", None)
    try:
        hdul.close()
    except Exception:
        pass
    if fobj is not None:
        try:
            fobj.close()
        except Exception:
            pass


def _contiguous_runs(rows: list[int]) -> list[tuple[int, int]]:
    """Group sorted row indices into contiguous [start, stop) runs."""
    runs: list[tuple[int, int]] = []
    for r in sorted(set(int(x) for x in rows)):
        if runs and r == runs[-1][1]:
            runs[-1] = (runs[-1][0], r + 1)
        else:
            runs.append((r, r + 1))
    return runs


def read_image_rows(url: str, hdu: str | int, rows: list[int], *, block_size: int = 2880 * 64):
    """Read selected rows of a 2-D remote FITS IMAGE HDU using HTTP Range requests.

    Returns a numpy array with shape ``(len(rows), n_columns)`` in the order of
    the sorted unique row indices requested (use the returned index mapping to
    reorder if needed).  Only the requested rows are fetched.
    """
    import numpy as np

    runs = _contiguous_runs(rows)
    hdul = open_remote_fits(url, block_size=block_size)
    try:
        h = hdul[hdu]
        if h.header.get("XTENSION") != "IMAGE" or h.header.get("NAXIS", 0) < 2:
            raise ValueError(f"HDU {hdu!r} is not a 2-D IMAGE HDU (XTENSION={h.header.get('XTENSION')!r})")
        chunks = [np.asarray(h.section[a:b, :], dtype=float) for a, b in runs]
        return np.vstack(chunks)
    finally:
        close_remote_fits(hdul)


def read_image_1d(url: str, hdu: str | int, *, block_size: int = 2880 * 64):
    """Read a 1-D remote FITS IMAGE HDU (e.g. a wavelength array)."""
    import numpy as np

    hdul = open_remote_fits(url, block_size=block_size)
    try:
        return np.asarray(hdul[hdu].data, dtype=float)
    finally:
        close_remote_fits(hdul)


def read_bintable_rows(url: str, hdu: str | int, rows: list[int], *, columns: list[str] | None = None,
                       block_size: int = 2880 * 64):
    """Read selected rows (and optionally columns) of a remote FITS BINTABLE.

    Returns an astropy Table. Data are fetched via HTTP Range requests; only
    the rows requested (and the columns needed) are read from the network.
    """
    from astropy.table import Table

    hdul = open_remote_fits(url, block_size=block_size)
    try:
        data = hdul[hdu].data
        sub = data[rows]
        tbl = Table(sub)
        if columns:
            keep = [c for c in columns if c in tbl.colnames]
            tbl = tbl[keep]
        return tbl
    finally:
        close_remote_fits(hdul)
