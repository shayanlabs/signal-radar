import json

from signal_radar.fetchers.github import parse_repos
from signal_radar.fetchers.hn import _story_to_item
from signal_radar.fetchers.rss import parse_feed
from signal_radar.fetchers.spaceflight import parse_articles
from signal_radar.models import Source

RSS = b"""<?xml version="1.0"?>
<rss version="2.0"><channel><title>t</title>
<item><title>Hello &amp; welcome</title><link>https://example.com/a?utm_source=x</link>
<pubDate>Wed, 02 Dec 2026 10:00:00 GMT</pubDate><description>&lt;p&gt;Body text&lt;/p&gt;</description></item>
<item><title></title><link>https://example.com/no-title</link></item>
<item><title>No link here</title></item>
<item><title>Bad link</title><link>javascript:alert(1)</link></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>t</title>
<entry><title>Atom entry</title><link href="https://example.com/atom"/>
<updated>2026-12-02T10:00:00Z</updated><summary>Summary</summary></entry></feed>"""


def test_rss_parses_valid_entries_and_skips_bad_ones(source):
    items = parse_feed(RSS, source)
    assert [i.title for i in items] == ["Hello & welcome"]
    assert items[0].summary == "Body text"
    assert items[0].published is not None
    assert items[0].topic == "ai"


def test_atom_feed_works_too(source):
    items = parse_feed(ATOM, source)
    assert len(items) == 1 and items[0].url == "https://example.com/atom"


def test_rss_respects_the_source_limit():
    entries = "".join(
        f"<item><title>T{i}</title><link>https://example.com/{i}</link></item>" for i in range(10)
    )
    feed = f'<rss version="2.0"><channel>{entries}</channel></rss>'.encode()
    limited = Source(id="x", name="X", topic="tech", type="rss", url="https://x", limit=3)
    assert len(parse_feed(feed, limited)) == 3


def test_hn_story_without_url_links_to_the_discussion():
    src = Source(id="hn", name="HN", topic="tech", type="hn", url="https://hn")
    story = {
        "id": 42,
        "type": "story",
        "title": "Ask HN: what are you building?",
        "score": 50,
        "time": 1764756000,
    }
    item = _story_to_item(story, src)
    assert item is not None
    assert item.url == "https://news.ycombinator.com/item?id=42"
    assert item.points == 50


def test_hn_skips_dead_and_non_story_items():
    src = Source(id="hn", name="HN", topic="tech", type="hn", url="https://hn")
    assert _story_to_item({"id": 1, "type": "comment", "title": "x"}, src) is None
    assert _story_to_item({"id": 2, "type": "story", "title": "x", "dead": True}, src) is None


def test_spaceflight_articles_parse():
    src = Source(id="sf", name="SF", topic="space", type="spaceflight", url="https://sf")
    body = json.dumps(
        {
            "results": [
                {
                    "title": "Launch today",
                    "url": "https://sf.example/1",
                    "published_at": "2026-12-02T10:00:00Z",
                    "news_site": "SpaceNews",
                    "summary": "A launch.",
                },
                {"title": "", "url": "https://sf.example/2"},
            ]
        }
    ).encode()
    items = parse_articles(body, src)
    assert len(items) == 1 and items[0].source == "SpaceNews"


def test_github_repos_parse_with_stars_as_points():
    src = Source(id="gh", name="GH", topic="build", type="github", url="https://gh", query="topic:llm")
    body = json.dumps(
        {
            "items": [
                {
                    "full_name": "a/b",
                    "html_url": "https://github.com/a/b",
                    "description": "A tool",
                    "stargazers_count": 120,
                    "created_at": "2026-12-01T00:00:00Z",
                },
                {"full_name": "", "html_url": ""},
            ]
        }
    ).encode()
    items = parse_repos(body, src)
    assert len(items) == 1 and items[0].points == 120
    assert items[0].title == "a/b: A tool"
