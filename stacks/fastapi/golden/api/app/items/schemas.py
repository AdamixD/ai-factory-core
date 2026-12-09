"""Pydantic schemas, named like the canon's (ADR-0050); decimals as strings (ADR-0051).

API names (core ADR-0068, the contract rules of `af-derive-model`): a field is named after its
column and carries its camelCase name as `alias`; `id` is the item's public identifier `item_uid`,
`categoryId` the category's `category_uid` (named after the foreign key `category_key`); no surrogate
key and no audit column reaches the API. The canon's schemas are the validation schemas
(`separate_input_output_schemas=False`), so a response is built from the row by `from_row`, never
validated from the row's attributes.
"""

from __future__ import annotations

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from app.core.decimals import Percent3
from app.core.jsontypes import Uuid

if TYPE_CHECKING:
    from app.items import models

LARGE_SHARE = Decimal(50)
# BR-03's code: a Pydantic error of this type is a 422 problem with it in `errors[].code`.
LARGE_SHARE_WITHOUT_NOTE = "large-share-without-note"


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", serialize_by_alias=True)

    category_id: Uuid = Field(alias="categoryId")  # request fields refuse lax JSON (core T-29)
    item_name: str = Field(alias="itemName", min_length=1, max_length=100)
    note_desc: str | None = Field(default=None, alias="noteDesc", min_length=1, max_length=500)
    share_pct: Percent3 = Field(alias="sharePct")

    @model_validator(mode="after")
    def note_for_large_share(self) -> Self:
        """BR-03 (the canon's `x-invariants: [large-share-note]`): an item whose share is above 50
        has a note; a rule across fields, refused with 422 before the handler runs."""
        if self.share_pct > LARGE_SHARE and self.note_desc is None:
            raise PydanticCustomError(
                LARGE_SHARE_WITHOUT_NOTE,
                "An item whose share is above 50 has a note.",
                {"code": LARGE_SHARE_WITHOUT_NOTE},
            )
        return self


class Item(BaseModel):
    model_config = ConfigDict(serialize_by_alias=True, validate_by_name=True)

    id: uuid.UUID = Field(alias="id", json_schema_extra={"readOnly": True})
    category_id: uuid.UUID = Field(alias="categoryId")
    item_name: str = Field(alias="itemName")
    note_desc: str | None = Field(alias="noteDesc")
    share_pct: Percent3 = Field(alias="sharePct")

    @classmethod
    def from_row(cls, row: models.Item) -> Item:
        return cls(
            id=row.item_uid,
            category_id=row.category_uid,
            item_name=row.item_name,
            note_desc=row.note_desc,
            share_pct=row.share_pct,
        )
