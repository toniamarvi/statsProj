"""Builds the plain-text context the AI receives for a game."""

import json

from sqlmodel import Session, select

from app.ai.base import RosterLine
from app.models import Clip, ClipStatus, Game, NbaStats, Player, Report
from app.nba.parse import stats_as_context
from app.services import profile as profile_service

LEVEL_LABELS = {
    "nba": "NBA",
    "g_league": "G League",
    "eybl": "EYBL / Nike AAU",
    "high_school": "High school varsity",
    "aau": "AAU club",
    "other": "Other",
}


def roster(session: Session, game_id: int) -> list[Player]:
    stmt = select(Player).where(Player.game_id == game_id).order_by(Player.sort, Player.id)
    return list(session.exec(stmt))


def roster_lines(players: list[Player]) -> list[RosterLine]:
    return [RosterLine(p.jersey, p.name, p.is_starter) for p in players]


def done_clips(session: Session, game_id: int) -> list[Clip]:
    stmt = select(Clip).where(Clip.game_id == game_id, Clip.status == ClipStatus.done)
    return list(session.exec(stmt.order_by(Clip.id)))


def player_label(jersey: str, name: str) -> str:
    if name and jersey:
        return f"#{jersey} {name}"
    return name or (f"#{jersey}" if jersey else "team")


def game_context(session: Session, game: Game, *, with_report: bool = False) -> str:
    parts = [
        _header(game),
        profile_service.profile_as_context(profile_service.get_profile(session)),
    ]
    parts.append(_roster_text(roster(session, game.id)))
    stats = session.get(NbaStats, game.id)
    if stats and stats.data:
        parts.append("NBA season stats (from NBA.com):\n" + stats_as_context(stats.data))
    parts.append(_observations_text(done_clips(session, game.id)))
    if with_report:
        report = session.get(Report, game.id)
        if report and report.data:
            parts.append("Current scouting report (JSON):\n" + _compact_report(report.data))
    return "\n\n".join(p for p in parts if p)


def clip_context(session: Session, game: Game) -> str:
    """Smaller context for analyzing one clip: who the opponent is and who is on the roster."""
    return "\n\n".join([_header(game), _roster_text(roster(session, game.id))])


def _header(game: Game) -> str:
    lines = [f"Opponent: {game.opponent}", f"Level: {LEVEL_LABELS.get(game.level, game.level)}"]
    if game.game_date:
        lines.append(f"Game date: {game.game_date.isoformat()}")
    if game.notes:
        lines.append(f"Coach's notes about this game: {game.notes}")
    return "\n".join(lines)


def _roster_text(players: list[Player]) -> str:
    if not players:
        return "Opponent roster: not provided. Identify players by jersey number."
    starters = [p for p in players if p.is_starter]
    lines = ["Opponent roster:"]
    for p in players:
        role = "starter" if p.is_starter else "bench"
        pos = f" ({p.position})" if p.position else ""
        lines.append(f"  {player_label(p.jersey, p.name)}{pos}, {role}")
    if starters:
        lines.append("Starters: " + ", ".join(player_label(p.jersey, p.name) for p in starters))
    else:
        lines.append("No starters are marked.")
    return "\n".join(lines)


def _observations_text(clips: list[Clip]) -> str:
    if not clips:
        return "Film observations: none (no clips analyzed yet)."
    lines = ["Film observations (id, clip, time, player, action: description -> outcome):"]
    for clip in clips:
        lines.append(f"  Clip {clip.id} ({clip.filename}): {clip.summary}")
        for obs in clip.observations:
            who = player_label(obs.get("player_jersey", ""), obs.get("player_name", ""))
            lines.append(
                f"    [{obs['id']}] t={obs.get('timestamp_sec', 0)}s {who}, "
                f"{obs.get('action_type', '')}: {obs.get('description', '')} -> "
                f"{obs.get('outcome', '')}"
            )
        for note in clip.team_notes:
            lines.append(f"    team note: {note}")
    return "\n".join(lines)


def _compact_report(data: dict) -> str:
    slim = {k: v for k, v in data.items() if k not in ("clip_count", "used_nba_stats")}
    for key in ("cards", "bench_cards"):
        slim[key] = [{k: v for k, v in c.items() if k != "evidence"} for c in slim.get(key, [])]
    return json.dumps(slim, separators=(",", ":"))
