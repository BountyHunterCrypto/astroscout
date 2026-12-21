"""Small utilities shared by all AstroScout pipelines."""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def to_jsonable(obj: Any) -> Any:
    """Recursively convert numpy/pandas/path objects into JSON-serialisable values."""
    if obj is None or isinstance(obj, (str, bool, int)):
        return obj
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    if isinstance(obj, np.generic):
        return to_jsonable(obj.item())
    if isinstance(obj, np.ndarray):
        return [to_jsonable(x) for x in obj.tolist()]
    if isinstance(obj, Path):
        return obj.as_posix()
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [to_jsonable(x) for x in obj]
    if hasattr(obj, "as_dict") and callable(obj.as_dict):
        return to_jsonable(obj.as_dict())
    if hasattr(obj, "to_dict") and callable(obj.to_dict):
        try:
            return to_jsonable(obj.to_dict(orient="records"))
        except TypeError:
            return to_jsonable(obj.to_dict())
    if isinstance(obj, (_dt.datetime, _dt.date)):
        return obj.isoformat()
    return str(obj)


def write_json(path: str | Path, obj: Any) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(to_jsonable(obj), indent=2, ensure_ascii=False), encoding="utf-8")
    return p


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fmt_num(x: Any, sig: int = 4, default: str = "n/a") -> str:
    """Format a number for human-readable logs/tables."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return default if x is None else str(x)
    if math.isnan(v) or math.isinf(v):
        return default
    if v == 0:
        return "0"
    return f"{v:.{sig}g}"


def md_table(headers: list[str], rows: list[list[Any]], max_col: int = 120) -> str:
    """Render a GitHub-flavoured Markdown table. Cells are stringified and pipes escaped."""
    def cell(v: Any) -> str:
        s = "" if v is None else str(v)
        s = s.replace("|", "\\|").replace("\n", " ")
        if len(s) > max_col:
            s = s[: max_col - 1] + "…"
        return s

    out = ["| " + " | ".join(cell(h) for h in headers) + " |",
           "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(cell(c) for c in r) + " |")
    return "\n".join(out)


def angular_sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> np.ndarray:
    """Great-circle angular separation in arcseconds between (ra1, dec1) and (ra2, dec2) in degrees.

    Works for scalars or numpy arrays (broadcasting). Uses the haversine formula,
    which is numerically stable at small separations.
    """
    ra1 = np.radians(np.asarray(ra1, dtype=float))
    dec1 = np.radians(np.asarray(dec1, dtype=float))
    ra2 = np.radians(np.asarray(ra2, dtype=float))
    dec2 = np.radians(np.asarray(dec2, dtype=float))
    dra = ra2 - ra1
    ddec = dec2 - dec1
    a = np.sin(ddec / 2.0) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin(dra / 2.0) ** 2
    a = np.clip(a, 0.0, 1.0)
    sep = 2.0 * np.arcsin(np.sqrt(a))
    out = np.degrees(sep) * 3600.0
    return out if out.ndim else float(out)
