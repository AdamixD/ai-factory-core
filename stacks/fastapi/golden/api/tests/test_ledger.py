"""The ledger client with client credentials from the in-process issuer (core US-27)."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator

import httpx2
import pytest

from app.core import oidc_client, upstream
from app.core.settings import get_settings
from app.integrations.ledger.client import balance
from tests.oidc_issuer import Issuer


@pytest.fixture
def issuer(monkeypatch: pytest.MonkeyPatch) -> Iterator[Issuer]:
    found = Issuer()
    source = found.token_source(found.client("golden", roles=["Ledger.Reader"]))
    monkeypatch.setattr(oidc_client, "token_source", lambda: source)
    monkeypatch.setenv("LEDGER_URL", "https://ledger.example.com")
    get_settings.cache_clear()
    upstream.upstreams.cache_clear()
    yield found
    upstream.upstreams.cache_clear()


def test_the_ledger_gets_a_token_issued_to_it(issuer: Issuer) -> None:
    seen: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        return httpx2.Response(200, json={"account": "A-1", "balance": "12.50"})

    assert balance("A-1", transport=httpx2.MockTransport(handler)).balance == "12.50"
    token = seen[0].headers["authorization"].removeprefix("Bearer ")
    caller = asyncio.run(issuer.validator_for("api://ledger").validate(token))
    assert caller.client == "golden"
    assert caller.roles == {"Ledger.Reader"}
