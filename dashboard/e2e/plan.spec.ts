import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Plan (ADR-0062): the roadmap board, Now by default, the horizon in the URL.

test("plan of the current stage", async ({ page }) => {
  await openDashboard(page, "/plan");
  await expect(page.getByRole("region", { name: /^Ready/ }).getByText("Document the formulas")).toBeVisible();
  // live states (spec 622): US-04 in review, claimed by alice; the Task #20 without a row, claimed by bob
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("in review · checks failing · @alice")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("claimed by @bob")).toBeVisible();
  await checkState(page, "plan now");
  await page.getByRole("button", { name: "Next" }).click();
  await expect(page).toHaveURL(/horizon=Next/);
  await expect(page.getByRole("region", { name: /^Planned/ }).getByText("Export formulas")).toBeVisible();
  await checkState(page, "plan next");
});

test("plan with a stale claim and a running session", async ({ page }) => {
  await openDashboard(page, "/plan?horizon=Next", (dashboard) => {
    const six = dashboard.issues.find((issue) => issue.number === 6);
    if (!six) throw new Error("the fixture has no issue #6");
    six.signals = { ...six.signals, claim: ["carol"], stale_claim: true, session: "running" };
  });
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("session running · @carol · the claim is stale")).toBeVisible();
  await checkState(page, "plan stale claim");
});
