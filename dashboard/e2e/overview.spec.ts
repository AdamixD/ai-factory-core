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
