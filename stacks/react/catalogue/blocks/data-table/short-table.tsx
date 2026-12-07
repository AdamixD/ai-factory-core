import { type RowData, type RowSelectionState, type SortingState, type Updater, useTable } from "@tanstack/react-table";
import type { LucideIcon } from "lucide-react";
import { AnimatePresence, useReducedMotion } from "motion/react";
import { type ReactNode, useCallback, useEffect, useId, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { MotionProvider, useMove } from "@/components/ui/motion";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { exit, spring } from "@/styles/motion";
import { useMessages } from "../i18n";
import { ButtonLink, type LinkTo } from "../navigation";
import { ErrorState } from "../states";
import { fade, LoadingRows, MotionRow, StateRow } from "./body-rows";
import { type DataColumn, features } from "./features";
import { SHORT_MODE_LIMIT } from "./search";

// Short mode of the data table (ai-factory-core #151, UX standard UX-TABLE-02, UX-TABLE-06,
// UX-TABLE-07, UX-ACT-04, UX-ACT-05): a short list of one parent record (at most
// SHORT_MODE_LIMIT rows) shown whole, without search, filters, view options, paging or URL
// state; sorting by one column lives in the table's own state, so a short table on a detail
// page never writes to that page's address. An optional selection lets the user tick at most
// `max` rows for one action that opens a page about them: a link while the number of ticked
// rows is within [min, max], otherwise a disabled button with the reason next to it.

export interface ShortAction<TData> {
  /** A verb phrase (UX-ACT-01): "Compare". */
  label: string;
  icon?: LucideIcon;
  /** The fewest ticked rows the action takes; default 1, at most `max`. */
  min?: number;
  /** The path to open for the ticked rows, in table order (UX-ACT-04); it may hold a query string and a hash. */
  href: (rows: TData[]) => string;
  /**
   * Draw the action as the page's one primary action (UX-ACT-01). Default `false`: a secondary
   * (outline) button, since a short table usually sits on a detail page whose primary action
   * lives in its `PageHeader`; set it only where no other primary action is on the page.
   */
  primary?: boolean;
}

export interface ShortSelection<TData> {
  /** The most rows a user can tick (at least 1); the other checkboxes are disabled at the maximum. */
  max: number;
  action: ShortAction<TData>;
}

/**
 * `columns`, `getRowId` and `rowLabel` should keep their identity between renders (module
 * constants or `useMemo`); otherwise the table recomputes its models on every render.
 */
export interface ShortTableProps<TData extends RowData> {
  mode: "short";
  /** Accessible name of the table ("Versions of FM-1042"). */
  label: string;
  columns: DataColumn<TData>[];
  /**
   * All rows; `undefined` while loading. At most SHORT_MODE_LIMIT (25) rows of one parent record
   * (UX-TABLE-02); above it the table reports an error in development and still shows every row.
   */
  data: TData[] | undefined;
  getRowId: (row: TData) => string;
  /** Names a row for screen readers (selection checkbox): its code or title. */
  rowLabel: (row: TData) => string;
  /** The state of an empty data set (EmptyState). */
  empty: ReactNode;
  /** Loading failed: the error state with `onRetry`. */
  error?: boolean;
  onRetry?: () => void;
  /** Tick up to `max` rows for one navigating action (opt-in, UX-TABLE-06). */
  selection?: ShortSelection<TData>;
}

const LOADING_ROWS = 3;

/** `max` at least 1 and `min` within [1, max]; a programming error is reported in development. */
function bounds(selection: ShortSelection<unknown> | undefined): { min: number; max: number } {
  if (!selection) return { min: 0, max: 0 };
  const max = Math.max(1, selection.max);
  return { max, min: Math.min(Math.max(1, selection.action.min ?? 1), max) };
}

export function ShortTable<TData extends RowData>({ label, columns, data, getRowId, rowLabel, empty, error, onRetry, selection }: ShortTableProps<TData>) {
  const t = useMessages();
  const move = useMove();
  const reduceMotion = useReducedMotion();
  const hintId = useId();
  const [sorting, setSorting] = useState<SortingState>([]);
  const [rowSelection, setRowSelection] = useState<RowSelectionState>({});
  const { min, max } = bounds(selection as ShortSelection<unknown> | undefined);

  const failed = Boolean(error);
  const loading = data === undefined && !failed;
  const rows = useMemo(() => (failed ? [] : (data ?? [])), [failed, data]);

  // ---- programming errors, reported in development only (a rule, not a cut of the data) ----
  const length = data?.length ?? 0;
  const rawMax = selection?.max;
  const rawMin = selection?.action.min;
  useEffect(() => {
    if (!import.meta.env.DEV) return;
    if (length > SHORT_MODE_LIMIT) {
      console.error(
        `DataTable "${label}": short mode is limited to ${SHORT_MODE_LIMIT} rows of one parent record, got ${length}; use client or server mode (UX-TABLE-02).`,
      );
    }
    if (rawMax !== undefined && rawMax < 1) console.error(`DataTable "${label}": selection.max must be at least 1, got ${rawMax}.`);
    if (rawMax !== undefined && rawMin !== undefined && (rawMin < 1 || rawMin > rawMax)) {
      console.error(`DataTable "${label}": selection.action.min must be between 1 and selection.max (${rawMax}), got ${rawMin}.`);
    }
  }, [label, length, rawMax, rawMin]);

  // ---- selection: only ticked rows that are still in the data count ----------------------------
  const present = useMemo(() => new Set(rows.map((row) => getRowId(row))), [rows, getRowId]);
  const ticked = Object.keys(rowSelection).filter((id) => rowSelection[id] && present.has(id)).length;
  const onRowSelectionChange = useCallback(
    (updater: Updater<RowSelectionState>) =>
      setRowSelection((current) => {
        const next = typeof updater === "function" ? updater(current) : updater;
        // A row that left the data is dropped on the next change.
        return Object.fromEntries(Object.entries(next).filter(([id, on]) => on && present.has(id)));
      }),
    [present],
  );

  const allColumns = useMemo(
    () => (selection ? [selectColumn<TData>(rowLabel, hintId), ...columns] : columns),
    [selection, columns, rowLabel, hintId],
  );

  const table = useTable({
    features,
    columns: allColumns,
    data: rows,
    getRowId: (row) => getRowId(row),
    state: { sorting, rowSelection },
    onSortingChange: setSorting,
    onRowSelectionChange,
    enableMultiSort: false,
    sortDescFirst: false, // every column sorts ascending first, then descending (UX-TABLE-07)
    // At the maximum only the ticked rows can change; the guard also refuses a toggle in code.
    enableRowSelection: selection ? (row) => row.getIsSelected() || ticked < max : false,
    manualPagination: true, // every row is shown: a short table is not paged (UX-TABLE-02)
  });

  const visibleRows = table.getRowModel().rows;
  const columnCount = table.getVisibleLeafColumns().length;

  let body: ReactNode;
  if (failed) {
    body = (
      <StateRow key="state-error" columns={columnCount} motion={fade}>
        <ErrorState onRetry={onRetry} />
      </StateRow>
    );
  } else if (loading) {
    body = <LoadingRows key="state-loading" columns={columnCount} rows={LOADING_ROWS} label={t.states.loading} motion={fade} />;
  } else if (!visibleRows.length) {
    body = (
      <StateRow key="state-empty" columns={columnCount} motion={fade}>
        {empty}
      </StateRow>
    );
  } else {
    body = visibleRows.map((row) => (
      <MotionRow
        key={row.id}
        data-state={row.getIsSelected() ? "selected" : undefined}
        layout={reduceMotion ? false : "position"}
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

  // The ticked rows in the order the table shows them (after sorting).
  const chosen = visibleRows.filter((row) => row.getIsSelected()).map((row) => row.original);

  return (
    <div className="flex flex-col gap-3">
      {selection ? (
        <ShortActionRow action={selection.action} rows={chosen} min={min} max={max} hintId={hintId} />
      ) : null}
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
    </div>
  );
}

/**
 * The one action of a short table: a link that looks like a button while the number of ticked
 * rows is within [min, max] (UX-ACT-04), otherwise a disabled button, both secondary (outline)
 * unless `action.primary`; the hint next to it says
 * how many rows to tick and how many are ticked, and describes every disabled control (UX-ACT-05).
 */
function ShortActionRow<TData>({ action, rows, min, max, hintId }: { action: ShortAction<TData>; rows: TData[]; min: number; max: number; hintId: string }) {
  const t = useMessages();
  const Icon = action.icon;
  const content = (
    <>
      {Icon ? <Icon data-icon="inline-start" /> : null}
      {action.label}
    </>
  );
  const ready = rows.length >= min && rows.length <= max;
  // Secondary by default: the page's one primary action usually lives elsewhere (UX-ACT-01).
  const variant = action.primary ? "default" : "outline";
  return (
    <div className="flex flex-wrap items-center gap-3">
      {ready ? (
        <ButtonLink to={action.href(rows) as LinkTo} variant={variant} size="sm">
          {content}
        </ButtonLink>
      ) : (
        <Button variant={variant} size="sm" disabled aria-describedby={hintId}>
          {content}
        </Button>
      )}
      <p id={hintId} aria-live="polite" className="text-muted-foreground text-sm tabular-nums">
        {t.table.selectCount(min, max)} · {t.table.selectedOfMax(rows.length, max)}
      </p>
    </div>
  );
}

function SelectionHeader() {
  const t = useMessages();
  return <span className="sr-only">{t.table.selection}</span>;
}

function SelectRow({ checked, disabled, onChange, label, hintId }: { checked: boolean; disabled: boolean; onChange: (value: boolean) => void; label: string; hintId: string }) {
  const t = useMessages();
  return (
    <Checkbox
      checked={checked}
      disabled={disabled}
      onCheckedChange={(value) => onChange(Boolean(value))}
      aria-label={t.table.selectRow(label)}
      aria-describedby={disabled ? hintId : undefined}
    />
  );
}

/** The checkbox column of a short table: no "select all", a header named for screen readers only. */
function selectColumn<TData extends RowData>(rowLabel: (row: TData) => string, hintId: string): DataColumn<TData> {
  return {
    id: "select",
    header: () => <SelectionHeader />,
    cell: ({ row }) => (
      <SelectRow
        checked={row.getIsSelected()}
        disabled={!row.getCanSelect()}
        onChange={(value) => row.toggleSelected(value)}
        label={rowLabel(row.original)}
        hintId={hintId}
      />
    ),
    enableSorting: false,
    enableHiding: false,
  } as DataColumn<TData>;
}
