from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from app.ai.schemas import ChatDraft, ClipAnalysisDraft, GamePlan, ReportDraft, RosterDraft


class AIError(Exception):
    """An AI call failed. The message is safe to show the coach."""


@dataclass(frozen=True)
class RosterLine:
    jersey: str
    name: str
    is_starter: bool


@dataclass(frozen=True)
class ClipInput:
    video: Path
    mime_type: str
    context: str
    roster: list[RosterLine]
    duration_sec: float | None


@dataclass(frozen=True)
class ReportInput:
    context: str
    opponent: str
    roster: list[RosterLine]
    observation_ids: list[str]
    has_stats: bool

    @property
    def has_starters(self) -> bool:
        return any(p.is_starter for p in self.roster)


@dataclass(frozen=True)
class ChatTurn:
    role: str  # "user" | "assistant"
    content: str


@dataclass(frozen=True)
class ChatInput:
    context: str
    message: str
    history: list[ChatTurn] = field(default_factory=list)
    game_plan: GamePlan | None = None
    profile: dict | None = None


class AIClient(Protocol):
    name: str

    def analyze_clip(self, clip: ClipInput) -> ClipAnalysisDraft: ...

    def build_report(self, report: ReportInput) -> ReportDraft: ...

    def chat(self, chat: ChatInput) -> ChatDraft: ...

    def read_roster(self, data: bytes, mime_type: str) -> RosterDraft: ...
