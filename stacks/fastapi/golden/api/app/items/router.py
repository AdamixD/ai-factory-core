"""Operations of contracts/openapi.yaml for items: validation and mapping only."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.auth import Principal, require_role
from app.core.problems import problem_responses
from app.items.schemas import Item, ItemCreate
from app.items.service import ItemService

router = APIRouter(prefix="/items", tags=["items"])
Service = Annotated[ItemService, Depends()]


@router.get("", dependencies=[require_role("Item.Reader")], responses=problem_responses(401, 403))
def list_items(service: Service) -> list[Item]:
    return [Item.model_validate(item) for item in service.list_all()]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[require_role("Item.Author")],
    responses=problem_responses(401, 403, 404, 409, 422),
)
def create_item(body: ItemCreate, service: Service) -> Item:
    return Item.model_validate(service.create(body))


@router.get("/{item_id}", responses=problem_responses(401, 403, 404, 422))
def get_item(
    item_id: uuid.UUID, service: Service, principal: Annotated[Principal, require_role("Item.Reader")]
) -> Item:
    return Item.model_validate(service.get(item_id, principal))
