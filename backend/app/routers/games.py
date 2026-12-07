from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile
from sqlmodel import Session

from app.ai import AIClient, get_ai
from app.db import get_session
from app.errors import BadRequest
from app.models import Level
from app.schemas import (
    CardOrder,
    Dashboard,
    GameCreate,
    GameRead,
    PlayerIn,
    PlayerRead,
    RosterSuggestion,
    Simulation,
)
from app.services import clips as clip_service
from app.services import dashboard as dashboard_service
from app.services import games as game_service
from app.services import nba_stats as stats_service
from app.services import report as report_service
from app.services import simulation as simulation_service
from app.services.context import roster

router = APIRouter(prefix="/api/games", tags=["Games"])


@router.get("", response_model=list[GameRead])
def list_games(session: Session = Depends(get_session)):
    return game_service.list_games(session)


@router.post("", response_model=GameRead, status_code=201)
def create_game(data: GameCreate, tasks: BackgroundTasks, session: Session = Depends(get_session)):
    game = game_service.create_game(session, data)
    if game.level == Level.nba:
        stats_service.mark_fetching(session, game)
        tasks.add_task(stats_service.fetch_job, game.id)
    return game


@router.put("/{game_id}", response_model=GameRead)
def update_game(game_id: int, data: GameCreate, session: Session = Depends(get_session)):
    return game_service.update_game(session, game_service.get_game(session, game_id), data)


@router.get("/{game_id}/dashboard", response_model=Dashboard)
def dashboard(game_id: int, session: Session = Depends(get_session)):
    return dashboard_service.build(session, game_service.get_game(session, game_id))


@router.get("/{game_id}/simulation", response_model=Simulation)
def simulation(game_id: int, session: Session = Depends(get_session)):
    return simulation_service.build(session, game_service.get_game(session, game_id))


# --- roster ---------------------------------------------------------------------------------


@router.get("/{game_id}/roster", response_model=list[PlayerRead])
def get_roster(game_id: int, session: Session = Depends(get_session)):
    return roster(session, game_service.get_game(session, game_id).id)


@router.put("/{game_id}/roster", response_model=list[PlayerRead])
def put_roster(game_id: int, players: list[PlayerIn], session: Session = Depends(get_session)):
    return game_service.set_roster(session, game_service.get_game(session, game_id), players)


@router.get("/{game_id}/roster/nba", response_model=RosterSuggestion)
def nba_roster(game_id: int, session: Session = Depends(get_session)):
    return game_service.nba_roster(game_service.get_game(session, game_id))


@router.post("/{game_id}/roster/parse", response_model=RosterSuggestion)
async def parse_roster(
    game_id: int,
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    ai: AIClient = Depends(get_ai),
):
    game_service.get_game(session, game_id)
    data = await file.read()
    return game_service.parse_roster_file(data, file.content_type or "", file.filename or "", ai)


# --- clips, report, stats ---------------------------------------------------------------------


@router.post("/{game_id}/clips", status_code=202)
def upload_clips(
    game_id: int,
    tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    session: Session = Depends(get_session),
    ai: AIClient = Depends(get_ai),
):
    game = game_service.get_game(session, game_id)
    queued = clip_service.save_uploads(session, game, files)
    if queued:
        tasks.add_task(clip_service.process_job, game.id, queued, ai)
    return {"queued": queued}


@router.post("/{game_id}/report", status_code=202)
def rebuild_report(
    game_id: int,
    tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    ai: AIClient = Depends(get_ai),
):
    game = game_service.get_game(session, game_id)
    report_service.start_rebuild(session, game)
    tasks.add_task(report_service.rebuild_job, game.id, ai)
    return {"status": "running"}


@router.put("/{game_id}/card-order")
def card_order(game_id: int, body: CardOrder, session: Session = Depends(get_session)):
    game = game_service.get_game(session, game_id)
    return {"keys": report_service.set_card_order(session, game, body.keys)}


@router.post("/{game_id}/nba-stats", status_code=202)
def refresh_nba_stats(
    game_id: int, tasks: BackgroundTasks, session: Session = Depends(get_session)
):
    game = game_service.get_game(session, game_id)
    if game.level != Level.nba:
        raise BadRequest("NBA stats are only available for NBA games.")
    stats_service.mark_fetching(session, game)
    tasks.add_task(stats_service.fetch_job, game.id)
    return {"status": "running"}
