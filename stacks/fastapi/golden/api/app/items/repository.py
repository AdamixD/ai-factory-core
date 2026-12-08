"""The only queries of the domain: models in, models out."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.items.models import Category, Item


def category_key(session: Session, category_uid: uuid.UUID) -> int | None:
    """The surrogate key of the category the API names by its public identifier."""
    return session.scalar(select(Category.category_key).where(Category.category_uid == category_uid))


def name_taken(session: Session, item_name: str) -> bool:
    return session.scalar(select(Item.item_key).where(Item.item_name == item_name)) is not None


def add(session: Session, item: Item) -> Item:
    session.add(item)
    session.flush()
    session.refresh(item)  # item_uid and the audit columns come from the database
    return item


def get(session: Session, item_uid: uuid.UUID) -> Item | None:
    return session.scalar(select(Item).where(Item.item_uid == item_uid))


def list_all(session: Session) -> list[Item]:
    """Oldest first: the identity key grows with every insert."""
    return list(session.scalars(select(Item).order_by(Item.item_key)))
