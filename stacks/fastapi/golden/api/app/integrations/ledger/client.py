"""The ledger: an account's balance, with a token issued to the ledger (ADR-0049, GR-AUTH-007)."""

from __future__ import annotations

import httpx2

from app.core import upstream
from app.core.adapters import SourceRecord, parse_source


class LedgerBalance(SourceRecord):
    account: str
    balance: str  # a decimal as a string, as the ledger sends it


def balance(account: str, *, transport: httpx2.BaseTransport | None = None) -> LedgerBalance:
    with upstream.client("ledger", transport=transport) as client:
        response = client.get(f"/accounts/{account}/balance")
        response.raise_for_status()
        return parse_source("ledger", LedgerBalance, response.json())
