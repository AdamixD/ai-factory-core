# Tasks: Live open pull requests on the published dashboard

**Input**: Design documents from `specs/436-live-dashboard/` (spec.md, plan.md)

**Tests**: requested by the spec (FR-013, SC-003) and the dashboard's gates: Vitest for every new
rule and the source, Playwright end-to-end for the pages, the fallbacks and the policy.

Paths are relative to the repository root.

## Phase 1: Setup

- [x] T001 Add the US-41 row to Now of `docs/roadmap.md` (issue #436, after US-21, FR-33)

## Phase 2: Foundational

- [x] T002 [P] Add `FAILED`, `PASSED`, `checksOf(checkRuns, statuses)`, `isFinal(checkRuns, statuses)`, `BRANCH` and `issueOfBranch(branch)` to `dashboard/src/domain/dashboard.ts` (plan, Research 2 and 3) with tests in `dashboard/src/domain/dashboard.test.ts` and the parity test against the Python sources in `dashboard/parity.rules.test.ts`
- [x] T003 Add `Part`, `Source`, `LiveFailure`, `LiveState`, `Provenance`, `ProvenanceContext` and `useProvenance()` to `dashboard/src/api/dashboard.ts` (plan, Data model)
- [x] T004 Create `dashboard/src/api/live.ts`: `LiveSource`, `LiveError`, `Overlay`, `Budget`, `applyOverlay(base, overlay)` (plan, Data model: `Overlay`, the merge rules) with tests in `dashboard/src/api/live.test.ts`, including a schema check of the overlaid fixture with Ajv

## Phase 3: User Story 1 – Open pull requests as they are now (P1)

**Goal**: on a public snapshot the work page and the overview show today's open pull requests.
**Independent test**: a fake API with one more and one fewer pull request changes the list.

- [x] T005 [US1] Implement `GitHubPublicSource` in `dashboard/src/api/live.ts`: `applies`, the list of open pull requests (`per_page=100`, `truncated` at 100), check runs and combined statuses per head with paging, the final CI state per SHA, `If-None-Match` with the stored `ETag`; tests with a fake `fetch` in `dashboard/src/api/live.test.ts`
- [x] T006 [US1] Overlay the live read in `dashboard/src/api/provider.tsx`: one refresh after the first document it applies to, `data` = `applyOverlay`, the provenance in `ProvenanceContext`; tests in `dashboard/src/app/Live.test.tsx`
- [x] T007 [US1] Show "–, next snapshot" for review and artefacts of a pull request in `notInSnapshot` in `dashboard/src/features/work/WorkPage.tsx`, with the texts in `dashboard/src/lib/text/en.ts` and `pl.ts`

## Phase 4: User Story 2 – Know where each panel's data comes from (P1)

**Goal**: every panel names its source and time; live panels carry "Refresh".
**Independent test**: every page shows a source label; only live panels show "live" and the button.

- [x] T008 [US2] Add `PanelSource({ parts })` to `dashboard/src/lib/view.tsx` and its texts to `en.ts` and `pl.ts`
- [x] T009 [P] [US2] Place `PanelSource` on every panel of `dashboard/src/features/overview/OverviewPage.tsx` (What blocks us: `document` and `pull-requests`)
- [x] T010 [P] [US2] Place `PanelSource` in `dashboard/src/features/work/WorkPage.tsx` (Collisions with the next-snapshot note, Pull requests)
- [x] T011 [P] [US2] Place `PanelSource` in `dashboard/src/features/plan/PlanPage.tsx`, `dashboard/src/features/branch/BranchPage.tsx`, `dashboard/src/features/graph/GraphPage.tsx` and `dashboard/src/features/registers/RegisterPages.tsx`
- [x] T012 [US2] View tests for the labels and the button in `dashboard/src/app/Live.test.tsx`

## Phase 5: User Story 3 – A clear fallback when the API refuses (P1)

**Goal**: 403/429, 404 and network errors keep the previous source with a banner.
**Independent test**: each failure leaves the snapshot on the page with its banner.

- [x] T013 [US3] Map answers to `LiveFailure` in `dashboard/src/api/live.ts` (403 with no remaining requests or 429 → limit with the reset; 404 → not-found; a thrown `fetch` → network; another status → http) and implement `budget` with `GET /rate_limit`; tests in `dashboard/src/api/live.test.ts`
- [x] T014 [US3] Keep the previous overlay on a failure, block a refresh whose budget is short, in `dashboard/src/api/provider.tsx`; tests in `dashboard/src/app/Live.test.tsx`
- [x] T015 [US3] Show the live failure in `GitHubNotice` in `dashboard/src/lib/view.tsx` with the texts in `en.ts` and `pl.ts`

## Phase 6: User Story 4 – A source that can be replaced (P2)

**Goal**: the views do not know the source.
**Independent test**: a test source behind `LiveSource` changes what the views show.

- [x] T016 [US4] Take `live?: LiveSource` in `DashboardProvider` (`dashboard/src/api/provider.tsx`) and test a fixed fake source in `dashboard/src/app/Live.test.tsx`

## Phase 7: Polish & cross-cutting

- [x] T017 Add the Content-Security-Policy plugin (build only) to `dashboard/vite.config.ts`, and Zod `jitless` in `dashboard/src/lib/strict-csp.ts` imported first by `dashboard/src/main.tsx`
- [x] T018 Route `api.github.com` by default in `dashboard/e2e/scenario.ts` (answers from the fixture; any other host fails the test) and add `dashboard/e2e/live.spec.ts` (a new pull request, 403, 404, network error) and `dashboard/e2e/csp.spec.ts` (every page, no violation)
- [x] T019 Render the new baselines in the pinned container (`npm --prefix dashboard run e2e:update`) into `dashboard/e2e/__screenshots__/`
- [x] T020 [P] Write `docs/adr/ADR-0084-…md` (proposed) and its row in `docs/adr/README.md`
- [x] T021 [P] Add FR-54 (proposed) to `docs/requirements/requirements.md`
- [x] T022 [P] Update `docs/tech.md`, `docs/structure.md` and `docs/GLOSSARY.md`; set US-41 `done` with FR-54 in `docs/roadmap.md`
- [x] T023 Run the checks of `AGENTS.md` (dashboard gates, e2e, doc IDs, roadmap, spec artefacts, unit tests of scripts)

## Dependencies

T001 → none. T002–T004 before every story. US1 (T005–T007) before US2's live labels (T008–T012)
and US3 (T013–T015); US4 (T016) with T006. Polish after the stories; T019 after T018 and every
view change.

## Parallel examples

- T002 with T001; T009, T010 and T011 together; T020, T021 and T022 together.

## Implementation strategy

MVP: Phases 1–3 (live list on a public snapshot). Then labels (US2) and fallbacks (US3), which the
maintainer requires for the release; US4 comes with the provider's shape.
