import { GitPullRequestIcon } from "lucide-react";
import { Link, useUrlState } from "@/components/blocks/navigation";
import { PageContainer } from "@/components/blocks/page";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { BOARD, boardItems, currentEpic, type Dashboard, githubUrl, type Horizon, HORIZONS, type Item } from "@/domain/dashboard";
import { openPullRequestsOf } from "@/domain/owner";
import { useText } from "@/lib/text";
import { ExecutionLink, ExternalLink, Inline, LINK_LOOK, PageHeading, PanelSource, Status, WithDashboard } from "@/lib/view";
import { planSearch } from "./search";

// Plan (ADR-0062): the roadmap as a board – planned, ready, in progress, done – with links to
// issues and pull requests. Now by default; the horizon lives in the URL (UX-FILTER-01). A card
// links to Work filtered by its item when the item owns open pull requests (spec 620).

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
            <PanelSource parts={["document"]} />
            <Board dashboard={dashboard} horizon={horizon} />
          </div>
        )}
      </WithDashboard>
    </PageContainer>
  );
}

function Board({ dashboard, horizon }: { dashboard: Dashboard; horizon: Horizon }) {
  const t = useText();
  const columns = boardItems(dashboard.items, [horizon]);
  const epic = horizon === "Now" ? currentEpic(dashboard.items) : undefined;
  const empty = BOARD.every((column) => columns[column].length === 0);
  return (
    <>
      {epic ? (
        <p className="flex flex-wrap items-center gap-2">
          <span className="text-muted-foreground">{t.plan.currentEpic}:</span>
          <span className="font-mono text-sm">{epic.id}</span>
          <span className="font-medium">
            <Inline text={epic.title} />
          </span>
          <Status value={epic.state} />
        </p>
      ) : null}
      {empty ? (
        <p className="text-muted-foreground">{t.plan.noItems}</p>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-4">
          {BOARD.map((column) => (
            <section key={column} aria-labelledby={`column-${column}`} className="flex flex-col gap-3">
              <h2 id={`column-${column}`} className="flex items-center justify-between border-b pb-2 font-medium">
                {t.plan.columns[column]}
                <span className="text-sm text-muted-foreground tabular-nums">{columns[column].length}</span>
              </h2>
              {columns[column].length === 0 ? (
                <p className="text-sm text-muted-foreground">{t.plan.empty}</p>
              ) : (
                <ul className="flex flex-col gap-3">
                  {columns[column].map((item) => (
                    <li key={item.id}>
                      <ItemCard dashboard={dashboard} item={item} column={column} />
                    </li>
                  ))}
                </ul>
              )}
            </section>
          ))}
        </div>
      )}
    </>
  );
}

function ItemCard({ dashboard, item, column }: { dashboard: Dashboard; item: Item; column: string }) {
  const t = useText();
  const open = openPullRequestsOf(dashboard, item.id).length;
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
