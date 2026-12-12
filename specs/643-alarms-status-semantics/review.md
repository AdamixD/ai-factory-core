# Review record: 643-alarms-status-semantics

## Round 1 – 2026-12-12 – `957a2639`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | stacks/react/catalogue/ui/progress.tsx:45 | E8, ADR-0036 | The catalogue progress bar animates its indicator's width (`transition-[width]`, written by `postprocess.py`) at the default duration; E8 allows only transform and opacity (the sidebar width and the toast stack excepted) and motion tokens for every state change, and the component reaches every product. | open |
| R1-2 | P1 | spec | dashboard/e2e/__screenshots__/; stacks/react/template/e2e/__screenshots__/catalogue.spec.ts/ | FR-020, AC US4/2 | No baseline changed in the range although Overview, the registers, Delivery, the execution card and the showcase look different, and the three new states have none; T036 moves them to CI `e2e:accept` after the push. | open |
| R1-3 | P1 | spec | dashboard/src/features/delivery/DeliveryPage.tsx:316 | FR-013, spec Edge Cases | `dailySeries` writes 0 for each day without a merge, so a window without a merge draws a flat line along zero under Merges; the spec says it draws nothing. | open |
| R1-4 | P1 | ui | stacks/react/catalogue/blocks/sparkline.tsx:19 | AC US3/6, FR-013 | The lead-time sparkline joins only neighbouring non-null days and draws no dots, so merges on days apart give an empty 32 px band or a stray tick (delivery-in-7-days, delivery-in-90-days). | open |
| R1-5 | P1 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:291 | FR-011 | The change line wraps with the arrow alone on its first line and can break inside a duration ("before: 1 d 9" / "h"). | open |
| R1-6 | P2 | standards | stacks/react/catalogue/README.md:45 | AGENTS.md, FR-20 | Step 3's CLI `add` list lacks `progress` and `chart`, so the next CLI upgrade by the procedure would not regenerate them. | open |
| R1-7 | P2 | spec | specs/643-alarms-status-semantics/spec.md:317 | data-model.md "Sparkline series" | spec.md, data-model.md and T026 define a sparkline day as a UTC calendar day; the code, research R11 and docs/tech.md use 24-hour periods ending at the window's end. | open |
| R1-8 | P2 | spec | scripts/factory_dashboard.py:1365 | spec Edge Cases, ADR-0115 | Counts are `null` only when the previous window ends before the history's first merge; a previous window the history covers only partly compares a partial count without saying so. | open |
| R1-9 | P2 | ui | stacks/react/catalogue/ui/progress.tsx:45; dashboard/src/features/overview/OverviewPage.tsx:145 | ADR-0113 | The catalogue progress indicator is a thin primary-blue bar against the colour budget; the dashboard gets grey only through a structural selector (`*:*:bg-muted-foreground`). | open |
| R1-10 | P2 | ui | dashboard/src/features/overview/OverviewPage.tsx:215 | WCAG 1.4.1 | The blocker rows' internal links (collisions, proposed decisions) are in the text colour with an underline on hover only: nothing marks them as links. | open |
| R1-11 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:153 | – | The `"±"` branch of `sign` in `ChangeLine` can never run. | open |
| R1-12 | P3 | standards | dashboard/src/lib/view.tsx:24 | – | The retired link look is made by `INLINE_LINK_LOOK.replace(…)`, which silently stops matching if the constant changes. | open |
| R1-13 | P3 | standards | dashboard/src/app/App.test.tsx:12 | – | Three test files repeat the same lazy-route warm-up `beforeAll` and its comment. | open |
| R1-14 | P3 | spec | stacks/react/catalogue/README.md:19 | II | The `blocks/` paragraph does not name the sparkline block or the chart library. | open |
| R1-15 | P3 | spec | specs/643-alarms-status-semantics/plan.md:40 | research.md R8 | The plan makes the execution card lazy too; R8, T031 and `routes.tsx` keep it eager. | open |
| R1-16 | P3 | spec | specs/643-alarms-status-semantics/contracts/catalogue-parts.md:7 | – | The contract says the sparkline test is not copied and the block has no npm dependencies; the registry copies the test and lists `cn` and `recharts`. | open |
| R1-17 | P3 | spec | specs/643-alarms-status-semantics/tasks.md:109 | – | T019 names `Shell.test.tsx`; the register tests are in `App.test.tsx`, and the sort by highest severity has no test. | open |
| R1-18 | P3 | ui | dashboard/src/lib/text/en.ts:370 | AC US3/4 | "No comparison: a value is unknown" does not say which value is missing on tiles whose current value is shown. | open |
| R1-19 | P3 | ui | dashboard/src/features/overview/OverviewPage.tsx:214 | – | The collisions row says its count twice ("2 at risk" and "2 collisions between open pull requests"). | open |

Verdict: blocked
