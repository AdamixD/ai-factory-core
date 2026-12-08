# Feature Specification: Service-to-service authentication (US-27, US-15b)

**Feature Branch**: `feat/304-service-to-service-auth`

**Created**: 2026-12-08

**Status**: Draft

**Input**: User description: "Issue #304, type feat (User Story US-27, part b of umbrella US-15 #201): service-to-service authentication in the fastapi stack. Grounded input from feature grilling 2026-12-08 (maintainer via the coordinator session)."

A product's backend calls the services it depends on with tokens from the identity provider
instead of shared secrets: without a user through client credentials, with a user through a
delegated (exchanged) token, never by forwarding the token it received (ADR-0045, ADR-0049).
An API can also accept reference tokens by introspection. The product declares what it needs
from the identity provider in one manifest, and a runbook checks the module against a real
Entra ID tenant and PingFederate staging before a release.

## Clarifications

### Session 2026-12-08 (feature grilling; the maintainer through the coordinating session)

Facts checked before the round: Authlib 1.9.11 (BSD-3-Clause, 2026-12-02) speaks `httpx2`; the
pinned local issuer (navikt/mock-oauth2-server 7.0.2) accepts a `private_key_jwt` assertion
without verifying its signature, audience or expiry, supports token exchange, on-behalf-of and
introspection of its own JWTs, issues no opaque tokens and has no mTLS; the template's
`app/core/upstream.py` is copied once at init, so a product created before this feature gets
nothing of it by sync.

- Q: How do the OIDC modes and introspection reach products, also those created before? → A:
  a new managed module `app/core/oidc_client.py` (client credentials, delegated exchange with a
  token cache, introspection); `app/core/upstream.py` becomes managed and adopts the content of
  its v0.2.x template (`7a31bfe9…`) and of the current develop template (`26045ec3…`), so
  report-service gets the modes by product sync; a product that changed its copy gets a sync
  conflict.
- Q: How does a delegated call get the user's token? → A: `upstream.client(name,
  on_behalf_of=principal)`; the principal carries the inbound token without showing it in a
  `repr` or comparisons; only the exchange reads it; the factory refuses a delegated upstream
  without a principal and never sends the received token on.
- Q: Where is the delegation mechanism? → A: a `delegation` field of the IdP profile: `entra`
  and `local-entra` use on-behalf-of, `ping` and `local-ping` token exchange (RFC 8693); the
  `entra` and `ping` values stay unconfirmed until the matrix. One identity provider per service
  now; the mode stays per upstream in `contracts/upstreams.yaml`. Limitation with a revisit
  trigger: a product with OIDC upstreams in two identity providers needs a new ADR, which also
  gives it a client identity per provider.
- Q: Are exchanged and client-credentials tokens cached? → A: yes, behind a cache interface
  (a protocol) whose default implementation is an in-process LRU of 1024 entries, an entry valid
  until its expiry minus 60 s, never logged or persisted; a shared implementation (Redis) can be
  plugged in later. Revisit trigger: a product with many replicas and many delegated calls.
- Q: What is the service's identity at the identity provider? → A: one client per service with
  `private_key_jwt`: `OIDC_CLIENT_ID`, `OIDC_CLIENT_KEY` (the private key, a secret) and
  `OIDC_CLIENT_KEY_ID`; an OIDC upstream's entry holds only `audience` and `scope`; the list's
  schema no longer accepts `client-id` or `client-secret`.
- Q: mTLS? → A: deferred to a roadmap item after the compatibility matrix (ADR-0045 allows
  `private_key_jwt` or mTLS; both providers accept `private_key_jwt`).
- Q: Does PingFederate support token exchange and mTLS for our setup? → A: token exchange is
  implemented for `ping` and marked unconfirmed; a runbook step confirms it on staging; if it is
  missing, a new ADR amends ADR-0045.
- Q: Introspection and reference tokens? → A: `OIDC_TOKEN_MODE=jwt|introspection` (default
  `jwt`), refused at start for a profile without an introspection endpoint (`entra`,
  `local-entra`); the endpoint comes from discovery; the API authenticates with its client
  identity; a result is cached at most 30 s and never past the token's expiry. The in-process
  test issuer issues opaque reference tokens and serves introspection; no extra container in
  products.
- Q: How is `private_key_jwt` verified in tests? → A: in products the in-process issuer verifies
  the assertion (signature, audience, expiry, `jti` replay) with negative tests; core CI also gets
  a separate interoperability job (a new workflow file, not `ci.yml`) against Keycloak in a
  container, pinned by digest at a version with standard token exchange, testing `private_key_jwt`,
  token exchange and introspection against a real identity provider (later mTLS). Products do
  not get Keycloak.
- Q: File and format of the IdP manifest? → A: `contracts/idp.yaml` in the product root
  (`schema: 1`) with a managed schema `stacks/common/managed/idp.schema.json`: the application
  and its audience, roles with their members (users, applications), delegated scopes, redirect
  URIs (empty until US-28) and the service's client; the services it calls are the OIDC
  upstreams of `contracts/upstreams.yaml`, not repeated. A managed `fastapi` test checks it.
- Q: New rules? → A: GR-AUTH-007 MUST (an upstream in the identity provider gets a token issued
  for its audience; a received token is never forwarded) and GR-AUTH-008 MUST (the service
  authenticates to the identity provider with `private_key_jwt`, never a client secret), each
  with a check.
- Q: Compatibility matrix? → A: a runbook `docs/runbooks/idp-compatibility-matrix.md` and a
  managed test `tests/test_oidc_matrix.py`, skipped unless `OIDC_MATRIX=1`, running the same
  flows against a real tenant before a product's release; its results fill the profile fields.
- Q: Where does the matrix runbook live? → A: in each product, as a managed file of stack
  `fastapi` (`docs/runbooks/idp-compatibility-matrix.md`), because product teams run it; core's
  Keycloak job stays core-only (the maintainer through the coordinating session, 2026-12-08, after
  the pull request opened).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A job calls another service without a user (Priority: P1)

A developer declares an upstream registered in the identity provider with mode
`oidc-client-credentials`, its audience and scope, and calls it through the upstream factory.
The service obtains a token for that audience with its own client identity, authenticated by a
signed assertion, reuses it until shortly before it expires, and sends it.

**Why this priority**: the report-service pilot consumes client credentials (its FR-04); it is
the acceptance of #304 and the first OIDC mode a product needs.

**Independent Test**: a fresh product's tests call a fake upstream through the factory with the
in-process issuer: the upstream receives a token with its audience, a second call reuses it, and
the issuer has verified the client's assertion.

**Acceptance Scenarios**:

1. **Given** an upstream with `oidc-client-credentials` and the service's client configured,
   **When** application code calls it, **Then** the request carries a bearer token whose
   audience is the upstream's and whose client is the service's.
2. **Given** a cached token, **When** the upstream is called again before the token nears its
   expiry, **Then** no new token is requested.
3. **Given** a client assertion with a wrong signature, audience or expiry, or a replayed
   identifier, **When** the in-process issuer receives it, **Then** it refuses the request and the
   call fails without reaching the upstream.
4. **Given** the client identity is not configured, **When** the client is built, **Then** it
   fails naming the missing variable, never a value.

---

### User Story 2 - A user's request is passed to another service on the user's behalf (Priority: P1)

An endpoint serving a user calls a service that must authorise the same user. The developer
passes the principal to the factory; the service exchanges the user's token for one issued to
the callee's audience (on-behalf-of in Entra ID, token exchange in PingFederate) and caches it
per user and upstream.

**Why this priority**: ADR-0045 forbids forwarding a received token; without delegation a
product either forwards (insecure) or loses the user in the callee's audit.

**Independent Test**: tests with the in-process issuer under both local profiles: the fake
upstream receives a token for its audience naming the user, different from the inbound token,
and a second call for the same user reuses it.

**Acceptance Scenarios**:

1. **Given** an upstream with `oidc-delegated` and a principal from a validated token, **When**
   the endpoint calls it, **Then** the upstream receives a token issued for its audience with the
   user as the subject, never the inbound token.
2. **Given** profile `local-entra`, **When** the exchange runs, **Then** it uses on-behalf-of;
   **Given** `local-ping`, **Then** it uses token exchange (RFC 8693).
3. **Given** a delegated upstream, **When** application code builds its client without a
   principal, **Then** the factory refuses.
4. **Given** two users, **When** each calls the upstream, **Then** each gets their own exchanged
   token; neither is served the other's.

---

### User Story 3 - An API accepts reference tokens by introspection (Priority: P2)

An operator of a product whose PingFederate issues reference tokens sets the token mode to
introspection; the API asks the identity provider whether each token is active, with its own
client identity, and maps the answer to the same principal as a validated JWT.

**Why this priority**: ADR-0045 makes introspection an optional profile mode; PingFederate may
issue reference tokens per access token manager.

**Independent Test**: tests with the in-process issuer issuing opaque tokens: an active token
passes with its roles, an inactive or unknown one answers 401, a result is reused within its
cache time.

**Acceptance Scenarios**:

1. **Given** `OIDC_TOKEN_MODE=introspection` with profile `local-ping`, **When** a request
   carries an active reference token, **Then** the operation runs with the principal's subject
   and roles.
2. **Given** the same configuration, **When** the token is inactive, expired, for another
   audience or the endpoint is unreachable, **Then** the answer is 401 (never 500, never
   accepted).
3. **Given** profile `entra` or `local-entra`, **When** the service starts with
   `OIDC_TOKEN_MODE=introspection`, **Then** it refuses to start naming the reason.

---

### User Story 4 - The product declares what it needs from the identity provider (Priority: P2)

A developer keeps `contracts/idp.yaml`: the application, its roles and who holds them, the
delegated scopes, redirect URIs and the service's client. The identity team applies it in Entra
ID or PingFederate; the product's checks keep it consistent with the code.

**Why this priority**: ADR-0045 and ADR-0049 require one declaration the identity team and
reviewers can read; without a check it drifts from the roles the code requires.

**Independent Test**: the product's tests fail when a role required by an operation is missing
from the manifest, when the manifest breaks its schema, or when an OIDC upstream has no audience.

**Acceptance Scenarios**:

1. **Given** an operation that requires `Report.Writer`, **When** the manifest does not list it,
   **Then** the tests fail naming the role and the manifest.
2. **Given** a manifest with a client secret or an unknown field, **When** the tests run, **Then**
   they fail naming the schema.

---

### User Story 5 - Rules and the compatibility matrix guard the module (Priority: P3)

Core's policy `auth` gains GR-AUTH-007 and GR-AUTH-008 with checks; `af-fastapi` tells an agent
how to call upstreams with each mode; a runbook and an opt-in test check the module against an
Entra ID test tenant and PingFederate staging; core CI checks the client flows against a second,
real identity provider.

**Why this priority**: security rules are policies with checks (ADR-0016, ADR-0058); differences
between providers belong in the profile, found before a release (ADR-0045).

**Independent Test**: the rule tests fail on fixtures that read the inbound token outside the
module or configure a client secret; the interoperability job passes against the pinned image.

**Acceptance Scenarios**:

1. **Given** application code that reads the inbound `Authorization` header or the principal's
   token, **When** the rule tests run, **Then** they fail naming GR-AUTH-007.
2. **Given** an upstream entry with a client secret, **When** the list is checked, **Then** it
   fails naming GR-AUTH-008.
3. **Given** a configured tenant and `OIDC_MATRIX=1`, **When** the matrix test runs, **Then** it
   reports per flow whether the provider passed, and the runbook says which profile field each
   result confirms.

### Edge Cases

- The token endpoint is unreachable or answers an error: the upstream call fails with an error
  naming the upstream and the identity provider's error code, never the assertion or a token;
  nothing is cached.
- A cached token near its expiry (within 60 s) is never sent; a new one is requested.
- An exchanged token is cached per (upstream, inbound token): a token of another user or another
  session never matches; the key holds a digest, never the token.
- Two concurrent calls with an empty cache may both request a token; both succeed (no lock is
  required for correctness).
- The identity provider's answer lacks `expires_in`: the token is used once and not cached.
- Introspection answers `active: true` without `exp`, with another audience or another issuer:
  refused.
- A reference token is never logged, also not in the introspection error.
- `OIDC_CLIENT_KEY` is not a valid private key: the client fails at build time naming the
  variable.
- An upstream in the identity provider with no `audience`: refused by the list's schema and by
  the factory.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The upstream factory MUST build a client for an `oidc-client-credentials` upstream
  that obtains an access token for the upstream's audience and scope with the service's client
  identity, authenticated by a signed client assertion (`private_key_jwt`, RFC 7523), and sends
  it as a bearer token.
- **FR-002**: The upstream factory MUST build a client for an `oidc-delegated` upstream only with
  a principal from a validated inbound token, and send a token obtained by the profile's
  delegation mechanism (on-behalf-of for `entra` / `local-entra`, token exchange RFC 8693 for
  `ping` / `local-ping`) for the upstream's audience; it MUST never send the inbound token.
- **FR-003**: Tokens obtained by FR-001 and FR-002 MUST be cached behind a cache interface, by
  default in process memory with a bounded number of entries, each valid until its expiry minus
  60 s; a delegated entry is keyed by the upstream and a digest of the inbound token; tokens
  never reach a log.
- **FR-004**: The service's client identity MUST be one client per service, configured by
  `OIDC_CLIENT_ID`, `OIDC_CLIENT_KEY` (secret) and `OIDC_CLIENT_KEY_ID`; a missing or invalid value
  fails the client's build naming the variable.
- **FR-005**: The IdP profile MUST name its delegation mechanism and whether it offers
  introspection; values not yet confirmed on a real tenant are marked unconfirmed.
- **FR-006**: The API MUST accept `OIDC_TOKEN_MODE=introspection` for a profile that offers
  introspection and refuse to start with it otherwise; in that mode a token is valid only when
  the identity provider answers it active, with the configured issuer and audience and an expiry
  in the future; the answer becomes the same principal as a JWT; results are cached at most 30 s
  and never past the token's expiry.
- **FR-007**: The list of upstreams MUST require `audience` for an OIDC upstream and MUST NOT
  accept `client-id` or `client-secret`.
- **FR-008**: A product MUST be able to declare `contracts/idp.yaml` (schema 1, managed schema):
  application and audience, roles with members, delegated scopes, redirect URIs and its client;
  a managed test MUST fail when the manifest breaks its schema, when a role the API requires is
  missing from it, or when an OIDC upstream has no audience.
- **FR-009**: The in-process test issuer MUST verify client assertions (signature against the
  registered key, audience, expiry, replayed identifier), serve client credentials, on-behalf-of,
  token exchange, opaque reference tokens and introspection, so that every mode has unit and
  negative tests without Docker.
- **FR-010**: The stack's smoke MUST obtain a token from the local issuer once per OIDC mode with
  the service's client authenticated by `private_key_jwt`.
- **FR-011**: `app/core/upstream.py` and the new client module MUST be managed files of the stack,
  `upstream.py` adopting its earlier template contents, so existing products get the modes by
  product sync.
- **FR-012**: Policy `auth` MUST gain GR-AUTH-007 and GR-AUTH-008 (MUST), each with a check in the
  stack's rule tests or the list's schema, and `af-fastapi` MUST describe the OIDC modes, the
  manifest and the token mode.
- **FR-013**: Core CI MUST run an interoperability job in its own workflow file against a
  pinned Keycloak, checking `private_key_jwt` client credentials, token exchange and
  introspection with the stack's client module.
- **FR-014**: A runbook managed into every product with stack `fastapi` MUST describe the
  compatibility matrix for an Entra ID test tenant and PingFederate staging, and a managed opt-in test (`OIDC_MATRIX=1`) MUST run the module's flows
  against a configured real provider.
- **FR-015**: The golden slice MUST call one `oidc-client-credentials` upstream through the
  factory, tested against a fake upstream and the in-process issuer.

### Key Entities

- **Client identity**: the service's one client at the identity provider: client id, private key,
  key id; used for client credentials, delegation and introspection.
- **Token cache**: an interface with get and put by key and expiry; the default in-process LRU.
- **IdP profile** (extended): adds the delegation mechanism and whether introspection is offered.
- **IdP manifest**: `contracts/idp.yaml`: application, audience, roles (name, description,
  members), scopes, redirect URIs, client (id, authentication, key id).
- **Upstream entry** (changed): an OIDC upstream holds `audience` and `scope`, no client secrets.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product created by `factory init --stack fastapi` calls an upstream with client
  credentials and with a delegated token against the local issuer in its smoke, with no
  authentication code of its own.
- **SC-002**: Every negative case of the client assertion (at least 4) and of introspection (at
  least 4) is a test that refuses.
- **SC-003**: A second call to the same upstream within a token's lifetime makes no request to the
  identity provider.
- **SC-004**: GR-AUTH-007 and GR-AUTH-008 each have a check citing their ID; must-coverage passes.
- **SC-005**: Core's interoperability job passes against the pinned Keycloak.
- **SC-006**: The matrix runbook exists, and the profiles still mark every Entra ID and PingFederate
  value not confirmed on a real tenant.

## Assumptions

- One identity provider per service (see Clarifications); upstreams in two providers are out of
  scope.
- The service's private key reaches it as an environment variable or a secret store mapped to one
  (US-26 deploys it); key rotation is the identity team's step: a new key id is published, then
  the variable changes.
- RS256 signs client assertions.
- report-service takes this feature with the v0.3.0 product sync; its `upstream.py` equals one of
  the adopted template contents.
- Out of scope: mTLS (a roadmap item after the matrix), the BFF session and redirect URI use
  (US-28), a shared token cache, a stack-independent CI check of the manifest (after #332),
  machine authentication of consumers outside the identity provider (ADR-0049).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #304 | 2026-12-08 | scope, open questions |
| #201 | 2026-12-07 | the umbrella, research of candidates and provider differences |
| ADR-0045 | accepted 2026-12-02 | delegated calls, client credentials, introspection mode, manifest, matrix |
| ADR-0049 | accepted 2026-12-04 | outbound modes, the list of upstreams, the factory, candidate rules |
| ADR-0047 | accepted | backend contract extension points |
| ADR-0048 | accepted | Python first, contract reusable by `node` |
| ADR-0016, ADR-0058 | accepted | rules with checks, must-coverage |
| ADR-0013, ADR-0021, ADR-0064 | accepted | managed files, `adopts:`, product sync |
| FR-40 | implemented | the upstream factory and GR-AUTH-001..003 this extends |
| US-15, US-27 | `docs/roadmap.md`, E4 #277 | the split; US-23 dropped from After (maintainer 2026-12-08) |
| specs/303-oidc-resource-server | merged #310 | the resource server, profiles, in-process and local issuers |
| https://pypi.org/project/Authlib/1.9.11/ | 2026-12-02, BSD-3-Clause | OIDC client library with `httpx2` |
| https://github.com/navikt/mock-oauth2-server | 7.0.2, probed 2026-12-08 | what the local issuer verifies |
