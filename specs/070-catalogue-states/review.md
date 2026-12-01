# Review record: 070-catalogue-states

## Round 1 – 2026-12-01 – `8af3327`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | stacks/react/template/e2e/states.spec.ts | AC US1/5 | The Polish loading and error states are neither asserted nor captured: every new unit assertion renders `en`, no e2e state checks them in Polish, and `pl.ts` texts are covered only by the key-parity test (also found by axis spec at `blocks/i18n/pl.ts:34`). | open |
| R1-2 | P2 | spec | specs/070-catalogue-states/tasks.md:9 | I | No task is marked done; the red run of T001 (SC-001) and the implementation notes are not recorded. | open |
| R1-3 | P2 | spec | stacks/react/managed/ci.yml:518 | I | The re-render steps (`if-no-files-found: error`, upload gated by `images`, annotation in the render step), the `block: "center"` scroll and the rounding of `transform` / `absolute` positioners deviate from plan decisions 4, 5 and 7 without a recorded note. | open |
| R1-4 | P2 | spec | design/UX.md:178 | FR-007 | UX-STATE-03 "Checked by" does not name the new template test of the settings page while loading. | open |
| R1-5 | P2 | spec | docs/adr/ADR-0037-ui-review-and-quality-gates.md:152 | VII | The accepted ADR's consequences line is edited; plan decision 6 asks for the maintainer's approval, and no approval is recorded in the spec. | open |
| R1-6 | P2 | spec | skills/af-ui/SKILL.md:27 | II | `af-ui` and `stacks/react/sections/structure.md:48` send every loading state to the states block; `FormPageLoading` is not mentioned, so a product agent would repeat the defect. | open |
| R1-7 | P2 | standards | stacks/react/template/src/features/settings/WorkspaceSettingsPage.test.tsx:22 | – | The test title promises "no table rows" but nothing asserts it. | open |
| R1-8 | P3 | ui | stacks/react/catalogue/blocks/form-page/form-page.tsx:474 | UX-STATE-03 | Field skeletons (`max-w-md`) are wider and the sections taller than the loaded settings form; the content moves slightly when it arrives. | open |
| R1-9 | P3 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:635 | E6 | In the showcase cell the full-bleed footer of `FormPageLoading` covers the cell's rounded bottom corners. | open |
| R1-10 | P3 | ui | stacks/react/template/e2e/tasks.spec.ts:85 | FR-006 | The comment says the row count is "above the toast"; the toast covers the rest of the footer in "after delete". | open |
| R1-11 | P3 | standards | stacks/react/catalogue/blocks/data-table/data-table.tsx:362 | – | `Pagination`'s props kept their old indentation inside the new conditional. | open |

Verdict: blocked
