"""Alembic environment: the database of `Settings` and the metadata of every model."""

from __future__ import annotations

import importlib
import importlib.util
import pkgutil

from alembic import context
from sqlalchemy import create_engine

import app
from app.core.db import Base, database_url
from app.core.settings import get_settings


def import_models() -> None:
    """Import every `app.<domain>.models`, so `Base.metadata` knows all tables."""
    for module in pkgutil.iter_modules(app.__path__):
        if module.ispkg and importlib.util.find_spec(f"app.{module.name}.models") is not None:
            importlib.import_module(f"app.{module.name}.models")


import_models()
config = context.config
# Every migration runs with timeouts, so a lock it waits for never blocks the application for
# long (Squawk's require-lock-timeout and require-statement-timeout); raise them in a
# migration that needs more, for example a backfill.
TIMEOUTS = ("SET lock_timeout = '5s'", "SET statement_timeout = '60s'")
url = config.attributes.get("url") or database_url(get_settings())


def run_offline() -> None:
    context.configure(url=url, target_metadata=Base.metadata, literal_binds=True, compare_type=True)
    with context.begin_transaction():
        for statement in TIMEOUTS:
            context.execute(statement)
        context.run_migrations()


def run_online() -> None:
    engine = create_engine(url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
        with context.begin_transaction():
            for statement in TIMEOUTS:
                context.execute(statement)
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
