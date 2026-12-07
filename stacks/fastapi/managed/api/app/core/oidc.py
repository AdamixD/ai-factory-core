"""OIDC resource server: settings, identity-provider profiles, the key set, token validation.

Managed by ai-factory-core (stack package `fastapi`, US-15, ADR-0045): do not edit; a change
comes from core with product sync. The product's own rules are in `app/authz.py`.

A profile describes one identity provider; the service picks it from the environment
(`OIDC_PROFILE`, `OIDC_ISSUER`, `OIDC_AUDIENCE`). This is the only module that names a
provider's claims (GR-AUTH-006). Values marked unconfirmed wait for the compatibility matrix
of a real tenant (core US-27).
"""

from __future__ import annotations

import asyncio
import base64
import ipaddress
import json
import logging
import math
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

import httpx2
from joserfc import jwt
from joserfc.errors import JoseError
from joserfc.jwk import KeySet
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

REFETCH_INTERVAL = 30.0  # seconds between two fetches of the key set
FETCH_TIMEOUT = 5.0


@dataclass(frozen=True)
class Principal:
    """The authenticated caller: a user or, with client credentials, an application."""

    subject: str
    roles: frozenset[str] = frozenset()
    scopes: frozenset[str] = frozenset()
    client: str | None = None
    issuer: str | None = None


@dataclass(frozen=True)
class Profile:
    id: str
    subject: str  # claim of the stable subject
    roles: str  # claim of the application roles `<Object>.<Role>` (never a groups claim)
    scopes: str  # claim of the delegated scopes; scopes never grant a role
    client: str  # claim of the calling client
    algorithms: tuple[str, ...]
    local: bool = False  # development and CI only; refused in production (GR-AUTH-005)
    issuer: re.Pattern[str] | None = None  # production issuers; None: any https, non-loopback
    unconfirmed: tuple[str, ...] = ()


ENTRA_ISSUER = re.compile(r"https://login\.microsoftonline\.com/[0-9a-f-]{36}/v2\.0")

PROFILES: dict[str, Profile] = {
    "entra": Profile(
        "entra",
        "oid",
        "roles",
        "scp",
        "azp",
        ("RS256",),
        issuer=ENTRA_ISSUER,
        unconfirmed=("subject", "roles", "scopes", "client", "algorithms", "issuer"),  # no test tenant yet
    ),
    "ping": Profile(
        "ping",
        "sub",
        "roles",
        "scope",
        "client_id",
        ("RS256", "ES256"),
        unconfirmed=("subject", "roles", "scopes", "client", "algorithms"),
    ),
    "local-entra": Profile("local-entra", "oid", "roles", "scp", "azp", ("RS256",), local=True),
    "local-ping": Profile("local-ping", "sub", "roles", "scope", "client_id", ("RS256",), local=True),
}


class OidcSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="OIDC_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    profile: str = ""
    issuer: str = ""
    audience: str = ""
    leeway: int = Field(default=60, ge=0, le=300)  # seconds of clock skew on exp and nbf
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")


class OidcConfigError(Exception):
    """The OIDC configuration is missing or not allowed; the service must not start."""


class InvalidToken(Exception):  # named after the OAuth 2 error "invalid_token"
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def loopback(host: str) -> bool:
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def check(settings: OidcSettings) -> Profile:
    """The profile of `settings`, or OidcConfigError naming what is wrong (GR-AUTH-005)."""
    profile = PROFILES.get(settings.profile)
    if profile is None:
        raise OidcConfigError(f"OIDC_PROFILE must be one of {', '.join(PROFILES)} (got {settings.profile!r})")
    if not settings.issuer or not settings.audience:
        raise OidcConfigError("OIDC_ISSUER and OIDC_AUDIENCE must be set")
    if settings.environment == "production":
        if profile.local:
            raise OidcConfigError(f"GR-AUTH-005: the local profile {profile.id} is refused in production")
        parts = urlsplit(settings.issuer)
        allowed = (
            profile.issuer.fullmatch(settings.issuer) is not None
            if profile.issuer is not None
            else parts.scheme == "https" and bool(parts.hostname) and not loopback(parts.hostname or "")
        )
        if not allowed:
            raise OidcConfigError(
                f"GR-AUTH-005: {settings.issuer} is not an allowed issuer of profile {profile.id}"
            )
    return profile


class KeySetCache:
    """The issuer's public keys from discovery; refetched when a token names an unknown key."""

    def __init__(
        self,
        issuer: str,
        *,
        transport: httpx2.AsyncBaseTransport | None = None,
        interval: float = REFETCH_INTERVAL,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.issuer = issuer.rstrip("/")
        self.transport = transport
        self.interval = interval
        self.clock = clock
        self.keys: KeySet | None = None
        self.fetched = -math.inf
        self.lock = asyncio.Lock()

    def has(self, kid: str | None) -> bool:
        return self.keys is not None and (kid is None or any(key.kid == kid for key in self.keys.keys))

    async def get(self, kid: str | None) -> KeySet | None:
        if self.has(kid):
            return self.keys
        async with self.lock:
            if self.has(kid) or self.clock() - self.fetched < self.interval:
                return self.keys
            self.fetched = self.clock()
            try:
                self.keys = await self.fetch()
            except (httpx2.HTTPError, ValueError, KeyError, JoseError) as exc:
                logger.warning("oidc_keys_unavailable: %s", type(exc).__name__)
            return self.keys

    async def fetch(self) -> KeySet:
        async with httpx2.AsyncClient(transport=self.transport, timeout=FETCH_TIMEOUT) as client:
            discovery = await client.get(f"{self.issuer}/.well-known/openid-configuration")
            discovery.raise_for_status()
            found = await client.get(discovery.json()["jwks_uri"])
            found.raise_for_status()
            return KeySet.import_key_set(found.json())


def header(token: str) -> dict[str, Any]:
    try:
        segment = token.split(".", 1)[0]
        value = json.loads(base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4)))
    except (ValueError, UnicodeDecodeError) as exc:
        raise InvalidToken("malformed") from exc
    if not isinstance(value, dict):
        raise InvalidToken("malformed")
    return value


def names(value: object, *, split: bool) -> frozenset[str]:
    """A claim of names: a list of strings, or with `split` a space-separated string."""
    if isinstance(value, list):
        return frozenset(item for item in value if isinstance(item, str) and item)
    if split and isinstance(value, str):
        return frozenset(value.split())
    return frozenset()


class Validator:
    def __init__(
        self, profile: Profile, issuer: str, audience: str, keys: KeySetCache, *, leeway: int = 60
    ) -> None:
        self.profile = profile
        self.issuer = issuer
        self.audience = audience
        self.keys = keys
        self.claims = jwt.JWTClaimsRegistry(
            leeway=leeway,
            iss={"essential": True, "value": issuer},
            aud={"essential": True, "value": audience},
            exp={"essential": True},
        )

    async def validate(self, token: str) -> Principal:
        found = header(token)
        if found.get("alg") not in self.profile.algorithms:
            raise InvalidToken("algorithm")
        kid = found.get("kid")
        keys = await self.keys.get(kid if isinstance(kid, str) else None)
        if keys is None:
            raise InvalidToken("keys_unavailable")
        try:
            decoded = jwt.decode(token, keys, algorithms=list(self.profile.algorithms))
            self.claims.validate(decoded.claims)
        except JoseError as exc:
            raise InvalidToken(exc.error) from exc
        except ValueError as exc:
            raise InvalidToken("malformed") from exc
        return self.principal(decoded.claims)

    def principal(self, claims: dict[str, Any]) -> Principal:
        subject = claims.get(self.profile.subject)
        if not isinstance(subject, str) or not subject:
            raise InvalidToken("subject")
        client = claims.get(self.profile.client)
        return Principal(
            subject=subject,
            roles=names(claims.get(self.profile.roles), split=False),
            scopes=names(claims.get(self.profile.scopes), split=True),
            client=client if isinstance(client, str) else None,
            issuer=self.issuer,
        )


def from_settings(settings: OidcSettings, *, transport: httpx2.AsyncBaseTransport | None = None) -> Validator:
    profile = check(settings)
    keys = KeySetCache(settings.issuer, transport=transport)
    return Validator(profile, settings.issuer, settings.audience, keys, leeway=settings.leeway)
