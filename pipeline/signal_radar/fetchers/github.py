"""New, fast-rising GitHub repositories for a topic (official search API, no key)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from ..http import get_bytes
from ..models import Item, Source
from ..normalise import clean_text, item_id

WINDOW_DAYS = 14


def parse_repos(content: bytes, source: Source) -> list[Item]:
    data = json.loads(content)
    items: list[Item] = []
    for repo in data.get("items", [])[: source.limit]:
        name = repo.get("full_name", "")
        url = repo.get("html_url", "")
        if not name or not url:
            continue
        description = clean_text(repo.get("description") or "", 300)
        stamp = repo.get("created_at")
        published = datetime.fromisoformat(stamp.replace("Z", "+00:00")) if stamp else None
        items.append(
            Item(
                id=item_id(url),
                title=f"{name}: {description}" if description else name,
                url=url,
                source_id=source.id,
                source=source.name,
                topic=source.topic,
                published=published,
                points=repo.get("stargazers_count"),
                summary=description,
            )
        )
    return items


def fetch_github(client: httpx.Client, source: Source, cache_dir: Path | None) -> list[Item]:
    since = (datetime.now(UTC) - timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%d")
    params = {
        "q": f"{source.query} created:>{since}",
        "sort": "stars",
        "order": "desc",
        "per_page": str(source.limit),
    }
    return parse_repos(get_bytes(client, source.url, cache_dir=cache_dir, params=params), source)
