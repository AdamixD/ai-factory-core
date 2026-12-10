# Review record: 524-agent-cost

## Round 1 – 2026-12-10 – `ce0075ef`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:353 | UX-TABLE-03, UX-TABLE-07, E3 | The Cost columns of the usage table and of Delivery's merged table (DeliveryPage.tsx:349) are text columns: USD amounts are start-aligned without tabular figures, and the sortable column sorts as text ("$9.50" after "$10.00", "unknown" in the middle). | open |
| R1-2 | P1 | ui | dashboard/e2e/delivery.spec.ts:13 | AC US1/1, AC US1/3, AC US2/2, FR-24, ADR-0037 | `checkState` captures the viewport only and no new test scrolls into view: the Agent cost tiles, the merged table's Cost column, the per-tool token split and cost, the total with its label and the unknown total naming Copilot are in no checked screenshot. | open |
| R1-3 | P1 | ui | dashboard/e2e/__screenshots__/delivery.spec.ts/ | FR-24, ADR-0037, T029 | The changed screens (the commits label, the usage table, the total) and the new state "execution card with an unknown cost" have no new baselines; they must come from CI or the pinned container. | open |
| R1-4 | P1 | spec | docs/adr/ADR-0106-the-agent-cost-is-computed-at-read-time-from-a-managed-price-table-as-a-range-at-list-prices.md:29 | FR-22, FR-60 | ADR-0106 (lines 29, 103, 113), plan.md:43 and research.md:21 cite FR-22 for the dashboard's offline mode; FR-22 is deprecated (→ FR-60) and was about `factory_status.py`. | open |
| R1-5 | P1 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:334 | FR-013, SC-002, AC US1/3 | A tool row with an unknown cost shows a bare "unknown" without `tool.cost.reason`; with two unknown tools the second reason never appears, and tools not measured say "unknown" without a reason. | open |
| R1-6 | P2 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:340 | E4, ui-patterns | The usage table has 13 columns: at 1280 px Active is cut and Waiting and Unattributed are off-screen without a scroll cue, and the cost sits in the middle of the row. | open |
| R1-7 | P2 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:274 | ADR-0097 | Without a price table both cost tiles say "No sample"; the other tiles say "Unavailable" when their source is missing. | open |
| R1-8 | P2 | standards | scripts/tests/test_factory_dashboard.py:1132 | – | The cost-rule tests, the fixture and the UI tests rest on the committed rates, so a routine rate update (docs/tech.md) breaks them; only the completeness test should read the committed table. | open |
| R1-9 | P2 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:401 | FR-013, AC US1/4 | The estimate label and the subscription note appear only when the total is known; a row with a dollar amount beside an unknown tool has neither. | open |
| R1-10 | P2 | spec | docs/tech.md:1617 | II | "Dashboard application and local mode" does not describe the cost section, the Cost column, the card's token split, costs, label and note, "< 1 min" or the commits label. | open |
| R1-11 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:353 | UX-TABLE-01 | The Cost column's `strong` variant renders "unknown" bold while the other unknown cells are muted. | open |
| R1-12 | P3 | ui | dashboard/src/lib/text/en.ts:386 | UX-TEXT-02 | "Total cost: unknown: the Usage: line has no per-model tokens" has two colons and an unstyled `Usage:`. | open |
| R1-13 | P3 | standards | scripts/session_sources/aggregate.py:22 | – | `ZERO` and the null `Usage` depend on the number and order of the fields; build them from `fields(Usage)`. | open |
| R1-14 | P3 | standards | dashboard/src/lib/text/en.ts:385 | – | `execution.costEstimate` repeats `delivery.costDescription` word for word (also in pl.ts). | open |
| R1-15 | P3 | standards | dashboard/src/lib/text/text.test.ts:604 | – | The assertion on `pl.execution.commits` compares a constant with its own literal. | open |
| R1-16 | P3 | standards | scripts/factory_dashboard.py:831 | – | `median(...) or 0` has a fallback that never runs. | open |
| R1-17 | P3 | standards | docs/adr/README.md:146 | – | The "Refined by" cells of ADR-0096 and ADR-0097 lack the space before `ADR-0106`. | open |
| R1-18 | P3 | spec | dashboard/src/test/dashboard.fixture.json | T006, T014 | The fixture has one range cost and n = 1 in every window, and there is no exact-cost end-to-end state, although T006 and T014 name them. | open |
| R1-19 | P3 | spec | specs/524-agent-cost/tasks.md:185 | T034, T035 | T034 (the checks, the react init smoke) and T035 (quickstart) are open. | open |

Verdict: blocked
