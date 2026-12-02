from __future__ import annotations

from datetime import UTC, datetime

import pytest

from signal_radar.models import Item, Source

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=UTC)


@pytest.fixture
def now() -> datetime:
    return NOW


@pytest.fixture
def source() -> Source:
    return Source(id="s1", name="Test Feed", topic="ai", type="rss", url="https://example.com/feed")


def make_item(title: str, url: str, **kwargs) -> Item:
    defaults = dict(
        id=url[-8:],
        title=title,
        url=url,
        source_id="s1",
        source="Test Feed",
        topic="ai",
        published=NOW,
    )
    defaults.update(kwargs)
    return Item(**defaults)
