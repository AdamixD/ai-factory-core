"""Rules and the transaction of the domain; refusals are `DomainError` codes.

`ItemService` is a FastAPI dependency (`Annotated[ItemService, Depends()]`), so the router
never touches the database session (import layers, plan decision 4 of core spec 195).
"""

from __future__ import annotations

import datetime
import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.authz import ensure
from app.core.auth import Principal
from app.core.db import get_session
from app.core.problems import DomainError
from app.items import repository
from app.items.models import Item
from app.items.schemas import ItemCreate


class ItemService:
    def __init__(self, session: Annotated[Session, Depends(get_session)]) -> None:
        self.session = session

    def create(self, data: ItemCreate) -> Item:
        if not repository.category_exists(self.session, data.category_id):
            raise DomainError("item-category-not-found", "The category does not exist.", HTTPStatus.NOT_FOUND)
        if repository.name_taken(self.session, data.name):
            raise DomainError("item-name-taken", "An item with this name exists.")
        item = Item(
            id=uuid.uuid4(),
            category_id=data.category_id,
            name=data.name,
            note=data.note,
            share=data.share,
            created_at=datetime.datetime.now(datetime.UTC),
        )
        repository.add(self.session, item)
        self.session.commit()
        return item

    def get(self, item_id: uuid.UUID, principal: Principal) -> Item:
        item = repository.get(self.session, item_id)
        if item is None:
            raise DomainError("item-not-found", "The item does not exist.", HTTPStatus.NOT_FOUND)
        ensure(principal, "read", item)
        return item

    def list_all(self) -> list[Item]:
        return repository.list_all(self.session)
