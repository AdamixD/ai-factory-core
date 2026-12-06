"""Pydantic schemas, named like the canon's (ADR-0050); decimals as strings (ADR-0051)."""

from __future__ import annotations

import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.core.decimals import Percent3


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: uuid.UUID
    name: str = Field(min_length=1, max_length=100)
    note: str | None = Field(default=None, min_length=1, max_length=500)
    share: Percent3


class Item(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    category_id: uuid.UUID
    name: str
    note: str | None
    share: Percent3
    created_at: datetime.datetime
