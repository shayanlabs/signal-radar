from datetime import timedelta

from signal_radar.rank import rank_items, tag_item

from .conftest import NOW, make_item


def test_tiny_ai_items_are_tagged():
    item = make_item("A 4-bit quantized model runs on an ESP32", "https://a.com/1")
    assert "tiny-ai" in tag_item(item)


def test_plain_news_is_not_tagged_tiny_ai():
    item = make_item("City council approves new budget", "https://a.com/2")
    assert tag_item(item) == []


def test_prompt_injection_is_tagged_ai_security():
    item = make_item("New prompt injection attack found", "https://a.com/3")
    assert "ai-security" in tag_item(item)


def test_fresh_item_outranks_old_item_from_same_source(source):
    fresh = make_item("Story A about robots", "https://a.com/fresh", published=NOW)
    old = make_item("Story B about robots", "https://a.com/old", published=NOW - timedelta(days=6))
    ranked = rank_items([old, fresh], {source.id: source}, NOW)
    assert ranked[0].url == "https://a.com/fresh"


def test_tiny_ai_and_points_boost_the_score(source):
    boring = make_item("Quarterly earnings report published", "https://a.com/boring")
    tiny = make_item("LLM on a microcontroller with int4", "https://a.com/tiny", points=300)
    ranked = rank_items([boring, tiny], {source.id: source}, NOW)
    assert ranked[0].url == "https://a.com/tiny"
    assert ranked[0].score > ranked[1].score


def test_missing_date_does_not_crash(source):
    item = make_item("No date here at all", "https://a.com/nodate", published=None)
    ranked = rank_items([item], {source.id: source}, NOW)
    assert ranked[0].score > 0
