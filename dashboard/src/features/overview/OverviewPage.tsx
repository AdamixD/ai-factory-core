import { GitBranchIcon } from "lucide-react";
import { useDashboard } from "@/api/dashboard";
import { ButtonLink, Link } from "@/components/blocks/navigation";
import { PageContainer, PageHeader, PageSection, PageSections } from "@/components/blocks/page";
import { useFormat } from "@/components/blocks/i18n";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { currentEpic, type Dashboard, githubUrl, stageProgress } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { Code, ExternalLink, GitHubNotice, Inline, PanelSource, Status, WithDashboard } from "@/lib/view";

// Overview (ADR-0062, the landing view): where we are, what blocks us, what comes next, and the
// latest release with the changes since it. Locally, the current branch's step on top.

const SINCE_SHOWN = 10;

export function OverviewPage() {
  const t = useText();
  const { data } = useDashboard();
  return (
    <PageContainer>
      <PageHeader title={t.pages.overview} description={data?.repository.name ? t.overview.description(data.repository.name) : t.overview.descriptionUnknown} />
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
            <span className="text-sm text-muted-foreground">{t.overview.progress(progress.done, progress.total)}</span>
          </dd>
        </>
      ) : null}
    </dl>
  );
}

function Blocked({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const gates = dashboard.status.gates;
  const failing = dashboard.github.pull_requests.filter((pr) => pr.checks === "failure");
  const collisions = dashboard.collisions.filter((collision) => collision.kind !== "union");
  if (gates.length === 0 && failing.length === 0 && collisions.length === 0) {
    return <p className="text-muted-foreground">{t.overview.nothingBlocks}</p>;
  }
  return (
    <ul className="flex flex-col gap-3">
      {gates.map((gate) => (
        <li key={gate.id} className="flex flex-col gap-1">
          <span className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-sm font-medium">{gate.id}</span>
            <Badge variant="outline">{t.overview.gateBlocks(gate.blocks)}</Badge>
          </span>
          <span className="text-sm text-muted-foreground"><Inline text={gate.reason} /></span>
        </li>
      ))}
      {failing.length > 0 ? (
        <li className="flex flex-col gap-1">
          <span className="font-medium">{t.overview.failingChecks(failing.length)}</span>
          <span className="flex flex-wrap gap-3 text-sm">
            {failing.map((pr) => (
              <ExternalLink key={pr.number} href={pr.url}>{`#${pr.number} ${pr.title}`}</ExternalLink>
            ))}
          </span>
        </li>
      ) : null}
      {collisions.length > 0 ? (
        <li>
          <Link
            to="/work"
            className="text-primary underline underline-offset-4 focus-visible:rounded-sm focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
          >
            {t.overview.collisions(collisions.length)}
          </Link>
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
  const { latest, since } = dashboard.release;
  return (
    <div className="flex flex-col gap-3">
      <p className="font-medium">{latest ? t.overview.latest(latest.tag, format.date(latest.date)) : t.overview.noRelease}</p>
      {since.length === 0 ? (
        <p className="text-sm text-muted-foreground">{t.overview.noChanges}</p>
      ) : (
        <>
          <p className="text-sm text-muted-foreground">{t.overview.since(since.length)}</p>
          <ul className="flex flex-col gap-2">
            {since.slice(0, SINCE_SHOWN).map((change) => (
              <li key={change.sha} className="flex flex-wrap items-baseline gap-2 text-sm">
                {change.type ? <Badge variant="outline">{change.type}</Badge> : null}
                <span className="min-w-0 flex-1">{change.subject}</span>
                {change.pull_request ? (
                  <ExternalLink href={githubUrl(dashboard, "pull", change.pull_request)}>{`#${change.pull_request}`}</ExternalLink>
                ) : null}
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
