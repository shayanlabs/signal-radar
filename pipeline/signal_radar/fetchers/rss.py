"""Read any RSS or Atom feed. One function covers dozens of sources."""

from __future__ import annotations

import calendar
from datetime import UTC, datetime
from pathlib import Path

import feedparser
import httpx

from ..http import get_bytes
from ..models import Item, Source
from ..normalise import clean_text, item_id


def parse_feed(content: bytes, source: Source) -> list[Item]:
    """Turn raw feed bytes into Items. Entries with no title or link are skipped."""
    parsed = feedparser.parse(content)
    items: list[Item] = []
    for entry in parsed.entries[: source.limit]:
        title = clean_text(entry.get("title", ""), 200)
        link = (entry.get("link") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue
        stamp = entry.get("published_parsed") or entry.get("updated_parsed")
        published = datetime.fromtimestamp(calendar.timegm(stamp), tz=UTC) if stamp else None
        summary = clean_text(entry.get("summary", ""), 400)
        items.append(
            Item(
                id=item_id(link),
                title=title,
                url=link,
                source_id=source.id,
                source=source.name,
                topic=source.topic,
                published=published,
                summary=summary,
            )
        )
    return items


def fetch_rss(client: httpx.Client, source: Source, cache_dir: Path | None) -> list[Item]:
    return parse_feed(get_bytes(client, source.url, cache_dir=cache_dir), source)
