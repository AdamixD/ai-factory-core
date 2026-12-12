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

// --- provenance (US-41, ADR-0084) ---------------------------------------------------------
// The document the views read may combine sources: the snapshot or the local document, and a
// live source that overlays some parts of it (./live.ts). The views read the document from
// useDashboard() and, to label a panel, the source of each part it shows from useProvenance();
// they never know which source produced a part.

/** The pieces of the document a source can provide. */
export const PARTS = ["document", "pull-requests", "issues"] as const;
export type Part = (typeof PARTS)[number];

/** Where a part comes from: `at` in ms; a snapshot also names its branch and head. */
export interface Source {
  kind: "live" | "snapshot" | "local";
  at: number;
  branch: string | null;
  head: string | null;
}

/**
 * Why the last live read was refused or failed; the parts keep their previous source. `http`: GitHub
 * refused with another status; `unreadable`: it answered something this page cannot read; `page`:
 * the page itself failed.
 */
export interface LiveFailure {
  kind: "limit" | "not-found" | "network" | "http" | "unreadable" | "page";
  status: number | null;
  /** When the request limit resets (ms), for `limit`. */
  reset: number | null;
}

/** The live source of this document, when one applies (a snapshot of a public repository). */
export interface LiveState {
  /** The parts the live source provides. */
  parts: readonly Part[];
  refreshing: boolean;
  /** The remaining request limit does not cover a refresh until `reset` (ms). */
  blocked: { reset: number } | null;
  failure: LiveFailure | null;
  refresh: () => void;
}

export interface Provenance {
  parts: Record<Part, Source>;
  /** Open pull requests the snapshot does not know yet: their review and artefacts come with the next snapshot. */
  notInSnapshot: readonly number[];
  live: LiveState | null;
}

export const ProvenanceContext = createContext<Provenance | null>(null);

/** The provenance of the shown document; null until it is loaded. */
export function useProvenance(): Provenance | null {
  return useContext(ProvenanceContext);
}
