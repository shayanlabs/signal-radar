"""Turn messy feed text and URLs into clean, comparable values."""

from __future__ import annotations

import hashlib
import html
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")
_TRACKING = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "ref_src", "source", "cmpid"}


def clean_text(value: str, max_len: int = 400) -> str:
    """Strip HTML tags and entities, collapse whitespace and cut to max_len."""
    text = html.unescape(_TAG_RE.sub(" ", value or ""))
    text = _SPACE_RE.sub(" ", text).strip()
    if len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return text


def canonical_url(url: str) -> str:
    """Drop tracking parameters, fragments and trailing slashes so equal links compare equal."""
    parts = urlsplit(url.strip())
    query = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in _TRACKING
    ]
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), ""))


def item_id(url: str) -> str:
    return hashlib.sha1(canonical_url(url).encode()).hexdigest()[:12]


def title_tokens(title: str) -> frozenset[str]:
    words = re.findall(r"[a-z0-9]+", title.lower())
    return frozenset(w for w in words if len(w) > 2)
