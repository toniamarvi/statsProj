"""Gemini retries when Google is overloaded and explains failures in plain words."""

import pytest
from google.genai.errors import APIError

from app.ai.base import AIError
from app.ai.gemini import RETRY_DELAYS_SEC, GeminiAI
from app.ai.schemas import RosterDraft


def _error(code: int, status: str) -> APIError:
    return APIError(code, {"error": {"code": code, "message": "busy", "status": status}})


class _Response:
    text = '{"players": []}'


class _Models:
    def __init__(self, failures: list[Exception]):
        self.failures = list(failures)
        self.calls = 0

    def generate_content(self, **_):
        self.calls += 1
        if self.failures:
            raise self.failures.pop(0)
        return _Response()


def _gemini(failures: list[Exception]) -> tuple[GeminiAI, _Models, list[float]]:
    ai = GeminiAI.__new__(GeminiAI)
    models = _Models(failures)
    ai._client = type("C", (), {"models": models})()
    ai.model = "test-model"
    slept: list[float] = []
    ai._sleep = slept.append
    return ai, models, slept


def test_retries_503_then_succeeds():
    ai, models, slept = _gemini([_error(503, "UNAVAILABLE"), _error(503, "UNAVAILABLE")])
    assert ai._generate(["hi"], RosterDraft).players == []
    assert models.calls == 3
    assert slept == list(RETRY_DELAYS_SEC[:2])


def test_gives_up_with_plain_message_when_still_overloaded():
    ai, models, _ = _gemini([_error(503, "UNAVAILABLE")] * 10)
    with pytest.raises(AIError, match="overloaded right now"):
        ai._generate(["hi"], RosterDraft)
    assert models.calls == len(RETRY_DELAYS_SEC) + 1


def test_bad_key_fails_at_once():
    ai, models, slept = _gemini([_error(403, "PERMISSION_DENIED")])
    with pytest.raises(AIError, match="GEMINI_API_KEY"):
        ai._generate(["hi"], RosterDraft)
    assert models.calls == 1 and slept == []
