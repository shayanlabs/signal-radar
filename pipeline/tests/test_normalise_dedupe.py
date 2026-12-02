from signal_radar.dedupe import dedupe
from signal_radar.normalise import canonical_url, clean_text, item_id

from .conftest import make_item


def test_clean_text_strips_html_entities_and_whitespace():
    assert clean_text("<p>Hello &amp;   <b>world</b></p>") == "Hello & world"


def test_clean_text_truncates_long_text():
    assert clean_text("a" * 500, max_len=20).endswith("…")
    assert len(clean_text("a" * 500, max_len=20)) == 20


def test_canonical_url_drops_tracking_and_trailing_slash():
    a = canonical_url("https://Example.com/post/?utm_source=x&id=7#top")
    b = canonical_url("https://example.com/post?id=7")
    assert a == b == "https://example.com/post?id=7"


def test_item_id_is_stable_across_tracking_params():
    assert item_id("https://a.com/x?utm_campaign=1") == item_id("https://a.com/x")


def test_dedupe_removes_same_link():
    items = [
        make_item("First story about models", "https://a.com/x?utm_source=feed"),
        make_item("Another title entirely here", "https://a.com/x"),
    ]
    assert len(dedupe(items)) == 1


def test_dedupe_removes_near_identical_titles_from_different_sites():
    items = [
        make_item("Tiny language model runs on an ESP32 chip", "https://a.com/1"),
        make_item("Tiny language model runs on an ESP32 chip!", "https://b.com/2"),
        make_item("NASA announces a new Mars rover mission", "https://c.com/3"),
    ]
    kept = dedupe(items)
    assert [i.url for i in kept] == ["https://a.com/1", "https://c.com/3"]


def test_dedupe_keeps_first_so_best_ranked_survives():
    items = [
        make_item("Same headline about quantization today", "https://a.com/best"),
        make_item("Same headline about quantization today", "https://b.com/worse"),
    ]
    assert dedupe(items)[0].url == "https://a.com/best"
