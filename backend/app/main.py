import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import db
from app.ai import AIError
from app.config import settings
from app.errors import BadRequest, Conflict, NotFound
from app.frontend import mount_frontend
from app.routers import chat, games, meta, profile
from app.services import clips as clip_service

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    with db.new_session() as session:
        clip_service.mark_interrupted(session)
    yield


app = FastAPI(title="statsProj", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
for router in (profile.router, games.router, chat.router, meta.router, meta.media):
    app.include_router(router)


def _error(status: int):
    async def handler(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status, content={"detail": str(exc)})

    return handler


app.add_exception_handler(NotFound, _error(404))
app.add_exception_handler(BadRequest, _error(400))
app.add_exception_handler(Conflict, _error(409))
app.add_exception_handler(AIError, _error(502))


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Last, so the catch-all for client routes never shadows the API.
mount_frontend(app, settings.frontend_dist)
