"""The invariant registry (ai-factory-core FR-29, ADR-0016): one entry per vector file of
`tests/vectors/`, wrapping the schema type the API uses for the field."""

from __future__ import annotations

from pydantic import TypeAdapter

from app.core.decimals import Percent3
from app.core.invariants import Check, pydantic_check
from app.items.rules import LargeShareNote

INVARIANTS: dict[str, Check] = {
    "share": pydantic_check(
        TypeAdapter(Percent3),
        {"decimal_string_pattern": "share-format", "decimal_string_type": "share-type"},
    ),
    # BR-03 spans two fields: the model the request schema shares the rule with (app/items/rules.py)
    "large-share-note": pydantic_check(TypeAdapter(LargeShareNote), {}),
}
