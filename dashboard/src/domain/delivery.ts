// Rules the delivery pages share (FR-37, ADR-0097; spec 237): the aggregates come computed in
// `dashboard.json` (`delivery`); these helpers only pick, divide and split them for display, and a
// page may subtract two times of one record (the gaps of a card's timeline).
// A missing value stays `null` all the way to the text, which says "unknown", "no data" or
// "unavailable" – never 0.

import type { Dashboard, Fact, Item, Window, WindowId } from "./dashboard";

/** The window of the document with this id (the contract always has all five). */
export function windowOf(dashboard: Dashboard, id: WindowId): Window | undefined {
  return dashboard.delivery.windows.find((window) => window.id === id);
}

/** A window shorter than this, or as long, shows its counts only: a rate per week would extrapolate (CR-030). */
export const RATE_MIN_SECONDS = 7 * 86400;

/**
 * Events per week in a window longer than 7 days (spec 577 data-model.md `Delivery window.seconds`), or null
 * without a count, without a length or for a window of at most 7 days: 2 merges in a day are "2", not "14 per week".
 */
export function perWeek(count: number | null, seconds: number | null): number | null {
  if (count === null || seconds === null || seconds <= RATE_MIN_SECONDS) return null;
  return (count * 7 * 86400) / seconds;
}

/** A share in [0, 1], or null without a sample. */
export function share(part: number | null, whole: number | null): number | null {
  if (part === null || whole === null || whole === 0) return null;
  return part / whole;
}

/** Whole days, hours and minutes of a duration in seconds (the largest two parts are shown). */
export function durationParts(seconds: number): { days: number; hours: number; minutes: number } {
  const total = Math.max(0, Math.floor(seconds / 60));
  return { days: Math.floor(total / 1440), hours: Math.floor((total % 1440) / 60), minutes: total % 60 };
}

/** The merged pull requests of a window, newest merge first. */
export function mergedIn(dashboard: Dashboard, window: Window): Fact[] {
  if (!window.start) return [];
  const start = Date.parse(window.start);
  const end = Date.parse(window.end);
  return dashboard.delivery.pull_requests
    .filter((fact) => {
      if (fact.state !== "merged" || !fact.times.merged) return false;
      const at = Date.parse(fact.times.merged);
      return at > start && at <= end;
    })
    .sort((a, b) => Date.parse(b.times.merged ?? "") - Date.parse(a.times.merged ?? ""));
}

/** What the execution page shows: one pull request, the pull requests of an item, or nothing found. */
export type Cards =
  | { kind: "pull-request"; number: number; facts: Fact[] }
  | { kind: "item"; item: Item; facts: Fact[] }
  | { kind: "unknown-item"; id: string }
  | { kind: "none" };

export function cardsOf(dashboard: Dashboard, search: { pr?: number; item?: string }): Cards {
  const facts = dashboard.delivery.pull_requests;
  if (search.pr !== undefined) {
    return { kind: "pull-request", number: search.pr, facts: facts.filter((fact) => fact.number === search.pr) };
  }
  if (search.item) {
    const item = dashboard.items.find((candidate) => candidate.id === search.item);
    if (!item) return { kind: "unknown-item", id: search.item };
    const numbers = new Set(item.pull_requests);
    const found = facts.filter((fact) => numbers.has(fact.number) || (item.issue !== null && fact.issue === item.issue && fact.state === "merged"));
    return { kind: "item", item, facts: found };
  }
  return { kind: "none" };
}

/** Whether the dashboard has an execution card for this pull request. */
export function hasCard(dashboard: Dashboard, number: number): boolean {
  return dashboard.delivery.pull_requests.some((fact) => fact.number === number);
}
