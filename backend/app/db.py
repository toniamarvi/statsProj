from collections.abc import Iterator

from sqlalchemy import inspect, text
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

    bind = target or engine
    SQLModel.metadata.create_all(bind)
    _add_missing_columns(bind)


def _add_missing_columns(bind) -> None:
    """Add new nullable columns to tables made by an older version (create_all skips them)."""
    existing = inspect(bind)
    with bind.begin() as conn:
        for table in SQLModel.metadata.sorted_tables:
            if not existing.has_table(table.name):
                continue
            have = {c["name"] for c in existing.get_columns(table.name)}
            for column in table.columns:
                if column.name in have or not column.nullable:
                    continue
                kind = column.type.compile(dialect=bind.dialect)
                conn.execute(text(f'ALTER TABLE "{table.name}" ADD COLUMN "{column.name}" {kind}'))


def new_session() -> Session:
    """A fresh session for background jobs. Reads the module-level engine at call time."""
    return Session(engine)


def get_session() -> Iterator[Session]:
    with new_session() as session:
        yield session
