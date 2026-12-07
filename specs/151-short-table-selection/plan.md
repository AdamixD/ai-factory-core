# Implementation Plan: Short-table selection with a maximum number of rows

**Branch**: `feat/151-short-table-selection` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/151-short-table-selection/spec.md`

## Summary

Add a third mode to the catalogue's `DataTable`, `mode: "short"`: every row of a short list
(at most `SHORT_MODE_LIMIT = 25` rows of one parent record), local one-column sorting, the
loading / error / empty states, and an optional selection of at most `max` rows with one
navigating action (`ButtonLink` within [min, max], a disabled button with a visible reason
otherwise). The paged modes stay unchanged behind a dispatcher. Clarify UX-TABLE-02 and
UX-TABLE-06, name the mode and its tests in the table and action rules, add the mode to the
registry and the showcase, and take the new baselines from CI (ADR-0053). Decisions:
[research.md](research.md); API: [contracts/short-mode-api.md](contracts/short-mode-api.md).

## Technical Context

**Language/Version**: TypeScript 6.0.3, React 19.3.1 (catalogue blocks, `stacks/react/`)

**Primary Dependencies**: `@tanstack/react-table` 9.3.1 (row model, sorting, selection),
`@tanstack/react-router` 1.170.46 (through the navigation block only, ADR-0035), `motion`,
`lucide-react`, the catalogue components (`checkbox`, `button`, `table`, `skeleton`); no new
npm dependency

**Storage**: N/A (in-memory component state)

**Testing**: Vitest 5.1.2 + Testing Library next to the block (runs in every product and in
the Template smoke); Playwright with axe and visual baselines for the showcase
(`e2e/catalogue.spec.ts`); `scripts/tests/test_design_rules.py` for `design/UX.md`

**Target Platform**: product web apps built from the `react` stack (Vite 8.4.0)

**Project Type**: UI component library (catalogue block) shipped to products by `factory init`
and product sync

**Performance Goals**: none beyond the paged modes; at most 25 rows render without paging

**Constraints**: blocks import components only from `@/components/ui/*` and take every text
from the dictionaries; no change to `generator/`, `factory.lock`, `.github/workflows/` or
`docs/roadmap.md`; baselines rendered only in the pinned container (CI)

**Scale/Scope**: one new block file, one new test file, edits to 8 existing files, 4+ new
baseline images

## Constitution Check

*GATE: passed before Phase 0; re-checked after Phase 1 – no change.*

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – full path on `feat/151-short-table-selection`; clarify skipped by the maintainer's grilling (recorded under Clarifications); analyze and implement follow |
| II. `docs/` is the living state | Pass – no `docs/` file describes the data table's modes (the living state of the catalogue is `design/UX.md`, `registry.json` and the block's comments, all updated); FR-20 and the ADRs are unchanged |
| III. Stable identifiers | Pass – no new FR/NFR/ADR; UX-TABLE-02 and UX-TABLE-06 are clarified in place (same rule, wider wording; the MUST is kept) |
| IV. No fork of Spec Kit | Pass – no file under `.specify/` except `feature.json` (ignored) |
| V. One source, two agents | Pass – `skills/af-ui/SKILL.md` is the source; `factory_sync.py --check` confirms no generated drift |
| VI. Guardrails are checks | Pass – no `GR-*` rule changes; the UX rules keep their named checks (design-rules test) |
| VII. Decisions recorded | Pass – the decisions are feature-scoped (block option within ADR-0036); no ADR needed |
| VIII. English | Pass – everything in English except `pl.ts` (ADR-0036 exception) |
| Catalogue procedure (`AGENTS.md`, README "Add or change a block") | Pass – block + test, both dictionaries, registry item, showcase states, UX.md, design-rules test, Template smoke |

## Project Structure

### Documentation (this feature)

```text
specs/151-short-table-selection/
├── spec.md
├── checklists/requirements.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/short-mode-api.md
└── tasks.md
```

### Source Code (repository root)

```text
stacks/react/catalogue/
├── blocks/data-table/
│   ├── short-table.tsx          # NEW: ShortTable, ShortTableProps, ShortSelection, ShortAction
│   ├── short-table.test.tsx     # NEW: Vitest tests of the short mode
│   ├── data-table.tsx           # DataTableProps union + dispatcher; body renamed PagedTable
│   ├── search.ts                # SHORT_MODE_LIMIT
│   └── index.ts                 # new exports
├── blocks/navigation.tsx        # ButtonLink search/hash (only if R5 needs it)
├── blocks/i18n/en.ts, pl.ts     # selectCount, selectedOfMax, selection
└── registry.json                # data-table item: description + two files
stacks/react/template/
├── src/app/CatalogueShowcase.tsx            # section "Short table"
└── e2e/
    ├── catalogue.spec.ts                    # at rest + "short table at the maximum"
    └── __screenshots__/catalogue.spec.ts/   # new (and changed) baselines from CI
design/UX.md                                 # UX-TABLE-01/02/06/07, UX-ACT-04/05
skills/af-ui/SKILL.md                        # block map: short list → DataTable mode "short"
```

**Structure Decision**: The short mode is a sibling component of the paged table inside the
data-table block (research R1); products import it only through `DataTable` and the index.

## Design

1. **Dispatcher** (`data-table.tsx`): `DataTable` checks `props.mode === "short"` before any
   hook and returns `<ShortTable {...props} />`; otherwise `<PagedTable {...props} />` – the
   present body, unchanged. The header comment names the third mode.
2. **ShortTable** (`short-table.tsx`): `useTable` with the same `features`, `data ?? []`,
   local `sorting` and `rowSelection` state, `enableMultiSort: false`, `sortDescFirst: false`,
   `enableRowSelection` per row (R3), no pagination, filtering or column visibility state. Body
   states reuse the paged table's views: skeleton rows (3 rows, announced once with
   `states.loading`), `ErrorState` with the default text and `onRetry`, the `empty` node,
   then the rows with the same row motion. Extract `StateRow` / `LoadingRows` from
   `data-table.tsx` into a shared module only if both files need them unchanged; otherwise
   export them from `data-table.tsx` (no behaviour change for the paged modes).
3. **Selection column**: header = sr-only `t.table.selection`; cell = `Checkbox` with
   `aria-label={t.table.selectRow(rowLabel(row))}`, `disabled={!row.getCanSelect()}`,
   `aria-describedby` → hint id when disabled.
4. **Action row** (with `selection`): `n` = ticked rows in the row model; `min` and `max`
   normalised (R6). Within [min, max]: `ButtonLink` (`variant` outline, or default when
   `action.primary`, UX-ACT-01; `size="sm"`) to the
   split path of `action.href(rows)` (R5), rows in table order; otherwise `Button disabled`
   in the same variant with `aria-describedby` → hint. Hint: `<p id aria-live="polite" className="text-muted-foreground
   text-sm tabular-nums">{selectCount} · {selectedOfMax}</p>`. While loading or failed: the
   disabled button and the hint with 0.
5. **Limit and misuse**: one effect reports `console.error` in development for
   `data.length > SHORT_MODE_LIMIT`, `max < 1`, `min > max` (R6).
6. **Dictionaries**: three keys in `en.ts` and `pl.ts` (R7); the i18n test needs no change.
7. **Registry**: the `data-table` item lists `short-table.tsx` and `short-table.test.tsx`
   (`registry:block`, targets under `src/components/blocks/data-table/`) and its description
   adds "a short mode for up to 25 rows of one parent record with local sorting and a
   selection of at most N rows for one navigating action".
8. **UX standard** (`design/UX.md`, version unchanged like earlier rule edits):
   - UX-TABLE-01 › Implemented by: add "`mode: \"short\"` for short lists of one parent record".
   - UX-TABLE-02 › Rule: "Lists MUST be paged with 25 rows by default (10, 25, 50, 100), showing
     the number of rows and the page of all pages; a list of at most 25 records of one parent
     record MAY use the short mode of the data table instead, which is not paged."; Implemented
     by: add "`mode: \"short\"` and `SHORT_MODE_LIMIT` (data-table block)"; Checked by: add the
     short-table tests "shows every row of a short table without a toolbar, selection or
     paging" and "reports a short table above the limit in development and still shows every
     row".
   - UX-TABLE-06 › Rule: "… and a new search, filter, sort or page MUST clear the selection; in
     the short mode every row stays visible, so a sort keeps it."; Implemented by: add
     "`selection` of the short mode"; Checked by: add "keeps the selection of a short table
     when it is sorted".
   - UX-TABLE-07 › Implemented by: add "local sorting of the short mode"; Checked by: add
     "sorts a short table ascending first without changing the address".
   - UX-ACT-04 › Implemented by: add "the action of the short mode (`ButtonLink`)"; Checked by:
     add "opens the action's link with the ticked rows in table order".
   - UX-ACT-01 › Implemented by: add "the action of the short mode is secondary (outline) unless
     `primary` is set"; Checked by: add "draws the action as a secondary button unless it is the
     page's one primary action (UX-ACT-01)"; keep `review (ui)`.
   - UX-ACT-05 › Implemented by: name the short mode; Checked by: add "disables the unticked
     rows at the maximum and says why next to the action"; keep `review (ui)`.
   Check lines use `unit: web/src/components/blocks/data-table/short-table.test.tsx › <title>`.
9. **Showcase** (R8): section "Short table" after "Data table" with the description "The
   data-table block in short mode: every row, local sorting, at most two ticked versions for
   one action."; four versions of FM-1042 with `textColumn` (strong), `statusColumn` and
   `textColumn`; `selection={{ max: 2, action: { label: "Compare", icon: GitCompareIcon, min: 2,
   href: (rows) => \`/catalogue?compare=${rows.map((row) => row.id).join(",")}\` } }}`.
   Section "Short table states" after it: four short tables of versions without a selection –
   at rest, loading (`data` undefined), failed (`error`, `onRetry`) and empty (`data` []).
10. **End-to-end** (`catalogue.spec.ts`): add "Short table" to the at-rest loop; after the data
    table steps, scroll to the section, tick two versions, expect the link "Compare" and two
    disabled checkboxes, `checkState(page, "short table at the maximum")`, untick both.
    Then scroll to "Short table states", expect no checkbox in the table at rest, `aria-busy`
    on the loading one, the alert with "Try again" (no mention of filters) and the empty state,
    and `checkState(page, "short table without a selection, loading, failed and empty")`.
11. **Reference application**: unchanged (R8 – no screen of it is a short list of one parent
    record; a new detail screen would widen the template beyond this item).
12. **Agent guidance**: `skills/af-ui/SKILL.md` step 2 maps "a short list of one parent record
    (≤ 25 rows, optionally tick N for one action) → `DataTable` `mode: \"short\"`".
13. **Baselines** (ADR-0053, `docs/runbooks/visual-baselines.md`): after the implementation
    commit and the maintainer's yes for a push of the branch, `gh workflow run ci.yml --ref
    feat/151-short-table-selection`; the `Template smoke` job uploads `baselines`; in
    `stacks/react/template/` run `npm run e2e:accept -- <run id>`, review and commit. Expected
    new: `at-rest-short-table-{light,dark}.png`, `short-table-at-the-maximum-{light,dark}.png`,
    `short-table-without-a-selection-loading-failed-and-empty-{light,dark}.png`;
    possibly changed: captures whose viewport now reaches the new section.

## Out of scope

Non-navigating actions in short mode; a short-table threshold for server mode; formula-maker's
adoption (after the next core release via product sync); `generator/`, `factory.lock`,
`.github/workflows/`, `docs/roadmap.md` (none is needed).

## Complexity Tracking

No constitution violation.
