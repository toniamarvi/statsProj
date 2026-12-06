from types import SimpleNamespace

import pytest

from app import ai
from app.ai.base import AIError, ReportInput, RosterLine
from app.ai.demo import DemoAI
from app.ai.gemini import GeminiAI
from app.ai.schemas import RosterDraft
from app.config import settings


def test_mode_is_demo_without_key_and_gemini_with_one(client, monkeypatch):
    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "ai_mode", "auto")
    assert client.get("/api/meta").json()["ai_mode"] == "demo"
    monkeypatch.setattr(settings, "gemini_api_key", "k")
    assert ai.ai_mode() == "gemini"
    monkeypatch.setattr(settings, "ai_mode", "demo")
    assert ai.ai_mode() == "demo"


def test_demo_report_has_team_card_one_card_per_starter_and_bench():
    roster = [
        RosterLine("30", "Curry", True),
        RosterLine("23", "Green", True),
        RosterLine("11", "Shooter", False),
    ]
    draft = DemoAI().build_report(ReportInput("ctx", "Warriors", roster, ["c1o1"], False))
    kinds = [c.kind for c in draft.cards]
    assert kinds.count("team") == 1 and kinds.count("starter") == 2 and "bench" in kinds


def _gemini_with(text=None, error=None):
    g = GeminiAI.__new__(GeminiAI)
    g.model = "m"

    def generate_content(**kwargs):
        if error:
            raise error
        return SimpleNamespace(text=text)

    g._client = SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    return g


def test_gemini_parses_valid_json():
    g = _gemini_with(
        text='{"players": [{"jersey": "3", "name": "A", "position": "G", "is_starter": true}]}'
    )
    assert g._generate(["x"], RosterDraft).players[0].name == "A"


@pytest.mark.parametrize(
    "kwargs", [{"text": "not json"}, {"text": None}, {"error": RuntimeError("quota exceeded")}]
)
def test_gemini_failures_become_friendly_ai_errors(kwargs):
    with pytest.raises(AIError):
        _gemini_with(**kwargs)._generate(["x"], RosterDraft)
