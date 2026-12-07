"""The stored scouting report (Report.data) as served to the dashboard."""

from typing import Literal

from pydantic import BaseModel, Field

from app.ai.schemas import GamePlan, TeamTendencies

CardKind = Literal["team", "starter", "bench", "action"]
Confidence = Literal["high", "medium", "low"]


class Evidence(BaseModel):
    clip_id: int
    timestamp_sec: float
    frame_url: str | None = None
    note: str = ""


class Card(BaseModel):
    key: str
    kind: CardKind
    title: str
    player: str | None = None
    action: str
    tendency: str
    counter: str
    seen: int | None = None
    opportunities: int | None = None
    confidence: Confidence = "low"
    sources: str = ""
    evidence: list[Evidence] = Field(default_factory=list)
    # Plain-language fields for the card face and the Live Simulation (older reports lack them).
    headline: str = ""
    key_tendencies: list[str] = Field(default_factory=list)
    simple: str = ""
    simple_counter: str = ""
    decoys: list[str] = Field(default_factory=list)
    counter_decoys: list[str] = Field(default_factory=list)
    counter_result: str = ""
    counter_decoy_results: list[str] = Field(default_factory=list)


class PlayerReport(BaseModel):
    player: str
    is_starter: bool
    role: str = ""
    favorite_spots: str = ""
    strong_hand: str = ""
    shot_profile: str = ""
    how_to_guard: str = ""


class ReportData(BaseModel):
    summary: str = ""
    cards: list[Card] = Field(default_factory=list)  # team, starter and action cards
    bench_cards: list[Card] = Field(default_factory=list)
    starter_reports: list[PlayerReport] = Field(default_factory=list)
    bench_reports: list[PlayerReport] = Field(default_factory=list)
    team_tendencies: TeamTendencies = Field(
        default_factory=lambda: TeamTendencies(
            sets=[], pace="", transition="", defenses=[], other=[]
        )
    )
    matchup_adjustments: list[str] = Field(default_factory=list)
    game_plan: GamePlan = Field(
        default_factory=lambda: GamePlan(defensive_keys=[], offensive_keys=[], matchups=[])
    )
    clip_count: int = 0
    used_nba_stats: bool = False
    needs_roster: bool = False
