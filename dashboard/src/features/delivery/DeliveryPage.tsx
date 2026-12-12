import { CircleAlertIcon, GitMergeIcon } from "lucide-react";
import { type ReactNode, useMemo } from "react";
import { type DataColumn, DataTable, dateColumn, textColumn } from "@/components/blocks/data-table";
import { useFormat } from "@/components/blocks/i18n";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { PageContainer, PageSection, PageSections } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { type Dashboard, type Fact, type Timed, type Window, WINDOW_IDS, type WindowId } from "@/domain/dashboard";
import { mergedIn, perWeek, share, windowOf } from "@/domain/delivery";
import { useText } from "@/lib/text";
import { type OwnerFields, ownerFields, useOwnerColumns, useOwnerFilters } from "@/lib/owner";
import { TrackerNotice } from "@/lib/owner-view";
import { LINK_LOOK, PageHeading, PanelSource, WithDashboard } from "@/lib/view";
import { deliverySearch, mergedSearch, WINDOW_PARAMS, windowId } from "./search";
import { type CostCell, costColumn, countColumn, useCost, useCostCell, useCountWords, useDuration, useTokens } from "./values";

// Delivery (FR-37, ADR-0097; spec 237): the DORA-like aggregates and the AI review metrics of a
// window – since the latest release, 1, 7, 30 or 90 days – every median and rate with its sample size
// (a rate per week only for a window longer than 7 days, CR-030),
// and the window's merged pull requests with a link to each execution card. The numbers come
// computed in `dashboard.json`; a missing one says why, never 0. The agents' cost is an estimate at
// list prices (spec 524, ADR-0106).

export function DeliveryPage() {
  const t = useText();
  const [search, setSearch] = useUrlState(deliverySearch);
  const selected = windowId(search.window);
  const choose = (next: WindowId) => setSearch({ window: WINDOW_PARAMS[next], page: 1 });
  return (
    <PageContainer>
      <PageHeading
        title={t.pages.delivery}
        description={t.delivery.description}
        actions={<WindowChoice selected={selected} onChoose={choose} />}
      />
      <WithDashboard shape="sections">
        {(dashboard) => {
          const found = windowOf(dashboard, selected);
          return found ? <Delivery dashboard={dashboard} period={found} /> : null;
        }}
      </WithDashboard>
    </PageContainer>
  );
}

/**
 * The window choice (spec 577): a row of toggle buttons from 640 px, the catalogue's select below, where five
 * buttons do not fit. CSS presents one of them; the hidden one is out of the accessibility tree.
 */
function WindowChoice({ selected, onChoose }: { selected: WindowId; onChoose: (next: WindowId) => void }) {
  const t = useText();
  const items = WINDOW_IDS.map((id) => ({ value: id, label: t.delivery.windows[id] }));
  return (
    <>
      <ToggleGroup
        aria-label={t.delivery.window}
        variant="outline"
        spacing={0}
        className="hidden sm:flex"
        value={[selected]}
        onValueChange={(value: unknown[]) => {
          const next = WINDOW_IDS.find((id) => value.includes(id));
          if (next) onChoose(next);
        }}
      >
        {WINDOW_IDS.map((id) => (
          <ToggleGroupItem key={id} value={id}>
            {t.delivery.windows[id]}
          </ToggleGroupItem>
        ))}
      </ToggleGroup>
      <Select
        items={items}
        value={selected}
        onValueChange={(value: unknown) => {
          const next = WINDOW_IDS.find((id) => id === value);
          if (next) onChoose(next);
        }}
      >
        <SelectTrigger aria-label={t.delivery.window} className="sm:hidden">
          <SelectValue />
        </SelectTrigger>
        {/* under the trigger, as wide as its longest window and at least as wide as the trigger */}
        <SelectContent className="w-auto min-w-(--anchor-width)" align="start" alignItemWithTrigger={false}>
          {items.map((item) => (
            <SelectItem key={item.value} value={item.value}>
              {item.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </>
  );
}

/** The reasons the sources alert already names: a tile does not repeat them. */
function sourceReasons(dashboard: Dashboard): Set<string> {
  const { sources } = dashboard.delivery;
  return new Set((["pull_requests", "issues", "runs"] as const).filter((name) => !sources[name].available).map((name) => sources[name].reason ?? "–"));
}

/** A tile's reason line, unless the sources alert above already gives that reason. */
function ReasonLine({ reason, shown }: { reason: string | null; shown: Set<string> }) {
  return reason && !shown.has(reason) ? <span>{reason}</span> : null;
}

function Delivery({ dashboard, period }: { dashboard: Dashboard; period: Window }) {
  const t = useText();
  const format = useFormat();
  const shown = sourceReasons(dashboard);
  return (
    <>
      <Sources dashboard={dashboard} />
      <TrackerNotice dashboard={dashboard} />
      {period.start ? (
        <p className="text-sm text-muted-foreground">{t.delivery.range(format.dateTime(period.start), format.dateTime(period.end))}</p>
      ) : (
        // A window without a start has no measures: the alert alone says why (ADR-0097).
        <Alert>
          <CircleAlertIcon />
          <AlertDescription>{t.delivery.noRelease}</AlertDescription>
        </Alert>
      )}
      {period.start ? <Measures dashboard={dashboard} period={period} shown={shown} /> : null}
    </>
  );
}

function Measures({ dashboard, period, shown }: { dashboard: Dashboard; period: Window; shown: Set<string> }) {
  const t = useText();
  const format = useFormat();
  return (
    <>
      <PageSections>
        <PageSection id="flow" title={t.delivery.flowTitle} description={t.delivery.flowDescription}>
          <PanelSource parts={["document"]} />
          <Flow period={period} shown={shown} />
        </PageSection>
        <PageSection id="review" title={t.delivery.reviewTitle} description={t.delivery.reviewDescription}>
          <PanelSource parts={["document"]} />
          <Review dashboard={dashboard} period={period} shown={shown} />
        </PageSection>
        <PageSection
          id="cost"
          title={t.delivery.costTitle}
          description={dashboard.delivery.prices.as_of ? t.cost.estimate(format.date(dashboard.delivery.prices.as_of)) : undefined}
        >
          <PanelSource parts={["document"]} />
          <CostTiles dashboard={dashboard} period={period} />
        </PageSection>
      </PageSections>
      {/* the table scrolls inside its section instead of widening the page */}
      <section aria-labelledby="merged-title" className="flex flex-col gap-3 contain-inline-size">
        <div className="flex flex-col gap-1">
          <h2 id="merged-title" className="font-medium">
            {t.delivery.mergedTitle}
          </h2>
          <p className="text-muted-foreground">{t.delivery.mergedDescription}</p>
          <PanelSource parts={["document"]} />
        </div>
        <Merged dashboard={dashboard} period={period} />
      </section>
    </>
  );
}

/** Which GitHub reads of the delivery are missing, and why (FR-60: unavailable is data). */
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
function MedianTile({ title, timed, hint, shown }: { title: string; timed: Timed; hint: string; shown: Set<string> }) {
  const t = useText();
  const duration = useDuration();
  const value = timed.reason ? t.delivery.unavailable : timed.median === null ? t.delivery.noSample : duration(timed.median);
  return (
    <Tile title={title} value={value}>
      {timed.reason ? <ReasonLine reason={timed.reason} shown={shown} /> : <span>{t.delivery.sample(timed.n ?? 0)}</span>}
      <span>{hint}</span>
    </Tile>
  );
}

function Flow({ period, shown }: { period: Window; shown: Set<string> }) {
  const t = useText();
  const format = useFormat();
  const duration = useDuration();
  const rate = (count: number | null) => {
    const value = perWeek(count, period.seconds);
    return value === null ? null : t.delivery.perWeek(format.number(value, { maximumFractionDigits: 1 }));
  };
  const failure = period.change_failure;
  const failureShare = share(failure.bugs, failure.features);
  return (
    <Tiles>
      <Tile title={t.delivery.merges} value={period.merges === null ? t.delivery.unknown : format.number(period.merges)}>
        {rate(period.merges) ? <span>{rate(period.merges)}</span> : null}
      </Tile>
      <Tile
        title={t.delivery.releases}
        value={period.id === "release" ? (period.release?.tag ?? t.delivery.unknown) : period.releases === null ? t.delivery.unknown : format.number(period.releases)}
      >
        {period.id === "release" && period.release && period.seconds !== null ? (
          <span>{t.delivery.latestRelease(duration(period.seconds))}</span>
        ) : rate(period.releases) ? (
          <span>{rate(period.releases)}</span>
        ) : null}
      </Tile>
      <MedianTile title={t.delivery.leadTime} timed={period.lead_time} hint={t.delivery.leadTimeHint} shown={shown} />
      <Tile
        title={t.delivery.changeFailure}
        value={failure.reason ? t.delivery.unavailable : failureShare === null ? t.delivery.noSample : format.percent(failureShare)}
      >
        <ReasonLine reason={failure.reason} shown={shown} />
        {failure.bugs !== null && failure.features !== null ? <span>{t.delivery.changeFailureCounts(failure.bugs, failure.features)}</span> : null}
        <span>{t.delivery.approximation}</span>
      </Tile>
      <MedianTile title={t.delivery.restore} timed={period.restore} hint={t.delivery.restoreHint} shown={shown} />
    </Tiles>
  );
}

function Review({ dashboard, period, shown }: { dashboard: Dashboard; period: Window; shown: Set<string> }) {
  const t = useText();
  const format = useFormat();
  const { first_pass: firstPass, rounds, findings } = period.review;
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
        {github.available ? null : <ReasonLine reason={github.reason ?? "–"} shown={shown} />}
        <span>{t.delivery.deferredHint}</span>
      </Tile>
    </Tiles>
  );
}

/** The window's agent cost: total and median per merged pull request, each with n and how many have none (spec 524 FR-014). */
function CostTiles({ dashboard, period }: { dashboard: Dashboard; period: Window }) {
  const t = useText();
  const cost = useCost();
  const { prices } = dashboard.delivery;
  const found = period.cost;
  // without a price table no cost is known: the source is unavailable, not the sample empty (ADR-0097)
  const value = (range: Window["cost"]["total"]): ReactNode => {
    if (!prices.available) return t.delivery.unavailable;
    if (found.n === 0 || found.n === null) return t.delivery.noSample;
    const text = cost(range);
    if (text === null) return t.delivery.unknown;
    // a range is a step smaller than a single amount, and wraps after its dash when it is wide
    return range && range.low !== range.high ? <span className="text-xl">{text}</span> : text;
  };
  const sample = found.n !== null && found.without !== null ? <span>{t.delivery.costSample(found.n, found.without)}</span> : null;
  const missing = prices.available ? null : <span>{t.delivery.noPrices(prices.reason ?? "–")}</span>;
  return (
    <Tiles>
      <Tile title={t.delivery.costTotal} value={value(found.total)}>
        {sample}
        {missing}
        <span>{t.delivery.costTotalHint}</span>
      </Tile>
      <Tile title={t.delivery.costMedian} value={value(found.median)}>
        {sample}
        {missing}
      </Tile>
    </Tiles>
  );
}

interface Row extends OwnerFields {
  id: string;
  number: number;
  title: string;
  merged: string | null;
  leadTime: string;
  review: string;
  failedRuns: number | null;
  usage: string;
  cost: CostCell;
}

const getRowId = (row: Row) => row.id;
const rowLabel = (row: Row) => `#${row.number}`;
const searchText = (row: Row) => `${row.number} #${row.number} ${row.title} ${row.item} ${row.epic}`;

function Merged({ dashboard, period }: { dashboard: Dashboard; period: Window }) {
  const t = useText();
  const duration = useDuration();
  const tokens = useTokens();
  const costCell = useCostCell();
  const data = useMemo(
    () =>
      mergedIn(dashboard, period).map(
        (fact: Fact): Row => ({
          ...ownerFields(dashboard, fact.issue),
          id: String(fact.number),
          number: fact.number,
          title: fact.title,
          merged: fact.times.merged,
          leadTime: fact.times.opened && fact.times.merged ? duration((Date.parse(fact.times.merged) - Date.parse(fact.times.opened)) / 1000) : t.delivery.unknown,
          review: fact.review.last ? t.delivery.rounds(fact.review.last.round, fact.review.last.verdict ?? "–") : t.delivery.noReview,
          failedRuns: fact.failed_runs,
          usage: tokens(fact),
          // the reason of an unknown cost is on the card the row links to: here it would widen the table (review round 3)
          cost: fact.usage.source === null ? { sort: undefined, text: t.delivery.noData } : costCell(fact.usage.cost),
        }),
      ),
    [dashboard, period, t, duration, tokens, costCell],
  );
  const words = useCountWords();
  const [url] = useUrlState(deliverySearch);
  const filters = useOwnerFilters(dashboard, data, url);
  const ownerColumns = useOwnerColumns<Row>(dashboard);
  const columns = useMemo<DataColumn<Row>[]>(
    () => [
      {
        ...textColumn<Row>("number", t.delivery.columns.number, { variant: "mono", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => (
          <Link to="/delivery/execution" search={{ pr: row.original.number }} aria-label={t.delivery.openCard(row.original.number)} className={`${LINK_LOOK} font-mono`}>
            {`#${row.original.number}`}
          </Link>
        ),
      } as DataColumn<Row>,
      {
        ...textColumn<Row>("title", t.delivery.columns.title, { variant: "strong", hideable: false }),
        cell: ({ row }: { row: { original: Row } }) => <span className="block min-w-32 font-medium whitespace-normal">{row.original.title}</span>,
      } as DataColumn<Row>,
      ...ownerColumns,
      dateColumn<Row>("merged", t.delivery.columns.merged),
      textColumn<Row>("leadTime", t.delivery.columns.leadTime, { variant: "muted" }),
      textColumn<Row>("review", t.delivery.columns.review),
      countColumn<Row>("failedRuns", t.delivery.columns.failedRuns, words),
      textColumn<Row>("usage", t.delivery.columns.usage, { variant: "muted" }),
      costColumn<Row>("cost", t.delivery.columns.cost),
    ],
    [t, words, ownerColumns],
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
      filters={filters}
      empty={<EmptyState icon={<GitMergeIcon />} title={t.delivery.emptyTitle} description={t.delivery.emptyDescription} />}
    />
  );
}
