import json

import pytest

from signal_radar.ideas.engine import extract_json, generate_ideas, parse_ideas, template_idea
from signal_radar.ideas.provider import LLMError, strip_thinking

from .conftest import make_item

ITEMS = [make_item(f"News number {i} about models", f"https://a.com/{i}") for i in range(1, 8)]


def idea(title: str, **kw) -> dict:
    base = {
        "title": title,
        "pitch": "A small tool that does something clearly useful today.",
        "difficulty": 3,
        "stack": ["python"],
        "first_step": "Write a ten line script that proves the idea works.",
        "hardware": "none",
        "tags": [],
        "evidence": [1],
    }
    base.update(kw)
    return base


class FakeProvider:
    name = "fake:model"

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0

    def complete(self, system, user):
        self.calls += 1
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def test_extract_json_ignores_chatter_around_the_object():
    assert extract_json('Sure! {"ideas": []} Hope that helps.') == {"ideas": []}


def test_extract_json_raises_on_garbage():
    with pytest.raises(ValueError):
        extract_json("no json here")


def test_strip_thinking_removes_reasoning_blocks():
    assert strip_thinking('<think>hmm\nmore</think>{"a": 1}') == '{"a": 1}'


def test_parse_ideas_maps_evidence_numbers_to_real_urls():
    reply = json.dumps({"ideas": [idea("Pocket quiz bot on a chip", evidence=[2, 99, "x"])]})
    parsed = parse_ideas(reply, ITEMS)
    assert parsed[0].evidence == ["https://a.com/2"]


def test_parse_ideas_drops_invalid_ideas_and_keeps_valid_ones():
    reply = json.dumps(
        {
            "ideas": [
                idea("ok"),  # title too short
                idea("A perfectly fine idea title", difficulty=9),  # difficulty out of range
                idea("Another fine idea title here"),
                "not a dict",
            ]
        }
    )
    assert [i.title for i in parse_ideas(reply, ITEMS)] == ["Another fine idea title here"]


def test_unknown_hardware_becomes_other():
    reply = json.dumps({"ideas": [idea("A fine idea title here", hardware="quantum-toaster")]})
    assert parse_ideas(reply, ITEMS)[0].hardware == "other"


def test_parse_ideas_returns_empty_on_bad_reply():
    assert parse_ideas("garbage", ITEMS) == []
    assert parse_ideas('{"ideas": "nope"}', ITEMS) == []


def test_generate_ideas_returns_exactly_count_from_a_good_model():
    reply = json.dumps({"ideas": [idea(f"Distinct project number {n}") for n in range(5)]})
    ideas = generate_ideas(FakeProvider([reply]), ITEMS, count=5)
    assert len(ideas) == 5 and all(i.generated_by == "llm" for i in ideas)


def test_generate_ideas_asks_again_for_the_missing_ones():
    first = json.dumps({"ideas": [idea(f"First batch idea {n}") for n in range(3)]})
    second = json.dumps({"ideas": [idea(f"Second batch idea {n}") for n in range(2)]})
    provider = FakeProvider([first, second])
    ideas = generate_ideas(provider, ITEMS, count=5)
    assert len(ideas) == 5 and provider.calls == 2


def test_generate_ideas_falls_back_to_templates_when_the_model_fails():
    ideas = generate_ideas(FakeProvider([LLMError("down")]), ITEMS, count=5)
    assert len(ideas) == 5 and all(i.generated_by == "template" for i in ideas)


def test_generate_ideas_works_with_no_provider_at_all():
    ideas = generate_ideas(None, ITEMS, count=5)
    assert len(ideas) == 5


def test_template_idea_marks_tiny_ai_items():
    item = make_item("Quantized model on an ESP32", "https://a.com/tiny", tags=["tiny-ai"])
    result = template_idea(item)
    assert "tiny-ai" in result.tags and result.hardware == "esp32"


def test_tiny_ai_tag_is_added_for_small_hardware_and_tiny_news():
    items = [
        make_item("Quantized model on an ESP32", "https://a.com/tiny", tags=["tiny-ai"]),
        make_item("Plain news about budgets", "https://a.com/plain"),
    ]
    reply = json.dumps(
        {
            "ideas": [
                idea("Idea inspired by tiny news here", evidence=[1]),
                idea("Idea on small hardware here", hardware="raspberry-pi", evidence=[2]),
                idea("Idea about plain things here", evidence=[2]),
            ]
        }
    )
    tags = [i.tags for i in parse_ideas(reply, items)]
    assert tags == [["tiny-ai"], ["tiny-ai"], []]
