import { createContext, useContext } from "react";
import { type Dashboard, SCHEMA } from "@/domain/dashboard";

// Loads `dashboard.json` next to the page (ADR-0062): the CI snapshot ships it beside the bundle;
// `factory dashboard` (the local mode) serves it fresh on every request. DashboardProvider
// (./provider.tsx) keeps it fresh in the local mode.

export const DOCUMENT = "dashboard.json";
export const REFRESH_MS = 5_000;

export class ContractError extends Error {}

/** The document at `url`, checked for the schema this application reads. */
export async function fetchDashboard(url: string = DOCUMENT, fetcher: typeof fetch = fetch): Promise<Dashboard> {
  const response = await fetcher(url, { cache: "no-store" });
  if (!response.ok) throw new Error(`${url}: HTTP ${response.status}`);
  const document: unknown = await response.json();
  const schema = typeof document === "object" && document !== null ? (document as { schema?: unknown }).schema : undefined;
  if (schema !== SCHEMA) {
    throw new ContractError(`${url} has schema ${JSON.stringify(schema)}; this dashboard reads schema ${SCHEMA}`);
  }
  return document as Dashboard;
}

export interface DashboardState {
  data: Dashboard | undefined;
  /** The last load failed; `data` keeps the previous document when there was one. */
  error: Error | undefined;
  /** When the shown document was loaded (Date.now()). */
  loadedAt: number | undefined;
  retry: () => void;
}

export const DashboardContext = createContext<DashboardState | null>(null);

export function useDashboard(): DashboardState {
  const state = useContext(DashboardContext);
  if (!state) throw new Error("useDashboard needs a DashboardProvider (src/app/App.tsx)");
  return state;
}
