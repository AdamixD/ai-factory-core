"""The golden slice end to end on PostgreSQL: the service's rules and the router's mapping."""

from __future__ import annotations

import uuid
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.auth import Principal, current_principal
from app.core.db import get_session

pytestmark = pytest.mark.db


@pytest.fixture
def api(app: FastAPI, db_engine: Engine) -> Iterator[TestClient]:
    factory = sessionmaker(bind=db_engine, expire_on_commit=False)

    def session() -> Iterator[Session]:
        with factory() as value:
            yield value

    app.dependency_overrides[get_session] = session
    app.dependency_overrides[current_principal] = lambda: Principal(subject="golden")
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def category(db_engine: Engine) -> uuid.UUID:
    category_id = uuid.uuid4()
    with db_engine.begin() as connection:
        connection.execute(
            text("INSERT INTO category (id, name) VALUES (:id, :name)"),
            {"id": category_id, "name": f"category-{category_id.hex[:8]}"},
        )
    return category_id


def test_an_item_is_created_read_and_listed(api: TestClient, category: uuid.UUID) -> None:
    name = f"item-{uuid.uuid4().hex[:8]}"
    created = api.post("/v1/items", json={"category_id": str(category), "name": name, "share": "12.345"})
    assert created.status_code == 201, created.text
    item = created.json()
    assert item["share"] == "12.345"
    assert item["note"] is None
    assert api.get(f"/v1/items/{item['id']}").json() == item
    assert item in api.get("/v1/items").json()


def test_a_duplicate_name_is_a_409_problem(api: TestClient, category: uuid.UUID) -> None:
    body = {"category_id": str(category), "name": f"item-{uuid.uuid4().hex[:8]}", "share": "1"}
    assert api.post("/v1/items", json=body).status_code == 201
    duplicate = api.post("/v1/items", json=body)
    assert duplicate.status_code == 409
    assert duplicate.json()["code"] == "item-name-taken"


def test_an_unknown_category_is_a_404_problem(api: TestClient) -> None:
    response = api.post("/v1/items", json={"category_id": str(uuid.uuid4()), "name": "x", "share": "1"})
    assert response.status_code == 404
    assert response.json()["code"] == "item-category-not-found"


def test_a_decimal_number_is_refused(api: TestClient, category: uuid.UUID) -> None:
    response = api.post("/v1/items", json={"category_id": str(category), "name": "y", "share": 12.5})
    assert response.status_code == 422
    assert response.json()["errors"][0]["pointer"] == "/share"
