import { describe, expect, it } from "vitest";
import type { Dashboard } from "@/domain/dashboard";
import { fixture } from "@/test/fixture";
import Ajv2020 from "ajv/dist/2020.js";
import schema from "../../dashboard.schema.json";
import { applyOverlay, GitHubPublicSource, LiveError, notInSnapshot, type Overlay } from "./live";

// The live layer of US-41 (ADR-0084): the overlay keeps the snapshot's shape, and the anonymous
// GitHub source reads the open pull requests with their CI state through the snapshot's rule.

/** The problems of a document against dashboard.schema.json (as scripts/check-contract.mjs). */
function contractProblems(document: unknown): string[] {
  const validate = new Ajv2020({ allErrors: true }).compile(schema);
  if (validate(document)) return [];
  return (validate.errors ?? []).map((error) => `${error.instancePath || "/"} ${error.message}`);
}

const snapshot = () =>
  fixture((d) => {
    d.generated.mode = "snapshot";
    d.generated.branch = "develop";
  });

/** A pull request of the GitHub REST API. */
function pull(number: number, ref: string, sha: string, extra: Record<string, unknown> = {}) {
  return {
    number,
    title: `PR ${number}`,
    html_url: `https://github.com/acme/demo-core/pull/${number}`,
    user: { login: "ada" },
    head: { ref, sha },
    draft: false,
    created_at: "2026-01-15T08:00:00Z",
    updated_at: "2026-01-15T08:55:00Z",
    ...extra,
  };
}

const done = (conclusion: string) => ({ status: "completed", conclusion });

interface Answer {
  status?: number;
  body?: unknown;
  headers?: Record<string, string>;
}

/** A fake fetch over `routes` (path and query after the API root) that records every request. */
function fakeGitHub(routes: Record<string, Answer | (() => Answer)>) {
  const requests: { url: string; headers: Record<string, string> }[] = [];
  const fetcher = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    const headers = (init?.headers ?? {}) as Record<string, string>;
    requests.push({ url, headers });
    const key = url.replace("https://api.github.test", "");
    const route = routes[key];
    if (!route) throw new TypeError(`unrouted ${key}`);
    const answer = typeof route === "function" ? route() : route;
    const status = answer.status ?? 200;
    return new Response(status === 304 ? null : JSON.stringify(answer.body ?? {}), { status, headers: answer.headers });
  }) as typeof fetch;
  return { fetcher, requests };
}

const REPO = "/repos/acme/demo-core";
const RATE = { "/rate_limit": { body: { resources: { core: { limit: 60, remaining: 60, reset: 1_768_471_200 } } } } };

/** An issue of the GitHub REST API (spec 622: the open issues with their assignees). */
function issue(number: number, assignees: string[] = [], extra: Record<string, unknown> = {}) {
  return { number, assignees: assignees.map((login) => ({ login })), labels: [], ...extra };
}

function routesFor(pulls: ReturnType<typeof pull>[], ci: Record<string, { runs: unknown[]; statuses: unknown[] }>, issues: unknown[] = []) {
  const routes: Record<string, Answer | (() => Answer)> = {
    ...RATE,
    [`${REPO}/pulls?state=open&per_page=100`]: { body: pulls, headers: { ETag: '"list"' } },
    [`${REPO}/issues?state=open&per_page=100`]: { body: issues, headers: { ETag: '"issues"' } },
  };
  for (const [sha, { runs, statuses }] of Object.entries(ci)) {
    routes[`${REPO}/commits/${sha}/check-runs?filter=latest&per_page=100`] = { body: { total_count: runs.length, check_runs: runs } };
    routes[`${REPO}/commits/${sha}/status?per_page=100`] = { body: { total_count: statuses.length, statuses } };
  }
  return routes;
}

describe("applyOverlay", () => {
  const overlay = (numbers: number[]): Overlay => ({
    pullRequests: numbers.map((number) => ({
      ...(snapshot().github.pull_requests.find((pr) => pr.number === number) ?? snapshot().github.pull_requests[0]!),
      number,
      title: `live ${number}`,
      checks: "success" as const,
      review: null,
      artefacts: null,
      files: [],
      spec: null,
      specs: [],
      path: "full" as const,
    })),
    truncated: false,
    at: 0,
  });

  it("keeps the snapshot's review, artefacts and files of a known pull request", () => {
    const base = snapshot();
    const known = base.github.pull_requests[0]!;
    const shown = applyOverlay(base, overlay([known.number]));
    const pr = shown.github.pull_requests[0]!;
    expect(pr.title).toBe(`live ${known.number}`);
    expect(pr.checks).toBe("success");
    expect(pr.review).toEqual(known.review);
    expect(pr.artefacts).toEqual(known.artefacts);
    expect(pr.files).toEqual(known.files);
    expect(pr.path).toBe(known.path);
  });

  it("gives a new pull request no snapshot fields and names it", () => {
    const base = snapshot();
    const shown = applyOverlay(base, overlay([99]));
    expect(shown.github.pull_requests.map((pr) => pr.number)).toEqual([99]);
    expect(shown.github.pull_requests[0]).toMatchObject({ review: null, artefacts: null, files: [], spec: null, specs: [] });
    expect(notInSnapshot(base, overlay([30, 99]))).toEqual([99]);
  });

  it("hides a collision whose pull request is no longer open", () => {
    const base = snapshot();
    const all = base.github.pull_requests.map((pr) => pr.number);
    expect(applyOverlay(base, overlay(all)).collisions).toEqual(base.collisions);
    const shown = applyOverlay(base, overlay(all.filter((number) => number !== 30)));
    expect(shown.collisions.length).toBeLessThan(base.collisions.length);
    expect(shown.collisions.every((collision) => !collision.pull_requests.includes(30))).toBe(true);
  });

  it("keeps the document in the contract's shape", () => {
    const base = snapshot();
    expect(contractProblems(applyOverlay(base, overlay([30, 31, 99])))).toEqual([]);
  });

  it("takes the pull request cut from the live read and keeps what still applies of the snapshot's (spec 601)", () => {
    const base = snapshot();
    base.github.cut = { pull_requests: true, issues: true, files: [30, 31] };
    base.github.truncated = true;
    const shown = applyOverlay(base, overlay([30, 99]));
    expect(shown.github.cut).toEqual({ pull_requests: false, issues: true, files: [30] });
    expect(shown.github.truncated).toBe(true);
    base.github.cut = { pull_requests: true, issues: false, files: [31] };
    const clean = applyOverlay(base, overlay([30]));
    expect(clean.github.cut).toEqual({ pull_requests: false, issues: false, files: [] });
    expect(clean.github.truncated).toBe(false);
    expect(applyOverlay(base, { ...overlay([30]), truncated: true }).github).toMatchObject({ cut: { pull_requests: true }, truncated: true });
  });
});

describe("GitHubPublicSource", () => {
  it("applies only to a snapshot of a public repository", () => {
    const source = new GitHubPublicSource();
    const changed = (change: (d: Dashboard) => void) => {
      const document = snapshot();
      change(document);
      return document;
    };
    expect(source.applies(snapshot())).toBe(true);
    expect(source.applies(fixture())).toBe(false); // the local mode
    expect(source.applies(changed((d) => (d.repository.visibility = "private")))).toBe(false);
    expect(source.applies(changed((d) => (d.repository.name = null)))).toBe(false);
    expect(source.applies(changed((d) => (d.github.available = false)))).toBe(false);
  });

  it("reads the open pull requests with their CI state and item", async () => {
    const { fetcher } = fakeGitHub(
      routesFor(
        [pull(31, "feat/7-export", "b"), pull(30, "feat/4-edit-formulas", "a"), pull(40, "spike/9-x", "c", { draft: true })],
        {
          a: { runs: [done("success"), done("failure")], statuses: [] },
          b: { runs: [done("success")], statuses: [{ state: "success" }] },
          c: { runs: [{ status: "queued", conclusion: null }], statuses: [] },
        },
      ),
    );
    const source = new GitHubPublicSource(fetcher, "https://api.github.test", () => 1_000);
    const overlay = await source.read(snapshot());
    expect(overlay.at).toBe(1_000);
    expect(overlay.truncated).toBe(false);
    expect(overlay.pullRequests.map((pr) => [pr.number, pr.checks, pr.item, pr.issue, pr.draft])).toEqual([
      [30, "failure", "US-04", 4, false],
      [31, "success", null, 7, false],
      [40, "pending", null, 9, true],
    ]);
    expect(overlay.pullRequests[0]).toMatchObject({ author: "ada", branch: "feat/4-edit-formulas", url: "https://github.com/acme/demo-core/pull/30" });
  });

  it("sends If-None-Match and reuses the body on 304; a final CI state costs nothing", async () => {
    let listAnswer: Answer = { body: [pull(30, "feat/4-edit-formulas", "a")], headers: { ETag: '"list"' } };
    const routes = routesFor([], { a: { runs: [done("success")], statuses: [] } });
    routes[`${REPO}/pulls?state=open&per_page=100`] = () => listAnswer;
    const { fetcher, requests } = fakeGitHub(routes);
    const source = new GitHubPublicSource(fetcher, "https://api.github.test");
    await source.read(snapshot());
    expect(requests).toHaveLength(4); // the list, the open issues (spec 622), the check runs and the statuses
    listAnswer = { status: 304 };
    requests.length = 0;
    const again = await source.read(snapshot());
    expect(again.pullRequests.map((pr) => [pr.number, pr.checks])).toEqual([[30, "success"]]);
    expect(requests.map((request) => request.url)).toEqual([
      `https://api.github.test${REPO}/pulls?state=open&per_page=100`,
      `https://api.github.test${REPO}/issues?state=open&per_page=100`,
    ]);
    expect(requests[0]?.headers["If-None-Match"]).toBe('"list"');
  });

  it("reads a pending head again", async () => {
    const { fetcher, requests } = fakeGitHub(routesFor([pull(30, "feat/4-edit-formulas", "a")], { a: { runs: [{ status: "in_progress", conclusion: null }], statuses: [] } }));
    const source = new GitHubPublicSource(fetcher, "https://api.github.test");
    await source.read(snapshot());
    await source.read(snapshot());
    expect(requests.filter((request) => request.url.includes("check-runs"))).toHaveLength(2);
  });

  it("reads every page of check runs", async () => {
    const runs = Array.from({ length: 100 }, () => done("success"));
    const routes = routesFor([pull(30, "feat/4-edit-formulas", "a")], { a: { runs, statuses: [] } });
    routes[`${REPO}/commits/a/check-runs?filter=latest&per_page=100`] = { body: { total_count: 101, check_runs: runs } };
    routes[`${REPO}/commits/a/check-runs?filter=latest&per_page=100&page=2`] = { body: { total_count: 101, check_runs: [done("failure")] } };
    const { fetcher } = fakeGitHub(routes);
    const overlay = await new GitHubPublicSource(fetcher, "https://api.github.test").read(snapshot());
    expect(overlay.pullRequests[0]?.checks).toBe("failure");
  });

  it("reads every page, however many", async () => {
    const runs = Array.from({ length: 100 }, () => done("success"));
    const routes = routesFor([pull(30, "feat/4-edit-formulas", "a")], { a: { runs, statuses: [] } });
    routes[`${REPO}/commits/a/check-runs?filter=latest&per_page=100`] = { body: { total_count: 1201, check_runs: runs } };
    for (let page = 2; page <= 12; page += 1) {
      routes[`${REPO}/commits/a/check-runs?filter=latest&per_page=100&page=${page}`] = { body: { total_count: 1201, check_runs: runs } };
    }
    routes[`${REPO}/commits/a/check-runs?filter=latest&per_page=100&page=13`] = { body: { total_count: 1201, check_runs: [done("failure")] } };
    const { fetcher } = fakeGitHub(routes);
    const overlay = await new GitHubPublicSource(fetcher, "https://api.github.test").read(snapshot());
    expect(overlay.pullRequests[0]?.checks).toBe("failure");
  });

  it("reads no CI when the limit left after the list does not cover the heads", async () => {
    const routes = routesFor([pull(30, "feat/4-edit-formulas", "a"), pull(31, "feat/7-export", "b")], {
      a: { runs: [done("success")], statuses: [] },
      b: { runs: [done("success")], statuses: [] },
    });
    routes[`${REPO}/pulls?state=open&per_page=100`] = {
      body: [pull(30, "feat/4-edit-formulas", "a"), pull(31, "feat/7-export", "b")],
      headers: { "X-RateLimit-Remaining": "3", "X-RateLimit-Reset": "1768471200" },
    };
    const { fetcher, requests } = fakeGitHub(routes);
    const caught = await new GitHubPublicSource(fetcher, "https://api.github.test").read(snapshot()).catch((error: unknown) => error);
    expect((caught as LiveError).failure).toEqual({ kind: "limit", status: null, reset: 1_768_471_200_000 });
    expect(requests.map((request) => request.url).filter((url) => url.includes("/commits/"))).toEqual([]);
  });

  it("does not mark a page of exactly 100 pull requests as truncated (spec 601)", async () => {
    const pulls = Array.from({ length: 100 }, (_, index) => pull(index + 1, "develop", "s"));
    const routes = routesFor(pulls, { s: { runs: [], statuses: [] } });
    routes[`${REPO}/pulls?state=open&per_page=1&page=101`] = { body: [] };
    const { fetcher, requests } = fakeGitHub(routes);
    const source = new GitHubPublicSource(fetcher, "https://api.github.test");
    const overlay = await source.read(snapshot());
    expect(overlay.truncated).toBe(false);
    expect(overlay.pullRequests[0]?.checks).toBe("none");
    expect(requests.filter((request) => request.url.includes("page=101"))).toHaveLength(1);
    expect((await source.budget(snapshot())).needed).toBe(1 + 1 + 1 + 2 * 100); // the list, the open issues, the probe past the full page, 100 heads not final
  });

  it("marks the list as truncated when GitHub has a pull request past the page (spec 601)", async () => {
    const pulls = Array.from({ length: 100 }, (_, index) => pull(index + 1, "develop", "s"));
    const routes = routesFor(pulls, { s: { runs: [], statuses: [] } });
    routes[`${REPO}/pulls?state=open&per_page=1&page=101`] = { body: [pull(101, "develop", "s")] };
    const { fetcher } = fakeGitHub(routes);
    const overlay = await new GitHubPublicSource(fetcher, "https://api.github.test").read(snapshot());
    expect(overlay.truncated).toBe(true);
    expect(overlay.pullRequests).toHaveLength(100);
  });

  it("asks past the page only when the page is full", async () => {
    const { fetcher, requests } = fakeGitHub(routesFor([pull(30, "feat/4-edit-formulas", "a")], { a: { runs: [done("success")], statuses: [] } }));
    const overlay = await new GitHubPublicSource(fetcher, "https://api.github.test").read(snapshot());
    expect(overlay.truncated).toBe(false);
    expect(requests.some((request) => request.url.includes("page=101"))).toBe(false);
  });

  it("estimates the budget without spending it", async () => {
    const { fetcher, requests } = fakeGitHub(routesFor([pull(30, "feat/4-edit-formulas", "a"), pull(31, "feat/7-export", "b")], {
      a: { runs: [done("success")], statuses: [] },
      b: { runs: [{ status: "queued", conclusion: null }], statuses: [] },
    }));
    const source = new GitHubPublicSource(fetcher, "https://api.github.test");
    const base = snapshot();
    expect(await source.budget(base)).toEqual({ remaining: 60, reset: 1_768_471_200_000, needed: 2 + 2 * base.github.pull_requests.length });
    await source.read(base);
    expect((await source.budget(base)).needed).toBe(4); // the list, the open issues; a is final, b is not
    expect(requests.filter((request) => request.url.endsWith("/rate_limit")).every((request) => !request.headers["If-None-Match"])).toBe(true);
  });

  it("reads the open issues' assignees, without the pull requests, and the closing keywords (spec 622)", async () => {
    const routes = routesFor([pull(30, "feat/4-edit-formulas", "a", { body: "Also closes #21." })], { a: { runs: [done("success")], statuses: [] } }, [
      issue(10, ["dave"]),
      issue(30, ["ada"], { pull_request: { url: "x" } }),
      issue(12, ["erin"], { labels: [{ name: "intake" }] }),
    ]);
    const overlay = await new GitHubPublicSource(fakeGitHub(routes).fetcher, "https://api.github.test").read(snapshot());
    expect(overlay.issues).toEqual({
      open: [
        { number: 10, assignees: ["dave"], intake: false },
        { number: 12, assignees: ["erin"], intake: true },
      ],
      cut: false,
    });
    expect(overlay.pullRequests[0]?.closes).toEqual([21]);
  });

  it("counts a full page of open issues as cut (spec 622)", async () => {
    const routes = routesFor([], {}, Array.from({ length: 100 }, (_, index) => issue(index + 1)));
    const overlay = await new GitHubPublicSource(fakeGitHub(routes).fetcher, "https://api.github.test").read(snapshot());
    expect(overlay.issues?.cut).toBe(true);
  });

  describe("failures", () => {
    async function failure(answer: Answer | "throw") {
      const routes = routesFor([], {});
      const { fetcher } = fakeGitHub(
        answer === "throw"
          ? {}
          : { ...routes, [`${REPO}/pulls?state=open&per_page=100`]: answer },
      );
      const caught = await new GitHubPublicSource(fetcher, "https://api.github.test", () => 5_000).read(snapshot()).catch((error: unknown) => error);
      expect(caught).toBeInstanceOf(LiveError);
      return (caught as LiveError).failure;
    }

    it("names the request limit and its reset", async () => {
      expect(await failure({ status: 403, headers: { "X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1768471200" } })).toEqual({
        kind: "limit",
        status: 403,
        reset: 1_768_471_200_000,
      });
      expect(await failure({ status: 429, headers: { "Retry-After": "60" } })).toEqual({ kind: "limit", status: 429, reset: 65_000 });
    });

    it("names a repository GitHub does not show", async () => {
      expect(await failure({ status: 404 })).toEqual({ kind: "not-found", status: 404, reset: null });
    });

    it("names another refusal and the network", async () => {
      expect(await failure({ status: 403, headers: { "X-RateLimit-Remaining": "12" } })).toEqual({ kind: "http", status: 403, reset: null });
      expect(await failure({ status: 502 })).toEqual({ kind: "http", status: 502, reset: null });
      expect(await failure("throw")).toEqual({ kind: "network", status: null, reset: null });
    });

    it("fails the whole read when one head fails", async () => {
      const routes = routesFor([pull(30, "feat/4-edit-formulas", "a"), pull(31, "feat/7-export", "b")], { a: { runs: [done("success")], statuses: [] } });
      routes[`${REPO}/commits/b/check-runs?filter=latest&per_page=100`] = { status: 403, headers: { "X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1" } };
      routes[`${REPO}/commits/b/status?per_page=100`] = { body: { total_count: 0, statuses: [] } };
      const { fetcher } = fakeGitHub(routes);
      await expect(new GitHubPublicSource(fetcher, "https://api.github.test").read(snapshot())).rejects.toBeInstanceOf(LiveError);
    });

    it("refuses an answer of another shape", async () => {
      expect(await failure({ body: { message: "not a list" } })).toEqual({ kind: "unreadable", status: null, reset: null });
    });

    it("names an answer that is not JSON as unreadable, not the network", async () => {
      const broken = (async () => new Response("<html>", { status: 200 })) as unknown as typeof fetch;
      const caught = await new GitHubPublicSource(broken, "https://api.github.test").read(snapshot()).catch((error: unknown) => error);
      expect((caught as LiveError).failure).toEqual({ kind: "unreadable", status: 200, reset: null });
    });
  });
});

describe("live states (spec 622)", () => {
  /** The snapshot's open pull requests as a live read, with the open issues the snapshot holds open. */
  function live(base: Dashboard, change: { pulls?: Dashboard["github"]["pull_requests"]; open?: { number: number; assignees: string[]; intake?: boolean }[]; cut?: boolean } = {}): Overlay {
    const open = change.open ?? base.issues.filter((i) => i.state && !["done", "dropped"].includes(i.state)).map((i) => ({ number: i.number, assignees: i.signals.claim }));
    return {
      pullRequests: change.pulls ?? base.github.pull_requests,
      truncated: false,
      at: 0,
      issues: { open: open.map((i) => ({ intake: false, ...i })), cut: change.cut ?? false },
    };
  }
  const stateOf = (doc: Dashboard, id: string) => doc.items.find((item) => item.id === id)?.state;
  const issueOf = (doc: Dashboard, number: number) => doc.issues.find((i) => i.number === number);

  it("keeps the snapshot's states when nothing changed", () => {
    const base = snapshot();
    const shown = applyOverlay(base, live(base));
    expect(shown.items.map((item) => [item.id, item.state])).toEqual(base.items.map((item) => [item.id, item.state]));
    expect(shown.issues.map((i) => [i.number, i.state, i.signals])).toEqual(base.issues.map((i) => [i.number, i.state, i.signals]));
  });

  it("puts an item claimed since the snapshot in progress", () => {
    const base = snapshot();
    const open = live(base).issues!.open.map((i) => (i.number === 10 ? { ...i, assignees: [] } : i));
    const unclaimed = applyOverlay(base, live(base, { open }));
    expect([stateOf(unclaimed, "T-10"), issueOf(unclaimed, 10)?.signals.claim]).toEqual(["ready", []]);
    const claimed = applyOverlay(base, live(base, { open: open.map((i) => (i.number === 10 ? { ...i, assignees: ["dave"] } : i)) }));
    expect([stateOf(claimed, "T-10"), issueOf(claimed, 10)?.signals.claim]).toEqual(["in-progress", ["dave"]]);
  });

  it("puts an item with a live pull request in review, by its branch or its closing keyword", () => {
    const base = snapshot();
    const template = base.github.pull_requests[0]!;
    const shown = applyOverlay(base, live(base, { pulls: [...base.github.pull_requests, { ...template, number: 99, branch: "chore/99-docs", closes: [10] }] }));
    expect(stateOf(shown, "T-10")).toBe("in-review");
    expect(issueOf(shown, 10)?.signals.pull_requests).toEqual([99]);
  });

  it("moves an issue an uncut live list no longer holds to Done until the next snapshot", () => {
    const base = snapshot();
    const without = live(base).issues!.open.filter((i) => i.number !== 6);
    expect(stateOf(applyOverlay(base, live(base, { open: without })), "US-06")).toBe("done");
    expect(stateOf(applyOverlay(base, live(base, { open: without, cut: true })), "US-06")).toBe("in-progress"); // past the page: the snapshot's
    // the board counts it as merged now (spec 687 R5): marked closed_live, and only on an uncut list
    expect(issueOf(applyOverlay(base, live(base, { open: without })), 6)?.closed_live).toBe(true);
    expect(issueOf(applyOverlay(base, live(base, { open: without, cut: true })), 6)?.closed_live).toBeUndefined();
    expect(issueOf(applyOverlay(base, live(base)), 6)?.closed_live).toBeUndefined();
  });

  it("never counts an intake issue's assignee as a claim", () => {
    const base = snapshot();
    const open = live(base).issues!.open.map((i) => (i.number === 10 ? { ...i, assignees: ["erin"], intake: true } : i));
    const shown = applyOverlay(base, live(base, { open }));
    expect([stateOf(shown, "T-10"), issueOf(shown, 10)?.signals.claim]).toEqual(["ready", []]);
  });

  it("keeps the document in the contract's shape", () => {
    const base = snapshot();
    expect(contractProblems(applyOverlay(base, live(base)))).toEqual([]);
  });
});
