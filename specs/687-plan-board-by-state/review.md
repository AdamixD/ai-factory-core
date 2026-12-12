# Review record: 687-plan-board-by-state

## Round 1 – 2026-12-12 – `7e222dae`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | dashboard/src/domain/board.ts:139 | Clarifications 2026-12-12 | A closed "Deferred review findings of #…" Task cited by a merged pull request is not in `github.deferred` (open issues only), so it becomes a Done card when its merge falls in the period; the clarification keeps deferred-findings Tasks hidden. | open |
| R1-2 | P0 | ui | dashboard/src/features/plan/PlanPage.tsx:99 | UX-STATE-02 | With a filter active, an empty column shows the no-data text ("No items", "No item is defined yet …") instead of saying that the filters hide items, and offers no way to clear them. | open |
| R1-3 | P0 | ui | dashboard/src/features/plan/PlanPage.tsx:118 | UX-FILTER-02 | The filter bar offers no reset and does not show the chosen values as the catalogue's faceted filter does. | open |
| R1-4 | P1 | spec | dashboard/src/domain/board.ts:91 | Edge cases 1–2, research R5 | The live-done rule does not match the spec: an older merge wins over "merged now" for a live-closed item; a row done in the snapshot without a merge counts as merged now; a rowless Bug or Task closed live never reaches Done. | open |
| R1-5 | P1 | spec | dashboard/e2e/plan.spec.ts:20 | AC US2/5, T017 | No test checks that an unknown `epic`, `horizon` or `type` value falls back to no filter. | open |
| R1-6 | P1 | spec | dashboard/e2e/overview.spec.ts:16 | AC US5/3, T029 | No test expands a done epic. | open |
| R1-7 | P1 | ui | dashboard/e2e/__screenshots__/plan.spec.ts/ | FR-24, ADR-0037, T033 | The baselines of the new and changed Plan and Overview states are not rendered. | open |
| R1-8 | P1 | ui | dashboard/e2e/plan.spec.ts:20 | AC US2/5, US3/2, US3/4, US5/3 | No checked end state for an unknown filter value, the Done column since a chosen release, a repository without a tag, or an expanded done epic. | open |
| R1-9 | P2 | spec | dashboard/src/app/Overview.test.tsx:216 | AC US5/5, AC US1/3 | No test asserts that the Epic row, the stage progress and the Ready list are gone, or shows a `deferred` row under To do naming its state. | open |
| R1-10 | P2 | spec | dashboard/e2e/__screenshots__/plan.spec.ts | T033 | T033 is open: the new states have no baselines. | open |
| R1-11 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:141 | UX-FILTER-02 | The horizon and type toggles start all pressed and filter by un-pressing; a first click hides the value, and pressed and unpressed barely differ in light mode. | open |
| R1-12 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:288 | AC US4 | "Waits for" and the dashed border show on cards in progress, in review and done, where the item has already started. | open |
| R1-13 | P2 | ui | dashboard/src/features/overview/EpicsPanel.tsx:62 | ui-patterns | The epic's title shares one line with the badge, the bar, the count and the link and wraps early. | open |
| R1-14 | P3 | standards | dashboard/src/domain/board.ts:190 | – | The day periods repeat the literals "7" and "30" instead of `DAY_PERIODS`. | open |
| R1-15 | P3 | standards | dashboard/src/domain/state.ts:7 | – | The rule port imports `epicsOfRows` from the board module; the helper belongs with the document's structure. | open |
| R1-16 | P3 | standards | dashboard/src/features/plan/PlanPage.tsx:286 | – | `columnState` mirrors `columnOf` inline in the page. | open |
| R1-17 | P3 | standards | dashboard/src/features/plan/PlanPage.tsx:79 | UX-FILTER-01 | The unknown-epic fallback is in the page, the period fallback in the domain. | open |
| R1-18 | P3 | standards | dashboard/src/features/overview/search.ts:22 | – | The route schema is cast past type checking, and the domain `Card` clashes with the catalogue's `Card`. | open |
| R1-19 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:294 | UX-TEXT-02 | The epic badge is a bare code with nothing saying it is the epic; an epic issue without a row reads like a second issue number. | open |
| R1-20 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:306 | UX-TEXT-02 | "Waits for" shows raw state keys while the columns use words. | open |
| R1-21 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:97 | E4 | The period Select makes the Done column's header taller, so its cards start lower than the others. | open |

Verdict: blocked
