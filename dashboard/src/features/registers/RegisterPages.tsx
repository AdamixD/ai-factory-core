import { BookOpenIcon, FileCheckIcon, GitCompareIcon, ListChecksIcon, NetworkIcon } from "lucide-react";
import { type ReactNode, useMemo } from "react";
import { type DataColumn, DataTable, type DataTableFilter, dateColumn, type Priority, PriorityBadge, StatusBadge, type TableSearch, textColumn } from "@/components/blocks/data-table";
import { Link } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { type Dashboard, githubUrl, isRetired, type Relation, type SeverityCounts, statusTone } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { ExternalLink, GitHubNotice, Inline, LINK_LOOK, PageHeading, PanelSource, WithDashboard } from "@/lib/view";
import { relationLabel, relationLink, statusOptions } from "./relations";
import { changesSearch, decisionsSearch, findingsSearch, requirementsSearch } from "./search";

// Registers (ADR-0062): FR and NFR, ADR and CR with their statuses, and the open deferred review
// findings, as data tables (UX-TABLE-01) with search and status filters in the URL. An ID links
// where the row has its own page (an ADR file, an issue), not to the register as a whole. The status
// is one word and the links a row carries are its Relations (spec 576), both computed by the
// contract (ADR-0097): a requirement, change request or roadmap item opens its graph node, an ADR
// its file, an issue GitHub.

interface Row {
  id: string;
  title: string;
  status: string;
  href: string | null;
  kind?: string;
  priority?: string;
  date?: string | null;
  type?: string;
  /** The raw Source of a requirement: the Requirements search matches it too (spec 576 FR-010). */
  source?: string;
  relations?: Relation[];
  /** The relations' targets as text, the value of the Relations column. */
  related?: string;
  /** A deferred-findings issue's findings per severity (spec 643 FR-009); `null` without a table. */
  findings?: SeverityCounts | null;
  /** The sort key of the severity column: the index of the highest severity present, "4" for none. */
  severity?: string;
}

const SEVERITIES: Priority[] = ["P0", "P1", "P2", "P3"];

/** The severity column of Findings: one priority badge per severity present with its count, "–" without (spec 643 FR-009). */
function severityColumn(title: string): DataColumn<Row> {
  return {
    ...textColumn<Row>("severity", title),
    cell: ({ row }: { row: { original: Row } }) => {
      const findings = row.original.findings;
      const present = findings ? SEVERITIES.filter((severity) => findings[severity] > 0) : [];
      if (!findings || present.length === 0) return <span className="text-muted-foreground">–</span>;
      return (
        <ul className="flex flex-wrap gap-2">
          {present.map((severity) => (
            <li key={severity} className="inline-flex items-center gap-1">
              <PriorityBadge priority={severity} />
              <span className="text-sm text-muted-foreground tabular-nums">{`×${findings[severity]}`}</span>
            </li>
          ))}
        </ul>
      );
    },
  } as DataColumn<Row>;
}

const getRowId = (row: Row) => row.id;
const rowLabel = (row: Row) => row.id;
const searchText = (row: Row) => [row.id, row.title, row.source].filter(Boolean).join(" ");
const related = (relations: Relation[]) => relations.map((relation) => relation.target ?? relation.kind).join(" ");

/** A filter over the values a column holds; statuses in lifecycle order (spec 576 FR-009). */
function valuesFilter(title: string, rows: Row[], key: "status" | "kind"): DataTableFilter {
  const present = rows.map((row) => row[key] ?? "");
  const values = key === "status" ? statusOptions(present) : [...new Set(present)].filter(Boolean).sort();
  return { title, options: values.map((value) => ({ value, label: value })) };
}

/** One relation: its label for a directional kind, then its target as a link (spec 576 FR-008). */
function RelationEntry({ relation, dashboard }: { relation: Relation; dashboard: Dashboard }) {
  const t = useText();
  const label = relationLabel(relation.kind, t.registers.relations);
  const link = relationLink(relation, dashboard);
  const target = relation.target;
  return (
    <li className="inline-flex items-baseline gap-1 whitespace-nowrap">
      {label && <span className="text-muted-foreground">{label}</span>}
      {target &&
        (link.to === "graph" ? (
          <Link to="/graph" search={{ node: link.node }} aria-label={t.registers.openInGraph(link.node)} className={`${LINK_LOOK} font-mono`}>
            {target}
            <NetworkIcon aria-hidden className="size-3 shrink-0" />
          </Link>
        ) : (
          <ExternalLink href={link.to === "github" ? link.href : null} mono>
            {target}
          </ExternalLink>
        ))}
    </li>
  );
}

/** The Relations column: every link a row carries, wrapping; a dash when it has none. */
function relationsColumn(title: string, dashboard: Dashboard): DataColumn<Row> {
  return {
    ...textColumn<Row>("related", title, { sortable: false }),
    cell: ({ row }: { row: { original: Row } }) => {
      const relations = row.original.relations ?? [];
      if (!relations.length) return <span className="text-muted-foreground">–</span>;
      return (
        <ul className="flex max-w-md min-w-48 flex-wrap gap-x-3 gap-y-1 whitespace-normal">
          {relations.map((relation) => (
            <RelationEntry key={`${relation.kind}:${relation.target ?? ""}`} relation={relation} dashboard={dashboard} />
          ))}
        </ul>
      );
    },
  } as DataColumn<Row>;
}

function useColumns(extra: DataColumn<Row>[], status: boolean): DataColumn<Row>[] {
  const t = useText();
  return useMemo(
    () => [
      {
        ...textColumn<Row>("id", t.registers.columns.id, { variant: "mono", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) =>
          // a superseded or deprecated row's ID is muted and struck; its status says why (spec 643 FR-007)
          row.original.href ? (
            <ExternalLink href={row.original.href} mono retired={isRetired(row.original.status)}>
              {row.original.id}
            </ExternalLink>
          ) : (
            <span className={isRetired(row.original.status) ? "font-mono text-muted-foreground line-through" : "font-mono"}>{row.original.id}</span>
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
  searchPlaceholder,
  filters,
  empty,
  status = true,
}: {
  title: string;
  data: Row[];
  extra: DataColumn<Row>[];
  search: TableSearch<TFilter>;
  searchPlaceholder?: string;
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
      searchPlaceholder={searchPlaceholder ?? t.registers.search}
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
      <PageHeading title={title} description={description} />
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
        source: row.source,
        relations: row.relations,
        related: related(row.relations),
        href: null,
      })),
    [dashboard],
  );
  const extra = useMemo(
    () => [
      textColumn<Row>("kind", t.registers.columns.kind, { variant: "muted" }),
      textColumn<Row>("priority", t.registers.columns.priority, { variant: "muted" }),
      relationsColumn(t.registers.columns.relations, dashboard),
    ],
    [t, dashboard],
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
      searchPlaceholder={t.registers.requirementsSearch}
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
        relations: row.relations,
        related: related(row.relations),
        href: githubUrl(dashboard, "blob", row.path),
      })),
    [dashboard],
  );
  const extra = useMemo(
    () => [dateColumn<Row>("date", t.registers.columns.date), relationsColumn(t.registers.columns.relations, dashboard)],
    [t, dashboard],
  );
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
        relations: row.relations,
        related: related(row.relations),
        href: null,
      })),
    [dashboard],
  );
  const extra = useMemo(
    () => [textColumn<Row>("type", t.registers.columns.type, { variant: "muted" }), relationsColumn(t.registers.columns.relations, dashboard)],
    [t, dashboard],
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
    () =>
      dashboard.github.deferred.map((issue) => {
        const findings = issue.findings ?? null;
        const highest = findings ? SEVERITIES.findIndex((severity) => findings[severity] > 0) : -1;
        return { id: `#${issue.number}`, title: issue.title, status: "open", href: issue.url, findings, severity: String(highest < 0 ? 4 : highest) };
      }),
    [dashboard],
  );
  const extra = useMemo(() => [severityColumn(t.registers.columns.severity)], [t]);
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
