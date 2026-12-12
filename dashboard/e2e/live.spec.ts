import type { Dashboard, PullRequest } from "../src/domain/dashboard";
import { openDashboard, openIssues } from "./scenario";
import { checkState, expect, test } from "./state";

// The live read of the published dashboard (US-41, ADR-0084): on a snapshot of a public
// repository the open pull requests come from the GitHub REST API, each panel names its source,
// and a refused or failed read keeps the snapshot with a banner.

const snapshot = (dashboard: Dashboard) => {
  dashboard.generated.mode = "snapshot";
  dashboard.generated.branch = "develop";
};

/** Today: #30 merged since the snapshot, #31 failing now, and #34 opened after it for an issue the snapshot does not list. */
function today(dashboard: Dashboard): PullRequest[] {
  const kept = dashboard.github.pull_requests.filter((pr) => pr.number !== 30);
  const first = kept[0];
  if (!first) throw new Error("the fixture has no open pull request but #30");
  const opened: PullRequest = {
    ...first,
    number: 34,
    title: "Show the formula history",
    branch: "feat/42-formula-history",
    author: "grace",
    checks: "pending",
    draft: false,
    updated_at: "2026-01-15T08:58:00Z",
  };
  return [...kept.map((pr) => (pr.number === 31 ? { ...pr, checks: "failure" as const } : pr)), opened];
}

test("work in progress, live", async ({ page }) => {
  const opened = await openDashboard(page, "/work", snapshot, { live: today });
  await expect(page.getByText("Show the formula history")).toBeVisible();
  await expect(page.getByText(/^live, /)).toBeVisible();
  await expect(page.getByText("Collisions with pull requests opened after the snapshot appear with the next snapshot.")).toBeVisible();
  await expect(page.getByRole("row", { name: /#30/ })).toHaveCount(0);
  // #30 merged since the snapshot: its collision with #31 is hidden, the union of #31 and #32 stays.
  await expect(page.getByText("#30 and #31 change the same files")).toHaveCount(0);
  await expect(page.getByText("#31 and #32 share only union files")).toBeVisible();
  // review, Spec Kit, item and epic come with the next snapshot (spec 620)
  await expect(page.getByRole("row", { name: /#34/ }).getByText("–, next snapshot")).toHaveCount(4);
  expect(opened.github.filter((url) => url !== "/rate_limit")).toHaveLength(2 + 2 * 4); // the list, the open issues, then check runs and statuses of #31 to #34
  await checkState(page, "work in progress live");
});

test("overview, live", async ({ page }) => {
  await openDashboard(page, "/", snapshot, { live: today });
  // the epics panel and the blockers both read the live pull requests (spec 687)
  await expect(page.getByText(/snapshot of develop @ 89de024, .+ · live, /)).toHaveCount(2);
  await expect(page.getByRole("link", { name: /#31 / })).toBeVisible();
  await checkState(page, "overview live");
});

test("refresh shows what GitHub lists now", async ({ page }) => {
  let refreshed = false;
  // After the first read, #34 got its first check result and #32 was merged.
  const later = (dashboard: Dashboard) =>
    today(dashboard)
      .filter((pr) => !refreshed || pr.number !== 32)
      .map((pr) => (refreshed && pr.number === 34 ? { ...pr, checks: "success" as const, title: "Show the formula history (ready)" } : pr));
  await openDashboard(page, "/work", snapshot, { live: later });
  await expect(page.getByText("Show the formula history")).toBeVisible();
  refreshed = true;
  await page.getByRole("button", { name: "Refresh" }).click();
  await expect(page.getByText("Show the formula history (ready)")).toBeVisible();
  await expect(page.getByRole("row", { name: /#32/ })).toHaveCount(0);
  await expect(page.getByRole("row", { name: /#34/ }).getByText("Passing")).toBeVisible();
  await expect(page.getByRole("button", { name: "Refresh" })).toBeEnabled();
  await checkState(page, "work in progress refreshed");
});

test("the request limit keeps the snapshot", async ({ page }) => {
  await openDashboard(page, "/work", snapshot, {
    github: { status: 403, body: { message: "API rate limit exceeded" }, headers: { "X-RateLimit-Remaining": "0", "X-RateLimit-Reset": String(Date.parse("2026-01-15T09:42:00Z") / 1000) } },
  });
  await expect(page.getByText("GitHub's limit for reads without sign-in is used up")).toBeVisible();
  await expect(page.getByRole("button", { name: "Refresh" })).toBeDisabled();
  await expect(page.getByText("live, ")).toHaveCount(0);
  await checkState(page, "work in progress limit");
});

test("a repository GitHub does not show keeps the snapshot", async ({ page }) => {
  await openDashboard(page, "/work", snapshot, { github: { status: 404, body: { message: "Not Found" } } });
  await expect(page.getByText("GitHub does not show this repository")).toBeVisible();
  await checkState(page, "work in progress not found");
});

test("no connection keeps the snapshot", async ({ page }) => {
  await openDashboard(page, "/work", snapshot, { github: "offline" });
  await expect(page.getByText("GitHub could not be reached")).toBeVisible();
  await expect(page.getByRole("button", { name: "Refresh" })).toBeEnabled();
  await checkState(page, "work in progress offline");
});

test("the local mode never asks GitHub", async ({ page }) => {
  const opened = await openDashboard(page, "/work");
  await expect(page.getByText(/^local, /).first()).toBeVisible();
  await expect(page.getByRole("button", { name: "Refresh" })).toHaveCount(0);
  expect(opened.github).toEqual([]);
  expect(opened.offsite).toEqual([]);
  await checkState(page, "work in progress local source");
});

test("plan, live", async ({ page }) => {
  // Since the snapshot: #30 merged (US-04 keeps #33 in review), T-10 was claimed by dave and US-06's issue #6
  // was closed, so the live list no longer holds it (spec 622).
  await openDashboard(page, "/plan", snapshot, {
    live: today,
    issues: (dashboard) =>
      openIssues(dashboard)
        .filter((issue) => issue.number !== 6)
        .map((issue) => (issue.number === 10 ? { ...issue, assignees: ["dave"] } : issue)),
  });
  // The live claim moves T-10 from Defined to In progress, and the closed #6 moves US-06 to Done (spec 687 R5).
  const inProgress = page.getByRole("region", { name: /^In progress/ });
  await expect(inProgress.getByText("Document the formulas")).toBeVisible();
  await expect(inProgress.getByText("@dave")).toBeVisible();
  await expect(page.getByRole("region", { name: /^Defined/ }).getByText("Document the formulas")).toHaveCount(0);
  await expect(page.getByRole("region", { name: /^Done/ }).getByText("Later formulas")).toBeVisible();
  await expect(page.getByText(/^snapshot of develop @ 89de024, .+ · live, /)).toBeVisible();
  await checkState(page, "plan live");
});
