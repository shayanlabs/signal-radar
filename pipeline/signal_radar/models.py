"""Data shapes shared by the whole pipeline."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Topic = Literal["ai", "tiny", "space", "tech", "world", "build"]
SourceType = Literal["rss", "hn", "spaceflight", "github"]

TOPICS: tuple[str, ...] = ("ai", "tiny", "space", "tech", "world", "build")


class Source(BaseModel):
    id: str
    name: str
    topic: Topic
    type: SourceType
    url: str
    query: str = ""
    enabled: bool = True
    weight: float = Field(default=1.0, ge=0.1, le=3.0)
    limit: int = Field(default=30, ge=1, le=200)
    terms: str = ""
    note: str = ""


class Item(BaseModel):
    id: str
    title: str
    url: str
    source_id: str
    source: str
    topic: Topic
    published: datetime | None = None
    summary: str = ""
    points: int | None = None
    score: float = 0.0
    tags: list[str] = Field(default_factory=list)


class Idea(BaseModel):
    title: str = Field(min_length=5, max_length=90)
    pitch: str = Field(min_length=10, max_length=280)
    difficulty: int = Field(ge=1, le=5)
    stack: list[str] = Field(min_length=1, max_length=6)
    first_step: str = Field(min_length=10, max_length=280)
    hardware: str = "none"
    tags: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list, description="URLs of the inspiring news")
    generated_by: Literal["llm", "template"] = "llm"


class SourceResult(BaseModel):
    source_id: str
    name: str
    ok: bool
    items: int = 0
    error: str = ""
    ms: int = 0


class Report(BaseModel):
    date: str
    generated_at: datetime
    model: str
    items: list[Item]
    ideas: list[Idea]
    sources: list[SourceResult]
