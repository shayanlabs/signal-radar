"""Hacker News through its official Firebase API (no key needed)."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import httpx

from ..http import FetchError, get_bytes
from ..models import Item, Source
from ..normalise import clean_text, item_id


def _story_to_item(story: dict, source: Source) -> Item | None:
    title = clean_text(story.get("title", ""), 200)
    if not title or story.get("type") != "story" or story.get("dead") or story.get("deleted"):
        return None
    story_id = story.get("id")
    # "Ask HN" and similar posts have no url, so link to the discussion instead.
    url = story.get("url") or f"https://news.ycombinator.com/item?id={story_id}"
    published = datetime.fromtimestamp(story["time"], tz=UTC) if isinstance(story.get("time"), int) else None
    return Item(
        id=item_id(url),
        title=title,
        url=url,
        source_id=source.id,
        source=source.name,
        topic=source.topic,
        published=published,
        points=story.get("score"),
        summary=clean_text(story.get("text", ""), 300),
    )


def fetch_hn(client: httpx.Client, source: Source, cache_dir: Path | None) -> list[Item]:
    base = source.url.rstrip("/")
    ids = json.loads(get_bytes(client, f"{base}/topstories.json", cache_dir=cache_dir))
    ids = ids[: source.limit]

    def load(story_id: int) -> dict | None:
        try:
            return json.loads(get_bytes(client, f"{base}/item/{story_id}.json", cache_dir=cache_dir))
        except (FetchError, json.JSONDecodeError):
            return None

    with ThreadPoolExecutor(max_workers=6) as pool:
        stories = list(pool.map(load, ids))
    items = (_story_to_item(s, source) for s in stories if s)
    return [i for i in items if i]
