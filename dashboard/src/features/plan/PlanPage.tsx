import { GitPullRequestIcon } from "lucide-react";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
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
import { cn } from "cn";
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

/** The tone of a column's dot (spec 622 research.md R8): what is happening is info, what is settled success. */
const COLUMN_TONE: Record<BoardColumn, Tone> = { planned: "neutral", ready: "info", "in-progress": "info", "in-review": "info", done: "success" };

const DOT: Record<Tone, string> = {
  neutral: "bg-muted-foreground",
  info: "bg-info",
  success: "bg-success",
  warning: "bg-warning",
  destructive: "bg-destructive",
};

/**
 * A state dot; `busy` (checks running, a session running) shows the catalogue's Spinner instead, the one
 * moving mark the UX standard allows (no pulse classes in product code). The line's text says the same.
 */
function Dot({ tone, busy = false }: { tone: Tone; busy?: boolean }) {
  if (busy) return <Spinner aria-hidden role="presentation" aria-label={undefined} className="size-3 shrink-0 text-muted-foreground" />;
  return <span aria-hidden className={cn("size-2 shrink-0 rounded-full", DOT[tone])} />;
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
        <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-5">
          {BOARD.map((column) => {
            const count = rows[column].length + issues[column].length;
            return (
              <section key={column} aria-labelledby={`column-${column}`} className="flex flex-col gap-3">
                <h2 id={`column-${column}`} className="flex items-center gap-2 border-b pb-2 font-medium">
                  <Dot tone={COLUMN_TONE[column]} />
                  {t.plan.columns[column]}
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
function checksOf(dashboard: Dashboard, numbers: number[]): Checks {
  const found = dashboard.github.pull_requests.filter((pr) => numbers.includes(pr.number)).map((pr) => pr.checks);
  return (["failure", "pending", "success"] as const).find((state) => found.includes(state)) ?? "none";
}

/**
 * A card's status line (spec 622 FR-006): the reason for its column first – in review with its checks, or in
 * progress by a running session, a claim or a branch – then the claimants when the reason is not the claim. A
 * stale claim says so in the warning tone. A card in Done has none.
 */
function StatusLine({ dashboard, issue, column }: { dashboard: Dashboard; issue: Issue | undefined; column: BoardColumn }) {
  const t = useText();
  if (!issue || column === "done") return null;
  const { claim, branch, pull_requests, session, stale_claim } = issue.signals;
  const logins = claim.map((login) => `@${login}`).join(", ");
  const parts: string[] = [];
  let tone: Tone = "info";
  let pulse = false;
  if (column === "in-review" && pull_requests.length > 0) {
    const checks = checksOf(dashboard, pull_requests);
    parts.push(t.plan.inReview(t.plan.reviewChecks[checks]));
    tone = checks === "failure" ? "destructive" : "info";
    pulse = checks === "pending";
    if (logins) parts.push(logins);
  } else if (session) {
    parts.push(t.plan.session);
    pulse = true;
    if (logins) parts.push(logins);
  } else if (logins) {
    parts.push(t.plan.claimedBy(logins));
  } else if (branch) {
    parts.push(t.plan.branch(branch));
  }
  if (stale_claim && logins) {
    parts.push(t.plan.staleClaim);
    tone = "warning";
  }
  if (parts.length === 0) return null;
  return (
    <p data-status-line className="flex items-center gap-2 text-sm">
      <Dot tone={tone} busy={pulse} />
      <span className="min-w-0 break-words">{parts.join(" · ")}</span>
    </p>
  );
}

/** A stale claim tints its card (the one tinted card, ADR-0113). */
function tint(issue: Issue | undefined): string | undefined {
  return issue?.signals.stale_claim && issue.signals.claim.length > 0 ? "border-warning bg-warning/10" : undefined;
}

function ItemCard({ dashboard, item, column }: { dashboard: Dashboard; item: Item; column: BoardColumn }) {
  const t = useText();
  const open = openPullRequestsOf(dashboard, item.id).length;
  const issue = item.issue ? issuesByNumber(dashboard).get(item.issue) : undefined;
  return (
    <Card size="sm" className={tint(issue)}>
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
    <Card size="sm" className={tint(issue)} aria-label={t.plan.issueCard(issue.number, issue.type ?? "")}>
      <CardHeader>
        <CardTitle className="flex flex-col gap-1">
          <span className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-sm text-muted-foreground">{label}</span>
            {issue.type ? <Badge variant="outline">{issue.type}</Badge> : null}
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
