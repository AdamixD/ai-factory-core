import type { Page } from "@playwright/test";
import { releaseChanges } from "../src/test/changes";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Overview, the landing view (ADR-0062): where we are, what blocks, what comes next, the release.

test("overview in the local mode", async ({ page }) => {
  await openDashboard(page, "/");
  await expect(page.getByRole("heading", { level: 1, name: "Overview" })).toBeVisible();
  // On the branch card: the repository line under the header names the branch too (spec 579).
  await expect(page.locator('[data-slot="card"]').getByText("feat/4-edit-formulas")).toBeVisible();
  await checkState(page, "overview local");
});

test("overview epics and items (spec 687)", async ({ page }) => {
  await openDashboard(page, "/");
  await page.getByRole("button", { name: /^E3 ?Core v0\.2\.0$/ }).click();
  await expect(page.getByText("Clean up the old formulas")).toBeVisible();
  await checkState(page, "overview epics", { region: page.locator("section").filter({ has: page.getByRole("heading", { name: "Epics and items" }) }) });
  await page.getByRole("button", { name: "All" }).click();
  await expect(page).toHaveURL(/epics=all/);
  await page.getByRole("link", { name: "Open on Plan" }).click();
  await expect(page).toHaveURL(/\/plan\?epic=/);
  await expect(page.getByRole("button", { name: /^Epic/ })).toContainText("E3 Core v0.2.0");
});

test("overview with a done epic expanded and no planned epic (spec 687 AC US5/3)", async ({ page }) => {
  await openDashboard(page, "/?epics=done", (dashboard) => {
    const epic = dashboard.items.find((item) => item.id === "E3");
    if (!epic) throw new Error("the fixture has no E3");
    epic.state = "done";
  });
  await page.getByRole("button", { name: /^E3 ?Core v0\.2\.0$/ }).click();
  await expect(page.getByText("Clean up the old formulas")).toBeVisible();
  const panel = page.locator("section").filter({ has: page.getByRole("heading", { name: "Epics and items" }) });
  await checkState(page, "overview done epic", { region: panel });
  await page.getByRole("button", { name: "Planned" }).click();
  await expect(page.getByText("No epic is planned.")).toBeVisible();
  await checkState(page, "overview no planned epic", { region: panel });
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

test("overview with cut github lists", async ({ page }) => {
  // Only lists GitHub actually cut are named, one line each (spec 601): more open pull requests and
  // issues than read, and a pull request whose changed files are not all listed.
  await openDashboard(page, "/", (dashboard) => {
    Object.assign(dashboard.github, { truncated: true, cut: { pull_requests: true, issues: true, files: [30] } });
  });
  await expect(page.getByText("Some GitHub lists are incomplete")).toBeVisible();
  await expect(page.getByText("GitHub has more open pull requests than the 100 shown here.")).toBeVisible();
  await expect(page.getByText("Not every changed file of pull request #30 is listed; its collisions may be incomplete.")).toBeVisible();
  await expect(page.getByText(/GitHub has more open issues than the 200 read here/)).toBeVisible();
  await checkState(page, "overview github cut");
  await page.getByRole("button", { name: "PL, Polski" }).click();
  await expect(page.getByText("Niektóre listy z GitHuba są niepełne")).toBeVisible();
  await checkState(page, "overview github cut in polish");
});

test("overview in Polish", async ({ page }) => {
  await openDashboard(page, "/");
  await page.getByRole("button", { name: "PL, Polski" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Przegląd" })).toBeVisible();
  await checkState(page, "overview in polish");
});

/** Overview's Release section: at the foot of the page and taller than the viewport, so states compare it whole. */
const releaseSection = (page: Page) => page.locator("section").filter({ has: page.getByRole("heading", { level: 2, name: "Release" }) });

test("overview release paged", async ({ page }) => {
  // Every change since the release in the data table (spec 575): 59 changes, page 2 of 3.
  await openDashboard(page, "/?page=2", (dashboard) => {
    dashboard.release.since = releaseChanges(59);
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
    dashboard.release.since = releaseChanges(1000);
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
    dashboard.release.since = releaseChanges(100);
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
  // On the branch card: the repository line under the header names the branch too (spec 579).
  await expect(page.locator('[data-slot="card"]').getByText("feat/4-edit-formulas")).toBeVisible();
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

test("overview with nothing blocking (spec 643)", async ({ page }) => {
  // no closed gate, no failing checks, no collision and no decision that waits: one calm line, no tint
  await openDashboard(page, "/", (dashboard) => {
    dashboard.status.gates = [];
    dashboard.github.pull_requests = dashboard.github.pull_requests.map((pr) => ({ ...pr, checks: "success" }));
    dashboard.collisions = [];
    dashboard.requirements = dashboard.requirements.map((row) => ({ ...row, status: "accepted" }));
  });
  await expect(page.getByText("Nothing blocks the work.")).toBeVisible();
  await checkState(page, "overview nothing blocks");
});
