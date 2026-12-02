import dataclasses
from datetime import UTC, datetime

import pytest

from signal_radar.config import Settings
from signal_radar.digest import DigestError, build_digest, send_digest
from signal_radar.models import Idea, Report

from .conftest import make_item


def report() -> Report:
    idea = Idea(
        title="Evil <script>alert(1)</script> idea",
        pitch="A pitch with <b>markup</b> & an ampersand.",
        difficulty=3,
        stack=["python"],
        first_step="Do the first thing within an hour.",
        tags=["tiny-ai"],
    )
    item = make_item("News <img src=x onerror=alert(1)>", 'https://a.com/x?a=1&b="2"')
    return Report(
        date="2026-12-03",
        generated_at=datetime(2026, 12, 3, tzinfo=UTC),
        model="fake",
        items=[item],
        ideas=[idea],
        sources=[],
    )


def settings(**kwargs) -> Settings:
    base = Settings(
        llm_provider="ollama", ollama_url="", ollama_model="", openai_base_url="", openai_api_key="",
        openai_model="", user_agent="t", data_dir=None, cache_dir=None, sources_file=None,
        digest_enabled=False,
    )  # fmt: skip
    return dataclasses.replace(base, **kwargs)


def test_digest_escapes_feed_content():
    digest = build_digest(report(), "https://site.example")
    assert "<script>" not in digest.html and "&lt;script&gt;" in digest.html
    assert "<img src=x" not in digest.html
    assert 'href="https://a.com/x?a=1&amp;b=&quot;2&quot;"' in digest.html


def test_digest_text_has_links_and_flame_for_tiny_ai():
    digest = build_digest(report(), "https://site.example")
    assert "🔥" in digest.text
    assert "https://site.example/ideas/2026-12-03-1" in digest.text


def test_digest_is_off_by_default():
    with pytest.raises(DigestError, match="off"):
        send_digest(settings(), build_digest(report(), "https://s"))


def test_digest_needs_addresses_and_keys():
    on = settings(digest_enabled=True)
    with pytest.raises(DigestError, match="FROM"):
        send_digest(on, build_digest(report(), "https://s"))
    with pytest.raises(DigestError, match="RESEND_API_KEY"):
        send_digest(
            settings(digest_enabled=True, digest_from="a@b.c", digest_to="d@e.f"),
            build_digest(report(), "https://s"),
        )


def test_unknown_provider_is_rejected():
    s = settings(
        digest_enabled=True, digest_from="a@b.c", digest_to="d@e.f", digest_provider="carrier-pigeon"
    )
    with pytest.raises(DigestError, match="unknown"):
        send_digest(s, build_digest(report(), "https://s"))
