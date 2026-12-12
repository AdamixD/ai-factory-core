import { GitBranchIcon, GitCommitHorizontalIcon, OctagonAlertIcon, TriangleAlertIcon } from "lucide-react";
import { useCallback, useMemo } from "react";
import { useDashboard } from "@/api/dashboard";
import { type DataColumn, DataTable, dateColumn, StatusBadge, textColumn } from "@/components/blocks/data-table";
import { ButtonLink, Link } from "@/components/blocks/navigation";
import { PageContainer, PageSection, PageSections } from "@/components/blocks/page";
import { useFormat } from "@/components/blocks/i18n";
import { EmptyState } from "@/components/blocks/states";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { currentEpic, type Dashboard, gateTone, githubUrl, stageProgress, waitingDecisions } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { Code, ExternalLink, GitHubNotice, Inline, LINK_LOOK, PageHeading, PanelSource, Status, WithDashboard } from "@/lib/view";
import { overviewSearch } from "./search";

// Overview (ADR-0062, the landing view): where we are, what blocks us, what comes next, and the
// latest release with every change since it in the data table (spec 575). Locally, the current
// branch's step on top.

/** The type of a change whose subject names none (a direct commit); never a Conventional type. */
const NO_TYPE = "-";

interface ChangeRow {
  id: string;
  subject: string;
  type: string;
  pull_request: number | null;
  date: string;
}

const getRowId = (row: ChangeRow) => row.id;
const rowLabel = (row: ChangeRow) => row.subject;
const searchText = (row: ChangeRow) => row.subject;

export function OverviewPage() {
  const t = useText();
  const { data } = useDashboard();
  return (
    <PageContainer>
      {/* The repository's name can be long and has no break opportunity: it wraps anywhere (spec 579). */}
      <PageHeading
        title={t.pages.overview}
        description={<span className="wrap-anywhere">{data?.repository.name ? t.overview.description(data.repository.name) : t.overview.descriptionUnknown}</span>}
      />
      <WithDashboard shape="sections">{(dashboard) => <Overview dashboard={dashboard} />}</WithDashboard>
    </PageContainer>
  );
}

function Overview({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  return (
    <>
      <GitHubNotice dashboard={dashboard} />
      {dashboard.generated.mode === "local" ? <BranchCard dashboard={dashboard} /> : null}
      <PageSections>
        <PageSection title={t.overview.stageTitle} description={t.overview.stageDescription}>
          <PanelSource parts={["document"]} />
          <Stage dashboard={dashboard} />
        </PageSection>
        <PageSection title={t.overview.blockedTitle} description={t.overview.blockedDescription}>
          <PanelSource parts={["document", "pull-requests"]} />
          <Blocked dashboard={dashboard} />
        </PageSection>
        <PageSection title={t.overview.nextTitle} description={t.overview.nextDescription}>
          <PanelSource parts={["document"]} />
          <Next dashboard={dashboard} />
        </PageSection>
        <PageSection title={t.overview.releaseTitle} description={t.overview.releaseDescription}>
          <PanelSource parts={["document"]} />
          <Release dashboard={dashboard} />
        </PageSection>
      </PageSections>
    </>
  );
}

function BranchCard({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { status } = dashboard;
  return (
    <Card>
      <CardContent className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex min-w-0 flex-col gap-1">
          <p className="text-sm text-muted-foreground">{t.overview.myBranch}</p>
          <PanelSource parts={["document"]} />
          <p className="flex flex-wrap items-center gap-2 font-medium">
            <GitBranchIcon aria-hidden className="size-4" />
            <span className="font-mono">{status.branch.name ?? "–"}</span>
            <Badge variant="secondary">{status.step}</Badge>
          </p>
        </div>
        <ButtonLink to="/branch" variant="outline">
          {t.overview.openBranch}
        </ButtonLink>
      </CardContent>
    </Card>
  );
}

function Stage({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { stage, items } = dashboard;
  const epic = currentEpic(items);
  const progress = stageProgress(items);
  return (
    <dl className="grid gap-x-6 gap-y-4 sm:grid-cols-4">
      <dt className="text-sm text-muted-foreground">{t.overview.stage}</dt>
      <dd className="sm:col-span-3 flex flex-wrap items-center gap-2">
        {stage.stages.map((name) => (
          <Badge key={name} variant={name === stage.current ? "default" : "outline"} aria-current={name === stage.current ? "step" : undefined}>
            {name}
          </Badge>
        ))}
        {!stage.current ? <span className="text-sm text-muted-foreground">{stage.reason ?? t.overview.noStage}</span> : null}
      </dd>
      {stage.gate ? (
        <>
          <dt className="text-sm text-muted-foreground">{t.overview.gate}</dt>
          <dd className="sm:col-span-3"><Inline text={stage.gate} /></dd>
        </>
      ) : null}
      {stage.done_when ? (
        <>
          <dt className="text-sm text-muted-foreground">{t.overview.doneWhen}</dt>
          <dd className="sm:col-span-3"><Inline text={stage.done_when} /></dd>
        </>
      ) : null}
      {epic ? (
        <>
          <dt className="text-sm text-muted-foreground">{t.overview.epic}</dt>
          <dd className="sm:col-span-3 flex flex-col gap-1">
            <span className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-sm">{epic.id}</span>
              <span className="font-medium"><Inline text={epic.title} /></span>
              <Status value={epic.state} />
            </span>
            {/* the catalogue's grey bar: progress is information, not an alarm; the primary blue is the current stage only (spec 643 FR-005) */}
            <span className="flex items-center gap-3">
              <Progress
                value={progress.total === 0 ? 0 : (progress.done / progress.total) * 100}
                aria-label={t.overview.epicProgress}
                aria-valuetext={t.overview.progress(progress.done, progress.total)}
                className="max-w-48 flex-1"
              />
              <span className="text-sm text-muted-foreground">{t.overview.progress(progress.done, progress.total)}</span>
            </span>
          </dd>
        </>
      ) : null}
    </dl>
  );
}

/** The tone icon of a blocker: the shape differs as well as the colour, and the badge beside it says it in words (E10). */
function ToneIcon({ tone }: { tone: "destructive" | "warning" }) {
  return tone === "destructive" ? (
    <OctagonAlertIcon aria-hidden className="mt-0.5 size-4 shrink-0 text-destructive" />
  ) : (
    <TriangleAlertIcon aria-hidden className="mt-0.5 size-4 shrink-0 text-warning" />
  );
}

/**
 * What blocks the work, each an exception with a tone icon and a tinted badge (spec 643 FR-001–FR-004): closed
 * gates, failing pull requests, collisions between open pull requests and the decisions that wait.
 */
function Blocked({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const gates = dashboard.status.gates;
  const failing = dashboard.github.pull_requests.filter((pr) => pr.checks === "failure");
  const collisions = dashboard.collisions.filter((collision) => collision.kind !== "union");
  const decisions = waitingDecisions(dashboard);
  const waiting = decisions.adrs + decisions.changes + decisions.requirements;
  if (gates.length === 0 && failing.length === 0 && collisions.length === 0 && waiting === 0) {
    return <p className="text-muted-foreground">{t.overview.nothingBlocks}</p>;
  }
  const registers = [
    { to: "/decisions", count: decisions.adrs, label: t.overview.decisionsAdrs },
    { to: "/changes", count: decisions.changes, label: t.overview.decisionsChanges },
    { to: "/requirements", count: decisions.requirements, label: t.overview.decisionsRequirements },
  ] as const;
  return (
    <ul className="flex flex-col gap-4">
      {gates.map((gate) => {
        const tone = gateTone(gate);
        return (
          <li key={gate.id} className="flex gap-3">
            <ToneIcon tone={tone} />
            <span className="flex min-w-0 flex-col gap-1">
              <span className="flex flex-wrap items-center gap-2">
                <span className="font-mono text-sm font-medium">{gate.id}</span>
                <StatusBadge label={t.overview.gateBlocks(gate.blocks)} tone={tone} />
              </span>
              <span className="text-sm text-muted-foreground"><Inline text={gate.reason} /></span>
            </span>
          </li>
        );
      })}
      {failing.map((pr) => (
        <li key={`pr-${pr.number}`} className="flex gap-3">
          <ToneIcon tone="destructive" />
          <span className="flex min-w-0 flex-wrap items-center gap-2">
            <StatusBadge label={t.overview.failing} tone="destructive" />
            <ExternalLink href={pr.url} inline>{`#${pr.number} ${pr.title}`}</ExternalLink>
          </span>
        </li>
      ))}
      {collisions.length > 0 ? (
        <li className="flex gap-3">
          <ToneIcon tone="warning" />
          <span className="flex min-w-0 flex-wrap items-center gap-2">
            <StatusBadge label={t.overview.collisionCount(collisions.length)} tone="warning" />
            <Link to="/work" aria-label={t.overview.collisions(collisions.length)} className={`${LINK_LOOK} underline`}>
              {t.overview.collisionsLink}
            </Link>
          </span>
        </li>
      ) : null}
      {waiting > 0 ? (
        <li className="flex gap-3">
          <ToneIcon tone="warning" />
          <span className="flex min-w-0 flex-wrap items-center gap-2">
            <StatusBadge label={t.overview.decisionsWait(waiting)} tone="warning" />
            {registers
              .filter((register) => register.count > 0)
              .map((register) => (
                <Link key={register.to} to={register.to} search={{ status: ["proposed"] }} className={`${LINK_LOOK} text-sm underline`}>
                  {register.label(register.count)}
                </Link>
              ))}
          </span>
        </li>
      ) : null}
    </ul>
  );
}

function Next({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const ready = dashboard.items.filter((item) => item.horizon === "Now" && item.state === "ready" && item.kind !== "epic");
  return (
    <div className="flex flex-col gap-4">
      <ol className="flex flex-col gap-2">
        {dashboard.status.next.map((step) => (
          <li key={step.run} className="flex flex-col gap-1">
            <Code>{step.run}</Code>
            <span className="text-sm text-muted-foreground"><Inline text={step.why} /></span>
          </li>
        ))}
      </ol>
      <div className="flex flex-col gap-2">
        <h3 className="font-medium">{t.overview.ready}</h3>
        {ready.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t.overview.noReady}</p>
        ) : (
          <ul className="flex flex-col gap-1">
            {ready.map((item) => (
              <li key={item.id} className="flex flex-wrap items-baseline gap-2 text-sm">
                <span className="font-mono">{item.id}</span>
                <span><Inline text={item.title} /></span>
                {item.issue ? <ExternalLink href={githubUrl(dashboard, "issues", item.issue)}>{`#${item.issue}`}</ExternalLink> : null}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function Release({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const format = useFormat();
  const { latest, since, since_total: total } = dashboard.release;
  const cut = since.length < total;
  const count = !cut ? t.overview.since(total) : latest ? t.overview.sinceCut(since.length, total) : t.overview.newestOf(since.length, total);
  return (
    <div className="flex flex-col gap-3">
      <p className="font-medium">{latest ? t.overview.latest(latest.tag, format.date(latest.date)) : t.overview.noRelease}</p>
      {total === 0 ? (
        <p className="text-sm text-muted-foreground">{t.overview.noChanges}</p>
      ) : (
        <>
          <p className="text-sm text-muted-foreground">{count}</p>
          <Changes dashboard={dashboard} />
        </>
      )}
    </div>
  );
}

function Changes({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const data = useMemo<ChangeRow[]>(() => {
    // the contract's SHAs are short: two of up to 1,000 may collide, and a row id must be unique
    const seen = new Set<string>();
    return dashboard.release.since.map((change, index) => {
      const id = seen.has(change.sha) ? `${change.sha}-${index}` : change.sha;
      seen.add(id);
      return { id, subject: change.subject, type: change.type ?? NO_TYPE, pull_request: change.pull_request, date: change.date };
    });
  }, [dashboard]);
  const typeLabel = useCallback((type: string) => (type === NO_TYPE ? t.overview.noType : type), [t]);
  const filters = useMemo(() => {
    const present = new Set(data.map((row) => row.type));
    const types = [...present].filter((type) => type !== NO_TYPE).sort();
    if (present.has(NO_TYPE)) types.push(NO_TYPE);
    return { type: { title: t.overview.columns.type, options: types.map((value) => ({ value, label: typeLabel(value) })) } };
  }, [data, t, typeLabel]);
  const columns = useMemo<DataColumn<ChangeRow>[]>(
    () => [
      {
        ...textColumn<ChangeRow>("subject", t.overview.columns.subject, { variant: "strong", hideable: false }),
        cell: ({ row }: { row: { original: ChangeRow } }) => <span className="block min-w-64 whitespace-normal font-medium">{row.original.subject}</span>,
      } as DataColumn<ChangeRow>,
      {
        ...textColumn<ChangeRow>("type", t.overview.columns.type),
        cell: ({ row }: { row: { original: ChangeRow } }) => <Badge variant="outline">{typeLabel(row.original.type)}</Badge>,
      } as DataColumn<ChangeRow>,
      {
        ...textColumn<ChangeRow>("pull_request", t.overview.columns.pullRequest, { variant: "mono", sortable: false }),
        cell: ({ row }: { row: { original: ChangeRow } }) =>
          row.original.pull_request ? (
            <ExternalLink href={githubUrl(dashboard, "pull", row.original.pull_request)} mono>
              {`#${row.original.pull_request}`}
            </ExternalLink>
          ) : (
            <span className="text-muted-foreground">–</span>
          ),
      } as DataColumn<ChangeRow>,
      dateColumn<ChangeRow>("date", t.overview.columns.date),
    ],
    [t, dashboard, typeLabel],
  );
  return (
    <DataTable
      mode="client"
      label={t.overview.changes}
      data={data}
      columns={columns}
      search={overviewSearch}
      searchPlaceholder={t.overview.searchChanges}
      searchText={searchText}
      getRowId={getRowId}
      rowLabel={rowLabel}
      filters={filters}
      empty={<EmptyState icon={<GitCommitHorizontalIcon />} title={t.overview.changesEmptyTitle} description={t.overview.changesEmptyDescription} />}
    />
  );
}
