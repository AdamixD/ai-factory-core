"""Pydantic schemas, named like the canon's (ADR-0050); decimals as strings (ADR-0051)."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.core.decimals import DecimalString

Share = Annotated[Decimal, DecimalString(r"^(100(\.0{1,3})?|[0-9]{1,2}(\.[0-9]{1,3})?)$")]


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: uuid.UUID
    name: str = Field(min_length=1, max_length=100)
    note: str | None = Field(default=None, min_length=1, max_length=500)
    share: Share


class Item(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    category_id: uuid.UUID
    name: str
    notes: str | None
    share: Share
    created_at: datetime.datetime
