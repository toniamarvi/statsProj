"""Games (one per matchup) and their opponent rosters."""

import csv
import io

from sqlmodel import Session, delete, select

from app.ai.base import AIClient, AIError
from app.errors import BadRequest, NotFound
from app.models import Game, Level, Player
from app.nba import client as nba
from app.schemas import GameCreate, PlayerIn, RosterSuggestion
from app.services.context import roster

MAX_STARTERS = 5
ROSTER_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/heic", "application/pdf"}
MAX_ROSTER_BYTES = 15 * 1024 * 1024


def list_games(session: Session) -> list[Game]:
    stmt = select(Game).order_by(Game.game_date.is_(None), Game.game_date, Game.id)
    return list(session.exec(stmt))


def get_game(session: Session, game_id: int) -> Game:
    game = session.get(Game, game_id)
    if game is None:
        raise NotFound(f"Game {game_id} not found")
    return game


def create_game(session: Session, data: GameCreate) -> Game:
    opponent = data.opponent.strip()
    if data.level == Level.nba:
        if data.nba_team_id is None:
            raise BadRequest("Pick the NBA team you're playing.")
        name = nba.team_name(data.nba_team_id)
        if name is None:
            raise BadRequest("Unknown NBA team.")
        opponent = opponent or name
    elif data.nba_team_id is not None:
        raise BadRequest("Only NBA games can be linked to an NBA team.")
    if not opponent:
        raise BadRequest("Enter the opponent's name.")
    if data.game_date is None:
        raise BadRequest("Pick the game date.")
    game = Game(
        opponent=opponent,
        level=data.level,
        nba_team_id=data.nba_team_id,
        game_date=data.game_date,
        notes=data.notes.strip(),
    )
    session.add(game)
    session.commit()
    session.refresh(game)
    return game


def update_game(session: Session, game: Game, data: GameCreate) -> Game:
    if not data.opponent.strip():
        raise BadRequest("Enter the opponent's name.")
    if data.game_date is None:
        raise BadRequest("Pick the game date.")
    game.opponent = data.opponent.strip()
    game.game_date = data.game_date
    game.notes = data.notes.strip()
    session.add(game)
    session.commit()
    session.refresh(game)
    return game


def set_roster(session: Session, game: Game, players: list[PlayerIn]) -> list[Player]:
    cleaned = _clean_roster(players)
    starters = sum(p.is_starter for p in cleaned)
    if starters > MAX_STARTERS:
        raise BadRequest(f"{starters} starters are marked. Mark at most {MAX_STARTERS}.")
    session.exec(delete(Player).where(Player.game_id == game.id))
    for i, p in enumerate(cleaned):
        session.add(Player(game_id=game.id, sort=i, **p.model_dump()))
    session.commit()
    return roster(session, game.id)


def nba_roster(game: Game) -> RosterSuggestion:
    if game.nba_team_id is None:
        raise BadRequest("This game isn't linked to an NBA team.")
    try:
        rows = nba.fetch_roster(game.nba_team_id)
    except nba.NBAError as exc:
        raise BadRequest(
            f"Couldn't load the roster from NBA.com ({exc}). Enter it by hand or upload one."
        ) from exc
    starters = sum(r["is_starter"] for r in rows)
    message = (
        f"Probable starters are from {game.opponent}'s latest game. Check for injuries and changes."
        if starters
        else "NBA.com didn't say who started their latest game. Mark the starters yourself."
    )
    return RosterSuggestion(players=[PlayerIn(**r) for r in rows], source="nba", message=message)


def parse_roster_file(data: bytes, mime_type: str, filename: str, ai: AIClient) -> RosterSuggestion:
    if len(data) > MAX_ROSTER_BYTES:
        raise BadRequest("That file is too large. Keep roster files under 15 MB.")
    name = filename.lower()
    if name.endswith((".csv", ".txt")) or mime_type in ("text/csv", "text/plain"):
        return RosterSuggestion(players=_parse_csv(data), source="csv")
    if mime_type not in ROSTER_IMAGE_TYPES:
        raise BadRequest("Upload a CSV, a photo (PNG or JPEG) or a PDF of the roster.")
    try:
        draft = ai.read_roster(data, mime_type)
    except AIError as exc:
        raise BadRequest(str(exc)) from exc
    players = [PlayerIn(**p.model_dump()) for p in draft.players]
    message = "Read by the AI. Check every name and number before saving."
    if ai.name == "demo":
        message = "Demo mode: sample players. Add a Gemini API key to read real rosters."
    return RosterSuggestion(players=_clean_roster(players), source=ai.name, message=message)


def _parse_csv(data: bytes) -> list[PlayerIn]:
    """CSV with a header (jersey, name, position, starter; any order) or no header."""
    text = data.decode("utf-8-sig", errors="replace")
    rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if not rows:
        raise BadRequest("The CSV is empty.")
    header = [c.strip().lower() for c in rows[0]]
    cols = _csv_columns(header)
    body = rows[1:] if cols else rows
    cols = cols or {"jersey": 0, "name": 1, "position": 2, "starter": 3}
    players = []
    for r in body:

        def cell(key: str) -> str:
            i = cols.get(key)
            return r[i].strip() if i is not None and i < len(r) else ""

        players.append(
            PlayerIn(
                jersey=cell("jersey").lstrip("#")[:4],
                name=cell("name")[:80],
                position=cell("position")[:20],
                is_starter=cell("starter").lower() in ("1", "y", "yes", "true", "x", "starter"),
            )
        )
    cleaned = _clean_roster(players)
    if not cleaned:
        raise BadRequest(
            "No players found in the CSV. Use columns: jersey, name, position, starter."
        )
    return cleaned


def _csv_columns(header: list[str]) -> dict[str, int]:
    aliases = {
        "jersey": ("jersey", "number", "num", "no", "#"),
        "name": ("name", "player", "player name"),
        "position": ("position", "pos"),
        "starter": ("starter", "starting", "start"),
    }
    cols = {}
    for key, names in aliases.items():
        for i, h in enumerate(header):
            if h in names:
                cols[key] = i
                break
    return cols if "name" in cols or "jersey" in cols else {}


def _clean_roster(players: list[PlayerIn]) -> list[PlayerIn]:
    out: list[PlayerIn] = []
    seen: set[tuple[str, str]] = set()
    for p in players:
        jersey = "".join(ch for ch in p.jersey if ch.isdigit())[:4]
        name = " ".join(p.name.split())[:80]
        if not jersey and not name:
            continue
        key = (jersey, name.lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(p.model_copy(update={"jersey": jersey, "name": name}))
    return out[:30]
