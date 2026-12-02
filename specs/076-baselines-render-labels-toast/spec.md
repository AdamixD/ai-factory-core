# Feature Specification: Render step without screenshots, Polish baselines of the block, the whole footer after delete

**Feature Branch**: `fix/76-baselines-render-labels-toast`

**Created**: 2026-12-02

**Status**: Draft

**Input**: Issue #76 (type Bug): three P3 remarks of review round 3 of #70 (PR #75,
`specs/070-catalogue-states/review.md`, R3-1..R3-3). Cites FR-24, ADR-0037; spec 070 FR-004.

## Clarifications

### Session 2026-12-02

- Q: Bug or task? → A: Bug (retyped: the issue had no type): spec 070 FR-004 says the render
  step's summary says why there are no baselines; R3-2 and R3-3 are baselines that do not show
  what their state asserts (FR-24).
- Q: R3-2, translate the reference application or capture only the block? → A: Capture only
  the localised block. The reference application is in English by design (`App.tsx`: only the
  blocks follow `locale`); translating its pages, columns and navigation is a product's work,
  not the template's. `checkState` gets an option `region` that compares a screenshot of one
  element; axe still scans the whole page.
- Q: R3-3, wait for the toast or close it? → A: Close it with its close button once the test
  has asserted its text: the toast's look is a state of the catalogue showcase
  (`catalogue.spec.ts` "toast shown"); "after delete" then shows the whole footer.
- Q: Where do the new baselines come from? → A: From the CI run that fails on them
  (`npm run e2e:accept -- <run id>`, `docs/runbooks/visual-baselines.md`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The render step explains a run without a screenshot directory (Priority: P1)

**Independent Test**: `python3 -m unittest scripts.tests.test_render_baselines_step`.

**Acceptance Scenarios**:

1. **Given** the step runs under `bash -e -o pipefail` (the GitHub default) and
   `e2e/__screenshots__` does not exist after the re-render, **When** the re-render passes,
   **Then** the step writes `images=0` and the summary line "### Visual baselines" with the
   reason, in core `Template smoke` and the product job `Web`.
2. **Given** the same without the directory, **When** the re-render fails, **Then** the step
   fails with its reason and `images=0` in the summary.

### User Story 2 - Baselines show what their state asserts (Priority: P2)

**Independent Test**: the template smoke's end-to-end tests with the new baselines (CI).

**Acceptance Scenarios**:

1. **Given** the states "the tasks table when loading fails, in Polish" and "settings when
   loading fails, in Polish", **When** they are checked, **Then** their baselines show only
   the Polish error block, with no English text of the reference application.
2. **Given** "after delete", **When** it is checked, **Then** the baseline shows the whole
   footer with "118 rows" and the page navigation, with no toast over it.

## Requirements *(mandatory)*

- **FR-001**: The render step MUST count 0 images when `e2e/__screenshots__` is missing and
  still write its summary, in both workflows.
- **FR-002**: `checkState` MUST accept `region` (a locator): the screenshot compared, and the
  one saved for the `ui` review, show only that element; the axe scan stays on the page.
- **FR-003**: The two Polish states MUST capture the error block only.
- **FR-004**: "after delete" MUST capture the footer after the toast is closed.
- **FR-005**: `docs/tech.md` MUST describe `region`.

## Success Criteria *(mandatory)*

- **SC-001**: The new test case fails on `develop` (the step exits without its summary) and
  passes after the fix.
- **SC-002**: The `ui` review of the new baselines finds no P0 or P1.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #76 | 2026-12-02 | the three remarks |
| `specs/070-catalogue-states/review.md` | round 3, R3-1..R3-3 | the origin |
| `docs/runbooks/visual-baselines.md` | – | baselines from CI |
