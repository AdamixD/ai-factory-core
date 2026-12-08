"""Gate 3 (ADR-0050): Schemathesis loads the canon file and calls the application in process."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Annotated

import pytest
from fastapi import FastAPI, Header, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.auth import Principal, current_principal, declared_roles
from app.core.db import database_url, get_session
from app.core.settings import get_settings

TOKEN = "contract-test"


def bearer_principal(roles: frozenset[str]) -> Callable[..., Principal]:
    """Stands in for token validation (tested in tests/test_oidc.py): only the test token is a
    principal, holding every role the API declares, so gate 3 reaches each operation; anything
    else is a 401."""

    def principal(authorization: Annotated[str | None, Header()] = None) -> Principal:
        if authorization != f"Bearer {TOKEN}":
            raise HTTPException(
                status_code=401, detail="A bearer token is required.", headers={"WWW-Authenticate": "Bearer"}
            )
        return Principal(subject="contract-test", roles=roles)

    return principal


@pytest.fixture(scope="session")
def contract_app(database: str) -> Iterator[FastAPI]:
    from app.main import create_app

    engine = create_engine(database_url(get_settings(), database))
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def session() -> Iterator[Session]:
        with factory() as value:
            yield value

    application = create_app()
    application.dependency_overrides[get_session] = session
    roles = frozenset(role for found in declared_roles(application).values() for role in found)
    application.dependency_overrides[current_principal] = bearer_principal(roles)
    yield application
    engine.dispose()
