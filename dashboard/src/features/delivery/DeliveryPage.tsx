import { CircleAlertIcon, GitMergeIcon } from "lucide-react";
import { type ReactNode, useMemo } from "react";
import { type DataColumn, DataTable, dateColumn, textColumn } from "@/components/blocks/data-table";
import { useFormat } from "@/components/blocks/i18n";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { PageContainer, PageHeader, PageSection, PageSections } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { type Dashboard, type Fact, type Timed, type Window, WINDOW_IDS } from "@/domain/dashboard";
import { mergedIn, perWeek, share, windowOf } from "@/domain/delivery";
import { useText } from "@/lib/text";
import { PanelSource, WithDashboard } from "@/lib/view";
import { deliverySearch, mergedSearch, WINDOW_PARAMS, windowId } from "./search";
import { useDuration, useTokens } from "./values";

// Delivery (FR-37, ADR-0097; spec 237): the DORA-like aggregates and the AI review metrics of a
// window – since the latest release, 30 or 90 days – every median and rate with its sample size,
// and the window's merged pull requests with a link to each execution card. The numbers come
// computed in `dashboard.json`; a missing one says why, never 0.

export function DeliveryPage() {
  const t = useText();
  const [search, setSearch] = useUrlState(deliverySearch);
  const window = windowId(search.window);
  return (
    <PageContainer>
      <PageHeader
        title={t.pages.delivery}
        description={t.delivery.description}
        actions={
          <ToggleGroup
            aria-label={t.delivery.window}
            variant="outline"
            spacing={0}
            value={[window]}
            onValueChange={(value: unknown[]) => {
              const next = WINDOW_IDS.find((id) => value.includes(id));
              if (next) setSearch({ window: WINDOW_PARAMS[next], page: 1 });
            }}
          >
            {WINDOW_IDS.map((id) => (
              <ToggleGroupItem key={id} value={id}>
                {t.delivery.windows[id]}
              </ToggleGroupItem>
            ))}
          </ToggleGroup>
        }
      />
      <WithDashboard shape="sections">
        {(dashboard) => {
          const found = windowOf(dashboard, window);
          return found ? <Delivery dashboard={dashboard} window={found} /> : null;
        }}
      </WithDashboard>
    </PageContainer>
  );
}

function Delivery({ dashboard, window }: { dashboard: Dashboard; window: Window }) {
  const t = useText();
  const format = useFormat();
  return (
    <>
      <Sources dashboard={dashboard} />
      {window.start ? (
        <p className="text-sm text-muted-foreground">{t.delivery.range(format.dateTime(window.start), format.dateTime(window.end))}</p>
      ) : (
        <Alert>
          <CircleAlertIcon />
          <AlertDescription>{t.delivery.noRelease}</AlertDescription>
        </Alert>
      )}
      <PageSections>
        <PageSection id="flow" title={t.delivery.flowTitle} description={t.delivery.flowDescription}>
          <PanelSource parts={["document"]} />
          <Flow window={window} />
        </PageSection>
        <PageSection id="review" title={t.delivery.reviewTitle} description={t.delivery.reviewDescription}>
          <PanelSource parts={["document"]} />
          <Review dashboard={dashboard} window={window} />
        </PageSection>
      </PageSections>
      <section aria-labelledby="merged-title" className="flex flex-col gap-3">
        <div className="flex flex-col gap-1">
          <h2 id="merged-title" className="font-medium">
            {t.delivery.mergedTitle}
          </h2>
          <p className="text-muted-foreground">{t.delivery.mergedDescription}</p>
          <PanelSource parts={["document"]} />
        </div>
        <Merged dashboard={dashboard} window={window} />
      </section>
    </>
  );
}

/** Which GitHub reads of the delivery are missing, and why (FR-22: unavailable is data). */
function Sources({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { sources } = dashboard.delivery;
  const lines = (["pull_requests", "issues", "runs"] as const)
    .filter((name) => !sources[name].available)
    .map((name) => t.delivery.sources[name](sources[name].reason ?? "–"));
  if (sources.issues.available && !sources.issues.typed) lines.push(t.delivery.untyped);
  if (sources.pull_requests.truncated) lines.push(t.delivery.truncated);
  if (lines.length === 0) return null;
  return (
    <Alert>
      <CircleAlertIcon />
      <AlertTitle>{t.delivery.sourcesTitle}</AlertTitle>
      <AlertDescription>
        <ul className="flex list-disc flex-col gap-1 pl-4">
          {lines.map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      </AlertDescription>
    </Alert>
  );
}

/** One measure: its name, its value and the lines that qualify it (sample, counts, hint). */
function Tile({ title, value, children }: { title: string; value: ReactNode; children?: ReactNode }) {
  return (
    <Card size="sm">
      <CardHeader>
        <CardTitle>
          <h3 className="text-sm font-normal text-muted-foreground">{title}</h3>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-1">
        <p className="text-2xl font-semibold tabular-nums">{value}</p>
        <div className="flex flex-col gap-0.5 text-sm text-muted-foreground">{children}</div>
      </CardContent>
    </Card>
  );
}

function Tiles({ children }: { children: ReactNode }) {
  return <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{children}</div>;
}

/** A median with its sample: the duration and n, "No sample" with n = 0, or "Unavailable" and why. */
function MedianTile({ title, timed, hint }: { title: string; timed: Timed; hint: string }) {
  const t = useText();
  const duration = useDuration();
  const value = timed.reason ? t.delivery.unavailable : timed.median === null ? t.delivery.noSample : duration(timed.median);
  return (
    <Tile title={title} value={value}>
      {timed.reason ? <span>{timed.reason}</span> : <span>{t.delivery.sample(timed.n ?? 0)}</span>}
      <span>{hint}</span>
    </Tile>
  );
}

function Flow({ window }: { window: Window }) {
  const t = useText();
  const format = useFormat();
  const duration = useDuration();
  const rate = (count: number | null) => {
    const value = perWeek(count, window.seconds);
    return value === null ? null : t.delivery.perWeek(format.number(value, { maximumFractionDigits: 1 }));
  };
  const failure = window.change_failure;
  const failureShare = share(failure.bugs, failure.features);
  return (
    <Tiles>
      <Tile title={t.delivery.merges} value={window.merges === null ? t.delivery.unknown : format.number(window.merges)}>
        {rate(window.merges) ? <span>{rate(window.merges)}</span> : null}
      </Tile>
      <Tile
        title={t.delivery.releases}
        value={window.id === "release" ? (window.release?.tag ?? t.delivery.unknown) : window.releases === null ? t.delivery.unknown : format.number(window.releases)}
      >
        {window.id === "release" && window.release && window.seconds !== null ? (
          <span>{t.delivery.latestRelease(duration(window.seconds))}</span>
        ) : rate(window.releases) ? (
          <span>{rate(window.releases)}</span>
        ) : null}
      </Tile>
      <MedianTile title={t.delivery.leadTime} timed={window.lead_time} hint={t.delivery.leadTimeHint} />
      <Tile
        title={t.delivery.changeFailure}
        value={failure.reason ? t.delivery.unavailable : failureShare === null ? t.delivery.noSample : format.percent(failureShare)}
      >
        {failure.reason ? <span>{failure.reason}</span> : null}
        {failure.bugs !== null && failure.features !== null ? <span>{t.delivery.changeFailureCounts(failure.bugs, failure.features)}</span> : null}
        <span>{t.delivery.approximation}</span>
      </Tile>
      <MedianTile title={t.delivery.restore} timed={window.restore} hint={t.delivery.restoreHint} />
    </Tiles>
  );
}

function Review({ dashboard, window }: { dashboard: Dashboard; window: Window }) {
  const t = useText();
  const format = useFormat();
  const { first_pass: firstPass, rounds, findings } = window.review;
  const passed = firstPass ? share(firstPass.passed, firstPass.n) : null;
  const mean = rounds ? share(rounds.total, rounds.n) : null;
  const one = (value: number | null) => (value === null ? t.delivery.noSample : format.number(value, { maximumFractionDigits: 2 }));
  const { github } = dashboard;
  return (
    <Tiles>
      <Tile title={t.delivery.firstPass} value={firstPass === null ? t.delivery.unknown : passed === null ? t.delivery.noSample : format.percent(passed)}>
        {firstPass ? <span>{t.delivery.firstPassCounts(firstPass.passed, firstPass.n)}</span> : null}
      </Tile>
      <Tile title={t.delivery.meanRounds} value={rounds === null ? t.delivery.unknown : one(mean)}>
        {rounds ? <span>{t.delivery.sample(rounds.n)}</span> : null}
      </Tile>
      <Tile
        title={t.delivery.findings}
        value={
          findings === null
            ? t.delivery.unknown
            : findings.n === 0
              ? t.delivery.noSample
              : t.delivery.findingsValue(one(share(findings.P0, findings.n)), one(share(findings.P1, findings.n)))
        }
      >
        {findings ? <span>{t.delivery.sample(findings.n)}</span> : null}
        <span>{t.delivery.findingsHint}</span>
      </Tile>
      <Tile title={t.delivery.deferred} value={github.available ? format.number(github.deferred.length) : t.delivery.unavailable}>
        {github.available ? null : <span>{github.reason ?? "–"}</span>}
        <span>{t.delivery.deferredHint}</span>
      </Tile>
    </Tiles>
  );
}

interface Row {
  id: string;
  number: number;
  title: string;
  merged: string | null;
  leadTime: string;
  review: string;
  failedRuns: string;
  usage: string;
}

const getRowId = (row: Row) => row.id;
const rowLabel = (row: Row) => `#${row.number}`;
const searchText = (row: Row) => `${row.number} #${row.number} ${row.title}`;

function Merged({ dashboard, window }: { dashboard: Dashboard; window: Window }) {
  const t = useText();
  const format = useFormat();
  const duration = useDuration();
  const tokens = useTokens();
  const data = useMemo(
    () =>
      mergedIn(dashboard, window).map(
        (fact: Fact): Row => ({
          id: String(fact.number),
          number: fact.number,
          title: fact.title,
          merged: fact.times.merged,
          leadTime: fact.times.opened && fact.times.merged ? duration((Date.parse(fact.times.merged) - Date.parse(fact.times.opened)) / 1000) : t.delivery.unknown,
          review: fact.review.last ? t.delivery.rounds(fact.review.last.round, fact.review.last.verdict ?? "–") : t.delivery.noReview,
          failedRuns: fact.failed_runs === null ? t.delivery.unknown : format.number(fact.failed_runs),
          usage: tokens(fact),
        }),
      ),
    [dashboard, window, t, format, duration, tokens],
  );
  const columns = useMemo<DataColumn<Row>[]>(
    () => [
      {
        ...textColumn<Row>("number", t.delivery.columns.number, { variant: "mono", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => (
          <Link
            to="/execution"
            search={{ pr: row.original.number }}
            aria-label={t.delivery.openCard(row.original.number)}
            className="font-mono text-primary underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
          >
            {`#${row.original.number}`}
          </Link>
        ),
      } as DataColumn<Row>,
      {
        ...textColumn<Row>("title", t.delivery.columns.title, { variant: "strong", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => <span className="block min-w-64 font-medium whitespace-normal">{row.original.title}</span>,
      } as DataColumn<Row>,
      dateColumn<Row>("merged", t.delivery.columns.merged),
      textColumn<Row>("leadTime", t.delivery.columns.leadTime, { variant: "muted" }),
      textColumn<Row>("review", t.delivery.columns.review),
      textColumn<Row>("failedRuns", t.delivery.columns.failedRuns, { variant: "muted" }),
      textColumn<Row>("usage", t.delivery.columns.usage, { variant: "muted" }),
    ],
    [t],
  );
  return (
    <DataTable
      mode="client"
      label={t.delivery.mergedTitle}
      data={data}
      columns={columns}
      search={mergedSearch}
      searchPlaceholder={t.delivery.search}
      searchText={searchText}
      getRowId={getRowId}
      rowLabel={rowLabel}
      empty={<EmptyState icon={<GitMergeIcon />} title={t.delivery.emptyTitle} description={t.delivery.emptyDescription} />}
    />
  );
}
