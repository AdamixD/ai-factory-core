# Review record: 643-alarms-status-semantics

## Round 1 – 2026-12-12 – `957a2639`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | stacks/react/catalogue/ui/progress.tsx:45 | E8, ADR-0036 | The catalogue progress bar animates its indicator's width (`transition-[width]`, written by `postprocess.py`) at the default duration; E8 allows only transform and opacity (the sidebar width and the toast stack excepted) and motion tokens for every state change, and the component reaches every product. | fixed in `71cc7b3b` |
| R1-2 | P1 | spec | dashboard/e2e/__screenshots__/; stacks/react/template/e2e/__screenshots__/catalogue.spec.ts/ | FR-020, AC US4/2 | No baseline changed in the range although Overview, the registers, Delivery, the execution card and the showcase look different, and the three new states have none; T036 moves them to CI `e2e:accept` after the push. | fixed in `59a624cc` |
| R1-3 | P1 | spec | dashboard/src/features/delivery/DeliveryPage.tsx:316 | FR-013, spec Edge Cases | `dailySeries` writes 0 for each day without a merge, so a window without a merge draws a flat line along zero under Merges; the spec says it draws nothing. | fixed in `71cc7b3b` |
| R1-4 | P1 | ui | stacks/react/catalogue/blocks/sparkline.tsx:19 | AC US3/6, FR-013 | The lead-time sparkline joins only neighbouring non-null days and draws no dots, so merges on days apart give an empty 32 px band or a stray tick (delivery-in-7-days, delivery-in-90-days). | fixed in `71cc7b3b` |
| R1-5 | P1 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:291 | FR-011 | The change line wraps with the arrow alone on its first line and can break inside a duration ("before: 1 d 9" / "h"). | fixed in `71cc7b3b` |
| R1-6 | P2 | standards | stacks/react/catalogue/README.md:45 | AGENTS.md, FR-20 | Step 3's CLI `add` list lacks `progress` and `chart`, so the next CLI upgrade by the procedure would not regenerate them. | fixed in `71cc7b3b` |
| R1-7 | P2 | spec | specs/643-alarms-status-semantics/spec.md:317 | data-model.md "Sparkline series" | spec.md, data-model.md and T026 define a sparkline day as a UTC calendar day; the code, research R11 and docs/tech.md use 24-hour periods ending at the window's end. | fixed in `71cc7b3b` |
| R1-8 | P2 | spec | scripts/factory_dashboard.py:1365 | spec Edge Cases, ADR-0115 | Counts are `null` only when the previous window ends before the history's first merge; a previous window the history covers only partly compares a partial count without saying so. | fixed in `71cc7b3b` |
| R1-9 | P2 | ui | stacks/react/catalogue/ui/progress.tsx:45; dashboard/src/features/overview/OverviewPage.tsx:145 | ADR-0113 | The catalogue progress indicator is a thin primary-blue bar against the colour budget; the dashboard gets grey only through a structural selector (`*:*:bg-muted-foreground`). | fixed in `71cc7b3b` |
| R1-10 | P2 | ui | dashboard/src/features/overview/OverviewPage.tsx:215 | WCAG 1.4.1 | The blocker rows' internal links (collisions, proposed decisions) are in the text colour with an underline on hover only: nothing marks them as links. | fixed in `71cc7b3b` |
| R1-11 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:153 | – | The `"±"` branch of `sign` in `ChangeLine` can never run. | fixed in `71cc7b3b` |
| R1-12 | P3 | standards | dashboard/src/lib/view.tsx:24 | – | The retired link look is made by `INLINE_LINK_LOOK.replace(…)`, which silently stops matching if the constant changes. | fixed in `71cc7b3b` |
| R1-13 | P3 | standards | dashboard/src/app/App.test.tsx:12 | – | Three test files repeat the same lazy-route warm-up `beforeAll` and its comment. | fixed in `71cc7b3b` |
| R1-14 | P3 | spec | stacks/react/catalogue/README.md:19 | II | The `blocks/` paragraph does not name the sparkline block or the chart library. | fixed in `71cc7b3b` |
| R1-15 | P3 | spec | specs/643-alarms-status-semantics/plan.md:40 | research.md R8 | The plan makes the execution card lazy too; R8, T031 and `routes.tsx` keep it eager. | fixed in `71cc7b3b` |
| R1-16 | P3 | spec | specs/643-alarms-status-semantics/contracts/catalogue-parts.md:7 | – | The contract says the sparkline test is not copied and the block has no npm dependencies; the registry copies the test and lists `cn` and `recharts`. | fixed in `71cc7b3b` |
| R1-17 | P3 | spec | specs/643-alarms-status-semantics/tasks.md:109 | – | T019 names `Shell.test.tsx`; the register tests are in `App.test.tsx`, and the sort by highest severity has no test. | fixed in `59a624cc` |
| R1-18 | P3 | ui | dashboard/src/lib/text/en.ts:370 | AC US3/4 | "No comparison: a value is unknown" does not say which value is missing on tiles whose current value is shown. | fixed in `71cc7b3b` |
| R1-19 | P3 | ui | dashboard/src/features/overview/OverviewPage.tsx:214 | – | The collisions row says its count twice ("2 at risk" and "2 collisions between open pull requests"). | fixed in `71cc7b3b` |

Verdict: blocked

## Round 2 – 2026-12-12 – `59a624cc`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | dashboard/src/app/Delivery.test.tsx:89 | AC US3/1 | No Delivery test or e2e state renders an "up is better" measure that grew (an up arrow in the success colour with "better" and the previous value) since the release window's case became "no earlier value"; only the domain test covers it. | fixed in `e1953517` |
| R2-2 | P3 | spec | dashboard/src/features/delivery/DeliveryPage.tsx:270 | FR-012 | No page test shows a tile's line when the current value is missing (the `none` texts); only the previous side is rendered. | fixed in `e1953517` |
| R2-3 | P3 | spec | dashboard/src/lib/text/en.ts:272 | FR-015, spec Edge Cases | The Graph legend's info entry still reads "In progress, ready or open" (and in Polish) though US-55 gives item nodes the computed state `in-review`, which is info. | fixed in `e1953517` |
| R2-4 | P3 | standards | dashboard/src/lib/text/en.ts:382 | – | `compare()` returns `no-previous` only with `of: "previous"`, so the `none["no-previous"]` texts can never show and repeat `nonePrevious`; the type still allows the impossible pair. | fixed in `e1953517` |
| R2-5 | P3 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:299 | – | When the change line wraps, its second line starts with the separator ("· before: 50%"). | fixed in `e1953517` |

Verdict: pass with remarks

## Round 3 – 2026-12-12 – `e1953517`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-12 – `3fb0c268`

Kind: technical – ci: the Dashboard app check (run 48960511209) failed on the two baselines of "graph opened from a relation", which still showed the Graph legend's old info wording.

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-12 – `a28d3bbc`

Kind: technical – ci: the Template smoke check (run 48961610704) failed on the two baselines "dialog open, reduced motion" of the template's motion.spec.ts, whose page behind the dialog the showcase's new section moves.

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

