# Feature Specification: OIDC resource server in the `fastapi` stack (US-15a)

**Feature Branch**: `feat/303-oidc-resource-server`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #303 (roadmap US-15, part a of umbrella #201): the `fastapi` stack validates
OIDC access tokens locally, maps them to a principal with application roles `<Object>.<Role>`
through an identity-provider profile, denies by default, offers one per-object
`authorize()` function per product, and runs a local OIDC dev issuer (ADR-0045).

## Clarifications

### Session 2026-12-07 (feature grilling; the maintainer, then the coordinating session as the maintainer's proxy)

- Q: How does the module reach products, also those created before it? → A: the core part of
  the module (token validation, profiles, principal, role check) is a set of managed files of
  stack `fastapi`, copied by init and refreshed by every product sync; the product's own
  per-object rules (`authorize()`) live in a template file the product owns.
- Q: Which local issuer? → A: navikt/mock-oauth2-server in the managed compose file of the
  backend (pinned by digest, issuers `local-entra` and `local-ping`, the personas) for
  development and one integration test in the smoke; an in-process issuer (own keys, JWKS
  served in-process) for the unit and negative tests, without Docker.
- Q: Which JWT library? → A: joserfc (BSD-3-Clause, the JOSE library of Authlib, which US-27
  adopts) with an own asynchronous JWKS cache on httpx.
- Q: Where are the identity-provider profiles? → A: built into the module (`entra`, `ping`,
  `local-entra`, `local-ping`: the claim paths of subject, roles and scopes, the algorithms),
  selected from the environment by `OIDC_PROFILE`, `OIDC_ISSUER` and `OIDC_AUDIENCE` (twelve-factor;
  US-26 deploys the service on Azure). The product's IdP manifest moves to US-27.
- Q: Which rules guard it? → A: the existing policy `policies/auth` gains GR-AUTH-004 (deny by
  default: every `/v1` operation declares the role `<Object>.<Role>` it requires), GR-AUTH-005
  (production accepts only allowlisted issuers; a local profile refuses to start in
  `production`) and GR-AUTH-006 (no provider SDK and no provider claim name outside a
  profile), each with a check.
- Q: Introspection and the compatibility matrix? → A: out of this part: only `token_mode: jwt`;
  introspection and the Entra ID / PingFederate matrix runbook move to US-27; the Entra ID and
  PingFederate values of the profiles are marked unconfirmed (no tenant to verify them yet).
- Q: Development without a token? → A: no switch turns authentication off; a script fetches a
  token for a persona from the local issuer; tests use the in-process issuer.
- Q: Issues? → A: #201 stays the umbrella; #303 is this part (roadmap US-15), #304 part b
  (US-27), #305 part c (US-28).
- Q: How do application tokens (client credentials, no `scp` in Entra ID) map onto
  `<Object>.<Role>`? → A: a permission is always a role `<Object>.<Role>` from the profile's
  roles claim, for user and application tokens alike (Entra ID: app roles in `roles`); role
  names are noun forms (`Report.Writer`, `Report.Reader`, `Item.Author`) – the core convention;
  `scp` / `scope` only narrow a delegated token and never replace a role; an `oauth2`
  client-credentials scheme in the canon lists role names as its scopes. Written in GR-AUTH-004
  and `af-fastapi`; ADR-0045 is unchanged.
- Q: What happens to products created before this feature, whose extension point is the
  v0.2.0 stub in their own file? → A: the first sync that carries the managed module takes the
  file over when its content equals the v0.2.0 template stub; otherwise it reports a conflict
  as for a managed file changed by hand. A note in the product-sync runbook and a test;
  report-service is the first such product.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product's API accepts only valid tokens from its identity provider (Priority: P1)

A developer creates a product with stack `fastapi` (or syncs an existing one). Without writing
authentication code, every `/v1` operation answers 401 to a request without a token, with an
expired, foreign-issuer, foreign-audience or badly signed token, and passes a valid token's
caller on as a principal with a subject and roles.

**Why this priority**: today's extension point refuses every request; no product can serve a
caller. The report-service pilot needs exactly this for its client-credentials callers.

**Independent Test**: a fresh product's tests issue tokens from the in-process issuer and call
a `/v1` operation: a valid token passes, each negative answers 401 as a problem.

**Acceptance Scenarios**:

1. **Given** a product configured with the `local-entra` profile, **When** a caller sends a
   valid token with the required role, **Then** the operation runs and sees the caller's
   subject and roles.
2. **Given** the same product, **When** the token's issuer, audience, expiry, not-before,
   algorithm or signature is wrong, or the key id is unknown to the issuer, **Then** the
   answer is 401 with a problem body and `WWW-Authenticate: Bearer`, and the reason is logged
   without the token.
3. **Given** the issuer rotates its signing key, **When** a token signed with the new key
   arrives, **Then** it is accepted after one refetch of the key set, without a restart.

---

### User Story 2 - Roles per endpoint and per-object rules (Priority: P1)

A developer declares on each `/v1` operation the role it requires, named `<Object>.<Role>`
(for example `Item.Reader`, `Item.Author`), and writes the product's per-object rules
(ownership, state) in one `authorize(principal, action, resource)` function covered by unit
tests.

**Why this priority**: authorisation where the data is (ADR-0045, OWASP API1); deny by
default keeps a forgotten endpoint closed.

**Independent Test**: the golden slice requires roles on its operations and one per-object
rule; tests show 403 without the role and 403 when `authorize()` refuses.

**Acceptance Scenarios**:

1. **Given** a valid token without the required role, **When** the operation is called,
   **Then** the answer is 403 as a problem.
2. **Given** a `/v1` operation that declares no role, **When** the product's checks run,
   **Then** they fail naming GR-AUTH-004.
3. **Given** a principal with the role, **When** `authorize()` refuses the object, **Then**
   the answer is 403 and no data of the object is returned.

---

### User Story 3 - Local development against a local issuer (Priority: P2)

A developer starts the backend's compose services and gets a token for a persona
(technologist, reviewer, viewer, a service client) from the local issuer with one command,
then calls the API with it.

**Why this priority**: the module must be testable without Entra ID or PingFederate (ADR-0045),
and there is no switch that turns authentication off.

**Independent Test**: the smoke starts the local issuer, fetches a persona's token with the
script and calls a `/v1` operation with it successfully.

**Acceptance Scenarios**:

1. **Given** the compose services are up, **When** the developer runs the token script for a
   persona, **Then** it prints an access token whose roles are the persona's.
2. **Given** `ENVIRONMENT=production` and a local profile, **When** the service starts,
   **Then** it refuses to start naming GR-AUTH-005.

---

### User Story 4 - Rules guard the module in every product (Priority: P2)

Core's policy `auth` gains rules GR-AUTH-004 to GR-AUTH-006, each with a check in the product's
rule tests (GR-AUTH-005 lives in managed code only, so product code cannot break it and it has no
golden mutation); `af-fastapi` tells an agent how to declare roles and write `authorize()`.

**Why this priority**: security rules are policies with checks (ADR-0016, ADR-0058).

**Independent Test**: the golden slice's mutations (an operation without a role, a provider
claim name outside a profile) each fail the check that names their rule; the rule tests refuse a
production configuration with a local issuer.

**Acceptance Scenarios**:

1. **Given** application code that reads `oid` or imports a provider SDK, **When** the rule
   tests run, **Then** they fail naming GR-AUTH-006.
2. **Given** must-coverage runs, **When** the new rules are listed, **Then** each has a check
   citing its ID.

### Edge Cases

- The issuer's key set is unreachable at start or at a key refetch: requests with an unknown
  key answer 401 (never 500, never accepted); the service starts and keeps retrying; refetches
  are rate-limited so a flood of unknown key ids cannot hammer the issuer.
- A token with `alg: none` or a symmetric algorithm, or with a key id of a different key type:
  refused.
- Clock skew between issuer and service: a bounded tolerance (60 s by default) on `exp` and
  `nbf`.
- Roles claim missing, empty or of the wrong shape: the principal has no roles (403 on every
  role check), never an error.
- Roles are never read from a groups claim (ADR-0045).
- A token is never logged, also not in an error.
- Application tokens (client credentials) carry no scopes in Entra ID: their permission is the
  role `<Object>.<Role>` in the roles claim, as for a user; a token with scopes but without the
  role answers 403.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The stack MUST validate a bearer access token locally: signature against the
  issuer's published key set, issuer equal to the configured one, the configured audience,
  expiry and not-before with a bounded skew, an asymmetric algorithm from the profile's
  allowlist.
- **FR-002**: The stack MUST cache the issuer's key set and refetch it when a token names an
  unknown key id, at most once per a minimum interval, without blocking other requests.
- **FR-003**: The stack MUST describe each identity provider as a profile (`entra`, `ping`,
  `local-entra`, `local-ping`): the claim paths of subject, roles and scopes and the allowed
  algorithms; values not yet confirmed on a real tenant are marked so in the profile.
- **FR-004**: The service MUST read the profile, issuer and audience from the environment and
  refuse to start when they are missing or inconsistent (an unknown profile, a local profile
  in `production`, a production issuer not on the profile's allowlist).
- **FR-005**: A valid token MUST become a principal with a subject, roles, scopes, and the
  calling client when the profile has one; provider claim names appear only in the profiles.
- **FR-006**: Every `/v1` operation MUST declare the role `<Object>.<Role>` it requires;
  a request without it answers 403; an operation without a declared role fails the product's
  checks (deny by default).
- **FR-007**: The product MUST have one `authorize(principal, action, resource)` function for
  per-object rules, refusing by default, with unit tests; a refusal answers 403.
- **FR-008**: 401 and 403 answers MUST be problems (RFC 9457, as the stack's other errors) and
  a 401 carries `WWW-Authenticate: Bearer`; the reason is logged without the token.
- **FR-009**: The managed compose file MUST offer a local issuer pinned by digest, with issuers
  `local-entra` and `local-ping`, the personas technologist, reviewer, viewer and a service
  client, each with roles in its profile's claim shape, and a healthcheck.
- **FR-010**: A script MUST fetch a persona's access token from the local issuer.
- **FR-011**: The stack's tests MUST include an in-process issuer and the negatives of FR-001
  and FR-002 without Docker, and one smoke step against the local issuer.
- **FR-012**: The core part of the module MUST be a managed file set of the stack, refreshed by
  product sync; the product's `authorize()` lives in a template file. Product sync MUST take
  over a product's extension-point file when its content equals the v0.2.0 template stub and
  report a conflict otherwise; the product-sync runbook says so.
- **FR-016**: Role names MUST follow `<Object>.<Role>` in noun form (`Report.Writer`,
  `Report.Reader`); a role comes only from the profile's roles claim, for user and application
  tokens; scopes never grant a role; an `oauth2` client-credentials scheme of the canon lists
  role names as its scopes.
- **FR-013**: Policy `auth` MUST gain GR-AUTH-004, GR-AUTH-005 and GR-AUTH-006, each with a
  check in the stack's rule tests, and `af-fastapi` MUST describe declaring roles and writing
  `authorize()`.
- **FR-014**: The golden slice MUST require roles on its operations, hold one per-object rule
  and add a mutation, failing the check naming it, per new rule that product code can break
  (GR-AUTH-004, GR-AUTH-006; GR-AUTH-005 is managed code, checked by its rule tests).
- **FR-015**: No switch MAY turn authentication off in any environment.

### Key Entities

- **IdP profile**: one identity provider's shape: id, claim paths (subject, roles, scopes,
  client), allowed algorithms, whether it is local, which values are unconfirmed.
- **Principal**: the authenticated caller: subject, roles, scopes, client, issuer.
- **Persona**: a local test identity with roles: technologist, reviewer, viewer, service client.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product created by `factory init --stack fastapi` passes its smoke and the
  golden slice with the module, the local issuer and the new rules, with no product code
  written for authentication.
- **SC-002**: Every negative case of FR-001 and FR-002 (at least 8) is a test that answers 401.
- **SC-003**: Each of GR-AUTH-004, GR-AUTH-005 and GR-AUTH-006 has a check citing its ID;
  GR-AUTH-004 and GR-AUTH-006, which product code can break, each have a golden mutation that
  fails their check.
- **SC-004**: A developer gets a persona's token and makes an authorised call within one
  minute of starting the compose services.

## Assumptions

- The local issuer image is pulled once per CI run; its start fits the smoke's existing time.
- Entra ID tokens are v2 (`iss` ends with `/v2.0`); v1 tokens are out of scope.
- RS256 is the default algorithm; ES256 is allowed where a profile says so.
- The report-service pilot takes this part with the v0.3.0 product sync.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #303 | 2026-12-07 | scope of this part |
| #201 | 2026-12-07, comment of the split | the umbrella, research summary, out-of-scope parts |
| ADR-0045 | accepted 2026-12-02 | architecture: profiles, local validation, roles `<Object>.<Role>`, `authorize()`, local server |
| ADR-0047 | accepted | the authentication extension point of the backend contract |
| ADR-0048 | accepted | Python first, operation names reusable later |
| ADR-0049 | accepted | outbound modes left to US-27; GR-AUTH-001..003 |
| ADR-0016, ADR-0058 | accepted | rules as policies with checks, must-coverage |
| ADR-0013, ADR-0021, ADR-0064 | accepted | managed files and product sync |
| US-15, US-27, US-28 | `docs/roadmap.md`, E4 #277 | the split and order |
