import {
  Link,
  type LinkProps,
  type SearchMiddleware,
  type SearchSchemaInput,
  stripSearchParams,
  useBlocker,
  useMatches,
  useNavigate,
  useParams,
  useRouter,
  useRouterState,
  useSearch,
} from "@tanstack/react-router";
import type { VariantProps } from "class-variance-authority";
import { cn } from "cn";
import { type ReactNode, useCallback, useEffect, useMemo, useRef } from "react";
import type { z } from "zod";
import { buttonVariants } from "@/components/ui/button";

// Router adapters of the catalogue (ai-factory-core ADR-0035): the product defines its routes in
// src/app/routes.tsx with TanStack Router; features and blocks navigate and read the URL only
// through this module, so the router can be replaced in core plus one routes file per product.

declare module "@tanstack/react-router" {
  interface StaticDataRouteOption {
    /** Title of the page: breadcrumbs, the document title and the page header. */
    title?: string;
  }
}

/** A link to a route of the product; `to`, `params` and `search` are type-checked against the routes. */
export { Link };
export type LinkTo = LinkProps["to"];

/** A link that looks like a button ("New task", "Cancel"): a real link for the browser and screen readers. */
export function ButtonLink({
  to,
  variant,
  size,
  className,
  children,
}: VariantProps<typeof buttonVariants> & { to: LinkTo; className?: string; children: ReactNode }) {
  return (
    <Link to={to} className={cn(buttonVariants({ variant, size }), className)}>
      {children}
    </Link>
  );
}

/** URL state of a page: a Zod object schema with a `.catch` fallback on every field, and its defaults. */
export interface UrlSearch<T extends Record<string, unknown>> {
  schema: z.ZodType<T>;
  defaults: T;
}

/**
 * Route options that validate the page's search parameters with `search` and leave values at
 * their defaults out of the URL. Spread them into `createRoute` in src/app/routes.tsx.
 */
export function routeSearch<T extends Record<string, unknown>>(search: UrlSearch<T>) {
  return {
    // Links may leave out any field: it falls back to its default (SearchSchemaInput).
    validateSearch: (raw: Partial<T> & SearchSchemaInput): T => search.schema.parse(raw),
    search: { middlewares: [stripSearchParams(search.defaults as never) as SearchMiddleware<T>] },
  };
}

export interface SetUrlState<T> {
  (patch: Partial<T>, options?: { replace?: boolean }): void;
}

/**
 * The page's state in the URL (search, filters, sorting, page), parsed with the page's schema:
 * an invalid or outdated value falls back to its default. Changing it adds a history entry,
 * unless `replace` is set (typing in a search field).
 */
export function useUrlState<T extends Record<string, unknown>>(search: UrlSearch<T>): [T, SetUrlState<T>] {
  const raw = useSearch({ strict: false }) as Record<string, unknown>;
  const state = useMemo(() => search.schema.parse(raw), [raw, search.schema]);
  const navigate = useNavigate();
  const set = useCallback<SetUrlState<T>>(
    (patch, options) => {
      void navigate({
        to: ".",
        search: ((previous: Record<string, unknown>) => ({ ...previous, ...patch })) as never,
        replace: options?.replace ?? false,
        resetScroll: false,
      });
    },
    [navigate],
  );
  return [state, set];
}

/** The path parameters of the current route (`/tasks/$taskId` → `{ taskId }`). */
export function useRouteParams(): Record<string, string> {
  return useParams({ strict: false }) as Record<string, string>;
}

/** The current path, without search parameters. */
export function useCurrentPath(): string {
  return useRouterState({ select: (state) => state.location.pathname });
}

export interface Crumb {
  title: string;
  path: string;
}

/** The titled routes from the root to the current page (breadcrumbs; the last one is the page). */
export function useCrumbs(): Crumb[] {
  const matches = useMatches();
  return useMemo(() => {
    const crumbs: Crumb[] = [];
    for (const match of matches) {
      const title = match.staticData?.title;
      if (!title) continue;
      const path = match.pathname.length > 1 ? match.pathname.replace(/\/$/, "") : match.pathname;
      if (crumbs.at(-1)?.path === path) crumbs[crumbs.length - 1] = { title, path };
      else crumbs.push({ title, path });
    }
    return crumbs;
  }, [matches]);
}

/** Navigates to a path of the product (used by blocks for links that come from data). */
export function useNavigateTo(): (path: string) => void {
  const navigate = useNavigate();
  return useCallback((path: string) => void navigate({ to: path as never }), [navigate]);
}

/** Reloads the data of the current routes (retry after a route-level error). */
export function useReloadRoute(): () => Promise<void> {
  const router = useRouter();
  return useCallback(() => router.invalidate(), [router]);
}

export interface LeaveGuard {
  /** A navigation is waiting for the user's answer. */
  blocked: boolean;
  /** Continue the navigation and lose the changes. */
  leave: () => void;
  /** Cancel the navigation and stay. */
  stay: () => void;
  /** Stop guarding before navigating on purpose (after a successful save). */
  release: () => void;
}

/**
 * Asks before leaving the page while `when` holds: navigation inside the application waits for
 * `leave` or `stay` (the form page shows a confirmation dialog); closing or reloading the tab
 * shows the browser's own prompt.
 */
export function useLeaveGuard(when: boolean): LeaveGuard {
  const active = useRef(when);
  useEffect(() => {
    active.current = when;
  }, [when]);
  const blocker = useBlocker({
    shouldBlockFn: () => active.current,
    enableBeforeUnload: () => active.current,
    withResolver: true,
  });
  return {
    blocked: blocker.status === "blocked",
    leave: () => blocker.proceed?.(),
    stay: () => blocker.reset?.(),
    release: () => {
      active.current = false;
    },
  };
}
