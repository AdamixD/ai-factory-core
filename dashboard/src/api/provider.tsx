import { type ReactNode, useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { Dashboard } from "@/domain/dashboard";
import { DashboardContext, fetchDashboard, REFRESH_MS } from "./dashboard";

const loadDocument = () => fetchDashboard();

/** The document without the time it was built: two refreshes of an unchanged repository are equal. */
function contentOf(dashboard: Dashboard): string {
  return JSON.stringify({ ...dashboard, generated: { ...dashboard.generated, at: "" } });
}

/**
 * Loads the document once; in the local mode it asks again every `interval` ms while the tab is
 * visible and at once when the tab becomes visible again (ADR-0062: about every 5 s, no file
 * watcher). A snapshot is read once.
 */
export function DashboardProvider({
  children,
  load = loadDocument,
  interval = REFRESH_MS,
}: {
  children: ReactNode;
  load?: () => Promise<Dashboard>;
  interval?: number;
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

  const live = data?.generated.mode === "local";
  useEffect(() => {
    if (!live) return undefined;
    const tick = () => {
      if (document.visibilityState === "visible") setAttempt((n) => n + 1);
    };
    const timer = window.setInterval(tick, interval);
    document.addEventListener("visibilitychange", tick);
    return () => {
      window.clearInterval(timer);
      document.removeEventListener("visibilitychange", tick);
    };
  }, [live, interval]);

  const retry = useCallback(() => setAttempt((n) => n + 1), []);
  const state = useMemo(() => ({ data, error, loadedAt, retry }), [data, error, loadedAt, retry]);
  return <DashboardContext.Provider value={state}>{children}</DashboardContext.Provider>;
}
