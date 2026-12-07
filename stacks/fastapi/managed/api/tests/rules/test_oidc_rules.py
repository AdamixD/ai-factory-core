"""GR-AUTH-004, GR-AUTH-005 and GR-AUTH-006 (core US-15, ADR-0045), each with an invalid and a valid case.

Managed by ai-factory-core (stack package `fastapi`): do not edit.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi import APIRouter, Depends, FastAPI

from app.core.auth import current_principal, declared_roles, require_role
from app.core.oidc import OidcConfigError, OidcSettings, check
from tests.rules.lint import API, fixture, ruff_codes

# Claim names of a provider that only app/core/oidc.py may name (GR-AUTH-006).
PROVIDER_CLAIMS = re.compile(r"""["'](oid|scp|tid|azp|appid|idtyp|wids|xms_[a-z_]+)["']""")
PROFILE_MODULE = Path("app/core/oidc.py")


def provider_claims(path: Path) -> list[str]:
    return [match.group(1) for match in PROVIDER_CLAIMS.finditer(path.read_text(encoding="utf-8"))]


def unguarded(app: FastAPI) -> list[str]:
    """`/v1` operations that declare no role (GR-AUTH-004)."""
    return sorted(operation for operation, roles in declared_roles(app).items() if not roles)


def test_GR_AUTH_004_every_v1_operation_declares_a_role(app: FastAPI) -> None:
    assert unguarded(app) == [], 'declare the role with require_role("<Object>.<Role>") (GR-AUTH-004)'


def test_GR_AUTH_004_an_operation_without_a_role_is_found() -> None:
    app = FastAPI()
    router = APIRouter(prefix="/v1", dependencies=[Depends(current_principal)])

    @router.get("/open")
    def open_operation() -> None: ...

    @router.get("/guarded", dependencies=[require_role("Probe.Reader")])
    def guarded_operation() -> None: ...

    app.include_router(router)
    assert unguarded(app) == ["GET /v1/open"]


@pytest.mark.parametrize("profile", ["local-entra", "local-ping"])
def test_GR_AUTH_005_a_local_profile_is_refused_in_production(profile: str) -> None:
    settings = OidcSettings(
        profile=profile, issuer="http://localhost:8080/x", audience="api://x", ENVIRONMENT="production"
    )
    with pytest.raises(OidcConfigError, match="GR-AUTH-005"):
        check(settings)
    assert check(settings.model_copy(update={"environment": "development"})).local


@pytest.mark.parametrize(
    ("profile", "issuer", "allowed"),
    [
        ("entra", "https://login.microsoftonline.com/0b8a4e2c-61e1-4d3a-9f53-2c5e3b6a7d10/v2.0", True),
        ("entra", "https://login.microsoftonline.com/common/v2.0", False),
        ("entra", "https://evil.test/0b8a4e2c-61e1-4d3a-9f53-2c5e3b6a7d10/v2.0", False),
        ("ping", "https://sso.example.com", True),
        ("ping", "http://sso.example.com", False),
        ("ping", "https://localhost:9031", False),
        ("ping", "https://127.0.0.1", False),
    ],
)
def test_GR_AUTH_005_production_accepts_only_allowed_issuers(
    profile: str, issuer: str, allowed: bool
) -> None:
    settings = OidcSettings(profile=profile, issuer=issuer, audience="api://x", ENVIRONMENT="production")
    if allowed:
        assert check(settings).id == profile
    else:
        with pytest.raises(OidcConfigError, match="GR-AUTH-005"):
            check(settings)


def test_GR_AUTH_005_a_missing_configuration_is_refused() -> None:
    for settings in (
        OidcSettings(profile="", issuer="https://x", audience="a"),
        OidcSettings(profile="entra", issuer="", audience="a"),
        OidcSettings(profile="entra", issuer="https://x", audience=""),
    ):
        with pytest.raises(OidcConfigError):
            check(settings)


def test_GR_AUTH_006_provider_sdks_are_banned() -> None:
    assert "TID251" in ruff_codes(fixture("GR-AUTH-006", "invalid"))
    assert "TID251" not in ruff_codes(fixture("GR-AUTH-006", "valid"))


def test_GR_AUTH_006_provider_claims_only_in_the_profile_module() -> None:
    assert provider_claims(fixture("GR-AUTH-006", "invalid")) == ["oid"]
    assert provider_claims(fixture("GR-AUTH-006", "valid")) == []
    found = {
        str(path.relative_to(API)): names
        for path in sorted((API / "app").rglob("*.py"))
        if path.relative_to(API) != PROFILE_MODULE and (names := provider_claims(path))
    }
    assert found == {}, f"GR-AUTH-006: provider claims outside {PROFILE_MODULE}: {found}"
