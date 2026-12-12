import type { Page, Route } from "@playwright/test";
import type { Checks, Dashboard, PullRequest } from "../src/domain/dashboard";
import document from "../src/test/dashboard.fixture.json" with { type: "json" };
import { FIXED_TIME } from "./clock";

// The dashboard on its test document (src/test/dashboard.fixture.json, built by the contract
// script): every test serves it in place of dashboard.json, optionally changed. The tests never
// reach the network (US-41): `api.github.com` answers from the served document unless a test
// gives its own answer, and a request to any other host is aborted and recorded.

/** How the stubbed GitHub REST API answers a request: an HTTP answer, or a failed connection. */
export type GitHubAnswer = { status: number; body?: unknown; headers?: Record<string, string> } | "offline";

export interface Opened {
  /** The requests the page sent to api.github.com. */
  github: string[];
  /** The requests to hosts other than the test server and api.github.com (aborted). */
  offsite: string[];
}

export interface OpenOptions {
  /** The open pull requests GitHub lists now (default: those of the served document). */
  live?: (dashboard: Dashboard) => PullRequest[];
  /** An answer for every GitHub request but GET /rate_limit, instead of the stub's. */
  github?: GitHubAnswer;
  /** The open issues GitHub lists now with their assignees (default: those the served document holds open; spec 622). */
  issues?: (dashboard: Dashboard) => { number: number; assignees: string[] }[];
}

/** The issues the document holds open, with the snapshot's claims. */
export function openIssues(dashboard: Dashboard): { number: number; assignees: string[] }[] {
  return dashboard.issues
    .filter((issue) => issue.state !== null && issue.state !== "done" && issue.state !== "dropped")
    .map((issue) => ({ number: issue.number, assignees: issue.signals.claim }));
}

const RESET = Math.floor(Date.parse(FIXED_TIME) / 1000) + 3600;

function runs(checks: Checks): unknown[] {
  if (checks === "none") return [];
  if (checks === "pending") return [{ status: "in_progress", conclusion: null }];
  return [{ status: "completed", conclusion: checks }];
}

/** The stubbed API's answer for `url`, from the open pull requests `pulls` and the open issues `issues`. */
function stub(url: URL, pulls: PullRequest[], issues: { number: number; assignees: string[] }[]): GitHubAnswer {
  if (url.pathname === "/rate_limit") return { status: 200, body: { resources: { core: { limit: 60, remaining: 60, reset: RESET } } } };
  if (url.pathname.endsWith("/pulls")) {
    const body = pulls.map((pr) => ({
      number: pr.number,
      title: pr.title,
      html_url: pr.url,
      user: pr.author ? { login: pr.author } : null,
      head: { ref: pr.branch ?? `head-${pr.number}`, sha: `sha${pr.number}` },
      draft: pr.draft,
      created_at: pr.created_at,
      updated_at: pr.updated_at,
      body: pr.closes.map((number) => `Closes #${number}`).join("\n"),
    }));
    return { status: 200, body };
  }
  if (url.pathname.endsWith("/issues")) {
    return { status: 200, body: issues.map((issue) => ({ number: issue.number, assignees: issue.assignees.map((login) => ({ login })), labels: [] })) };
  }
  const head = /\/commits\/sha(\d+)\/(check-runs|status)$/.exec(url.pathname);
  const pr = head ? pulls.find((candidate) => candidate.number === Number(head[1])) : undefined;
  if (head && pr) {
    if (head[2] === "status") return { status: 200, body: { total_count: 0, statuses: [] } };
    const found = runs(pr.checks);
    return { status: 200, body: { total_count: found.length, check_runs: found } };
  }
  return { status: 404, body: { message: "Not Found" } };
}

async function answer(route: Route, reply: GitHubAnswer): Promise<void> {
  if (reply === "offline") return route.abort("internetdisconnected");
  const headers = { "Access-Control-Allow-Origin": "*", "Access-Control-Expose-Headers": "ETag, X-RateLimit-Remaining, X-RateLimit-Reset, Retry-After", ...reply.headers };
  return route.fulfill({ status: reply.status, json: reply.body ?? {}, headers });
}

export async function openDashboard(page: Page, path: string, change?: (dashboard: Dashboard) => void, options: OpenOptions = {}): Promise<Opened> {
  const dashboard = structuredClone(document) as unknown as Dashboard;
  change?.(dashboard);
  const opened: Opened = { github: [], offsite: [] };
  const own = new URL(page.url() === "about:blank" ? "http://localhost" : page.url()).hostname;
  await page.route(
    (url) => url.hostname !== "localhost" && url.hostname !== own && url.hostname !== "api.github.com",
    (route) => {
      opened.offsite.push(route.request().url());
      return route.abort();
    },
  );
  await page.route("https://api.github.com/**", (route) => {
    const url = new URL(route.request().url());
    if (route.request().method() === "OPTIONS") return route.fulfill({ status: 204, headers: { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "If-None-Match" } });
    opened.github.push(url.pathname + url.search);
    const pulls = options.live ? options.live(dashboard) : dashboard.github.pull_requests;
    const issues = options.issues ? options.issues(dashboard) : openIssues(dashboard);
    const reply = options.github && url.pathname !== "/rate_limit" ? options.github : stub(url, pulls, issues);
    return answer(route, reply);
  });
  await page.route("**/dashboard.json", (route) => route.fulfill({ json: dashboard }));
  await page.goto(`/#${path}`);
  return opened;
}
