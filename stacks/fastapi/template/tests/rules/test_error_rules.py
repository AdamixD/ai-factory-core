"""GR-ERR-003 and GR-ERR-004: every error response is RFC 9457 Problem Details."""

from __future__ import annotations

from http import HTTPStatus

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.problems import MEDIA_TYPE, DomainError


class Probe(BaseModel):
    quantity: int


def routes(app: FastAPI) -> None:
    @app.get("/probe/missing")
    def missing() -> None:
        raise HTTPException(status_code=404, detail="No such probe.")

    @app.post("/probe/validated")
    def validated(body: Probe) -> Probe:
        return body

    @app.get("/probe/domain")
    def domain() -> None:
        raise DomainError("probe-duplicate", "A probe with this name exists.")

    @app.get("/probe/crash")
    def crash() -> None:
        raise RuntimeError("database password is hunter2")


def problem(response_json: dict[str, object], status: int) -> None:
    assert {"type", "title", "status"} <= response_json.keys()
    assert response_json["status"] == status
    assert response_json["title"] == HTTPStatus(status).phrase


def test_GR_ERR_003_4xx_responses_are_problem_details(app: FastAPI, client: TestClient) -> None:
    routes(app)
    for method, path, body, status in [
        ("GET", "/probe/missing", None, 404),
        ("GET", "/no/such/path", None, 404),
        ("POST", "/probe/validated", {"quantity": "many"}, 422),
        ("GET", "/probe/domain", None, 409),
    ]:
        response = client.request(method, path, json=body)
        assert response.status_code == status, path
        assert response.headers["content-type"] == MEDIA_TYPE, path
        problem(response.json(), status)


def test_GR_ERR_003_422_names_each_invalid_field_with_a_code(app: FastAPI, client: TestClient) -> None:
    routes(app)
    errors = client.post("/probe/validated", json={"quantity": "many"}).json()["errors"]
    assert errors == [{"pointer": "/quantity", "code": "int_parsing", "detail": errors[0]["detail"]}]


def test_GR_ERR_003_an_unparsable_body_is_a_422_problem(app: FastAPI, client: TestClient) -> None:
    routes(app)
    for content in (b"\x00\xff", b"{not json"):
        response = client.post(
            "/probe/validated", content=content, headers={"content-type": "application/json"}
        )
        assert response.status_code == 422, content
        assert response.headers["content-type"] == MEDIA_TYPE
        assert response.json()["errors"][0]["code"] == "json_invalid"


def test_GR_ERR_004_a_5xx_body_has_only_type_title_status_and_trace_id(
    app: FastAPI, client: TestClient
) -> None:
    routes(app)
    response = client.get("/probe/crash")
    assert response.status_code == 500
    assert response.headers["content-type"] == MEDIA_TYPE
    body = response.json()
    assert set(body) == {"type", "title", "status", "trace_id"}
    assert "hunter2" not in response.text
