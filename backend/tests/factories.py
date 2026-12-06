from datetime import date

from sqlmodel import Session

from app.models import Clip, ClipStatus, Game, JobStatus, Level, NbaStats
from app.schemas import GameCreate, PlayerIn
from app.services import games as game_service

GAME_DATE = date(2027, 1, 15)
STARTERS = [
    ("30", "Stephen Curry"),
    ("23", "Draymond Green"),
    ("5", "Wing One"),
    ("8", "Wing Two"),
    ("15", "Big One"),
]
BENCH = [("11", "Bench Shooter"), ("2", "Bench Guard")]


def make_game(session: Session, level: Level = Level.high_school, starters: bool = True) -> Game:
    game = (
        game_service.create_game(
            session, GameCreate(opponent="Warriors", level=level, game_date=GAME_DATE)
        )
        if level != Level.nba
        else game_service.create_game(
            session, GameCreate(level=level, nba_team_id=1610612744, game_date=GAME_DATE)
        )
    )
    players = [PlayerIn(jersey=j, name=n, is_starter=starters) for j, n in STARTERS]
    players += [PlayerIn(jersey=j, name=n) for j, n in BENCH]
    game_service.set_roster(session, game, players)
    return game


def add_done_clip(session: Session, game: Game) -> Clip:
    clip = Clip(
        game_id=game.id, filename="a.mp4", status=ClipStatus.done, summary="s", possessions=2
    )
    session.add(clip)
    session.commit()
    session.refresh(clip)
    clip.observations = [
        {
            "id": f"c{clip.id}o1",
            "timestamp_sec": 1.0,
            "player_jersey": "30",
            "player_name": "Stephen Curry",
            "action_type": "pick_and_roll",
            "description": "pops",
            "outcome": "made 3",
            "frame_url": "/media/frames/x.jpg",
        },
    ]
    session.add(clip)
    session.commit()
    return clip


def add_stats(session: Session, game: Game) -> None:
    session.add(
        NbaStats(
            game_id=game.id,
            status=JobStatus.ready,
            data={
                "season": "2026-27",
                "players": [],
                "play_types": [],
                "player_play_types": [],
                "lineups": [],
            },
        )
    )
    session.commit()
