import { GitPullRequestIcon } from "lucide-react";
import { type ReactNode, useSyncExternalStore } from "react";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { StatusBadge, TypeIcon } from "@/components/blocks/data-table";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import {
  BOARD,
  type BoardColumn,
  boardItems,
  type Checks,
  currentEpics,
  type Dashboard,
  githubUrl,
  type Horizon,
  HORIZONS,
  type Issue,
  issueCards,
  type Item,
  type Tone,
} from "@/domain/dashboard";
import { issuesByNumber, openPullRequestsOf } from "@/domain/owner";
import { useText } from "@/lib/text";
import { ExecutionLink, ExternalLink, Inline, LINK_LOOK, PageHeading, PanelSource, Status, WithDashboard } from "@/lib/view";
import { planSearch } from "./search";

// Plan (ADR-0062): the roadmap as a board – planned, ready, in progress, in review, done – with links
// to issues and pull requests. Now by default; the horizon lives in the URL (UX-FILTER-01). A card
// links to Work filtered by its item when the item owns open pull requests (spec 620). Each item sits
// in its live state by the tracker's rule, with one status line saying why, and open Bugs and Tasks
// without a row get cards of their own (spec 622, ADR-0117; the colour budget of ADR-0113).

export function PlanPage() {
  const t = useText();
  const [{ horizon }, setSearch] = useUrlState(planSearch);
  return (
    <PageContainer>
      <PageHeading
        title={t.pages.plan}
        description={t.plan.description}
        actions={
          <ToggleGroup
            aria-label={t.plan.horizon}
            variant="outline"
            spacing={0}
            value={[horizon]}
            onValueChange={(value: unknown[]) => {
              const next = HORIZONS.find((name) => value.includes(name));
              if (next) setSearch({ horizon: next });
            }}
          >
            {HORIZONS.map((name) => (
              <ToggleGroupItem key={name} value={name}>
                {t.plan.horizons[name]}
              </ToggleGroupItem>
            ))}
          </ToggleGroup>
        }
      />
      <WithDashboard shape="board">
        {(dashboard) => (
          <div className="flex flex-col gap-3">
            <PanelSource parts={["document", "pull-requests", "issues"]} />
            <Board dashboard={dashboard} horizon={horizon} />
          </div>
        )}
      </WithDashboard>
    </PageContainer>
  );
}

/** The tone of a column's mark (spec 622 research.md R8): what is happening is info, what is settled success. */
const COLUMN_TONE: Record<BoardColumn, Tone> = { planned: "neutral", ready: "info", "in-progress": "info", "in-review": "info", done: "success" };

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

function Board({ dashboard, horizon }: { dashboard: Dashboard; horizon: Horizon }) {
  const t = useText();
  const rows = boardItems(dashboard.items, [horizon]);
  const issues = issueCards(dashboard, [horizon]);
  const epics = horizon === "Now" ? currentEpics(dashboard.items) : [];
  const empty = BOARD.every((column) => rows[column].length + issues[column].length === 0);
  return (
    <>
      {epics.length > 0 ? (
        <p className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <span className="text-muted-foreground">{epics.length > 1 ? t.plan.currentEpics : t.plan.currentEpic}:</span>
          {epics.map((epic) => (
            <span key={epic.id} className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-sm">{epic.id}</span>
              <span className="font-medium">
                <Inline text={epic.title} />
              </span>
              <Status value={epic.state} />
            </span>
          ))}
        </p>
      ) : null}
      {empty ? (
        <p className="text-muted-foreground">{t.plan.noItems}</p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          {BOARD.map((column) => {
            const count = rows[column].length + issues[column].length;
            return (
              <section key={column} aria-labelledby={`column-${column}`} className="flex flex-col gap-3">
                <h2 id={`column-${column}`} className="flex items-center gap-2 border-b pb-2 font-medium">
                  <StatusBadge label={t.plan.columns[column]} tone={COLUMN_TONE[column]} />
                  <Badge variant="secondary" className="ml-auto tabular-nums" aria-label={t.plan.count(count)}>
                    {count}
                  </Badge>
                </h2>
                {count === 0 ? (
                  <p className="text-sm text-muted-foreground">{t.plan.empty}</p>
                ) : (
                  <ul className="flex flex-col gap-3">
                    {rows[column].map((item) => (
                      <li key={item.id}>
                        <ItemCard dashboard={dashboard} item={item} column={column} />
                      </li>
                    ))}
                    {issues[column].map((issue) => (
                      <li key={`#${issue.number}`}>
                        <IssueCard dashboard={dashboard} issue={issue} column={column} />
                      </li>
                    ))}
                  </ul>
                )}
              </section>
            );
          })}
        </div>
      )}
    </>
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
 * (failing checks, a stale claim; ADR-0113). While checks or a
 * session run, the catalogue's Spinner leads the line, unless the user asks for reduced motion. A card in Done
 * has none.
 */
function StatusLine({ dashboard, issue, column }: { dashboard: Dashboard; issue: Issue | undefined; column: BoardColumn }) {
  const t = useText();
  const still = usePrefersReducedMotion();
  if (!issue || column === "done") return null;
  const { claim, branch, pull_requests, session, stale_claim } = issue.signals;
  const logins = claim.map((login) => `@${login}`).join(", ");
  let reason: { label: string; tone: Tone } | null = null;
  let detail: ReactNode = logins || null;
  let busy = false;
  if (column === "in-review" && pull_requests.length > 0) {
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

function ItemCard({ dashboard, item, column }: { dashboard: Dashboard; item: Item; column: BoardColumn }) {
  const t = useText();
  const open = openPullRequestsOf(dashboard, item.id).length;
  const issue = item.issue ? issuesByNumber(dashboard).get(item.issue) : undefined;
  return (
    <Card size="sm">
      <CardHeader>
        <CardTitle className="flex flex-col gap-1">
          <span className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-sm text-muted-foreground">{item.id}</span>
            {item.state !== column ? <Status value={item.state} /> : null}
          </span>
          <span className="font-medium">
            <Inline text={item.title} />
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2 text-sm">
        <StatusLine dashboard={dashboard} issue={issue} column={column} />
        {item.fr.length > 0 ? (
          <span className="flex flex-wrap gap-1">
            {item.fr.map((fr) => (
              <Badge key={fr} variant="outline" className="font-mono">
                {fr}
              </Badge>
            ))}
          </span>
        ) : null}
        {item.after.length > 0 ? (
          <span className="text-muted-foreground">
            {t.plan.after}: <span className="font-mono">{item.after.join(", ")}</span>
          </span>
        ) : null}
        {item.issue || item.pull_requests.length > 0 ? (
          <span className="flex flex-wrap gap-3">
            {item.issue ? <ExternalLink href={githubUrl(dashboard, "issues", item.issue)}>{t.plan.issue(item.issue)}</ExternalLink> : null}
            {item.pull_requests.map((number) => (
              <ExternalLink key={number} href={githubUrl(dashboard, "pull", number)}>
                {t.plan.pullRequest(number)}
              </ExternalLink>
            ))}
          </span>
        ) : null}
        {open > 0 ? (
          <Link to="/work" search={{ item: [item.id] }} className={LINK_LOOK}>
            <GitPullRequestIcon aria-hidden className="size-3 shrink-0" />
            {t.plan.openPullRequests(open)}
          </Link>
        ) : null}
        {item.pull_requests.length > 0 ? (
          <ExecutionLink item={item.id} label={t.delivery.openItemCard(item.id)}>
            {t.delivery.card}
          </ExecutionLink>
        ) : null}
      </CardContent>
    </Card>
  );
}

/** An open Bug or Task without a roadmap row (spec 622 FR-007): `#N`, its type and title, its status line. */
function IssueCard({ dashboard, issue, column }: { dashboard: Dashboard; issue: Issue; column: BoardColumn }) {
  const t = useText();
  const label = `#${issue.number}`;
  return (
    <Card size="sm">
      <CardHeader>
        <CardTitle className="flex flex-col gap-1">
          <span className="flex flex-wrap items-center gap-2">
            <TypeIcon type={issue.type === "Bug" ? "bug" : "task"} label={issue.type ?? ""} />
            <span className="font-mono text-sm text-muted-foreground">{label}</span>
          </span>
          <span className="font-medium">
            <Inline text={issue.title} />
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2 text-sm">
        <StatusLine dashboard={dashboard} issue={issue} column={column} />
        <span className="flex flex-wrap gap-3">
          <ExternalLink href={githubUrl(dashboard, "issues", issue.number)}>{t.plan.issue(issue.number)}</ExternalLink>
          {issue.signals.pull_requests.map((number) => (
            <ExternalLink key={number} href={githubUrl(dashboard, "pull", number)}>
              {t.plan.pullRequest(number)}
            </ExternalLink>
          ))}
        </span>
      </CardContent>
    </Card>
  );
}
