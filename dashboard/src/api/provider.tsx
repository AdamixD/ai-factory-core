import { type ReactNode, useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Dashboard } from "@/domain/dashboard";
import {
  DashboardContext,
  fetchDashboard,
  type LiveFailure,
  type Part,
  PARTS,
  type Provenance,
  ProvenanceContext,
  REFRESH_MS,
  type Source,
} from "./dashboard";
import { applyOverlay, GitHubPublicSource, LiveError, type LiveSource, notInSnapshot, type Overlay } from "./live";

const loadDocument = () => fetchDashboard();
const publicGitHub = new GitHubPublicSource();

/** The document without the time it was built: two refreshes of an unchanged repository are equal. */
function contentOf(dashboard: Dashboard): string {
  return JSON.stringify({ ...dashboard, generated: { ...dashboard.generated, at: "" } });
}

/** Where the loaded document comes from: the local mode or a snapshot of a branch and head. */
function documentSource(dashboard: Dashboard, loadedAt: number | undefined): Source {
  if (dashboard.generated.mode === "local") return { kind: "local", at: loadedAt ?? Date.now(), branch: null, head: null };
  const at = Date.parse(dashboard.generated.at);
  return { kind: "snapshot", at: Number.isNaN(at) ? (loadedAt ?? Date.now()) : at, branch: dashboard.generated.branch, head: dashboard.generated.head };
}

/**
 * Loads the document once; in the local mode it asks again every `interval` ms while the tab is
 * visible and at once when the tab becomes visible again (ADR-0062: about every 5 s, no file
 * watcher). A snapshot is read once. When `live` applies to the document (a snapshot of a public
 * repository, ADR-0084), it reads the live parts once and again only on `refresh`, and overlays
 * them; a failed or refused read keeps what was shown, and the provenance says why.
 */
export function DashboardProvider({
  children,
  load = loadDocument,
  interval = REFRESH_MS,
  live = publicGitHub,
}: {
  children: ReactNode;
  load?: () => Promise<Dashboard>;
  interval?: number;
  live?: LiveSource;
}) {
  const [data, setData] = useState<Dashboard>();
  const [error, setError] = useState<Error>();
  const [loadedAt, setLoadedAt] = useState<number>();
  const [attempt, setAttempt] = useState(0);
  const content = useRef<string>(undefined);

  useEffect(() => {
    let current = true;
    load().then(
      (document) => {
        if (!current) return;
        // An unchanged repository keeps the shown document, so nothing on the page moves.
        const next = contentOf(document);
        if (next !== content.current) {
          content.current = next;
          setData(document);
        }
        setError(undefined);
        setLoadedAt(Date.now());
      },
      (caught: unknown) => {
        if (current) setError(caught instanceof Error ? caught : new Error(String(caught), { cause: caught }));
      },
    );
    return () => {
      current = false;
    };
  }, [load, attempt]);

  const local = data?.generated.mode === "local";
  useEffect(() => {
    if (!local) return undefined;
    const tick = () => {
      if (document.visibilityState === "visible") setAttempt((n) => n + 1);
    };
    const timer = window.setInterval(tick, interval);
    document.addEventListener("visibilitychange", tick);
    return () => {
      window.clearInterval(timer);
      document.removeEventListener("visibilitychange", tick);
    };
  }, [local, interval]);

  const retry = useCallback(() => setAttempt((n) => n + 1), []);

  // --- the live layer (US-41) ---------------------------------------------------------------
  const [overlay, setOverlay] = useState<Overlay>();
  const [refreshing, setRefreshing] = useState(false);
  const [failure, setFailure] = useState<LiveFailure | null>(null);
  const [blocked, setBlocked] = useState<{ reset: number } | null>(null);
  const base = useRef<Dashboard>(undefined);
  const running = useRef(false);
  const mounted = useRef(true);
  const applies = data !== undefined && live.applies(data);

  useEffect(() => {
    base.current = data;
  }, [data]);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
    };
  }, []);

  const refresh = useCallback(async () => {
    const document = base.current;
    if (!document || running.current || !live.applies(document)) return;
    running.current = true;
    setRefreshing(true);
    try {
      const budget = await live.budget(document);
      if (budget.remaining < budget.needed) {
        if (!mounted.current) return;
        setFailure({ kind: "limit", status: null, reset: budget.reset });
        setBlocked({ reset: budget.reset });
        return;
      }
      const next = await live.read(document);
      if (!mounted.current) return;
      setOverlay(next);
      setFailure(null);
      setBlocked(null);
    } catch (caught) {
      if (!mounted.current) return;
      // A LiveError names its cause; anything else is a fault of this page, not of the network.
      if (!(caught instanceof LiveError)) console.error("live read failed", caught);
      const why: LiveFailure = caught instanceof LiveError ? caught.failure : { kind: "http", status: null, reset: null };
      setFailure(why);
      setBlocked(why.kind === "limit" && why.reset !== null ? { reset: why.reset } : null);
    } finally {
      running.current = false;
      if (mounted.current) setRefreshing(false);
    }
  }, [live]);

  // One read when a document the live source applies to arrives; later reads only on request.
  const started = useRef(false);
  useEffect(() => {
    if (!applies || started.current) return;
    started.current = true;
    void refresh();
  }, [applies, refresh]);

  // A blocked refresh is allowed again once the limit resets.
  useEffect(() => {
    if (!blocked) return undefined;
    const timer = window.setTimeout(() => setBlocked(null), Math.max(0, blocked.reset - Date.now()));
    return () => window.clearTimeout(timer);
  }, [blocked]);

  const shown = useMemo(() => (data && applies && overlay ? applyOverlay(data, overlay) : data), [data, applies, overlay]);
  const onRefresh = useCallback(() => void refresh(), [refresh]);
  const provenance = useMemo<Provenance | null>(() => {
    if (!data) return null;
    const own = documentSource(data, loadedAt);
    const liveParts = applies && overlay ? live.parts : [];
    const parts = Object.fromEntries(
      PARTS.map((part): [Part, Source] => [part, liveParts.includes(part) && overlay ? { kind: "live", at: overlay.at, branch: null, head: null } : own]),
    ) as Record<Part, Source>;
    return {
      parts,
      notInSnapshot: applies && overlay ? notInSnapshot(data, overlay) : [],
      live: applies ? { parts: live.parts, refreshing, blocked, failure, refresh: onRefresh } : null,
    };
  }, [data, loadedAt, applies, overlay, live, refreshing, blocked, failure, onRefresh]);

  const state = useMemo(() => ({ data: shown, error, loadedAt, retry }), [shown, error, loadedAt, retry]);
  return (
    <DashboardContext.Provider value={state}>
      <ProvenanceContext.Provider value={provenance}>{children}</ProvenanceContext.Provider>
    </DashboardContext.Provider>
  );
}
