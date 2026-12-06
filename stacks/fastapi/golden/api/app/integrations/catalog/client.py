"""The supplier's catalogue: products by code, validated at the boundary (ADR-0039, ADR-0049)."""

from __future__ import annotations

import httpx2

from app.core import upstream
from app.core.adapters import SourceRecord, parse_source


class CatalogProduct(SourceRecord):
    code: str
    name: str


def product(code: str, *, transport: httpx2.BaseTransport | None = None) -> CatalogProduct:
    with upstream.client("catalog", transport=transport) as client:
        response = client.get(f"/products/{code}")
        response.raise_for_status()
        return parse_source("catalog", CatalogProduct, response.json())
