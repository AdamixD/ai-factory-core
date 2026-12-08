# Feature Specification: ADR and FR register – requirement statuses, CR-011, T-38's records and core's product description

**Feature Branch**: `chore/361-adr-fr-register`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #361 (type Task, roadmap T-37, epic E4 #277). T-24 (#354, merged in #358) added
the status checks and the rule that a row accepted while its implementation is on `develop`
becomes `implemented` in the accepting pull request; its register part (D-8 statuses, the FR-03 /
FR-10 change requests, D-9 core `docs/product.md`) was split off as T-37 at the maintainer's
feature grilling. T-38 (#355, merged in #359) added ADR-0072, CR-012, FR-46 and GR-GIT-007 as
`proposed`; the coordinator folded their acceptance into T-37 because it changes the same rows.

## Clarifications

### Session 2026-12-08 (maintainer, feature grilling of #354, relayed by the coordinating session)

- Q (D3, rule merged in #358): May a row whose implementation is already on `develop` go
  `accepted` → `implemented` in the pull request that records the acceptance? → A: yes, citing the
  spec and the merged pull request.
- Q (D4): The statuses of the `proposed` rows? → A: "tak dla wszystkich" (yes for all): FR-02,
  FR-04, FR-05, FR-06, FR-07, FR-12, FR-35, FR-36, FR-39, FR-40 and NFR-11 accepted and
  implemented; FR-37 and FR-38 accepted only (their work is in E7); FR-03 → a change request that
  narrows it to Claude Code today, with GitHub Copilot as the E6 item; FR-10 → a change request:
  decisions live in the repository (ADR, register, spec), the handoff stays outside it
  (`af-handoff` does not commit). Each piece of evidence is re-verified on `develop`.
- Q: IDs? → A (coordinator): FR-44 and FR-45 for the replacement rows of FR-03 and FR-10, CR-011
  for one change request covering both.
- Q (D5): Core's product description? → A: option B – rewrite `docs/product.md` in the product
  format of T-22 (at most one page: problem, users, North Star, goals G-n, scope, non-goals,
  constraints; no feature list), with the hosting non-goal of #332 R3-7: core hosts no product
  environment; deployment to Azure is US-31 in E7.
- Q (T-38's records): Accept ADR-0072, CR-012, FR-46 and GR-GIT-007? → A: "Accepted wszystkie
  (Recommended)"; FR-43 becomes `deprecated (→ FR-46)` and its citations move to FR-46, text only,
  as #351 did for FR-30.

### Session 2026-12-08 (maintainer, cards in the coordinator session for #361)

- Q1: Core's North Star? → A: "A: miara powtarzalna (Recommended)" – the share of product features
  merged through the agent-guided path with every gate passed and no manual process fix, per core
  release, with the drafted inputs.
- Q1b: Goals, non-goals, constraints and users? → A: "Tak, jak w projekcie (Recommended)" – G-1 to
  G-6 and the rest as drafted.
- Q2: CR-011, FR-44 and FR-45 as drafted, both accepted and implemented; E6's FR column `–` with
  a note? → A: "Tak (Recommended)".
- Q: FR-06 says "fail analyze"; #358 fails CI `Document IDs` on an unknown ID in a spec's
  `## Sources` table – implemented anyway? → A: "Tak, implemented (Recommended)"; the nuance is
  recorded in the pull request's Decisions.
- Q: Mark T-24 (#358) and T-38 (#359) `done` in this pull request? → A: yes (coordinator).

### Session 2026-12-08 (maintainer, in the session of #361)

- Q (card listing every status change of this pull request, CR-007 included): Confirm? → A: "Yes,
  all (Recommended)".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The register says what is decided and what is built (Priority: P1)

The maintainer or an agent asks the router for pending decisions, or reads a requirement's status.

**Why this priority**: the router lists every `proposed` row as a decision waiting for the
maintainer (ADR-0069); fifteen rows were decided on 2026-12-08 and most of them are built.

**Independent Test**: `factory_status.py --json` and `check_doc_ids.py`.

**Acceptance Scenarios**:

1. **Given** the register, **When** it is read, **Then** FR-02, FR-04, FR-05, FR-06, FR-07, FR-12,
   FR-35, FR-36, FR-39, FR-40 and NFR-11 are `implemented`, FR-37 and FR-38 are `accepted`, and
   each `implemented` row's evidence (spec directory and merged pull request) exists on `develop`.
2. **Given** the repository, **When** the router runs, **Then** its pending decisions list none of
   the rows above, nor FR-03, FR-10, FR-43, FR-44, FR-45, FR-46, CR-011, CR-012 or ADR-0072.

### User Story 2 - FR-03 and FR-10 say what core does today (Priority: P1)

A reader looks up the instruction generator or the persistence of session decisions.

**Why this priority**: FR-03 promises identical Claude Code and Copilot output, which core does not
produce yet; FR-10 puts the handoff in the repository, which `af-handoff` deliberately does not do.

**Independent Test**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py`.

**Acceptance Scenarios**:

1. **Given** `changes.md`, **When** it is read, **Then** CR-011 (`change`, FR-03 → FR-44,
   FR-10 → FR-45) is `accepted`, FR-03 is `deprecated (→ FR-44)` and FR-10 `deprecated (→ FR-45)`.
2. **Given** the files outside `docs/` and `specs/` and the roadmap, **When** the checks run,
   **Then** none cites FR-03 or FR-10 as core's requirement.

### User Story 3 - T-38's records are accepted (Priority: P1)

**Why this priority**: the maintainer accepted them; FR-43 is replaced by FR-46.

**Independent Test**: `check_doc_ids.py`, `test_deprecated_citations.py`.

**Acceptance Scenarios**:

1. **Given** the ADRs and the registers, **When** they are read, **Then** ADR-0072 (file and
   index), CR-012 and FR-46 are `accepted` and FR-43 is `deprecated (→ FR-46)`.
2. **Given** the files outside `docs/` and `specs/`, **When** the deprecated-citations test runs,
   **Then** none cites FR-43.

### User Story 4 - Core has a one-page why (Priority: P2)

A new contributor or an agent reads `docs/product.md` to learn why core exists before reading the
register.

**Why this priority**: every product has this page (T-22); core's is a feature list in an older
shape.

**Independent Test**: read `docs/product.md` against `skills/af-grilling/references/product-format.md`.

**Acceptance Scenarios**:

1. **Given** `docs/product.md`, **When** it is read, **Then** it has every section of the product
   format, numbered goals `G-n`, the North Star with its inputs, the hosting non-goal, no feature
   list, and fits one page.

### Edge Cases

- `docs/` and `specs/` keep FR-03, FR-10 and FR-43 where they record history; the living
  descriptions (`docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md`, roadmap FR columns) cite
  the replacement.
- E6 (GitHub Copilot target) cites FR-03 today; CI `Roadmap` rejects a deprecated requirement, and
  FR-44 covers Claude Code only.
- Example IDs in fixtures and product-facing references (`FR-03` in a fixture) are a product's own
  IDs, not citations of core; they stay. The issue forms suggest a current ID: core's forms and the
  product template's are kept equal by a test, so both change.
- GR-GIT-007 has no status field of its own: ADR-0072 records it, so accepting the ADR accepts it.
- FR-46 is set `implemented` (implementation merged in #359, spec 355); FR-44 and FR-45 too when
  the maintainer accepts their wording (evidence: specs 025, 052, 027).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The register MUST show FR-02, FR-04, FR-05, FR-06, FR-07, FR-12, FR-35, FR-36, FR-39,
  FR-40 and NFR-11 `implemented` and FR-37, FR-38 `accepted`, with CR-007, the change request
  that added FR-37 and FR-38, `accepted`; the pull request description MUST cite each
  `implemented` row's spec directory and merged pull request.
- **FR-002**: `changes.md` MUST have CR-011 (`change`, FR-03 → FR-44, FR-10 → FR-45, issue #361);
  the register MUST have FR-44 and FR-45 appended at the end of the FR table, and FR-03, FR-10
  `deprecated (→ FR-44)`, `deprecated (→ FR-45)`; citations of FR-03 and FR-10 outside `docs/` and
  `specs/` and in the roadmap's FR column MUST name the replacement or be removed.
- **FR-003**: ADR-0072 MUST be `accepted` with decision date 2026-12-08 in its file and index;
  CR-012 and FR-46 `accepted` (FR-46 `implemented`); FR-43 `deprecated (→ FR-46)`; every citation
  of FR-43 outside `docs/` and `specs/` and in the living descriptions of `docs/` MUST name FR-46.
  Only the citation text changes.
- **FR-004**: `docs/product.md` MUST follow the product format with the maintainer's North Star and
  goals, and the hosting non-goal.
- **FR-005**: `docs/roadmap.md` MUST name T-37's issue and state, mark T-38 `done` (#359) and
  T-24 `done` (#358).
- **FR-006**: No status MAY change without the maintainer's confirmation typed in this session.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `check_doc_ids.py`, `check_roadmap.py`, `test_deprecated_citations.py` and
  `factory_sync --check` pass, and every Python, generator and shell suite passes.
- **SC-002**: `factory_status.py --json` lists no pending requirement decision other than rows
  this pull request leaves `proposed` on purpose (none expected).

## Assumptions

- No behaviour changes: statuses, rows, citations, the roadmap and `docs/product.md` only.
- T-29 (`stacks/fastapi/**`, `skills/af-fastapi`, `skills/af-derive-model`) and T-39 run in
  parallel; no FR-43, FR-03 or FR-10 citation of core lies in their files.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #361 | issue, 2026-12-08 | scope |
| #354, #358 | issue and merged pull request (spec 354) | D3 rule, D4–D6 |
| #355, #359 | issue and merged pull request (spec 355) | T-38's records |
| #332 | deferred findings issue, R3-7 | the hosting non-goal |
| ADR-0069, ADR-0072 | `docs/adr/` | pending decisions; the decision accepted |
| CR-007, CR-011, CR-012, FR-03, FR-10, FR-43, FR-44, FR-45, FR-46 | `docs/requirements/` | rows whose status changes or that this change adds |
| FR-02, FR-04, FR-05, FR-06, FR-07, FR-12, FR-35, FR-36, FR-37, FR-38, FR-39, FR-40, NFR-11 | `docs/requirements/requirements.md` | rows whose status changes |
