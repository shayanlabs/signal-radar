"""Settings, read from environment variables (optionally from a local .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PIPELINE_DIR = PACKAGE_DIR.parent
REPO_ROOT = PIPELINE_DIR.parent

DEFAULT_USER_AGENT = "signal-radar/0.1 (+https://github.com/shayanlabs/signal-radar)"


def load_dotenv(path: Path) -> None:
    """Load KEY=VALUE lines from a .env file without overriding the real environment."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    ollama_url: str
    ollama_model: str
    openai_base_url: str
    openai_api_key: str
    openai_model: str
    user_agent: str
    data_dir: Path
    cache_dir: Path
    sources_file: Path
    digest_enabled: bool
    digest_provider: str = "resend"
    digest_from: str = ""
    digest_to: str = ""
    resend_api_key: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    site_url: str = "https://signal-radar.vercel.app"


def get_settings() -> Settings:
    load_dotenv(REPO_ROOT / ".env")
    load_dotenv(Path.cwd() / ".env")
    env = os.environ.get
    return Settings(
        llm_provider=env("SIGNAL_RADAR_LLM_PROVIDER", "ollama").lower(),
        ollama_url=env("SIGNAL_RADAR_OLLAMA_URL", "http://localhost:11434").rstrip("/"),
        ollama_model=env("SIGNAL_RADAR_OLLAMA_MODEL", "qwen3:1.7b"),
        openai_base_url=env("SIGNAL_RADAR_OPENAI_BASE_URL", "").rstrip("/"),
        openai_api_key=env("SIGNAL_RADAR_OPENAI_API_KEY", ""),
        openai_model=env("SIGNAL_RADAR_OPENAI_MODEL", ""),
        user_agent=env("SIGNAL_RADAR_USER_AGENT", DEFAULT_USER_AGENT),
        data_dir=Path(env("SIGNAL_RADAR_DATA_DIR", str(REPO_ROOT / "data"))),
        cache_dir=Path(env("SIGNAL_RADAR_CACHE_DIR", str(REPO_ROOT / ".cache"))),
        sources_file=Path(env("SIGNAL_RADAR_SOURCES", str(PIPELINE_DIR / "sources.yaml"))),
        digest_enabled=env("SIGNAL_RADAR_DIGEST_ENABLED", "false").lower() == "true",
        digest_provider=env("SIGNAL_RADAR_DIGEST_PROVIDER", "resend").lower(),
        digest_from=env("SIGNAL_RADAR_DIGEST_FROM", ""),
        digest_to=env("SIGNAL_RADAR_DIGEST_TO", ""),
        resend_api_key=env("SIGNAL_RADAR_RESEND_API_KEY", ""),
        smtp_host=env("SIGNAL_RADAR_SMTP_HOST", ""),
        smtp_port=int(env("SIGNAL_RADAR_SMTP_PORT", "587") or "587"),
        smtp_user=env("SIGNAL_RADAR_SMTP_USER", ""),
        smtp_password=env("SIGNAL_RADAR_SMTP_PASSWORD", ""),
        site_url=env("SIGNAL_RADAR_SITE_URL", "https://signal-radar.vercel.app").rstrip("/"),
    )
