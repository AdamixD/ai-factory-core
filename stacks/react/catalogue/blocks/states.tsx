import { CompassIcon, InboxIcon, RotateCwIcon, SearchXIcon, TriangleAlertIcon } from "lucide-react";
import { AnimatePresence } from "motion/react";
import * as m from "motion/react-m";
import type { ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty";
import { MotionProvider, useMove } from "@/components/ui/motion";
import { Skeleton } from "@/components/ui/skeleton";
import { duration, easing, spring } from "@/styles/motion";
import { useMessages } from "./i18n";
import { ButtonLink, useReloadRoute } from "./navigation";

// Page states (ai-factory-core ADR-0036, UX standard UX-STATE-*): an empty data set (create the
// first record) differs from no results after filtering (clear the filters); loading keeps the
// layout with skeletons; an error says what failed, keeps the user's input and offers a retry.

interface StateProps {
  title?: string;
  description?: ReactNode;
  /** The action that resolves the state (create the first record, clear filters, retry). */
  action?: ReactNode;
  className?: string;
}

function StateView({ icon, title, description, action, className, role }: StateProps & { icon: ReactNode; role?: string }) {
  return (
    <Empty role={role} className={className}>
      <EmptyHeader>
        <EmptyMedia variant="icon">{icon}</EmptyMedia>
        <EmptyTitle>{title}</EmptyTitle>
        {description ? <EmptyDescription>{description}</EmptyDescription> : null}
      </EmptyHeader>
      {action ? <EmptyContent>{action}</EmptyContent> : null}
    </Empty>
  );
}

/** No data yet: say what will appear here and offer to create the first record. */
export function EmptyState({ title, icon, ...props }: StateProps & { icon?: ReactNode }) {
  const t = useMessages();
  return <StateView icon={icon ?? <InboxIcon />} title={title ?? t.states.emptyTitle} {...props} />;
}

/** Data exists but nothing matches the search or filters: offer to clear them. */
export function NoResults({ onClear, ...props }: StateProps & { onClear?: () => void }) {
  const t = useMessages();
  return (
    <StateView
      icon={<SearchXIcon />}
      title={props.title ?? t.states.noResultsTitle}
      description={props.description ?? t.states.noResultsDescription}
      action={
        props.action ??
        (onClear ? (
          <Button variant="outline" onClick={onClear}>
            {t.states.clearFilters}
          </Button>
        ) : null)
      }
      className={props.className}
    />
  );
}

/** Loading: skeleton rows in the shape of the content, announced once to screen readers. */
export function LoadingState({ rows = 5, label }: { rows?: number; label?: string }) {
  const t = useMessages();
  return (
    <div role="status" aria-label={label ?? t.states.loading} className="flex flex-col gap-3 p-4">
      {Array.from({ length: rows }, (_, index) => (
        <div key={index} className="flex items-center gap-4">
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-4 flex-1" />
          <Skeleton className="h-4 w-16" />
        </div>
      ))}
    </div>
  );
}

/** A failure: what went wrong, that input is kept, and a retry. */
export function ErrorState({ onRetry, ...props }: StateProps & { onRetry?: () => void }) {
  const t = useMessages();
  return (
    <StateView
      role="alert"
      icon={<TriangleAlertIcon />}
      title={props.title ?? t.states.errorTitle}
      description={props.description ?? t.states.errorDescription}
      action={
        props.action ??
        (onRetry ? (
          <Button variant="outline" onClick={onRetry}>
            <RotateCwIcon data-icon="inline-start" />
            {t.states.retry}
          </Button>
        ) : null)
      }
      className={props.className}
    />
  );
}

/** The page for an unknown address, inside the app shell (route `defaultNotFoundComponent`). */
export function NotFound() {
  const t = useMessages();
  return (
    <StateView
      icon={<CompassIcon />}
      title={t.states.notFoundTitle}
      description={t.states.notFoundDescription}
      action={<ButtonLink to="/">{t.states.backHome}</ButtonLink>}
      className="min-h-96"
    />
  );
}

/** A route is loading (route `defaultPendingComponent`). */
export function RoutePending() {
  return <LoadingState rows={8} />;
}

/** A route failed to render or load (route `defaultErrorComponent`): retry inside the shell. */
export function RouteError({ reset }: { error: unknown; reset: () => void }) {
  const reload = useReloadRoute();
  return (
    <ErrorState
      className="min-h-96"
      onRetry={() => {
        // Reload the route's data, then render it again: on success the page shows, on a
        // failure the router shows this error view again (reset re-runs the route either way).
        void reload().then(reset, reset);
      }}
    />
  );
}

/**
 * Switches between the states of a region (loading, error, empty, content), keyed by `state`:
 * the old view fades out quickly, the new one enters on the small spring; with reduced motion
 * only the opacity changes.
 */
export function StateTransition({ state, children, className }: { state: string; children: ReactNode; className?: string }) {
  const move = useMove();
  return (
    <MotionProvider>
      <AnimatePresence mode="wait" initial={false}>
        <m.div
          key={state}
          className={className}
          initial={{ opacity: 0, ...move({ y: 4 }) }}
          animate={{ opacity: 1, ...move({ y: 0 }), transition: spring.small }}
          exit={{ opacity: 0, transition: { duration: duration.instant, ease: easing.exit } }}
        >
          {children}
        </m.div>
      </AnimatePresence>
    </MotionProvider>
  );
}
