"""Load and validate the sources file."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import ValidationError

from .models import Source


class SourcesError(ValueError):
    """The sources file is missing or invalid."""


def load_sources(path: Path, *, only_enabled: bool = True) -> list[Source]:
    if not path.is_file():
        raise SourcesError(f"sources file not found: {path}")
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = raw.get("sources")
    if not isinstance(entries, list) or not entries:
        raise SourcesError(f"{path} must contain a non-empty 'sources' list")
    sources: list[Source] = []
    for entry in entries:
        try:
            sources.append(Source(**entry))
        except (ValidationError, TypeError) as exc:
            # YAML reads bare words like off, no and yes as booleans: quote ids that look like that.
            raise SourcesError(f"invalid source entry {entry!r}: {exc}") from exc
    ids = [s.id for s in sources]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise SourcesError(f"duplicate source ids: {sorted(duplicates)}")
    return [s for s in sources if s.enabled] if only_enabled else sources
