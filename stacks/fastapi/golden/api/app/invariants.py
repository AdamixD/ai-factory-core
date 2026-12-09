"""The invariant registry (ai-factory-core FR-29, ADR-0016): one entry per vector file of
`tests/vectors/`, wrapping the schema type the API uses for the field, or for a rule across fields
the request schema itself."""

from __future__ import annotations

from pydantic import TypeAdapter

from app.core.decimals import Percent3
from app.core.invariants import Check, pydantic_check
from app.items.schemas import ItemCreate

INVARIANTS: dict[str, Check] = {
    "share": pydantic_check(
        TypeAdapter(Percent3),
        {"decimal_string_pattern": "share-format", "decimal_string_type": "share-type"},
    ),
    # BR-03 spans two fields of the request: the vector's inputs are ItemCreate bodies
    "large-share-note": pydantic_check(TypeAdapter(ItemCreate), {}),
}
