import {
  type CheckRun,
  type Checks,
  type CommitStatus,
  checksOf,
  type Dashboard,
  isFinal,
  issueOfBranch,
  OPEN_PULL_REQUESTS_SHOWN,
  type PullRequest,
} from "@/domain/dashboard";
import { closingIssues, type LiveIssues, restate } from "@/domain/state";
import type { LiveFailure, Part } from "./dashboard";

// The live layer of the published dashboard (US-41, ADR-0084, FR-54). A snapshot on Pages shows
// the open pull requests of the last push to develop; a live source reads them again in the
// browser and overlays the snapshot. The source sits behind `LiveSource`, returns the snapshot's
// shape (dashboard.schema.json) and is applied by DashboardProvider (./provider.tsx), so a
// server-side source (US-18) can replace it without touching the views. It also reads the open
// issues' assignees, and the items' states are recomputed with the tracker's rule (spec 622, CR-031).

/** The open pull requests a live source read, in the snapshot's shape. */
export interface Overlay {
  pullRequests: PullRequest[];
  /** GitHub has more open pull requests than the source lists (never only because the list fills its page; spec 601). */
  truncated: boolean;
  /** When the read ended (ms). */
  at: number;
  /** The open issues with their assignees (spec 622); absent when the source does not read them. */
  issues?: LiveIssues | null;
}

/** The request budget of a refresh: what remains, when it resets (ms) and what a refresh needs. */
export interface Budget {
  remaining: number;
  reset: number;
  needed: number;
}

export interface LiveSource {
  /** The parts of the document this source provides. */
  readonly parts: readonly Part[];
  /** Whether the source can read for this document; when not, it is never asked. */
  applies(base: Dashboard): boolean;
  /** The budget of the next refresh, read without spending it. */
  budget(base: Dashboard): Promise<Budget>;
  /** All open pull requests or an error: never a part of them (a refresh is atomic). */
  read(base: Dashboard): Promise<Overlay>;
}

export class LiveError extends Error {
  readonly failure: LiveFailure;

  constructor(failure: LiveFailure, message: string, options?: ErrorOptions) {
    super(message, options);
    this.failure = failure;
  }
}

/**
 * The snapshot with the live open pull requests (US-41): a pull request the snapshot knows keeps
 * its review, Spec Kit artefacts, files, specs and path; a new one has none yet. A collision is
 * kept only while both its pull requests are open.
 */
export function applyOverlay(base: Dashboard, overlay: Overlay): Dashboard {
  const known = new Map(base.github.pull_requests.map((pr) => [pr.number, pr]));
  const pullRequests = overlay.pullRequests.map((live): PullRequest => {
    const snapshot = known.get(live.number);
    if (!snapshot) return { ...live, review: null, artefacts: null, files: [], spec: null, specs: [], path: "full" };
    return { ...live, review: snapshot.review, artefacts: snapshot.artefacts, files: snapshot.files, spec: snapshot.spec, specs: snapshot.specs, path: snapshot.path };
  });
  const open = new Set(pullRequests.map((pr) => pr.number));
  // The live list replaces the snapshot's, so its own cut counts; the issues and the files of the
  // pull requests still open stay as the snapshot read them (spec 601).
  const cut = { pull_requests: overlay.truncated, issues: base.github.cut.issues, files: base.github.cut.files.filter((number) => open.has(number)) };
  // The states follow the live pull requests and claims, by the tracker's rule (spec 622).
  const { items, issues } = restate(base, pullRequests, overlay.issues ?? null);
  return {
    ...base,
    items,
    issues,
    github: { ...base.github, pull_requests: pullRequests, cut, truncated: cut.pull_requests || cut.issues || cut.files.length > 0 },
    collisions: base.collisions.filter((collision) => collision.pull_requests.every((number) => open.has(number))),
  };
}

/** The open pull requests of the overlay that the snapshot does not know. */
export function notInSnapshot(base: Dashboard, overlay: Overlay): number[] {
  const known = new Set(base.github.pull_requests.map((pr) => pr.number));
  return overlay.pullRequests.map((pr) => pr.number).filter((number) => !known.has(number));
}

// --- the anonymous GitHub REST API ----------------------------------------------------------

export const GITHUB_API = "https://api.github.com";
/** One page of open pull requests (the snapshot's PR_LIMIT), check runs or statuses. */
const PAGE = OPEN_PULL_REQUESTS_SHOWN;
const REPOSITORY = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
/** One page of open issues (spec 622): the issues past it keep the snapshot's claims. */
const ISSUE_PAGE = 100;
const INTAKE_LABEL = "intake";

interface RawPull {
  number: number;
  title: string;
  html_url: string | null;
  user: { login: string } | null;
  head: { ref: string; sha: string };
  draft?: boolean;
  created_at: string | null;
  updated_at: string | null;
  body?: string | null;
}

interface RawIssue {
  number: number;
  assignees?: { login: string }[] | null;
  labels?: ({ name: string } | string)[] | null;
  pull_request?: unknown;
}

function isRawIssue(value: unknown): value is RawIssue {
  return typeof value === "object" && value !== null && Number.isInteger((value as Partial<RawIssue>).number);
}

function isRawPull(value: unknown): value is RawPull {
  if (typeof value !== "object" || value === null) return false;
  const pull = value as Partial<RawPull>;
  return (
    Number.isInteger(pull.number) &&
    typeof pull.title === "string" &&
    typeof pull.head === "object" &&
    pull.head !== null &&
    typeof pull.head.ref === "string" &&
    typeof pull.head.sha === "string"
  );
}

function header(headers: Headers, name: string): number | null {
  const value = headers.get(name);
  if (value === null || value.trim() === "") return null;
  const number = Number(value);
  return Number.isFinite(number) ? number : null;
}

/**
 * Reads the open pull requests of a public repository without a token. Every request is
 * conditional (`If-None-Match` with the stored `ETag`; GitHub still counts an anonymous 304, so
 * this saves transfer, not budget), and the CI state of a head is kept once it is final, so a
 * pull request whose CI finished costs no request (ADR-0084). The stores live as long as the page.
 */
export class GitHubPublicSource implements LiveSource {
  readonly parts: readonly Part[] = ["pull-requests", "issues"];
  private readonly stored = new Map<string, { etag: string; body: unknown }>();
  private readonly finals = new Map<string, Checks>();
  private heads: string[] | null = null;
  /** Whether the last list filled its page, so the next read asks once more past it (spec 601). */
  private full = false;
  /** The limit as the last answer reported it. */
  private rate: { remaining: number; reset: number } | null = null;

  constructor(
    private readonly fetcher: typeof fetch = (input, init) => fetch(input, init),
    private readonly api: string = GITHUB_API,
    private readonly now: () => number = Date.now,
  ) {}

  /** A snapshot of a public repository whose GitHub part was read (CI read it with `gh`). */
  applies(base: Dashboard): boolean {
    return (
      base.generated.mode === "snapshot" &&
      base.github.available &&
      base.repository.visibility === "public" &&
      REPOSITORY.test(base.repository.name ?? "")
    );
  }

  async budget(base: Dashboard): Promise<Budget> {
    // GET /rate_limit does not count against the limit.
    const body = (await this.get(`${this.api}/rate_limit`, false)) as { resources?: { core?: { remaining?: number; reset?: number } } };
    const core = body.resources?.core;
    if (typeof core?.remaining !== "number" || typeof core.reset !== "number") {
      throw new LiveError({ kind: "unreadable", status: null, reset: null }, "GET /rate_limit: unexpected answer");
    }
    this.rate = { remaining: core.remaining, reset: core.reset * 1000 };
    // An estimate from the last read (or the snapshot): read() checks again once the list names the heads.
    const open = this.heads ? this.heads.filter((sha) => !this.finals.has(sha)).length : base.github.pull_requests.length;
    // the open pull requests (and one past a full page), the open issues (spec 622), and the CI of each head
    return { remaining: core.remaining, reset: core.reset * 1000, needed: 2 + (this.full ? 1 : 0) + 2 * open };
  }

  async read(base: Dashboard): Promise<Overlay> {
    const repository = `${this.api}/repos/${base.repository.name ?? ""}`;
    const list = await this.get(`${repository}/pulls?state=open&per_page=${PAGE}`);
    if (!Array.isArray(list) || !list.every(isRawPull)) {
      throw new LiveError({ kind: "unreadable", status: null, reset: null }, "GET pulls: unexpected answer");
    }
    // A full page is cut only when GitHub has a pull request past it (spec 601): one more request.
    this.full = list.length >= PAGE;
    const past = this.full ? await this.get(`${repository}/pulls?state=open&per_page=1&page=${PAGE + 1}`) : [];
    const truncated = Array.isArray(past) && past.length > 0;
    const issues = await this.openIssues(repository);
    // The list names the heads; read their CI only when the limit left covers it (FR-007). Pages
    // beyond the first 100 check runs or statuses of a head are not counted ahead.
    const unread = new Set(list.map((pull) => pull.head.sha).filter((sha) => !this.finals.has(sha))).size;
    if (this.rate && this.rate.remaining < 2 * unread) {
      throw new LiveError({ kind: "limit", status: null, reset: this.rate.reset }, `${unread} heads need ${2 * unread} requests; ${this.rate.remaining} remain`);
    }
    const items = new Map<number, string>();
    for (const item of base.items) if (item.issue && item.kind !== "epic") items.set(item.issue, item.id);
    const checks = await Promise.all(list.map((pull) => this.checksOf(repository, pull.head.sha)));
    const pullRequests = list
      .map((pull, index): PullRequest => {
        const issue = issueOfBranch(pull.head.ref);
        return {
          number: pull.number,
          title: pull.title,
          url: pull.html_url ?? null,
          author: pull.user?.login ?? null,
          branch: pull.head.ref,
          draft: Boolean(pull.draft),
          created_at: pull.created_at ?? null,
          updated_at: pull.updated_at ?? null,
          issue,
          item: issue ? (items.get(issue) ?? null) : null,
          checks: checks[index] ?? "none",
          review: null,
          files: [],
          spec: null,
          specs: [],
          artefacts: null,
          path: "full",
          closes: closingIssues(pull.body),
        };
      })
      .sort((a, b) => a.number - b.number);
    this.heads = list.map((pull) => pull.head.sha);
    return { pullRequests, truncated, issues, at: this.now() };
  }

  /** The first page of open issues with their assignees (spec 622, CR-031); a full page may be cut. */
  private async openIssues(repository: string): Promise<LiveIssues> {
    const list = await this.get(`${repository}/issues?state=open&per_page=${ISSUE_PAGE}`);
    if (!Array.isArray(list) || !list.every(isRawIssue)) {
      throw new LiveError({ kind: "unreadable", status: null, reset: null }, "GET issues: unexpected answer");
    }
    const open = list
      .filter((issue) => issue.pull_request === undefined) // the issues list holds the pull requests too
      .map((issue) => ({
        number: issue.number,
        assignees: (issue.assignees ?? []).map((a) => a.login).filter((login): login is string => typeof login === "string"),
        intake: (issue.labels ?? []).some((label) => (typeof label === "string" ? label : label.name) === INTAKE_LABEL),
      }));
    return { open, cut: list.length >= ISSUE_PAGE };
  }

  /** The CI state of a head: its check runs and commit statuses through the snapshot's rule. */
  private async checksOf(repository: string, sha: string): Promise<Checks> {
    const final = this.finals.get(sha);
    if (final) return final;
    const commit = `${repository}/commits/${encodeURIComponent(sha)}`;
    const [runs, statuses] = await Promise.all([
      this.pages<CheckRun>(`${commit}/check-runs?filter=latest&per_page=${PAGE}`, "check_runs"),
      this.pages<CommitStatus>(`${commit}/status?per_page=${PAGE}`, "statuses"),
    ]);
    const state = checksOf(runs, statuses);
    if (isFinal(runs, statuses)) this.finals.set(sha, state);
    return state;
  }

  private async pages<T>(url: string, key: "check_runs" | "statuses"): Promise<T[]> {
    const entries: T[] = [];
    for (let page = 1; ; page += 1) {
      const body = (await this.get(page === 1 ? url : `${url}&page=${page}`)) as Record<string, unknown>;
      const found = body[key];
      if (!Array.isArray(found)) throw new LiveError({ kind: "unreadable", status: null, reset: null }, `${key}: unexpected answer`);
      entries.push(...(found as T[]));
      const total = typeof body.total_count === "number" ? body.total_count : entries.length;
      // Every page is read; a short or empty page ends the list even when total_count says more.
      if (found.length < PAGE || entries.length >= total) return entries;
    }
  }

  private async get(url: string, conditional = true): Promise<unknown> {
    const stored = conditional ? this.stored.get(url) : undefined;
    const headers: Record<string, string> = { Accept: "application/vnd.github+json" };
    if (stored) headers["If-None-Match"] = stored.etag;
    let response: Response;
    try {
      response = await this.fetcher(url, { headers, cache: "no-store" });
    } catch (cause) {
      throw new LiveError({ kind: "network", status: null, reset: null }, `${url}: ${String(cause)}`, { cause });
    }
    const remaining = header(response.headers, "X-RateLimit-Remaining");
    const reset = header(response.headers, "X-RateLimit-Reset");
    if (remaining !== null && reset !== null) this.rate = { remaining, reset: reset * 1000 };
    if (response.status === 304 && stored) return stored.body;
    if (!response.ok) throw this.failure(url, response);
    let body: unknown;
    try {
      body = await response.json();
    } catch (cause) {
      throw new LiveError({ kind: "unreadable", status: response.status, reset: null }, `${url}: the answer is not JSON`, { cause });
    }
    const etag = response.headers.get("ETag");
    if (conditional && etag) this.stored.set(url, { etag, body });
    return body;
  }

  private failure(url: string, response: Response): LiveError {
    const { status, headers } = response;
    const remaining = header(headers, "X-RateLimit-Remaining");
    const retry = header(headers, "Retry-After");
    const resetAt = header(headers, "X-RateLimit-Reset");
    const limited = status === 429 || (status === 403 && (remaining === 0 || retry !== null));
    if (limited) {
      const reset = resetAt !== null ? resetAt * 1000 : retry !== null ? this.now() + retry * 1000 : null;
      return new LiveError({ kind: "limit", status, reset }, `${url}: HTTP ${status} (request limit)`);
    }
    const kind = status === 404 ? "not-found" : "http";
    return new LiveError({ kind, status, reset: null }, `${url}: HTTP ${status}`);
  }
}
