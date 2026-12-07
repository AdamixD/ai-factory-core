"""In-process OIDC issuer for tests: keys, discovery and JWKS without a network or Docker.

Managed by ai-factory-core (stack package `fastapi`, US-15): do not edit.

    issuer = Issuer()
    app.dependency_overrides[get_validator] = issuer.validator
    client.get("/v1/items", headers=issuer.bearer(roles=["Item.Reader"]))
"""

from __future__ import annotations

import base64
import json
import time
from typing import Any

import httpx2
from joserfc import jwt
from joserfc.jwk import Key, KeySet, RSAKey

from app.core.oidc import PROFILES, KeySetCache, Validator

ISSUER = "https://issuer.test/local-entra"
AUDIENCE = "api://test-api"


def segment(value: dict[str, Any]) -> str:
    return base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b"=").decode()


class Issuer:
    def __init__(self, issuer: str = ISSUER, audience: str = AUDIENCE, profile: str = "local-entra") -> None:
        self.issuer = issuer
        self.audience = audience
        self.profile = PROFILES[profile]
        self.key = RSAKey.generate_key(2048, parameters={"kid": "key-1"})
        self.published: list[Key] = [self.key]
        self.fetches = 0
        self.online = True

    def rotate(self) -> None:
        """A new signing key, published next to the old one (as providers do)."""
        self.key = RSAKey.generate_key(2048, parameters={"kid": f"key-{len(self.published) + 1}"})
        self.published.append(self.key)

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        if not self.online:
            return httpx2.Response(503)
        if request.url.path.endswith("/.well-known/openid-configuration"):
            return httpx2.Response(200, json={"issuer": self.issuer, "jwks_uri": f"{self.issuer}/jwks"})
        if request.url.path.endswith("/jwks"):
            self.fetches += 1
            return httpx2.Response(200, json=KeySet(self.published).as_dict(private=False))
        return httpx2.Response(404)

    def validator(self) -> Validator:
        keys = KeySetCache(self.issuer, transport=httpx2.MockTransport(self.handle), interval=0.0)
        return Validator(self.profile, self.issuer, self.audience, keys)

    def claims(self, **overrides: object) -> dict[str, Any]:
        """Valid claims of the profile; an override of None removes the claim (roles: `roles=[...]`)."""
        now = int(time.time())
        p = self.profile
        found: dict[str, Any] = {
            "iss": self.issuer,
            "aud": self.audience,
            "iat": now,
            "nbf": now,
            "exp": now + 300,
            p.subject: "subject-1",
            p.client: "client-1",
            p.roles: [],
        }
        found.update(overrides)
        return {name: value for name, value in found.items() if value is not None}

    def token(self, **claims: object) -> str:
        return jwt.encode({"alg": "RS256", "kid": self.key.kid}, self.claims(**claims), self.key)

    def unsigned(self, **claims: object) -> str:
        return f"{segment({'alg': 'none'})}.{segment(self.claims(**claims))}."

    def bearer(self, **claims: object) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token(**claims)}"}
