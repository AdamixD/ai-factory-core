# Review record: 622-live-plan-state

## Round 1 – 2026-12-12 – `d187bf84`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/features/plan/PlanPage.tsx:89 | FR-006, E8, ADR-0036 | The busy mark is the catalogue's Spinner (`animate-spin`), which no style stops under `prefers-reduced-motion`; it stays on screen while checks or a session run, so it keeps moving when the user asks for reduced motion, against FR-006 ("stops under reduced motion") and E8. | fixed in `7ea1076b` |
| R1-2 | P1 | ui | dashboard/src/lib/view.tsx:177 | UX-STATE-03 | The board's loading skeleton still draws 4 columns (`xl:grid-cols-4`) while the board has 5 columns in another grid, so the layout jumps when the data arrives. | fixed in `7ea1076b` |
| R1-3 | P1 | ui | dashboard/e2e/plan.spec.ts | AC US4/3, AC US2/2, AC US2/3, AC US1/6 | Visible end states have no end-to-end scenario with `checkState`: an issue missing from an uncut live list in Done, a rowless Task without an epic in Now, an unclaimed rowless Bug in Ready, a `done` row with an open issue in In progress. | fixed in `7ea1076b` |
| R1-4 | P1 | ui | dashboard/e2e/__screenshots__/delivery.spec.ts/execution-card-of-a-version-1-record-light.png | FR-24, ADR-0037 | The execution card baselines changed (the page scrolled about 5 px) with no change to Delivery or the execution card in the range and no explanation; keep the old baselines or say why. | fixed in `7ea1076b` |
| R1-5 | P1 | spec | specs/622-live-plan-state/spec.md:228 | FR-006, AC US1/2, AC US5/1 | The spec (clarification, AC US1/2, US5, FR-006) still requires a pulse, while the code, research.md and docs/tech.md use the Spinner; the spec was not amended. | fixed in `7ea1076b` |
| R1-6 | P2 | standards | scripts/tracker_sync.py:1182 | ADR-0117 | Helpers of the rule are still duplicated: `tracker_sync._label_names` repeats `item_state.label_names` (used for the Bug intake check), `_assignees` only wraps `item_state.assignees`, and `factory_dashboard._label_list` re-implements the label normalisation. | fixed in `7ea1076b` |
| R1-7 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:118 | FR-005, E4 | Five columns share one row only from 1536 px (`2xl`); at 1280 px In review and Done wrap below, so the board's left-to-right flow is lost and the new column falls below the fold. | fixed in `7ea1076b` |
| R1-8 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:277 | ADR-0113 | A rowless issue's type is an outline Badge with GitHub's type name; the colour budget says issue types are grey icons (`TypeIcon`). | fixed in `7ea1076b` |
| R1-9 | P2 | spec | specs/622-live-plan-state/tasks.md:121 | – | T034 and T035 are unchecked although T034's work is in the range, and nothing records that T035 ran. | carried: R2-2 |
| R1-10 | P3 | standards | dashboard/src/domain/state.ts:41 | – | `PullFacts.merged` is declared but never set or read. | fixed in `7ea1076b` |
| R1-11 | P3 | standards | dashboard/src/api/live.ts:101 | – | `INTAKE_LABEL` duplicates `INTAKE` of `@/domain/state`, which `live.ts` already imports. | fixed in `7ea1076b` |
| R1-12 | P3 | standards | dashboard/src/features/plan/PlanPage.tsx:157 | – | The local `checksOf(dashboard, numbers)` shares its name with `checksOf(runs, statuses)` of `domain/dashboard.ts`; the variable `pulse` is still named after the replaced pulse. | fixed in `7ea1076b` |
| R1-13 | P3 | standards | dashboard/e2e/live.spec.ts:110 | – | The "plan, live" scenario repeats the open-issue filter of `openIssues` in `e2e/scenario.ts`. | fixed in `7ea1076b` |
| R1-14 | P3 | ui | dashboard/src/lib/text/en.ts:124 | – | The column count's accessible name reads "1 items". | fixed in `7ea1076b` |
| R1-15 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:189 | – | The work branch in the status line is in the body font; the dashboard shows branch names in monospace. | fixed in `7ea1076b` |
| R1-16 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:90 | – | While busy the grey spinner replaces the tone dot, so a stale claim's line loses its warning tone. | fixed in `7ea1076b` |
| R1-17 | P3 | spec | docs/roadmap.md:119 | CR-031 | US-55's FR column lacks FR-54, which CR-031 amends. | fixed in `7ea1076b` |
| R1-18 | P3 | spec | docs/requirements/changes.md:45 | ADR-0117 | CR-031's Impact names ADR-0062 and ADR-0109 as refined but not ADR-0097. | fixed in `7ea1076b` |
| R1-19 | P3 | spec | specs/622-live-plan-state/plan.md:84 | – | The plan's structure does not name `docs/structure.md`, `dashboard/e2e/scenario.ts` or the execution-card baselines. | carried: R2-5 |

Verdict: blocked

## Round 2 – 2026-12-12 – `9c946632`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | specs/622-live-plan-state/spec.md:244 | FR-006, ADR-0113, E10 | The amended FR-006 and docs/tech.md say the stale claim's badge is the board's only tint, and a comment in `StatusLine` calls it "the one tinted mark"; but the colour budget tints failing checks (`destructive`) and `needs-clarification` (`warning`) too, as the screenshots show. The text, not the screen, is wrong. | fixed in `e1a26174` |
| R2-2 | P2 | spec | specs/622-live-plan-state/tasks.md:122 | – | T035 is still unchecked and nothing records that the AGENTS.md checks and the quickstart scenarios ran. | fixed in `eea7bc1e` |
| R2-3 | P2 | standards | dashboard/src/features/plan/PlanPage.tsx:78 | ADR-0036 | A local `useReducedMotion` rebuilds the reduced-motion hook with `matchMedia`; the catalogue reads the setting through `useReducedMotion` of `motion/react`, so the board should use the same source (and not shadow its name). | fixed in `e1a26174` |
| R2-4 | P2 | standards | dashboard/src/app/App.test.tsx:116 | – | The delta deleted the view test "switches the horizon in the URL", the only assertion that a card whose state differs from its column shows that state (US-07's `needs-clarification`). | fixed in `e1a26174` |
| R2-5 | P3 | spec | specs/622-live-plan-state/plan.md:84 | – | The plan's structure still does not name the execution-card baselines this branch touched. | fixed in `e1a26174` |
| R2-6 | P3 | spec | specs/622-live-plan-state/spec.md:92 | AC US1/1 | Old wording remains: US1's Independent Test ("claimed by @alice"), tasks.md T014 and line 48 (dots, card tint), quickstart.md:37 ("claimed by @…"), plan.md:14 and :97 ("header dots"). | fixed in `e1a26174` |
| R2-7 | P3 | standards | docs/tech.md:1755 | – | A rewrapped line of the "Live states" paragraph runs to 160 characters. | fixed in `e1a26174` |
| R2-8 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:122 | – | The column headings are `StatusBadge` pills like the badges on the cards, so the header row no longer stands above the cards. | carried: R3-1 |

Verdict: blocked

## Round 3 – 2026-12-12 – `eea7bc1e`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | ui | dashboard/src/features/plan/PlanPage.tsx:126 | – | The column headings are `StatusBadge` pills like the badges on the cards, so the header row no longer stands above the cards. | deferred: #679 |
| R3-2 | P3 | spec | specs/622-live-plan-state/tasks.md:122 | – | T035 names "the quickstart scenarios", but its record lists only the checks; the offline print (§2) and the local run by eye (§4) are not recorded. | deferred: #679 |
| R3-3 | P3 | standards | specs/622-live-plan-state/tasks.md:48 | – | US1's rewritten Independent Test line runs to 187 characters, then wraps to a 27-character line. | deferred: #679 |
| R3-4 | P3 | standards | dashboard/src/features/plan/PlanPage.tsx:168 | – | The rewrapped doc comment of `StatusLine` breaks early (a 63-character line among lines of about 114). | deferred: #679 |

Verdict: pass with remarks
