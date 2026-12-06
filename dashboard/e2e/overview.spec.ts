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

test("the document cannot be read", async ({ page }) => {
  await page.route("**/dashboard.json", (route) => route.fulfill({ status: 404, body: "not found" }));
  await page.goto("/#/");
  await expect(page.getByText("The dashboard could not be loaded")).toBeVisible();
  await checkState(page, "load error");
});
