# Implementation Plan: Service-to-service authentication (US-27, US-15b)

**Branch**: `feat/304-service-to-service-auth` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Give the `fastapi` stack's upstream factory the two OIDC modes of ADR-0049 and the API an
optional introspection mode (ADR-0045). A new managed module `app/core/oidc_client.py` holds the
service's one client identity (`private_key_jwt`, Authlib 1.9.11), the token source (client
credentials, on-behalf-of or token exchange by profile) and a token cache behind a protocol;
`app/core/upstream.py` becomes managed (adopting its earlier template contents) and builds a
bearer client per OIDC upstream; `app/core/oidc.py` gains the profile's delegation and
introspection fields and an introspecting validator. The in-process issuer learns the token
endpoint (verifying assertions), the three grants, reference tokens and introspection. A
product declares `contracts/idp.yaml` (managed schema, managed test). GR-AUTH-007 and
GR-AUTH-008 get checks; a matrix runbook and an opt-in matrix test run the same flows against a
real tenant, and core CI runs them against Keycloak. Research: [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.14 (stack template), Python 3 standard library (core scripts)

**Primary Dependencies**: FastAPI, pydantic-settings, `httpx2`, `joserfc==1.8.0`,
`authlib==1.9.11` (new), PyYAML, jsonschema (dev)

**Storage**: N/A (tokens only in process memory)

**Testing**: pytest with `httpx2.MockTransport` and the in-process issuer; the stack smoke against
mock-oauth2-server 7.0.2; core interop against Keycloak 26.8.2

**Target Platform**: Linux containers (products), GitHub Actions (CI, C locale)

**Project Type**: stack package of a code generator (managed and template files reach products)

**Performance Goals**: no request to the identity provider while a cached token is valid
(SC-003)

**Constraints**: no token, assertion or key in a log; secrets only from the environment
(GR-SEC-001); no new container in products

**Scale/Scope**: one identity provider and one client identity per service; up to 1024 cached
tokens per process

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`stacks/`, `policies/`, `skills/`, `.github/workflows/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, the stack's sections, a new runbook and the product-sync note in this pull request |
| III. Stable IDs | Pass – GR-AUTH-007 and GR-AUTH-008 appended (assigned by the coordinator); no new FR or ADR: FR-40 and ADR-0045 / ADR-0049 cover the capability, the feature-scoped decisions live in the spec |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` |
| VI. Guardrails are checks | Pass – each new `MUST` has a test or CI step named with its ID |
| VII. Decisions recorded | Pass – grilling answers in the spec's Clarifications; limitations with revisit triggers |
| VIII. English | Pass |

Post-design re-check: unchanged.

## Design

### 1. Profiles and settings (`stacks/fastapi/managed/api/app/core/oidc.py`)

- `Profile` gains `delegation: "on-behalf-of" | "token-exchange"`, `request: "scope-default" |
  "audience"` (research R5) and `introspection: bool`: `entra` (on-behalf-of, scope-default,
  False), `ping` (token-exchange, audience, True), `local-entra` (as `entra`), `local-ping` (as
  `ping`); `unconfirmed` of `entra` and `ping` add `delegation`, `request`, `introspection`,
  `assertion-audience`, `key-header`. `key_header` names the client key in the assertion: `kid`, or
  `x5t#S256` for `entra` / `local-entra` (Entra ID identifies a certificate credential by its
  SHA-256 thumbprint; found while writing the matrix runbook).
- `Principal` gains `inbound_token: str | None` with `repr=False, compare=False, hash=False`; the
  validators set it; only `app.core.oidc_client` reads it (GR-AUTH-007).
- `OidcSettings` gains `token_mode: "jwt" | "introspection" = "jwt"`, `client_id: str = ""`,
  `client_key: SecretStr = ""`, `client_key_id: str = ""` (`OIDC_TOKEN_MODE`, `OIDC_CLIENT_ID`,
  `OIDC_CLIENT_KEY`, `OIDC_CLIENT_KEY_ID`). `check()` refuses `introspection` for a profile
  without it and without a client identity, naming the variable.
- `Discovery`: the issuer's metadata (`token_endpoint`, `introspection_endpoint`, `jwks_uri`),
  fetched once and cached; `KeySetCache` keeps its own fetch.
- `Introspector(Validator)`: `validate(token)` → cached result, else `introspect` at the
  discovered endpoint with the client identity (`private_key_jwt`, assertion `aud` = token
  endpoint, research R4), then refuses `active` other than `true`, another `iss`, an `aud`
  without the configured audience, a missing or past `exp`; maps the claims with the same
  `principal()`; an unreachable endpoint or an error answer is `InvalidToken("introspection")`
  (401). `from_settings` returns it when `token_mode == "introspection"`.

### 2. Client module (`stacks/fastapi/managed/api/app/core/oidc_client.py`, new)

- `ClientIdentity(client_id, key: SecretStr, key_id)`; `identity(settings)` raises
  `OidcConfigError` naming a missing variable or an unreadable key (research R7), never a value.
- `TokenCache` protocol and `MemoryTokenCache(maxsize=1024, clock=time.monotonic)` (R6).
- `TokenSource(profile, issuer, identity, cache, transport=None)`:
  `client_credentials(upstream, audience, scope) -> str` and `delegated(upstream, principal,
  audience, scope) -> str`; Authlib `OAuth2Client` with `PrivateKeyJWT(token_endpoint,
  headers={"kid": key_id})`; request parameters by `profile.request` and `profile.delegation`
  (R5); an error answer raises `TokenError(upstream, error)` with the provider's error code only.
- `BearerAuth(httpx2.Auth)`: takes a zero-argument token function; sets `Authorization: Bearer`.
- `token_source()`: `lru_cache` singleton from `OidcSettings` (tests replace it with
  `monkeypatch.setattr(oidc_client, "token_source", …)`).

### 3. Upstream factory (`app/core/upstream.py`: template → managed)

- Moves to `stacks/fastapi/managed/api/app/core/upstream.py`, `adopts:` R8's hashes; its
  docstring says managed; `Upstream` gains `audience`, `scope`.
- `parse()` refuses an OIDC upstream without `audience` and with `in-idp: false`.
- `client(name, *, on_behalf_of: Principal | None = None, transport=None)`: OIDC modes get
  `BearerAuth` over `oidc_client.token_source()`; `oidc-delegated` without a principal, or a
  principal without an inbound token, raises `UpstreamError`; `on_behalf_of` on a non-delegated
  upstream raises `UpstreamError` (it would be ignored).
- `tests/test_upstream.py` moves to managed as well (`adopts:` R8) and gains the OIDC cases.

### 4. List of upstreams (`stacks/common/managed/upstreams.schema.json`)

`secrets` loses `client-id` and `client-secret` (GR-AUTH-008); an OIDC mode requires `audience`
and `in-idp: true`. `scripts/ci/check_upstreams.py` is unchanged (it validates against the schema).

### 5. In-process issuer (`stacks/fastapi/managed/api/tests/oidc_issuer.py`)

Discovery gains `token_endpoint` and `introspection_endpoint`. `register_client(client_id,
public_key)`; `/token` verifies `client_assertion` (signature with the registered key, `iss` =
`sub` = client, `aud` = token endpoint, `exp` in the future and at most 5 min ahead, `jti` not
seen before) → 401 `invalid_client` otherwise; grants `client_credentials`, `jwt-bearer` with
`requested_token_use=on_behalf_of` and token exchange, the subject token verified as one of its
own; an issued token has `aud` = the requested audience, the subject's `sub` and roles for a
delegated token, the client as subject for client credentials. `reference(**claims) -> str`
issues an opaque token; `/introspect` (client authenticated) answers `active` and the claims.
`token_source()` and `identity()` helpers build a `TokenSource` on its `MockTransport`. Counters
(`token_requests`) let tests assert caching.

### 6. Local issuer and smoke

`stacks/fastapi/template/idp/local.json` is unchanged: the service's own client is `local-api`
(`.env.example`), which is not a persona, because the local issuer replaces every claim of a token
whose client matches a persona's mapping, the user of a delegated token included.
`stacks/fastapi/managed/api/tests/test_oidc_smoke.py` gains one client-credentials and one
delegated call to a fake upstream (`MockTransport`) with a token source on the real local issuer
and an ephemeral key (R2: wire format and the user of the delegated token; the local issuer puts
no audience in a service's token); `scripts/dev_token.py` gains `--new-client-key` (R7). The smoke
list in `stack.yaml` is unchanged.

### 7. IdP manifest

- `stacks/common/managed/idp.schema.json` (new) → `.factory/schemas/idp.schema.json` through
  `stacks/common/stack.yaml` `managed:`. Format (schema 1): `application` (`name`, `audience`),
  `roles` (`name` `<Object>.<Role>`, `description`, `members` ⊆ {`users`, `applications`}),
  `scopes` (`name`, `description`), `redirect-uris` (list of URLs), `client`
  (`authentication: private_key_jwt`, `key-ids`); no other field, no secret.
- `stacks/fastapi/managed/api/tests/test_idp_manifest.py` (new, managed): the manifest
  validates against the schema; every role of `declared_roles(app)` is in `roles`; every OIDC
  upstream of `contracts/upstreams.yaml` has an `audience`; a product without the manifest
  passes only while its API requires no role and calls no OIDC upstream.

### 8. Rules (`policies/auth/POLICY.md`, version 0.2.0)

- GR-AUTH-007 MUST: a call to an upstream in the identity provider carries a token issued for that
  upstream's audience (client credentials or a delegated exchange); a received token is never
  forwarded, and application code never reads it. Checks (managed `tests/rules/test_oidc_rules.py`
  and `tests/test_upstream.py`): an AST scan of `app/` outside `app/core/` finds no `inbound_token`
  attribute and no read of the `Authorization` request header (fixtures
  `tests/rules/fixtures/GR-AUTH-007/{invalid,valid}.py`); a delegated call sends a token
  different from the inbound one with the upstream's audience.
- GR-AUTH-008 MUST: the service authenticates to the identity provider with `private_key_jwt`;
  no client secret in the list, the settings or the manifest. Checks: the schema test of the list
  and the manifest (a `client-secret` fails) and a test that `OidcSettings` has no secret field
  but `client_key`.
- `af-fastapi`: the OIDC modes, `on_behalf_of`, the token mode, the manifest and the dev key.

### 9. Golden slice (`stacks/fastapi/golden/`)

`contracts/idp.yaml`; an `oidc-client-credentials` upstream `ledger` in
`contracts/upstreams.yaml` with `app/integrations/ledger/client.py` and a test on the in-process
issuer and a fake upstream; mutations in `golden.py`: application code reading `inbound_token`
(rule tests, GR-AUTH-007), `client-secret` in the list (list check, GR-AUTH-008), a role missing
from the manifest (tests).

### 10. Matrix and interop

- `stacks/fastapi/managed/api/tests/test_oidc_matrix.py` (managed, skipped unless `OIDC_MATRIX=1`):
  with the configured profile, issuer, audience and client identity, runs client credentials to
  `OIDC_MATRIX_UPSTREAM_AUDIENCE` (validated as a JWT of that audience), a delegated call with
  `OIDC_MATRIX_USER_TOKEN` (skipped without it), and introspection of the user token when the
  profile offers it; prints one result line per flow.
- `stacks/fastapi/managed/docs/runbooks/idp-compatibility-matrix.md` (managed, to the product's
  `docs/runbooks/`; moved from core's `docs/runbooks/` at the maintainer's request on 2026-12-08,
  since product teams run it): what the identity team registers per provider, the
  variables, how to get a user token, the command, which profile field each result confirms
  (`unconfirmed` shrinks), the PingFederate token-exchange step (amend ADR-0045 by a new ADR if
  missing) and where results are recorded.
- `stacks/fastapi/interop/keycloak.py` (core only): writes a realm (clients `svc` with
  `client-jwt` and standard token exchange, `cli` public with direct access grants and an
  audience mapper `svc`, `ledger` bearer-only, a roles mapper to the top-level `roles` claim, a
  user with a random password) with a fresh key, starts nothing, prints the matrix variables.
- `.github/workflows/oidc-interop.yml` (new, core only): `factory init --stack fastapi` into a
  temporary product, `uv sync --locked`, `docker run` Keycloak (R3) with the realm, wait for the
  realm's discovery (the user-token step polls it), run the matrix test with
  `OIDC_PROFILE=local-ping`; triggers on every pull request into `develop` or `main` (no path
  filter under `on`, ADR-0061) and on `workflow_dispatch`. The rules' checks are the stack's tests;
  the job's step names describe the flows, not rule IDs (the rules apply to products, not core).

### 11. Template, stack and docs

- `stacks/fastapi/template/pyproject.toml` (`authlib==1.9.11`, the import-linter ignore
  `app.core.oidc_client -> httpx2`), `uv.lock`, `.env.example` (`OIDC_TOKEN_MODE`,
  `OIDC_CLIENT_ID`, `OIDC_CLIENT_KEY`, `OIDC_CLIENT_KEY_ID`), `tests/rules/README.md` (new rules).
- `stacks/fastapi/stack.yaml`: managed entries for `upstream.py` (adopts), `oidc_client.py`,
  `test_upstream.py` (adopts), `test_oidc_client.py`, `test_idp_manifest.py`,
  `test_oidc_matrix.py`, the GR-AUTH-007 fixtures; `backend-contract.upstream-factory` →
  `managed/api/app/core/upstream.py`.
- Docs: `docs/tech.md` (Authlib, Keycloak in core CI), `docs/structure.md` (new files),
  `stacks/fastapi/sections/tech.md` and `structure.md`, the new runbook, the product-sync
  runbook's v0.3.0 notes (owned by #332: handed to the coordinator), a roadmap item for mTLS
  (through the coordinator).

## Project Structure

### Documentation (this feature)

```text
specs/304-service-to-service-auth/
├── spec.md, plan.md, research.md, quickstart.md, tasks.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
stacks/fastapi/managed/api/app/core/{oidc.py, oidc_client.py (new), upstream.py (moved)}
stacks/fastapi/managed/api/scripts/dev_token.py
stacks/fastapi/managed/api/tests/{oidc_issuer.py, test_oidc.py, test_oidc_client.py (new),
  test_upstream.py (moved), test_idp_manifest.py (new), test_oidc_matrix.py (new),
  test_oidc_smoke.py, rules/test_oidc_rules.py, rules/fixtures/GR-AUTH-007/}
stacks/fastapi/template/{pyproject.toml, uv.lock, .env.example, idp/local.json, tests/rules/README.md}
stacks/fastapi/{stack.yaml, sections/tech.md, sections/structure.md}
stacks/fastapi/golden/{contracts/idp.yaml, contracts/upstreams.yaml, api/app/integrations/ledger/,
  api/tests/test_ledger.py, golden.py}
stacks/fastapi/interop/keycloak.py (new, core only)
stacks/common/managed/{upstreams.schema.json, idp.schema.json (new)}, stacks/common/stack.yaml
policies/auth/POLICY.md, skills/af-fastapi/SKILL.md
.github/workflows/oidc-interop.yml (new)
docs/{tech.md, structure.md}
stacks/fastapi/managed/docs/runbooks/idp-compatibility-matrix.md (new, to the product)
```

**Structure Decision**: the module stays in the stack package (spec 303); core-only interop
tooling sits next to `golden/` in `stacks/fastapi/interop/`.

## Parts for sub-sessions (disjoint files)

| Part | Files | After |
|---|---|---|
| A – client core | §1, §2, §3, §4, §5, §6, §11 template and `stack.yaml` | – |
| B – manifest and rules | §7 schema and test, `stacks/common/stack.yaml` line, §8 policy, rules test and fixtures, `af-fastapi` | the names fixed in this plan (`Principal.inbound_token`, `OidcSettings` fields) |
| C – matrix and interop | §10, the runbook, docs | A |
| D – golden | §9 | A, B |

All four parts ran in this session in the order A, B, C, D: a session started by another session
cannot start sub-sessions of its own.

## Complexity Tracking

None.
