#!/usr/bin/env python3
"""A Keycloak realm for the OIDC interoperability job of core CI (core US-27, spec 304 research R3).

Core only: products never get Keycloak. Run it with the Python of a product made by `factory init
--stack fastapi` (it needs `joserfc` and `httpx2` from that product's environment):

    uv run python <core>/stacks/fastapi/interop/keycloak.py realm <dir>
        writes <dir>/realm/af.json (to import) and <dir>/matrix.env (the matrix test's variables)
        with a fresh client key and a random user password: nothing secret is committed;
    uv run python <core>/stacks/fastapi/interop/keycloak.py user-token <dir> [--wait SECONDS]
        waits for the realm and prints a user's access token for the API (password grant).

The realm `af` mirrors the profile `local-ping`: `sub`, roles in a top-level `roles` claim, `scope`,
`client_id`. Clients: `svc` (the API and its service client: `private_key_jwt` with the public key,
standard token exchange, the audience `ledger` available), `cli` (public, password grant, tokens
for `svc`) and `ledger` (the called service). Exit code 0 = done, 1 = failed, 64 = usage.
"""

from __future__ import annotations

import json
import secrets
import sys
import time
from pathlib import Path

import httpx2
from joserfc.jwk import RSAKey

BASE = "http://localhost:8180"
REALM = "af"
ISSUER = f"{BASE}/realms/{REALM}"
USER = "matrix-user"
ROLE = "Report.Reader"


def roles_mapper() -> dict[str, object]:
    return {
        "name": "roles",
        "protocol": "openid-connect",
        "protocolMapper": "oidc-usermodel-realm-role-mapper",
        "config": {
            "claim.name": "roles",
            "multivalued": "true",
            "jsonType.label": "String",
            "access.token.claim": "true",
            "introspection.token.claim": "true",
        },
    }


def audience_mapper(audience: str) -> dict[str, object]:
    return {
        "name": f"audience-{audience}",
        "protocol": "openid-connect",
        "protocolMapper": "oidc-audience-mapper",
        "config": {
            "included.client.audience": audience,
            "access.token.claim": "true",
            "introspection.token.claim": "true",
        },
    }


def realm(public_jwks: dict[str, object], password: str) -> dict[str, object]:
    return {
        "realm": REALM,
        "enabled": True,
        "roles": {"realm": [{"name": ROLE}]},
        "users": [
            {
                "username": USER,
                "enabled": True,
                "email": "matrix-user@example.invalid",
                "emailVerified": True,
                "firstName": "Matrix",
                "lastName": "User",
                "credentials": [{"type": "password", "value": password, "temporary": False}],
                "realmRoles": [ROLE],
            }
        ],
        "clients": [
            {
                "clientId": "svc",
                "enabled": True,
                "publicClient": False,
                "standardFlowEnabled": False,
                "directAccessGrantsEnabled": False,
                "serviceAccountsEnabled": True,
                "clientAuthenticatorType": "client-jwt",
                "attributes": {
                    "use.jwks.string": "true",
                    "jwks.string": json.dumps(public_jwks),
                    "token.endpoint.auth.signing.alg": "RS256",
                    "standard.token.exchange.enabled": "true",
                },
                "protocolMappers": [roles_mapper(), audience_mapper("ledger")],
            },
            {
                "clientId": "cli",
                "enabled": True,
                "publicClient": True,
                "standardFlowEnabled": False,
                "directAccessGrantsEnabled": True,
                "protocolMappers": [roles_mapper(), audience_mapper("svc")],
            },
            {
                "clientId": "ledger",
                "enabled": True,
                "publicClient": False,
                "standardFlowEnabled": False,
                "directAccessGrantsEnabled": False,
                "serviceAccountsEnabled": False,
            },
        ],
    }


def write_realm(directory: Path) -> None:
    kid = f"svc-{secrets.token_hex(4)}"
    key = RSAKey.generate_key(2048, parameters={"kid": kid, "use": "sig", "alg": "RS256"})
    password = secrets.token_urlsafe(24)
    (directory / "realm").mkdir(parents=True, exist_ok=True)
    public = {"keys": [key.as_dict(private=False)]}
    (directory / "realm" / "af.json").write_text(json.dumps(realm(public, password)), encoding="utf-8")
    private = json.dumps(key.as_dict(private=True), separators=(",", ":"))
    lines = {
        "OIDC_PROFILE": "local-ping",
        "OIDC_ISSUER": ISSUER,
        "OIDC_AUDIENCE": "svc",
        "OIDC_CLIENT_ID": "svc",
        "OIDC_CLIENT_KEY": private,
        "OIDC_CLIENT_KEY_ID": kid,
        "OIDC_MATRIX_UPSTREAM_AUDIENCE": "ledger",
        "MATRIX_PASSWORD": password,
    }
    env = directory / "matrix.env"
    env.write_text("".join(f"{name}='{value}'\n" for name, value in lines.items()), encoding="utf-8")
    env.chmod(0o600)
    print(f"keycloak: realm {REALM} and the matrix variables written to {directory}")


def user_token(directory: Path, wait: float) -> str:
    values = dict(
        line.split("=", 1) for line in (directory / "matrix.env").read_text(encoding="utf-8").splitlines()
    )
    password = values["MATRIX_PASSWORD"].strip("'")
    deadline = time.monotonic() + wait
    with httpx2.Client(timeout=10.0) as client:
        while True:
            try:
                discovery = client.get(f"{ISSUER}/.well-known/openid-configuration")
                discovery.raise_for_status()
                break
            except httpx2.HTTPError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(2.0)
        answer = client.post(
            discovery.json()["token_endpoint"],
            data={"grant_type": "password", "client_id": "cli", "username": USER, "password": password},
        )
        answer.raise_for_status()
        token = answer.json()["access_token"]
    if not isinstance(token, str):
        raise ValueError("Keycloak answered without an access token")
    return token


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in {"realm", "user-token"}:
        print(__doc__, file=sys.stderr)
        return 64
    directory = Path(argv[1])
    try:
        if argv[0] == "realm":
            write_realm(directory)
        else:
            wait = float(argv[3]) if len(argv) > 3 and argv[2] == "--wait" else 180.0
            print(user_token(directory, wait))
    except (OSError, ValueError, KeyError, httpx2.HTTPError) as exc:
        print(f"keycloak: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
