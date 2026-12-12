# Review record: 687-plan-board-by-state

## Round 1 – 2026-12-12 – `7e222dae`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | dashboard/src/domain/board.ts:139 | Clarifications 2026-12-12 | A closed "Deferred review findings of #…" Task cited by a merged pull request is not in `github.deferred` (open issues only), so it becomes a Done card when its merge falls in the period; the clarification keeps deferred-findings Tasks hidden. | fixed in `4129355e` |
| R1-2 | P0 | ui | dashboard/src/features/plan/PlanPage.tsx:99 | UX-STATE-02 | With a filter active, an empty column shows the no-data text ("No items", "No item is defined yet …") instead of saying that the filters hide items, and offers no way to clear them. | fixed in `4129355e` |
| R1-3 | P0 | ui | dashboard/src/features/plan/PlanPage.tsx:118 | UX-FILTER-02 | The filter bar offers no reset and does not show the chosen values as the catalogue's faceted filter does. | fixed in `4129355e` |
| R1-4 | P1 | spec | dashboard/src/domain/board.ts:91 | Edge cases 1–2, research R5 | The live-done rule does not match the spec: an older merge wins over "merged now" for a live-closed item; a row done in the snapshot without a merge counts as merged now; a rowless Bug or Task closed live never reaches Done. | fixed in `4129355e` |
| R1-5 | P1 | spec | dashboard/e2e/plan.spec.ts:20 | AC US2/5, T017 | No test checks that an unknown `epic`, `horizon` or `type` value falls back to no filter. | fixed in `4129355e` |
| R1-6 | P1 | spec | dashboard/e2e/overview.spec.ts:16 | AC US5/3, T029 | No test expands a done epic. | fixed in `4129355e` |
| R1-7 | P1 | ui | dashboard/e2e/__screenshots__/plan.spec.ts/ | FR-24, ADR-0037, T033 | The baselines of the new and changed Plan and Overview states are not rendered. | fixed in `7a71eb76` |
| R1-8 | P1 | ui | dashboard/e2e/plan.spec.ts:20 | AC US2/5, US3/2, US3/4, US5/3 | No checked end state for an unknown filter value, the Done column since a chosen release, a repository without a tag, or an expanded done epic. | fixed in `4129355e` |
| R1-9 | P2 | spec | dashboard/src/app/Overview.test.tsx:216 | AC US5/5, AC US1/3 | No test asserts that the Epic row, the stage progress and the Ready list are gone, or shows a `deferred` row under To do naming its state. | fixed in `4129355e` |
| R1-10 | P2 | spec | dashboard/e2e/__screenshots__/plan.spec.ts | T033 | T033 is open: the new states have no baselines. | fixed in `7a71eb76` |
| R1-11 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:141 | UX-FILTER-02 | The horizon and type toggles start all pressed and filter by un-pressing; a first click hides the value, and pressed and unpressed barely differ in light mode. | fixed in `4129355e` |
| R1-12 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:288 | AC US4 | "Waits for" and the dashed border show on cards in progress, in review and done, where the item has already started. | fixed in `4129355e` |
| R1-13 | P2 | ui | dashboard/src/features/overview/EpicsPanel.tsx:62 | ui-patterns | The epic's title shares one line with the badge, the bar, the count and the link and wraps early. | fixed in `4129355e` |
| R1-14 | P3 | standards | dashboard/src/domain/board.ts:190 | – | The day periods repeat the literals "7" and "30" instead of `DAY_PERIODS`. | fixed in `4129355e` |
| R1-15 | P3 | standards | dashboard/src/domain/state.ts:7 | – | The rule port imports `epicsOfRows` from the board module; the helper belongs with the document's structure. | fixed in `4129355e` |
| R1-16 | P3 | standards | dashboard/src/features/plan/PlanPage.tsx:286 | – | `columnState` mirrors `columnOf` inline in the page. | fixed in `4129355e` |
| R1-17 | P3 | standards | dashboard/src/features/plan/PlanPage.tsx:79 | UX-FILTER-01 | The unknown-epic fallback is in the page, the period fallback in the domain. | fixed in `4129355e` |
| R1-18 | P3 | standards | dashboard/src/features/overview/search.ts:22 | – | The route schema is cast past type checking, and the domain `Card` clashes with the catalogue's `Card`. | fixed in `4129355e` |
| R1-19 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:294 | UX-TEXT-02 | The epic badge is a bare code with nothing saying it is the epic; an epic issue without a row reads like a second issue number. | fixed in `4129355e` |
| R1-20 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:306 | UX-TEXT-02 | "Waits for" shows raw state keys while the columns use words. | carried: R2-6 |
| R1-21 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:97 | E4 | The period Select makes the Done column's header taller, so its cards start lower than the others. | carried: R2-7 |

Verdict: blocked

## Round 2 – 2026-12-12 – `143c6959`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | dashboard/src/domain/state.ts:156 | research R5 | No test covers `restate` setting `closed_live` on an uncut live list and leaving it off on a cut one; the board tests set the flag by hand. | open |
| R2-2 | P1 | spec | dashboard/src/domain/board.ts:118 | FR-008, AC US4/1 | "Waits for" now shows only before a card starts, but spec.md's FR-008 and AC US4/1 still say any card with an unfinished `after:` item shows it. | open |
| R2-3 | P1 | spec | docs/tech.md:1762 | II | docs/tech.md still places `epicsOfRows` in `board.ts`; it moved to `dashboard.ts`. | open |
| R2-4 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:109 | UX-STATE-02, UX-TEXT-02 | The Done column's empty text blames the filters even when the period alone empties it. | open |
| R2-5 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:140 | UX-FILTER-02 | The faceted filters get no counts, though the board computes its cards on the client. | open |
| R2-6 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:272 | UX-TEXT-02 | "Waits for" shows raw state keys while the columns use words. | open |
| R2-7 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:106 | E4 | The period Select makes the Done column's header taller, so its cards start lower than the others. | open |
| R2-8 | P3 | standards | dashboard/src/lib/text/en.ts:139 | – | The text `plan.allEpics` is read by nothing since the epic Select went. | open |
| R2-9 | P3 | standards | dashboard/src/domain/board.ts:36 | – | `DEFERRED_PREFIX`'s comment names `scripts/status_rules.py`; it is defined in `scripts/ci/check_consistency.py`. | open |
| R2-10 | P3 | standards | dashboard/src/app/App.test.tsx:141 | – | The test name says the URL drops unknown values; the board ignores them and the URL keeps them. | open |
| R2-11 | P3 | spec | specs/687-plan-board-by-state/research.md:62 | – | R6's rationale still says matching titles in the browser would duplicate the rule. | open |
| R2-12 | P3 | spec | specs/687-plan-board-by-state/tasks.md:70 | – | T016 still describes an epic Select and toggle groups. | open |

Verdict: blocked
