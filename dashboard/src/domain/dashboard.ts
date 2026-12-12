// The dashboard contract `dashboard.json`, schema 2 (ai-factory-core ADR-0062, ADR-0097, FR-33, FR-34, FR-37):
// written by scripts/factory_dashboard.py, described by dashboard/dashboard.schema.json. These
// types follow the schema; scripts/check-contract.mjs validates a real document against it.

export const SCHEMA = 2;

export const HORIZONS = ["Now", "Next", "Later", "Done"] as const;
export type Horizon = (typeof HORIZONS)[number];
export type Checks = "success" | "failure" | "pending" | "none";

export interface Step {
  run: string;
  why: string;
}

export interface Gate {
  id: string;
  blocks: string;
  reason: string;
}

/** The `factory_status.py --json` document (its own schema 3); the fields the dashboard reads. */
export interface Status {
  schema: 3;
  step: string;
  next: Step[];
  gates: Gate[];
  branch: {
    name: string | null;
    head: string | null;
    type: string | null;
    issue: number | null;
    path: "full" | "lean" | null;
    base: string | null;
    changed: number | null;
    uncommitted: number;
  };
  feature: {
    directory: string;
    artefacts: { spec: boolean; plan: boolean; tasks: boolean; review: boolean };
    tasks: { done: number; total: number };
    review: { round: number | null; covers_head: boolean; blocking: string[] } | null;
  } | null;
  github: {
    available: boolean;
    reason: string | null;
    pull_request: { number: number; state: string; checks: string } | null;
  };
  roadmap: { epic: { id: string; issue: number | null; state: string } | null; ready: { id: string; issue: number | null }[] };
}

export interface Item {
  id: string;
  title: string;
  kind: "epic" | "story" | "task";
  horizon: Horizon;
  /** The computed state by the tracker's rule (spec 622, ADR-0117): the row's vocabulary plus `in-review`. */
  state: string;
  /** The State cell of the roadmap row. */
  row_state: string;
  fr: string[];
  after: string[];
  issue: number | null;
  notes: string;
  cites: string[];
  pull_requests: number[];
}

/** The kinds of a register row's relations (spec 576 data-model.md), in the order the contract lists them. */
export const RELATION_KINDS = [
  "replaced-by",
  "replaces",
  "change",
  "adr",
  "requirement",
  "item",
  "issue",
  "withdrawn",
  "supersedes",
  "superseded-by",
  "refines",
  "refined-by",
] as const;
export type RelationKind = (typeof RELATION_KINDS)[number];

/** A typed link of a register row: an ID, `#N` for an issue, or null for `withdrawn`. */
export interface Relation {
  kind: RelationKind;
  target: string | null;
}

export interface Requirement {
  id: string;
  kind: "FR" | "NFR";
  title: string;
  priority: string;
  phase: string;
  /** The status word (`deprecated`, not `deprecated (→ ID)`); the raw cell when it is no allowed form. */
  status: string;
  /** The requirement that replaces a `deprecated (→ ID)` row. */
  replaced_by: string | null;
  /** The raw Source cell. */
  source: string;
  relations: Relation[];
  cites: string[];
}

export interface Adr {
  id: string;
  title: string;
  status: string | null;
  date: string | null;
  path: string;
  relations: Relation[];
  cites: string[];
}

export interface ChangeRequest {
  id: string;
  title: string;
  type: string;
  requirements: string[];
  issue: number | null;
  status: string;
  relations: Relation[];
  cites: string[];
}

/** A technical round's kind (ADR-0071); "technical" when the review gate rejects the `Kind:` line's form. */
export type RoundKind = "ci" | "base merge" | "technical";

export interface ReviewRound {
  /** The heading number in review.md, technical rounds included. */
  number: number;
  sha: string;
  date: string;
  verdict: string | null;
  axes: string[];
  findings: { P0: number; P1: number; P2: number; P3: number };
  // spec 565: always written by the contract script; optional so a document written before reads them as null
  /** The round's number among the review rounds; null for a technical round. */
  review?: number | null;
  /** null for a review round. */
  kind?: RoundKind | null;
  /** A technical round's reason, verbatim. */
  reason?: string | null;
  /** The text after `Scope:`, verbatim. */
  scope?: string | null;
  /** The text after `Escalated:`, verbatim in the maintainer's language (ADR-0037). */
  escalated?: string | null;
}

export interface Spec {
  directory: string;
  title: string;
  issue: number | null;
  pull_request: number | null;
  artefacts: { spec: boolean; plan: boolean; tasks: boolean; review: boolean };
  tasks: { done: number; total: number };
  review: ReviewRound[];
  cites: string[];
}

export interface Change {
  sha: string;
  date: string;
  subject: string;
  type: string | null;
  issue: number | null;
  pull_request: number | null;
}

/** A release tag and the UTC date of the commit it names (spec 687). */
export interface ReleaseTag {
  tag: string;
  date: string;
}

export interface PullRequest {
  number: number;
  title: string;
  url: string | null;
  author: string | null;
  branch: string | null;
  draft: boolean;
  created_at: string | null;
  updated_at: string | null;
  issue: number | null;
  item: string | null;
  checks: Checks;
  review: { verdict: string | null; gate: string | null; round: number | null } | null;
  files: string[];
  spec: string | null;
  specs: string[];
  artefacts: { spec: boolean; plan: boolean; tasks: boolean; review: boolean } | null;
  path: "full" | "lean";
  /** The issues its body names with a closing keyword (spec 622). */
  closes: number[];
}

/** An item or an epic (spec 620): its roadmap ID when it has a row, and its issue. */
export interface OwnerRef {
  id: string | null;
  issue: number;
}

/** An issue the document knows, with the item and the epic that own it (spec 620). */
export interface Issue {
  number: number;
  title: string;
  type: string | null;
  parent: number | null;
  item: OwnerRef;
  epic: OwnerRef | null;
  /** The issue's computed state as an item of its own (spec 622); null for an intake issue or without GitHub. */
  state: string | null;
  signals: Signals;
}

/** Why an issue is in its state (spec 622 data-model.md). */
export interface Signals {
  claim: string[];
  branch: string | null;
  pull_requests: number[];
  stale_claim: boolean;
  session: "running" | null;
}

/** The findings per severity of a deferred-findings issue, read from its body's table (spec 643, ADR-0115). */
export interface SeverityCounts {
  P0: number;
  P1: number;
  P2: number;
  P3: number;
}

export interface IssueRef {
  number: number;
  title: string;
  url: string | null;
  /** On `github.deferred` entries only; absent in a document of an older collector (read as `null`). */
  findings?: SeverityCounts | null;
}

/** The open pull requests and issues GitHub has past the shown limits, and the pull requests whose files are not all listed (spec 601). */
export interface GitHubCut {
  pull_requests: boolean;
  issues: boolean;
  files: number[];
}

/** The open pull requests the document and the live layer show at most (`PR_LIMIT`), and the open issues the document reads (`ISSUE_LIMIT`). */
export const OPEN_PULL_REQUESTS_SHOWN = 100;
export const OPEN_ISSUES_READ = 200;

export interface Collision {
  kind: "conflict" | "union" | "same-item";
  pull_requests: [number, number];
  files: string[];
  union_files: string[];
  specs: string[];
  issue: number | null;
  item: string | null;
}

// --- delivery metrics (FR-37, ADR-0097; spec 237 data-model.md) -----------------------------

export const WINDOW_IDS = ["release", "1", "7", "30", "90"] as const;
export type WindowId = (typeof WINDOW_IDS)[number];
export const USAGE_STEPS = ["specify", "clarify", "plan", "tasks", "analyze", "implement", "review"] as const;
export type UsageStepName = (typeof USAGE_STEPS)[number];

export interface DeliverySource {
  available: boolean;
  reason: string | null;
}

export interface UsageTool {
  tool: string;
  status: string;
  models: string[];
  tokens: number | null;
  requests: number | null;
  active_seconds: number | null;
  waiting_seconds: number | null;
  unattributed_seconds: number | null;
  input_tokens: number | null;
  output_tokens: number | null;
  cache_read_tokens: number | null;
  cache_write_tokens: number | null;
  cost: Cost;
}

/**
 * A cost in USD at list prices (spec 524, ADR-0106): `low` and `high` are equal when exact; both are
 * null exactly when `reason` says why the cost is unknown. `as_of` is the earliest date of the rates used.
 */
export interface Cost {
  low: number | null;
  high: number | null;
  as_of: string | null;
  reason: string | null;
}

/** A known cost range in USD. */
export interface CostRange {
  low: number;
  high: number;
}

/** The cost of a window: over its merged pull requests with a known cost (`n`), and how many have none. */
export interface WindowCost {
  total: CostRange | null;
  median: CostRange | null;
  n: number | null;
  without: number | null;
  reason: string | null;
}

/** The price table the costs come from: whether it was read, and its earliest date. */
export interface Prices {
  available: boolean;
  reason: string | null;
  as_of: string | null;
}

export interface UsageStep {
  step: UsageStepName;
  at: string | null;
  source: string | null;
  seconds: number | null;
}

/** The usage of a pull request: its execution record, its `Usage:` line, or "no data" with the reason. */
export interface Usage {
  source: "record" | "line" | null;
  reason: string | null;
  head: string | null;
  measured_at: string | null;
  tools: UsageTool[];
  steps: UsageStep[] | null;
  /** The pull request's total: unknown when a measured tool's cost is unknown. */
  cost: Cost;
}

export interface FactReview {
  source: "record" | "line" | "comment" | null;
  rounds: ReviewRound[];
  last: { round: number; verdict: string | null } | null;
  first_pass: boolean | null;
  findings: { P0: number; P1: number; P2: number; P3: number } | null;
}

/** One open or merged pull request of the integration branch (the execution card's data). */
export interface Fact {
  number: number;
  state: "merged" | "open";
  title: string;
  type: string | null;
  issue: number | null;
  item: string | null;
  path: "full" | "lean" | null;
  spec: string | null;
  merge_sha: string | null;
  times: { issue_opened: string | null; first_commit: string | null; opened: string | null; merged: string | null };
  size: { files: number; additions: number; deletions: number } | null;
  tasks: { done: number; total: number } | null;
  review: FactReview;
  failed_runs: number | null;
  usage: Usage;
}

/** A median with its sample size; `n` is null when the source is unavailable (`reason`). */
export interface Timed {
  median: number | null;
  n: number | null;
  reason: string | null;
}

/** The measures a window and its previous window share (ADR-0097). */
export interface WindowMeasures {
  merges: number | null;
  releases: number | null;
  lead_time: Timed;
  restore: Timed;
  change_failure: { bugs: number | null; features: number | null; reason: string | null };
  review: {
    first_pass: { passed: number; n: number } | null;
    rounds: { total: number; n: number } | null;
    findings: { P0: number; P1: number; n: number } | null;
  };
}

/** The window of the same length right before a window, (start − seconds, start] (spec 643, ADR-0115). */
export interface PreviousWindow extends WindowMeasures {
  start: string;
  end: string;
  seconds: number;
}

export interface Window extends WindowMeasures {
  id: WindowId;
  start: string | null;
  end: string;
  seconds: number | null;
  release: { tag: string; date: string } | null;
  cost: WindowCost;
  /** `null` without a start; absent in a document of an older collector (read as `null`). */
  previous?: PreviousWindow | null;
}

export interface Delivery {
  sources: {
    pull_requests: DeliverySource & { truncated: boolean };
    issues: DeliverySource & { typed: boolean };
    runs: DeliverySource & { oldest: string | null };
  };
  prices: Prices;
  pull_requests: Fact[];
  windows: Window[];
}

/** A Jira ticket of an item or an issue, as the bot last registered it (spec 621); `state` is not shown. */
export interface Ticket {
  key: string;
  state: string | null;
}

/**
 * The external tracker (spec 621, ADR-0116): the Jira site and project of the profile and the keys of the
 * bot's latest report by the dashboard's labels (`T-96`, `E9`, `#619`); `available` false with the reason
 * when they could not be read.
 */
export interface Tracker {
  kind: "jira";
  site: string;
  project: string;
  available: boolean;
  reason: string | null;
  run: { number: number | null; url: string | null; updated: string | null } | null;
  tickets: Record<string, Ticket>;
}

export interface Dashboard {
  schema: 2;
  generated: { at: string; mode: "local" | "snapshot"; head: string | null; branch: string | null };
  repository: { name: string | null; kind: "core" | "product"; url: string | null; visibility: string | null };
  status: Status;
  stage: { current: string | null; stages: string[]; gate: string | null; done_when: string | null; reason: string | null };
  items: Item[];
  /** Every issue the document knows with its owner (spec 620): the open ones, those of the rows and pull requests, and their parents. */
  issues: Issue[];
  requirements: Requirement[];
  adrs: Adr[];
  changes: ChangeRequest[];
  specs: Spec[];
  /** `released_in`: the oldest release tag that contains the merge, by containment (spec 687); absent from an older collector. */
  merged: (Change & { files: string[]; released_in?: string | null })[];
  /**
   * `since`: the newest changes since `latest` (at most 1,000; 100 without a tag); `since_total`: all of them;
   * `tags`: every release tag with its date, oldest first (spec 687; absent from an older collector).
   */
  release: { latest: { tag: string; date: string; sha: string } | null; since: Change[]; since_total: number; tags?: ReleaseTag[] };
  /** `truncated`: some list in `cut` is incomplete (spec 601). */
  github: { available: boolean; reason: string | null; truncated: boolean; cut: GitHubCut; pull_requests: PullRequest[]; deferred: IssueRef[]; bugs: IssueRef[] };
  collisions: Collision[];
  graph: { nodes: GraphNode[]; edges: GraphEdge[] };
  delivery: Delivery;
  /** null while the profile's external tracker is not Jira (spec 621). */
  tracker: Tracker | null;
}

/** The node types of the knowledge graph (FR-34, ADR-0062). */
export const NODE_TYPES = ["requirement", "change", "adr", "item", "issue", "spec", "pull-request", "file"] as const;
export type NodeType = (typeof NODE_TYPES)[number];
export type EdgeKind = "cites" | "after" | "issue" | "pull-request" | "file";

export interface GraphNode {
  id: string;
  type: NodeType;
  label: string;
  title: string | null;
  status: string | null;
  horizons: Horizon[];
  path: string | null;
  url: string | null;
}

export interface GraphEdge {
  kind: EdgeKind;
  source: string;
  target: string;
}

// --- rules the views share ---------------------------------------------------

/** The Spec Kit steps of a branch, in order (ADR-0062 "My branch"). */
export const SPEC_KIT_STEPS = ["specify", "clarify", "plan", "tasks", "implement", "review", "merge"] as const;
export type SpecKitStep = (typeof SPEC_KIT_STEPS)[number];

/**
 * Where the router's step (`factory_status.py` `step`) sits among the Spec Kit steps: the index of
 * the current step, `done` after the merge, or null when the branch is not a feature on the full
 * path (develop, a spike, the lean path, no base).
 */
export function specKitPosition(step: string): { index: number; done: boolean } | null {
  const at: Record<string, number> = {
    specify: 0,
    "clarify-plan": 1,
    tasks: 3,
    "analyze-implement": 4,
    implement: 4,
    review: 5,
    pr: 6,
    "hotfix-develop": 6, // a reviewed hotfix: its pull request into develop, then into main (ADR-0065)
    "hotfix-main": 6,
    ci: 6,
    merge: 6,
  };
  if (step === "done") return { index: SPEC_KIT_STEPS.length, done: true };
  return step in at ? { index: at[step] ?? 0, done: false } : null;
}

// --- the CI state of a pull request's head (US-41, ADR-0084) -------------------------------

/**
 * Conclusions that fail a head, and those that pass it: `FAILED` and `PASSED` of
 * scripts/factory_status.py (parity.rules.test.ts compares them).
 */
export const FAILED: readonly string[] = ["FAILURE", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "ERROR"];
export const PASSED: readonly string[] = ["SUCCESS", "NEUTRAL", "SKIPPED"];

/** A check run of a head (GitHub REST `check-runs`): `status` and, once completed, `conclusion`. */
export interface CheckRun {
  status: string;
  conclusion: string | null;
}

/** A commit status of a head (GitHub REST combined `status`, the latest per context). */
export interface CommitStatus {
  state: string;
}

function results(runs: readonly CheckRun[], statuses: readonly CommitStatus[]): [string, string][] {
  return [
    ...runs.map((run): [string, string] => [(run.status || "completed").toUpperCase(), (run.conclusion ?? "").toUpperCase()]),
    ...statuses.map((status): [string, string] => ["COMPLETED", (status.state || "").toUpperCase()]),
  ];
}

/**
 * The CI state of a head from its check runs and commit statuses: the rule of `checks()` in
 * scripts/factory_status.py, which the snapshot applies to `statusCheckRollup`. A failure
 * anywhere fails the head; it passes when everything finished with a passing result; without
 * checks it is `none`; otherwise `pending`.
 */
export function checksOf(runs: readonly CheckRun[], statuses: readonly CommitStatus[]): Checks {
  const all = results(runs, statuses);
  if (all.length === 0) return "none";
  if (all.some(([, conclusion]) => FAILED.includes(conclusion))) return "failure";
  if (all.every(([status, conclusion]) => status === "COMPLETED" && PASSED.includes(conclusion))) return "success";
  return "pending";
}

/**
 * Whether the CI state of a head can no longer change by itself: it has checks and every check
 * run completed and no commit status is pending. A re-run on the same head is not seen (ADR-0084).
 */
export function isFinal(runs: readonly CheckRun[], statuses: readonly CommitStatus[]): boolean {
  const all = results(runs, statuses);
  return all.length > 0 && all.every(([status, conclusion]) => status === "COMPLETED" && conclusion !== "PENDING" && conclusion !== "");
}

/**
 * A work branch `<type>/<issue>-<slug>`: `BRANCH_TYPES`, `SEGMENT` and `BRANCH` of
 * scripts/ci/process_rules.py (GR-GIT-003; parity.rules.test.ts compares them).
 */
export const BRANCH_TYPES: readonly string[] = ["feat", "fix", "chore", "docs", "refactor", "spike", "hotfix", "sync"];
export const SEGMENT = String.raw`(?:[a-z0-9]+|v?[0-9]+(?:\.[0-9]+)+)`;
export const BRANCH = new RegExp(String.raw`^(${BRANCH_TYPES.join("|")})/([1-9][0-9]*)-(${SEGMENT}(?:-${SEGMENT})*)$`);

/** The issue a work branch names, or null. */
export function issueOfBranch(branch: string | null): number | null {
  const match = BRANCH.exec(branch ?? "");
  return match ? Number(match[2]) : null;
}

/** The board columns of the plan; other states sit in the nearest column with a badge (grilling of #200, spec 622). */
export const BOARD = ["planned", "ready", "in-progress", "in-review", "done"] as const;
export type BoardColumn = (typeof BOARD)[number];

export function boardColumn(state: string): BoardColumn {
  if (state === "needs-clarification" || state === "deferred") return "planned";
  if (state === "dropped") return "done";
  return (BOARD as readonly string[]).includes(state) ? (state as BoardColumn) : "planned";
}

/** The items of a horizon, without the epics (the epic heads the board). */
export function boardItems(items: Item[], horizons: Horizon[]): Record<BoardColumn, Item[]> {
  const columns: Record<BoardColumn, Item[]> = { planned: [], ready: [], "in-progress": [], "in-review": [], done: [] };
  for (const item of items) {
    if (item.kind === "epic" || !horizons.includes(item.horizon)) continue;
    columns[boardColumn(item.state)].push(item);
  }
  return columns;
}

/** The current epic: the first epic of Now (af-roadmap format). */
export function currentEpic(items: Item[]): Item | undefined {
  return items.find((item) => item.kind === "epic" && item.horizon === "Now");
}

/** The current epics (spec 622 FR-008): every epic in progress, in roadmap order; else the first epic of Now. */
export function currentEpics(items: Item[]): Item[] {
  const going = items.filter((item) => item.kind === "epic" && item.state === "in-progress");
  if (going.length > 0) return going;
  const first = currentEpic(items);
  return first ? [first] : [];
}

/** The issue types that get a card of their own on Plan when no roadmap row names them (spec 622 FR-007). */
export const ISSUE_CARD_TYPES: readonly string[] = ["Bug", "Task"];

/**
 * The open Bugs and Tasks without a roadmap row, each in the horizon of its epic's row, else Now (spec 622
 * data-model.md "Plan cards"); closed and intake issues (state null) and other types get none.
 */
export function issueCards(dashboard: Dashboard, horizons: Horizon[]): Record<BoardColumn, Issue[]> {
  const columns: Record<BoardColumn, Issue[]> = { planned: [], ready: [], "in-progress": [], "in-review": [], done: [] };
  const rowIssues = new Set(dashboard.items.map((item) => item.issue).filter((issue) => issue !== null));
  const horizonOf = new Map(dashboard.items.map((item) => [item.id, item.horizon]));
  for (const issue of dashboard.issues) {
    if (!issue.type || !ISSUE_CARD_TYPES.includes(issue.type) || rowIssues.has(issue.number)) continue;
    if (issue.state === null || issue.state === "done" || issue.state === "dropped") continue;
    const horizon = (issue.epic?.id ? horizonOf.get(issue.epic.id) : undefined) ?? "Now";
    if (horizons.includes(horizon)) columns[boardColumn(issue.state)].push(issue);
  }
  return columns;
}

/** Progress of the current stage: the Now items that are not epics, dropped or deferred. */
export function stageProgress(items: Item[]): { done: number; total: number } {
  const counted = items.filter((item) => item.horizon === "Now" && item.kind !== "epic" && !["dropped", "deferred"].includes(item.state));
  return { done: counted.filter((item) => item.state === "done").length, total: counted.length };
}

/** A link to GitHub when the repository's URL is known. */
export function githubUrl(dashboard: Dashboard, kind: "issues" | "pull" | "blob" | "tree" | "commit", target: string | number): string | null {
  const base = dashboard.repository.url?.replace(/\/$/, "");
  if (!base) return null;
  if (kind === "blob" || kind === "tree") return `${base}/${kind}/${dashboard.generated.head ?? "HEAD"}/${target}`;
  return `${base}/${kind}/${target}`;
}

/** The ticket of an item or an issue by its label (`refLabel`), when the tracker's keys are available. */
export function ticketOf(dashboard: Dashboard, label: string): Ticket | null {
  const tracker = dashboard.tracker;
  if (!tracker?.available) return null;
  return (Object.hasOwn(tracker.tickets, label) ? tracker.tickets[label] : undefined) ?? null;
}

/** The ticket's page in Jira. */
export function jiraUrl(tracker: Tracker, key: string): string {
  return `${tracker.site.replace(/\/$/, "")}/browse/${encodeURIComponent(key)}`;
}

/** The lifecycle of a register status, the order of the status filters (spec 576 FR-009). */
export const LIFECYCLE = ["proposed", "accepted", "implemented", "verified", "deprecated", "superseded", "rejected"] as const;

/**
 * The tone of a status, never shown without its label. The colour budget (#642): only an exception
 * is tinted – destructive (blocked, failing, conflict) or warning (awaits decision, needs
 * clarification); info marks what is happening, success what is settled well, and everything
 * else – planned, draft, pending, rejected, retired, unknown – is neutral.
 */
export type Tone = "neutral" | "info" | "success" | "warning" | "destructive";

export function statusTone(status: string | null): Tone {
  const value = (status ?? "").toLowerCase();
  if (/^(blocked|failure|failing|conflict)/.test(value)) return "destructive";
  if (/^(proposed|needs-clarification)/.test(value)) return "warning";
  if (/^(in-progress|in progress|in-review|in review|ready|open|running)/.test(value)) return "info";
  if (/^(accepted|implemented|verified|done|merged|success|pass)/.test(value)) return "success";
  return "neutral";
}

/**
 * The tone of a closed gate on Overview (spec 643 data-model.md `Blocker.tone`): a closed gate blocks the work
 * (destructive), except a clarification that is due, which asks for a decision (warning).
 */
export function gateTone(gate: Gate): "destructive" | "warning" {
  return gate.id === "clarification-due" ? "warning" : "destructive";
}

/** The decisions that wait for the maintainer: the rows whose status is exactly `proposed` (spec 643 FR-003). */
export function waitingDecisions(dashboard: Dashboard): { adrs: number; changes: number; requirements: number } {
  const proposed = (rows: { status: string | null }[]) => rows.filter((row) => row.status === "proposed").length;
  return { adrs: proposed(dashboard.adrs), changes: proposed(dashboard.changes), requirements: proposed(dashboard.requirements) };
}

/** A row the registers show retired: its ID is muted and struck, its status says why (spec 643 FR-007). */
export function isRetired(status: string | null): boolean {
  return status === "superseded" || status === "deprecated";
}
