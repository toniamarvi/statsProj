"""Database tables and API schemas."""

from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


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
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class TeamProfileUpdate(TeamProfileBase):
    pass


class TeamProfileRead(TeamProfileBase):
    updated_at: datetime | None = None
    is_set: bool = False
