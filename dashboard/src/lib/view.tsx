import { CircleAlertIcon, ExternalLinkIcon, TriangleAlertIcon } from "lucide-react";
import type { ReactNode } from "react";
import { ContractError, useDashboard } from "@/api/dashboard";
import { StatusBadge } from "@/components/blocks/data-table";
import { useLocale } from "@/components/blocks/i18n";
import { ErrorState, LoadingState } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Skeleton } from "@/components/ui/skeleton";
import { type Dashboard, statusTone } from "@/domain/dashboard";
import { useText } from "@/lib/text";

// Pieces every view of the dashboard shares.

/** A status with its label next to its colour (UX-TABLE-04). */
export function Status({ value }: { value: string | null }) {
  if (!value) return null;
  return <StatusBadge label={value} tone={statusTone(value)} />;
}

/** A link that leaves the dashboard (GitHub); plain text when there is no address. `mono` for codes. */
export function ExternalLink({ href, children, mono = false }: { href: string | null; children: ReactNode; mono?: boolean }) {
  const face = mono ? "font-mono" : "";
  if (!href) return <span className={face}>{children}</span>;
  return (
    <a
      href={href}
      target="_blank"
      rel="noreferrer"
      className={`inline-flex items-center gap-1 text-primary underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none ${face}`}
    >
      {children}
      <ExternalLinkIcon aria-hidden className="size-3 shrink-0" />
    </a>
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

/** The shape of a page while the document loads (UX-STATE-03): sections, a board or a table. */
export type Shape = "sections" | "board" | "table" | "alerts-table";

function Loading({ shape }: { shape: Shape }) {
  const t = useText();
  if (shape === "table") return <LoadingState rows={8} />;
  if (shape === "alerts-table") {
    // One status region for the whole shape, so the loading is announced once (UX-STATE-03).
    return (
      <div role="status" aria-label={t.app.loading} className="flex flex-col gap-6">
        <div className="flex flex-col gap-3">
          <Skeleton className="h-5 w-32" />
          <Skeleton className="h-20" />
          <Skeleton className="h-20" />
        </div>
        <div className="flex flex-col gap-3 p-4">
          {Array.from({ length: 6 }, (_, row) => (
            <div key={row} className="flex items-center gap-4">
              <Skeleton className="h-4 w-24" />
              <Skeleton className="h-4 flex-1" />
              <Skeleton className="h-4 w-16" />
            </div>
          ))}
        </div>
      </div>
    );
  }
  if (shape === "board") {
    return (
      <div role="status" aria-label={t.app.loading} className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }, (_, column) => (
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

/** Why the GitHub part is missing or incomplete (FR-22: unavailable is data, not an error). */
export function GitHubNotice({ dashboard }: { dashboard: Dashboard }) {
  const t = useText();
  const { github } = dashboard;
  if (!github.available) {
    return (
      <Alert>
        <CircleAlertIcon />
        <AlertTitle>{t.github.unavailableTitle}</AlertTitle>
        <AlertDescription>{t.github.unavailable(github.reason ?? "–")}</AlertDescription>
      </Alert>
    );
  }
  if (github.truncated) {
    return (
      <Alert>
        <CircleAlertIcon />
        <AlertDescription>{t.github.truncated}</AlertDescription>
      </Alert>
    );
  }
  return null;
}
