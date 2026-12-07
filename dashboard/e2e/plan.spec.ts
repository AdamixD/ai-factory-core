import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Plan (ADR-0062): the roadmap board, Now by default, the horizon in the URL.

test("plan of the current stage", async ({ page }) => {
  await openDashboard(page, "/plan");
  await expect(page.getByRole("region", { name: /^Ready/ }).getByText("Document the formulas")).toBeVisible();
  await checkState(page, "plan now");
  await page.getByRole("button", { name: "Next" }).click();
  await expect(page).toHaveURL(/horizon=Next/);
  await expect(page.getByRole("region", { name: /^Planned/ }).getByText("Export formulas")).toBeVisible();
  await checkState(page, "plan next");
});
