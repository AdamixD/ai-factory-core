import { CheckIcon, CircleDotIcon, CircleIcon, GitBranchIcon, MonitorIcon } from "lucide-react";
import { PageContainer, PageSection, PageSections } from "@/components/blocks/page";
import { EmptyState } from "@/components/blocks/states";
import { Badge } from "@/components/ui/badge";
import { type Dashboard, githubUrl, SPEC_KIT_STEPS, specKitPosition } from "@/domain/dashboard";
import { useText } from "@/lib/text";
import { Code, ExternalLink, Inline, PageHeading, PanelSource, Status, WithDashboard } from "@/lib/view";

// My branch (ADR-0062, the local mode only): the current branch and feature, its Spec Kit step,
// the artefacts present, the review round and the next command, from `factory_status.py`
// (`step`, `next`). The page refreshes itself with the document (every 5 s while visible).

export function BranchPage() {
  const t = useText();
  return (
    <PageContainer>
      <PageHeading title={t.pages.branch} description={t.branch.description} />
      <WithDashboard shape="sections">{(dashboard) => <Branch dashboard={dashboard} />}</WithDashboard>
    </PageContainer>
  );
}

function Branch({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { status } = dashboard;
  if (dashboard.generated.mode !== "local") {
    return <EmptyState icon={<MonitorIcon />} title={t.branch.onlyLocalTitle} description={<Inline text={t.branch.onlyLocalDescription} />} />;
  }
  if (!status.branch.type) {
    return (
      <>
        <EmptyState icon={<GitBranchIcon />} title={t.branch.noFeatureTitle} description={t.branch.noFeatureDescription(status.branch.name ?? "–")} />
        <PageSections>
          <PageSection title={t.branch.nextTitle} description={t.branch.nextDescription}>
            <PanelSource parts={["document"]} />
            <NextSteps dashboard={dashboard} />
          </PageSection>
        </PageSections>
      </>
    );
  }
  return (
    <>
      <div className="flex flex-col gap-3">
        <PanelSource parts={["document"]} />
        <dl className="grid gap-x-6 gap-y-2 sm:grid-cols-4">
          <dt className="text-sm text-muted-foreground">{t.branch.branch}</dt>
          <dd className="sm:col-span-3 flex flex-wrap items-center gap-2">
            <span className="font-mono">{status.branch.name}</span>
            {status.branch.uncommitted > 0 ? <Badge variant="outline">{t.branch.uncommitted(status.branch.uncommitted)}</Badge> : null}
          </dd>
          {status.branch.issue ? (
            <>
              <dt className="text-sm text-muted-foreground">{t.branch.issue}</dt>
              <dd className="sm:col-span-3">
                <ExternalLink href={githubUrl(dashboard, "issues", status.branch.issue)} mono>{`#${status.branch.issue}`}</ExternalLink>
              </dd>
            </>
          ) : null}
          {status.branch.path ? (
            <>
              <dt className="text-sm text-muted-foreground">{t.branch.path}</dt>
              <dd className="sm:col-span-3">{t.branch.paths[status.branch.path]}</dd>
            </>
          ) : null}
        </dl>
      </div>
      <PageSections>
        <PageSection title={t.branch.stepsTitle} description={t.branch.stepsDescription}>
          <PanelSource parts={["document"]} />
          <Steps step={status.step} />
        </PageSection>
        {status.feature ? (
          <PageSection title={t.branch.artefactsTitle} description={t.branch.artefactsDescription}>
            <PanelSource parts={["document"]} />
            <Artefacts dashboard={dashboard} />
          </PageSection>
        ) : null}
        <PageSection title={t.branch.nextTitle} description={t.branch.nextDescription}>
          <PanelSource parts={["document"]} />
          <NextSteps dashboard={dashboard} />
        </PageSection>
      </PageSections>
    </>
  );
}

function Steps({ step }: { step: string }) {
  const t = useText();
  const position = specKitPosition(step);
  if (!position) return <p className="text-muted-foreground">{t.branch.notFeature(step)}</p>;
  return (
    <ol className="flex flex-col gap-2">
      {SPEC_KIT_STEPS.map((name, index) => {
        const complete = index < position.index;
        const current = index === position.index && !position.done;
        const Icon = complete ? CheckIcon : current ? CircleDotIcon : CircleIcon;
        return (
          <li key={name} aria-current={current ? "step" : undefined} className="flex items-center gap-2">
            <Icon aria-hidden className={current ? "size-4 text-foreground" : "size-4 text-muted-foreground"} />
            <span className={current ? "font-medium" : complete ? "" : "text-muted-foreground"}>{t.branch.steps[name]}</span>
            {current ? <Badge>{t.branch.current}</Badge> : null}
            {complete ? <span className="sr-only">{t.branch.complete}</span> : null}
          </li>
        );
      })}
      {position.done ? <li className="text-muted-foreground">{t.branch.merged}</li> : null}
    </ol>
  );
}

function Artefacts({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const feature = dashboard.status.feature;
  if (!feature) return null;
  const review = feature.review;
  return (
    <div className="flex flex-col gap-3">
      <Code>{feature.directory}</Code>
      <ul className="flex flex-wrap gap-2">
        {(["spec", "plan", "tasks", "review"] as const).map((name) => (
          <li key={name}>
            <Badge variant={feature.artefacts[name] ? "secondary" : "outline"}>
              {`${name}.md: ${feature.artefacts[name] ? t.branch.present : t.branch.missing}`}
            </Badge>
          </li>
        ))}
      </ul>
      {feature.artefacts.tasks ? <p>{t.branch.tasks(feature.tasks.done, feature.tasks.total)}</p> : null}
      {review?.round ? (
        <p className="flex flex-wrap items-center gap-2">
          {t.branch.review(review.round)}
          <Status value={review.covers_head ? t.branch.coversHead : t.branch.notCoversHead} />
          {review.blocking.length > 0 ? <span className="text-destructive">{t.branch.blocking(review.blocking.join(", "))}</span> : null}
        </p>
      ) : (
        <p className="text-muted-foreground">{t.branch.noReview}</p>
      )}
    </div>
  );
}

function NextSteps({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { status } = dashboard;
  const pull = status.github.pull_request;
  return (
    <div className="flex flex-col gap-3">
      <ol className="flex flex-col gap-2">
        {status.next.map((step) => (
          <li key={step.run} className="flex flex-col gap-1">
            <Code>{step.run}</Code>
            <span className="text-sm text-muted-foreground"><Inline text={step.why} /></span>
          </li>
        ))}
      </ol>
      {status.gates.length > 0 ? (
        <ul className="flex flex-col gap-1">
          {status.gates.map((gate) => (
            <li key={gate.id} className="text-sm">
              <span className="font-mono font-medium">{gate.id}</span> <span className="text-muted-foreground"><Inline text={gate.reason} /></span>
            </li>
          ))}
        </ul>
      ) : null}
      {pull ? (
        <ExternalLink href={githubUrl(dashboard, "pull", pull.number)}>{t.branch.pullRequest(pull.number, pull.checks)}</ExternalLink>
      ) : null}
    </div>
  );
}
