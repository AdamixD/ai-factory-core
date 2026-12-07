"""Print an access token of a persona from the local OIDC issuer (development and CI only).

Managed by ai-factory-core (stack package `fastapi`, US-15): do not edit. The personas and
their roles are the product's, in `idp/local.json`; the issuer runs as service `idp` of
`compose.yaml`. It asks for `client_credentials` with the persona as the client, so the token
carries the persona's claims; the issuer comes from `OIDC_ISSUER` (or `--issuer`).

Usage: uv run python -m scripts.dev_token <persona> [--issuer URL] [--wait SECONDS]
  curl -H "Authorization: Bearer $(uv run python -m scripts.dev_token viewer)" localhost:8000/v1/...
"""

from __future__ import annotations

import argparse
import sys
import time

import httpx2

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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("persona")
    parser.add_argument("--issuer", help="defaults to OIDC_ISSUER")
    parser.add_argument("--wait", type=float, default=60.0, help="seconds to wait for the issuer to start")
    args = parser.parse_args(argv)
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
