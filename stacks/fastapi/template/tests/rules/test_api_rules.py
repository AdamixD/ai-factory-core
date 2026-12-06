"""GR-API-001 (ADR-0051): a fixed-precision decimal is a string with a pattern in and out."""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated

import pytest
from pydantic import BaseModel, ValidationError

from app.core.decimals import DecimalString

PATTERN = r"^(100(\.0{1,3})?|[0-9]{1,2}(\.[0-9]{1,3})?)$"
Share = Annotated[Decimal, DecimalString(PATTERN)]


class Probe(BaseModel):
    share: Share


@pytest.mark.parametrize("value", ["12.345", "100", "0", "7.5"])
def test_GR_API_001_a_matching_string_is_accepted_and_serialised_as_a_string(value: str) -> None:
    probe = Probe.model_validate({"share": value})
    assert probe.share == Decimal(value)
    assert probe.model_dump(mode="json") == {"share": value}


@pytest.mark.parametrize("value", ["12.3456", "100.5", "-1", "1e2", "abc"])
def test_GR_API_001_a_string_outside_the_pattern_is_refused(value: str) -> None:
    with pytest.raises(ValidationError, match="decimal_string_pattern"):
        Probe.model_validate({"share": value})


@pytest.mark.parametrize("value", [12.345, 12, True])
def test_GR_API_001_a_json_number_is_refused(value: object) -> None:
    with pytest.raises(ValidationError, match="decimal_string_type"):
        Probe.model_validate({"share": value})


def test_GR_API_001_a_decimal_of_the_application_fits_the_pattern() -> None:
    assert Probe(share=Decimal("12.345")).model_dump(mode="json") == {"share": "12.345"}
    with pytest.raises(ValidationError, match="decimal_string_pattern"):
        Probe(share=Decimal("12.3456"))


def test_GR_API_001_the_json_schema_is_the_canons() -> None:
    schema = Probe.model_json_schema()["properties"]["share"]
    schema.pop("title", None)
    assert schema == {"type": "string", "pattern": PATTERN, "format": "decimal"}
