"""Shot charts by zone for the opponent's starters."""

from app.models import Clip, ClipStatus, NbaStats, Player
from app.schemas import ShotChart, ShotZone
from app.services.context import player_label
from app.shots import ZONES, Tally, add_shot, merge


def for_starters(
    players: list[Player], clips: list[Clip], stats: NbaStats | None
) -> list[ShotChart]:
    nba_zones = ((stats.data or {}).get("shot_zones") or {}) if stats else {}
    charts = []
    for p in (p for p in players if p.is_starter):
        season: Tally = nba_zones.get(str(p.nba_player_id), {}) if p.nba_player_id else {}
        film = _clip_tally(clips, p.jersey)
        sources = [s for s, t in (("NBA season", season), ("Clips", film)) if t]
        charts.append(
            _chart(player_label(p.jersey, p.name), p.jersey, sources, merge(season, film))
        )
    return charts


def _clip_tally(clips: list[Clip], jersey: str) -> Tally:
    tally: Tally = {}
    if not jersey:
        return tally
    for clip in clips:
        if clip.status != ClipStatus.done:
            continue
        for shot in clip.shots or []:
            if shot.get("jersey") == jersey and shot.get("zone") in ZONES:
                tally = add_shot(tally, shot["zone"], bool(shot.get("made")))
    return tally


def _chart(player: str, jersey: str, sources: list[str], tally: Tally) -> ShotChart:
    zones = [ShotZone(zone=z, made=tally[z][0], attempts=tally[z][1]) for z in ZONES if z in tally]
    return ShotChart(
        player=player,
        jersey=jersey,
        sources=sources,
        made=sum(z.made for z in zones),
        attempts=sum(z.attempts for z in zones),
        zones=zones,
    )
