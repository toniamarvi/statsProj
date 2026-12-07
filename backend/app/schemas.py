"""Request and response bodies for the HTTP API."""

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.ai.schemas import GamePlan
from app.models import ClipStatus, JobStatus, Level
from app.report_schema import ReportData


class GameCreate(BaseModel):
    opponent: str = Field(default="", max_length=120)
    level: Level = Level.other
    nba_team_id: int | None = None
    game_date: date | None = None
    notes: str = Field(default="", max_length=2000)


class GameRead(BaseModel):
    id: int
    opponent: str
    level: Level
    nba_team_id: int | None
    game_date: date | None
    notes: str
    created_at: datetime


class PlayerIn(BaseModel):
    jersey: str = Field(default="", max_length=4)
    name: str = Field(default="", max_length=80)
    position: str = Field(default="", max_length=20)
    is_starter: bool = False
    nba_player_id: int | None = None


class PlayerRead(PlayerIn):
    id: int


class RosterSuggestion(BaseModel):
    players: list[PlayerIn]
    source: str  # "nba" | "csv" | "ai" | "demo"
    message: str = ""


class ClipRead(BaseModel):
    id: int
    filename: str
    status: ClipStatus
    summary: str
    error: str
    duration_sec: float | None
    possessions: int
    created_at: datetime


class ReportRead(BaseModel):
    status: JobStatus
    error: str
    updated_at: datetime | None
    data: ReportData | None


class NbaStatsRead(BaseModel):
    status: JobStatus
    error: str
    fetched_at: datetime | None
    data: dict | None


class ShotZone(BaseModel):
    zone: str
    made: int
    attempts: int


class ShotChart(BaseModel):
    """One starter's shots by zone, from NBA season data and/or analyzed clips."""

    player: str
    jersey: str
    sources: list[str]
    made: int
    attempts: int
    zones: list[ShotZone]


class Dashboard(BaseModel):
    game: GameRead
    roster: list[PlayerRead]
    clips: list[ClipRead]
    report: ReportRead
    nba_stats: NbaStatsRead | None
    clips_required: bool
    can_build_report: bool
    needs_roster: bool
    busy: bool
    shot_charts: list[ShotChart] = Field(default_factory=list)


class SimOption(BaseModel):
    id: str
    text: str
    result: str = ""  # counter options: what happens on the replay if you pick this


class SimScenario(BaseModel):
    """One Live Simulation rep, built from a Key Analysis card."""

    key: str
    card_key: str
    title: str
    play: str  # pick_and_roll, isolation, spot_up, post_up, transition, off_screen
    outcome: str  # drive_left, drive_right, pull_up, roll, pop, kick_out, shoot, post_score
    handler: str  # jersey with the ball
    screener: str | None
    you_guard: str  # jersey you (the camera) are guarding
    question: str
    options: list[SimOption]
    answer: str
    counter_question: str
    counter_options: list[SimOption]
    counter_answer: str
    why: str
    confidence: str


class Simulation(BaseModel):
    game_id: int
    opponent: str
    ready: bool
    reason: str = ""
    starters: list[str] = Field(default_factory=list)
    scenarios: list[SimScenario] = Field(default_factory=list)


class CardOrder(BaseModel):
    keys: list[str] = Field(max_length=200)


class ChatSend(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatMessageRead(BaseModel):
    id: int
    role: str
    content: str
    proposal: dict | None
    proposal_status: str | None
    created_at: datetime


class GamePlanUpdate(GamePlan):
    pass


class Meta(BaseModel):
    ai_mode: str
    ai_model: str | None
    max_clip_seconds: float
    max_clip_mb: int
