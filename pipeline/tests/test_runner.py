import json

import pytest

from signal_radar.config import Settings
from signal_radar.models import Item
from signal_radar.runner import fetch_one, run_pipeline
from signal_radar.sources import SourcesError, load_sources

from .conftest import NOW, make_item

SOURCES_YAML = """
sources:
  - {id: good, name: Good Feed, topic: ai, type: rss, url: "https://good.example/feed"}
  - {id: bad, name: Bad Feed, topic: tech, type: rss, url: "https://bad.example/feed"}
  - {id: disabled, name: Off Feed, topic: world, type: rss, url: "https://off.example/feed", enabled: false}
"""


@pytest.fixture
def settings(tmp_path):
    sources = tmp_path / "sources.yaml"
    sources.write_text(SOURCES_YAML)
    return Settings(
        llm_provider="ollama",
        ollama_url="http://x",
        ollama_model="m",
        openai_base_url="",
        openai_api_key="",
        openai_model="",
        user_agent="test",
        data_dir=tmp_path / "data",
        cache_dir=tmp_path / "cache",
        sources_file=sources,
        digest_enabled=False,
    )


def fake_fetchers():
    def rss(client, source, cache_dir):
        if source.id == "bad":
            raise RuntimeError("boom")
        headlines = [
            "Quantized language model runs on an ESP32 microcontroller",
            "NASA announces new rover mission to explore Mars craters",
            "Open-source agent framework adds prompt injection defences",
            "Researchers release benchmark for robot manipulation skills",
            "Raspberry Pi unveils cheaper board for classrooms",
            "WebGPU brings fast diffusion models to the browser",
            "Rust rewrite of a popular compiler passes its test suite",
            "Fine-tuning small models on a single consumer graphics card",
        ]
        return [
            make_item(title, f"https://good.example/{i}", source_id="good", source="Good Feed")
            for i, title in enumerate(headlines)
        ]

    return {"rss": rss}


def test_disabled_sources_are_skipped(settings):
    assert [s.id for s in load_sources(settings.sources_file)] == ["good", "bad"]
    assert len(load_sources(settings.sources_file, only_enabled=False)) == 3


def test_missing_sources_file_gives_a_clear_error(tmp_path):
    with pytest.raises(SourcesError):
        load_sources(tmp_path / "nope.yaml")


def test_a_yaml_boolean_id_gives_a_clear_error(tmp_path):
    path = tmp_path / "s.yaml"
    path.write_text('sources:\n  - {id: off, name: A, topic: ai, type: rss, url: "https://a"}\n')
    with pytest.raises(SourcesError, match="invalid source entry"):
        load_sources(path)


def test_duplicate_source_ids_are_rejected(tmp_path):
    path = tmp_path / "s.yaml"
    path.write_text(
        'sources:\n  - {id: a, name: A, topic: ai, type: rss, url: "https://a"}\n'
        '  - {id: a, name: B, topic: ai, type: rss, url: "https://b"}\n'
    )
    with pytest.raises(SourcesError):
        load_sources(path)


def test_one_failing_source_is_recorded_not_raised(settings):
    sources = {s.id: s for s in load_sources(settings.sources_file)}
    items, result = fetch_one(None, sources["bad"], None, fake_fetchers())
    assert items == [] and not result.ok and "boom" in result.error


def test_full_run_without_llm_writes_valid_reports(settings):
    report = run_pipeline(settings, use_llm=False, now=NOW, fetchers=fake_fetchers())
    assert len(report.ideas) == 5
    assert report.model == "none"
    assert {r.source_id: r.ok for r in report.sources} == {"good": True, "bad": False}

    latest = json.loads((settings.data_dir / "latest.json").read_text())
    assert latest["date"] == "2026-12-03"
    assert (settings.data_dir / "2026-12-03.json").is_file()
    assert json.loads((settings.data_dir / "index.json").read_text())["dates"] == ["2026-12-03"]
    published = json.loads((settings.data_dir / "sources.json").read_text())["sources"]
    assert [s["id"] for s in published] == ["good", "bad", "disabled"]
    Item(**latest["items"][0])  # items round-trip through the schema


def test_old_items_are_dropped(settings):
    from datetime import timedelta

    def rss(client, source, cache_dir):
        return [
            make_item(
                "Ancient story about models",
                "https://good.example/old",
                source_id="good",
                published=NOW - timedelta(days=60),
            )
        ]

    report = run_pipeline(settings, use_llm=False, now=NOW, fetchers={"rss": rss})
    assert report.items == []
    assert len(report.ideas) == 0  # nothing to be inspired by, and no crash
