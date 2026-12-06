"""Authentication extension point (ADR-0045; the OIDC modes come with US-15 of core).

`current_principal` is the dependency every `/v1` router uses. Until the product's
identity provider is configured it refuses with a 401 problem, so an endpoint is never
open by accident. Inbound Basic authentication and API keys are not allowed (GR-AUTH-003).
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException, status


@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str] = frozenset()


def current_principal() -> Principal:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication is not configured (OIDC arrives with ai-factory-core US-15).",
        headers={"WWW-Authenticate": "Bearer"},
    )
