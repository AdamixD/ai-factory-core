import { jiraTracker } from "../src/test/tracker";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Work in progress (ADR-0062): open pull requests and their collisions.

test("work in progress with collisions", async ({ page }) => {
  await openDashboard(page, "/work");
  await expect(page.getByText("#30 and #31 change the same files")).toBeVisible();
  await expect(page.getByRole("table")).toBeVisible();
  await checkState(page, "work in progress");
  await page.getByRole("button", { name: /^Checks/ }).first().click();
  await page.getByRole("menuitemcheckbox", { name: /Failing/ }).click();
  await page.keyboard.press("Escape");
  // The menu has closed and released the page (no scroll lock left), so the layout is settled.
  await expect(page.getByRole("menu")).toHaveCount(0);
  await expect(page.locator("html")).not.toHaveAttribute("style", /overflow|padding/);
  await expect(page.locator("body")).not.toHaveAttribute("style", /overflow|padding/);
  await expect(page).toHaveURL(/checks=[^&]*failure/);
  await expect(page.getByRole("row")).toHaveCount(3);
  await checkState(page, "failing pull requests");
});

test("no open pull request", async ({ page }) => {
  await openDashboard(page, "/work", (dashboard) => {
    dashboard.github.pull_requests = [];
    dashboard.collisions = [];
  });
  await expect(page.getByText("No open pull requests")).toBeVisible();
  await checkState(page, "no open pull requests");
});

// The item and the epic of each pull request, with filters in the URL (spec 620).

test("work filtered by epic", async ({ page }) => {
  await openDashboard(page, "/work");
  await page.getByRole("button", { name: /^Epic/ }).first().click();
  await page.getByRole("menuitemcheckbox", { name: /^E3/ }).click();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("menu")).toHaveCount(0);
  await expect(page.locator("html")).not.toHaveAttribute("style", /overflow|padding/);
  await expect(page.locator("body")).not.toHaveAttribute("style", /overflow|padding/);
  await expect(page).toHaveURL(/epic=[^&]*E3/);
  await expect(page.getByRole("row")).toHaveCount(5);
  await checkState(page, "work filtered by epic");
});

test("work filtered by item, kept after a reload", async ({ page }) => {
  await openDashboard(page, "/work?item=US-04");
  const table = page.getByRole("table", { name: "Open pull requests" });
  await expect(table.getByRole("row")).toHaveCount(3);
  await page.reload();
  await expect(table.getByRole("row")).toHaveCount(3);
  await expect(table.getByRole("link", { name: "#31" })).toHaveCount(0);
  await checkState(page, "work filtered by item");
});

test("work filtered by an item without open pull requests", async ({ page }) => {
  await openDashboard(page, "/work?item=US-06");
  await expect(page.getByText("No results")).toBeVisible();
  await expect(page.getByRole("button", { name: /^Item/ }).first()).toContainText("US-06");
  await checkState(page, "work filtered by an item without open pull requests");
});

test("a pull request whose branch names no issue", async ({ page }) => {
  await openDashboard(page, "/work", (dashboard) => {
    const last = dashboard.github.pull_requests.find((pr) => pr.number === 33);
    if (last) Object.assign(last, { branch: "dependabot/npm/vite-8", issue: null, item: null, title: "build: bump vite" });
    dashboard.collisions = dashboard.collisions.filter((collision) => !collision.pull_requests.includes(33));
  });
  const row = page.getByRole("row", { name: /#33/ });
  await expect(row.getByText("build: bump vite")).toBeVisible();
  await expect(row.getByText("–", { exact: true })).toHaveCount(3); // Spec Kit, item and epic
  await checkState(page, "work with a pull request without an issue");
});

test("the Jira key after the item and the epic (spec 621)", async ({ page }) => {
  await openDashboard(page, "/work", (dashboard) => {
    dashboard.tracker = jiraTracker();
  });
  const table = page.getByRole("table", { name: "Open pull requests" });
  await expect(table.getByRole("link", { name: "Jira ticket FIN-2" }).first()).toHaveAttribute("href", "https://example.atlassian.net/browse/FIN-2");
  await table.scrollIntoViewIfNeeded();
  await checkState(page, "work with Jira keys");
});

test("the Jira keys are missing (spec 621)", async ({ page }) => {
  await openDashboard(page, "/work", (dashboard) => {
    dashboard.tracker = jiraTracker("no report (the artifact has expired)");
  });
  await expect(page.getByText("Jira keys: no report (the artifact has expired)")).toBeVisible();
  await checkState(page, "work without Jira keys");
});
