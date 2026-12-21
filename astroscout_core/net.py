"""Cached, retrying HTTP client with provenance for every response.

Design goals
------------
* **Reproducible**  -- every response body is cached on disk with a sidecar
  JSON metadata file (URL, status, retrieval time, SHA-256). Re-running a
  pipeline offline reuses the cache.
* **Honest**        -- if the network fails but a cached copy exists, the cached
  copy is returned with ``from_cache=True`` and ``stale_reason`` set; evidence
  records keep the *original* retrieval timestamp and note the fallback.
* **Transparent**   -- the exact request URL (including query parameters) is
  stored on the response object so it can be cited in evidence records.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import requests

from .config import CACHE_DIR, USER_AGENT, ensure_dir, rel, slugify, utc_now
from .util import sha256_bytes, to_jsonable


class HttpError(RuntimeError):
    """Raised when a request cannot be completed (and no cache fallback exists)."""


class CacheMissError(HttpError):
    """Raised in offline mode when the requested response is not cached."""


@dataclass
class HttpResponse:
    method: str
    request_url: str
    url: str
    status_code: int
    content: bytes
    headers: dict[str, str]
    retrieved_at: str
    params: Any = None
    body: Any = None
    from_cache: bool = False
    stale_reason: str | None = None
    raw_path: Path | None = None
    sha256: str = ""
    cache_key: str = ""

    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 400

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="replace")

    @property
    def content_type(self) -> str:
        return self.headers.get("content-type", "")

    @property
    def size(self) -> int:
        return len(self.content)

    def json(self) -> Any:
        return json.loads(self.content.decode("utf-8"))

    def raise_for_status(self) -> "HttpResponse":
        if not self.ok:
            raise HttpError(
                f"HTTP {self.status_code} for {self.url} ({self.size} bytes): {self.text[:300]!r}"
            )
        return self

    def summary(self) -> str:
        return f"HTTP {self.status_code} · {self.size:,} bytes · {self.content_type.split(';')[0] or 'unknown type'}"


@dataclass
class HttpClient:
    """HTTP client with on-disk caching and retry/fallback logic."""

    project: str = "shared"
    cache_dir: Path | None = None
    offline: bool = False
    user_agent: str = USER_AGENT
    timeout: float = 90.0
    retries: int = 3
    backoff: float = 1.5
    _session: requests.Session = field(default_factory=requests.Session, repr=False)

    def __post_init__(self) -> None:
        if self.cache_dir is None:
            self.cache_dir = CACHE_DIR / self.project
        self.cache_dir = Path(self.cache_dir)
        ensure_dir(self.cache_dir)
        self._session.headers.update({"User-Agent": self.user_agent})

    # ------------------------------------------------------------------ cache helpers
    def _keys(self, method: str, url: str, params: Any, body_repr: bytes) -> tuple[str, Path, Path]:
        h = hashlib.sha256()
        h.update(method.upper().encode())
        h.update(b"|")
        h.update(url.encode())
        h.update(b"|")
        h.update(json.dumps(to_jsonable(params), sort_keys=True, default=str).encode())
        h.update(b"|")
        h.update(body_repr)
        digest = h.hexdigest()[:16]
        path_part = urlsplit(url).path.rstrip("/").split("/")[-1] or urlsplit(url).netloc
        slug = slugify(path_part.replace(".", "_"), 40)
        stem = f"{slug}_{digest}"
        return stem, self.cache_dir / f"{stem}.bin", self.cache_dir / f"{stem}.meta.json"

    def _read_cache(self, body_path: Path, meta_path: Path) -> tuple[bytes, dict[str, Any]] | None:
        if body_path.exists() and meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                return body_path.read_bytes(), meta
            except Exception:
                return None
        return None

    def _write_cache(self, body_path: Path, meta_path: Path, content: bytes, meta: dict[str, Any]) -> None:
        ensure_dir(body_path.parent)
        tmp = body_path.with_suffix(".bin.tmp")
        tmp.write_bytes(content)
        tmp.replace(body_path)
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def _response_from_cache(method: str, request_url: str, params: Any, body: Any,
                             content: bytes, meta: dict[str, Any], body_path: Path,
                             stale_reason: str | None = None) -> HttpResponse:
        return HttpResponse(
            method=method,
            request_url=request_url,
            url=meta.get("url", request_url),
            status_code=int(meta.get("status_code", 200)),
            content=content,
            headers=meta.get("headers", {}),
            retrieved_at=meta.get("retrieved_at_utc", "unknown"),
            params=params,
            body=body,
            from_cache=True,
            stale_reason=stale_reason,
            raw_path=body_path,
            sha256=meta.get("sha256") or sha256_bytes(content),
            cache_key=meta.get("cache_key", body_path.stem),
        )

    # ------------------------------------------------------------------ core request
    def request(
        self,
        method: str,
        url: str,
        *,
        params: Any = None,
        data: Any = None,
        json_body: Any = None,
        headers: dict[str, str] | None = None,
        timeout: float | None = None,
        retries: int | None = None,
        cache_key: str | None = None,
        allow_cached_on_error: bool = True,
        cache: bool = True,
    ) -> HttpResponse:
        method = method.upper()
        timeout = self.timeout if timeout is None else timeout
        retries = self.retries if retries is None else retries

        if json_body is not None:
            body_bytes = json.dumps(json_body, sort_keys=True, default=str).encode()
        elif data is not None:
            if isinstance(data, (bytes, bytearray)):
                body_bytes = bytes(data)
            elif isinstance(data, str):
                body_bytes = data.encode()
            else:
                body_bytes = json.dumps(to_jsonable(data), sort_keys=True, default=str).encode()
        else:
            body_bytes = b""

        stem, body_path, meta_path = self._keys(method, url, params, body_bytes)
        if cache_key:
            stem = slugify(cache_key, 60)
            body_path = self.cache_dir / f"{stem}.bin"
            meta_path = self.cache_dir / f"{stem}.meta.json"

        cached = self._read_cache(body_path, meta_path)

        # Build the exact request URL for evidence (requests encodes params itself).
        prepared = requests.Request(method, url, params=params).prepare()
        request_url = prepared.url or url

        if self.offline:
            if cached is None:
                raise CacheMissError(f"Offline mode: no cached response for {method} {request_url}")
            content, meta = cached
            return self._response_from_cache(method, request_url, params, json_body if json_body is not None else data,
                                             content, meta, body_path)

        last_exc: Exception | None = None
        attempts = max(1, retries + 1)
        for attempt in range(attempts):
            try:
                resp = self._session.request(
                    method,
                    url,
                    params=params,
                    data=None if json_body is not None else data,
                    json=json_body,
                    headers=headers,
                    timeout=timeout,
                    allow_redirects=True,
                )
                if resp.status_code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
                    time.sleep(self.backoff * (2 ** attempt))
                    continue
                content = resp.content
                meta = {
                    "cache_key": stem,
                    "method": method,
                    "request_url": request_url,
                    "url": resp.url,
                    "params": to_jsonable(params),
                    "status_code": resp.status_code,
                    "headers": {k: v for k, v in resp.headers.items()
                                if k.lower() in ("content-type", "content-length", "content-disposition", "last-modified", "etag")},
                    "retrieved_at_utc": utc_now(),
                    "sha256": sha256_bytes(content),
                    "bytes": len(content),
                }
                if cache and resp.status_code < 500:
                    self._write_cache(body_path, meta_path, content, meta)
                    raw = body_path
                else:
                    raw = None
                return HttpResponse(
                    method=method,
                    request_url=request_url,
                    url=resp.url,
                    status_code=resp.status_code,
                    content=content,
                    headers=dict(resp.headers),
                    retrieved_at=meta["retrieved_at_utc"],
                    params=params,
                    body=json_body if json_body is not None else data,
                    from_cache=False,
                    raw_path=raw,
                    sha256=meta["sha256"],
                    cache_key=stem,
                )
            except (requests.RequestException, OSError) as exc:
                last_exc = exc
                if attempt < attempts - 1:
                    time.sleep(self.backoff * (2 ** attempt))
                    continue
                break

        if allow_cached_on_error and cached is not None:
            content, meta = cached
            reason = f"{type(last_exc).__name__}: {str(last_exc)[:200]}" if last_exc else "network error"
            return self._response_from_cache(method, request_url, params, json_body if json_body is not None else data,
                                             content, meta, body_path, stale_reason=reason)
        raise HttpError(f"Request failed after {attempts} attempt(s): {method} {request_url}: {last_exc}")

    def get(self, url: str, params: Any = None, **kw: Any) -> HttpResponse:
        return self.request("GET", url, params=params, **kw)

    def post(self, url: str, data: Any = None, json_body: Any = None, **kw: Any) -> HttpResponse:
        return self.request("POST", url, data=data, json_body=json_body, **kw)
