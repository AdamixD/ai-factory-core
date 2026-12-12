import { CircleAlertIcon, ExternalLinkIcon, GaugeIcon, RefreshCwIcon, TriangleAlertIcon } from "lucide-react";
import { type ComponentProps, type ReactNode, useState } from "react";
import { ContractError, type LiveFailure, type Part, type Source, useDashboard, useProvenance } from "@/api/dashboard";
import { StatusBadge } from "@/components/blocks/data-table";
import { useFormat, useLocale } from "@/components/blocks/i18n";
import { Link } from "@/components/blocks/navigation";
import { PageHeader } from "@/components/blocks/page";
import { ErrorState, LoadingState } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { type Dashboard, OPEN_ISSUES_READ, OPEN_PULL_REQUESTS_SHOWN, statusTone } from "@/domain/dashboard";
import { type Text, useText } from "@/lib/text";

// Pieces every view of the dashboard shares.

/** A status with its label next to its colour (UX-TABLE-04). */
export function Status({ value }: { value: string | null }) {
  if (!value) return null;
  return <StatusBadge label={value} tone={statusTone(value)} />;
}

/** The look of a link in running text, which wraps like the text around it: in the text colour (the primary blue is a fill only, #642). */
const LINK_BEHAVIOUR =
  "underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none";
const INLINE_LINK_LOOK = `text-foreground ${LINK_BEHAVIOUR}`;
/** Secondary text that links, such as a Jira key after an item's ID (spec 621): muted until hovered. */
const MUTED_LINK_LOOK = `text-muted-foreground hover:text-foreground ${LINK_BEHAVIOUR}`;

/** The look of a link inside the dashboard (a route, not GitHub). */
export const LINK_LOOK = `inline-flex w-fit items-center gap-1 ${INLINE_LINK_LOOK}`;

/**
 * A link that leaves the dashboard (GitHub); plain text when there is no address. `mono` for
 * codes. `inline` for a long name in running text: the link wraps anywhere like text, so a wrapped
 * name ends in its icon on its last row (spec 579). `label` names a short code for screen readers
 * and as a tooltip; it contains the visible text (WCAG 2.5.3). `retired` mutes and strikes a superseded or deprecated
 * ID (spec 643 FR-007); its status says why in words.
 */
export function ExternalLink({
  href,
  children,
  mono = false,
  inline = false,
  muted = false,
  retired = false,
  label,
}: {
  href: string | null;
  children: ReactNode;
  mono?: boolean;
  inline?: boolean;
  /** Secondary text (MUTED_LINK_LOOK). */
  muted?: boolean;
  /** A superseded or deprecated ID: muted and struck; its status says why (spec 643 FR-007). */
  retired?: boolean;
  label?: string;
}) {
  const face = `${mono ? "font-mono" : ""} ${inline ? "wrap-anywhere" : ""} ${retired ? "line-through" : ""}`.trim();
  const look = muted || retired ? MUTED_LINK_LOOK : INLINE_LINK_LOOK;
  if (!href) return <span className={`${face} ${muted || retired ? "text-muted-foreground" : ""}`.trim()} title={label}>{children}</span>;
  return (
    <a href={href} target="_blank" rel="noreferrer" aria-label={label} title={label} className={`${inline ? look : `inline-flex items-center gap-1 ${look}`} ${face}`}>
      {children}
      <ExternalLinkIcon aria-hidden className={inline ? "ml-1 inline size-3 align-baseline" : "size-3 shrink-0"} />
    </a>
  );
}

/** A link to the execution card of a pull request or a roadmap item (spec 237), named for screen readers by `label`. */
export function ExecutionLink({ pr, item, label, children }: { pr?: number; item?: string; label: string; children: ReactNode }) {
  return (
    <Link to="/delivery/execution" search={pr !== undefined ? { pr } : { item }} aria-label={label} className={LINK_LOOK}>
      <GaugeIcon aria-hidden className="size-3 shrink-0" />
      {children}
    </Link>
  );
}

/** A command or a path, as code. */
export function Code({ children }: { children: ReactNode }) {
  return <code className="w-fit rounded-sm bg-muted px-1 font-mono text-sm break-all text-foreground">{children}</code>;
}

/** Text from the repository's Markdown documents (and our own texts): `code` spans become code. */
export function Inline({ text }: { text: string }) {
  const parts = text.split(/`([^`]+)`/);
  return (
    <>
      {parts.map((part, index) => (index % 2 === 1 ? <Code key={index}>{part}</Code> : part))}
    </>
  );
}

// --- the page heading (spec 579) -------------------------------------------------------------

/**
 * How fresh the shown state is: when CI built the snapshot, or when the page last loaded the
 * document locally – with seconds, since the local mode reloads it every 5 s and the seconds show
 * that it still does; the panel labels name a source, not a refresh, and keep the short time.
 */
function useFreshness(dashboard: Dashboard, loadedAt: number | undefined): string {
  const t = useText();
  const locale = useLocale();
  const format = useFormat();
  return dashboard.generated.mode === "local" && loadedAt
    ? t.app.updated(new Intl.DateTimeFormat(locale, { timeStyle: "medium" }).format(loadedAt))
    : t.app.generated(format.dateTime(dashboard.generated.at));
}

/**
 * The repository line under a page's header (spec 579): the repository, linked to GitHub, the
 * document's branch and commit, and how fresh it is, joined by " · "; a part the document lacks is
 * left out. Long names wrap anywhere, never truncate. While the document loads, a placeholder one
 * line high keeps the layout (UX-STATE-03); when it cannot be read, nothing (the error state says why).
 */
function RepositoryLine() {
  const { data, error, loadedAt } = useDashboard();
  if (!data) return error ? null : <Skeleton data-repository-line aria-hidden className="h-5 w-80 max-w-full" />;
  return <RepositoryParts dashboard={data} loadedAt={loadedAt} />;
}

function RepositoryParts({ dashboard, loadedAt }: { dashboard: Dashboard; loadedAt: number | undefined }) {
  const freshness = useFreshness(dashboard, loadedAt);
  const { repository, generated } = dashboard;
  const parts: ReactNode[] = [];
  if (repository.name) {
    parts.push(
      <ExternalLink href={repository.url} inline>
        {repository.name}
      </ExternalLink>,
    );
  }
  if (generated.branch && generated.head) {
    parts.push(
      <>
        <Code>{generated.branch}</Code> @ <Code>{generated.head}</Code>
      </>,
    );
  } else if (generated.branch || generated.head) {
    parts.push(<Code>{generated.branch ?? generated.head}</Code>);
  }
  parts.push(freshness);
  return (
    <p data-repository-line className="flex flex-wrap items-center gap-x-1 gap-y-1 text-sm text-muted-foreground">
      {/* The separator closes its part, glued to its last word by a no-break space, so a wrapped row
          ends with "·" and the next starts with its part. */}
      {parts.map((part, index) => (
        <span key={index} className="min-w-0">
          {part}
          {index < parts.length - 1 ? <span aria-hidden>{"\u00a0· "}</span> : null}
        </span>
      ))}
    </p>
  );
}

/** The catalogue's page header (title, description, actions) with the repository line under it: every routed page uses it. */
export function PageHeading(props: ComponentProps<typeof PageHeader>) {
  return (
    <div className="flex flex-col gap-2">
      <PageHeader {...props} />
      <RepositoryLine />
    </div>
  );
}

/** The shape of a page while the document loads (UX-STATE-03): sections, a board or a table. */
export type Shape = "sections" | "board" | "table" | "alerts-table";

function Loading({ shape }: { shape: Shape }) {
  const t = useText();
  if (shape === "table") return <LoadingState rows={8} />;
  if (shape === "alerts-table") {
    // The table's LoadingState is the only status region, so the loading is announced once
    // (UX-STATE-03); the collisions above it are shapes only.
    return (
      <div className="flex flex-col gap-6">
        <div aria-hidden className="flex flex-col gap-3">
          <Skeleton className="h-5 w-32" />
          <Skeleton className="h-20" />
          <Skeleton className="h-20" />
        </div>
        <LoadingState rows={6} label={t.app.loading} />
      </div>
    );
  }
  if (shape === "board") {
    return (
      <div role="status" aria-label={t.app.loading} className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
        {Array.from({ length: 5 }, (_, column) => (
          <div key={column} className="flex flex-col gap-3">
            <Skeleton className="h-5 w-24" />
            <Skeleton className="h-28" />
            <Skeleton className="h-28" />
          </div>
        ))}
      </div>
    );
  }
  return (
    <div role="status" aria-label={t.app.loading} className="flex flex-col gap-8">
      {Array.from({ length: 3 }, (_, section) => (
        <div key={section} className="grid gap-4 md:grid-cols-3">
          <div className="flex flex-col gap-2">
            <Skeleton className="h-5 w-32" />
            <Skeleton className="h-4 w-48" />
          </div>
          <div className="flex flex-col gap-2 md:col-span-2">
            <Skeleton className="h-4" />
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-4 w-1/2" />
          </div>
        </div>
      ))}
    </div>
  );
}

/**
 * The page body once the document is loaded. The page's header stays above it; meanwhile a
 * skeleton in the shape of the page, a failure in plain words with a retry when the document
 * cannot be read, and a notice when a refresh failed after a load (the last state stays).
 */
export function WithDashboard({ shape, children }: { shape: Shape; children: (dashboard: Dashboard) => ReactNode }) {
  const { data, error, loadedAt, retry } = useDashboard();
  const t = useText();
  const locale = useLocale();
  if (!data) {
    if (error) {
      const problem = error instanceof ContractError ? t.app.contractProblem : t.app.loadProblem;
      return <ErrorState title={t.app.loadErrorTitle} description={<Inline text={problem} />} onRetry={retry} />;
    }
    return <Loading shape={shape} />;
  }
  const shownAt = loadedAt ? new Intl.DateTimeFormat(locale, { timeStyle: "medium" }).format(loadedAt) : "–";
  return (
    <>
      {error ? (
        <Alert variant="destructive">
          <TriangleAlertIcon />
          <AlertTitle>{t.app.staleTitle}</AlertTitle>
          <AlertDescription>
            <Inline text={t.app.staleDescription(shownAt)} />
          </AlertDescription>
        </Alert>
      ) : null}
      {children(data)}
    </>
  );
}

/** The lines that say which GitHub lists are incomplete, in the order pull requests, files, issues (spec 601). */
function cutLines(github: Dashboard["github"], t: Text): string[] {
  const { cut } = github;
  const lines: string[] = [];
  if (cut.pull_requests) lines.push(t.github.cutPullRequests(OPEN_PULL_REQUESTS_SHOWN));
  if (cut.files.length > 0) lines.push(t.github.cutFiles(cut.files.map((number) => `#${number}`).join(", "), cut.files.length));
  if (cut.issues) lines.push(t.github.cutIssues(OPEN_ISSUES_READ));
  return lines;
}

/** Why the GitHub part is missing or incomplete (FR-60: unavailable is data, not an error), and why a live read failed (US-41). */
export function GitHubNotice({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { github } = dashboard;
  // Only a list GitHub actually cut is named; a list that just fills its limit is complete (spec 601).
  const lines = github.available ? cutLines(github, t) : [];
  return (
    <>
      <LiveNotice />
      {!github.available ? (
        <Alert>
          <CircleAlertIcon />
          <AlertTitle>{t.github.unavailableTitle}</AlertTitle>
          <AlertDescription>{t.github.unavailable(github.reason ?? "–")}</AlertDescription>
        </Alert>
      ) : lines.length > 0 ? (
        <Alert>
          <CircleAlertIcon />
          <AlertTitle>{t.github.cutTitle}</AlertTitle>
          <AlertDescription>
            <ul className="flex list-disc flex-col gap-1 pl-4">
              {lines.map((line) => (
                <li key={line}>{line}</li>
              ))}
            </ul>
          </AlertDescription>
        </Alert>
      ) : null}
    </>
  );
}

// --- sources (US-41, ADR-0084) --------------------------------------------------------------

/** A moment in the locale's short form: the time alone today, the date and time on another day. */
function useClock(): (at: number) => string {
  const locale = useLocale();
  const format = useFormat();
  const time = new Intl.DateTimeFormat(locale, { timeStyle: "short" });
  const today = new Date().toDateString();
  return (at) => (new Date(at).toDateString() === today ? time.format(at) : format.dateTime(new Date(at)));
}

/** What a part of the page shows, for a sentence: "the live read of 9:00 AM". */
function shownText(source: Source, t: Text, time: (at: number) => string): string {
  if (source.kind === "live") return t.source.shownLive(time(source.at));
  return source.branch && source.head ? t.source.shownSnapshot(source.branch, source.head, time(source.at)) : t.source.shownSnapshotUnknown(time(source.at));
}

function sourceLabel(source: Source, t: Text, time: (at: number) => string): string {
  if (source.kind === "live") return t.source.live(time(source.at));
  if (source.kind === "local") return t.source.local(time(source.at));
  return source.branch && source.head ? t.source.snapshot(source.branch, source.head, time(source.at)) : t.source.snapshotUnknown(time(source.at));
}

/**
 * The source and time of a panel's data: one label per distinct source of the parts it shows,
 * and the "Refresh" button when a live source provides one of them (US-41).
 */
export function PanelSource({ parts }: { parts: readonly Part[] }) {
  const provenance = useProvenance();
  const t = useText();
  const time = useClock();
  const [asked, setAsked] = useState(false);
  if (!provenance) return null;
  const labels = [...new Set(parts.map((part) => sourceLabel(provenance.parts[part], t, time)))];
  const live = provenance.live && parts.some((part) => provenance.live?.parts.includes(part)) ? provenance.live : null;
  return (
    <div data-panel-source className="flex min-h-7 flex-wrap items-center gap-x-3 gap-y-1 text-sm text-muted-foreground">
      <span>
        <Inline text={labels.join(" · ")} />
      </span>
      {live ? (
        <>
          {live.blocked ? <span>{t.source.blockedUntil(time(live.blocked.reset))}</span> : null}
          {/* Each Refresh the user asked for is announced: "Refreshing…", then the time of the read
              (a failure comes as the alert of GitHubNotice). */}
          <span className="sr-only" aria-live="polite">
            {asked ? (live.refreshing ? t.source.refreshing : provenance.live?.failure ? "" : t.source.refreshed(time(provenance.parts["pull-requests"].at))) : ""}
          </span>
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              setAsked(true);
              live.refresh();
            }}
            disabled={live.refreshing || live.blocked !== null}
          >
            <RefreshCwIcon data-icon="inline-start" aria-hidden />
            {live.refreshing ? t.source.refreshing : t.source.refresh}
          </Button>
        </>
      ) : null}
    </div>
  );
}

/** The banner of a failed live read: what to do, and what the list shows meanwhile (UX-TEXT-02). */
function failureText(failure: LiveFailure, shown: string, t: Text, time: (at: number) => string): { title: string; description: string } {
  switch (failure.kind) {
    case "limit":
      return { title: t.live.limitTitle, description: failure.reset !== null ? t.live.limit(time(failure.reset), shown) : t.live.limitUnknown(shown) };
    case "not-found":
      return { title: t.live.notFoundTitle, description: t.live.notFound(shown) };
    case "network":
      return { title: t.live.networkTitle, description: t.live.network(shown) };
    case "unreadable":
      return { title: t.live.unreadableTitle, description: t.live.unreadable(shown) };
    case "page":
      return { title: t.live.pageTitle, description: t.live.page(shown) };
    default:
      return { title: t.live.httpTitle, description: t.live.http(shown) };
  }
}

/** Why the last live read was refused or failed; the panels keep their previous source. */
function LiveNotice() {
  const provenance = useProvenance();
  const t = useText();
  const time = useClock();
  const failure = provenance?.live?.failure;
  if (!provenance || !failure) return null;
  const shown = shownText(provenance.parts["pull-requests"], t, time);
  const { title, description } = failureText(failure, shown, t, time);
  return (
    <Alert>
      <CircleAlertIcon />
      <AlertTitle>{title}</AlertTitle>
      <AlertDescription>
        <Inline text={description} />
      </AlertDescription>
    </Alert>
  );
}
