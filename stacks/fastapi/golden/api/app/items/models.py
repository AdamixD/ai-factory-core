"""SQLAlchemy models: the tables of docs/data-model.md, equal to docs/generated/schema.sql."""

from __future__ import annotations

import datetime
import uuid
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Category(Base):
    __tablename__ = "category"
    __table_args__ = (
        UniqueConstraint("name", name="uk_category_name"),
        CheckConstraint("char_length(name) BETWEEN 1 AND 100", name="ck_category_name"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        UniqueConstraint("name", name="uk_item_name"),
        CheckConstraint("char_length(name) BETWEEN 1 AND 100", name="ck_item_name"),
        CheckConstraint("char_length(note) BETWEEN 1 AND 500", name="ck_item_note"),
        CheckConstraint("share BETWEEN 0 AND 100", name="ck_item_share"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    category_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("category.id", ondelete="RESTRICT", name="fk_item_category")
    )
    name: Mapped[str] = mapped_column(Text)
    note: Mapped[str | None] = mapped_column(Text)
    share: Mapped[Decimal] = mapped_column(Numeric(6, 3))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
