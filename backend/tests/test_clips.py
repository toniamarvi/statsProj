import shutil

from app.config import settings
from app.models import Level
from app.services import clips as clip_service
from tests.factories import make_game


def _upload(client, game_id, path, name="clip.mp4"):
    with path.open("rb") as f:
        return client.post(f"/api/games/{game_id}/clips", files=[("files", (name, f, "video/mp4"))])


def test_clip_is_analyzed_framed_deleted_and_report_built(client, session, sample_video, fake_ai):
    game = make_game(session)
    res = _upload(client, game.id, sample_video)
    assert res.status_code == 202
    dash = client.get(f"/api/games/{game.id}/dashboard").json()
    clip = dash["clips"][0]
    assert clip["status"] == "done" and clip["summary"]
    assert abs(clip["duration_sec"] - 4) < 0.5
    assert not any((settings.media_dir / "uploads").iterdir()), "video must be deleted"
    assert dash["report"]["status"] == "ready"
    assert fake_ai.calls == ["clip", "report"]
    evidence = [e for c in dash["report"]["data"]["cards"] for e in c["evidence"]]
    assert evidence and evidence[0]["frame_url"].startswith(f"/media/frames/{game.id}/")
    assert client.get(evidence[0]["frame_url"]).status_code == 200


def test_failed_analysis_keeps_no_video_and_builds_no_report(
    client, session, sample_video, fake_ai
):
    fake_ai.fail_clips = True
    game = make_game(session)
    _upload(client, game.id, sample_video)
    dash = client.get(f"/api/games/{game.id}/dashboard").json()
    assert dash["clips"][0]["status"] == "failed"
    assert dash["clips"][0]["error"] == "fake clip failure"
    assert dash["report"]["data"] is None and "report" not in fake_ai.calls
    assert not any((settings.media_dir / "uploads").iterdir())


def test_rejects_wrong_type_and_too_long(client, session, sample_video, tmp_path, monkeypatch):
    game = make_game(session)
    other = tmp_path / "notes.txt"
    other.write_text("hi")
    assert _upload(client, game.id, other, "notes.txt").status_code == 400

    monkeypatch.setattr(settings, "max_clip_seconds", 2.0)
    _upload(client, game.id, sample_video)
    clip = client.get(f"/api/games/{game.id}/dashboard").json()["clips"][0]
    assert clip["status"] == "failed" and "60 seconds" in clip["error"]


def test_new_clips_add_to_report(client, session, sample_video, fake_ai):
    game = make_game(session)
    copy = sample_video.parent / "second.mp4"
    shutil.copy(sample_video, copy)
    _upload(client, game.id, sample_video)
    _upload(client, game.id, copy, "second.mp4")
    assert fake_ai.calls == ["clip", "report", "clip", "report"]
    assert len(fake_ai.last_report_input.observation_ids) == 6  # both clips' observations
    data = client.get(f"/api/games/{game.id}/dashboard").json()["report"]["data"]
    assert data["clip_count"] == 2


def test_restart_marks_unfinished_clips_failed(session):
    game = make_game(session, level=Level.aau)
    from app.models import Clip

    session.add(Clip(game_id=game.id, filename="x.mp4"))
    session.commit()
    clip_service.mark_interrupted(session)
    assert clip_service.list_clips(session, game.id)[0].status == "failed"
