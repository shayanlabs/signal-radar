"""Run the whole pipeline: fetch, rank, dedupe, invent, write."""

from __future__ import annotations

import json
import logging
import os
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from .config import Settings
from .dedupe import dedupe
from .fetchers import FETCHERS, Fetcher
from .http import make_client
from .ideas import LLMError, Provider, generate_ideas, make_provider
from .models import Item, Report, Source, SourceResult
from .rank import rank_items
from .sources import load_sources

log = logging.getLogger(__name__)

MAX_AGE_DAYS = 10
IDEA_INPUT_ITEMS = 25


def fetch_one(
    client: httpx.Client, source: Source, cache_dir: Path | None, fetchers: dict[str, Fetcher]
) -> tuple[list[Item], SourceResult]:
    """Fetch one source. A failure is recorded, never raised, so one bad feed cannot stop a run."""
    started = time.monotonic()
    try:
        items = fetchers[source.type](client, source, cache_dir)
        error = ""
    except Exception as exc:  # noqa: BLE001 - one broken source must not stop the run
        items, error = [], f"{type(exc).__name__}: {exc}"[:120]
    result = SourceResult(
        source_id=source.id,
        name=source.name,
        ok=not error,
        items=len(items),
        error=error,
        ms=int((time.monotonic() - started) * 1000),
    )
    return items, result


def collect(
    sources: list[Source],
    settings: Settings,
    fetchers: dict[str, Fetcher] | None = None,
    workers: int = 8,
) -> tuple[list[Item], list[SourceResult]]:
    fetchers = fetchers or FETCHERS
    with make_client(settings.user_agent) as client, ThreadPoolExecutor(workers) as pool:
        outcomes = list(pool.map(lambda s: fetch_one(client, s, settings.cache_dir, fetchers), sources))
    items = [item for batch, _ in outcomes for item in batch]
    return items, [result for _, result in outcomes]


def write_report(report: Report, data_dir: Path) -> Path:
    """Write data/<date>.json, data/latest.json and data/index.json atomically."""
    data_dir.mkdir(parents=True, exist_ok=True)
    body = report.model_dump_json(indent=2)
    dated = data_dir / f"{report.date}.json"
    for target in (dated, data_dir / "latest.json"):
        tmp = target.with_suffix(".tmp")
        tmp.write_text(body + "\n", encoding="utf-8")
        os.replace(tmp, target)
    dates = sorted((p.stem for p in data_dir.glob("????-??-??.json")), reverse=True)
    (data_dir / "index.json").write_text(json.dumps({"dates": dates}, indent=2) + "\n")
    return dated


def write_sources(sources: list[Source], data_dir: Path) -> None:
    """Publish the source list (data/sources.json) so the website can show it."""
    data_dir.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "id": s.id,
            "name": s.name,
            "topic": s.topic,
            "type": s.type,
            "url": s.url,
            "enabled": s.enabled,
            "terms": s.terms,
        }
        for s in sources
    ]
    (data_dir / "sources.json").write_text(json.dumps({"sources": rows}, indent=2) + "\n")


def run_pipeline(
    settings: Settings,
    *,
    use_llm: bool = True,
    provider: Provider | None = None,
    now: datetime | None = None,
    fetchers: dict[str, Fetcher] | None = None,
    max_sources: int | None = None,
    top_n: int = 120,
    ideas_n: int = 5,
    on_progress: Callable[[str], None] = lambda _msg: None,
) -> Report:
    now = now or datetime.now(UTC)
    sources = load_sources(settings.sources_file)
    if max_sources:
        sources = sources[:max_sources]
    by_id = {s.id: s for s in sources}

    on_progress(f"fetching {len(sources)} sources…")
    items, results = collect(sources, settings, fetchers)
    ok = sum(r.ok for r in results)
    on_progress(f"{ok}/{len(results)} sources answered, {len(items)} items")

    cutoff = now - timedelta(days=MAX_AGE_DAYS)
    fresh = [
        i
        for i in items
        if i.published is None or i.published.replace(tzinfo=i.published.tzinfo or UTC) >= cutoff
    ]
    ranked = dedupe(rank_items(fresh, by_id, now))
    top = ranked[:top_n]

    model_name = "none"
    if use_llm:
        try:
            provider = provider or make_provider(settings)
            model_name = provider.name
        except LLMError as exc:
            log.warning("idea engine unavailable: %s", exc)
            provider = None
    else:
        provider = None
    on_progress(f"inventing ideas with {model_name}…")
    ideas = generate_ideas(provider, top[:IDEA_INPUT_ITEMS], count=ideas_n)

    report = Report(
        date=now.strftime("%Y-%m-%d"),
        generated_at=now,
        model=model_name,
        items=top,
        ideas=ideas,
        sources=results,
    )
    path = write_report(report, settings.data_dir)
    write_sources(load_sources(settings.sources_file, only_enabled=False), settings.data_dir)
    on_progress(f"wrote {path}")
    return report
