"""Shapes the AI must return. Kept flat and default-free so they work as Gemini response schemas."""

from pydantic import BaseModel

# --- Clip analysis -----------------------------------------------------------


class ObservationDraft(BaseModel):
    timestamp_sec: float
    player_jersey: str
    player_name: str
    action_type: str  # pick_and_roll, isolation, spot_up, transition, post_up, off_screen, ...
    description: str
    outcome: str


class ShotDraft(BaseModel):
    timestamp_sec: float
    player_jersey: str
    zone: str  # rim, paint, mid_left, mid_center, mid_right, corner3_left, wing3_left, top3, ...
    made: bool


class ClipAnalysisDraft(BaseModel):
    summary: str
    possessions: int
    observations: list[ObservationDraft]
    team_notes: list[str]
    shots: list[ShotDraft]


# --- Scouting report -----------------------------------------------------------


class CardDraft(BaseModel):
    kind: str  # "team" | "starter" | "bench" | "action"
    title: str
    player_jersey: str
    player_name: str
    action: str
    tendency: str
    counter: str
    seen: int | None
    opportunities: int | None
    confidence: str  # "high" | "medium" | "low"
    sources: str
    evidence_ids: list[str]
    headline: str  # plain-words conclusion for the card face, no numbers
    simple: str  # one plain sentence, naming the player: what they usually do
    simple_counter: str  # one plain sentence: how to stop it
    decoys: list[str]  # two believable plain sentences that are NOT what they usually do
    counter_decoys: list[str]  # two believable plain counters that are wrong for this
    counter_result: str  # one plain sentence: what happens when you defend it the right way
    counter_decoy_results: list[str]  # for each counter_decoy, why it still fails, in order


class PlayerReportDraft(BaseModel):
    player_jersey: str
    player_name: str
    is_starter: bool
    role: str
    favorite_spots: str
    strong_hand: str
    shot_profile: str
    how_to_guard: str


class TeamTendencies(BaseModel):
    sets: list[str]
    pace: str
    transition: str
    defenses: list[str]
    other: list[str]


class Matchup(BaseModel):
    opponent_player: str
    assignment: str


class GamePlan(BaseModel):
    defensive_keys: list[str]
    offensive_keys: list[str]
    matchups: list[Matchup]


class ReportDraft(BaseModel):
    summary: str
    cards: list[CardDraft]
    player_reports: list[PlayerReportDraft]
    team_tendencies: TeamTendencies
    matchup_adjustments: list[str]
    game_plan: GamePlan


# --- Chat ------------------------------------------------------------------------


class ProfileDraft(BaseModel):
    team_name: str
    pace: str
    offensive_style: str
    defensive_scheme: str
    strengths: list[str]
    weaknesses: list[str]
    notes: str


class ChatDraft(BaseModel):
    reply: str
    proposal_type: str  # "none" | "game_plan" | "team_profile"
    proposal_summary: str
    game_plan: GamePlan | None
    team_profile: ProfileDraft | None


# --- Roster reading ------------------------------------------------------------


class RosterEntryDraft(BaseModel):
    jersey: str
    name: str
    position: str
    is_starter: bool


class RosterDraft(BaseModel):
    players: list[RosterEntryDraft]
