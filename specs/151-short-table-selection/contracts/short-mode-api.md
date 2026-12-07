# Contract: the short mode of `DataTable`

Public API of the data-table block (`@/components/blocks/data-table` in a product) after this
feature. Field rules: [data-model.md](../data-model.md).

```ts
import type { LucideIcon } from "lucide-react";

/** Above this many rows a short table is a misuse: use client or server mode (UX-TABLE-02). */
export const SHORT_MODE_LIMIT = 25;

export interface ShortAction<TData> {
  label: string;
  icon?: LucideIcon;
  /** The fewest ticked rows the action takes; default 1, at most `max`. */
  min?: number;
  /** The path to open for the ticked rows, in table order (UX-ACT-04). */
  href: (rows: TData[]) => string;
  /** The page's one primary action (UX-ACT-01); default false: a secondary (outline) button. */
  primary?: boolean;
}

export interface ShortSelection<TData> {
  /** The most rows a user can tick; the other checkboxes are disabled at the maximum. */
  max: number;
  action: ShortAction<TData>;
}

export interface ShortTableProps<TData extends RowData> {
  mode: "short";
  label: string;
  columns: DataColumn<TData>[];
  /** All rows; `undefined` while loading. At most SHORT_MODE_LIMIT (25) rows of one parent record. */
  data: TData[] | undefined;
  getRowId: (row: TData) => string;
  rowLabel: (row: TData) => string;
  empty: ReactNode;
  error?: boolean;
  onRetry?: () => void;
  /** Tick up to `max` rows for one navigating action (opt-in, UX-TABLE-06). */
  selection?: ShortSelection<TData>;
}

export type DataTableProps<TData extends RowData, TFilter extends string> =
  | ClientTableProps<TData, TFilter>
  | ServerTableProps<TData, TFilter>
  | ShortTableProps<TData>;
```

Exports added to `blocks/data-table/index.ts`: `SHORT_MODE_LIMIT`, `type ShortAction`,
`type ShortSelection`, `type ShortTableProps`. `ClientTableProps` and `ServerTableProps` are
unchanged.

## Navigation block

`ButtonLink` keeps its present properties and gains (only if R5's check shows TanStack does
not resolve a query string inside `to`):

```ts
search?: Record<string, string>;
hash?: string;
```

## Rendered structure (what tests and products can rely on)

- With `selection`: above the table a group with the action – `link` named `action.label`
  within [min, max], otherwise a disabled `button` with the same name and
  `aria-describedby` → the hint, both in the outline style unless `action.primary` (a short
  table usually sits on a detail page whose primary action is in `PageHeader`, UX-ACT-01) –
  and the hint text
  `"{selectCount(min, max)} · {selectedOfMax(n, max)}"` (`aria-live="polite"`).
- A first column of checkboxes named `selectRow(rowLabel(row))`; its header has only the
  screen-reader text `table.selection`; no "select all".
- No `searchbox`, no filter buttons, no "View" menu, no pagination, no bulk action toolbar.
- Column headers sort with `aria-sort`, ascending first; the URL does not change.

## Dictionary keys (`blocks/i18n/en.ts`, `pl.ts`, under `table`)

| Key | en | pl |
|---|---|---|
| `selectCount(min, max)` | "Select 2" / "Select 1 to 3" | "Zaznacz 2" / "Zaznacz od 1 do 3" |
| `selectedOfMax(n, max)` | "2 of 2 selected" | "Zaznaczono 2 z 2" |
| `selection` | "Selection" | "Zaznaczenie" |
