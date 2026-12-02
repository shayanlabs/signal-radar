"""Remove repeats: the same link, or almost the same headline from two sources."""

from __future__ import annotations

from .models import Item
from .normalise import canonical_url, title_tokens

NEAR_DUPLICATE = 0.85


def _jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def dedupe(items: list[Item]) -> list[Item]:
    """Keep the first item for each link and for each near-identical title.

    Pass items sorted best-first so the strongest copy is the one that survives.
    """
    seen_urls: set[str] = set()
    kept: list[tuple[Item, frozenset[str]]] = []
    for item in items:
        url_key = canonical_url(item.url)
        if url_key in seen_urls:
            continue
        tokens = title_tokens(item.title)
        if any(_jaccard(tokens, other) >= NEAR_DUPLICATE for _, other in kept):
            continue
        seen_urls.add(url_key)
        kept.append((item, tokens))
    return [item for item, _ in kept]
