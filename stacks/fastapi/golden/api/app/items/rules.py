"""Rules of an item that span fields (golden BR-03): the schema that validates the request and the
invariant registry share them, so the rule lives in one place. A broken rule is a Pydantic error
whose type is the vector's `errorCode`: the 422 problem carries it in `errors[].code`."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from app.core.decimals import Percent3

LARGE_SHARE = Decimal(50)
LARGE_SHARE_WITHOUT_NOTE = "large-share-without-note"


def require_note_for_large_share(share_pct: Decimal, note_desc: str | None) -> None:
    """BR-03: an item whose share is above 50 has a note."""
    if share_pct > LARGE_SHARE and note_desc is None:
        raise PydanticCustomError(
            LARGE_SHARE_WITHOUT_NOTE,
            "An item whose share is above 50 has a note.",
            {"code": LARGE_SHARE_WITHOUT_NOTE},
        )


class LargeShareNote(BaseModel):
    """The fields BR-03 reads, as the vector `tests/vectors/large-share-note.json` sends them."""

    model_config = ConfigDict(extra="forbid")

    share_pct: Percent3 = Field(alias="sharePct")
    note_desc: str | None = Field(default=None, alias="noteDesc")

    @model_validator(mode="after")
    def note_for_large_share(self) -> Self:
        require_note_for_large_share(self.share_pct, self.note_desc)
        return self
