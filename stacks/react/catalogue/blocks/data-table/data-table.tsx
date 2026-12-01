import {
  type ColumnFiltersState,
  type PaginationState,
  type RowData,
  type RowSelectionState,
  type SortingState,
  type Table as TanStackTable,
  type Updater,
  type ColumnVisibilityState,
  useTable,
} from "@tanstack/react-table";
import { cn } from "cn";
import { AnimatePresence, useReducedMotion } from "motion/react";
import * as m from "motion/react-m";
import { type ComponentProps, type ReactNode, useCallback, useEffect, useMemo, useState } from "react";
import { Checkbox } from "@/components/ui/checkbox";
import { MotionProvider, useMove } from "@/components/ui/motion";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { exit, spring } from "@/styles/motion";
import { useMessages } from "../i18n";
import { useUrlState } from "../navigation";
import { ErrorState, NoResults } from "../states";
import { type BulkAction, BulkActionBar } from "./bulk-actions";
import { FacetedFilter, type FilterOption } from "./faceted-filter";
import { type DataColumn, type Features, features } from "./features";
import { Pagination, PaginationSkeleton } from "./pagination";
import {
  formatSort,
  type PageSize,
  parseSort,
  type TablePage,
  type TableQuery,
  type TableSearch,
  type TableUrlState,
} from "./search";
import { Toolbar } from "./toolbar";
import { ViewOptions } from "./view-options";

// Data table (ai-factory-core ADR-0036, spec 063 FR-003, UX standard UX-TABLE-*, UX-FILTER-*):
// a list of records with search, faceted filters, sorting and pagination whose state lives in
// the URL (a copied link opens the same view; invalid values fall back to defaults), optional
// row selection with bulk actions, and the states of the UX standard (loading, error with
// retry, empty data set, no results). Client mode processes up to 1,000 rows in the browser;
// server mode asks the product's `fetchPage` for one page.

const MotionRow = m.create(TableRow);

export interface DataTableFilter {
  title: string;
  options: FilterOption[];
}

/**
 * `columns`, `filters`, `getRowId` and `rowLabel` should keep their identity between renders
 * (module constants or `useMemo`), like `fetchPage`; otherwise the table recomputes its models
 * on every render.
 */
interface CommonProps<TData extends RowData, TFilter extends string> {
  /** Accessible name of the table ("Tasks"). */
  label: string;
  columns: DataColumn<TData>[];
  /** The URL schema from `tableSearch`, the same one the route validates with. */
  search: TableSearch<TFilter>;
  getRowId: (row: TData) => string;
  /** Names a row for screen readers (selection checkbox, row actions): its code or title. */
  rowLabel: (row: TData) => string;
  /** Faceted filters, one per filtered column of `search`. */
  filters?: Record<TFilter, DataTableFilter>;
  searchPlaceholder?: string;
  /** Row selection with bulk actions (opt-in, UX-TABLE-06). */
  selection?: { actions: BulkAction<TData>[] };
  /** The state of an empty data set: say what will appear and offer to create it (EmptyState). */
  empty: ReactNode;
  /** Product actions in the toolbar, before the view options. */
  actions?: ReactNode;
}

export interface ClientTableProps<TData extends RowData, TFilter extends string> extends CommonProps<TData, TFilter> {
  mode: "client";
  /** All rows; `undefined` while loading. Up to 1,000 rows; above that use server mode (UX-TABLE-05). */
  data: TData[] | undefined;
  /** Loading failed: the error state with `onRetry`. */
  error?: boolean;
  onRetry?: () => void;
  /** The text the search looks in (default: every text and number of the row). */
  searchText?: (row: TData) => string;
}

export interface ServerTableProps<TData extends RowData, TFilter extends string> extends CommonProps<TData, TFilter> {
  mode: "server";
  /** Loads one page for the table's state; the product maps the query to its API. */
  fetchPage: (query: TableQuery) => Promise<TablePage<TData>>;
}

export type DataTableProps<TData extends RowData, TFilter extends string> = ClientTableProps<TData, TFilter> | ServerTableProps<TData, TFilter>;

function defaultSearchText(row: unknown): string {
  return Object.values(row as Record<string, unknown>)
    .filter((value) => typeof value === "string" || typeof value === "number")
    .join(" ");
}

function apply<T>(updater: Updater<T>, current: T): T {
  return typeof updater === "function" ? (updater as (value: T) => T)(current) : updater;
}

type Load<TData extends RowData> = { status: "loading" } | { status: "error" } | { status: "ready"; page: TablePage<TData> };

/**
 * Server mode: loads the page of the current query; a newer query wins over a slower answer.
 * `fetchPage` must keep its identity between renders (a module function or `useCallback`).
 */
function useServerPage<TData extends RowData>(fetchPage: ((query: TableQuery) => Promise<TablePage<TData>>) | undefined, query: TableQuery) {
  const json = JSON.stringify(query);
  const [attempt, setAttempt] = useState(0);
  const key = `${json}#${attempt}`;
  const [state, setState] = useState<{ key: string; load: Load<TData> } | null>(null);
  useEffect(() => {
    if (!fetchPage) return;
    let current = true;
    const done = `${json}#${attempt}`;
    fetchPage(JSON.parse(json) as TableQuery).then(
      (page) => current && setState({ key: done, load: { status: "ready", page } }),
      () => current && setState({ key: done, load: { status: "error" } }),
    );
    return () => {
      current = false;
    };
  }, [fetchPage, json, attempt]);
  const load: Load<TData> = state?.key === key ? state.load : { status: "loading" };
  return { load: fetchPage ? load : null, retry: () => setAttempt((n) => n + 1) };
}

export function DataTable<TData extends RowData, TFilter extends string = never>(props: DataTableProps<TData, TFilter>) {
  const { label, columns, search, getRowId, rowLabel, filters, searchPlaceholder, selection, empty, actions } = props;
  const t = useMessages();
  const move = useMove();
  const reduceMotion = useReducedMotion();
  const [url, setUrl] = useUrlState(search);
  // The selection belongs to one query: a new query starts a new selection, so bulk actions never
  // act on rows the user cannot see.
  const [selected, setSelected] = useState<{ key: string; rows: RowSelectionState }>({ key: "", rows: {} });
  const [columnVisibility, setColumnVisibility] = useState<ColumnVisibilityState>({});

  // ---- valid state from the URL ----------------------------------------------------------
  const sortable = useMemo(
    () => new Set(columns.filter((column) => column.enableSorting !== false).map((column) => column.id ?? "")),
    [columns],
  );
  const sorting: SortingState = useMemo(() => {
    const sort = parseSort(url.sort);
    return sort && sortable.has(sort.id) ? [sort] : [];
  }, [url.sort, sortable]);
  const filterValues = useMemo(() => {
    const values = {} as Record<TFilter, string[]>;
    for (const name of search.filters) {
      const allowed = new Set(filters?.[name]?.options.map((option) => option.value));
      values[name] = (url[name] as string[]).filter((value) => allowed.has(value));
    }
    return values;
  }, [url, search.filters, filters]);
  const columnFilters: ColumnFiltersState = search.filters
    .filter((name) => filterValues[name].length)
    .map((name) => ({ id: name, value: filterValues[name] }));

  const query: TableQuery = {
    q: url.q,
    page: url.page,
    size: url.size,
    sort: sorting[0] ?? null,
    filters: Object.fromEntries(search.filters.map((name) => [name, filterValues[name]])),
  };
  const queryKey = JSON.stringify(query);

  // ---- data --------------------------------------------------------------------------------
  const server = useServerPage(props.mode === "server" ? props.fetchPage : undefined, query);
  const clientData = props.mode === "client" ? props.data : undefined;
  const searchText = props.mode === "client" ? props.searchText : undefined;
  const searched = useMemo(() => {
    if (!clientData) return undefined;
    const needle = url.q.trim().toLocaleLowerCase();
    if (!needle) return clientData;
    const text = searchText ?? defaultSearchText;
    return clientData.filter((row) => text(row).toLocaleLowerCase().includes(needle));
  }, [clientData, url.q, searchText]);

  const serverPage = server.load?.status === "ready" ? server.load.page : undefined;
  const rows = props.mode === "client" ? (searched ?? []) : (serverPage?.rows ?? []);
  const loading = props.mode === "client" ? clientData === undefined && !props.error : server.load?.status === "loading";
  const failed = props.mode === "client" ? Boolean(props.error) : server.load?.status === "error";

  const rowSelection = selected.key === queryKey ? selected.rows : {};
  const setRowSelection = useCallback(
    (updater: Updater<RowSelectionState>) => setSelected((current) => ({ key: queryKey, rows: apply(updater, current.key === queryKey ? current.rows : {}) })),
    [queryKey],
  );

  const pagination: PaginationState = useMemo(() => ({ pageIndex: url.page - 1, pageSize: url.size }), [url.page, url.size]);
  const allColumns = useMemo(
    () => (selection ? [selectColumn<TData>(rowLabel), ...columns] : columns),
    [selection, columns, rowLabel],
  );

  const onSortingChange = useCallback(
    (updater: Updater<SortingState>) => {
      const next = apply(updater, sorting)[0] ?? null;
      setUrl({ sort: formatSort(next), page: 1 } as Partial<TableUrlState<TFilter>>);
    },
    [sorting, setUrl],
  );
  const onPaginationChange = useCallback(
    (updater: Updater<PaginationState>) => {
      const next = apply(updater, pagination);
      setUrl({ page: next.pageIndex + 1, size: next.pageSize as PageSize } as Partial<TableUrlState<TFilter>>);
    },
    [pagination, setUrl],
  );

  const table = useTable({
    features,
    columns: allColumns,
    data: rows,
    getRowId: (row) => getRowId(row),
    state: { sorting, columnFilters, pagination, rowSelection, columnVisibility },
    onSortingChange,
    onPaginationChange,
    onRowSelectionChange: setRowSelection,
    onColumnVisibilityChange: setColumnVisibility,
    enableMultiSort: false,
    sortDescFirst: false, // every column sorts ascending first, then descending (UX-TABLE-07)
    autoResetPageIndex: false, // the page lives in the URL; the table falls back on its own
    enableRowSelection: Boolean(selection),
    manualSorting: props.mode === "server",
    manualFiltering: props.mode === "server",
    manualPagination: props.mode === "server",
    rowCount: props.mode === "server" ? (serverPage?.total ?? 0) : undefined,
  });

  const total = props.mode === "server" ? (serverPage?.total ?? 0) : table.getFilteredRowModel().rows.length;
  const pages = Math.max(1, Math.ceil(total / url.size));

  // ---- fall back to valid defaults (an outdated link) ---------------------------------------
  useEffect(() => {
    const patch: Record<string, unknown> = {};
    if (url.sort && !sorting.length) patch.sort = search.defaults.sort;
    for (const name of search.filters) {
      if ((url[name] as string[]).length !== filterValues[name].length) patch[name] = filterValues[name];
    }
    const known = props.mode === "client" ? clientData !== undefined : serverPage !== undefined;
    if (known && url.page > pages) patch.page = 1;
    if (Object.keys(patch).length) setUrl(patch as Partial<TableUrlState<TFilter>>, { replace: true });
  }, [url, sorting.length, filterValues, pages, props.mode, clientData, serverPage, search, setUrl]);

  const filtered = Boolean(url.q) || columnFilters.length > 0;
  const reset = () =>
    setUrl({ q: "", page: 1, ...Object.fromEntries(search.filters.map((name) => [name, []])) } as Partial<TableUrlState<TFilter>>);
  const visibleRows = table.getRowModel().rows;
  const selectedRows = table.getSelectedRowModel().rows.map((row) => row.original);
  const columnCount = table.getVisibleLeafColumns().length;

  // Every view of the body (loading, error, empty, no results, rows) is a child of one
  // AnimatePresence, so a state gives way to the rows with motion (FR-006): a state view fades in
  // and leaves at once (nothing stale stays on screen or in the DOM), and the rows enter on the
  // small spring; only the first view after mounting is still.
  const fade = { initial: { opacity: 0 }, animate: { opacity: 1 }, exit: { opacity: 0, transition: { duration: 0 } }, transition: spring.small };
  let body: ReactNode;
  if (failed) {
    body = (
      <StateRow key="state-error" columns={columnCount} motion={fade}>
        <ErrorState description={t.table.errorDescription} onRetry={props.mode === "client" ? props.onRetry : server.retry} />
      </StateRow>
    );
  } else if (loading) {
    body = (
      <LoadingRows key="state-loading" columns={columnCount} rows={Math.min(url.size, visibleRows.length || 10)} label={t.states.loading} motion={fade} />
    );
  } else if (!visibleRows.length) {
    body = (
      <StateRow key={filtered ? "state-no-results" : "state-empty"} columns={columnCount} motion={fade}>
        {filtered ? <NoResults onClear={reset} /> : empty}
      </StateRow>
    );
  } else {
    body = visibleRows.map((row) => (
      <MotionRow
        key={row.id}
        data-state={row.getIsSelected() ? "selected" : undefined}
        layout={reduceMotion ? false : "position"}
        // x returns to 0 too: a row that comes back while it is still leaving (a sort, then a
        // page) resumes from its exit values, and a property missing here would stay there.
        initial={{ opacity: 0, ...move({ x: 0, y: -8 }) }}
        animate={{ opacity: 1, ...move({ x: 0, y: 0 }) }}
        exit={{ opacity: 0, ...move({ x: 24 }), transition: exit }}
        transition={spring.small}
      >
        {row.getVisibleCells().map((cell) => (
          <TableCell key={cell.id} className={cell.column.columnDef.meta?.align === "end" ? "text-right" : undefined}>
            <table.FlexRender cell={cell} />
          </TableCell>
        ))}
      </MotionRow>
    ));
  }

  return (
    <div className={cn("flex flex-col gap-3", selectedRows.length > 0 && "pb-16")}>
      <Toolbar
        query={url.q}
        onQuery={(q) => setUrl({ q, page: 1 } as Partial<TableUrlState<TFilter>>, { replace: true })}
        placeholder={searchPlaceholder}
        filtered={filtered}
        onReset={reset}
        actions={actions}
        view={<ViewOptions table={table} />}
        filters={search.filters.map((name) =>
          filters?.[name] ? (
            <FacetedFilter
              key={name}
              title={filters[name].title}
              options={filters[name].options}
              selected={filterValues[name]}
              onChange={(values) => setUrl({ [name]: values, page: 1 } as Partial<TableUrlState<TFilter>>)}
              counts={props.mode === "client" ? table.getColumn(name)?.getFacetedUniqueValues() : undefined}
            />
          ) : null,
        )}
      />
      <div className="overflow-hidden rounded-lg border">
        <MotionProvider>
          <Table aria-label={label} aria-busy={loading || undefined}>
            <TableHeader className="bg-muted/50">
              {table.getHeaderGroups().map((group) => (
                <TableRow key={group.id}>
                  {group.headers.map((header) => {
                    const sorted = header.column.getIsSorted();
                    return (
                      <TableHead
                        key={header.id}
                        aria-sort={sorted === "asc" ? "ascending" : sorted === "desc" ? "descending" : undefined}
                        className={header.column.columnDef.meta?.align === "end" ? "text-right" : undefined}
                      >
                        {header.isPlaceholder ? null : <table.FlexRender header={header} />}
                      </TableHead>
                    );
                  })}
                </TableRow>
              ))}
            </TableHeader>
            <TableBody>
              <AnimatePresence initial={false} mode="popLayout">
                {body}
              </AnimatePresence>
            </TableBody>
          </Table>
        </MotionProvider>
      </div>
      {/* The footer reports only what is known: a skeleton while loading, nothing after a failure. */}
      {failed ? null : loading ? (
        <PaginationSkeleton />
      ) : (
        <Pagination
          page={Math.min(url.page, pages)}
          pages={pages}
          size={url.size}
          total={total}
          selected={selectedRows.length}
          onPage={(page) => setUrl({ page } as Partial<TableUrlState<TFilter>>)}
          onSize={(size) => setUrl({ size, page: 1 } as Partial<TableUrlState<TFilter>>)}
        />
      )}
      {selection ? <BulkActionBar rows={selectedRows} actions={selection.actions} onClear={() => setRowSelection({})} /> : null}
    </div>
  );
}

type RowMotion = Pick<ComponentProps<typeof MotionRow>, "initial" | "animate" | "exit" | "transition">;

function StateRow({ columns, children, motion }: { columns: number; children: ReactNode; motion: RowMotion }) {
  return (
    <MotionRow className="hover:bg-transparent" {...motion}>
      <TableCell colSpan={columns} className="p-0 whitespace-normal">
        {children}
      </TableCell>
    </MotionRow>
  );
}

/** Skeleton rows in the shape of the table; the first cell announces the loading once. */
function LoadingRows({ columns, rows, label, motion }: { columns: number; rows: number; label: string; motion: RowMotion }) {
  return (
    <>
      {Array.from({ length: rows }, (_, index) => (
        <MotionRow key={`loading-${index}`} className="hover:bg-transparent" {...motion}>
          {Array.from({ length: columns }, (_, cell) => (
            <TableCell key={cell}>
              {index === 0 && cell === 0 ? (
                <span className="sr-only" role="status">
                  {label}
                </span>
              ) : null}
              <Skeleton className="h-4 w-full max-w-32" />
            </TableCell>
          ))}
        </MotionRow>
      ))}
    </>
  );
}

function SelectAll<TData extends RowData>({ table }: { table: TanStackTable<Features, TData> }) {
  const t = useMessages();
  return (
    <Checkbox
      checked={table.getIsAllPageRowsSelected()}
      indeterminate={table.getIsSomePageRowsSelected() && !table.getIsAllPageRowsSelected()}
      onCheckedChange={(checked) => table.toggleAllPageRowsSelected(Boolean(checked))}
      aria-label={t.table.selectAll}
    />
  );
}

function SelectRow({ checked, onChange, label }: { checked: boolean; onChange: (value: boolean) => void; label: string }) {
  const t = useMessages();
  return <Checkbox checked={checked} onCheckedChange={(value) => onChange(Boolean(value))} aria-label={t.table.selectRow(label)} />;
}

function selectColumn<TData extends RowData>(rowLabel: (row: TData) => string): DataColumn<TData> {
  return {
    id: "select",
    header: ({ table }) => <SelectAll table={table} />,
    cell: ({ row }) => <SelectRow checked={row.getIsSelected()} onChange={(value) => row.toggleSelected(value)} label={rowLabel(row.original)} />,
    enableSorting: false,
    enableHiding: false,
  } as DataColumn<TData>;
}
