"""Rules and the transaction of the domain; refusals are `DomainError` codes.

`ItemService` is a FastAPI dependency (`Annotated[ItemService, Depends()]`), so the router
never touches the database session (import layers, plan decision 4 of core spec 195). It takes the
audited session (`app.core.audit`, core US-32): the caller becomes the creator and last updater of
every row it writes.
"""

from __future__ import annotations

import uuid
from http import HTTPStatus

from app.authz import ensure
from app.core.audit import AuditedSession
from app.core.auth import Principal
from app.core.problems import DomainError
from app.items import repository
from app.items.models import Item
from app.items.schemas import ItemCreate


class ItemService:
    def __init__(self, session: AuditedSession) -> None:
        self.session = session

    def create(self, data: ItemCreate) -> Item:
        category_key = repository.category_key(self.session, data.category_id)
        if category_key is None:
            raise DomainError("item-category-not-found", "The category does not exist.", HTTPStatus.NOT_FOUND)
        if repository.name_taken(self.session, data.item_name):
            raise DomainError("item-name-taken", "An item with this name exists.")
        item = Item(
            category_key=category_key,
            item_name=data.item_name,
            note_desc=data.note_desc,
            share_pct=data.share_pct,
        )
        repository.add(self.session, item)
        self.session.commit()
        return item

    def get(self, item_uid: uuid.UUID, principal: Principal) -> Item:
        item = repository.get(self.session, item_uid)
        if item is None:
            raise DomainError("item-not-found", "The item does not exist.", HTTPStatus.NOT_FOUND)
        ensure(principal, "read", item)
        return item

    def list_all(self) -> list[Item]:
        return repository.list_all(self.session)
