# Review record: 070-catalogue-states

## Round 1 – 2026-12-01 – `8af3327`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | stacks/react/template/e2e/states.spec.ts | AC US1/5 | The Polish loading and error states are neither asserted nor captured: every new unit assertion renders `en`, no e2e state checks them in Polish, and `pl.ts` texts are covered only by the key-parity test (also found by axis spec at `blocks/i18n/pl.ts:34`). | fixed in `028f173` |
| R1-2 | P2 | spec | specs/070-catalogue-states/tasks.md:9 | I | No task is marked done; the red run of T001 (SC-001) and the implementation notes are not recorded. | fixed in `028f173` |
| R1-3 | P2 | spec | stacks/react/managed/ci.yml:518 | I | The re-render steps (`if-no-files-found: error`, upload gated by `images`, annotation in the render step), the `block: "center"` scroll and the rounding of `transform` / `absolute` positioners deviate from plan decisions 4, 5 and 7 without a recorded note. | fixed in `028f173` |
| R1-4 | P2 | spec | design/UX.md:178 | FR-007 | UX-STATE-03 "Checked by" does not name the new template test of the settings page while loading. | fixed in `028f173` |
| R1-5 | P2 | spec | docs/adr/ADR-0037-ui-review-and-quality-gates.md:152 | VII | The accepted ADR's consequences line is edited; plan decision 6 asks for the maintainer's approval, and no approval is recorded in the spec. | fixed in `028f173` |
| R1-6 | P2 | spec | skills/af-ui/SKILL.md:27 | II | `af-ui` and `stacks/react/sections/structure.md:48` send every loading state to the states block; `FormPageLoading` is not mentioned, so a product agent would repeat the defect. | fixed in `028f173` |
| R1-7 | P2 | standards | stacks/react/template/src/features/settings/WorkspaceSettingsPage.test.tsx:22 | – | The test title promises "no table rows" but nothing asserts it. | fixed in `028f173` |
| R1-8 | P3 | ui | stacks/react/catalogue/blocks/form-page/form-page.tsx:474 | UX-STATE-03 | Field skeletons (`max-w-md`) are wider and the sections taller than the loaded settings form; the content moves slightly when it arrives. | fixed in `028f173` |
| R1-9 | P3 | ui | stacks/react/template/src/app/CatalogueShowcase.tsx:635 | E6 | In the showcase cell the full-bleed footer of `FormPageLoading` covers the cell's rounded bottom corners. | fixed in `028f173` |
| R1-10 | P3 | ui | stacks/react/template/e2e/tasks.spec.ts:85 | FR-006 | The comment says the row count is "above the toast"; the toast covers the rest of the footer in "after delete". | fixed in `028f173` |
| R1-11 | P3 | standards | stacks/react/catalogue/blocks/data-table/data-table.tsx:362 | – | `Pagination`'s props kept their old indentation inside the new conditional. | fixed in `028f173` |

Verdict: blocked

## Round 2 – 2026-12-01 – `de2763c`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | specs/070-catalogue-states/tasks.md:31 | AC US2/3 | The re-render step's outcome and job-summary line have no test and no recorded check; only the "baselines uploaded" branch ran in CI. | fixed in `5ec50df` |
| R2-2 | P2 | standards | docs/adr/ADR-0037-ui-review-and-quality-gates.md:152 | VII | The bullet states "at most 250" and then "the limit is 25"; a reader must work out which limit is current. | fixed in `5ec50df` |
| R2-3 | P3 | standards | stacks/react/managed/ci.yml:88 | – | The two copies of the render step differ: only core's has the "no test-results" guard, so a product run that failed before a comparison reports "the re-render failed". | fixed in `5ec50df` |
| R2-4 | P3 | spec | design/UX.md:184 | FR-007 | UX-STATE-04 "Checked by" omits the two Polish unit tests, and its new entries break the grouping (unit, then e2e). | fixed in `5ec50df` |
| R2-5 | P3 | spec | specs/070-catalogue-states/plan.md:55 | V | The Constitution Check says "no skill change"; the range edits `skills/af-ui/SKILL.md` (R1-6) and the plan does not list it. | fixed in `5ec50df` |
| R2-6 | P3 | ui | stacks/react/catalogue/blocks/form-page/form-page.tsx:345 | UX-STATE-03 | The settings page moves about 15 px when the form arrives; the doc comment promises it "does not move". | fixed in `5ec50df` |

Verdict: blocked

## Round 3 – 2026-12-01 – `5ec50df`

Axes: spec, standards, ui

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | .github/workflows/ci.yml:106 | – | Under `bash -eo pipefail`, `find e2e/__screenshots__` fails when the directory is missing, so the step stops before writing `images=` and the summary line; the same in `stacks/react/managed/ci.yml`. | open |
| R3-2 | P3 | ui | stacks/react/template/e2e/__screenshots__/states.spec.ts/polish-tasks-error-light.png | UX-TEXT-01 | The Polish error baselines show the block texts in Polish and the reference application's own labels in English (as R6-19 of #61). | open |
| R3-3 | P3 | ui | stacks/react/template/e2e/tasks.spec.ts:85 | – | In "after delete" the toast covers the right half of the footer; only the asserted row count is visible. | open |

Verdict: pass with remarks

## CI record (T013, SC-003, SC-004)

Runs of `ci.yml` through `workflow_dispatch`, job `Template smoke` in the pinned container
(`https://github.com/AdamixD/ai-factory-core/actions/runs/<id>`), `maxDiffPixels: 25`,
`threshold: 0.01`, popup positions rounded by `checkState`:

- Baselines: 46752181497 (at `096cb51`, the fix) failed on the changed states and uploaded
  `baselines`, accepted in `8af3327`; 46756978748 (at `028f173`, round 1 fixes) failed on the
  new Polish states and the showcase, accepted in `de2763c`.
- Verification and a first control series at `8af3327`: 46755402741, 46755422645,
  46755440478, 46755457573 – all green.
- Control series at the final rendered configuration (`de2763c`; later commits change no
  rendered output: tests, workflows, docs and a doc comment): 46760338492, 46760355693,
  46760377182 – all green, no differing pixel reported, no flaky test.
- One-token change (SC-003): throwaway branch `exp/70-token-change` from `8af3327`
  (`primary` oklch(0.205 0 0) → oklch(0.25 0 0) in `design/DESIGN.md` and the generated
  `tokens.css`), run 46755945172 – `Template smoke` failed, 17 tests, 2,295 to 7,956 differing
  pixels per capture; the re-render passed and uploaded `baselines`. The branch was deleted.
- SC-004: the limit is 25 pixels (was 250); the noise that needed 250 (the Select popup's
  sub-pixel position, run 46727180505 of #61) is removed by rounding popup positions.
- T015: review rounds 1–3 above; round 3 has no P0 or P1.
