// The tracker's state rule, ported from scripts/item_state.py (spec 622, ADR-0117). The collector computes
// every state with the Python rule; the live layer recomputes them here from the live pull requests and
// claims, so Plan follows a refresh. There is no git history in the browser: a merged pull request is plain
// Done (Ready for Deployment and Done share Plan's Done column). Keep the two in step: the shared cases of
// src/test/item-state.cases.json run against both.

import { BRANCH_TYPES } from "./dashboard";

export const CLOSING = /\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s+#([1-9]\d*)\b/gi;
export const WORK_BRANCH = new RegExp(`^(?:${BRANCH_TYPES.join("|")})/([1-9]\\d*)-`);
export const INTAKE = "intake";

export type PhaseName = "done" | "ready-for-deployment" | "in-review" | "in-progress" | null;

/** The rule's result; a null name means the default applies (the row's state, `ready` for an issue). */
export interface Phase {
  name: PhaseName;
  resolution: string | null;
}

export const DEFAULT: Phase = { name: null, resolution: null };

const RESOLUTION: Record<string, string> = { completed: "Done", not_planned: "Won't Do", duplicate: "Duplicate" };

/** An issue as the rule reads it (GitHub's REST names). */
export interface IssueFacts {
  number: number;
  state: "open" | "closed";
  state_reason: string | null;
  assignees: string[];
  labels: string[];
}

/** A pull request as the rule reads it: its head branch, and the issues its body closes (or the body). */
export interface PullFacts {
  number: number;
  state: "open" | "closed";
  head: string | null;
  body?: string | null;
  closes?: number[];
  merged?: boolean;
}

export interface Facts {
  issues: Map<number, IssueFacts>;
  pullsOf: Map<number, PullFacts[]>;
  withBranch: Set<number>;
}

/** The issues a body names with a closing keyword, ascending and without repeats. */
export function closingIssues(body: string | null | undefined): number[] {
  const found = new Set<number>();
  for (const match of (body ?? "").matchAll(CLOSING)) found.add(Number(match[1]));
  return [...found].sort((a, b) => a - b);
}

/** The issues a pull request belongs to: its head `<type>/<N>-…` and its closing keywords. */
export function linked(pull: PullFacts): Set<number> {
  const numbers = new Set(pull.closes ?? closingIssues(pull.body));
  const head = WORK_BRANCH.exec(pull.head ?? "");
  if (head) numbers.add(Number(head[1]));
  return numbers;
}

export function claimed(issue: IssueFacts): boolean {
  return issue.assignees.length > 0 && !issue.labels.includes(INTAKE);
}

export function facts(issues: Iterable<IssueFacts>, pulls: Iterable<PullFacts>, branches: Iterable<string>): Facts {
  const pullsOf = new Map<number, PullFacts[]>();
  for (const pull of pulls) {
    for (const number of linked(pull)) pullsOf.set(number, [...(pullsOf.get(number) ?? []), pull]);
  }
  const withBranch = new Set<number>();
  for (const branch of branches) {
    const match = WORK_BRANCH.exec(branch);
    if (match) withBranch.add(Number(match[1]));
  }
  return { issues: new Map([...issues].map((issue) => [issue.number, issue])), pullsOf, withBranch };
}

/** Steps 2 and 3 for issue N, which the facts hold. */
export function ofIssue(f: Facts, number: number): Phase {
  const issue = f.issues.get(number);
  if (!issue) return DEFAULT;
  if (issue.state !== "closed") {
    if ((f.pullsOf.get(number) ?? []).some((pull) => pull.state === "open")) return { name: "in-review", resolution: null };
    if (f.withBranch.has(number) || claimed(issue)) return { name: "in-progress", resolution: null };
    return DEFAULT;
  }
  const reason = issue.state_reason || "completed";
  return { name: "done", resolution: RESOLUTION[reason] ?? "Done" };
}

/** Steps 1–4 for a roadmap row and its issue. */
export function ofRow(f: Facts, rowId: string, rowState: string, issue: number | null): Phase {
  if (rowState === "dropped") return { name: "done", resolution: "Won't Do" };
  if ((rowId.startsWith("T-") || rowId.startsWith("E")) && rowState === "done") return { name: "done", resolution: "Done" };
  if (issue !== null && f.issues.has(issue)) {
    const phase = ofIssue(f, issue);
    return phase.name === null && rowState === "done" ? { name: "in-progress", resolution: null } : phase;
  }
  return rowState === "done" ? { name: "done", resolution: "Done" } : DEFAULT;
}

/** Step 5: an Epic is done when every item of it is done. */
export function epicRollup(epic: Phase, items: Phase[], rowState: string): Phase {
  if (epic.name !== "done" && items.length > 0 && items.every((item) => item.name === "done")) return { name: "done", resolution: "Done" };
  if (rowState === "done" && items.some((item) => item.name === "ready-for-deployment")) return { name: "ready-for-deployment", resolution: null };
  return epic;
}

/** The board word of a phase: the row's vocabulary plus `in-review`; `fallback` when no rule applies. */
export function boardState(phase: Phase, fallback: string): string {
  if (phase.name === "done") return phase.resolution === "Won't Do" || phase.resolution === "Duplicate" ? "dropped" : "done";
  if (phase.name === "ready-for-deployment") return "done";
  return phase.name ?? fallback;
}

// --- the live layer (FR-54 as CR-031 amends it) ----------------------------------------------

/** An open issue as the live read gives it: its assignees, and whether it is an intake issue. */
export interface LiveIssue {
  number: number;
  assignees: string[];
  intake: boolean;
}

/** The live read of the open issues; `cut` when GitHub may have more than the page holds. */
export interface LiveIssues {
  open: LiveIssue[];
  cut: boolean;
}

const CLOSED_WORDS: Record<string, string> = { done: "completed", dropped: "not_planned" };

/**
 * The document's states recomputed with the live pull requests and claims (spec 622 data-model.md "Live overlay"):
 * the issue facts come from the snapshot (`done`/`dropped` closed, others open with the snapshot's claim), the live
 * open issues override them, and an issue the snapshot shows open but an uncut live list lacks is closed. The
 * branches stay the snapshot's. Items, issues and their claims and pull requests follow; nothing else changes.
 */
export function restate<D extends RestateDocument>(base: D, pulls: readonly { number: number; branch: string | null; closes: number[] }[], live: LiveIssues | null): D {
  const liveOpen = new Map((live?.open ?? []).map((issue) => [issue.number, issue]));
  const issues: IssueFacts[] = [];
  const branches: string[] = [];
  for (const entry of base.issues) {
    if (entry.signals.branch) branches.push(entry.signals.branch);
    const now = liveOpen.get(entry.number);
    if (now) {
      issues.push({ number: entry.number, state: "open", state_reason: null, assignees: now.assignees, labels: now.intake ? [INTAKE] : [] });
    } else if (entry.state !== null && entry.state in CLOSED_WORDS) {
      issues.push({ number: entry.number, state: "closed", state_reason: CLOSED_WORDS[entry.state] ?? null, assignees: [], labels: [] });
    } else if (entry.state !== null) {
      const gone = live !== null && !live.cut; // open in the snapshot, closed since: Done until the next snapshot
      issues.push({ number: entry.number, state: gone ? "closed" : "open", state_reason: gone ? "completed" : null, assignees: gone ? [] : entry.signals.claim, labels: [] });
    }
  }
  const f = facts(
    issues,
    pulls.map((pull) => ({ number: pull.number, state: "open" as const, head: pull.branch, closes: pull.closes })),
    branches,
  );
  const phases = new Map<string, Phase>();
  const epicOf = new Map<string, string>();
  let epic: string | null = null;
  let horizon: string | null = null;
  for (const item of base.items) {
    if (item.horizon !== horizon) [epic, horizon] = [null, item.horizon];
    if (item.kind === "epic") epic = item.id;
    else if (epic) epicOf.set(item.id, epic);
    phases.set(item.id, ofRow(f, item.id, item.row_state, item.issue));
  }
  const items = base.items.map((item) => {
    let phase = phases.get(item.id) ?? DEFAULT;
    if (item.kind === "epic") phase = epicRollup(phase, [...epicOf].filter(([, e]) => e === item.id).map(([id]) => phases.get(id) ?? DEFAULT), item.row_state);
    return { ...item, state: boardState(phase, item.row_state) };
  });
  const restated = base.issues.map((entry) => {
    const known = f.issues.get(entry.number);
    const now = liveOpen.get(entry.number);
    return {
      ...entry,
      state: known && !known.labels.includes(INTAKE) && entry.state !== null ? boardState(ofIssue(f, entry.number), "ready") : entry.state,
      signals: {
        ...entry.signals,
        claim: now ? (now.intake ? [] : now.assignees) : known?.state === "closed" ? [] : entry.signals.claim,
        pull_requests: (f.pullsOf.get(entry.number) ?? []).map((pull) => pull.number).sort((a, b) => a - b),
      },
    };
  });
  return { ...base, items, issues: restated };
}

/** What `restate` reads of the document (the snapshot's shape). */
export interface RestateDocument {
  items: readonly { id: string; kind: string; horizon: string; issue: number | null; state: string; row_state: string }[];
  issues: readonly { number: number; state: string | null; signals: { claim: string[]; branch: string | null; pull_requests: number[]; stale_claim: boolean; session: "running" | null } }[];
}
