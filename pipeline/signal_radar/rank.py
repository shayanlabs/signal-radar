"""Score items by source quality, freshness, popularity and topic keywords."""

from __future__ import annotations

import math
from datetime import UTC, datetime

from .models import Item, Source

# A hit on one of these marks an item as 🔥 tiny-ai: models squeezed onto small hardware.
TINY_AI_KEYWORDS = (
    "quantiz",
    "tinyml",
    "esp32",
    "microcontroller",
    "arduino",
    "edge ai",
    "on-device",
    "llama.cpp",
    "gguf",
    "bitnet",
    "4-bit",
    "int4",
    "int8",
    "raspberry pi",
    "embedded",
    "low-power",
    "npu",
    "pruning",
    "distillation",
    "small language model",
    "tiny model",
    "offline",
    "local llm",
    "ollama",
)

# Smaller boosts for other things builders care about right now.
TREND_KEYWORDS = {
    "agent": 0.6,
    "open-source": 0.4,
    "open source": 0.4,
    "benchmark": 0.3,
    "rag": 0.4,
    "fine-tun": 0.4,
    "mcp": 0.5,
    "prompt injection": 0.8,
    "jailbreak": 0.6,
    "robot": 0.4,
    "nasa": 0.4,
    "artemis": 0.4,
    "mars": 0.3,
    "rust": 0.2,
    "webgpu": 0.5,
    "diffusion": 0.3,
}

TINY_AI_BOOST = 1.5
HALF_LIFE_HOURS = 36.0


def tag_item(item: Item) -> list[str]:
    haystack = f"{item.title} {item.summary}".lower()
    tags = []
    if any(k in haystack for k in TINY_AI_KEYWORDS):
        tags.append("tiny-ai")
    if "prompt injection" in haystack or "jailbreak" in haystack:
        tags.append("ai-security")
    return tags


def score_item(item: Item, source: Source, now: datetime | None = None) -> float:
    now = now or datetime.now(UTC)
    if item.published:
        published = item.published if item.published.tzinfo else item.published.replace(tzinfo=UTC)
        age_hours = max((now - published).total_seconds() / 3600, 0.0)
    else:
        age_hours = 24.0
    recency = 0.5 ** (age_hours / HALF_LIFE_HOURS)
    haystack = f"{item.title} {item.summary}".lower()
    trend = sum(w for k, w in TREND_KEYWORDS.items() if k in haystack)
    popularity = 0.8 * math.log10((item.points or 0) + 1)
    tiny = TINY_AI_BOOST if "tiny-ai" in item.tags else 0.0
    return round(source.weight + 2.0 * recency + min(trend, 1.5) + popularity + tiny, 4)


def rank_items(items: list[Item], sources: dict[str, Source], now: datetime | None = None) -> list[Item]:
    """Tag and score every item, then return them best-first."""
    for item in items:
        item.tags = tag_item(item)
        item.score = score_item(item, sources[item.source_id], now)
    return sorted(items, key=lambda i: i.score, reverse=True)
