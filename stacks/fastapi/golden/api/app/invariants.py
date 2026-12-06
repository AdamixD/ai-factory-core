"""The invariant registry (ai-factory-core FR-29, ADR-0016): one entry per vector file of
`tests/vectors/`, wrapping the schema type the API uses for the field."""

from __future__ import annotations

from pydantic import TypeAdapter

from app.core.decimals import Percent3
from app.core.invariants import Check, pydantic_check

INVARIANTS: dict[str, Check] = {
    "share": pydantic_check(
        TypeAdapter(Percent3),
        {"decimal_string_pattern": "share-format", "decimal_string_type": "share-type"},
    ),
}
