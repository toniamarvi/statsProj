"""Database tables and the profile schemas."""

from datetime import UTC, date, datetime
from enum import StrEnum

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(UTC)


# --- My Team profile -------------------------------------------------------


class Pace(StrEnum):
    slow = "slow"
    moderate = "moderate"
    fast = "fast"


class DefensiveScheme(StrEnum):
    man_drop = "man_drop"
    man_switch = "man_switch"
    man_hedge = "man_hedge"
    pack_line = "pack_line"
    zone_2_3 = "zone_2_3"
    zone_1_3_1 = "zone_1_3_1"
    full_court_press = "full_court_press"
    mixed = "mixed"


class TeamProfileBase(SQLModel):
    team_name: str = Field(default="", max_length=120)
    pace: Pace = Pace.moderate
    offensive_style: str = Field(default="", max_length=1000)
    defensive_scheme: DefensiveScheme = DefensiveScheme.man_switch
    strengths: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    weaknesses: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    notes: str = Field(default="", max_length=2000)


class TeamProfile(TeamProfileBase, table=True):
    """The coach's own team. A single row (id=1) for the whole app."""

    id: int | None = Field(default=None, primary_key=True)
    updated_at: datetime = Field(default_factory=utcnow)


class TeamProfileUpdate(TeamProfileBase):
    pass


class TeamProfileRead(TeamProfileBase):
    updated_at: datetime | None = None
    is_set: bool = False


# --- Games ------------------------------------------------------------------


class Level(StrEnum):
    nba = "nba"
    g_league = "g_league"
    eybl = "eybl"
    high_school = "high_school"
    aau = "aau"
    other = "other"


class Game(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    opponent: str = Field(max_length=120)
    level: Level = Level.other
    nba_team_id: int | None = None
    game_date: date | None = None
    notes: str = Field(default="", max_length=2000)
    card_order: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=utcnow)


class Player(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", index=True)
    jersey: str = Field(default="", max_length=4)
    name: str = Field(default="", max_length=80)
    position: str = Field(default="", max_length=20)
    is_starter: bool = False
    nba_player_id: int | None = None
    sort: int = 0


class ClipStatus(StrEnum):
    queued = "queued"
    analyzing = "analyzing"
    done = "done"
    failed = "failed"


class Clip(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", index=True)
    filename: str = Field(max_length=255)
    status: ClipStatus = ClipStatus.queued
    summary: str = ""
    error: str = ""
    duration_sec: float | None = None
    possessions: int = 0
    observations: list[dict] = Field(default_factory=list, sa_column=Column(JSON))
    team_notes: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    # [{"jersey": "23", "zone": "wing3_left", "made": true, "timestamp_sec": 12.5}]
    shots: list[dict] | None = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=utcnow)


class JobStatus(StrEnum):
    idle = "idle"
    running = "running"
    ready = "ready"
    failed = "failed"


class Report(SQLModel, table=True):
    """The AI scouting report for a game (cards, detailed analysis, game plan)."""

    game_id: int = Field(foreign_key="game.id", primary_key=True)
    status: JobStatus = JobStatus.idle
    error: str = ""
    data: dict | None = Field(default=None, sa_column=Column(JSON))
    updated_at: datetime = Field(default_factory=utcnow)


class NbaStats(SQLModel, table=True):
    """Season stats for an NBA opponent, fetched from NBA.com via nba_api."""

    game_id: int = Field(foreign_key="game.id", primary_key=True)
    status: JobStatus = JobStatus.idle
    error: str = ""
    data: dict | None = Field(default=None, sa_column=Column(JSON))
    fetched_at: datetime | None = None


class ChatMessage(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", index=True)
    role: str = Field(max_length=10)  # "user" | "assistant"
    content: str
    proposal: dict | None = Field(default=None, sa_column=Column(JSON))
    proposal_status: str | None = None  # "pending" | "applied" | "dismissed"
    created_at: datetime = Field(default_factory=utcnow)
