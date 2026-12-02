"""LLM providers. Swap them with one environment variable (SIGNAL_RADAR_LLM_PROVIDER)."""

from __future__ import annotations

import re
from typing import Protocol

import httpx

from ..config import Settings

LLM_TIMEOUT = 240.0
_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


class LLMError(RuntimeError):
    """The model could not be reached or gave an unusable HTTP answer."""


class Provider(Protocol):
    name: str

    def complete(self, system: str, user: str) -> str: ...


def strip_thinking(text: str) -> str:
    """Remove <think>…</think> blocks that some reasoning models put in their reply."""
    return _THINK_RE.sub("", text).strip()


class OllamaProvider:
    def __init__(self, url: str, model: str) -> None:
        self.url = url
        self.model = model
        self.name = f"ollama:{model}"

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "think": False,
            "options": {"temperature": 0.7},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            response = httpx.post(f"{self.url}/api/chat", json=payload, timeout=LLM_TIMEOUT)
            response.raise_for_status()
            return strip_thinking(response.json()["message"]["content"])
        except (httpx.HTTPError, KeyError, ValueError) as exc:
            raise LLMError(f"ollama request failed: {type(exc).__name__}") from exc


class OpenAICompatibleProvider:
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self.base_url = base_url
        self.api_key = api_key
        self.model = model
        self.name = f"openai:{model}"

    def complete(self, system: str, user: str) -> str:
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        payload = {
            "model": self.model,
            "temperature": 0.7,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=LLM_TIMEOUT
            )
            response.raise_for_status()
            return strip_thinking(response.json()["choices"][0]["message"]["content"])
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
            raise LLMError(f"openai-compatible request failed: {type(exc).__name__}") from exc


def make_provider(settings: Settings) -> Provider:
    if settings.llm_provider == "ollama":
        return OllamaProvider(settings.ollama_url, settings.ollama_model)
    if settings.llm_provider == "openai":
        if not (settings.openai_base_url and settings.openai_model):
            raise LLMError("openai provider needs SIGNAL_RADAR_OPENAI_BASE_URL and _MODEL")
        return OpenAICompatibleProvider(
            settings.openai_base_url, settings.openai_api_key, settings.openai_model
        )
    raise LLMError(f"unknown provider: {settings.llm_provider!r} (use ollama or openai)")
