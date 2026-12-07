# Research: OIDC resource server in the `fastapi` stack (US-15a)

Checked 2026-12-07 (PyPI, GitHub Container Registry, GitHub releases).

## R1 JWT validation library
- Decision: `joserfc==1.8.0` (BSD-3-Clause, 2026-11-03), one dependency `cryptography`.
- Rationale: the JOSE library of Authlib (1.9.11, 2026-12-02), which US-27 adopts for the
  client modes; `jwt.decode` with a `KeySet` and a `JWTClaimsRegistry` covers signature,
  `iss`, `aud`, `exp`, `nbf` with leeway; the algorithm allowlist is an argument.
- Alternatives: PyJWT 2.15.1 (`PyJWKClient` fetches synchronously with `urllib`, which the
  stack bans – GR-AUTH-001 – and would block the event loop); Authlib's own `jose` package
  (marked for removal in favour of joserfc).

## R2 Fetching the key set
- Decision: the stack's `httpx2` (already a dependency) in `app.core.oidc`: discovery
  `<issuer>/.well-known/openid-configuration` → `jwks_uri`; the key set cached in memory;
  a token with an unknown `kid` triggers one refetch, at most once per 30 s, under an
  `asyncio.Lock`; a fetch error leaves the old set and answers 401.
- Rationale: no new HTTP client; an unknown `kid` is the signal of key rotation.
- Import layers: `app.core.oidc -> httpx2` joins the allowed imports of the template's
  `pyproject.toml` (the upstream factory is for calls to upstreams, not to the issuer).

## R3 Local issuer image
- Decision: `ghcr.io/navikt/mock-oauth2-server:7.0.2@sha256:95966a61e512c003daa3c884623665c2bbf04f46f85ce97d7ee659384d804202`
  (MIT, 2026-11-24).
- Rationale: one container, several issuers by path (`/local-entra`, `/local-ping`), claims
  per request through `requestMappings` in `JSON_CONFIG`, `client_credentials`, healthcheck
  `GET /isalive`. 8.0.0 was released on 2026-12-07 with breaking changes (Host header
  validation, issuer port) – too new to adopt; 7.0.2 is pinned by digest.
- Alternatives: Keycloak 26.8.2 (heavier, Entra claim shapes need mappers); a hand-written
  issuer (no interactive login for US-28).

## R4 Where the module lives
- Decision: core-owned files are `managed:` entries of `stacks/fastapi/stack.yaml`
  (refreshed by product sync, ADR-0013, ADR-0064); product-owned files stay in `template/`.
  The OIDC settings are a `pydantic-settings` class in the managed module (prefix `OIDC_`),
  so a product created before this feature needs no edit of its own `Settings`.
- Takeover of the v0.2.0 stub: a managed entry may name `adopts:` – SHA-256 hashes of
  earlier core-shipped contents of its target. Product sync writes the managed file over a
  disk file whose hash is listed, and reports a conflict for any other content (clarify
  2026-12-07). The stub's hash is taken from the `v0.2.0` tag.

## R5 Profiles
| Field | entra | ping | local-entra | local-ping |
|---|---|---|---|---|
| subject | `oid` | `sub` (unconfirmed) | `oid` | `sub` |
| roles | `roles` | `roles` (unconfirmed) | `roles` | `roles` |
| scopes | `scp` (space-separated) | `scope` (unconfirmed) | `scp` | `scope` |
| client | `azp` | `client_id` (unconfirmed) | `azp` | `client_id` |
| algorithms | RS256 | RS256, ES256 (unconfirmed) | RS256 | RS256 |
| issuer in production | `https://login.microsoftonline.com/<tenant>/v2.0` | any `https://` non-loopback | refused | refused |

Every value of `entra` and `ping` is unconfirmed (from documentation, no tenant yet) and marked so in
the profile; they wait for the compatibility matrix of US-27.
