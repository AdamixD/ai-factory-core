# Feature Specification: Catalogue loading and error states, and a stricter visual baseline gate

**Feature Branch**: `fix/70-catalogue-states`

**Created**: 2026-12-01

**Status**: Draft

**Input**: Issue #70 (type fix): the catalogue blocks break UX-STATE-03 and UX-STATE-04 in
three states found by the `ui` review of #61, and the visual baseline gate of #61 has three
open weaknesses (review round 6: R6-3, R6-4, R6-5). Defect of FR-23 (items 1–3) and FR-24
(items 4–6). Cited: FR-23, FR-24; ADR-0036, ADR-0037; UX-STATE-03, UX-STATE-04, UX-TABLE-02,
UX-TEXT-02 (`design/UX.md`).

## Clarifications

### Session 2026-12-01 (maintainer, triage and decisions before specify)

- Q: Is this a defect or a requirements change? → A: Defect. FR-23 requires a product's
  checks to fail when "a rule with an automated check is broken"; UX-STATE-03 (MUST, checked
  by e2e and review) requires loading to keep the layout with skeletons in the shape of the
  content, and UX-STATE-04 / UX-TEXT-02 require a failure to say plainly what could not be
  done. The blocks show table rows on a form page, a row count and page navigation they do not
  know, and "Your filters are kept." on a page without filters. FR-24 requires CI to fail when
  a checked state differs from its approved baseline; a 250-pixel tolerance lets a one-digit
  change pass, two baselines do not contain the footer their test asserts, and the re-render
  step hides its own failure.
- Q: fix or hotfix? → A: fix from `develop` (the blocks are not on `main` yet).
- Q: One pull request for all six items? → A: Yes (maintainer, 2026-12-01): they touch the same
  files and need one baseline run.
- Q: What shape has the loading state of a form or settings page? → A: A new export of the
  form-page block, `FormPageLoading`: skeleton sections in the section layout (title and
  description on the left, fields on the right) and the footer with the action; the number of
  sections is a property. `LoadingState` stays the loading state of lists.
- Q: What does the data-table footer show before the data arrives and after a failed load? →
  A: While loading, the footer keeps its place as a skeleton of the same height, without the
  row count, the page of all pages or the page navigation. After a failed load the footer is
  hidden: there is nothing to page.
- Q: Where does a loading error text that fits the page come from? → A: `ErrorState` says by
  default only that the data could not be loaded; the data table passes its own text, which
  also says that the search and filters are kept, because only the table keeps them. Both in
  the English and the Polish dictionary.
- Q: How is the tolerance tightened? → A: Remove the cause of the noise first, then set the
  limit. The 194-pixel difference of the failed control run 46727180505 ("select open") is a
  one-pixel line on the top edge of the Select popup, not its shadow: the popup's position
  differs by a sub-pixel between runs. The helper waits until popups stop moving, a control
  series of three CI runs measures the remaining noise, and `maxDiffPixels` becomes the
  smallest value those runs allow with a margin (target 25 or less); the per-pixel threshold
  of 1 % stays.

### Session 2026-12-01 (maintainer, plan approval)

- Q: ADR-0037 (accepted 2026-12-01, #73) states "at most 250 differing pixels per capture".
  What happens to that line? → A: It is corrected to the new value with a dated note
  ("Tightened by #70"); the decision and the status do not change (plan decision 6).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Loading and error states that fit the page (Priority: P1)

A user of a product built on the catalogue opens a page whose data is still loading or failed
to load. The page keeps its shape while loading, does not claim facts it does not know, and a
failure says what could not be done in words that fit that page.

**Why this priority**: These are MUST rules of the UX standard that every product inherits
unchanged (FR-23); the reference application's baselines currently approve the wrong look.

**Independent Test**: Block tests of the form-page, data-table and states blocks, and the
states of `states.spec.ts` in light and dark mode, reviewed on screenshots (axis `ui`).

**Acceptance Scenarios**:

1. **Given** the settings page whose data has not arrived, **When** it renders, **Then** it
   shows skeleton sections in the two-column section layout and a footer, announced once as
   loading, and no table rows.
2. **Given** a data table whose first page is loading, **When** it renders, **Then** the footer
   area shows a skeleton of the footer's height and neither a row count, nor "Page x of y",
   nor page navigation.
3. **Given** a data table whose load failed, **When** it renders, **Then** the error state with
   a retry is shown, its text says the search and filters are kept, and no footer is shown.
4. **Given** the settings page whose load failed, **When** it renders, **Then** the error says
   the data could not be loaded, offers a retry, and does not mention filters.
5. **Given** the Polish dictionary, **When** the same states render, **Then** the texts are the
   Polish equivalents.

---

### User Story 2 - A visual gate that catches small changes and explains itself (Priority: P2)

A maintainer of core or of a product relies on CI to fail when a checked state looks different
from its approved baseline, and to say why when it produced no new baselines.

**Why this priority**: FR-24 is the gate for every UI change; a loose tolerance and a silent
re-render step weaken it for every product.

**Independent Test**: CI runs of `Template smoke`: a control series on unchanged code is green;
a one-token change fails; a run that fails without producing new images says why in the job
summary.

**Acceptance Scenarios**:

1. **Given** unchanged code, **When** `Template smoke` runs three times, **Then** every run is
   green with no flaky test at the new per-capture limit.
2. **Given** a one-token change (the `primary` colour), **When** `Template smoke` runs, **Then**
   it fails on the visual comparison.
3. **Given** a failed end-to-end step, **When** the re-render step runs, **Then** its own
   outcome is visible (it fails when the re-render fails) and the job summary says whether new
   baselines were uploaded or why none were produced; the same holds for the product job `Web`.
4. **Given** the tasks tests "after delete" and "an outdated URL falls back to valid defaults",
   **When** their state is checked, **Then** the captured image contains the footer they assert.

### Edge Cases

- A data table in client mode with `data` undefined and `error` false is loading; with `error`
  true it has failed, even if old data is present.
- A server-mode table that reloads after a query change shows the loading footer, not the
  previous page's count.
- A product that passed its own `description` to `ErrorState` keeps it.
- A state with an open popup whose position settles late (Select, menu, popover) is captured
  only after the position is stable.
- A re-render run where the tests fail for another reason than a screenshot (axe, an
  assertion) produces no new images; the summary names that case.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The form-page block MUST provide a loading state in the shape of a form or
  settings page (sections in the section layout and the footer), announced once to screen
  readers; the reference settings page MUST use it (UX-STATE-03).
- **FR-002**: The data table MUST NOT show a row count, the page of all pages or page
  navigation before its data has arrived; while loading the footer keeps its place as a
  skeleton, and after a failed load it is hidden (UX-STATE-03, UX-TABLE-02).
- **FR-003**: The default text of the loading error MUST say only that the data could not be
  loaded; the data table MUST pass a text that also says the search and filters are kept; both
  in English and Polish (UX-STATE-04, UX-TEXT-02).
- **FR-004**: The re-render step of the product job `Web` and of core `Template smoke` MUST NOT
  hide its own failure, and a run that uploads no new baselines MUST say why in the job
  summary (R6-5).
- **FR-005**: The per-capture limit of the visual comparison MUST be the smallest value a
  control series of three CI runs allows, after the late-settling popup position is waited
  for; the per-pixel threshold stays 1 % (R6-3).
- **FR-006**: The states "after delete" and "outdated URL defaults" of `tasks.spec.ts` MUST
  capture the footer they assert (R6-4).
- **FR-007**: The UX standard's "Checked by" lines, the runbook `visual-baselines.md` and the
  catalogue README MUST name the new block, tests and limit.

### Key Entities

- **Baseline**: the approved Linux screenshot of one checked state in one colour mode.
- **Control series**: three CI runs of `Template smoke` on unchanged code at one configuration.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Regression tests – block tests for the settings loading shape, the table footer
  while loading and after an error, and the error texts – fail on the current code and pass
  after the fix.
- **SC-002**: The `ui` review of the fix finds no P0 or P1, and the review rounds stop at the
  first round without them.
- **SC-003**: A control series of three CI runs at the final configuration is green, and a
  one-token change fails the comparison; both are recorded in `review.md`.
- **SC-004**: The new limit is at most 25 differing pixels per capture, or the record says
  which measured noise prevents it.
- **SC-005**: Every check in `AGENTS.md`, Init smoke and Template smoke pass.

## Assumptions

- Cause (FR-001): `stacks/react/template/src/features/settings/WorkspaceSettingsPage.tsx:39`
  renders `LoadingState rows={6}`, whose rows are three bars like a table row.
- Cause (FR-002): `stacks/react/catalogue/blocks/data-table/data-table.tsx` always renders
  `Pagination` with `total` 0 and `pages` 1 until a page arrives.
- Cause (FR-003): `blocks/i18n/en.ts:31` (`pl.ts:34`) – the one default text of `ErrorState`
  mentions filters.
- Cause (FR-004): `stacks/react/managed/ci.yml:92` and `.github/workflows/ci.yml:290` end the
  re-render with `|| true` and upload with `if-no-files-found: ignore`.
- Cause (FR-005), to confirm in plan: `e2e/state.ts` waits for stable transform and opacity
  styles but not for a popup's `top` / `left`; the diff of run 46727180505 is a one-pixel row
  at the popup's top edge.
- Cause (FR-006): `e2e/tasks.spec.ts` scrolls the page title to the top before both states;
  the footer is below the 1080-pixel viewport.
- New baselines come from CI (`npm run e2e:accept -- <run id>`); the maintainer's Mac has no
  container runtime. Each CI run needs a push, which the maintainer approves.
- Scope: the six items of #70. Other open findings of review round 6 (R6-6, R6-9 to R6-19) are
  not in scope.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #70 | issue body, 2026-12-01 | the six defects and the done criteria |
| FR-23 | `docs/requirements/requirements.md`, accepted | the UX rules the blocks must keep |
| FR-24 | `docs/requirements/requirements.md`, accepted | the visual gate |
| ADR-0036 | accepted 2026-12-01 | catalogue blocks and the Polish dictionary |
| ADR-0037 | accepted 2026-12-01 | axis `ui`, baselines in the pinned container |
| `design/UX.md` | UX-STATE-03, UX-STATE-04, UX-TABLE-02, UX-TEXT-02 at `7c47451` | the rules and their checks |
| `specs/061-ui-review-gates/review.md` | round 6 (R6-3, R6-4, R6-5, R6-7, R6-8), CI record | the open findings and the control series |
| CI run 46727180505 | `Template smoke`, artefact `e2e-results`, "select open" | the measured noise and its cause |
