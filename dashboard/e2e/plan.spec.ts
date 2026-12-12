import type { Dashboard } from "../src/domain/dashboard";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Plan (ADR-0062): the roadmap board, Now by default, the horizon in the URL.

test("plan of the current stage", async ({ page }) => {
  await openDashboard(page, "/plan");
  await expect(page.getByRole("region", { name: /^Ready/ }).getByText("Document the formulas")).toBeVisible();
  // live states (spec 622): US-04 in review with failing checks, claimed by alice; the Task #20 without a row, claimed by bob
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("checks failing")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("@alice")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("@bob")).toBeVisible();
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
  const inProgress = page.getByRole("region", { name: /^In progress/ });
  await expect(inProgress.getByText("session running")).toBeVisible();
  await expect(inProgress.getByText("claim stale")).toBeVisible();
  await expect(inProgress.locator('[data-slot="spinner"]')).toHaveCount(1);
  await checkState(page, "plan stale claim");
});

test("nothing on the board moves under reduced motion (spec 622, ADR-0036)", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await openDashboard(page, "/plan");
  // T-05's checks run: the line says so, and no spinner turns
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("checks running")).toBeVisible();
  await expect(page.locator('[data-slot="spinner"]')).toHaveCount(0);
});

/** Rowless issues and a done row whose issue is open (spec 622 AC US1/6, US2/2, US2/3). */
function rowless(dashboard: Dashboard) {
  const task = dashboard.issues.find((issue) => issue.number === 20);
  const done = dashboard.items.find((item) => item.id === "US-08");
  const eight = dashboard.issues.find((issue) => issue.number === 8);
  if (!task || !done || !eight) throw new Error("the fixture lacks #20, US-08 or #8");
  task.epic = null; // a Task without an epic: Now
  done.state = "in-progress"; // a done row whose issue is still open
  eight.state = "ready";
  dashboard.issues.push({ ...task, number: 25, title: "Wrong rounding of totals", type: "Bug", state: "ready", signals: { ...task.signals, claim: [] } });
}

test("plan with Bugs and Tasks without a row and a done row still open", async ({ page }) => {
  await openDashboard(page, "/plan", rowless);
  await expect(page.getByRole("region", { name: /^Ready/ }).getByText("Wrong rounding of totals")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("Deferred review findings of #10")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("Import formulas")).toBeVisible();
  await checkState(page, "plan rowless");
});
