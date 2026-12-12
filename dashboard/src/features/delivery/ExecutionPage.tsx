import { GitPullRequestIcon, SearchXIcon } from "lucide-react";
import { type ReactNode, useMemo } from "react";
import { type DataColumn, DataTable, StatusBadge, textColumn } from "@/components/blocks/data-table";
import { useFormat } from "@/components/blocks/i18n";
import { ButtonLink, useUrlState } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { type Dashboard, type Fact, githubUrl, type ReviewRound, statusTone, type Usage, type UsageStep, type UsageTool } from "@/domain/dashboard";
import { cardsOf } from "@/domain/delivery";
import { OwnerBadges } from "@/lib/owner-view";
import { useText } from "@/lib/text";
import { ExternalLink, Inline, PageHeading, PanelSource, WithDashboard } from "@/lib/view";
import { executionSearch } from "./search";
import { type CostCell, costColumn, countColumn, useCost, useCostCell, useCountWords, useDuration } from "./values";

// The execution card (FR-37, ADR-0097; spec 237): how a pull request went from its issue to its
// merge – the times between, the review rounds with their kind, scope, escalation, commit and P0–P3
// (spec 565), the failed CI runs, the size and the tasks, and from its execution record (ADR-0096)
// the Spec Kit step durations and the agent's usage – the tokens by kind and their cost in USD at list prices (spec 524, ADR-0106).
// `?pr=<n>` shows one pull request, `?item=<id>` every pull request of a roadmap item.
// A missing value says "unknown" or "no data" with the reason, never 0.

export function ExecutionPage() {
  const t = useText();
  const [search] = useUrlState(executionSearch);
  return (
    <PageContainer>
      <PageHeading
        title={t.pages.execution}
        description={t.execution.description}
        actions={
          <ButtonLink to="/delivery" variant="outline">
            {t.execution.toDelivery}
          </ButtonLink>
        }
      />
      <WithDashboard shape="sections">{(dashboard) => <Execution dashboard={dashboard} search={search} />}</WithDashboard>
    </PageContainer>
  );
}

function Execution({ dashboard, search }: { dashboard: Dashboard; search: { pr?: number; item?: string } }) {
  const t = useText();
  const cards = cardsOf(dashboard, search);
  if (cards.kind === "none") {
    return <EmptyState icon={<GitPullRequestIcon />} title={t.execution.noneTitle} description={t.execution.noneDescription} />;
  }
  if (cards.kind === "unknown-item") {
    return <EmptyState icon={<SearchXIcon />} title={t.execution.unknownItemTitle(cards.id)} description={t.execution.unknownItemDescription} />;
  }
  if (cards.kind === "pull-request" && cards.facts.length === 0) {
    return <EmptyState icon={<SearchXIcon />} title={t.execution.notFoundTitle(cards.number)} description={t.execution.notFoundDescription} />;
  }
  return (
    <div className="flex flex-col gap-6">
      <PanelSource parts={["document"]} />
      {cards.kind === "item" ? (
        <div className="flex flex-col gap-1">
          <h2 className="font-medium">
            <Inline text={t.execution.item(cards.item.id, cards.item.title)} />
          </h2>
          {cards.facts.length === 0 ? <p className="text-muted-foreground">{t.execution.noPullRequests}</p> : null}
        </div>
      ) : null}
      {cards.facts.map((fact) => (
        <FactCard key={fact.number} dashboard={dashboard} fact={fact} heading={cards.kind === "item" ? 3 : 2} />
      ))}
    </div>
  );
}

function FactCard({ dashboard, fact, heading }: { dashboard: Dashboard; fact: Fact; heading: 2 | 3 }) {
  const t = useText();
  const Heading = heading === 2 ? "h2" : "h3";
  const titleId = `card-${fact.number}`;
  const level = heading === 2 ? 3 : 4;
  return (
    <Card aria-labelledby={titleId} role="region">
      <CardHeader>
        <CardTitle>
          <Heading id={titleId} className="flex flex-wrap items-center gap-2">
            <span>{t.execution.pullRequest(fact.number)}</span>
            <StatusBadge label={t.execution.states[fact.state]} tone={fact.state === "merged" ? "success" : "info"} />
            <OwnerBadges dashboard={dashboard} issue={fact.issue} />
          </Heading>
        </CardTitle>
        <p className="font-medium">
          <Inline text={fact.title} />
        </p>
        <ExternalLink href={githubUrl(dashboard, "pull", fact.number)}>{t.github.open}</ExternalLink>
      </CardHeader>
      <CardContent className="flex flex-col gap-8">
        <Timeline fact={fact} level={level} />
        <Change dashboard={dashboard} fact={fact} level={level} />
        <Review dashboard={dashboard} fact={fact} level={level} />
        <Steps fact={fact} level={level} />
        <UsagePart fact={fact} level={level} />
      </CardContent>
    </Card>
  );
}

function Part({ title, level, children }: { title: string; level: 3 | 4; children: ReactNode }) {
  const Heading = level === 3 ? "h3" : "h4";
  return (
    <section className="flex flex-col gap-3">
      <Heading className="font-medium">{title}</Heading>
      {children}
    </section>
  );
}

/** A heading one level below its part's. */
function SubHeading({ level, children }: { level: 3 | 4; children: ReactNode }) {
  const Heading = level === 3 ? "h4" : "h5";
  return <Heading className="text-sm font-medium">{children}</Heading>;
}

function Timeline({ fact, level }: { fact: Fact; level: 3 | 4 }) {
  const t = useText();
  const format = useFormat();
  const duration = useDuration();
  const { times } = fact;
  const between = (start: string | null, end: string | null) =>
    start && end ? duration((Date.parse(end) - Date.parse(start)) / 1000) : t.delivery.unknown;
  const moments = (["issue_opened", "first_commit", "opened", "merged"] as const).map((key) => ({
    key,
    label: t.execution.times[key],
    value: times[key] ? format.dateTime(times[key]) : key === "merged" && fact.state === "open" ? t.execution.notMerged : t.delivery.unknown,
  }));
  return (
    <Part level={level} title={t.execution.timelineTitle}>
      <dl className="grid gap-x-6 gap-y-2 sm:grid-cols-2">
        {moments.map((moment) => (
          <div key={moment.key} className="flex flex-col">
            <dt className="text-sm text-muted-foreground">{moment.label}</dt>
            <dd className="tabular-nums">{moment.value}</dd>
          </div>
        ))}
      </dl>
      <dl className="grid gap-x-6 gap-y-2 sm:grid-cols-3">
        {(
          [
            ["started", times.issue_opened, times.first_commit],
            ["opened", times.first_commit, times.opened],
            ["merged", times.opened, times.merged],
          ] as const
        ).map(([key, start, end]) => (
          <div key={key} className="flex flex-col rounded-md border p-3">
            <dt className="text-sm text-muted-foreground">{t.execution.between[key]}</dt>
            <dd className="font-medium tabular-nums">{key === "merged" && fact.state === "open" ? t.execution.notMerged : between(start, end)}</dd>
          </div>
        ))}
      </dl>
    </Part>
  );
}

function Change({ dashboard, fact, level }: { dashboard: Dashboard; fact: Fact; level: 3 | 4 }) {
  const t = useText();
  const format = useFormat();
  const open = fact.state === "open" ? dashboard.github.pull_requests.find((pr) => pr.number === fact.number) : undefined;
  const rows: [string, string][] = [
    [t.execution.path, fact.path ? t.execution.paths[fact.path] : t.execution.paths.none],
    [t.execution.size, fact.size ? t.execution.sizeValue(format.number(fact.size.files), format.number(fact.size.additions), format.number(fact.size.deletions)) : t.delivery.unknown],
    [t.execution.tasks, fact.tasks ? t.execution.tasksValue(fact.tasks.done, fact.tasks.total) : t.delivery.unknown],
    [fact.state === "open" ? t.execution.failedRunsOpen : t.execution.failedRuns, fact.failed_runs === null ? t.delivery.unknown : format.number(fact.failed_runs)],
    ...(open ? [[t.execution.checks, t.work.checks[open.checks]] as [string, string]] : []),
  ];
  return (
    <Part level={level} title={t.execution.changeTitle}>
      <dl className="grid gap-x-6 gap-y-2 sm:grid-cols-2">
        {rows.map(([label, value]) => (
          <div key={label} className="flex flex-col">
            <dt className="text-sm text-muted-foreground">{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    </Part>
  );
}

interface RoundRow {
  id: string;
  number: number;
  kind: string;
  reason: string | null;
  date: string;
  verdict: string;
  scope: string;
  escalation: string;
  sha: string;
  url: string | null;
  P0: number;
  P1: number;
  P2: number;
  P3: number;
}

/** A round's kind as the card says it: a review round by its number among review rounds, a technical
 *  round by its kind (ADR-0071; spec 565). A document written before spec 565 has no kind: a review round. */
function kindLabel(round: ReviewRound, t: ReturnType<typeof useText>): string {
  if (round.kind === "ci") return t.execution.roundKind.ci;
  if (round.kind === "base merge") return t.execution.roundKind.baseMerge;
  if (round.kind === "technical") return t.execution.roundKind.technical;
  return t.execution.roundKind.review(round.review ?? round.number);
}

function Review({ dashboard, fact, level }: { dashboard: Dashboard; fact: Fact; level: 3 | 4 }) {
  const t = useText();
  const format = useFormat();
  const { review } = fact;
  const data = useMemo(
    () =>
      review.rounds.map(
        (round: ReviewRound): RoundRow => ({
          id: String(round.number),
          number: round.number,
          kind: kindLabel(round, t),
          reason: round.reason ?? null,
          date: format.date(round.date),
          verdict: round.verdict ?? "–",
          // the record's own words: only `narrow` has a translation; escalations stay verbatim (ADR-0037)
          scope: round.scope ? (round.scope === "narrow" ? t.execution.scopeNarrow : round.scope) : "–",
          escalation: round.escalated ?? "–",
          sha: round.sha.slice(0, 7),
          url: githubUrl(dashboard, "commit", round.sha),
          ...round.findings,
        }),
      ),
    [review, format, t, dashboard],
  );
  const words = useCountWords();
  const columns = useMemo<DataColumn<RoundRow>[]>(
    () => [
      countColumn<RoundRow>("number", t.execution.roundColumns.number, words, { sortable: false }),
      {
        ...textColumn<RoundRow>("kind", t.execution.roundColumns.kind, { sortable: false }),
        cell: ({ row }: { row: { original: RoundRow } }) => (
          <span className="flex min-w-40 flex-col gap-0.5 whitespace-normal">
            <span>{row.original.kind}</span>
            {row.original.reason ? (
              <span className="text-sm text-muted-foreground">
                <Inline text={row.original.reason} />
              </span>
            ) : null}
          </span>
        ),
      } as DataColumn<RoundRow>,
      textColumn<RoundRow>("date", t.execution.roundColumns.date, { variant: "muted", sortable: false }),
      {
        ...textColumn<RoundRow>("verdict", t.execution.roundColumns.verdict, { sortable: false }),
        cell: ({ row }: { row: { original: RoundRow } }) => <StatusBadge label={row.original.verdict} tone={statusTone(row.original.verdict)} />,
      } as DataColumn<RoundRow>,
      textColumn<RoundRow>("scope", t.execution.roundColumns.scope, { sortable: false }),
      {
        ...textColumn<RoundRow>("escalation", t.execution.roundColumns.escalation, { sortable: false }),
        cell: ({ row }: { row: { original: RoundRow } }) => <span className="block min-w-32 whitespace-normal">{row.original.escalation}</span>,
      } as DataColumn<RoundRow>,
      {
        ...textColumn<RoundRow>("sha", t.execution.roundColumns.commit, { sortable: false }),
        cell: ({ row }: { row: { original: RoundRow } }) => (
          <ExternalLink href={row.original.url} mono>
            {row.original.sha}
          </ExternalLink>
        ),
      } as DataColumn<RoundRow>,
      ...(["P0", "P1", "P2", "P3"] as const).map((severity) => countColumn<RoundRow>(severity, severity, words, { sortable: false })),
    ],
    [t, words],
  );
  let summary: ReactNode = null;
  if (review.source === "record") {
    const technical = review.rounds.filter((round) => round.kind != null).length;
    summary = t.execution.roundSummary(review.rounds.length - technical, technical);
  }
  // the verdict is a status badge whose dot follows the state map, with the round in words (spec 643 FR-014)
  const verdict = review.last ? <StatusBadge label={review.last.verdict ?? "–"} tone={statusTone(review.last.verdict)} /> : null;
  if (review.source === "line" && review.last) summary = <>{verdict} {t.execution.reviewLine(review.last.round)}</>;
  if (review.source === "comment" && review.last) summary = <>{verdict} {t.execution.reviewComment(review.last.round)}</>;
  if (review.source === null) summary = t.execution.noReview;
  return (
    <Part level={level} title={t.execution.reviewTitle}>
      {summary ? <p className="flex flex-wrap items-center gap-2">{summary}</p> : null}
      {review.source === "record" ? (
        <DataTable
          mode="short"
          label={t.execution.reviewTitle}
          data={data}
          columns={columns}
          getRowId={(row) => row.id}
          rowLabel={(row) => String(row.number)}
          empty={<p className="text-muted-foreground">{t.execution.noReview}</p>}
        />
      ) : null}
    </Part>
  );
}

/** The label of where a step's start comes from (spec 525 contracts/execution-record-v2.md "Readers"). */
function stepSource(source: string | null, t: ReturnType<typeof useText>): string {
  if (source === null) return t.delivery.unknown;
  const approximate: Record<string, string> = { commits: t.execution.commits, hook: t.execution.hook, "review.md": t.execution.reviewRecord };
  return approximate[source] ?? t.execution.session(source);
}

interface StepRow {
  id: string;
  step: string;
  start: string;
  duration: string;
  source: string;
}

function Steps({ fact, level }: { fact: Fact; level: 3 | 4 }) {
  const t = useText();
  const format = useFormat();
  const duration = useDuration();
  const { usage } = fact;
  const data = useMemo(
    () =>
      (usage.steps ?? []).map(
        (step: UsageStep): StepRow => ({
          id: step.step,
          step: t.execution.steps[step.step],
          start: step.at ? format.dateTime(step.at) : t.delivery.unknown,
          duration: step.seconds === null ? t.delivery.unknown : duration(step.seconds),
          source: stepSource(step.source, t),
        }),
      ),
    [usage, t, format, duration],
  );
  const columns = useMemo<DataColumn<StepRow>[]>(
    () => [
      textColumn<StepRow>("step", t.execution.stepColumns.step, { variant: "strong", hideable: false, sortable: false }),
      textColumn<StepRow>("start", t.execution.stepColumns.start, { variant: "muted", sortable: false }),
      textColumn<StepRow>("duration", t.execution.stepColumns.duration, { sortable: false }),
      textColumn<StepRow>("source", t.execution.stepColumns.source, { variant: "muted", sortable: false }),
    ],
    [t],
  );
  return (
    <Part level={level} title={t.execution.stepsTitle}>
      {usage.source === null ? (
        <p className="text-muted-foreground">{t.execution.noStepsData}</p>
      ) : usage.steps === null ? (
        <p className="text-muted-foreground">{t.execution.noSteps}</p>
      ) : (
        <DataTable
          mode="short"
          label={t.execution.stepsTitle}
          data={data}
          columns={columns}
          getRowId={(row) => row.id}
          rowLabel={(row) => row.step}
          empty={<p className="text-muted-foreground">{t.delivery.noData}</p>}
        />
      )}
    </Part>
  );
}

interface ToolRow {
  id: string;
  tool: string;
  status: string;
  models: string;
  requests: number | null;
  active: string;
  waiting: string;
  unattributed: string;
}

interface TokenRow {
  id: string;
  tool: string;
  cost: CostCell;
  input: number | null;
  cacheRead: number | null;
  cacheWrite: number | null;
  output: number | null;
  tokens: number | null;
}

function UsagePart({ fact, level }: { fact: Fact; level: 3 | 4 }) {
  const t = useText();
  const format = useFormat();
  const duration = useDuration();
  const costCell = useCostCell();
  const { usage } = fact;
  const data = useMemo(() => {
    const time = (value: number | null) => (value === null ? t.delivery.unknown : duration(value));
    return usage.tools.map(
      (tool: UsageTool): ToolRow => ({
        id: tool.tool,
        tool: tool.tool,
        status: tool.status,
        models: tool.models.length ? tool.models.join(", ") : t.delivery.unknown,
        requests: tool.requests,
        active: time(tool.active_seconds),
        waiting: time(tool.waiting_seconds),
        unattributed: time(tool.unattributed_seconds),
      }),
    );
  }, [usage, t, duration]);
  const tokens = useMemo(
    () =>
      usage.tools.map(
        (tool: UsageTool): TokenRow => ({
          id: tool.tool,
          tool: tool.tool,
          cost: costCell(tool.cost, { reason: true }),
          input: tool.input_tokens,
          cacheRead: tool.cache_read_tokens,
          cacheWrite: tool.cache_write_tokens,
          output: tool.output_tokens,
          tokens: tool.tokens,
        }),
      ),
    [usage, costCell],
  );
  const words = useCountWords();
  const columns = useMemo<DataColumn<ToolRow>[]>(
    () => [
      textColumn<ToolRow>("tool", t.execution.usageColumns.tool, { variant: "strong", hideable: false }),
      textColumn<ToolRow>("status", t.execution.usageColumns.status, { variant: "muted" }),
      textColumn<ToolRow>("models", t.execution.usageColumns.models, { variant: "mono" }),
      countColumn<ToolRow>("requests", t.execution.usageColumns.requests, words),
      textColumn<ToolRow>("active", t.execution.usageColumns.active),
      textColumn<ToolRow>("waiting", t.execution.usageColumns.waiting),
      textColumn<ToolRow>("unattributed", t.execution.usageColumns.unattributed, { variant: "muted" }),
    ],
    [t, words],
  );
  const tokenColumns = useMemo<DataColumn<TokenRow>[]>(
    () => [
      textColumn<TokenRow>("tool", t.execution.usageColumns.tool, { variant: "strong", hideable: false }),
      costColumn<TokenRow>("cost", t.execution.usageColumns.cost),
      countColumn<TokenRow>("input", t.execution.usageColumns.input, words),
      countColumn<TokenRow>("cacheRead", t.execution.usageColumns.cacheRead, words),
      countColumn<TokenRow>("cacheWrite", t.execution.usageColumns.cacheWrite, words),
      countColumn<TokenRow>("output", t.execution.usageColumns.output, words),
      countColumn<TokenRow>("tokens", t.execution.usageColumns.tokens, words),
    ],
    [t, words],
  );
  return (
    <Part level={level} title={t.execution.usageTitle}>
      {usage.source === null ? (
        <p className="text-muted-foreground">{t.execution.noData(usage.reason ?? t.delivery.noData)}</p>
      ) : (
        <>
          <p className="text-sm text-muted-foreground">
            <Inline
              text={usage.source === "record" && usage.head && usage.measured_at ? t.execution.measuredAt(usage.head, format.dateTime(usage.measured_at)) : t.execution.fromLine}
            />
          </p>
          {/* a narrow viewport: each table scrolls inside the card instead of widening the page */}
          <div className="contain-inline-size">
            <DataTable
              mode="short"
              label={t.execution.usageTitle}
              data={data}
              columns={columns}
              getRowId={(row) => row.id}
              rowLabel={(row) => row.tool}
              empty={<p className="text-muted-foreground">{t.delivery.noData}</p>}
            />
          </div>
          <p className="text-sm text-muted-foreground">{t.execution.unattributedHint}</p>
          <SubHeading level={level}>{t.execution.tokensTitle}</SubHeading>
          <div className="contain-inline-size">
            <DataTable
              mode="short"
              label={t.execution.tokensTitle}
              data={tokens}
              columns={tokenColumns}
              getRowId={(row) => row.id}
              rowLabel={(row) => row.tool}
              empty={<p className="text-muted-foreground">{t.delivery.noData}</p>}
            />
          </div>
          <TotalCost usage={usage} />
        </>
      )}
    </Part>
  );
}

/**
 * The pull request's total cost and what it rests on: list prices of a date, not a bill (spec 524
 * FR-013). The label stands wherever a cost is shown, also beside an unknown total.
 */
function TotalCost({ usage }: { usage: Usage }) {
  const t = useText();
  const format = useFormat();
  const cost = useCost();
  const value = cost(usage.cost);
  const dates = [usage.cost.as_of, ...usage.tools.map((tool) => tool.cost.as_of)].filter((date): date is string => date !== null).sort();
  const [earliest] = dates;
  return (
    <div className="flex flex-col gap-1">
      <p className="font-medium tabular-nums">
        <Inline text={value ? t.execution.totalCost(value) : t.execution.totalUnknown(usage.cost.reason ?? t.delivery.noData)} />
      </p>
      {earliest ? <p className="text-sm text-muted-foreground">{t.cost.estimate(format.date(earliest))}</p> : null}
    </div>
  );
}
