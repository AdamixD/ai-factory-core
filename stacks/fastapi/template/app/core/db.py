"""The database engine and session (ADR-0055): PostgreSQL through SQLAlchemy only.

This is the only module that knows the driver (pg8000, BSD-3-Clause; plan decision 7 of
ai-factory-core spec 195). Switching the driver means changing `DRIVER` and the dependency.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.settings import Settings, get_settings

DRIVER = "postgresql+pg8000"


class Base(DeclarativeBase):
    """Base of every SQLAlchemy model; models live in `app/<domain>/models.py`."""


def database_url(settings: Settings, database: str | None = None) -> URL:
    return URL.create(
        DRIVER,
        username=settings.db_user,
        password=settings.db_password.get_secret_value() or None,
        host=settings.db_host,
        port=settings.db_port,
        database=database or settings.db_name,
    )


@lru_cache
def get_engine() -> Engine:
    return create_engine(database_url(get_settings()), pool_pre_ping=True)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: one session per request, committed by the service."""
    factory = sessionmaker(bind=get_engine(), expire_on_commit=False)
    with factory() as session:
        yield session
