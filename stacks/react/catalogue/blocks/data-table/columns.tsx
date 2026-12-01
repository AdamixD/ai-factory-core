import type { Column, RowData } from "@tanstack/react-table";
import { ArrowDownIcon, ArrowUpDownIcon, ArrowUpIcon, MoreHorizontalIcon } from "lucide-react";
import type { ReactNode } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useFormat, useMessages } from "../i18n";
import type { DataColumn, Features } from "./features";

// Column helpers of the data table (ai-factory-core ADR-0036, UX standard UX-TABLE-*): numbers
// and amounts align to the end with tabular figures, values are formatted for the locale, a
// status always shows its label next to its colour, and row actions sit in one menu at the end.

type Key<TData> = Extract<keyof TData, string>;

interface ColumnOptions {
  /** The column can be sorted by its header (default true). */
  sortable?: boolean;
  /** The column can be hidden in the view options (default true). */
  hideable?: boolean;
}

/** A sortable header: the title and the current direction; `aria-sort` is set on the header cell. */
export function SortHeader<TData extends RowData>({ column, title }: { column: Column<Features, TData, unknown>; title: string }) {
  const t = useMessages();
  if (!column.getCanSort()) return <>{title}</>;
  const sorted = column.getIsSorted();
  const next = sorted === "asc" ? t.table.sortDescending : sorted === "desc" ? t.table.clearSorting : t.table.sortAscending;
  const Icon = sorted === "asc" ? ArrowUpIcon : sorted === "desc" ? ArrowDownIcon : ArrowUpDownIcon;
  return (
    <Button
      variant="ghost"
      size="xs"
      className={column.columnDef.meta?.align === "end" ? "-mr-2" : "-ml-2"}
      onClick={column.getToggleSortingHandler()}
      title={next}
    >
      {title}
      <Icon data-icon="inline-end" className={sorted ? "text-foreground" : "text-muted-foreground"} aria-hidden />
    </Button>
  );
}

function header<TData extends RowData>(title: string) {
  return ({ column }: { column: Column<Features, TData, unknown> }) => <SortHeader column={column} title={title} />;
}

function base<TData extends RowData>(key: Key<TData>, title: string, options: ColumnOptions = {}) {
  return {
    id: key,
    accessorKey: key,
    header: header<TData>(title),
    enableSorting: options.sortable ?? true,
    enableHiding: options.hideable ?? true,
    meta: { label: title } as { label: string; align?: "start" | "end" },
  };
}

/** Text: `strong` for the column that names the row, `muted` for secondary text, `mono` for codes. */
export function textColumn<TData extends RowData>(
  key: Key<TData>,
  title: string,
  options: ColumnOptions & { variant?: "plain" | "strong" | "muted" | "mono" } = {},
): DataColumn<TData> {
  const looks: Record<string, string> = {
    plain: "",
    strong: "font-medium",
    muted: "text-muted-foreground",
    mono: "font-mono text-muted-foreground",
  };
  const variant = options.variant ?? "plain";
  return {
    ...base<TData>(key, title, options),
    sortFn: "text",
    filterFn: "oneOf",
    cell: ({ getValue }) => <span className={looks[variant]}>{String(getValue() ?? "")}</span>,
  } as DataColumn<TData>;
}

/** How a number is shown: `percent` takes a fraction (0.05 → 5 %); for a value stored in per cent use `number` and say "(%)" in the header. */
export type NumberStyle = "number" | "integer" | "percent" | { currency: string };

function NumberCell({ value, kind }: { value: unknown; kind: NumberStyle }) {
  const format = useFormat();
  if (typeof value !== "number") return null;
  const text =
    typeof kind === "object"
      ? format.currency(value, kind.currency)
      : kind === "percent"
        ? format.percent(value)
        : format.number(value, kind === "integer" ? { maximumFractionDigits: 0 } : undefined);
  return <span className="tabular-nums">{text}</span>;
}

/** A number or an amount: end-aligned, tabular figures, formatted for the locale. */
export function numberColumn<TData extends RowData>(
  key: Key<TData>,
  title: string,
  options: ColumnOptions & { style?: NumberStyle } = {},
): DataColumn<TData> {
  const column = base<TData>(key, title, options);
  return {
    ...column,
    sortFn: "basic",
    meta: { ...column.meta, align: "end" },
    cell: ({ getValue }) => <NumberCell value={getValue()} kind={options.style ?? "number"} />,
  } as DataColumn<TData>;
}

function DateCell({ value, length }: { value: unknown; length: "short" | "medium" | "long" }) {
  const format = useFormat();
  if (typeof value !== "string" && !(value instanceof Date)) return null;
  return <span className="text-muted-foreground tabular-nums">{format.date(value, length)}</span>;
}

/** A date (an ISO string, sorted as text), formatted for the locale. */
export function dateColumn<TData extends RowData>(
  key: Key<TData>,
  title: string,
  options: ColumnOptions & { style?: "short" | "medium" | "long" } = {},
): DataColumn<TData> {
  return {
    ...base<TData>(key, title, options),
    sortFn: "basic",
    cell: ({ getValue }) => <DateCell value={getValue()} length={options.style ?? "medium"} />,
  } as DataColumn<TData>;
}

export type StatusTone = "neutral" | "info" | "success" | "warning" | "destructive";

const DOT: Record<StatusTone, string> = {
  neutral: "bg-muted-foreground",
  info: "bg-info",
  success: "bg-success",
  warning: "bg-warning",
  destructive: "bg-destructive",
};

/** A status: its colour as a dot and always its label (never colour alone, UX-TABLE-04). */
export function StatusBadge({ label, tone }: { label: string; tone: StatusTone }) {
  return (
    <Badge variant="outline" className="gap-1.5 font-normal">
      <span aria-hidden className={`size-1.5 rounded-full ${DOT[tone]}`} />
      {label}
    </Badge>
  );
}

export type StatusOptions<TValue extends string> = Record<TValue, { label: string; tone: StatusTone }>;

/** A status column; the same `options` describe the values of its faceted filter. */
export function statusColumn<TData extends RowData, TValue extends string>(
  key: Key<TData>,
  title: string,
  options: ColumnOptions & { options: StatusOptions<TValue> },
): DataColumn<TData> {
  return {
    ...base<TData>(key, title, options),
    sortFn: "text",
    filterFn: "oneOf",
    cell: ({ getValue }) => {
      const value = getValue() as TValue;
      const status = options.options[value];
      return status ? <StatusBadge label={status.label} tone={status.tone} /> : null;
    },
  } as DataColumn<TData>;
}

export interface RowAction {
  label: string;
  icon?: ReactNode;
  /** Deleting or another destructive action: shown in the destructive colour, last. */
  destructive?: boolean;
  onSelect: () => void;
}

function RowActions({ label, actions }: { label: string; actions: RowAction[] }) {
  const t = useMessages();
  return (
    <DropdownMenu>
      <DropdownMenuTrigger render={<Button variant="ghost" size="icon-sm" aria-label={t.table.rowActions(label)} />}>
        <MoreHorizontalIcon />
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="min-w-40">
        <DropdownMenuGroup>
          {actions.map((action) => (
            <DropdownMenuItem key={action.label} variant={action.destructive ? "destructive" : "default"} onClick={action.onSelect}>
              {action.icon}
              {action.label}
            </DropdownMenuItem>
          ))}
        </DropdownMenuGroup>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

function ActionsHeader() {
  const t = useMessages();
  return <span className="sr-only">{t.table.actions}</span>;
}

/** The row's actions in one menu at the end of the row; `label` names the row for screen readers. */
export function actionsColumn<TData extends RowData>(options: { label: (row: TData) => string; actions: (row: TData) => RowAction[] }): DataColumn<TData> {
  return {
    id: "actions",
    header: () => <ActionsHeader />,
    enableSorting: false,
    enableHiding: false,
    meta: { align: "end" },
    cell: ({ row }) => <RowActions label={options.label(row.original)} actions={options.actions(row.original)} />,
  } as DataColumn<TData>;
}
