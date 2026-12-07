"""The backend serves the built app with a fallback for client routes, and never shadows the API."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import NotFound
from app.frontend import mount_frontend


def _app(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<!doctype html><p>app</p>")
    (tmp_path / "assets" / "main.js").write_text("console.log(1)")
    (tmp_path / "logo.svg").write_text("<svg/>")
    app = FastAPI()

    @app.exception_handler(NotFound)
    async def not_found(_, exc):
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.get("/api/ping")
    def ping():
        return {"ok": True}

    assert mount_frontend(app, tmp_path)
    return TestClient(app)


def test_serves_index_assets_and_client_routes(tmp_path):
    client = _app(tmp_path)
    assert "app" in client.get("/").text
    assert "app" in client.get("/games/3/simulate").text
    assert client.get("/assets/main.js").text == "console.log(1)"
    assert client.get("/logo.svg").text == "<svg/>"


def test_api_wins_and_unknown_api_is_404(tmp_path):
    client = _app(tmp_path)
    assert client.get("/api/ping").json() == {"ok": True}
    assert client.get("/api/nope").status_code == 404
    assert client.get("/media/x.jpg").status_code == 404


def test_no_build_means_nothing_mounted(tmp_path):
    assert mount_frontend(FastAPI(), tmp_path) is False


def test_cannot_escape_the_build_folder(tmp_path):
    (tmp_path.parent / "secret.txt").write_text("nope")
    client = _app(tmp_path)
    assert "nope" not in client.get("/../secret.txt").text
    assert "nope" not in client.get("/%2e%2e/secret.txt").text
