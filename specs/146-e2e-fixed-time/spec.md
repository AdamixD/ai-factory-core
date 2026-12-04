# Feature Specification: A product sets the fixed time of its end-to-end tests

**Feature Branch**: `feat/146-e2e-fixed-time`

**Created**: 2026-12-04

**Status**: Draft

**Input**: Issue #146 (type User Story): Let a product set the e2e fixed time. Grounded input
from `af-grilling` (2026-12-04). Cited: FR-13, FR-24, ADR-0037, ADR-0022.

## Clarifications

### Session 2026-12-04 (maintainer, grilling)

- Q: Where does a product set the fixed time of its end-to-end tests? → A: In a product-owned
  file `web/e2e/clock.ts` that exports the time and is copied once from the template; the
  protected state helper `web/e2e/state.ts` imports it. The `Catalogue` job does not protect it.
- Q: What is the template's default? → A: It stays `2026-01-15T09:00:00Z`; a comment in
  `clock.ts` says to set it after the last event of the product's sample data. No baseline
  changes.
- Q: May a single test still move the clock itself? → A: Yes, no lint rule forbids it; the
  time every test starts at belongs in `clock.ts`, not in a helper of the product.
- Q: Does the change need an ADR? → A: No. The gate of ADR-0037 is unchanged (a fixed clock,
  the axe scan, the baselines); only the source of the time moves. The spec, core
  `docs/tech.md` and the `react` stack sections record it and cite ADR-0037.
- Q: What happens to an invalid value? → A: The value must be an ISO 8601 date and time with
  `Z` or an explicit offset; otherwise the state helper stops the run with an error that names
  `e2e/clock.ts` and the value (like `AF_E2E_PORT`, #142). A time without a zone would depend
  on the machine.
- Q: Who reminds a product to set it? → A: One rule in `af-prototype`
  (`references/build.md`): when the prototype has sample data, `e2e/clock.ts` is set after
  their last event. The `react` stack sections name the file. A template test proves that the
  clock takes the file's value; no new eval.
- Q: Issue type and branch? → A: User Story; `feat/146-e2e-fixed-time`.
- Q: The price in the catalogue showcase ("Related" in #146)? → A: Out of scope; #147.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product runs every end-to-end test at its own date (Priority: P1)

A product's sample data lie in Oct–Dec 2026. Its agent sets the fixed time once, in a file the
product owns, to a moment after the last sample event. Every end-to-end test, with or without a
signed-in person, then runs at that moment, so an action taken in a test is dated after the
versions it acts on and the baselines show a possible history.

**Why this priority**: today the time is fixed in a protected core file, so a product either
shows impossible histories in its baselines (formula-maker#27 R3-7) or works around the gate in
its own helpers, where only some tests run at the product's date.

**Independent Test**: in a product made by `factory init`, change the time in `e2e/clock.ts`
and run the end-to-end tests: the clock test reads the new time in the page; the `Catalogue`
check passes for the change.

**Acceptance Scenarios**:

1. **Given** a new product, **When** `factory init` runs with stack `react`, **Then**
   `web/e2e/clock.ts` exists with the time `2026-01-15T09:00:00Z` and a comment that says when
   to change it, and every test runs at that time, as today.
2. **Given** `web/e2e/clock.ts` set to `2026-12-15T09:00:00Z`, **When** the end-to-end tests
   run, **Then** every page of every test reads that time as the current time.
3. **Given** a pull request that changes only `web/e2e/clock.ts`, **When** the `Catalogue`
   check runs, **Then** it passes: the file belongs to the product.
4. **Given** a test that needs another moment (for example an expiry), **When** it moves the
   page clock itself, **Then** lint does not forbid it.

---

### User Story 2 - An invalid time fails loudly (Priority: P2)

An agent writes `15.12.2026` or `2026-12-15T09:00:00` (no zone) into `clock.ts`.

**Why this priority**: a silently wrong date (an invalid date, or a shift by the machine's time
zone) would change screens and baselines without a visible cause.

**Independent Test**: the template's rule test gives the check an invalid value and expects
the error.

**Acceptance Scenarios**:

1. **Given** a value that is not an ISO 8601 date and time with `Z` or an offset, **When** the
   end-to-end tests start, **Then** the run stops with an error that names `e2e/clock.ts` and
   the value.

---

### User Story 3 - The agent building a prototype sets the time (Priority: P3)

`af-prototype` builds a story's screens with sample data and their end-to-end tests.

**Why this priority**: without a reminder the default time stays, and the problem of #146
returns in every product whose data lie after January 2026.

**Independent Test**: `skills/af-prototype/references/build.md` states the rule, and the
`react` stack sections name the file.

**Acceptance Scenarios**:

1. **Given** a prototype whose sample data carry dates, **When** the agent follows
   `af-prototype`, **Then** it sets `e2e/clock.ts` after the last sample event.

### Edge Cases

- No template or catalogue screen shows the current time, so the default leaves every
  baseline, including the protected showcase baselines, unchanged.
- An existing product (the pilot) keeps the time inside its own `state.ts` until it takes the
  new core; `state.ts` has no fallback for a missing `clock.ts`. Product sync (F2.3) brings
  `clock.ts` together with the new `state.ts`.
- A value with an offset (`+01:00`) is valid and means the same instant as its `Z` form.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The `react` template MUST ship `web/e2e/clock.ts`, a product-owned file that
  exports the fixed time `2026-01-15T09:00:00Z` with a comment: set it after the last event of
  the product's sample data; a test may still move the clock itself.
- **FR-002**: The state helper `web/e2e/state.ts` MUST fix the clock of every test's browser
  context at the time from `clock.ts`, and MUST keep exporting `FIXED_TIME` with that value.
- **FR-003**: The state helper MUST accept only an ISO 8601 date and time with `Z` or an
  explicit offset (`±hh:mm`) that is a real date, and otherwise MUST stop the run with an error
  naming `e2e/clock.ts` and the value.
- **FR-004**: The `Catalogue` check MUST NOT protect `web/e2e/clock.ts`; a test of the check
  MUST prove it.
- **FR-005**: A template test MUST fail when the state helper does not take its time from
  `clock.ts` or accepts an invalid value; the end-to-end clock test MUST compare the page's time
  with the value of `clock.ts`.
- **FR-006**: Lint MUST NOT forbid a test to move the page clock itself.
- **FR-007**: `skills/af-prototype/references/build.md` MUST state the rule of User Story 3;
  the `react` stack sections (`tech.md`, `structure.md`) and core `docs/tech.md` and
  `docs/structure.md` MUST name `e2e/clock.ts`; the core CI `Init smoke` MUST check that
  `web/e2e/clock.ts` exists.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The new template test fails on `develop` (the time is fixed inside `state.ts`)
  and passes after the change.
- **SC-002**: The template smoke passes with no baseline changed.
- **SC-003**: With `clock.ts` set to another valid time, the end-to-end clock test passes and
  reads that time; with an invalid time, the run stops with the error of FR-003.
- **SC-004**: `check_catalogue_changes.py` accepts a change of `web/e2e/clock.ts` alone.

## Assumptions

- Cause: `stacks/react/template/e2e/state.ts:12` fixes the time, and
  `scripts/ci/check_catalogue_changes.py:64` protects the file.
- No screen of the template or the catalogue reads the current time (the template's sample
  data are fixed in `src/mocks/data/seed.ts`), so the baselines do not depend on it.
- The pilot is not changed; its planned workaround (formula-maker specs/029 T006) is its own
  decision until it takes the new core.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #146 | issue, 2026-12-04 | the problem, the proposal and the done-when |
| FR-13 (`proposed`), FR-24 (`accepted`) | register | the template's end-to-end tests and the screenshots they produce |
| ADR-0037 | protected gates, visual baselines | the fixed clock as part of the gate; what a product may not edit |
| ADR-0022 | template copied once | why `clock.ts` belongs to the product after init |
| AdamixD/ai-factory-formula-maker#27 | review R3-7, 2026-12-04 | the evidence: events dated before their versions |
| AdamixD/ai-factory-formula-maker `specs/029-parallel-variants/tasks.md` T006 | commit `c176b8e` | the planned workaround in the pilot |
| #147 | issue, 2026-12-04 | the showcase price, split out |
| https://playwright.dev/docs/clock | 2026-12-04 | `clock.setFixedTime` and moving the clock within a test |
