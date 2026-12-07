"""Clip upload and analysis (feature 3).

Each clip is saved to disk, analyzed by the AI, gets a few evidence stills, and is then deleted.
After a batch finishes the scouting report is rebuilt once.
"""

import logging
from pathlib import Path

from fastapi import UploadFile
from sqlmodel import Session, select

from app import db
from app.ai.base import AIClient, AIError, ClipInput
from app.config import settings
from app.errors import BadRequest
from app.models import Clip, ClipStatus, Game
from app.services import report as report_service
from app.services import video
from app.services.context import clip_context, roster, roster_lines
from app.shots import clean_zone

log = logging.getLogger(__name__)

VIDEO_TYPES = {
    ".mp4": "video/mp4",
    ".m4v": "video/mp4",
    ".mov": "video/quicktime",
    ".webm": "video/webm",
    ".mpeg": "video/mpeg",
    ".mpg": "video/mpeg",
    ".avi": "video/x-msvideo",
}
MAX_FILES_PER_UPLOAD = 10


def upload_dir() -> Path:
    return settings.media_dir / "uploads"


def frames_dir(game_id: int) -> Path:
    return settings.media_dir / "frames" / str(game_id)


def list_clips(session: Session, game_id: int) -> list[Clip]:
    return list(session.exec(select(Clip).where(Clip.game_id == game_id).order_by(Clip.id)))


def save_uploads(session: Session, game: Game, files: list[UploadFile]) -> list[int]:
    """Store uploaded files and create clip rows. Returns ids of clips queued for analysis."""
    if not files:
        raise BadRequest("Choose at least one clip.")
    if len(files) > MAX_FILES_PER_UPLOAD:
        raise BadRequest(f"Upload up to {MAX_FILES_PER_UPLOAD} clips at a time.")
    for f in files:
        if Path(f.filename or "").suffix.lower() not in VIDEO_TYPES:
            raise BadRequest(f"{f.filename}: use an MP4, MOV, WebM, MPEG or AVI video.")
    upload_dir().mkdir(parents=True, exist_ok=True)
    queued = []
    for f in files:
        clip = Clip(game_id=game.id, filename=Path(f.filename or "clip").name[:255])
        session.add(clip)
        session.commit()
        session.refresh(clip)
        error = _store(f, clip)
        if error:
            clip.status, clip.error = ClipStatus.failed, error
            _video_path(clip).unlink(missing_ok=True)
        else:
            queued.append(clip.id)
        session.add(clip)
        session.commit()
    return queued


def process_job(game_id: int, clip_ids: list[int], ai: AIClient) -> None:
    """Background job: analyze each queued clip, then rebuild the report once."""
    analyzed = 0
    for clip_id in clip_ids:
        with db.new_session() as session:
            if _analyze(session, clip_id, ai):
                analyzed += 1
    if analyzed:
        report_service.rebuild_job(game_id, ai)


def mark_interrupted(session: Session) -> None:
    """On startup: clips left mid-analysis by a restart can't resume."""
    stuck = session.exec(
        select(Clip).where(Clip.status.in_([ClipStatus.queued, ClipStatus.analyzing]))
    )
    for clip in stuck:
        clip.status = ClipStatus.failed
        clip.error = "The server restarted before this clip finished. Upload it again."
        _video_path(clip).unlink(missing_ok=True)
        session.add(clip)
    session.commit()


def _store(upload: UploadFile, clip: Clip) -> str:
    """Write the upload to disk with a size cap; return an error message or ''."""
    path = _video_path(clip)
    limit = settings.max_clip_mb * 1024 * 1024
    written = 0
    with path.open("wb") as out:
        while chunk := upload.file.read(1024 * 1024):
            written += len(chunk)
            if written > limit:
                return f"Too large. Keep clips under {settings.max_clip_mb} MB."
            out.write(chunk)
    clip.duration_sec = video.duration_sec(path)
    if clip.duration_sec is None:
        return "Couldn't read this video. Try exporting it as MP4."
    if clip.duration_sec > settings.max_clip_seconds:
        return f"Clip is {clip.duration_sec:.0f}s long. Keep clips to about 60 seconds."
    return ""


def _analyze(session: Session, clip_id: int, ai: AIClient) -> bool:
    clip = session.get(Clip, clip_id)
    if clip is None or clip.status != ClipStatus.queued:
        return False
    path = _video_path(clip)
    clip.status = ClipStatus.analyzing
    session.add(clip)
    session.commit()
    try:
        game = session.get(Game, clip.game_id)
        players = roster(session, game.id)
        draft = ai.analyze_clip(
            ClipInput(
                video=path,
                mime_type=VIDEO_TYPES[path.suffix.lower()],
                context=clip_context(session, game),
                roster=roster_lines(players),
                duration_sec=clip.duration_sec,
            )
        )
        clip.summary = draft.summary
        clip.possessions = max(draft.possessions, 0)
        clip.team_notes = draft.team_notes[:10]
        clip.observations = _observations(clip, draft.observations, path)
        clip.shots = _shots(draft.shots)
        clip.status = ClipStatus.done
        return True
    except AIError as exc:
        clip.status, clip.error = ClipStatus.failed, str(exc)
        return False
    except Exception:
        log.exception("Clip %s analysis crashed", clip_id)
        clip.status, clip.error = ClipStatus.failed, "Something went wrong analyzing this clip."
        return False
    finally:
        path.unlink(missing_ok=True)  # the video is never kept after analysis
        session.add(clip)
        session.commit()


def _shots(drafts: list) -> list[dict]:
    """Keep shots in a zone we chart; drop anything the model made up outside them."""
    out = []
    for shot in drafts[:80]:
        zone = clean_zone(shot.zone)
        if zone:
            out.append(
                {
                    "jersey": shot.player_jersey.strip().lstrip("#"),
                    "zone": zone,
                    "made": bool(shot.made),
                    "timestamp_sec": shot.timestamp_sec,
                }
            )
    return out


def _observations(clip: Clip, drafts: list, path: Path) -> list[dict]:
    out = []
    for i, obs in enumerate(drafts[:40], start=1):
        item = obs.model_dump()
        item["id"] = f"c{clip.id}o{i}"
        item["frame_url"] = None
        if i <= settings.frames_per_clip:
            frame = frames_dir(clip.game_id) / f"{clip.id}_{i}.jpg"
            if video.extract_frame(path, obs.timestamp_sec, frame):
                item["frame_url"] = f"/media/frames/{clip.game_id}/{frame.name}"
        out.append(item)
    return out


def _video_path(clip: Clip) -> Path:
    return upload_dir() / f"{clip.id}{Path(clip.filename).suffix.lower()}"
