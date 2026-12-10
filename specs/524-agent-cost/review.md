# Review record: 524-agent-cost

## Round 1 – 2026-12-10 – `ce0075ef`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:353 | UX-TABLE-03, UX-TABLE-07, E3 | The Cost columns of the usage table and of Delivery's merged table (DeliveryPage.tsx:349) are text columns: USD amounts are start-aligned without tabular figures, and the sortable column sorts as text ("$9.50" after "$10.00", "unknown" in the middle). | fixed in `d29eb917` |
| R1-2 | P1 | ui | dashboard/e2e/delivery.spec.ts:13 | AC US1/1, AC US1/3, AC US2/2, FR-24, ADR-0037 | `checkState` captures the viewport only and no new test scrolls into view: the Agent cost tiles, the merged table's Cost column, the per-tool token split and cost, the total with its label and the unknown total naming Copilot are in no checked screenshot. | fixed in `d29eb917` |
| R1-3 | P1 | ui | dashboard/e2e/__screenshots__/delivery.spec.ts/ | FR-24, ADR-0037, T029 | The changed screens (the commits label, the usage table, the total) and the new state "execution card with an unknown cost" have no new baselines; they must come from CI or the pinned container. | fixed in `259088fb` |
| R1-4 | P1 | spec | docs/adr/ADR-0106-the-agent-cost-is-computed-at-read-time-from-a-managed-price-table-as-a-range-at-list-prices.md:29 | FR-22, FR-60 | ADR-0106 (lines 29, 103, 113), plan.md:43 and research.md:21 cite FR-22 for the dashboard's offline mode; FR-22 is deprecated (→ FR-60) and was about `factory_status.py`. | fixed in `d29eb917` |
| R1-5 | P1 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:334 | FR-013, SC-002, AC US1/3 | A tool row with an unknown cost shows a bare "unknown" without `tool.cost.reason`; with two unknown tools the second reason never appears, and tools not measured say "unknown" without a reason. | fixed in `d29eb917` |
| R1-6 | P2 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:340 | E4, ui-patterns | The usage table has 13 columns: at 1280 px Active is cut and Waiting and Unattributed are off-screen without a scroll cue, and the cost sits in the middle of the row. | fixed in `d29eb917` |
| R1-7 | P2 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:274 | ADR-0097 | Without a price table both cost tiles say "No sample"; the other tiles say "Unavailable" when their source is missing. | fixed in `d29eb917` |
| R1-8 | P2 | standards | scripts/tests/test_factory_dashboard.py:1132 | – | The cost-rule tests, the fixture and the UI tests rest on the committed rates, so a routine rate update (docs/tech.md) breaks them; only the completeness test should read the committed table. | fixed in `d29eb917` |
| R1-9 | P2 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:401 | FR-013, AC US1/4 | The estimate label and the subscription note appear only when the total is known; a row with a dollar amount beside an unknown tool has neither. | fixed in `d29eb917` |
| R1-10 | P2 | spec | docs/tech.md:1617 | II | "Dashboard application and local mode" does not describe the cost section, the Cost column, the card's token split, costs, label and note, "< 1 min" or the commits label. | fixed in `d29eb917` |
| R1-11 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:353 | UX-TABLE-01 | The Cost column's `strong` variant renders "unknown" bold while the other unknown cells are muted. | fixed in `d29eb917` |
| R1-12 | P3 | ui | dashboard/src/lib/text/en.ts:386 | UX-TEXT-02 | "Total cost: unknown: the Usage: line has no per-model tokens" has two colons and an unstyled `Usage:`. | carried: R2-3 |
| R1-13 | P3 | standards | scripts/session_sources/aggregate.py:22 | – | `ZERO` and the null `Usage` depend on the number and order of the fields; build them from `fields(Usage)`. | fixed in `d29eb917` |
| R1-14 | P3 | standards | dashboard/src/lib/text/en.ts:385 | – | `execution.costEstimate` repeats `delivery.costDescription` word for word (also in pl.ts). | fixed in `d29eb917` |
| R1-15 | P3 | standards | dashboard/src/lib/text/text.test.ts:604 | – | The assertion on `pl.execution.commits` compares a constant with its own literal. | fixed in `d29eb917` |
| R1-16 | P3 | standards | scripts/factory_dashboard.py:831 | – | `median(...) or 0` has a fallback that never runs. | fixed in `d29eb917` |
| R1-17 | P3 | standards | docs/adr/README.md:146 | – | The "Refined by" cells of ADR-0096 and ADR-0097 lack the space before `ADR-0106`. | fixed in `d29eb917` |
| R1-18 | P3 | spec | dashboard/src/test/dashboard.fixture.json | T006, T014 | The fixture has one range cost and n = 1 in every window, and there is no exact-cost end-to-end state, although T006 and T014 name them. | fixed in `d29eb917` |
| R1-19 | P3 | spec | specs/524-agent-cost/tasks.md:185 | T034, T035 | T034 (the checks, the react init smoke) and T035 (quickstart) are open. | fixed in `259088fb` |

Verdict: blocked

## Round 2 – 2026-12-10 – `259088fb`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | dashboard/src/features/delivery/values.tsx:81 | UX-TABLE-07, UX-TABLE-03 | `costColumn` sorts by the low end in USD with unknown costs last, but no test sorts a cost column holding a known, a range and an unknown cost. | fixed in `be605973` |
| R2-2 | P2 | spec | dashboard/src/features/delivery/DeliveryPage.tsx:249 | SC-002, AC US2/3 | The merged table's cost cell is built without `{ reason: true }`: an unknown cost there is a bare "unknown" although its reason is in the document. | fixed in `be605973` |
| R2-3 | P3 | ui | dashboard/src/lib/text/en.ts:386 | UX-TEXT-02 | `Usage:` in the reason "the Usage: line has no per-model tokens" is plain text in the lean card's cost cell and total, while the line above shows it as code. | fixed in `be605973` |
| R2-4 | P3 | spec | scripts/factory_dashboard.py:1374 | – | The `--prices FILE` option and `scripts/tests/fixtures/model_prices.json` are in docs/tech.md but in neither plan.md nor tasks.md. | fixed in `be605973` |
| R2-5 | P3 | standards | dashboard/src/features/delivery/values.tsx:56 | – | `CostCell.known` always equals `sort !== undefined`; the redundant field can drift. | fixed in `be605973` |
| R2-6 | P3 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:274 | E3 | A cost range breaks at the en dash over two lines of the large tile value. | fixed in `be605973` |
| R2-7 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:405 | ui-patterns | The "Tokens and cost" table has no visible heading and follows the hint about the first table's Unattributed column. | fixed in `be605973` |

Verdict: blocked

## Round 3 – 2026-12-10 – `99f717c1`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:332 | AC US2/3, FR-014, ADR-0056 | With the reason in Delivery's cost cell and table cells not wrapping, "unknown – the `Usage:` line has no per-model tokens" widens the merged pull requests table past the 1280 px viewport: the Cost header and the known cost of #10 are off-screen and the reason is cut (baseline delivery-merged-pull-requests-with-their-cost). | fixed in `cc94c4b6` |
| R3-2 | P1 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:280 | FR-014, E3, ADR-0056 | A cost range on a tile is `text-xl whitespace-nowrap` in a card with `overflow-hidden`: a range of four-digit amounts ("$1,163.75–$1,172.25", about 199 px against about 168 px) is clipped, hiding the high end of the window's total or median. | fixed in `cc94c4b6` |
| R3-3 | P3 | spec | scripts/factory_dashboard.py:685 | data-model.md | The contract's reason is now "the `Usage:` line has no per-model tokens"; data-model.md:74 and spec.md FR-010 (lines 173, 207) still quote it without the code marks. | carried: R4-2 |
| R3-4 | P3 | standards | dashboard/src/app/Delivery.test.tsx:97 | – | `expect(order().slice(2)).not.toContain("#11")` cannot fail once the line before passes; the order of the unknown cost #14 after the known rows is checked only indirectly. | carried: R4-3 |

Verdict: blocked

## Round 4 – 2026-12-10 – `314de5c0`

Escalated: Zgoda na rundy 4–5 (Recommended)

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | spec | dashboard/src/features/delivery/DeliveryPage.tsx:333 | SC-002, AC US2/3 | The delta drops `{ reason: true }` from the merged table's cost cell (undoing the R2-2 fix): an unknown cost on Delivery is a bare "unknown", its reason only on the linked execution card, and neither spec nor plan records this narrowing of SC-002 for the table. | deferred: #569 |
| R4-2 | P3 | spec | scripts/factory_dashboard.py:685 | data-model.md | The contract's reason is now "the `Usage:` line has no per-model tokens"; data-model.md:74 and spec.md FR-010 (lines 173, 207) still quote it without the code marks. | deferred: #569 |
| R4-3 | P3 | standards | dashboard/src/app/Delivery.test.tsx:97 | – | `expect(order().slice(2)).not.toContain("#11")` cannot fail once the line before passes; the order of the unknown cost #14 after the known rows is checked only indirectly. | deferred: #569 |
| R4-4 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:332 | – | The new comment ends with "(review round 3)": review history belongs in review.md, and the reason before it is enough. | deferred: #569 |

Verdict: pass with remarks
