"""The golden slice end to end on PostgreSQL: the service's rules and the router's mapping."""

from __future__ import annotations

import uuid
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.audit import system_session
from app.core.auth import get_validator
from app.core.db import get_session
from app.items.models import Category
from tests.oidc_issuer import Issuer

pytestmark = pytest.mark.db


@pytest.fixture
def issuer() -> Issuer:
    return Issuer()


@pytest.fixture
def api(app: FastAPI, db_engine: Engine, issuer: Issuer) -> Iterator[TestClient]:
    factory = sessionmaker(bind=db_engine, expire_on_commit=False)

    def session() -> Iterator[Session]:
        with factory() as value:
            yield value

    app.dependency_overrides[get_session] = session
    validator = issuer.validator()
    app.dependency_overrides[get_validator] = lambda: validator
    with TestClient(app, raise_server_exceptions=False) as client:
        client.headers.update(issuer.bearer(roles=["Item.Author", "Item.Reader"]))
        yield client


@pytest.fixture
def category(db_engine: Engine) -> uuid.UUID:
    """A category written by the system user (a job: core US-32), named by its public identifier."""
    with Session(db_engine) as session:
        system_session(session)
        row = Category(category_name=f"category-{uuid.uuid4().hex[:8]}")
        session.add(row)
        session.commit()
        return row.category_uid


def item_body(category: uuid.UUID, name: str, **more: str) -> dict[str, str]:
    return {"categoryId": str(category), "itemName": name, "sharePct": "1", **more}


def test_an_item_is_created_read_and_listed(api: TestClient, category: uuid.UUID) -> None:
    name = f"item-{uuid.uuid4().hex[:8]}"
    created = api.post(
        "/v1/items", json={"categoryId": str(category), "itemName": name, "sharePct": "12.345"}
    )
    assert created.status_code == 201, created.text
    item = created.json()
    assert set(item) == {"id", "categoryId", "itemName", "noteDesc", "sharePct"}
    assert item["sharePct"] == "12.345"
    assert item["noteDesc"] is None
    assert item["categoryId"] == str(category)
    assert api.get(f"/v1/items/{item['id']}").json() == item
    assert item in api.get("/v1/items").json()


def test_the_caller_is_the_creator_and_last_updater(
    api: TestClient, issuer: Issuer, category: uuid.UUID, db_engine: Engine
) -> None:
    subject = f"subject-{uuid.uuid4().hex[:8]}"
    author = issuer.bearer(roles=["Item.Author"], **{issuer.profile.subject: subject})
    created = api.post("/v1/items", json=item_body(category, f"a-{uuid.uuid4().hex[:8]}"), headers=author)
    assert created.status_code == 201, created.text
    with db_engine.connect() as connection:
        user, by_system = connection.execute(
            text(
                "SELECT app_user_key, audit_create_by_app_user_key = 1 FROM app_user WHERE subject_id = :subject"
            ),
            {"subject": subject},
        ).one()
        creator, updater = connection.execute(
            text(
                "SELECT audit_create_by_app_user_key, audit_update_by_app_user_key FROM item WHERE item_uid = :uid"
            ),
            {"uid": uuid.UUID(created.json()["id"])},
        ).one()
    assert by_system
    assert (creator, updater) == (user, user)


def test_a_duplicate_name_is_a_409_problem(api: TestClient, category: uuid.UUID) -> None:
    body = item_body(category, f"item-{uuid.uuid4().hex[:8]}")
    assert api.post("/v1/items", json=body).status_code == 201
    duplicate = api.post("/v1/items", json=body)
    assert duplicate.status_code == 409
    assert duplicate.json()["code"] == "item-name-taken"


def test_an_unknown_category_is_a_404_problem(api: TestClient) -> None:
    response = api.post("/v1/items", json=item_body(uuid.uuid4(), "x"))
    assert response.status_code == 404
    assert response.json()["code"] == "item-category-not-found"


def test_a_decimal_number_is_refused(api: TestClient, category: uuid.UUID) -> None:
    response = api.post("/v1/items", json={"categoryId": str(category), "itemName": "y", "sharePct": 12.5})
    assert response.status_code == 422
    assert response.json()["errors"][0]["pointer"] == "/sharePct"


def test_the_system_subject_is_refused(api: TestClient, issuer: Issuer, category: uuid.UUID) -> None:
    system = issuer.bearer(roles=["Item.Author"], **{issuer.profile.subject: "system"})
    assert api.post("/v1/items", json=item_body(category, "z"), headers=system).status_code == 403


def test_without_a_token_401_and_without_the_role_403(
    api: TestClient, issuer: Issuer, category: uuid.UUID
) -> None:
    assert api.get("/v1/items", headers={"Authorization": ""}).status_code == 401
    reader = issuer.bearer(roles=["Item.Reader"])
    body = item_body(category, f"item-{uuid.uuid4().hex[:8]}")
    assert api.post("/v1/items", json=body, headers=reader).status_code == 403
    assert api.get("/v1/items", headers=issuer.bearer(roles=["Item.Author"])).status_code == 403


def test_a_draft_is_read_only_by_an_author(api: TestClient, issuer: Issuer, category: uuid.UUID) -> None:
    reader = issuer.bearer(roles=["Item.Reader"])
    draft = api.post("/v1/items", json=item_body(category, f"d-{uuid.uuid4().hex[:8]}"))
    noted = api.post("/v1/items", json=item_body(category, f"n-{uuid.uuid4().hex[:8]}", noteDesc="ok"))
    assert api.get(f"/v1/items/{draft.json()['id']}").status_code == 200
    refused = api.get(f"/v1/items/{draft.json()['id']}", headers=reader)
    assert refused.status_code == 403
    assert refused.json()["code"] == "forbidden"
    assert api.get(f"/v1/items/{noted.json()['id']}", headers=reader).status_code == 200
