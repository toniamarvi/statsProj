"""Everything the dashboard page needs for one game, in one response."""

from sqlmodel import Session

from app.models import ClipStatus, Game, JobStatus, Level, NbaStats
from app.report_schema import ReportData
from app.schemas import (
    ClipRead,
    Dashboard,
    GameRead,
    NbaStatsRead,
    PlayerRead,
    ReportRead,
)
from app.services import clips as clip_service
from app.services import report as report_service
from app.services import shot_charts
from app.services.context import roster


def build(session: Session, game: Game) -> Dashboard:
    players = roster(session, game.id)
    clips = clip_service.list_clips(session, game.id)
    report = report_service.get_report(session, game.id)
    data = ReportData.model_validate(report.data) if report.data else None
    if data is not None:
        data = report_service.ordered(data, game.card_order)
    stats = session.get(NbaStats, game.id) if game.level == Level.nba else None
    busy = (
        report.status == JobStatus.running
        or any(c.status in (ClipStatus.queued, ClipStatus.analyzing) for c in clips)
        or (stats is not None and stats.status == JobStatus.running)
    )
    return Dashboard(
        game=GameRead.model_validate(game, from_attributes=True),
        roster=[PlayerRead.model_validate(p, from_attributes=True) for p in players],
        clips=[ClipRead.model_validate(c, from_attributes=True) for c in clips],
        report=ReportRead(
            status=report.status,
            error=report.error,
            updated_at=report.updated_at if report.data else None,
            data=data,
        ),
        nba_stats=NbaStatsRead.model_validate(stats, from_attributes=True) if stats else None,
        clips_required=report_service.clips_required(game),
        can_build_report=report_service.can_build(session, game),
        needs_roster=not any(p.is_starter for p in players),
        busy=busy,
        shot_charts=shot_charts.for_starters(players, clips, stats),
    )
