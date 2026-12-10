# Feature Specification: `fastapi` stack and `af-fastapi` fixes from the closing pilot (#439)

**Feature Branch**: `feat/439-fastapi-pilot-fixes`

**Created**: 2026-12-10

**Status**: Draft

**Input**: Task #439 (roadmap T-56): the closing pilot's findings 1–7 and 18 for core. Seen on core
`v0.3.4` in AdamixD/ai-factory-report-service (RS) and AdamixD/ai-factory-formula-maker (FM). The
managed OIDC smoke test names the template's example personas, so a product with only its own
personas fails it (finding 1). No request field type refuses what Pydantic's lax mode turns into a
date (finding 2). A product's request limit answers gate 3's burst from one token with 429
(finding 3). `af-fastapi` lacks four patterns the pilot paid for: `raiseload()` instead of the
deprecated `noload()` (finding 4), a bulk `update()` bypasses the audit stamp (finding 5), a named
scalar of the canon needs a PEP 695 `type` alias (finding 6), and an invariant rule bound as a
function keeps the canon's field order (finding 7). The `Principal` carries no display name, and
GR-AUTH-006 and GR-AUTH-007 forbid the product to read it from the token (finding 18).

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer on T-56)

- Q: Do the report-service US-04 handoff notes (a PEP 695 `type` alias for a named scalar; the
  invariant rule bound with `field_validator(...)(fn)`) need adding? → A: No: they are findings 6
  and 7 of #439.
- Q: Which branch type carries a Task? → A: `feat/` (`process_rules.ALLOWED_TYPES`: `fix/` takes
  a Bug only); the pull request title is `fix: #439 …`, which `feat/` allows for a Task that fixes
  defects.

### Session 2026-12-10 (feature grilling, round 1: the coordinating session's answers as the product owner's proxy)

- Q1: How does gate 3 meet a product's request limit (finding 3)? → A: A documented override, no
  change to gate 3: `af-fastapi` and the managed conftest's docstring say that the product raises
  its own limit in `tests/contract/overrides.py`. That override lifts the limit only for gate 3's
  client (the application the gate builds), so the product's own test must still prove the limit
  and its 429; without it the limit has no test at all. Rejected: a new subject per gate 3 call,
  which helps only a limit keyed on the subject (not on the client or the address) and breaks
  per-object rules, where a resource created by one subject is a 403 or 404 for the next call.
- Q2: Where does the smoke test take its persona (finding 1)? → A: From the product's
  `idp/local.json`: the token callback whose `issuerId` is the last segment of `OIDC_ISSUER`, and
  in it the first persona, in the order the manifest lists them, whose token carries a role
  `<Object>.<Role>` in the profile's roles claim and whose client is not `OIDC_CLIENT_ID`; a user
  (with a name) before an application. It requires that role (200) and a role no persona holds
  (403); the delegated call uses the same persona. No such persona: the test fails naming the
  manifest's path and the claim it looked for. Rejected: a managed persona `smoke` in
  `local.json`, a template file a product made earlier would never get.
- Q3: How does the `Principal` carry the user's name (finding 18)? → A: `Profile.name = "name"`
  (the OIDC standard claim) for all four profiles, unconfirmed for `entra` and `ping`;
  `Principal.name: str | None`, `None` without a non-empty string claim (client credentials
  included, no detection of them), the last field (a positional construction keeps working) and
  left out of the representation (personal data stays out of logs). The `local-ping` user
  personas get a name; the matrix test asserts `caller.name` and the runbook names `name`; the
  smoke test checks the principal's name against the persona's.
- Q4: `JsonDate` and the golden slice? → A: `JsonDate` accepts only a `YYYY-MM-DD` string or a
  `date` that is not a `datetime` (error type `date_type`, schema `format: date`), tested in the
  managed `test_jsontypes.py` and listed in `af-fastapi`; the golden slice stays unchanged (its
  canon has no date or name field) and is only run. Breaking (ADR-0074): none, all additive;
  `check_breaking.py` decides whether a `Not breaking:` line is needed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The OIDC smoke test passes with the product's own personas (Priority: P1)

A product whose `api/idp/local.json` holds only its own personas (none of the template's
`technologist`, `reviewer`, `viewer`, `service`) runs the managed OIDC smoke test against the
local issuer, and it passes: the test takes a persona and its role from the product's manifest.

**Why this priority**: the test is managed, so a product cannot fix it; RS and FM both had to keep
or rename personas only for it.

**Independent Test**: a product made by `factory init --stack fastapi` whose `idp/local.json`
personas are renamed and given other roles passes `OIDC_SMOKE=1 uv run pytest
tests/test_oidc_smoke.py`.

**Acceptance Scenarios**:

1. **Given** a manifest whose personas are the product's own, **When** the smoke test runs,
   **Then** a token of a persona with a role reaches a route requiring that role (200) and is
   refused on a route requiring a role it does not hold (403).
2. **Given** the same manifest, **When** the delegated call runs, **Then** it uses the same
   persona and the exchanged token names that persona's subject.
3. **Given** a manifest with no persona holding a role for the issuer in use, **When** the smoke
   test runs, **Then** it fails and names the manifest's path, the issuer and the roles claim.

---

### User Story 2 - The signed-in user's name on the `Principal` (Priority: P1)

A product reads the display name of the signed-in user as `principal.name`, never from a claim
or the token.

**Why this priority**: FM US-10 stores who did what by name; without it the product must break
GR-AUTH-006.

**Independent Test**: the managed `tests/test_oidc.py` with the in-process issuer: a token with
the standard claim `name` gives the principal that name; a token without it gives `None`.

**Acceptance Scenarios**:

1. **Given** a user's token with the claim `name`, **When** it is validated (locally or by
   introspection), **Then** `principal.name` is that string.
2. **Given** a client-credentials token or any token without a string `name`, **When** it is
   validated, **Then** `principal.name` is `None`.
3. **Given** a principal with a name, **When** it is printed or logged by its representation,
   **Then** the name does not appear.
4. **Given** the template's local issuer, **When** a token of a user persona is issued, **Then**
   it carries a name in both local profiles; the service persona has none.

---

### User Story 3 - A strict JSON date (Priority: P2)

A request field of the canon's `format: date` refuses a number and a date-time, as the canon does.

**Why this priority**: gate 3's negative data finds the lax forms, and RS wrote its own type.

**Independent Test**: the managed `tests/test_jsontypes.py`.

**Acceptance Scenarios**:

1. **Given** a field typed `JsonDate`, **When** the body holds `"2026-12-10"`, **Then** it is the
   date; **When** it holds a number, a date-time string, a `datetime`, or `null`, **Then** it is a
   422 whose error type is `date_type`.
2. **Given** a model with a `JsonDate` field, **When** its schema is exported, **Then** the field
   is `type: string, format: date`.

---

### User Story 4 - Gate 3 and a product's request limit (Priority: P2)

A product with its own per-consumer request limit runs gate 3 green, and its limit stays proved by
its own test.

**Why this priority**: RS found it at its first limit; every product with NFR-type limits meets it.

**Independent Test**: reading `af-fastapi` and the managed gate 3 conftest; RS's override is the
evidence.

**Acceptance Scenarios**:

1. **Given** a product with a request limit, **When** a developer reads `af-fastapi`, **Then** it
   says how gate 3 meets the limit and where the limit itself is tested.

---

### User Story 5 - `af-fastapi` carries the pilot's patterns (Priority: P3)

An agent writing a product's backend finds in `af-fastapi`: `raiseload()` for a relationship a
query must not load, that a bulk `update()` or `delete()` bypasses the audit stamp, a named scalar
of the canon as a PEP 695 `type` alias, and an invariant rule bound to a field as a function.

**Why this priority**: copy hazards that cost each pilot a review round, not failures of core.

**Independent Test**: reading the skill; no managed file or skill example uses `noload()`.

**Acceptance Scenarios**:

1. **Given** the skill, **When** it is searched for `noload`, **Then** it is named only as the
   deprecated form `raiseload()` replaces.
2. **Given** the sections "Audit columns", "Decimals are strings with a pattern" and "Invariant
   vectors", **When** they are read, **Then** they show findings 5, 6 and 7 with an Incorrect and
   a Correct form.

### Edge Cases

- A manifest persona whose roles claim is a single string, or that has no roles: not chosen.
- A persona whose client is the service's own `OIDC_CLIENT_ID`: not chosen (its token would be
  the service's own).
- A `name` claim that is empty or not a string: `None`.
- A JSON date `"2026-02-30"`: matches the form, refused by the date parser (a 422 too).
- A `date` built by the application itself: accepted; a `datetime` (a subclass of `date`) is not.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The managed `tests/test_oidc_smoke.py` MUST take its persona and role from the
  product's `idp/local.json`, for the token callback of the issuer in use, and MUST NOT name a
  persona or role of the template; it MUST take the personas in the manifest's order, and with no
  usable persona it MUST fail naming the manifest's path and the claim it looked for.
- **FR-002**: `Principal` MUST carry `name: str | None`, read through the profile's name claim
  (the standard `name` for every profile, unconfirmed for `entra` and `ping`), `None` when the
  token has no non-empty string there, and left out of the principal's representation.
- **FR-003**: The template's `idp/local.json` MUST give every user persona of both local profiles
  a name; the matrix test MUST confirm the name claim with a user's token, and the
  compatibility matrix runbook MUST list it.
- **FR-004**: `app.core.jsontypes` MUST offer `JsonDate`, accepting only a `YYYY-MM-DD` string or
  a `date` that is not a `datetime`, refusing everything else with error type `date_type`, and
  exporting `format: date`; `tests/test_jsontypes.py` MUST cover it.
- **FR-005**: `af-fastapi` and the managed gate 3 conftest MUST say that a product raises its own
  request limit for gate 3 in `tests/contract/overrides.py`, that this lifts the limit only for
  gate 3's client, and that the product's own test proves the limit and its 429 (Clarifications Q1).
- **FR-006**: No managed file, template file or `af-fastapi` example MUST use `noload()`;
  `af-fastapi` MUST name `raiseload()`.
- **FR-007**: `af-fastapi` "Audit columns" MUST say that a bulk `update()` or `delete()` bypasses
  the stamp and that a job changes rows through the unit of work.
- **FR-008**: `af-fastapi` MUST show a named scalar of the canon (`components.schemas.<Name>`) as a
  PEP 695 `type` alias beside "Decimals are strings with a pattern".
- **FR-009**: `af-fastapi` "Invariant vectors" MUST show the rule as a function bound with
  `field_validator(...)(fn)` on both the vector's type and the endpoint's schema, not a subclass of
  the invariant's type.
- **FR-010**: `af-fastapi` MUST name `JsonDate` with the other JSON types and `principal.name` in
  "Authentication and roles"; `docs/tech.md` and the stack's sections MUST be updated where they
  list the `Principal`'s fields or the JSON types.

### Key Entities

- **Principal**: the authenticated caller; gains `name`, the user's display name, or `None`.
- **Profile**: one identity provider's claim paths; gains the claim of the display name.
- **Persona**: an entry of the local issuer's manifest: a client id and the claims of its token.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product made from this branch whose `idp/local.json` personas are all its own
  passes the OIDC smoke test.
- **SC-002**: A product reads the user's name with no claim name in its own code; the managed
  rule test GR-AUTH-006 stays green.
- **SC-003**: `JsonDate` refuses each lax form listed in User Story 3 with `date_type`.
- **SC-004**: `af-fastapi` carries findings 3–7; the fastapi template smoke and the golden run
  pass.

## Assumptions

- Core has no request limiter; a product's limit is its own module (RS `app/core/rate_limit.py`).
- The template's `idp/local.json` is a template file (copied once); a product made earlier keeps
  its manifest, so the smoke test cannot rely on a persona core adds later.
- The display name is the standard OIDC claim `name`; Entra ID and PingFederate access tokens are
  expected to carry it for users, to be confirmed by the compatibility matrix.
- The change is additive for products (a new field with a default, a new type, a test reading the
  manifest); no product code changes on sync.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #439 | issue body, 2026-12-09 | findings 1–7 and 18, scope and acceptance |
| AdamixD/ai-factory-report-service#23 | US-02 PR | `JsonDate`, the request limit and its gate 3 override (findings 2, 3) |
| AdamixD/ai-factory-report-service#31 | US-03 PR | `raiseload()`, the purge through the unit of work (findings 4, 5) |
| AdamixD/ai-factory-report-service#41 | US-04 PR | `type Money`, `field_validator("total_value")(fn)` (findings 6, 7) |
| AdamixD/ai-factory-formula-maker#88 | T-11 PR | personas kept only for the smoke test (finding 1) |
| AdamixD/ai-factory-formula-maker#90 | US-10 feature grilling Q1, 2026-12-09 | the user's name on `Principal` (finding 18) |
| ADR-0045 | accepted | OIDC resource server, local issuer, personas in the IdP manifest |
| ADR-0051 | accepted | fixed-precision decimals as strings (the named scalar beside them) |
| ADR-0016, FR-29 | accepted | invariant vectors |
| ADR-0050 | accepted | the contract gates (gate 1 names, gate 3 behaviour) |
| ADR-0074 | accepted | breaking-change signals for the pull request |
