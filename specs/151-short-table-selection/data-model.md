# Data model: Short-table selection

The block holds no stored data; these are the properties and the in-memory state of the short
mode. Types and signatures: [contracts/short-mode-api.md](contracts/short-mode-api.md).

## ShortTableProps (the `mode: "short"` variant of `DataTableProps`)

| Field | Constraint |
|---|---|
| `ShortTableProps.mode` | literal `"short"` |
| `ShortTableProps.label` | required, non-empty; the table's accessible name |
| `ShortTableProps.columns` | required; built with the column helpers; keep identity between renders |
| `ShortTableProps.data` | `undefined` while loading; at most `SHORT_MODE_LIMIT` (25) rows – above it a development console error, every row still shown |
| `ShortTableProps.getRowId` | required; unique and stable per row |
| `ShortTableProps.rowLabel` | required; names a row for screen readers |
| `ShortTableProps.empty` | required; the empty state for `data.length === 0` |
| `ShortTableProps.error` | optional boolean; `true` shows the error state and wins over `data` |
| `ShortTableProps.onRetry` | optional; the retry of the error state |
| `ShortTableProps.selection` | optional; absent = read-only list without a checkbox column |

Not accepted in short mode (type error): `search`, `filters`, `searchPlaceholder`, `actions`,
`fetchPage`, `searchText`.

## ShortSelection

| Field | Constraint |
|---|---|
| `ShortSelection.max` | required integer ≥ 1; below 1 → development error, treated as 1 |
| `ShortSelection.action` | required; exactly one action |

## ShortAction

| Field | Constraint |
|---|---|
| `ShortAction.label` | required verb phrase (UX-ACT-01), e.g. "Compare" |
| `ShortAction.icon` | optional `LucideIcon`, shown before the label |
| `ShortAction.primary` | optional boolean, default `false`: the action is a secondary (outline) button; `true` draws it in the primary style, only where it is the page's one primary action (UX-ACT-01) |
| `ShortAction.min` | optional integer, default 1, 1 ≤ `min` ≤ `max`; `min > max` → development error, treated as `max` |
| `ShortAction.href` | required `(rows: TData[]) => string`; a product path, optionally with a query string and hash; `rows` are the ticked rows in table order, `min ≤ rows.length ≤ max` |

## In-memory state of ShortTable

| State | Rule |
|---|---|
| sorting | one column or none; starts empty (data order); ascending first; not in the URL |
| row selection | a set of row IDs; only IDs present in `data` count; a sort keeps it; never more than `max` |
| ticked count `n` | rows of the row model that are selected |
| action state | link when `min ≤ n ≤ max`, otherwise a disabled button; both outline unless `primary` |
| checkbox state | an unticked row's checkbox is disabled when `n = max`, or while loading or failed (no rows) |

## SHORT_MODE_LIMIT

`25` – exported from `search.ts` and the block index; documented on `ShortTableProps.data` and
in UX-TABLE-02.
