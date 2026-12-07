"""One authorised call with a token of the local issuer (compose service `idp`, core US-15).

Managed by ai-factory-core (stack package `fastapi`): do not edit. Runs when `OIDC_SMOKE=1`
(the stack's smoke and CI start the issuer first); otherwise it is skipped.
"""

from __future__ import annotations

import pytest
from fastapi import APIRouter, Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.auth import current_principal, get_validator, require_role
from app.core.oidc import OidcSettings
from scripts.dev_token import token


class Smoke(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="OIDC_")

    smoke: bool = False


pytestmark = pytest.mark.skipif(not Smoke().smoke, reason="OIDC_SMOKE=1 runs it against the local issuer")


def test_a_local_issuer_token_passes_and_the_role_is_checked() -> None:
    settings = OidcSettings()
    get_validator.cache_clear()
    app = FastAPI()
    router = APIRouter(prefix="/v1", dependencies=[Depends(current_principal)])

    @router.get("/smoke", dependencies=[require_role("Example.Reader")])
    def smoke() -> dict[str, str]:
        return {"status": "ok"}

    @router.get("/author", dependencies=[require_role("Example.Author")])
    def author() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(router)
    with TestClient(app) as client:
        bearer = {"Authorization": f"Bearer {token(settings.issuer, 'viewer', settings.audience, wait=90.0)}"}
        assert client.get("/v1/smoke", headers=bearer).status_code == 200
        assert client.get("/v1/author", headers=bearer).status_code == 403
