# Review record: 151-short-table-selection

## Round 1 – 2026-12-07 – `57a9d80`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | stacks/react/catalogue/blocks/data-table/short-table.tsx:236 | UX-ACT-01, E10 | The short table's action is always drawn in the primary (default) button style with no option to change it; on the parent record's detail page, which has its own primary action in `PageHeader`, the block produces a second primary action. | open |
| R1-2 | P1 | ui | stacks/react/template/e2e/catalogue.spec.ts:76 | AC US2/1, AC US2/3 | End-to-end tests reach only two short-table states (at rest with a selection, at the maximum); no `checkState` covers a short table without selection, or its loading, error-with-retry and empty states, so no screenshot or axe scan judges them. | open |
| R1-3 | P2 | standards | stacks/react/catalogue/blocks/data-table/short-table.tsx:158 | – | The data-row motion rendering and the header with `aria-sort` are copied from `PagedTable` in data-table.tsx instead of being shared through body-rows.tsx; the copy has already lost the comment on why `x` returns to 0. | open |
| R1-4 | P3 | spec | stacks/react/catalogue/blocks/data-table/short-table.tsx:109 | T010 | Ticked IDs that leave `data` are pruned only on the next selection change, so a removed row that returns (for example after a refetch) comes back ticked. | open |
| R1-5 | P3 | spec | design/UX.md:137 | FR-010 | UX-ACT-05 › Implemented by still names only the form-page and data-table blocks, not the short mode. | open |

Verdict: blocked
