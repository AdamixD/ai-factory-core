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
