"""Per-object authorisation of the golden slice (ADR-0045): one rule, deny by default.

An item without a note is a draft: only an author (`Item.Author`) may read it; any other item
needs `Item.Reader`, which the operation already requires.
"""

from __future__ import annotations

from http import HTTPStatus

from app.core.auth import Principal
from app.core.problems import DomainError
from app.items.models import Item


class Forbidden(DomainError):
    def __init__(self, action: str) -> None:
        super().__init__(
            "forbidden", f"The action {action} is not allowed on this object.", HTTPStatus.FORBIDDEN
        )


def authorize(principal: Principal, action: str, resource: object) -> bool:
    """True when `principal` may do `action` on `resource`; deny by default."""
    if action == "read" and isinstance(resource, Item):
        return resource.note_desc is not None or "Item.Author" in principal.roles
    return False


def ensure(principal: Principal, action: str, resource: object) -> None:
    if not authorize(principal, action, resource):
        raise Forbidden(action)
