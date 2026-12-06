import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// My branch (ADR-0062, the local mode only): the Spec Kit step of the current branch.

test("my branch at the implement step", async ({ page }) => {
  await openDashboard(page, "/branch");
  await expect(page.locator('li[aria-current="step"]')).toContainText("Implement");
  await checkState(page, "my branch");
});

test("my branch on develop", async ({ page }) => {
  await openDashboard(page, "/branch", (dashboard) => {
    Object.assign(dashboard.status.branch, { name: "develop", type: null, issue: null, path: null });
    dashboard.status.feature = null;
  });
  await expect(page.getByText("No work branch")).toBeVisible();
  await checkState(page, "my branch without a work branch");
});

test("my branch in a snapshot", async ({ page }) => {
  await openDashboard(page, "/branch", (dashboard) => {
    dashboard.generated.mode = "snapshot";
  });
  await expect(page.getByText("Only in the local mode")).toBeVisible();
  await checkState(page, "my branch in a snapshot");
});
