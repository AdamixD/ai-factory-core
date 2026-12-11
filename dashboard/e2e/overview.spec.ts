import type { Page } from "@playwright/test";
import type { Change, Dashboard } from "../src/domain/dashboard";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Overview, the landing view (ADR-0062): where we are, what blocks, what comes next, the release.

test("overview in the local mode", async ({ page }) => {
  await openDashboard(page, "/");
  await expect(page.getByRole("heading", { level: 1, name: "Overview" })).toBeVisible();
  await expect(page.getByText("feat/4-edit-formulas")).toBeVisible();
  await checkState(page, "overview local");
});

test("overview of a snapshot without GitHub", async ({ page }) => {
  await openDashboard(page, "/", (dashboard) => {
    dashboard.generated.mode = "snapshot";
    Object.assign(dashboard.github, { available: false, reason: "gh (GitHub CLI) is not installed", pull_requests: [], deferred: [], bugs: [] });
    dashboard.collisions = [];
  });
  await expect(page.getByText("GitHub data is unavailable")).toBeVisible();
  await expect(page.getByRole("link", { name: "Open my branch" })).toHaveCount(0);
  await checkState(page, "overview snapshot without github");
});

test("overview in Polish", async ({ page }) => {
  await openDashboard(page, "/");
  await page.getByRole("button", { name: "PL, Polski" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Przegląd" })).toBeVisible();
  await checkState(page, "overview in polish");
});

/** `n` changes since the release, newest first; change 1 is a direct commit without a type or a pull request. */
function changes(dashboard: Dashboard, n: number): Change[] {
  const [template] = dashboard.release.since;
  if (!template) throw new Error("the fixture has no change since the release");
  return Array.from({ length: n }, (_, index) => {
    const number = n - index;
    if (number === 1) return { ...template, sha: "0000001", issue: null, pull_request: null, subject: "direct commit 1", type: null };
    const type = (["feat", "fix", "docs"] as const)[number % 3] ?? "feat";
    return { ...template, sha: String(number).padStart(7, "0"), issue: 100 + number, pull_request: 1000 + number,
      subject: `${type}: #${100 + number} change ${number} (#${1000 + number})`, type };
  });
}

/** Overview's Release section: at the foot of the page and taller than the viewport, so states compare it whole. */
const releaseSection = (page: Page) => page.locator("section").filter({ has: page.getByRole("heading", { level: 2, name: "Release" }) });

test("overview release paged", async ({ page }) => {
  // Every change since the release in the data table (spec 575): 59 changes, page 2 of 3.
  await openDashboard(page, "/?page=2", (dashboard) => {
    dashboard.release.since = changes(dashboard, 59);
    dashboard.release.since_total = 59;
  });
  await expect(page.getByText("59 changes since")).toBeVisible();
  const table = page.getByRole("table", { name: "Changes since the release" });
  await expect(table.getByRole("row")).toHaveCount(26);
  await expect(table.getByRole("link", { name: /#1034/ })).toBeVisible();
  await expect(page.getByText("Page 2 of 3")).toBeVisible();
  await checkState(page, "overview release paged", { region: releaseSection(page) });
});

test("overview release cut, filtered and searched", async ({ page }) => {
  // A tag and more changes than the document lists (spec 575 US2): the true total, the type filter
  // and the search, chosen in the toolbar and kept in the URL.
  await openDashboard(page, "/", (dashboard) => {
    dashboard.release.since = changes(dashboard, 1000);
    dashboard.release.since_total = 1234;
  });
  await expect(page.getByText("Newest 1,000 of 1,234 changes since")).toBeVisible();
  const section = releaseSection(page);
  await section.getByRole("button", { name: /^Type/ }).first().click(); // the filter, not the sort header
  await page.getByRole("menuitemcheckbox", { name: /^fix/ }).click();
  await page.keyboard.press("Escape");
  await section.getByRole("searchbox", { name: "Search the changes" }).fill("change 99");
  await expect(page).toHaveURL(/q=change(\+|%20)99/);
  await expect(page).toHaveURL(/type=/);
  const table = section.getByRole("table", { name: "Changes since the release" });
  await expect(table.getByRole("row")).toHaveCount(4); // the fixes 997, 994 and 991
  await checkState(page, "overview release cut, filtered and searched", { region: section });
});

test("overview release without a tag, a change without a type", async ({ page }) => {
  // No release tag: the newest 100 of the true total (spec 575 US2), here only the direct commit.
  await openDashboard(page, `/?type=${encodeURIComponent(JSON.stringify(["-"]))}`, (dashboard) => {
    dashboard.release.latest = null;
    dashboard.release.since = changes(dashboard, 100);
    dashboard.release.since_total = 140;
  });
  await expect(page.getByText("No release yet.")).toBeVisible();
  await expect(page.getByText("Newest 100 of 140 changes")).toBeVisible();
  const table = page.getByRole("table", { name: "Changes since the release" });
  await expect(table.getByRole("row")).toHaveCount(2);
  await expect(table.getByText("No type")).toBeVisible();
  await expect(table.getByText("–")).toBeVisible();
  await checkState(page, "overview release without a tag", { region: releaseSection(page) });
});

test("the page while the document loads", async ({ page }) => {
  let release: () => void = () => undefined;
  const answered = new Promise<void>((resolve) => (release = resolve));
  await page.route("**/dashboard.json", async (route) => {
    await answered;
    await route.fulfill({ status: 404, body: "" });
  });
  await page.goto("/#/");
  await expect(page.getByRole("heading", { level: 1, name: "Overview" })).toBeVisible();
  await expect(page.getByRole("status", { name: "Loading the dashboard" })).toBeVisible();
  await checkState(page, "loading");
  release();
});

for (const [path, name, heading] of [
  ["/plan", "plan loading", "Plan"],
  ["/work", "work in progress loading", "Work in progress"],
  ["/requirements", "requirements loading", "Requirements"],
] as const) {
  test(`${heading} while the document loads`, async ({ page }) => {
    let release: () => void = () => undefined;
    const answered = new Promise<void>((resolve) => (release = resolve));
    await page.route("**/dashboard.json", async (route) => {
      await answered;
      await route.fulfill({ status: 404, body: "" });
    });
    await page.goto(`/#${path}`);
    await expect(page.getByRole("heading", { level: 1, name: heading })).toBeVisible();
    await expect(page.getByRole("status", { name: /^Loading/ })).toHaveCount(1);
    await expect(page.getByRole("status", { name: /^Loading/ })).toBeVisible();
    await checkState(page, name);
    release();
  });
}

test("a refresh fails after a load", async ({ page }) => {
  let calls = 0;
  await openDashboard(page, "/");
  await expect(page.getByText("feat/4-edit-formulas")).toBeVisible();
  await page.unroute("**/dashboard.json");
  await page.route("**/dashboard.json", async (route) => {
    calls += 1;
    await route.fulfill({ status: 500, body: "" });
  });
  // The page asks again every 5 s and at once when the tab becomes visible again.
  await page.evaluate(() => document.dispatchEvent(new Event("visibilitychange")));
  await expect(page.getByText("The latest refresh failed")).toBeVisible();
  expect(calls).toBeGreaterThan(0);
  await expect(page.getByRole("heading", { level: 1, name: "Overview" })).toBeVisible();
  await checkState(page, "refresh failed");
});

test("the document cannot be read", async ({ page }) => {
  await page.route("**/dashboard.json", (route) => route.fulfill({ status: 404, body: "not found" }));
  await page.goto("/#/");
  await expect(page.getByText("The dashboard could not be loaded")).toBeVisible();
  await expect(page.getByRole("heading", { level: 1, name: "Overview" })).toBeVisible();
  await checkState(page, "load error");
});
