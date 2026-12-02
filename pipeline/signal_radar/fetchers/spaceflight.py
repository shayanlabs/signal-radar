"""Spaceflight News API (JSON)."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import httpx

from ..http import get_bytes
from ..models import Item, Source
from ..normalise import clean_text, item_id


def parse_articles(content: bytes, source: Source) -> list[Item]:
    data = json.loads(content)
    items: list[Item] = []
    for article in data.get("results", [])[: source.limit]:
        title = clean_text(article.get("title", ""), 200)
        url = article.get("url", "")
        if not title or not url.startswith(("http://", "https://")):
            continue
        stamp = article.get("published_at")
        published = datetime.fromisoformat(stamp.replace("Z", "+00:00")) if stamp else None
        items.append(
            Item(
                id=item_id(url),
                title=title,
                url=url,
                source_id=source.id,
                source=article.get("news_site") or source.name,
                topic=source.topic,
                published=published,
                summary=clean_text(article.get("summary", ""), 400),
            )
        )
    return items


def fetch_spaceflight(client: httpx.Client, source: Source, cache_dir: Path | None) -> list[Item]:
    body = get_bytes(client, source.url, cache_dir=cache_dir, params={"limit": str(source.limit)})
    return parse_articles(body, source)
