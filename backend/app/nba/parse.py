"""Pure functions turning nba_api responses (get_normalized_dict()) into plain data."""

PLAY_TYPE_LABELS = {
    "Transition": "Transition",
    "Isolation": "Isolation",
    "PRBallHandler": "P&R ball handler",
    "PRRollman": "P&R roll man",
    "Postup": "Post-up",
    "Spotup": "Spot-up",
    "Handoff": "Handoff",
    "Cut": "Cut",
    "OffScreen": "Off screen",
    "OffRebound": "Putback",
    "Misc": "Misc",
}


def roster_rows(data: dict) -> list[dict]:
    """CommonTeamRoster -> [{jersey, name, position, nba_player_id}]."""
    return [
        {
            "jersey": str(row.get("NUM") or "").strip(),
            "name": str(row.get("PLAYER") or "").strip(),
            "position": str(row.get("POSITION") or "").strip(),
            "nba_player_id": row.get("PLAYER_ID"),
        }
        for row in data.get("CommonTeamRoster", [])
    ]


def latest_game_id(data: dict) -> str | None:
    """TeamGameLog -> the most recent game id (rows come newest first)."""
    rows = data.get("TeamGameLog", [])
    return str(rows[0].get("Game_ID")) if rows else None


def starter_ids(data: dict, team_id: int) -> set[int]:
    """BoxScoreTraditionalV3 -> player ids who started (starters have a position, bench don't)."""
    return {
        int(row["personId"])
        for row in data.get("PlayerStats", [])
        if int(row.get("teamId") or 0) == team_id and str(row.get("position") or "").strip()
    }


def player_season_stats(data: dict, limit: int = 12) -> list[dict]:
    """LeagueDashPlayerStats (per game, one team) -> key numbers, most minutes first."""
    rows = sorted(data.get("LeagueDashPlayerStats", []), key=lambda r: -(r.get("MIN") or 0))
    out = []
    for r in rows[:limit]:
        fga = r.get("FGA") or 0
        out.append(
            {
                "name": r.get("PLAYER_NAME", ""),
                "gp": r.get("GP"),
                "min": _round(r.get("MIN")),
                "pts": _round(r.get("PTS")),
                "ast": _round(r.get("AST")),
                "reb": _round(r.get("REB")),
                "fg3a": _round(r.get("FG3A")),
                "fg3_pct": _pct(r.get("FG3_PCT")),
                "three_rate": _pct((r.get("FG3A") or 0) / fga) if fga else None,
                "fta": _round(r.get("FTA")),
            }
        )
    return out


def team_play_type(data: dict, team_id: int) -> dict | None:
    """SynergyPlayTypes (team) -> this team's row for one play type."""
    for r in data.get("SynergyPlayType", []):
        if int(r.get("TEAM_ID") or 0) == team_id:
            return {
                "play_type": PLAY_TYPE_LABELS.get(r.get("PLAY_TYPE", ""), r.get("PLAY_TYPE", "")),
                "freq": _pct(r.get("POSS_PCT")),
                "ppp": _round(r.get("PPP"), 2),
                "percentile": _pct(r.get("PERCENTILE")),
            }
    return None


def player_play_types(data: dict, team_id: int, limit: int = 3) -> list[dict]:
    """SynergyPlayTypes (players, one play type) -> this team's top players by frequency."""
    rows = [r for r in data.get("SynergyPlayType", []) if int(r.get("TEAM_ID") or 0) == team_id]
    rows.sort(key=lambda r: -(r.get("POSS") or 0))
    return [
        {
            "name": r.get("PLAYER_NAME", ""),
            "play_type": PLAY_TYPE_LABELS.get(r.get("PLAY_TYPE", ""), r.get("PLAY_TYPE", "")),
            "freq": _pct(r.get("POSS_PCT")),
            "ppp": _round(r.get("PPP"), 2),
            "poss": r.get("POSS"),
        }
        for r in rows[:limit]
    ]


def top_lineups(data: dict, limit: int = 5) -> list[dict]:
    """TeamDashLineups -> most-used five-man lineups."""
    rows = sorted(data.get("Lineups", []), key=lambda r: -(r.get("MIN") or 0))
    return [
        {
            "players": str(r.get("GROUP_NAME", "")).replace(" - ", ", "),
            "min": _round(r.get("MIN")),
            "plus_minus": _round(r.get("PLUS_MINUS")),
            "gp": r.get("GP"),
        }
        for r in rows[:limit]
    ]


def stats_as_context(stats: dict) -> str:
    """Plain-text summary of NBA stats for the AI."""
    lines = [f"Season: {stats.get('season', '')}"]
    if stats.get("play_types"):
        lines.append("Team play types (share of possessions, points per possession):")
        lines += [f"  {p['play_type']}: {p['freq']}%, {p['ppp']} PPP" for p in stats["play_types"]]
    if stats.get("player_play_types"):
        lines.append("Top players by play type:")
        lines += [
            f"  {p['name']}: {p['play_type']} {p['freq']}% of his possessions, {p['ppp']} PPP"
            for p in stats["player_play_types"]
        ]
    if stats.get("players"):
        lines.append("Player season averages:")
        lines += [
            f"  {p['name']}: {p['min']} min, {p['pts']} pts, {p['ast']} ast, {p['reb']} reb, "
            f"{p['fg3a']} 3PA at {p['fg3_pct']}%, 3PA rate {p['three_rate']}%"
            for p in stats["players"]
        ]
    if stats.get("lineups"):
        lines.append("Most-used lineups:")
        lines += [
            f"  {lu['players']}: {lu['min']} min, {lu['plus_minus']:+}" for lu in stats["lineups"]
        ]
    return "\n".join(lines)


def _round(value, digits: int = 1):
    return round(float(value), digits) if value is not None else None


def _pct(value):
    return round(float(value) * 100, 1) if value is not None else None


def shot_zones(data: dict) -> dict[str, dict[str, list[int]]]:
    """ShotChartDetail (one team) -> {player_id: {zone: [made, attempts]}}."""
    from app.shots import add_shot, nba_zone

    out: dict[str, dict[str, list[int]]] = {}
    for r in data.get("Shot_Chart_Detail", []):
        zone = nba_zone(r.get("SHOT_ZONE_BASIC", ""), r.get("SHOT_ZONE_AREA", ""))
        if zone is None or r.get("PLAYER_ID") is None:
            continue
        key = str(r["PLAYER_ID"])
        out[key] = add_shot(out.get(key, {}), zone, bool(r.get("SHOT_MADE_FLAG")))
    return out
