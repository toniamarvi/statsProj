import re

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse

from app.ai import ai_mode
from app.config import settings
from app.errors import NotFound
from app.nba import client as nba
from app.schemas import Meta

router = APIRouter(prefix="/api", tags=["Meta"])


@router.get("/meta", response_model=Meta)
def meta() -> Meta:
    mode = ai_mode()
    return Meta(
        ai_mode=mode,
        ai_model=settings.gemini_model if mode == "gemini" else None,
        max_clip_seconds=settings.max_clip_seconds,
        max_clip_mb=settings.max_clip_mb,
    )


@router.get("/nba/teams")
def nba_teams(q: str = Query(default="", max_length=60)) -> list[dict]:
    return nba.search_teams(q)


media = APIRouter(tags=["Meta"])
FRAME_NAME = re.compile(r"^[0-9]+_[0-9]+\.jpg$")


@media.get("/media/frames/{game_id}/{name}")
def frame(game_id: int, name: str) -> FileResponse:
    """Evidence stills saved from analyzed clips."""
    path = settings.media_dir / "frames" / str(game_id) / name
    if not FRAME_NAME.match(name) or not path.is_file():
        raise NotFound("No such frame")
    return FileResponse(path, media_type="image/jpeg")
