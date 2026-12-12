import { GitPullRequestIcon, InfoIcon, TriangleAlertIcon } from "lucide-react";
import { useMemo } from "react";
import { useProvenance } from "@/api/dashboard";
import { useUrlState } from "@/components/blocks/navigation";
import { type DataColumn, DataTable, dateColumn, StatusBadge, statusColumn, textColumn } from "@/components/blocks/data-table";
import { PageContainer } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import type { Checks, Collision, Dashboard, PullRequest } from "@/domain/dashboard";
import { githubUrl, statusTone } from "@/domain/dashboard";
import { hasCard } from "@/domain/delivery";
import { type OwnerFields, ownerFields, useOwnerColumns, useOwnerFilters } from "@/lib/owner";
import { TrackerNotice } from "@/lib/owner-view";
import { type Text, useText } from "@/lib/text";
import { Code, ExecutionLink, ExternalLink, GitHubNotice, PageHeading, PanelSource, WithDashboard } from "@/lib/view";
import { workSearch } from "./search";

// Work in progress (ADR-0062): open pull requests with their CI state, review verdict, author
// and Spec Kit artefacts, and the collisions of two open pull requests (grilling of #200:
// conflict, union only, same item). On a public snapshot the pull requests may be live (US-41):
// one the snapshot does not know shows "–, next snapshot" for its review and artefacts. Each pull
// request shows its item and epic with filters in the URL (spec 620).

interface Row extends OwnerFields {
  id: string;
  number: number;
  title: string;
  url: string | null;
  author: string;
  checks: Checks;
  review: string;
  artefacts: string;
  updated: string | null;
  draft: boolean;
  /** Opened after the snapshot: review and artefacts come with the next one. */
  pending: boolean;
  /** The snapshot has its execution card (spec 237). */
  card: boolean;
}

const getRowId = (row: Row) => row.id;
const rowLabel = (row: Row) => `#${row.number}`;
const searchText = (row: Row) => `${row.number} ${row.title} ${row.author} ${row.item} ${row.epic}`;

function rows(dashboard: Dashboard, t: Text, notInSnapshot: readonly number[]): Row[] {
  return dashboard.github.pull_requests.map((pr) => {
    if (notInSnapshot.includes(pr.number)) return { ...row(dashboard, pr, t.source.nextSnapshot, t.source.nextSnapshot), pending: true };
    const artefacts = pr.artefacts
      ? (["spec", "plan", "tasks", "review"] as const).filter((name) => pr.artefacts?.[name]).join(", ") || "–"
      : pr.path === "lean"
        ? t.work.lean
        : "–";
    const verdict = pr.review?.verdict;
    const shown = row(dashboard, pr, verdict ? (pr.review?.round ? t.work.reviewRound(verdict, pr.review.round) : verdict) : t.work.noReview, artefacts);
    return { ...shown, card: hasCard(dashboard, pr.number) };
  });
}

function row(dashboard: Dashboard, pr: PullRequest, review: string, artefacts: string): Row {
  return {
    ...ownerFields(dashboard, pr.issue),
    id: String(pr.number),
    number: pr.number,
    title: pr.title,
    url: pr.url,
    author: pr.author ?? "–",
    checks: pr.checks,
    review,
    artefacts,
    updated: pr.updated_at,
    draft: pr.draft,
    pending: false,
    card: false,
  };
}

export function WorkPage() {
  const t = useText();
  return (
    <PageContainer>
      <PageHeading title={t.pages.work} description={t.work.description} />
      <WithDashboard shape="alerts-table">{(dashboard) => <Work dashboard={dashboard} />}</WithDashboard>
    </PageContainer>
  );
}

function Work({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const provenance = useProvenance();
  const notInSnapshot = provenance?.notInSnapshot;
  const data = useMemo(() => rows(dashboard, t, notInSnapshot ?? []), [dashboard, t, notInSnapshot]);
  const [url] = useUrlState(workSearch);
  const owners = useOwnerFilters(dashboard, data, url);
  const ownerColumns = useOwnerColumns<Row>(dashboard);
  const liveRequests = provenance ? provenance.parts["pull-requests"].kind !== provenance.parts.document.kind : false;
  const checks = useMemo(
    () => ({
      success: { label: t.work.checks.success, tone: "success" as const },
      failure: { label: t.work.checks.failure, tone: "destructive" as const },
      pending: { label: t.work.checks.pending, tone: "info" as const },
      none: { label: t.work.checks.none, tone: "neutral" as const },
    }),
    [t],
  );
  const filters = useMemo(
    () => ({ checks: { title: t.work.columns.checks, options: Object.entries(checks).map(([value, { label }]) => ({ value, label })) }, ...owners }),
    [checks, t, owners],
  );
  const columns = useMemo<DataColumn<Row>[]>(
    () => [
      {
        ...textColumn<Row>("number", t.work.columns.number, { variant: "mono", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => (
          <ExternalLink href={row.original.url} mono>
            {`#${row.original.number}`}
          </ExternalLink>
        ),
      } as DataColumn<Row>,
      {
        ...textColumn<Row>("title", t.work.columns.title, { variant: "strong", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => (
          <span className="flex min-w-40 flex-col gap-1 whitespace-normal">
            <span className="flex flex-wrap items-center gap-2 font-medium">
              {row.original.title}
              {row.original.draft ? <Badge variant="outline">{t.work.draft}</Badge> : null}
            </span>
            {row.original.card ? (
              <span className="text-sm">
                <ExecutionLink pr={row.original.number} label={t.delivery.openCard(row.original.number)}>
                  {t.delivery.card}
                </ExecutionLink>
              </span>
            ) : null}
          </span>
        ),
      } as DataColumn<Row>,
      textColumn<Row>("author", t.work.columns.author, { variant: "muted" }),
      statusColumn<Row, Checks>("checks", t.work.columns.checks, { options: checks }),
      {
        ...textColumn<Row>("review", t.work.columns.review),
        cell: ({ row }: { row: { original: Row } }) =>
          row.original.pending ? (
            <span className="text-muted-foreground">{row.original.review}</span>
          ) : (
            <StatusBadge label={row.original.review} tone={statusTone(row.original.review)} />
          ),
      } as DataColumn<Row>,
      textColumn<Row>("artefacts", t.work.columns.artefacts, { variant: "muted" }),
      ...ownerColumns,
      dateColumn<Row>("updated", t.work.columns.updated),
    ],
    [t, checks, ownerColumns],
  );
  return (
    <>
      <GitHubNotice dashboard={dashboard} />
      <TrackerNotice dashboard={dashboard} />
      <section aria-labelledby="collisions-title" className="flex flex-col gap-3">
        <div className="flex flex-col gap-1">
          <h2 id="collisions-title" className="font-medium">
            {t.work.collisionsTitle}
          </h2>
          <p className="text-muted-foreground">{t.work.collisionsDescription}</p>
          <PanelSource parts={["document"]} />
          {liveRequests ? <p className="text-sm text-muted-foreground">{t.source.collisionsNote}</p> : null}
        </div>
        <Collisions dashboard={dashboard} />
      </section>
      {/* the table scrolls inside its section instead of widening the page (the Item and Epic columns, spec 620) */}
      <section aria-labelledby="pull-requests-title" className="flex flex-col gap-3 contain-inline-size">
        <div className="flex flex-col gap-1">
          <h2 id="pull-requests-title" className="font-medium">
            {t.work.pullRequests}
          </h2>
          <PanelSource parts={["pull-requests"]} />
        </div>
        <DataTable
          mode="client"
          label={t.work.pullRequests}
          data={data}
          columns={columns}
          search={workSearch}
          searchPlaceholder={t.work.search}
          searchText={searchText}
          getRowId={getRowId}
          rowLabel={rowLabel}
          filters={filters}
          empty={<EmptyState icon={<GitPullRequestIcon />} title={t.work.emptyTitle} description={t.work.emptyDescription} />}
        />
      </section>
    </>
  );
}

function Collisions({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { collisions } = dashboard;
  if (collisions.length === 0) return <p className="text-muted-foreground">{t.work.noCollisions}</p>;
  const order = { conflict: 0, "same-item": 1, union: 2 };
  return (
    <ul className="flex flex-col gap-3">
      {[...collisions]
        .sort((a, b) => order[a.kind] - order[b.kind])
        .map((collision: Collision) => {
          const [a, b] = collision.pull_requests;
          const what = collision.item ?? (collision.issue ? `#${collision.issue}` : "");
          const title =
            collision.kind === "conflict" ? t.work.conflict(a, b) : collision.kind === "union" ? t.work.union(a, b) : t.work.sameItem(a, b, what);
          return (
            <li key={`${a}-${b}`}>
              <Alert variant={collision.kind === "conflict" ? "destructive" : "default"}>
                {collision.kind === "union" ? <InfoIcon /> : <TriangleAlertIcon />}
                <AlertTitle>{title}</AlertTitle>
                <AlertDescription className="flex flex-col gap-2">
                  {collision.specs.length > 0 ? <span>{t.work.specsShared(collision.specs.join(", "))}</span> : null}
                  {collision.files.length > 0 ? (
                    <span className="flex flex-wrap gap-1">
                      {collision.files.map((file) => (
                        <Code key={file}>{file}</Code>
                      ))}
                    </span>
                  ) : null}
                  {collision.kind === "union" ? (
                    <>
                      <span className="flex flex-wrap gap-1">
                        {collision.union_files.map((file) => (
                          <Code key={file}>{file}</Code>
                        ))}
                      </span>
                      <span>{t.work.unionNote}</span>
                    </>
                  ) : null}
                  {collision.kind === "same-item" ? <span>{t.work.sameItemNote}</span> : null}
                  <span className="flex flex-wrap gap-3">
                    {[a, b].map((number) => (
                      <ExternalLink key={number} href={githubUrl(dashboard, "pull", number)}>
                        {t.work.open(number)}
                      </ExternalLink>
                    ))}
                  </span>
                </AlertDescription>
              </Alert>
            </li>
          );
        })}
    </ul>
  );
}
