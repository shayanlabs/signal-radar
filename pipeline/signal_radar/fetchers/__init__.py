"""One small function per source type. Every fetcher returns a list of Items."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import httpx

from ..models import Item, Source
from .github import fetch_github
from .hn import fetch_hn
from .rss import fetch_rss
from .spaceflight import fetch_spaceflight

Fetcher = Callable[[httpx.Client, Source, Path | None], list[Item]]

FETCHERS: dict[str, Fetcher] = {
    "rss": fetch_rss,
    "hn": fetch_hn,
    "spaceflight": fetch_spaceflight,
    "github": fetch_github,
}

__all__ = ["FETCHERS", "Fetcher"]
