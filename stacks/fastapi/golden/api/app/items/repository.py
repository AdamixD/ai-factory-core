"""The only queries of the domain: models in, models out."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.items.models import Category, Item


def category_exists(session: Session, category_id: uuid.UUID) -> bool:
    return session.get(Category, category_id) is not None


def name_taken(session: Session, name: str) -> bool:
    return session.scalar(select(Item.id).where(Item.name == name)) is not None


def add(session: Session, item: Item) -> Item:
    session.add(item)
    session.flush()
    return item


def get(session: Session, item_id: uuid.UUID) -> Item | None:
    return session.get(Item, item_id)


def list_all(session: Session) -> list[Item]:
    return list(session.scalars(select(Item).order_by(Item.created_at, Item.id)))
