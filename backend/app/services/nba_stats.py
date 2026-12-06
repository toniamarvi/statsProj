"""NBA season stats for a game's opponent (feature 8)."""

import logging

from sqlmodel import Session

from app import db
from app.models import Game, JobStatus, NbaStats, utcnow
from app.nba import client as nba

log = logging.getLogger(__name__)


def mark_fetching(session: Session, game: Game) -> NbaStats:
    row = session.get(NbaStats, game.id) or NbaStats(game_id=game.id)
    row.status = JobStatus.running
    row.error = ""
    session.add(row)
    session.commit()
    return row


def fetch_job(game_id: int) -> None:
    """Background job: fetch stats from NBA.com and store them."""
    with db.new_session() as session:
        game = session.get(Game, game_id)
        row = session.get(NbaStats, game_id)
        if game is None or game.nba_team_id is None or row is None:
            return
        try:
            row.data = nba.fetch_stats(game.nba_team_id)
            row.status = JobStatus.ready
            row.error = ""
            row.fetched_at = utcnow()
        except nba.NBAError as exc:
            log.warning("NBA stats fetch failed for game %s: %s", game_id, exc)
            row.status = JobStatus.failed
            row.error = f"Couldn't load NBA stats from NBA.com ({exc})."
        session.add(row)
        session.commit()
