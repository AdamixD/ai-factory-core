import { BookOpenIcon, FileCheckIcon, GitCompareIcon, ListChecksIcon } from "lucide-react";
import { type ReactNode, useMemo } from "react";
import { type DataColumn, DataTable, type DataTableFilter, StatusBadge, type TableSearch, textColumn } from "@/components/blocks/data-table";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { type Dashboard, githubUrl, statusTone } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { ExternalLink, GitHubNotice, Inline, WithDashboard } from "@/lib/view";
import { changesSearch, decisionsSearch, findingsSearch, requirementsSearch } from "./search";

// Registers (ADR-0062): FR and NFR, ADR and CR with their statuses, and the open deferred review
// findings, as data tables (UX-TABLE-01) with search and status filters in the URL.


interface Row {
  id: string;
  title: string;
  status: string;
  href: string | null;
  kind?: string;
  priority?: string;
  date?: string;
  type?: string;
  affects?: string;
  issue?: string;
}

const getRowId = (row: Row) => row.id;
const rowLabel = (row: Row) => row.id;
const searchText = (row: Row) => `${row.id} ${row.title}`;

/** A filter over the values a column holds (statuses are free text in the registers). */
function valuesFilter(title: string, rows: Row[], key: "status" | "kind"): DataTableFilter {
  const values = [...new Set(rows.map((row) => row[key] ?? ""))].filter(Boolean).sort();
  return { title, options: values.map((value) => ({ value, label: value })) };
}

function useColumns(extra: DataColumn<Row>[]): DataColumn<Row>[] {
  const t = useText();
  return useMemo(
    () => [
      {
        ...textColumn<Row>("id", t.registers.columns.id, { variant: "mono", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) =>
          row.original.href ? <ExternalLink href={row.original.href}>{row.original.id}</ExternalLink> : <span className="font-mono">{row.original.id}</span>,
      } as DataColumn<Row>,
      {
        ...textColumn<Row>("title", t.registers.columns.title, { variant: "strong", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => (
          <span className="block min-w-64 font-medium whitespace-normal">
            <Inline text={row.original.title} />
          </span>
        ),
      } as DataColumn<Row>,
      ...extra,
      {
        ...textColumn<Row>("status", t.registers.columns.status),
        cell: ({ row }: { row: { original: Row } }) => <StatusBadge label={row.original.status} tone={statusTone(row.original.status)} />,
      } as DataColumn<Row>,
    ],
    [t, extra],
  );
}

function Register<TFilter extends string = never>({
  title,
  description,
  dashboard,
  data,
  extra,
  search,
  filters,
  empty,
  github = false,
}: {
  title: string;
  description: string;
  dashboard: Dashboard;
  data: Row[];
  extra: DataColumn<Row>[];
  search: TableSearch<TFilter>;
  filters?: Record<TFilter, DataTableFilter>;
  empty: ReactNode;
  /** The rows come from GitHub: say when it is unavailable. */
  github?: boolean;
}) {
  const t = useText();
  const columns = useColumns(extra);
  return (
    <PageContainer>
      <PageHeader title={title} description={description} />
      {github ? <GitHubNotice dashboard={dashboard} /> : null}
      <DataTable
        mode="client"
        label={title}
        data={data}
        columns={columns}
        search={search}
        searchPlaceholder={t.registers.search}
        searchText={searchText}
        getRowId={getRowId}
        rowLabel={rowLabel}
        filters={filters}
        empty={empty}
      />
    </PageContainer>
  );
}

export function RequirementsPage() {
  return <WithDashboard>{(dashboard) => <Requirements dashboard={dashboard} />}</WithDashboard>;
}

function Requirements({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<Row[]>(
    () =>
      dashboard.requirements.map((row) => ({
        id: row.id,
        title: row.title,
        status: row.status,
        kind: row.kind,
        priority: row.priority,
        href: githubUrl(dashboard, "blob", "docs/requirements/requirements.md"),
      })),
    [dashboard],
  );
  const extra = useMemo(
    () => [textColumn<Row>("kind", t.registers.columns.kind, { variant: "muted" }), textColumn<Row>("priority", t.registers.columns.priority, { variant: "muted" })],
    [t],
  );
  const filters = useMemo(
    () => ({ kind: valuesFilter(t.registers.columns.kind, data, "kind"), status: valuesFilter(t.registers.columns.status, data, "status") }),
    [t, data],
  );
  return (
    <Register
      title={t.pages.requirements}
      description={t.registers.requirementsDescription}
      dashboard={dashboard}
      data={data}
      extra={extra}
      search={requirementsSearch}
      filters={filters}
      empty={<EmptyState icon={<ListChecksIcon />} title={t.registers.emptyTitle} description={t.registers.emptyDescription} />}
    />
  );
}

export function DecisionsPage() {
  return <WithDashboard>{(dashboard) => <Decisions dashboard={dashboard} />}</WithDashboard>;
}

function Decisions({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<Row[]>(
    () =>
      dashboard.adrs.map((row) => ({
        id: row.id,
        title: row.title,
        status: row.status ?? "–",
        date: row.date ?? "–",
        href: githubUrl(dashboard, "blob", row.path),
      })),
    [dashboard],
  );
  const extra = useMemo(() => [textColumn<Row>("date", t.registers.columns.date, { variant: "muted" })], [t]);
  const filters = useMemo(() => ({ status: valuesFilter(t.registers.columns.status, data, "status") }), [t, data]);
  return (
    <Register
      title={t.pages.decisions}
      description={t.registers.decisionsDescription}
      dashboard={dashboard}
      data={data}
      extra={extra}
      search={decisionsSearch}
      filters={filters}
      empty={<EmptyState icon={<BookOpenIcon />} title={t.registers.emptyTitle} description={t.registers.emptyDescription} />}
    />
  );
}

export function ChangesPage() {
  return <WithDashboard>{(dashboard) => <Changes dashboard={dashboard} />}</WithDashboard>;
}

function Changes({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<Row[]>(
    () =>
      dashboard.changes.map((row) => ({
        id: row.id,
        title: row.title,
        status: row.status,
        type: row.type,
        affects: row.requirements.join(", ") || "–",
        issue: row.issue ? `#${row.issue}` : "–",
        href: githubUrl(dashboard, "blob", "docs/requirements/changes.md"),
      })),
    [dashboard],
  );
  const extra = useMemo(
    () => [
      textColumn<Row>("type", t.registers.columns.type, { variant: "muted" }),
      textColumn<Row>("affects", t.registers.columns.affects, { variant: "mono" }),
      textColumn<Row>("issue", t.registers.columns.issue, { variant: "mono" }),
    ],
    [t],
  );
  const filters = useMemo(() => ({ status: valuesFilter(t.registers.columns.status, data, "status") }), [t, data]);
  return (
    <Register
      title={t.pages.changes}
      description={t.registers.changesDescription}
      dashboard={dashboard}
      data={data}
      extra={extra}
      search={changesSearch}
      filters={filters}
      empty={<EmptyState icon={<GitCompareIcon />} title={t.registers.emptyTitle} description={t.registers.emptyDescription} />}
    />
  );
}

export function FindingsPage() {
  return <WithDashboard>{(dashboard) => <Findings dashboard={dashboard} />}</WithDashboard>;
}

function Findings({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<Row[]>(
    () => dashboard.github.deferred.map((issue) => ({ id: `#${issue.number}`, title: issue.title, status: "open", href: issue.url })),
    [dashboard],
  );
  const extra = useMemo(() => [], []);
  return (
    <Register
      title={t.pages.findings}
      description={t.registers.findingsDescription}
      dashboard={dashboard}
      data={data}
      extra={extra}
      search={findingsSearch}
      github
      empty={<EmptyState icon={<FileCheckIcon />} title={t.registers.findingsEmptyTitle} description={t.registers.findingsEmptyDescription} />}
    />
  );
}
