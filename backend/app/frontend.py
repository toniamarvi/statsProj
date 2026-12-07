"""Serve the built React app from the backend, so one link (e.g. through a tunnel) runs everything.

Only active when frontend/dist exists (after `npm run build`). In development, Vite serves the app.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.errors import NotFound


def mount_frontend(app: FastAPI, dist: Path) -> bool:
    """Add the app's files and a fallback to index.html for client routes like /games/3."""
    index = dist / "index.html"
    if not index.is_file():
        return False
    root = dist.resolve()
    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str) -> FileResponse:
        if path.startswith(("api/", "media/")):
            raise NotFound("Not found")
        file = (root / path).resolve()
        if path and file.is_file() and file.is_relative_to(root):
            return FileResponse(file)
        return FileResponse(index)

    return True
