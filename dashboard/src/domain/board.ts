// Plan's board and Overview's epics (spec 687): every open item by its computed state (ADR-0117), whatever its
// roadmap horizon, with the epic, horizon and type filters, the Done column's period and what each card waits for.
// Pure functions over the (restated) document; the pages only render them.

import { type Dashboard, type Horizon, type Issue, ISSUE_CARD_TYPES, type Item } from "./dashboard";

/** Plan's columns (spec 687 FR-001). */
export const COLUMNS = ["todo", "defined", "in-progress", "in-review", "done"] as const;
export type Column = (typeof COLUMNS)[number];

/** The column of a computed state: planned, needs-clarification and deferred are to do; ready is defined. */
export function columnOf(state: string): Column {
  if (state === "ready") return "defined";
  if (state === "in-progress" || state === "in-review") return state;
  if (state === "done" || state === "dropped") return "done";
  return "todo";
}

/** The horizons the board filters by: the open sections of the roadmap. */
export const BOARD_HORIZONS = ["Now", "Next", "Later"] as const satisfies readonly Horizon[];

/** The card types the board filters by. */
export const CARD_TYPES = ["User Story", "Task", "Bug"] as const;
export type CardType = (typeof CARD_TYPES)[number];

/** The epic filter's value for cards without an epic. */
export const NO_EPIC = "none";

/** The Done column's periods besides the release tags (spec 687 FR-006). */
export const DAY_PERIODS = ["7", "30"] as const;
export const SINCE_LATEST = "release";

/**
 * Plan's URL state (data-model.md "Board search"): one epic (`""` every epic, `none` the cards without one), the
 * horizons and types shown (every one, or none chosen, means no filter) and the Done column's period (`""` its default).
 */
export interface BoardSearch extends Record<string, unknown> {
  epic: string;
  horizon: Horizon[];
  type: CardType[];
  done: string;
}

/** A merge that ended a card: its date and the oldest release that contains it (`null`: none yet). */
export interface Merge {
  date: string;
  released_in: string | null;
}

/** One card of the board (data-model.md "Card"). */
export interface Card {
  kind: "row" | "issue";
  /** The row's ID, or `#N` for an issue without a row. */
  id: string;
  title: string;
  type: CardType;
  state: string;
  column: Column;
  /** The epic's roadmap ID (or `#N` of an epic issue without a row); null without an epic. */
  epic: string | null;
  horizon: Horizon | null;
  /** The `after:` items that are not done, with their states (research R8). */
  waits: { id: string; state: string }[];
  merge: Merge | null;
  /** Sort key: the epic's roadmap index, then the row's index (rowless issues after their epic's rows, by number). */
  order: [number, number];
  item: Item | null;
  issue: Issue | null;
}

/**
 * Each row's epic: the last epic row above it in the same horizon block (research R3; the collector's rule, spec
 * 620, and `restate`'s).
 */
export function epicsOfRows(items: readonly { id: string; kind: string; horizon: string }[]): Map<string, string> {
  const epicOf = new Map<string, string>();
  let epic: string | null = null;
  let horizon: string | null = null;
  for (const item of items) {
    if (item.horizon !== horizon) [epic, horizon] = [null, item.horizon];
    if (item.kind === "epic") epic = item.id;
    else if (epic) epicOf.set(item.id, epic);
  }
  return epicOf;
}

/**
 * The merge that ended an issue's work: the latest merged pull request that cites it (research R2). An item the live
 * layer made done, whose row is not done yet, counts as merged at the document's time (research R5).
 */
export function mergeOf(dashboard: Dashboard, issue: number | null, liveDone: boolean): Merge | null {
  const found = issue === null ? undefined : dashboard.merged.find((entry) => entry.issue === issue);
  if (found) return { date: found.date, released_in: found.released_in ?? null };
  return liveDone ? { date: dashboard.generated.at, released_in: null } : null;
}

const UNSORTED = Number.MAX_SAFE_INTEGER;
const ISSUES_AFTER_ROWS = 1_000_000_000;

/**
 * Every card the board can show, in any column (data-model.md "Card"): the roadmap rows but epics, and the Bugs and
 * Tasks without a row; `hidden` counts the open deferred-findings Tasks, which get none (research R6).
 */
export function cardsOf(dashboard: Dashboard): { cards: Card[]; hidden: number } {
  const index = new Map(dashboard.items.map((item, n) => [item.id, n]));
  const byId = new Map(dashboard.items.map((item) => [item.id, item]));
  const epicOf = epicsOfRows(dashboard.items);
  const deferred = new Set(dashboard.github.deferred.map((entry) => entry.number));
  const rowIssues = new Set(dashboard.items.map((item) => item.issue).filter((issue) => issue !== null));
  const issues = new Map(dashboard.issues.map((issue) => [issue.number, issue]));
  const cards: Card[] = [];
  for (const item of dashboard.items) {
    if (item.kind === "epic") continue;
    const epic = epicOf.get(item.id) ?? null;
    const waits = item.after.flatMap((id) => {
      const before = byId.get(id);
      return before && before.state !== "done" ? [{ id, state: before.state }] : [];
    });
    cards.push({
      kind: "row",
      id: item.id,
      title: item.title,
      type: item.kind === "story" ? "User Story" : "Task",
      state: item.state,
      column: columnOf(item.state),
      epic,
      horizon: item.horizon,
      waits,
      merge: mergeOf(dashboard, item.issue, item.state === "done" && item.row_state !== "done"),
      order: [epic === null ? UNSORTED : (index.get(epic) ?? UNSORTED), index.get(item.id) ?? UNSORTED],
      item,
      issue: item.issue === null ? null : (issues.get(item.issue) ?? null),
    });
  }
  let hidden = 0;
  for (const issue of dashboard.issues) {
    if (!issue.type || !ISSUE_CARD_TYPES.includes(issue.type) || rowIssues.has(issue.number) || issue.state === null) continue;
    const open = issue.state !== "done" && issue.state !== "dropped";
    if (deferred.has(issue.number)) {
      if (open) hidden += 1;
      continue;
    }
    const epicRow = issue.epic?.id ? byId.get(issue.epic.id) : undefined;
    const epic = issue.epic ? (issue.epic.id ?? `#${issue.epic.issue}`) : null;
    cards.push({
      kind: "issue",
      id: `#${issue.number}`,
      title: issue.title,
      type: issue.type === "Bug" ? "Bug" : "Task",
      state: issue.state,
      column: columnOf(issue.state),
      epic,
      horizon: epicRow?.horizon ?? null,
      waits: [],
      merge: mergeOf(dashboard, issue.number, false),
      order: [epicRow ? (index.get(epicRow.id) ?? UNSORTED) : UNSORTED, ISSUES_AFTER_ROWS + issue.number],
      item: null,
      issue,
    });
  }
  return { cards, hidden };
}

/** The release tags with their dates, oldest first; none from an older collector. */
function tagsOf(dashboard: Dashboard): { tag: string; date: string }[] {
  return dashboard.release.tags ?? [];
}

/** The Done column's default period: since the latest release, or 30 days without a tag (research R4). */
export function defaultPeriod(dashboard: Dashboard): string {
  return tagsOf(dashboard).length > 0 ? SINCE_LATEST : "30";
}

/** Every period the Done column offers: since the latest release and each tag (newest first) when tagged, 7 and 30 days. */
export function periodsOf(dashboard: Dashboard): string[] {
  const tags = tagsOf(dashboard);
  return tags.length > 0 ? [SINCE_LATEST, ...tags.map((t) => t.tag).reverse(), ...DAY_PERIODS] : [...DAY_PERIODS];
}

/** The period to use: the chosen one when the document offers it, else the default (UX-FILTER-01). */
export function periodOf(dashboard: Dashboard, chosen: string): string {
  return periodsOf(dashboard).includes(chosen) ? chosen : defaultPeriod(dashboard);
}

const DAY = 86_400_000;

/** Whether a merge falls in a period (research R4); the day windows count back from the document's time. */
export function inPeriod(dashboard: Dashboard, merge: Merge | null, period: string): boolean {
  if (!merge) return false;
  if (period === "7" || period === "30") return Date.parse(merge.date) >= Date.parse(dashboard.generated.at) - Number(period) * DAY;
  if (merge.released_in === null) return true;
  if (period === SINCE_LATEST) return false;
  const tags = tagsOf(dashboard);
  const since = tags.findIndex((t) => t.tag === period);
  const released = tags.findIndex((t) => t.tag === merge.released_in);
  return since >= 0 && released > since;
}

/** Whether a list filter narrows: some values chosen, not all. */
function narrows(chosen: readonly string[], all: readonly string[]): boolean {
  return chosen.length > 0 && all.some((value) => !chosen.includes(value));
}

function matches(card: Card, search: BoardSearch): boolean {
  if (search.epic && search.epic !== (card.epic ?? NO_EPIC)) return false;
  if (narrows(search.horizon, BOARD_HORIZONS) && (card.horizon === null || !search.horizon.includes(card.horizon))) return false;
  return !narrows(search.type, CARD_TYPES) || search.type.includes(card.type);
}

function byOrder(a: Card, b: Card): number {
  return a.order[0] - b.order[0] || a.order[1] - b.order[1];
}

function byMergeNewest(a: Card, b: Card): number {
  return Date.parse(b.merge?.date ?? "") - Date.parse(a.merge?.date ?? "") || byOrder(a, b);
}

/** The board (spec 687 FR-001 to FR-006): the cards of each column after the filters and the Done period, sorted. */
export function boardOf(dashboard: Dashboard, search: BoardSearch): { columns: Record<Column, Card[]>; hidden: number; period: string } {
  const { cards, hidden } = cardsOf(dashboard);
  const period = periodOf(dashboard, search.done);
  const columns: Record<Column, Card[]> = { todo: [], defined: [], "in-progress": [], "in-review": [], done: [] };
  for (const card of cards) {
    if (!matches(card, search)) continue;
    if (card.column === "done" && !inPeriod(dashboard, card.merge, period)) continue;
    columns[card.column].push(card);
  }
  for (const column of COLUMNS) columns[column].sort(column === "done" ? byMergeNewest : byOrder);
  return { columns, hidden, period };
}

/** The epics the epic filter offers, in roadmap order. */
export function epicOptions(dashboard: Dashboard): Item[] {
  return dashboard.items.filter((item) => item.kind === "epic");
}

/** Overview's epic-state groups (research R9). */
export const EPIC_GROUPS = ["in-progress", "planned", "done", "all"] as const;
export type EpicGroup = (typeof EPIC_GROUPS)[number];

/** The group of an epic's computed state; deferred and dropped epics show only under All. */
export function epicGroupOf(state: string): Exclude<EpicGroup, "all"> | null {
  if (state === "in-progress" || state === "in-review") return "in-progress";
  if (state === "planned" || state === "ready" || state === "needs-clarification") return "planned";
  if (state === "done") return "done";
  return null;
}

/** An epic with its items and progress (data-model.md "Epic summary"). */
export interface EpicSummary {
  epic: Item;
  group: Exclude<EpicGroup, "all"> | null;
  items: Item[];
  /** Done items of the counted ones: without dropped and deferred items. */
  done: number;
  total: number;
}

/** Every epic with its items in roadmap order (spec 687 FR-009, FR-010). */
export function epicSummaries(dashboard: Dashboard): EpicSummary[] {
  const epicOf = epicsOfRows(dashboard.items);
  return epicOptions(dashboard).map((epic) => {
    const items = dashboard.items.filter((item) => epicOf.get(item.id) === epic.id);
    const counted = items.filter((item) => item.state !== "dropped" && item.state !== "deferred");
    return { epic, group: epicGroupOf(epic.state), items, done: counted.filter((item) => item.state === "done").length, total: counted.length };
  });
}

/** The epics of a group, in roadmap order. */
export function epicsIn(summaries: EpicSummary[], group: EpicGroup): EpicSummary[] {
  return group === "all" ? summaries : summaries.filter((summary) => summary.group === group);
}
