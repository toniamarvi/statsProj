import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import db
from app.ai import get_ai
from app.config import settings
from app.main import app
from tests.fakes import FakeAI


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    """Every test gets an in-memory database and its own media folder."""
    engine = db.make_engine("sqlite://")
    db.init_db(engine)
    monkeypatch.setattr(db, "engine", engine)
    monkeypatch.setattr(settings, "media_dir", tmp_path / "media")
    (tmp_path / "media" / "frames").mkdir(parents=True)
    return engine


@pytest.fixture
def session(isolated):
    with Session(isolated) as s:
        yield s


@pytest.fixture
def fake_ai():
    return FakeAI()


@pytest.fixture
def client(fake_ai):
    app.dependency_overrides[get_ai] = lambda: fake_ai
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def sample_video(tmp_path_factory) -> Path:
    """A 4-second test-pattern MP4 made with ffmpeg."""
    from app.services.video import _ffmpeg

    path = tmp_path_factory.mktemp("video") / "clip.mp4"
    subprocess.run(
        [
            _ffmpeg(),
            "-y",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc=duration=4:size=320x240:rate=10",
            "-pix_fmt",
            "yuv420p",
            str(path),
        ],
        check=True,
    )
    return path
