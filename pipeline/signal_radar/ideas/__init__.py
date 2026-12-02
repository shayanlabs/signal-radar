"""Turn ranked news into project ideas."""

from .engine import generate_ideas
from .provider import LLMError, Provider, make_provider

__all__ = ["LLMError", "Provider", "generate_ideas", "make_provider"]
