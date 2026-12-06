import { CircleAlertIcon, ExternalLinkIcon, TriangleAlertIcon } from "lucide-react";
import type { ReactNode } from "react";
import { useDashboard } from "@/api/dashboard";
import { StatusBadge } from "@/components/blocks/data-table";
import { ErrorState, LoadingState } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { type Dashboard, statusTone } from "@/domain/dashboard";
import { useText } from "@/lib/text";

// Pieces every view of the dashboard shares.

/** A status with its label next to its colour (UX-TABLE-04). */
export function Status({ value }: { value: string | null }) {
  if (!value) return null;
  return <StatusBadge label={value} tone={statusTone(value)} />;
}

/** A link that leaves the dashboard (GitHub); plain text when there is no address. */
export function ExternalLink({ href, children, label }: { href: string | null; children: ReactNode; label?: string }) {
  if (!href) return <span>{children}</span>;
  return (
    <a
      href={href}
      target="_blank"
      rel="noreferrer"
      aria-label={label}
      className="inline-flex items-center gap-1 text-primary underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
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

/** Text from the repository's Markdown documents: `code` spans become code, the rest stays text. */
export function Inline({ text }: { text: string }) {
  const parts = text.split(/`([^`]+)`/);
  return (
    <>
      {parts.map((part, index) => (index % 2 === 1 ? <Code key={index}>{part}</Code> : part))}
    </>
  );
}

/**
 * The page body once the document is loaded: skeletons while it loads, an error with a retry
 * when it cannot be read, and a notice above the page when a refresh failed after a load.
 */
export function WithDashboard({ children }: { children: (dashboard: Dashboard) => ReactNode }) {
  const { data, error, retry } = useDashboard();
  const t = useText();
  if (!data) {
    if (error) return <ErrorState title={t.app.loadErrorTitle} description={t.app.loadErrorDescription(error.message)} onRetry={retry} />;
    return <LoadingState rows={6} />;
  }
  return (
    <>
      {error ? (
        <Alert variant="destructive">
          <TriangleAlertIcon />
          <AlertTitle>{t.app.staleTitle}</AlertTitle>
          <AlertDescription>{t.app.staleDescription(error.message)}</AlertDescription>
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
