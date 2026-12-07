"""Fetches NBA data from NBA.com through nba_api. Every call can fail; callers handle NBAError."""

import logging

from app.config import settings
from app.nba import parse

log = logging.getLogger(__name__)

PLAY_TYPES = [
    "PRBallHandler",
    "Isolation",
    "Spotup",
    "Transition",
    "PRRollman",
    "OffScreen",
    "Handoff",
    "Cut",
    "Postup",
]
PLAYER_PLAY_TYPES = ["PRBallHandler", "Spotup", "Isolation", "PRRollman", "OffScreen"]


class NBAError(Exception):
    """NBA.com could not be reached or returned something unexpected."""


def current_season() -> str:
    from nba_api.stats.library.parameters import Season

    return settings.nba_season or Season.default


def previous_season(season: str) -> str:
    start = int(season[:4]) - 1
    return f"{start}-{str(start + 1)[2:]}"


def search_teams(query: str) -> list[dict]:
    """Offline search over the 30 NBA teams bundled with nba_api."""
    from nba_api.stats.static import teams

    q = query.strip().lower()
    out = []
    for t in teams.get_teams():
        haystack = " ".join([t["full_name"], t["abbreviation"], t["city"], t["nickname"]]).lower()
        if not q or q in haystack:
            out.append({k: t[k] for k in ("id", "full_name", "abbreviation", "city", "nickname")})
    return sorted(out, key=lambda t: t["full_name"])


def team_name(team_id: int) -> str | None:
    from nba_api.stats.static import teams

    team = teams.find_team_name_by_id(team_id)
    return team["full_name"] if team else None


def fetch_roster(team_id: int) -> list[dict]:
    """Roster with probable starters (the five who started the team's latest game)."""
    from nba_api.stats.endpoints import commonteamroster

    season = current_season()
    data = _call(
        lambda: commonteamroster.CommonTeamRoster(
            team_id=team_id, season=season, timeout=settings.nba_timeout_sec
        )
    )
    players = parse.roster_rows(data)
    if not players:
        raise NBAError("empty roster returned")
    try:
        starters = probable_starters(team_id)
    except NBAError:
        log.warning("Could not determine starters for team %s", team_id)
        starters = set()
    return [{**p, "is_starter": p["nba_player_id"] in starters} for p in players]


def probable_starters(team_id: int) -> set[int]:
    from nba_api.stats.endpoints import boxscoretraditionalv3, teamgamelog

    season = current_season()
    game_id = None
    for s in (season, previous_season(season)):
        log_data = _call(
            lambda s=s: teamgamelog.TeamGameLog(
                team_id=team_id, season=s, timeout=settings.nba_timeout_sec
            )
        )
        game_id = parse.latest_game_id(log_data)
        if game_id:
            break
    if not game_id:
        return set()
    box = _call(
        lambda: boxscoretraditionalv3.BoxScoreTraditionalV3(
            game_id=game_id, timeout=settings.nba_timeout_sec
        )
    )
    return parse.starter_ids(box, team_id)


def fetch_stats(team_id: int) -> dict:
    """Season stats for the AI. Partial results are fine; a fully failed fetch raises NBAError."""
    from nba_api.stats.endpoints import (
        leaguedashplayerstats,
        shotchartdetail,
        synergyplaytypes,
        teamdashlineups,
    )

    season = current_season()
    t = settings.nba_timeout_sec
    out: dict = {
        "season": season,
        "players": [],
        "play_types": [],
        "player_play_types": [],
        "lineups": [],
        "shot_zones": {},
    }
    errors = []

    def attempt(label, fn):
        try:
            return fn()
        except NBAError as exc:
            errors.append(f"{label}: {exc}")
            return None

    players = attempt(
        "players",
        lambda: _call(
            lambda: leaguedashplayerstats.LeagueDashPlayerStats(
                team_id_nullable=team_id, season=season, per_mode_detailed="PerGame", timeout=t
            )
        ),
    )
    if players:
        out["players"] = parse.player_season_stats(players)

    for play_type in PLAY_TYPES:
        data = attempt(
            play_type,
            lambda pt=play_type: _call(
                lambda: synergyplaytypes.SynergyPlayTypes(
                    season=season,
                    player_or_team_abbreviation="T",
                    play_type_nullable=pt,
                    type_grouping_nullable="offensive",
                    per_mode_simple="PerGame",
                    timeout=t,
                )
            ),
        )
        row = parse.team_play_type(data, team_id) if data else None
        if row:
            out["play_types"].append(row)
    out["play_types"].sort(key=lambda r: -(r["freq"] or 0))

    for play_type in PLAYER_PLAY_TYPES:
        data = attempt(
            f"players {play_type}",
            lambda pt=play_type: _call(
                lambda: synergyplaytypes.SynergyPlayTypes(
                    season=season,
                    player_or_team_abbreviation="P",
                    play_type_nullable=pt,
                    type_grouping_nullable="offensive",
                    per_mode_simple="PerGame",
                    timeout=t,
                )
            ),
        )
        if data:
            out["player_play_types"] += parse.player_play_types(data, team_id, limit=2)

    lineups = attempt(
        "lineups",
        lambda: _call(
            lambda: teamdashlineups.TeamDashLineups(
                team_id=team_id, season=season, group_quantity=5, timeout=t
            )
        ),
    )
    if lineups:
        out["lineups"] = parse.top_lineups(lineups)

    shots = attempt(
        "shot chart",
        lambda: _call(
            lambda: shotchartdetail.ShotChartDetail(
                team_id=team_id,
                player_id=0,
                season_nullable=season,
                context_measure_simple="FGA",
                timeout=t,
            )
        ),
    )
    if shots:
        out["shot_zones"] = parse.shot_zones(shots)

    if not (out["players"] or out["play_types"] or out["lineups"]):
        raise NBAError(errors[0].split(": ", 1)[-1] if errors else "no stats returned")
    out["partial_errors"] = errors
    return out


def _call(make_endpoint) -> dict:
    try:
        return make_endpoint().get_normalized_dict()
    except Exception as exc:  # timeouts, blocks, schema changes
        raise NBAError(f"request failed ({exc.__class__.__name__})") from exc
