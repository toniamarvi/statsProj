from collections.abc import Iterator

from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.config import settings


def make_engine(url: str):
    if url.startswith("sqlite"):
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if url in ("sqlite://", "sqlite:///:memory:"):
            kwargs["poolclass"] = StaticPool
        return create_engine(url, **kwargs)
    return create_engine(url)


engine = make_engine(settings.database_url)


def init_db(target=None) -> None:
    from app import models  # noqa: F401  (registers tables)

    SQLModel.metadata.create_all(target or engine)


def new_session() -> Session:
    """A fresh session for background jobs. Reads the module-level engine at call time."""
    return Session(engine)


def get_session() -> Iterator[Session]:
    with new_session() as session:
        yield session
