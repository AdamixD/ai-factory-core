import {
  type ColumnDef,
  type RowData,
  columnFacetingFeature,
  columnFilteringFeature,
  columnVisibilityFeature,
  createFacetedRowModel,
  createFacetedUniqueValues,
  createFilteredRowModel,
  createPaginatedRowModel,
  createSortedRowModel,
  rowPaginationFeature,
  rowSelectionFeature,
  rowSortingFeature,
  sortFn_alphanumeric,
  sortFn_basic,
  sortFn_text,
  tableFeatures,
} from "@tanstack/react-table";

// The TanStack Table v9 features of every data table (ai-factory-core ADR-0036). Only the
// built-ins the block uses are registered, so the table code stays small.

/** What a column tells the table besides its data. */
export interface DataColumnMeta {
  /** Name of the column in the view options and in labels; defaults to a string header. */
  label?: string;
  /** Numbers and amounts align to the end (UX-TABLE-03). */
  align?: "start" | "end";
}

/** A faceted filter keeps the rows whose value is one of the chosen values. */
function filterFn_oneOf(row: { getValue: (columnId: string) => unknown }, columnId: string, chosen: unknown): boolean {
  return !Array.isArray(chosen) || chosen.length === 0 || chosen.includes(String(row.getValue(columnId)));
}
filterFn_oneOf.autoRemove = (chosen: unknown) => !Array.isArray(chosen) || chosen.length === 0;

export const features = tableFeatures({
  rowSortingFeature,
  columnFilteringFeature,
  columnFacetingFeature,
  rowPaginationFeature,
  rowSelectionFeature,
  columnVisibilityFeature,
  sortedRowModel: createSortedRowModel(),
  filteredRowModel: createFilteredRowModel(),
  paginatedRowModel: createPaginatedRowModel(),
  facetedRowModel: createFacetedRowModel(),
  facetedUniqueValues: createFacetedUniqueValues(),
  sortFns: { alphanumeric: sortFn_alphanumeric, basic: sortFn_basic, text: sortFn_text },
  filterFns: { oneOf: filterFn_oneOf },
  columnMeta: {} as DataColumnMeta,
});

export type Features = typeof features;

/** A column of a data table; build columns with the helpers of `columns.tsx`. */
export type DataColumn<TData extends RowData> = ColumnDef<Features, TData>;
