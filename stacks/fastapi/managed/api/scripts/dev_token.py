"""Print an access token of a persona from the local OIDC issuer (development and CI only).

Managed by ai-factory-core (stack package `fastapi`, US-15): do not edit. The personas and
their roles are the product's, in `idp/local.json`; the issuer runs as service `idp` of
`compose.yaml`. It asks for `client_credentials` with the persona as the client, so the token
carries the persona's claims; the issuer comes from `OIDC_ISSUER` (or `--issuer`).

Usage: uv run python -m scripts.dev_token <persona> [--issuer URL] [--wait SECONDS]
  curl -H "Authorization: Bearer $(uv run python -m scripts.dev_token viewer)" localhost:8000/v1/...
       uv run python -m scripts.dev_token --new-client-key >> .env
  prints a fresh OIDC_CLIENT_KEY / OIDC_CLIENT_KEY_ID pair for the service's client (core US-27): the
  local issuer accepts any key; a real provider registers the public part (contracts/idp.yaml).
"""

from __future__ import annotations

import argparse
import json
import secrets
import sys
import time

import httpx2
from joserfc.jwk import RSAKey

from app.core.oidc import OidcSettings, loopback

LOCAL_CLIENT_AUTH = "local-only"  # the local issuer accepts any client secret; not a credential


def token(issuer: str, persona: str, audience: str, *, wait: float) -> str:
    deadline = time.monotonic() + wait
    with httpx2.Client(timeout=5.0) as client:
        while True:
            try:
                discovery = client.get(f"{issuer.rstrip('/')}/.well-known/openid-configuration")
                discovery.raise_for_status()
                break
            except httpx2.HTTPError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(1.0)
        answer = client.post(
            discovery.json()["token_endpoint"],
            data={
                "grant_type": "client_credentials",
                "client_id": persona,
                "client_secret": LOCAL_CLIENT_AUTH,
                "scope": f"{audience}/.default",
            },
        )
        answer.raise_for_status()
        value = answer.json()["access_token"]
        if not isinstance(value, str):
            raise ValueError("the issuer answered without an access token")
        return value


def new_client_key() -> str:
    """`.env` lines with a fresh private JWK (one line) and its key id; never commit them."""
    kid = f"dev-{secrets.token_hex(4)}"
    key = RSAKey.generate_key(2048, parameters={"kid": kid})
    return f"OIDC_CLIENT_KEY={json.dumps(key.as_dict(private=True), separators=(',', ':'))}\nOIDC_CLIENT_KEY_ID={kid}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("persona", nargs="?")
    parser.add_argument("--issuer", help="defaults to OIDC_ISSUER")
    parser.add_argument("--wait", type=float, default=60.0, help="seconds to wait for the issuer to start")
    parser.add_argument("--new-client-key", action="store_true", help="print a fresh client key for .env")
    args = parser.parse_args(argv)
    if args.new_client_key:
        print(new_client_key())
        return 0
    if not args.persona:
        parser.error("a persona is required (or --new-client-key)")
    settings = OidcSettings()
    issuer = args.issuer or settings.issuer
    host = httpx2.URL(issuer).host
    if not loopback(host) and host != "host.docker.internal":
        print(f"dev_token: {issuer} is not a local issuer", file=sys.stderr)
        return 2
    print(token(issuer, args.persona, settings.audience, wait=args.wait))
    return 0


if __name__ == "__main__":
    sys.exit(main())
