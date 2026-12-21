"""Reusable archive query helpers used across AstroScout pipelines.

Every helper returns ``(records, response)`` (or ``(payload, response)`` for
JSON APIs) so the caller can attach the exact raw :class:`HttpResponse` to an
evidence record.
"""
from __future__ import annotations

import io
import json
import re
from typing import Any

from astropy.io import fits as _fits  # noqa: F401  (re-exported for convenience)
from astropy.table import Table

from .net import HttpClient, HttpResponse
from .util import to_jsonable

# --------------------------------------------------------------------------- URLs
EXOPLANET_ARCHIVE_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALAB_TAP = "https://datalab.noirlab.edu/tap/sync"
VIZIER_ASU = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
MAST_INVOKE = "https://mast.stsci.edu/api/v0/invoke"
MAST_DOWNLOAD = "https://mast.stsci.edu/api/v0.1/Download/file"
SBDB_API = "https://ssd-api.jpl.nasa.gov/sbdb.api"
SBDB_QUERY_API = "https://ssd-api.jpl.nasa.gov/sbdb_query.api"
HORIZONS_API = "https://ssd.jpl.nasa.gov/api/horizons.api"
MPC_GET_OBS = "https://data.minorplanetcenter.net/api/get-obs"
FINK_API = "https://api.lsst.fink-portal.org"
LEGACY_CUTOUT = "https://www.legacysurvey.org/viewer/cutout.fits"


# --------------------------------------------------------------------------- parsing helpers
def _clean(v: Any) -> Any:
    """Convert numpy/masked values into plain Python values."""
    try:
        import numpy as np
        if np.ma.is_masked(v):
            return None
        if isinstance(v, np.generic):
            v = v.item()
        if isinstance(v, bytes):
            return v.decode("utf-8", errors="replace")
        if isinstance(v, float) and (v != v):  # NaN
            return None
    except Exception:
        pass
    return v


def table_to_records(tbl: Table) -> list[dict[str, Any]]:
    cols = list(tbl.colnames)
    out: list[dict[str, Any]] = []
    for row in tbl:
        out.append({c: _clean(row[c]) for c in cols})
    return out


def parse_votable(text: str) -> tuple[list[dict[str, Any]], str | None]:
    """Parse a VOTable string. Returns (records, error_message_or_None)."""
    m = re.search(r'<INFO\s+name="QUERY_STATUS"\s+value="([^"]*)"', text)
    status = m.group(1) if m else None
    if status and status.upper() not in ("OK",):
        em = re.search(r'<INFO\s+name="QUERY_STATUS"\s+value="[^"]*"[^>]*>\s*([^<]*)', text)
        return [], (em.group(1).strip() if em else f"QUERY_STATUS={status}")
    if "<VOTABLE" not in text:
        return [], "response is not a VOTable"
    try:
        tbl = Table.read(io.BytesIO(text.encode("utf-8")), format="votable")
    except Exception as exc:  # pragma: no cover - defensive
        return [], f"VOTable parse error: {exc}"
    return table_to_records(tbl), None


def parse_tsv(text: str) -> list[dict[str, Any]]:
    """Parse a VizieR ASU TSV response (lines starting with '#' are comments)."""
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 2:
        return []
    headers = [h.strip() for h in lines[0].split("\t")]
    out: list[dict[str, Any]] = []
    for ln in lines[1:]:
        parts = ln.split("\t")
        if len(parts) < len(headers):
            parts += [""] * (len(headers) - len(parts))
        rec: dict[str, Any] = {}
        for h, v in zip(headers, parts):
            v = v.strip()
            if v == "":
                rec[h] = None
                continue
            # strip VizieR trailing unit annotations like "1.23 [mas]" only in numeric columns
            try:
                rec[h] = float(v)
            except ValueError:
                rec[h] = v
        out.append(rec)
    return out


def parse_json_tap(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert Gaia-style TAP JSON ({metadata:[{name}], data:[[...]]}) to records."""
    names = [m.get("name") for m in payload.get("metadata", [])]
    rows = payload.get("data", [])
    return [{n: _clean(v) for n, v in zip(names, row)} for row in rows]


# --------------------------------------------------------------------------- TAP services
def exoplanet_archive_tap(client: HttpClient, adql: str, *, timeout: float = 120, cache_key: str | None = None) -> tuple[list[dict[str, Any]], HttpResponse]:
    resp = client.get(EXOPLANET_ARCHIVE_TAP, params={"query": adql, "format": "json"}, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"Exoplanet Archive TAP error {resp.status_code}: {resp.text[:300]}")
    try:
        payload = resp.json()
    except Exception:
        raise RuntimeError(f"Exoplanet Archive TAP returned non-JSON ({resp.content_type}): {resp.text[:300]}")
    if isinstance(payload, dict):
        raise RuntimeError(f"Exoplanet Archive TAP error payload: {json.dumps(payload)[:300]}")
    return payload, resp


def gaia_tap(client: HttpClient, adql: str, *, timeout: float = 240, cache_key: str | None = None) -> tuple[list[dict[str, Any]], HttpResponse]:
    resp = client.get(GAIA_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
                      timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"Gaia TAP HTTP {resp.status_code}: {resp.text[:300]}")
    payload = resp.json()
    if isinstance(payload, dict) and "metadata" not in payload and "data" not in payload:
        raise RuntimeError(f"Gaia TAP error payload: {json.dumps(payload)[:300]}")
    return parse_json_tap(payload), resp


def datalab_tap(client: HttpClient, adql: str, *, timeout: float = 240, cache_key: str | None = None,
                retries: int = 4, retry_wait: float = 8.0) -> tuple[list[dict[str, Any]], HttpResponse]:
    """Query NOIRLab Astro Data Lab TAP. The service occasionally reports a JDBC
    connection-pool timeout under load; retry those transient errors a few times."""
    import time as _time

    last_err = ""
    resp: HttpResponse | None = None
    for attempt in range(max(1, retries)):
        resp = client.get(DATALAB_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": adql},
                          timeout=timeout, cache_key=cache_key)
        if not resp.ok:
            last_err = f"Data Lab TAP HTTP {resp.status_code}: {resp.text[:300]}"
        else:
            records, err = parse_votable(resp.text)
            if not err:
                return records, resp
            last_err = f"Data Lab TAP query failed: {err}"
            if "pool error" not in err and "Timeout waiting" not in err and "CannotGetJdbcConnection" not in err:
                break
        if attempt < retries - 1:
            _time.sleep(retry_wait * (attempt + 1))
    raise RuntimeError(last_err)


def vizier_asu(client: HttpClient, params: dict[str, Any], *, timeout: float = 120, cache_key: str | None = None) -> tuple[list[dict[str, Any]], HttpResponse]:
    resp = client.get(VIZIER_ASU, params=params, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"VizieR ASU HTTP {resp.status_code}: {resp.text[:300]}")
    return parse_tsv(resp.text), resp


# --------------------------------------------------------------------------- MAST
def mast_query(client: HttpClient, request: dict[str, Any], *, timeout: float = 120, cache_key: str | None = None) -> tuple[dict[str, Any], HttpResponse]:
    """POST a MAST API request; returns (parsed_json, response)."""
    resp = client.post(MAST_INVOKE, data={"request": json.dumps(request)}, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"MAST API HTTP {resp.status_code}: {resp.text[:300]}")
    payload = resp.json()
    if payload.get("status") not in (None, "COMPLETE"):
        raise RuntimeError(f"MAST API status {payload.get('status')}: {payload.get('msg')}")
    return payload, resp


def mast_download_url(data_url: str) -> str:
    """Turn a MAST dataURL (e.g. 'mast:TESS/product/x.fits') into a download URL."""
    return f"{MAST_DOWNLOAD}?uri={data_url}"


# --------------------------------------------------------------------------- Solar System
def sbdb_lookup(client: HttpClient, designation: str, *, timeout: float = 60, cache_key: str | None = None) -> tuple[dict[str, Any], HttpResponse]:
    resp = client.get(SBDB_API, params={"sstr": designation, "phys-par": 1, "ca-data": 1}, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"SBDB HTTP {resp.status_code}: {resp.text[:300]}")
    payload = resp.json()
    if "object" not in payload:
        raise RuntimeError(f"SBDB lookup failed for {designation!r}: {resp.text[:300]}")
    return payload, resp


def sexagesimal_to_deg(text: str) -> float:
    """Convert '18 37 02.38' / '-34 46 44.3' / '18:37:02.38' to decimal degrees (sign-aware)."""
    s = str(text).strip().replace('"', "").replace("'", "")
    sign = -1.0 if s.startswith("-") else 1.0
    parts = re.split(r"[:\s]+", s.lstrip("+-").strip())
    vals = [float(p) for p in parts if p != ""]
    if not vals:
        raise ValueError(f"cannot parse sexagesimal {text!r}")
    deg = vals[0]
    if len(vals) > 1:
        deg += vals[1] / 60.0
    if len(vals) > 2:
        deg += vals[2] / 3600.0
    return sign * deg


def horizons_ephemeris(client: HttpClient, command: str, *, start: str, stop: str, step: str,
                       center: str = "500@399", quantities: str = "1,20", extra: dict[str, Any] | None = None,
                       timeout: float = 90, cache_key: str | None = None) -> tuple[list[dict[str, Any]], HttpResponse]:
    """Query JPL Horizons for observer-table ephemerides with CSV output.

    Returns records with keys parsed from the CSV header (e.g. 'JDTDB', 'RA', 'DEC', 'delta', 'alpha').
    """
    params: dict[str, Any] = {
        "format": "json", "COMMAND": f"'{command}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'OBSERVER'", "CENTER": f"'{center}'", "START_TIME": f"'{start}'",
        "STOP_TIME": f"'{stop}'", "STEP_SIZE": f"'{step}'", "QUANTITIES": f"'{quantities}'",
        "CSV_FORMAT": "'YES'",
    }
    if extra:
        params.update(extra)
    resp = client.get(HORIZONS_API, params=params, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"Horizons HTTP {resp.status_code}: {resp.text[:300]}")
    payload = resp.json()
    result = payload.get("result", "")
    if "$$SOE" not in result or "$$EOE" not in result:
        raise RuntimeError(f"Horizons returned no ephemeris: {result[:400]}")
    head, rest = result.split("$$SOE", 1)
    body, _ = rest.split("$$EOE", 1)
    # find the CSV header line (last non-empty line before $$SOE that contains 'JDTDB' or 'Date')
    header_line = ""
    for ln in reversed(head.splitlines()):
        if "JDTDB" in ln or "Date__(UT)" in ln or "Date__(TDB)" in ln:
            header_line = ln.strip()
            break
    headers = [h.strip().strip('"') for h in header_line.split(",")]
    # drop empty header names (Horizons pads with commas)
    records: list[dict[str, Any]] = []
    for ln in body.strip().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        parts = [p.strip().strip('"') for p in ln.split(",")]
        rec: dict[str, Any] = {}
        for i, p in enumerate(parts):
            key = headers[i] if i < len(headers) and headers[i] else f"col{i}"
            rec[key] = p
        records.append(rec)
    return records, resp


def mpc_get_obs(client: HttpClient, designation: str, *, timeout: float = 90, cache_key: str | None = None) -> tuple[list[str], HttpResponse]:
    """Fetch 80-column astrometric observations from the MPC get-obs API (GET with JSON body)."""
    resp = client.get(MPC_GET_OBS, headers={"Content-Type": "application/json"},
                      json_body={"desigs": [designation], "output_format": ["OBS80"]}, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"MPC get-obs HTTP {resp.status_code}: {resp.text[:300]}")
    payload = resp.json()
    lines: list[str] = []
    for item in payload:
        obs = item.get("OBS80") or ""
        lines.extend([ln for ln in obs.splitlines() if ln.strip()])
    return lines, resp


# --------------------------------------------------------------------------- Fink / Rubin
def fink_ssoft(client: HttpClient, *, columns: str | None = None, sso_name: str | None = None,
               sso_number: int | None = None, timeout: float = 180, cache_key: str | None = None) -> tuple[Any, HttpResponse]:
    params: dict[str, Any] = {"output-format": "json"}
    if columns:
        params["columns"] = columns
    if sso_name:
        params["sso_name"] = sso_name
    if sso_number is not None:
        params["sso_number"] = sso_number
    resp = client.get(f"{FINK_API}/api/v1/ssoft", params=params, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"Fink ssoft HTTP {resp.status_code}: {resp.text[:300]}")
    return resp.json(), resp


def fink_sso(client: HttpClient, n_or_d: str, *, with_ephem: bool = False, timeout: float = 120,
             cache_key: str | None = None) -> tuple[list[dict[str, Any]], HttpResponse]:
    params: dict[str, Any] = {"n_or_d": n_or_d, "output-format": "json"}
    if with_ephem:
        params["withEphem"] = "True"
    resp = client.get(f"{FINK_API}/api/v1/sso", params=params, timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"Fink sso HTTP {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    if isinstance(data, dict):
        raise RuntimeError(f"Fink sso error: {data}")
    return data, resp


def fink_conesearch(client: HttpClient, ra: float, dec: float, radius_arcsec: float, *, n: int = 50,
                    timeout: float = 120, cache_key: str | None = None) -> tuple[list[dict[str, Any]], HttpResponse]:
    resp = client.get(f"{FINK_API}/api/v1/conesearch", params={"ra": ra, "dec": dec, "radius": radius_arcsec, "n": n, "output-format": "json"},
                      timeout=timeout, cache_key=cache_key)
    if not resp.ok:
        raise RuntimeError(f"Fink conesearch HTTP {resp.status_code}: {resp.text[:300]}")
    data = resp.json()
    return (data if isinstance(data, list) else []), resp
