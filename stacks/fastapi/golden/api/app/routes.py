"""The API's routers (golden slice: items)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.auth import current_principal
from app.items.router import router as items

v1 = APIRouter(prefix="/v1", dependencies=[Depends(current_principal)])
v1.include_router(items)
