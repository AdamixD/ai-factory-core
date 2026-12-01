# Implementation Plan: Catalogue loading and error states, and a stricter visual baseline gate

**Branch**: `fix/70-catalogue-states` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/070-catalogue-states/spec.md` (decisions of
2026-12-01 in its Clarifications).

## Summary

Three catalogue blocks get states that follow UX-STATE-03 and UX-STATE-04: the form-page block
exports `FormPageLoading` (skeleton sections and footer) used by the reference settings page;
the data table shows a skeleton footer while loading and no footer after a failed load; the
default loading error stops mentioning filters and the data table passes its own text. The
visual gate is hardened: the re-render step of both workflows reports its outcome and explains
a missing `baselines` artefact in the job summary; the late popup position that caused the
measured noise is stabilised in `checkState`, then `maxDiffPixels` drops to the smallest value
a control series allows; two `tasks.spec.ts` states capture the footer they assert. Regression
tests come first and fail on the current code.

## Technical Context

**Language/Version**: TypeScript 6.0 / React 19.3 (catalogue blocks, template, e2e); YAML (GitHub
Actions); Markdown (UX standard, runbook, docs)

**Primary Dependencies**: no new package; Base UI positioners (Select with
`alignItemWithTrigger`), Playwright 1.65.1 in the pinned container (unchanged digest)

**Storage**: baselines (PNG) in `stacks/react/template/e2e/__screenshots__/`

**Testing**: Vitest block tests (copied into the scratch product by Template smoke and run
there), Playwright e2e + axe + screenshot comparison in the container (Template smoke), core
`unittest` suites, Init smoke

**Target Platform**: products with the `react` stack; GitHub Actions `ubuntu-latest`

**Project Type**: stack template and catalogue

**Performance Goals**: no extra CI time beyond the control series (three manual runs)

**Constraints**: baselines only from CI (no container runtime on the maintainer's Mac); each CI
run needs a push approved by the maintainer; protected files (`e2e/state.ts`,
`playwright.config.ts`, the catalogue) change only here in core

**Scale/Scope**: 3 blocks (form-page, data-table, states) + 2 dictionaries, 1 reference page,
1 e2e helper, 1 Playwright config, 2 e2e specs, 2 workflows, about 10 changed baselines
(settings, table loading and error states in two modes, two tasks states), docs

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path (af-triage defect), regression tests first; review with axis `ui` |
| II. Specs are history, `docs/` is living state | Pass – `design/UX.md` checks, `docs/tech.md`, runbook updated; spec 061/063 unchanged |
| III. Stable identifiers | Pass – no new FR or ADR; FR-23 and FR-24 cited |
| IV. No fork of Spec Kit | Pass |
| V. One source, two agents | Pass – `skills/af-ui/SKILL.md` names `FormPageLoading` (review R1-6), tool-neutral Markdown |
| VI. Guardrails are checks | Pass – the gate gets stricter; new block tests |
| VII. Decisions are recorded | Pass – decisions in the spec's Clarifications; the tolerance value in the config, the runbook and the CI record (see decision 6 for ADR-0037) |
| VIII. English, attributed, reviewable | Pass – Polish dictionary keeps its language (ADR-0036) |

Re-checked after design: no change.

## Decisions taken in planning (for the maintainer's approval)

1. **`FormPageLoading`** (form-page block, exported from `form-page/index.ts`):
   `FormPageLoading({ sections = 3, label })` renders `role="status"` with the label (default
   `t.states.loading`) once, then `PageSections` of skeleton `PageSection`-shaped rows: a title
   bar and a two-line description on the left, two field skeletons (label bar + input-height
   bar) on the right, and the footer with the same classes as the form's sticky footer holding
   one button-sized skeleton. It reuses the grid of `PageSection` (same class names), so the
   loaded page does not shift. `WorkspaceSettingsPage` uses `<FormPageLoading sections={3} />`.
   The catalogue showcase shows it next to `LoadingState`.
2. **Data-table footer.** `DataTable` renders `Pagination` only when the data is known; while
   loading it renders `PaginationSkeleton` (same flex layout and height: a count bar left, a
   page-size bar and a navigation bar right, `aria-hidden`), after a failed load nothing. This
   also covers a server-mode reload after a query change.
3. **Error texts.** `states.errorDescription` becomes "The data could not be loaded." / "Nie
   udało się wczytać danych."; a new `table.errorDescription` "The data could not be loaded.
   Your search and filters are kept." / "Nie udało się wczytać danych. Wyszukiwanie i filtry
   zostały zachowane." is passed by `DataTable` to `ErrorState`. The i18n test that the two
   dictionaries have the same keys covers the new key.
4. **Re-render step (both workflows).** The step gets an `id`, no `|| true`, and
   `continue-on-error: true` so the upload still runs; it writes one line to
   `$GITHUB_STEP_SUMMARY` – "New baselines rendered: N images" or the reason none were made
   ("the end-to-end step failed before any screenshot comparison", "the re-render failed:
   tests fail for another reason than a screenshot"). The upload uses
   `if-no-files-found: warn`. A final step `if: steps.render.outcome == 'failure'` prints the
   reason as an `::error::` annotation. The job already fails because of the e2e step, so the
   added steps only explain. Core keeps `test -d test-results` as the "before any comparison"
   case.
5. **Popup position and the limit.** Measured locally (2026-12-01, five runs of the showcase
   sequence): the Select popup aligned with its trigger computes its `top` once, when it opens
   (a `resize` event does not move it), from the trigger's sub-pixel position, which differs
   between runs (popup `top` 787.4–789.8 px); the diff of CI run 46727180505 is the one-pixel
   row at the popup's top edge. `checkState` therefore rounds the inline `top` and `left` of
   every open Base UI positioner (`[data-side]` with `position: fixed`) to whole pixels before
   the capture – at most half a pixel, invisible, and the same in every run. The tests that
   open popups already wait for the state to settle. Then a control series at
   `maxDiffPixels: 25` (the earlier noise was 9–13 px, a tooltip arrow and glyph edges); if a
   run fails on noise, the next limit is the measured maximum plus 50 %, recorded with its
   cause. `threshold: 0.01` stays.
6. **ADR-0037 and `docs/tech.md` say "at most 250 differing pixels".** `docs/tech.md` and the
   runbook take the new value. ADR-0037 is accepted; its consequences line is corrected to the
   new value with a dated note ("tightened by #70"), no change of decision or status – the
   ADR states the limit as rendering noise only, which stays true. If the maintainer prefers,
   the line is left and only `docs/` changes.
7. **Tasks states with the footer.** "after delete" and "outdated URL defaults" scroll the
   footer into view (`scrollIntoView({ block: "end" })` on the row count) instead of the title,
   so the image holds the asserted row count and page; "after delete" first waits for the toast
   to be paused (unchanged helper behaviour).
8. **Regression tests first** (red on the current code): data-table – no row count and no page
   navigation while the first page loads (server mode) and after a failed load (client mode),
   the table error text mentions search and filters; states – the default `ErrorState` text
   does not mention filters; form-page – `FormPageLoading` renders one status, the given number
   of sections and a footer. `FormPageLoading` does not exist yet, so its test fails on import;
   it is written against the decided interface. A template test checks that the settings page
   shows sections while loading (`WorkspaceSettingsPage` with a pending `getSettings`).

## Implementation notes

- Decision 4 as built: the upload of `baselines` runs only when the re-render produced images
  (`steps.render.outputs.images > 0`) and then uses `if-no-files-found: error`, so an artefact
  that should exist cannot go missing silently; with no images there is nothing to upload and
  the summary says why. The `::error::` annotation is written by the render step itself,
  which then exits with the re-render's status (visible, `continue-on-error`), instead of a
  separate step.
- Decision 5 as built: `checkState` rounds `top`, `left` and the pixel values of `transform` of
  every open positioner (`[data-side][data-align]`, `position: fixed` or `absolute`): menus and
  popovers place themselves with `transform: translate(…)`, the Select with `top`.
- Decision 7 as built: `block: "center"`, so the footer is not flush with the viewport's edge;
  both states end at the page's bottom anyway (the page cannot scroll further). In "after
  delete" the toast covers the footer's right part; the row count stays visible and the page
  of all pages is captured in "outdated URL defaults".
- Review round 1 (R1-1): Polish error states are asserted in block tests and captured as two
  e2e states (`states.spec.ts` › in Polish).

## Design

### Phase A – Regression tests (red)
Block tests in `data-table/data-table.test.tsx`, `states.test.tsx`, `form-page/form-page.test.tsx`;
run in a scratch product (`factory_init` + `npm test`) and record the failures.

### Phase B – Blocks and the reference page
`form-page/form-page.tsx` (+ index), `data-table/data-table.tsx`, `data-table/pagination.tsx`,
`states.tsx` (unchanged API), `i18n/en.ts`, `i18n/pl.ts`, `WorkspaceSettingsPage.tsx`,
`CatalogueShowcase.tsx`, `registry.json` description of the form-page block.

### Phase C – Gate
`e2e/state.ts` (positioner rounding), `playwright.config.ts` (limit and comment),
`e2e/tasks.spec.ts` (two states), `stacks/react/managed/ci.yml`, `.github/workflows/ci.yml`.

### Phase D – Baselines and control series (CI, pushes approved by the maintainer)
Push → Template smoke fails on the changed states → `npm run e2e:accept -- <run id>` in
`stacks/react/template/` → review images (axis `ui`) → commit → three control runs
(`workflow_dispatch`) → one-token change on a throwaway branch → record in `review.md`.

### Phase E – Docs
`design/UX.md` ("Implemented by" and "Checked by" of UX-STATE-03/04, UX-TABLE-02),
`docs/tech.md`, `docs/runbooks/visual-baselines.md`, `stacks/react/catalogue/README.md` if it
lists the exports, ADR-0037 line per decision 6.

## Order

A → B → C → D → E (E can run with D); review (`af-code-review`, axes spec, standards, ui) after
D, then the pull request.

## Risks

- Rounding the positioner may not remove all popup noise (shadows rasterised on a sub-pixel
  page scroll): the control series shows it; the fallback rule in decision 5 applies.
- More states than expected may change (a shared text): the CI artefact lists them all; each
  changed image is reviewed.
- Each CI round costs a push; batching tests and baselines into one push keeps it to about five
  runs (baselines, verification, three controls) plus the one-token run.
