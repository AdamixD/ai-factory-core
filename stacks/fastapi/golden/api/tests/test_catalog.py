"""The catalog client against a fake upstream: basic authentication, boundary validation."""

from __future__ import annotations

from collections.abc import Iterator

import httpx2
import pytest

from app.core import upstream
from app.core.adapters import SourceRejected
from app.core.settings import get_settings
from app.integrations.catalog.client import product


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("CATALOG_URL", "https://catalog.example.com")
    monkeypatch.setenv("CATALOG_USER", "svc")
    monkeypatch.setenv("CATALOG_PASSWORD", "s3cr3t")
    get_settings.cache_clear()
    upstream.upstreams.cache_clear()
    yield
    upstream.upstreams.cache_clear()


def test_a_product_is_read_with_basic_authentication() -> None:
    seen: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        return httpx2.Response(200, json={"code": "P-1", "name": "Cream"})

    assert product("P-1", transport=httpx2.MockTransport(handler)).name == "Cream"
    assert seen[0].headers["authorization"].startswith("Basic ")
    assert seen[0].url.path == "/products/P-1"


def test_a_payload_of_the_wrong_shape_is_rejected_not_coerced() -> None:
    transport = httpx2.MockTransport(lambda _: httpx2.Response(200, json={"code": 1, "name": "Cream"}))
    with pytest.raises(SourceRejected):
        product("P-1", transport=transport)
