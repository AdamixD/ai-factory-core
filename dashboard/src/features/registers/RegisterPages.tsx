import { BookOpenIcon, FileCheckIcon, GitCompareIcon, ListChecksIcon } from "lucide-react";
import { type ReactNode, useMemo } from "react";
import { type DataColumn, DataTable, type DataTableFilter, dateColumn, StatusBadge, type TableSearch, textColumn } from "@/components/blocks/data-table";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { type Dashboard, githubUrl, statusTone } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { ExternalLink, GitHubNotice, Inline, PanelSource, WithDashboard } from "@/lib/view";
import { changesSearch, decisionsSearch, findingsSearch, requirementsSearch } from "./search";

// Registers (ADR-0062): FR and NFR, ADR and CR with their statuses, and the open deferred review
// findings, as data tables (UX-TABLE-01) with search and status filters in the URL. An ID links
// where the row has its own page (an ADR file, an issue), not to the register as a whole.

interface Row {
  id: string;
  title: string;
  status: string;
  href: string | null;
  kind?: string;
  priority?: string;
  date?: string | null;
  type?: string;
  affects?: string;
  issue?: number | null;
  issueHref?: string | null;
}

const getRowId = (row: Row) => row.id;
const rowLabel = (row: Row) => row.id;
const searchText = (row: Row) => `${row.id} ${row.title}`;

/** A filter over the values a column holds (statuses are free text in the registers). */
function valuesFilter(title: string, rows: Row[], key: "status" | "kind"): DataTableFilter {
  const values = [...new Set(rows.map((row) => row[key] ?? ""))].filter(Boolean).sort();
  return { title, options: values.map((value) => ({ value, label: value })) };
}

function useColumns(extra: DataColumn<Row>[], status: boolean): DataColumn<Row>[] {
  const t = useText();
  return useMemo(
    () => [
      {
        ...textColumn<Row>("id", t.registers.columns.id, { variant: "mono", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) =>
          row.original.href ? (
            <ExternalLink href={row.original.href} mono>
              {row.original.id}
            </ExternalLink>
          ) : (
            <span className="font-mono">{row.original.id}</span>
          ),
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
      ...(status
        ? [
            {
              ...textColumn<Row>("status", t.registers.columns.status),
              cell: ({ row }: { row: { original: Row } }) => <StatusBadge label={row.original.status} tone={statusTone(row.original.status)} />,
            } as DataColumn<Row>,
          ]
        : []),
    ],
    [t, extra, status],
  );
}

function RegisterTable<TFilter extends string = never>({
  title,
  data,
  extra,
  search,
  filters,
  empty,
  status = true,
}: {
  title: string;
  data: Row[];
  extra: DataColumn<Row>[];
  search: TableSearch<TFilter>;
  filters?: Record<TFilter, DataTableFilter>;
  empty: ReactNode;
  /** Show the status column (not for a list whose rows all have the same status). */
  status?: boolean;
}) {
  const t = useText();
  const columns = useColumns(extra, status);
  return (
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
  );
}

function RegisterPage({ title, description, children }: { title: string; description: string; children: (dashboard: Dashboard) => ReactNode }) {
  return (
    <PageContainer>
      <PageHeader title={title} description={description} />
      <WithDashboard shape="table">
        {(dashboard) => (
          <div className="flex flex-col gap-3">
            <PanelSource parts={["document"]} />
            {children(dashboard)}
          </div>
        )}
      </WithDashboard>
    </PageContainer>
  );
}

export function RequirementsPage() {
  const t = useText();
  return (
    <RegisterPage title={t.pages.requirements} description={t.registers.requirementsDescription}>
      {(dashboard) => <Requirements dashboard={dashboard} />}
    </RegisterPage>
  );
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
        href: null,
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
    <RegisterTable
      title={t.pages.requirements}
      data={data}
      extra={extra}
      search={requirementsSearch}
      filters={filters}
      empty={<EmptyState icon={<ListChecksIcon />} title={t.registers.emptyTitle} description={t.registers.emptyDescription} />}
    />
  );
}

export function DecisionsPage() {
  const t = useText();
  return (
    <RegisterPage title={t.pages.decisions} description={t.registers.decisionsDescription}>
      {(dashboard) => <Decisions dashboard={dashboard} />}
    </RegisterPage>
  );
}

function Decisions({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<Row[]>(
    () =>
      dashboard.adrs.map((row) => ({
        id: row.id,
        title: row.title,
        status: row.status ?? "–",
        date: row.date,
        href: githubUrl(dashboard, "blob", row.path),
      })),
    [dashboard],
  );
  const extra = useMemo(() => [dateColumn<Row>("date", t.registers.columns.date)], [t]);
  const filters = useMemo(() => ({ status: valuesFilter(t.registers.columns.status, data, "status") }), [t, data]);
  return (
    <RegisterTable
      title={t.pages.decisions}
      data={data}
      extra={extra}
      search={decisionsSearch}
      filters={filters}
      empty={<EmptyState icon={<BookOpenIcon />} title={t.registers.emptyTitle} description={t.registers.emptyDescription} />}
    />
  );
}

export function ChangesPage() {
  const t = useText();
  return (
    <RegisterPage title={t.pages.changes} description={t.registers.changesDescription}>
      {(dashboard) => <Changes dashboard={dashboard} />}
    </RegisterPage>
  );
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
        issue: row.issue,
        issueHref: row.issue ? githubUrl(dashboard, "issues", row.issue) : null,
        href: null,
      })),
    [dashboard],
  );
  const extra = useMemo(
    () => [
      textColumn<Row>("type", t.registers.columns.type, { variant: "muted" }),
      textColumn<Row>("affects", t.registers.columns.affects, { variant: "mono" }),
      {
        ...textColumn<Row>("issue", t.registers.columns.issue, { variant: "mono" }),
        cell: ({ row }: { row: { original: Row } }) =>
          row.original.issue ? (
            <ExternalLink href={row.original.issueHref ?? null} mono>
              {`#${row.original.issue}`}
            </ExternalLink>
          ) : (
            <span className="font-mono text-muted-foreground">–</span>
          ),
      } as DataColumn<Row>,
    ],
    [t],
  );
  const filters = useMemo(() => ({ status: valuesFilter(t.registers.columns.status, data, "status") }), [t, data]);
  return (
    <RegisterTable
      title={t.pages.changes}
      data={data}
      extra={extra}
      search={changesSearch}
      filters={filters}
      empty={<EmptyState icon={<GitCompareIcon />} title={t.registers.emptyTitle} description={t.registers.emptyDescription} />}
    />
  );
}

export function FindingsPage() {
  const t = useText();
  return (
    <RegisterPage title={t.pages.findings} description={t.registers.findingsDescription}>
      {(dashboard) => <Findings dashboard={dashboard} />}
    </RegisterPage>
  );
}

function Findings({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<Row[]>(
    () => dashboard.github.deferred.map((issue) => ({ id: `#${issue.number}`, title: issue.title, status: "open", href: issue.url })),
    [dashboard],
  );
  const extra = useMemo(() => [], []);
  return (
    <>
      <GitHubNotice dashboard={dashboard} />
      <RegisterTable
        title={t.pages.findings}
        data={data}
        extra={extra}
        search={findingsSearch}
        status={false}
        empty={<EmptyState icon={<FileCheckIcon />} title={t.registers.findingsEmptyTitle} description={t.registers.findingsEmptyDescription} />}
      />
    </>
  );
}
