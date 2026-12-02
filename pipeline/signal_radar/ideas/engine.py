"""Ask the model for ideas, validate every one, and never let a bad reply break the run."""

from __future__ import annotations

import json
import logging

from pydantic import ValidationError

from ..models import Idea, Item
from .prompts import SYSTEM_PROMPT, build_user_prompt
from .provider import LLMError, Provider

log = logging.getLogger(__name__)

HARDWARE = {"none", "esp32", "raspberry-pi", "gpu", "other"}


def extract_json(text: str) -> dict:
    """Pull the first JSON object out of a model reply, even if it added chatter around it."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object in reply")
    return json.loads(text[start : end + 1])


def parse_ideas(text: str, items: list[Item]) -> list[Idea]:
    """Validate a model reply. Invalid ideas are dropped; valid ones keep real source links."""
    try:
        raw_ideas = extract_json(text).get("ideas", [])
    except (ValueError, AttributeError):
        return []
    if not isinstance(raw_ideas, list):
        return []
    ideas: list[Idea] = []
    for raw in raw_ideas:
        if not isinstance(raw, dict):
            continue
        evidence = []
        for ref in raw.get("evidence", []) or []:
            if isinstance(ref, int) and 1 <= ref <= len(items):
                evidence.append(items[ref - 1].url)
        hardware = str(raw.get("hardware", "none")).lower().strip()
        data = {
            **raw,
            "evidence": list(dict.fromkeys(evidence)),
            "hardware": hardware if hardware in HARDWARE else "other",
            "generated_by": "llm",
        }
        try:
            idea = Idea(**data)
        except (ValidationError, TypeError):
            continue
        ideas.append(_with_tiny_ai_tag(idea, items))
    return ideas


def _with_tiny_ai_tag(idea: Idea, items: list[Item]) -> Idea:
    """Add the 🔥 tiny-ai tag ourselves: do not rely on the model remembering to."""
    inspired_by_tiny = any("tiny-ai" in i.tags for i in items if i.url in idea.evidence)
    small_hardware = idea.hardware in {"esp32", "raspberry-pi"}
    if "tiny-ai" not in idea.tags and (inspired_by_tiny or small_hardware):
        idea.tags = [*idea.tags, "tiny-ai"]
    return idea


def template_idea(item: Item) -> Idea:
    """A plain fallback idea built from one news item, used only when the model fails."""
    title = item.title if len(item.title) <= 60 else item.title[:59].rstrip() + "…"
    tiny = "tiny-ai" in item.tags
    return Idea(
        title=f"Reproduce it: {title}"[:90],
        pitch=(
            f"Build a small version of what this news describes: “{item.title[:150]}”. "
            "A working demo beats a bookmark."
        ),
        difficulty=4 if tiny else 3,
        stack=["python"],
        first_step="Read the source, then write down the smallest piece you could build in an hour.",
        hardware="esp32" if tiny else "none",
        tags=["tiny-ai"] if tiny else [],
        evidence=[item.url],
        generated_by="template",
    )


def generate_ideas(
    provider: Provider | None,
    items: list[Item],
    count: int = 5,
    attempts: int = 2,
) -> list[Idea]:
    """Return exactly `count` ideas: from the model first, from templates if it falls short."""
    ideas: list[Idea] = []
    titles: set[str] = set()
    if provider is not None:
        for attempt in range(attempts):
            missing = count - len(ideas)
            if missing <= 0:
                break
            try:
                reply = provider.complete(SYSTEM_PROMPT, build_user_prompt(items, missing))
            except LLMError as exc:
                log.warning("idea engine attempt %d failed: %s", attempt + 1, exc)
                break
            for idea in parse_ideas(reply, items):
                key = idea.title.lower()
                if key not in titles and len(ideas) < count:
                    titles.add(key)
                    ideas.append(idea)
    for item in items:
        if len(ideas) >= count:
            break
        fallback = template_idea(item)
        if fallback.title.lower() not in titles:
            titles.add(fallback.title.lower())
            ideas.append(fallback)
    return ideas
