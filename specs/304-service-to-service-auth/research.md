# Research: service-to-service authentication (US-27)

Facts checked on 2026-12-08. Desk facts are marked as such; everything else was run.

## R1 OIDC client library: Authlib 1.9.11

- Decision: `authlib==1.9.11` (BSD-3-Clause, PyPI 2026-12-02; requires `cryptography>=45.0.1`,
  `joserfc>=1.6.8`, both already locked).
- Rationale: named by ADR-0049; `authlib.integrations.httpx_client` imports `httpx2` first (a
  compatibility shim falls back to `httpx` with a deprecation warning), so it fits the stack's
  `httpx2` and the ban on `httpx`. `authlib.oauth2.rfc7523.PrivateKeyJWT(token_endpoint,
  headers=…)` signs the client assertion with a fixed `aud` (the token endpoint);
  `OAuth2Client.fetch_token(url, grant_type=…, **params)` sends any grant's parameters in the
  body (token exchange and on-behalf-of need no extension); `introspect_token(url, token)`
  authenticates with the same method.
- Alternatives: own code on `joserfc` + `httpx2` (smaller, but re-implements client
  authentication methods ADR-0049 assigned to Authlib).

## R2 What the local issuer verifies (navikt/mock-oauth2-server 7.0.2, probed)

| Request | Answer |
|---|---|
| `client_credentials` with `private_key_jwt` | 200; `sub` = the assertion's client |
| the same with a wrong `aud` or an expired assertion | 200 (not verified) |
| a `client_assertion` that is not a JWT | 400 `invalid_request` |
| token exchange (RFC 8693) | 200; `aud` = requested `audience`; `issued_token_type` set |
| on-behalf-of (`jwt-bearer`, `requested_token_use=on_behalf_of`) | 200; `aud` = the `scope` |
| introspection of its JWT, client authenticated | 200 `active: true` with the claims |
| introspection of an unknown opaque string | 200 `active: false` |
| introspection without client authentication | 401 `invalid_client` |
| mTLS | not offered (HTTP only) |

Consequence: the smoke proves the wire format against the mock; signature, audience, expiry
and replay of the assertion are proved by the in-process issuer (spec, Q on `private_key_jwt`).

## R3 Interoperability provider for core CI: Keycloak 26.8.2

- Decision: `quay.io/keycloak/keycloak:26.8.2@sha256:b12c63c23040beff917078db3d32acfefae21383dc96362cd4b47dd7a9e3ec43`
  (Apache-2.0; tag rebuilt 2026-12-07), `start-dev --import-realm`, in a new workflow
  `.github/workflows/oidc-interop.yml` of core only.
- Rationale: standard token exchange (RFC 8693, "token exchange V2") is supported and on by
  default since 26.2 (desk fact; confirmed by the job itself), per client by the attribute
  `standard.token.exchange.enabled`; client authentication "Signed JWT" (`client-jwt`) is
  `private_key_jwt` with the client's public JWKS in the attribute `jwks.string`; introspection
  at `/protocol/openid-connect/token/introspect`. The realm is written at job time with a fresh
  key and a random test-user password, so no key or password is committed (GR-SEC-001).
- Alternatives: none for products (the maintainer: products do not get Keycloak).

## R4 Audience of the client assertion

- Decision: always the token endpoint from discovery, also on the introspection request.
- Rationale: Entra ID requires the token endpoint (desk fact); PingFederate and Keycloak accept
  it (desk fact; Keycloak checked by the interop job); one rule keeps the profile simple.
  Marked unconfirmed for `entra` and `ping` until the matrix.

## R5 How each profile asks for a token for an audience

| Profile | Client credentials | Delegated call |
|---|---|---|
| `entra`, `local-entra` | `scope=<audience>/.default` | on-behalf-of: `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer`, `assertion=<inbound>`, `requested_token_use=on_behalf_of`, `scope=<audience>/.default` |
| `ping`, `local-ping` | `audience=<audience>` and `scope=<scope>` when given | token exchange: `grant_type=urn:ietf:params:oauth:grant-type:token-exchange`, `subject_token=<inbound>`, `subject_token_type=urn:ietf:params:oauth:token-type:access_token`, `audience=<audience>`, `scope=<scope>` when given |

The profile names this as `request: "scope-default" | "audience"` and `delegation:
"on-behalf-of" | "token-exchange"`; the `entra` and `ping` values are unconfirmed.

## R6 Token cache

- Decision: `TokenCache` protocol (`get(key) -> str | None`, `put(key, token, expires_at)`);
  `MemoryTokenCache` (an `OrderedDict` LRU of 1024 entries under a lock, a monotonic clock);
  key `cc:<upstream>` or `obo:<upstream>:<sha256 of the inbound token>`; an entry expires at
  `now + expires_in - 60`; an answer without `expires_in` (or with `expires_in <= 60`) is used
  once and not cached.
- Introspection results: their own `MemoryTokenCache` (1024 entries), key the SHA-256 of the
  token, expiry `min(now + 30, exp)`; inactive answers are not cached.

## R7 The service's private key in the environment

- Decision: `OIDC_CLIENT_KEY` holds the private key as a single-line JWK (JSON) or a PEM; the
  key id comes from `OIDC_CLIENT_KEY_ID` (a JWK's own `kid` must equal it). A one-line JWK fits
  `.env` files and secret stores; PEM is accepted for stores that hold certificates' keys.
- Development: `uv run python -m scripts.dev_token --new-client-key .env` appends a fresh
  `OIDC_CLIENT_KEY` / `OIDC_CLIENT_KEY_ID` pair to `.env` and prints only the public JWK (the local
  issuer accepts any key; review R1-5, GR-SEC-004).

## R8 Products created before this feature

- `app/core/upstream.py` is managed with `adopts:` of the v0.2.0 / v0.2.1 template
  (`7a31bfe9eecc57166154905f79f79a4d7cc249b61696b27df67acfd1004c80de`) and of the develop
  template before this feature (`26045ec321e7ac99d4f63202aca2868da79044c626dcbd4a1e9b623d66de2eaf`);
  `tests/test_upstream.py` likewise (`100a66920a79e36b75bdb74f4ed6a1c673067fb1e58db4ca29b277211e15b254`,
  `94a730600d9929ba8a2423b32c8f8f9de88693b65a3d7ba2265cf7618e8c5ec7`).
- Template files a product changes by hand in the sync pull request (product-sync runbook):
  `api/pyproject.toml` (`authlib==1.9.11`, the import-linter ignore
  `app.core.oidc_client -> httpx2`, then `uv lock`), `api/.env.example` (the new `OIDC_*`
  variables) and `contracts/idp.yaml` when the API requires roles. These make the change
  breaking for products (PR title with `!`, #332's definition: a managed file whose `adopts:`
  may conflict, a schema that drops `client-secret`).
