# Research: Short-table selection with a maximum number of rows

Every product decision was settled by the feature grilling (spec › Clarifications). This file
records the technical decisions the plan adds, read from the code at `4e250c0`.

## R1 – Where the short mode lives

- **Decision**: A new file `blocks/data-table/short-table.tsx` with the component `ShortTable`
  and its types; `DataTable` in `data-table.tsx` becomes a dispatcher: `mode: "short"` renders
  `ShortTable`, the other modes render the present implementation, renamed to an internal
  `PagedTable` without behaviour change.
- **Rationale**: `DataTable` calls `useUrlState(search)` and the server hook unconditionally;
  the short mode has no `search`, so it cannot run through the same body without breaking the
  rules of hooks or faking a schema. A separate component keeps the paged code untouched (its
  tests and baselines stay as they are) and keeps both files readable (data-table.tsx is 436
  lines).
- **Alternatives considered**: A flag inside the existing body (needs a dummy `search`, writes
  nothing to the URL only by convention, and mixes two state models); a separate exported block
  `ShortTable` (rejected by the grilling: one `DataTable` with a third `mode`, so UX-TABLE-01
  stays "use the data-table block").

## R2 – Sorting without the URL

- **Decision**: `useState<SortingState>` in `ShortTable`, `enableMultiSort: false`,
  `sortDescFirst: false`, the same `features` and column helpers (`SortHeader` reads
  `column.getCanSort()` and the column's sort state, so it works with local state unchanged).
- **Rationale**: UX-TABLE-07 is about the header, one column and ascending first; UX-FILTER-01
  (state in the URL) applies to search, filters and pages, which the short mode does not have.
  A short table on a detail page must not write to that page's address (spec edge case).
- **Alternatives considered**: Sort in the URL (rejected in grilling: the short table is part of
  a parent record's page, and two tables on a page would collide).

## R3 – Selection limit and the order of rows

- **Decision**: TanStack row selection with `enableRowSelection: (row) => selectedCount < max ||
  row.getIsSelected()`; no header checkbox (the header cell holds a screen-reader-only text from
  the dictionary, so the header is not empty for axe). The ticked rows passed to `href` are
  `table.getRowModel().rows.filter((row) => row.getIsSelected()).map((row) => row.original)` –
  the display order after sorting. A selection key whose row is no longer in `data` is ignored
  (counted only through the row model) and pruned on the next change.
- **Rationale**: The row model is already sorted, so table order comes for free; disabling via
  `enableRowSelection` keeps the checkbox's `disabled` state and TanStack's own guard in sync
  (a programmatic toggle beyond the maximum is refused too).
- **Alternatives considered**: Selection order (rejected in grilling); a "select all" header
  (rejected in grilling).

## R4 – The action: link or disabled button, and its reason

- **Decision**: Above the table a row with the action and the hint. Within [min, max] the
  action is `ButtonLink` (navigation block) to the path from `href(rows)`; outside it is a
  `Button` with `disabled` and `aria-describedby` pointing to the hint. The hint is one
  `aria-live="polite"` text: `selectCount(min, max)` · `selectedOfMax(n, max)`. Every disabled
  row checkbox also has `aria-describedby` to the hint.
- **Rationale**: UX-ACT-04 (navigating controls are links) and UX-ACT-05 (a disabled control has
  its reason visible nearby); a link cannot be disabled, so the disabled state is a button with
  the same label and icon. One live region announces each change once.
- **Alternatives considered**: An always-enabled link that explains on click (UX-ACT-05's
  SHOULD) – rejected in grilling for a fixed-count action, where the count is the explanation.

## R5 – `href` returns a path with an optional query string

- **Decision**: `ButtonLink` gains optional `search` and `hash` properties passed to TanStack
  `Link`; `ShortTable` splits the string from `href` with `new URL(path, "http://local")` into
  `pathname`, the search parameters (as an object of strings) and the hash. To verify first in
  implement: if TanStack Router 1.170.46 already resolves a query string inside `to`, keep
  `ButtonLink` unchanged and pass the string as `to`. A unit test covers a `href` with a query
  (`/versions/compare?left=2&right=4`) either way.
- **Verified (T001, 2026-12-07)**: in a scratch product (`factory_init`, `npm ci`, TanStack Router
  1.170.46) `ButtonLink to="/a?b=1&c=x%20y#h"` renders `href="/a?b=1&c=x%20y#h"` and a click
  lands on path `/a` with search `{ b: 1, c: "x y" }` and hash `h`. The router resolves a query
  string and a hash inside `to`, so `ButtonLink` stays unchanged and `ShortTable` passes the
  string from `href` as `to` (no `search` / `hash` properties, no split with `new URL`).
- **Rationale**: The pilot's comparison page takes the versions as parameters; the property
  stays a plain string the product builds, and the router adapter stays the only place that
  knows the router (ADR-0035).
- **Alternatives considered**: `href` returning TanStack's typed `{ to, params, search }`
  (leaks the router into the block's API, against ADR-0035); `useNavigateTo` on a button click
  (a button that navigates breaks UX-ACT-04).

## R6 – The 25-row limit

- **Decision**: `export const SHORT_MODE_LIMIT = 25` in `search.ts` beside `CLIENT_MODE_LIMIT`,
  exported from `index.ts`; in `ShortTable` an effect reports `console.error` when
  `import.meta.env.DEV && data.length > SHORT_MODE_LIMIT`; every row is still shown. The same
  effect reports `max < 1` or `min > max` (then `max = Math.max(1, max)`,
  `min = Math.min(min, max)`).
- **Rationale**: The grilling chose a rule, not a cut. `CLIENT_MODE_LIMIT` today is only
  documented; the short mode adds a development error because a short table above the limit is
  the exact misuse the rule guards against. `import.meta.env.DEV` is Vite's flag, true under
  Vitest, so the unit test sees the error with `vi.spyOn(console, "error")`; a production build
  drops the branch.
- **Alternatives considered**: Throwing (breaks a product page over a soft rule); truncating
  (hides data); a lint rule (cannot see runtime data length).

## R7 – Dictionary keys

- **Decision**: Three keys under `table` in `en.ts` and `pl.ts`:
  - `selectCount(min, max)`: "Select 2" when min = max, otherwise "Select 1 to 3" –
    pl "Zaznacz 2" / "Zaznacz od 1 do 3";
  - `selectedOfMax(n, max)`: "2 of 2 selected" – pl "Zaznaczono 2 z 2";
  - `selection`: the header text for screen readers, "Selection" – pl "Zaznaczenie".
  The row checkbox reuses `selectRow(label)`; loading reuses `states.loading`; the error uses
  `ErrorState`'s default text (`states.errorDescription`), not `table.errorDescription`, which
  mentions search and filters.
- **Rationale**: Every visible text comes from a dictionary (ADR-0036); the i18n test compares
  keys and kinds of values. The separator " · " is layout, not a text.

## R8 – Showcase, reference application and baselines

- **Decision (showcase)**: A new section "Short table" right after "Data table" in
  `CatalogueShowcase.tsx`: "Versions of FM-1042", four rows (version, status, changed by), a
  selection of `max: 2` and the action `{ label: "Compare", icon: GitCompareIcon, min: 2, href:
  (rows) => "/catalogue?compare=" + ids }`. `catalogue.spec.ts` adds "Short table" to the
  at-rest loop and a state "short table at the maximum" after ticking two versions.
- **Decision (reference application)**: No change to `src/features/`. The README asks for
  showcase and reference-app states "when it changes what a screen does"; no screen of the
  reference application (tasks list, new task, activity, settings) is a short list of one
  parent record, so the short mode changes none of them. Adding one would mean a new detail
  screen in the template every product starts from – scope this item does not need; the
  showcase and the unit tests cover the mode.
- **Decision (baselines, ADR-0053)**: New baselines come from CI: after the implementation
  commit, the maintainer's yes for a push of `feat/151-short-table-selection`, then
  `gh workflow run ci.yml --ref feat/151-short-table-selection`; the `Template smoke` job fails
  on the missing snapshots and uploads the artefact `baselines`; in `stacks/react/template/`
  run `npm run e2e:accept -- <run id>`, look at the images, commit them. Expected: four new
  images (`at-rest-short-table-{light,dark}.png`, `short-table-at-the-maximum-{light,dark}.png`)
  and possibly changed images of states whose viewport now shows part of the new section
  (`at-rest-data-table-*`, `data-table-*`); every changed image is reviewed as intended or the
  layout is fixed. `npm run e2e:update` (Docker) only where it renders the whole suite.
