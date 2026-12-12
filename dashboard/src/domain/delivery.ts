// Rules the delivery pages share (FR-37, ADR-0097; spec 237): the aggregates come computed in
// `dashboard.json` (`delivery`); these helpers only pick, divide and split them for display, and a
// page may subtract two times of one record (the gaps of a card's timeline).
// A missing value stays `null` all the way to the text, which says "unknown", "no data" or
// "unavailable" – never 0.

import type { Dashboard, Fact, Item, Window, WindowId, WindowMeasures } from "./dashboard";

/** The window of the document with this id (the contract always has all five). */
export function windowOf(dashboard: Dashboard, id: WindowId): Window | undefined {
  return dashboard.delivery.windows.find((window) => window.id === id);
}

/** A window of at most this length shows its counts only: a rate per week would extrapolate them (CR-030). */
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

/** The measures Delivery compares with the previous window (spec 643 research.md R3, ADR-0115). */
export const MEASURES = ["merges", "releases", "leadTime", "changeFailure", "restore", "firstPass", "meanRounds", "findings"] as const;
export type Measure = (typeof MEASURES)[number];

/** Which way each measure gets better (spec 643 data-model.md "Measure direction"). */
export const DIRECTIONS: Record<Measure, "up" | "down"> = {
  merges: "up",
  releases: "up",
  firstPass: "up",
  leadTime: "down",
  changeFailure: "down",
  restore: "down",
  meanRounds: "down",
  findings: "down",
};

/** Why a measure cannot be compared (spec 643 data-model.md `Comparison result`). */
export type NoComparison = "no-previous" | "unknown" | "no-sample" | "unavailable";

/**
 * The comparison of a measure with the previous window: `change` is current − previous (a share in [0, 1], a
 * duration in seconds, a count or a mean), better or worse by the measure's direction, or why there is none.
 */
export type Comparison =
  | { kind: "better" | "worse" | "same"; change: number; previous: number }
  | { kind: "none"; reason: "no-previous"; of: "previous" }
  | { kind: "none"; reason: MissingValue; of: "current" | "previous" };

/** Why one window's value is missing. */
export type MissingValue = Exclude<NoComparison, "no-previous">;

/** A measure's value in a window or its previous window, or why it has none – never 0 for a missing value. */
export function measureValue(measure: Measure, window: WindowMeasures): number | MissingValue {
  const ratio = (part: number | null | undefined, whole: number | null | undefined) => share(part ?? null, whole ?? null) ?? "no-sample";
  switch (measure) {
    case "merges":
      return window.merges ?? "unknown";
    case "releases":
      return window.releases ?? "unknown";
    case "leadTime":
    case "restore": {
      const timed = measure === "leadTime" ? window.lead_time : window.restore;
      return timed.reason ? "unavailable" : (timed.median ?? "no-sample");
    }
    case "changeFailure": {
      const failure = window.change_failure;
      if (failure.reason) return "unavailable";
      if (failure.bugs === null || failure.features === null) return "unknown";
      return ratio(failure.bugs, failure.features);
    }
    case "firstPass":
      return window.review.first_pass === null ? "unknown" : ratio(window.review.first_pass.passed, window.review.first_pass.n);
    case "meanRounds":
      return window.review.rounds === null ? "unknown" : ratio(window.review.rounds.total, window.review.rounds.n);
    case "findings": {
      const findings = window.review.findings;
      return findings === null ? "unknown" : ratio(findings.P0 + findings.P1, findings.n);
    }
  }
}

/** Compares a measure of a window with its previous window by the measure's direction (ADR-0115). */
export function compare(measure: Measure, window: Window): Comparison {
  if (!window.previous) return { kind: "none", reason: "no-previous", of: "previous" };
  const current = measureValue(measure, window);
  if (typeof current === "string") return { kind: "none", reason: current, of: "current" };
  const previous = measureValue(measure, window.previous);
  if (typeof previous === "string") return { kind: "none", reason: previous, of: "previous" };
  // shares and means are fractions: a difference below a billionth is rounding, not a change
  const change = Math.abs(current - previous) < 1e-9 ? 0 : current - previous;
  if (change === 0) return { kind: "same", change: 0, previous };
  const up = change > 0;
  return { kind: up === (DIRECTIONS[measure] === "up") ? "better" : "worse", change, previous };
}

/** The floor of the median, as the contract computes it (ADR-0097). */
function median(values: number[]): number | null {
  const ordered = [...values].sort((a, b) => a - b);
  if (ordered.length === 0) return null;
  const half = Math.floor(ordered.length / 2);
  return ordered.length % 2 ? (ordered[half] as number) : Math.floor(((ordered[half - 1] as number) + (ordered[half] as number)) / 2);
}

/**
 * The sparkline series of a window (spec 643 data-model.md "Sparkline series"): one value per day, the days being
 * the 24-hour periods that end at the window's end (its end is the generation time, not midnight), oldest first:
 * the merges of each day, and the median lead time of each day's merges – `null` on a day without one. A window
 * without a merge has no series: a flat line along zero would draw a trend where there is none (spec 643 edge cases).
 */
export function dailySeries(window: Window, facts: Fact[]): { merges: number[]; leadTime: (number | null)[] } {
  if (window.start === null || window.seconds === null) return { merges: [], leadTime: [] };
  const days = Math.ceil(window.seconds / 86400);
  const end = Date.parse(window.end);
  const leadTimes: number[][] = Array.from({ length: days }, () => []);
  const merges = new Array<number>(days).fill(0);
  for (const fact of facts) {
    if (!fact.times.merged) continue;
    const at = Date.parse(fact.times.merged);
    const day = days - 1 - Math.floor((end - at) / (86400 * 1000));
    if (day < 0 || day >= days || at <= Date.parse(window.start)) continue;
    merges[day] = (merges[day] as number) + 1;
    if (fact.times.opened) leadTimes[day]?.push(Math.floor((at - Date.parse(fact.times.opened)) / 1000));
  }
  if (merges.every((count) => count === 0)) return { merges: [], leadTime: [] };
  return { merges, leadTime: leadTimes.map(median) };
}
