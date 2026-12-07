# Implementation Plan: OIDC resource server in the `fastapi` stack (US-15a)

**Branch**: `feat/303-oidc-resource-server` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

Replace the refusing extension point of stack `fastapi` with a managed OIDC resource-server
module: local JWT validation (joserfc, key set cached over `httpx2`), four built-in IdP
profiles chosen from the environment, a principal with roles `<Object>.<Role>`, a
`require_role()` dependency with deny by default, and a product-owned `authorize()`. A local
issuer (mock-oauth2-server 7.0.2 by digest) joins the managed compose file; rules GR-AUTH-004
to 006 get checks; product sync learns to adopt the v0.2.0 stub. Research: [research.md](research.md).

## Technical Context

Python 3.13, FastAPI, pydantic-settings, `httpx2`, `joserfc==1.8.0` (new), pytest; Docker for
the local issuer and PostgreSQL; core tooling in Python 3 (generator, `uv`).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `generator/`, `policies/`, `skills/`) |
| III. Stable IDs | Pass – new GR-AUTH-004..006 appended to `policies/auth`; cites ADR-0045, ADR-0013, ADR-0064 |
| Guardrails as checks (ADR-0016, ADR-0058) | Pass – each new `MUST` has a test named with its ID |
| VIII. English | Pass |

## Design

1. **Managed module** (`stacks/fastapi/managed/api/…`, listed under `managed:` with targets in
   `api/`):
   - `app/core/oidc.py`: `OidcSettings` (`OIDC_PROFILE`, `OIDC_ISSUER`, `OIDC_AUDIENCE`,
     `OIDC_LEEWAY`=60, and `ENVIRONMENT`), `Profile` and `PROFILES` (research R5),
     `check(settings)` raising `OidcConfigError` naming GR-AUTH-005, `KeySetCache`
     (discovery, refetch on unknown `kid` at most every 30 s), `Validator.validate(token) -> Principal`.
     The only module that names provider claims (GR-AUTH-006).
   - `app/core/auth.py`: `Principal(subject, roles, scopes, client, issuer)`, `bearer`,
     `current_principal` (async; 401 problem with `WWW-Authenticate: Bearer`, reason logged
     without the token), `require_role(role)` (403 problem; marks the dependency with its role
     for the GR-AUTH-004 check; validates the `<Object>.<Role>` noun form), `configure(app)`
     for the start-up check, also run lazily on the first request.
   - `scripts/dev_token.py`: `python -m scripts.dev_token <persona> [--issuer local-entra]`
     posts `client_credentials` to the local issuer and prints the access token.
   - `tests/oidc_issuer.py`: in-process issuer (RSA and EC keys, JWKS through an
     `httpx2.MockTransport`, a token factory with overrides) – the fixture of the module tests.
   - `tests/test_oidc.py`: valid token, negatives (`iss`, `aud`, `exp`, `nbf`, `alg: none`,
     HS256, bad signature, unknown `kid` then rotation, unreachable key set, missing or
     malformed roles), profiles' claim mapping, application token without scopes.
   - `tests/rules/test_oidc_rules.py`: GR-AUTH-004 (every `/v1` route of the app has a
     `require_role` dependency; a probe route without one is found), GR-AUTH-005 (local profile
     in `production` refused; production issuer outside the profile's allowlist refused),
     GR-AUTH-006 (ruff bans provider SDKs; a scan of `app/` outside `app/core/oidc.py` finds no
     provider claim name, with fixtures `GR-AUTH-006/{valid,invalid}.py`).
   - `compose.yaml` (already managed): service `idp` (image of R3, port `${IDP_PORT:-8080}`,
     `JSON_CONFIG_PATH` from the product's `idp/local.json`, healthcheck on `/isalive`).
2. **Template** (`stacks/fastapi/template/`, product-owned): remove `app/core/auth.py` (now
   managed); add `app/authz.py` (`authorize(principal, action, resource) -> bool`, deny by
   default, with a test); `idp/local.json` (personas `technologist`, `reviewer`, `viewer`,
   `service` with roles of an example object, claim shapes of both local issuers);
   `.env.example` gains `OIDC_PROFILE=local-entra`, `OIDC_ISSUER`, `OIDC_AUDIENCE`, `IDP_PORT`;
   `pyproject.toml` gains `joserfc==1.8.0`, ruff bans `msal`, `azure.identity`,
   `fastapi_azure_auth` (GR-AUTH-006), the import-linter exception `app.core.oidc -> httpx2`;
   `uv.lock` regenerated; `main.py` calls `auth.configure(app)`; `routes.py` and
   `tests/conftest.py` follow; `tests/rules/README.md` lists the new rules.
3. **Stack** `stack.yaml`: the new `managed:` entries, `adopts:` on `app/core/auth.py` with the
   SHA-256 of `v0.2.0:stacks/fastapi/template/app/core/auth.py`; smoke `up -d --wait db idp`
   and a step `uv run python -m scripts.dev_token service` feeding one authorised call
   (`tests/test_oidc_smoke.py`, skipped unless `OIDC_SMOKE=1`); `backend-contract`
   `auth-extension-point` points at `managed/api/app/core/auth.py`.
4. **Generator**: `generator/factory/profile.py` parses `adopts:` (list of 64-hex); product sync
   (`generator/factory/product.py`) treats a disk hash in `adopts` as the recorded hash (write,
   no conflict); `generator/tests` cover adopt, conflict on other content, and init unchanged.
5. **Policy** `policies/auth/POLICY.md`: GR-AUTH-004 (every `/v1` operation requires a role
   `<Object>.<Role>`, noun form, from the profile's roles claim for user and application
   tokens; scopes never grant a role; the canon's client-credentials scopes are role names),
   GR-AUTH-005, GR-AUTH-006; `uv run generator/factory_sync.py` regenerates.
6. **Skill** `skills/af-fastapi/SKILL.md`: declaring roles, writing `authorize()`, the local
   issuer and `dev_token`; an eval case if the skill's evals cover auth.
7. **Golden slice** (`stacks/fastapi/golden/`): items require `Item.Reader` / `Item.Author`; one
   per-object rule in `app/authz.py` on an existing field; tests issue tokens from the
   in-process issuer instead of overriding `current_principal`; mutations: a `/v1` route
   without a role (GR-AUTH-004) and `"oid"` read in `app/items/` (GR-AUTH-006). GR-AUTH-005
   lives only in managed code, so its check is behavioural (no product mutation can reach it
   without a sync conflict).
8. **Docs**: `docs/runbooks/product-sync.md` (adoption of the stub; manual steps for a product
   created before v0.3.0: `pyproject.toml` dependency, bans and import exception, `.env`
   values, `idp/local.json`, the `configure(app)` line), `docs/tech.md` (auth module, local
   issuer), `stacks/README.md` (`adopts:`), `CHANGELOG` is written by the release only.

## Risks

- Docker is needed for the smoke and the golden run; the daemon on the maintainer's machine is
  not running now – core CI runs them regardless.
- The local issuer's `iss` follows the request host; the app and `dev_token` both use
  `localhost:${IDP_PORT}`, which keeps them equal.
