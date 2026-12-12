import { GitPullRequestIcon } from "lucide-react";
import { type ReactNode, useSyncExternalStore } from "react";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Spinner } from "@/components/ui/spinner";
import { StatusBadge, TypeIcon } from "@/components/blocks/data-table";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import {
  BOARD_HORIZONS,
  type BoardSearch,
  boardOf,
  CARD_TYPES,
  type Card as BoardCard,
  type Column,
  COLUMNS,
  epicOptions,
  NO_EPIC,
  periodsOf,
  SINCE_LATEST,
} from "@/domain/board";
import { type Checks, type Dashboard, githubUrl, type Tone } from "@/domain/dashboard";
import { openPullRequestsOf } from "@/domain/owner";
import { type Text, useText } from "@/lib/text";
import { ExecutionLink, ExternalLink, Inline, LINK_LOOK, PageHeading, PanelSource, Status, WithDashboard } from "@/lib/view";
import { planSearch } from "./search";

// Plan (ADR-0062, spec 687): every open item by its live state – to do, defined, in progress, in review, and the
// work done in a chosen period – whatever its roadmap horizon, which is only a filter beside the epic and the type
// (all in the URL, UX-FILTER-01). Each card names its epic and what it waits for; the deferred-findings Tasks are
// counted, not shown. A card's status line says why it is in its column (spec 622, ADR-0117; the colour budget of
// ADR-0113), and a card links to Work filtered by its item when the item owns open pull requests (spec 620).

type SetSearch = (patch: Partial<BoardSearch>) => void;

export function PlanPage() {
  const t = useText();
  const [search, setSearch] = useUrlState(planSearch);
  return (
    <PageContainer>
      <PageHeading title={t.pages.plan} description={t.plan.description} />
      <WithDashboard shape="board">
        {(dashboard) => (
          <div className="flex flex-col gap-3">
            <PanelSource parts={["document", "pull-requests", "issues"]} />
            <Board dashboard={dashboard} search={search} setSearch={setSearch} />
          </div>
        )}
      </WithDashboard>
    </PageContainer>
  );
}

/** The tone of a column's mark (spec 622 research.md R8): what is happening is info, what is settled success. */
const COLUMN_TONE: Record<Column, Tone> = { todo: "neutral", defined: "info", "in-progress": "info", "in-review": "info", done: "success" };

const REDUCED_MOTION = "(prefers-reduced-motion: reduce)";

function subscribeMotion(change: () => void): () => void {
  const query = typeof window.matchMedia === "function" ? window.matchMedia(REDUCED_MOTION) : null;
  query?.addEventListener("change", change);
  return () => query?.removeEventListener("change", change);
}

/**
 * Whether the user asks for reduced motion (ADR-0036), read from the same media query the catalogue's motion
 * follows. Product code may not import `motion/react` or the catalogue's motion helpers (the lint keeps motion
 * inside the catalogue), and the catalogue exports no such hook, so the board reads the query itself.
 */
function usePrefersReducedMotion(): boolean {
  return useSyncExternalStore(subscribeMotion, () => typeof window.matchMedia === "function" && window.matchMedia(REDUCED_MOTION).matches, () => false);
}

function Board({ dashboard, search, setSearch }: { dashboard: Dashboard; search: BoardSearch; setSearch: SetSearch }) {
  const t = useText();
  const epics = epicOptions(dashboard);
  const epic = search.epic === NO_EPIC || epics.some((row) => row.id === search.epic) ? search.epic : "";
  const { columns, hidden, period } = boardOf(dashboard, { ...search, epic });
  return (
    <>
      <Filters dashboard={dashboard} search={{ ...search, epic }} setSearch={setSearch} hidden={hidden} />
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
        {COLUMNS.map((column) => {
          const cards = columns[column];
          return (
            <section key={column} aria-labelledby={`column-${column}`} className="flex flex-col gap-3">
              <div className="flex flex-col gap-2 border-b pb-2">
                <h2 id={`column-${column}`} className="flex items-center gap-2 font-medium">
                  <StatusBadge label={t.plan.columns[column]} tone={COLUMN_TONE[column]} />
                  <Badge variant="secondary" className="ml-auto tabular-nums" aria-label={t.plan.count(cards.length)}>
                    {cards.length}
                  </Badge>
                </h2>
                {column === "done" ? <PeriodSelect dashboard={dashboard} period={period} setSearch={setSearch} /> : null}
              </div>
              {cards.length === 0 ? (
                <p className="text-sm text-muted-foreground">{column === "defined" ? t.plan.noDefined : t.plan.empty}</p>
              ) : (
                <ul className="flex flex-col gap-3">
                  {cards.map((card) => (
                    <li key={card.id}>
                      <ItemCard dashboard={dashboard} card={card} />
                    </li>
                  ))}
                </ul>
              )}
            </section>
          );
        })}
      </div>
    </>
  );
}

/** The epic, horizon and type filters (spec 687 FR-005) and the count of hidden deferred-findings Tasks (FR-003). */
function Filters({ dashboard, search, setSearch, hidden }: { dashboard: Dashboard; search: BoardSearch; setSearch: SetSearch; hidden: number }) {
  const t = useText();
  const items = [
    { value: "", label: t.plan.allEpics },
    ...epicOptions(dashboard).map((row) => ({ value: row.id, label: `${row.id} ${row.title}` })),
    { value: NO_EPIC, label: t.plan.noEpic },
  ];
  return (
    <div className="flex flex-wrap items-end gap-x-6 gap-y-3">
      <Choice label={t.plan.epic}>
        <Select items={items} value={search.epic} onValueChange={(value: unknown) => setSearch({ epic: typeof value === "string" ? value : "" })}>
          <SelectTrigger aria-label={t.plan.epic} className="w-64 max-w-full">
            <SelectValue />
          </SelectTrigger>
          <SelectContent className="w-auto min-w-(--anchor-width) max-w-lg" align="start" alignItemWithTrigger={false}>
            {items.map((item) => (
              <SelectItem key={item.value || "all"} value={item.value}>
                <span className="truncate">{item.label}</span>
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </Choice>
      <Choice label={t.plan.horizon}>
        <ToggleGroup
          aria-label={t.plan.horizon}
          variant="outline"
          size="sm"
          spacing={0}
          multiple
          value={search.horizon}
          onValueChange={(value: unknown[]) => setSearch({ horizon: BOARD_HORIZONS.filter((name) => value.includes(name)) })}
        >
          {BOARD_HORIZONS.map((name) => (
            <ToggleGroupItem key={name} value={name}>
              {t.plan.horizons[name]}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </Choice>
      <Choice label={t.plan.type}>
        <ToggleGroup
          aria-label={t.plan.type}
          variant="outline"
          size="sm"
          spacing={0}
          multiple
          value={search.type}
          onValueChange={(value: unknown[]) => setSearch({ type: CARD_TYPES.filter((name) => value.includes(name)) })}
        >
          {CARD_TYPES.map((name) => (
            <ToggleGroupItem key={name} value={name}>
              {t.plan.types[name]}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
      </Choice>
      {hidden > 0 ? (
        <p className="text-sm text-muted-foreground">
          {t.plan.hiddenFindings(hidden)}{" "}
          <Link to="/findings" className={LINK_LOOK}>
            {t.plan.findingsLink}
          </Link>
        </p>
      ) : null}
    </div>
  );
}

function Choice({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-1.5">
      <span aria-hidden="true" className="text-sm font-medium">
        {label}
      </span>
      {children}
    </div>
  );
}

function periodLabel(t: Text, dashboard: Dashboard, period: string): string {
  if (period === "7" || period === "30") return t.plan.lastDays(Number(period));
  const tags = dashboard.release.tags ?? [];
  return t.plan.since(period === SINCE_LATEST ? (tags.at(-1)?.tag ?? "") : period);
}

/** The Done column's period (spec 687 FR-006), in the URL. */
function PeriodSelect({ dashboard, period, setSearch }: { dashboard: Dashboard; period: string; setSearch: SetSearch }) {
  const t = useText();
  const items = periodsOf(dashboard).map((value) => ({ value, label: periodLabel(t, dashboard, value) }));
  return (
    <Select items={items} value={period} onValueChange={(value: unknown) => setSearch({ done: typeof value === "string" ? value : "" })}>
      <SelectTrigger aria-label={t.plan.period} size="sm" className="w-full">
        <SelectValue />
      </SelectTrigger>
      <SelectContent className="w-auto min-w-(--anchor-width)" align="start" alignItemWithTrigger={false}>
        {items.map((item) => (
          <SelectItem key={item.value} value={item.value}>
            {item.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}

/** The worst CI state of an issue's open pull requests: failing, then running, then passing. */
function worstChecks(dashboard: Dashboard, numbers: number[]): Checks {
  const found = dashboard.github.pull_requests.filter((pr) => numbers.includes(pr.number)).map((pr) => pr.checks);
  return (["failure", "pending", "success"] as const).find((state) => found.includes(state)) ?? "none";
}

const CHECKS_TONE: Record<Checks, Tone> = { failure: "destructive", pending: "info", success: "success", none: "neutral" };

/**
 * A card's status line (spec 622 FR-006): a status badge with the reason for its column – in review with the CI
 * state of its pull requests, or in progress by a running session, a claim or a branch – then the details (the
 * branch, the claimants). A stale claim adds a warning badge; the badges tint only the colour budget's exceptions
 * (failing checks, a stale claim; ADR-0113). While checks or a session run, the catalogue's Spinner leads the line,
 * unless the user asks for reduced motion. A card in Done has none.
 */
function StatusLine({ dashboard, card }: { dashboard: Dashboard; card: BoardCard }) {
  const t = useText();
  const still = usePrefersReducedMotion();
  const issue = card.issue;
  if (!issue || card.column === "done") return null;
  const { claim, branch, pull_requests, session, stale_claim } = issue.signals;
  const logins = claim.map((login) => `@${login}`).join(", ");
  let reason: { label: string; tone: Tone } | null = null;
  let detail: ReactNode = logins || null;
  let busy = false;
  if (card.column === "in-review" && pull_requests.length > 0) {
    const checks = worstChecks(dashboard, pull_requests);
    reason = { label: t.plan.checks[checks], tone: CHECKS_TONE[checks] };
    busy = checks === "pending";
  } else if (session) {
    reason = { label: t.plan.session, tone: "info" };
    busy = true;
  } else if (logins) {
    reason = { label: t.plan.claimed, tone: "info" };
  } else if (branch) {
    reason = { label: t.plan.branch, tone: "info" };
    detail = <span className="font-mono">{branch}</span>;
  }
  const stale = stale_claim && claim.length > 0;
  if (!reason && !stale) return null;
  return (
    <p data-status-line className="flex flex-wrap items-center gap-2 text-sm">
      {busy && !still ? <Spinner aria-hidden role="presentation" aria-label={undefined} className="size-3 shrink-0 text-muted-foreground" /> : null}
      {reason ? <StatusBadge label={reason.label} tone={reason.tone} /> : null}
      {stale ? <StatusBadge label={t.plan.staleClaim} tone="warning" /> : null}
      {detail ? <span className="min-w-0 break-words">{detail}</span> : null}
    </p>
  );
}

const TYPE_ICON = { "User Story": "story", Task: "task", Bug: "bug" } as const;

/**
 * A card (spec 687): its type, ID, epic and title, its state when the column holds several, its status line, what it
 * waits for (a dashed border while it waits, a mark and not a tint, ADR-0113), its requirements and its links.
 */
function ItemCard({ dashboard, card }: { dashboard: Dashboard; card: BoardCard }) {
  const t = useText();
  const item = card.item;
  const open = item ? openPullRequestsOf(dashboard, item.id).length : 0;
  const number = item?.issue ?? card.issue?.number ?? null;
  const pulls = item ? item.pull_requests : (card.issue?.signals.pull_requests ?? []);
  const columnState = { todo: "planned", defined: "ready", "in-progress": "in-progress", "in-review": "in-review", done: "done" }[card.column];
  return (
    <Card size="sm" data-waits={card.waits.length > 0 ? "" : undefined} className={card.waits.length > 0 ? "border border-dashed border-foreground/30 ring-0" : undefined}>
      <CardHeader>
        <CardTitle className="flex flex-col gap-1">
          <span className="flex flex-wrap items-center gap-2">
            <TypeIcon type={TYPE_ICON[card.type]} label={t.plan.types[card.type]} />
            <span className="font-mono text-sm text-muted-foreground">{card.id}</span>
            <Badge variant="outline" className="font-mono">
              {card.epic ?? t.plan.noEpic}
            </Badge>
            {card.state !== columnState ? <Status value={card.state} /> : null}
          </span>
          <span className="font-medium">
            <Inline text={card.title} />
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2 text-sm">
        <StatusLine dashboard={dashboard} card={card} />
        {card.waits.length > 0 ? (
          <span className="flex flex-wrap items-center gap-2 text-muted-foreground">
            {t.plan.waitsFor}
            {card.waits.map((wait) => (
              <span key={wait.id} className="flex items-center gap-1">
                <span className="font-mono text-foreground">{wait.id}</span>
                <Status value={wait.state} />
              </span>
            ))}
          </span>
        ) : null}
        {item && item.fr.length > 0 ? (
          <span className="flex flex-wrap gap-1">
            {item.fr.map((fr) => (
              <Badge key={fr} variant="outline" className="font-mono">
                {fr}
              </Badge>
            ))}
          </span>
        ) : null}
        {number !== null || pulls.length > 0 ? (
          <span className="flex flex-wrap gap-3">
            {number !== null ? <ExternalLink href={githubUrl(dashboard, "issues", number)}>{t.plan.issue(number)}</ExternalLink> : null}
            {pulls.map((pull) => (
              <ExternalLink key={pull} href={githubUrl(dashboard, "pull", pull)}>
                {t.plan.pullRequest(pull)}
              </ExternalLink>
            ))}
          </span>
        ) : null}
        {item && open > 0 ? (
          <Link to="/work" search={{ item: [item.id] }} className={LINK_LOOK}>
            <GitPullRequestIcon aria-hidden className="size-3 shrink-0" />
            {t.plan.openPullRequests(open)}
          </Link>
        ) : null}
        {item && item.pull_requests.length > 0 ? (
          <ExecutionLink item={item.id} label={t.delivery.openItemCard(item.id)}>
            {t.delivery.card}
          </ExecutionLink>
        ) : null}
      </CardContent>
    </Card>
  );
}
