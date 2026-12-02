"""Polite HTTP: one client, a clear user agent, timeouts, retries and a small disk cache."""

from __future__ import annotations

import hashlib
import time
from pathlib import Path

import httpx

RETRY_STATUS = {429, 500, 502, 503, 504}


class FetchError(RuntimeError):
    """A request failed after retries."""


def make_client(user_agent: str, timeout: float = 15.0) -> httpx.Client:
    return httpx.Client(
        headers={"User-Agent": user_agent, "Accept": "*/*"},
        timeout=timeout,
        follow_redirects=True,
    )


def _cache_path(cache_dir: Path, url: str) -> Path:
    return cache_dir / hashlib.sha1(url.encode()).hexdigest()


def get_bytes(
    client: httpx.Client,
    url: str,
    *,
    cache_dir: Path | None = None,
    ttl: int = 900,
    retries: int = 2,
    params: dict[str, str] | None = None,
) -> bytes:
    """GET a URL and return the body. Reads from the cache when it is fresh enough."""
    key = url if not params else f"{url}?{sorted(params.items())}"
    cache_file = _cache_path(cache_dir, key) if cache_dir else None
    if cache_file and cache_file.is_file() and time.time() - cache_file.stat().st_mtime < ttl:
        return cache_file.read_bytes()

    last_error = "unknown error"
    for attempt in range(retries + 1):
        try:
            response = client.get(url, params=params)
            if response.status_code in RETRY_STATUS and attempt < retries:
                last_error = f"HTTP {response.status_code}"
                time.sleep(1.5 * (attempt + 1))
                continue
            response.raise_for_status()
            body = response.content
            if cache_file:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_bytes(body)
            return body
        except httpx.HTTPStatusError as exc:
            raise FetchError(f"HTTP {exc.response.status_code}") from exc
        except httpx.HTTPError as exc:
            last_error = type(exc).__name__
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise FetchError(last_error)
