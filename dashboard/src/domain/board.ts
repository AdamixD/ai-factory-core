// Plan's board and Overview's epics (spec 687): every open item by its computed state (ADR-0117), whatever its
// roadmap horizon, with the epic, horizon and type filters, the Done column's period and what each card waits for.
// Pure functions over the (restated) document; the pages only render them.

import { type Dashboard, epicsOfRows, type Horizon, type Issue, ISSUE_CARD_TYPES, type Item } from "./dashboard";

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

/** The state a column stands for: a card whose state differs names its own (`needs-clarification` under To do). */
export const COLUMN_STATE: Record<Column, string> = { todo: "planned", defined: "ready", "in-progress": "in-progress", "in-review": "in-review", done: "done" };

/** The columns of the cards that have not started: only they wait for their `after:` items (AC US4). */
const NOT_STARTED: readonly Column[] = ["todo", "defined"];

/** The horizons the board filters by: the open sections of the roadmap. */
export const BOARD_HORIZONS = ["Now", "Next", "Later"] as const satisfies readonly Horizon[];

/** The card types the board filters by. */
export const CARD_TYPES = ["User Story", "Task", "Bug"] as const;
export type CardType = (typeof CARD_TYPES)[number];

/** The epic filter's value for cards without an epic. */
export const NO_EPIC = "none";

/**
 * The title prefix of a deferred-findings Task (`DEFERRED_PREFIX` of scripts/ci/check_consistency.py): `github.deferred` lists the
 * open ones only, and a closed one cited by a merged pull request must not reach Done either (spec 687 R6).
 */
export const DEFERRED_PREFIX = "Deferred review findings of";

/** The Done column's periods besides the release tags (spec 687 FR-006). */
export const DAY_PERIODS = ["7", "30"] as const;
export const SINCE_LATEST = "release";

/** Whether a period counts days back from the document's time. */
export function isDayPeriod(period: string): period is (typeof DAY_PERIODS)[number] {
  return (DAY_PERIODS as readonly string[]).includes(period);
}

/**
 * Plan's URL state (data-model.md "Board search"): the epics, horizons and types chosen (none chosen: no filter) and
 * the Done column's period (`""`: its default). Values the document does not know are dropped (UX-FILTER-01).
 */
export interface BoardSearch extends Record<string, unknown> {
  epic: string[];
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
export interface BoardCard {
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
  /** The `after:` items that are not done, with their states, while the card has not started (research R8). */
  waits: { id: string; state: string }[];
  merge: Merge | null;
  /** Sort key: the epic's roadmap index, then the row's index (rowless issues after their epic's rows, by number). */
  order: [number, number];
  item: Item | null;
  issue: Issue | null;
}

/**
 * The merge that ended an issue's work (research R2, R5): an issue the live layer saw closed since the snapshot
 * counts as merged at the document's time; otherwise the latest merged pull request that cites it, or none.
 */
export function mergeOf(dashboard: Dashboard, issue: number | null): Merge | null {
  if (issue === null) return null;
  if (dashboard.issues.some((entry) => entry.number === issue && entry.closed_live)) return { date: dashboard.generated.at, released_in: null };
  const found = dashboard.merged.find((entry) => entry.issue === issue);
  return found ? { date: found.date, released_in: found.released_in ?? null } : null;
}

const UNSORTED = Number.MAX_SAFE_INTEGER;
const ISSUES_AFTER_ROWS = 1_000_000_000;

/**
 * Every card the board can show, in any column (data-model.md "Card"): the roadmap rows but epics, and the Bugs and
 * Tasks without a row; `hidden` counts the open deferred-findings Tasks, which get none (research R6).
 */
export function cardsOf(dashboard: Dashboard): { cards: BoardCard[]; hidden: number } {
  const index = new Map(dashboard.items.map((item, n) => [item.id, n]));
  const byId = new Map(dashboard.items.map((item) => [item.id, item]));
  const epicOf = epicsOfRows(dashboard.items);
  const deferred = new Set(dashboard.github.deferred.map((entry) => entry.number));
  const rowIssues = new Set(dashboard.items.map((item) => item.issue).filter((issue) => issue !== null));
  const issues = new Map(dashboard.issues.map((issue) => [issue.number, issue]));
  const cards: BoardCard[] = [];
  for (const item of dashboard.items) {
    if (item.kind === "epic") continue;
    const epic = epicOf.get(item.id) ?? null;
    const column = columnOf(item.state);
    const waits = NOT_STARTED.includes(column)
      ? item.after.flatMap((id) => {
          const before = byId.get(id);
          return before && before.state !== "done" ? [{ id, state: before.state }] : [];
        })
      : [];
    cards.push({
      kind: "row",
      id: item.id,
      title: item.title,
      type: item.kind === "story" ? "User Story" : "Task",
      state: item.state,
      column,
      epic,
      horizon: item.horizon,
      waits,
      merge: mergeOf(dashboard, item.issue),
      order: [epic === null ? UNSORTED : (index.get(epic) ?? UNSORTED), index.get(item.id) ?? UNSORTED],
      item,
      issue: item.issue === null ? null : (issues.get(item.issue) ?? null),
    });
  }
  let hidden = 0;
  for (const issue of dashboard.issues) {
    if (!issue.type || !ISSUE_CARD_TYPES.includes(issue.type) || rowIssues.has(issue.number) || issue.state === null) continue;
    if (deferred.has(issue.number) || issue.title.startsWith(DEFERRED_PREFIX)) {
      if (issue.state !== "done" && issue.state !== "dropped") hidden += 1;
      continue;
    }
    const epicRow = issue.epic?.id ? byId.get(issue.epic.id) : undefined;
    cards.push({
      kind: "issue",
      id: `#${issue.number}`,
      title: issue.title,
      type: issue.type === "Bug" ? "Bug" : "Task",
      state: issue.state,
      column: columnOf(issue.state),
      epic: issue.epic ? (issue.epic.id ?? `#${issue.epic.issue}`) : null,
      horizon: epicRow?.horizon ?? null,
      waits: [],
      merge: mergeOf(dashboard, issue.number),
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

/** Every period the Done column offers: since the latest release and each tag (newest first) when tagged, then the day periods. */
export function periodsOf(dashboard: Dashboard): string[] {
  const tags = tagsOf(dashboard);
  return tags.length > 0 ? [SINCE_LATEST, ...tags.map((t) => t.tag).reverse(), ...DAY_PERIODS] : [...DAY_PERIODS];
}

/** The period to use: the chosen one when the document offers it, else the default (UX-FILTER-01). */
export function periodOf(dashboard: Dashboard, chosen: string): string {
  return periodsOf(dashboard).includes(chosen) ? chosen : defaultPeriod(dashboard);
}

const DAY = 86_400_000;

/** Whether a merge falls in a period (research R4); the day periods count back from the document's time. */
export function inPeriod(dashboard: Dashboard, merge: Merge | null, period: string): boolean {
  if (!merge) return false;
  if (isDayPeriod(period)) return Date.parse(merge.date) >= Date.parse(dashboard.generated.at) - Number(period) * DAY;
  if (merge.released_in === null) return true;
  if (period === SINCE_LATEST) return false;
  const tags = tagsOf(dashboard);
  const since = tags.findIndex((t) => t.tag === period);
  const released = tags.findIndex((t) => t.tag === merge.released_in);
  return since >= 0 && released > since;
}

/** The epics the epic filter offers, in roadmap order. */
export function epicOptions(dashboard: Dashboard): Item[] {
  return dashboard.items.filter((item) => item.kind === "epic");
}

/**
 * The epic filter's values: the roadmap's epics, then the epic issues without a row that own a card (`#N`), then
 * `none`; each with its title (empty for `none`).
 */
export function epicChoices(dashboard: Dashboard): { value: string; title: string }[] {
  const rows = epicOptions(dashboard).map((epic) => ({ value: epic.id, title: epic.title }));
  const known = new Set(rows.map((row) => row.value));
  const titles = new Map(dashboard.issues.map((issue) => [`#${issue.number}`, issue.title]));
  const rowless = [...new Set(cardsOf(dashboard).cards.map((card) => card.epic).filter((epic): epic is string => epic !== null && !known.has(epic)))]
    .sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)))
    .map((value) => ({ value, title: titles.get(value) ?? "" }));
  return [...rows, ...rowless, { value: NO_EPIC, title: "" }];
}

/** The search with the values the document does not know dropped and the period resolved (UX-FILTER-01). */
export function knownSearch(dashboard: Dashboard, search: BoardSearch): BoardSearch {
  const epics = new Set(epicChoices(dashboard).map((choice) => choice.value));
  return { ...search, epic: search.epic.filter((value) => epics.has(value)), done: periodOf(dashboard, search.done) };
}

/** Whether the epic, horizon or type filter narrows the board (the period does not: it only bounds Done). */
export function filtersActive(search: BoardSearch): boolean {
  return search.epic.length > 0 || search.horizon.length > 0 || search.type.length > 0;
}

function matches(card: BoardCard, search: BoardSearch): boolean {
  if (search.epic.length > 0 && !search.epic.includes(card.epic ?? NO_EPIC)) return false;
  if (search.horizon.length > 0 && (card.horizon === null || !search.horizon.includes(card.horizon))) return false;
  return search.type.length === 0 || search.type.includes(card.type);
}

/**
 * The cards each filter value would leave under the other filters and the period (the counts of the faceted filters,
 * UX-FILTER-02): by epic (`none` without one), horizon and type.
 */
export function facetCounts(dashboard: Dashboard, chosen: BoardSearch): { epic: Map<string, number>; horizon: Map<string, number>; type: Map<string, number> } {
  const search = knownSearch(dashboard, chosen);
  const shown = cardsOf(dashboard).cards.filter((card) => card.column !== "done" || inPeriod(dashboard, card.merge, search.done));
  const count = (facet: "epic" | "horizon" | "type", key: (card: BoardCard) => string | null) => {
    const counts = new Map<string, number>();
    for (const card of shown) {
      const value = key(card);
      if (value !== null && matches(card, { ...search, [facet]: [] })) counts.set(value, (counts.get(value) ?? 0) + 1);
    }
    return counts;
  };
  return { epic: count("epic", (card) => card.epic ?? NO_EPIC), horizon: count("horizon", (card) => card.horizon), type: count("type", (card) => card.type) };
}

function byOrder(a: BoardCard, b: BoardCard): number {
  return a.order[0] - b.order[0] || a.order[1] - b.order[1];
}

function byMergeNewest(a: BoardCard, b: BoardCard): number {
  return Date.parse(b.merge?.date ?? "") - Date.parse(a.merge?.date ?? "") || byOrder(a, b);
}

/**
 * The board (spec 687 FR-001 to FR-006): the cards of each column after the filters and the Done period, sorted, and
 * the search as applied (unknown values dropped, the period resolved).
 */
export function boardOf(dashboard: Dashboard, chosen: BoardSearch): { columns: Record<Column, BoardCard[]>; hidden: number; search: BoardSearch } {
  const search = knownSearch(dashboard, chosen);
  const { cards, hidden } = cardsOf(dashboard);
  const columns: Record<Column, BoardCard[]> = { todo: [], defined: [], "in-progress": [], "in-review": [], done: [] };
  for (const card of cards) {
    if (!matches(card, search)) continue;
    if (card.column === "done" && !inPeriod(dashboard, card.merge, search.done)) continue;
    columns[card.column].push(card);
  }
  for (const column of COLUMNS) columns[column].sort(column === "done" ? byMergeNewest : byOrder);
  return { columns, hidden, search };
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
