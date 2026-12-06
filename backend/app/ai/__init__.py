"""Picks the AI client: Gemini when a key is set, otherwise the demo client."""

from functools import lru_cache

from app.ai.base import AIClient, AIError
from app.config import settings

__all__ = ["AIClient", "AIError", "get_ai", "ai_mode"]


def ai_mode() -> str:
    if settings.ai_mode in ("gemini", "demo"):
        return settings.ai_mode
    return "gemini" if settings.gemini_api_key else "demo"


@lru_cache
def _build(mode: str) -> AIClient:
    if mode == "gemini":
        if not settings.gemini_api_key:
            raise AIError("AI_MODE is 'gemini' but GEMINI_API_KEY is not set in backend/.env.")
        from app.ai.gemini import GeminiAI

        return GeminiAI(settings.gemini_api_key, settings.gemini_model)
    from app.ai.demo import DemoAI

    return DemoAI()


def get_ai() -> AIClient:
    """FastAPI dependency. Tests override it with a fake."""
    return _build(ai_mode())
