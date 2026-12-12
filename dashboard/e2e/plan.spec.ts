import type { Dashboard } from "../src/domain/dashboard";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Plan (ADR-0062, spec 687): every open item by its live state, whatever its horizon; the epic, horizon and type
// filters and the Done column's period in the URL.

test("plan board by state", async ({ page }) => {
  await openDashboard(page, "/plan");
  await expect(page.getByRole("region", { name: /^Defined/ }).getByText("Document the formulas")).toBeVisible();
  // live states (spec 622): US-04 in review with failing checks, claimed by alice; US-06 of Next in progress by its branch
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("checks failing")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("@alice")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("Later formulas")).toBeVisible();
  await expect(page.getByRole("region", { name: /^Done/ }).getByText("Rounding error")).toBeVisible();
  await expect(page.getByText("1 deferred-findings Task is not shown.")).toBeVisible();
  await checkState(page, "plan board");
});

test("plan filtered by epic, horizon, type and period", async ({ page }) => {
  await openDashboard(page, "/plan");
  await page.getByRole("button", { name: /^Epic/ }).click();
  await page.getByRole("menuitemcheckbox", { name: "E3 Core v0.2.0" }).click();
  await page.keyboard.press("Escape");
  await expect(page).toHaveURL(/epic=/);
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("No item here matches the filters.")).toBeVisible();
  await page.getByRole("button", { name: /^Type/ }).click();
  await page.getByRole("menuitemcheckbox", { name: "Bug" }).click();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("Edit formulas (ADR-0001)")).toHaveCount(0);
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("Crash")).toBeVisible();
  await page.getByRole("combobox", { name: "Done in" }).click();
  await page.getByRole("option", { name: "Last 7 days" }).click();
  await expect(page).toHaveURL(/done=/);
  await checkState(page, "plan filtered");
  await page.getByRole("button", { name: "Reset" }).click();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("Later formulas")).toBeVisible();
});

test("plan of one horizon, and no card matching the filters", async ({ page }) => {
  await openDashboard(page, "/plan?horizon=Next");
  await expect(page.getByRole("region", { name: /^To do/ }).getByText("Export formulas")).toBeVisible();
  await checkState(page, "plan next");
  await openDashboard(page, '/plan?epic=["none"]&type=["Bug"]');
  await expect(page.getByText("No item matches the epic, horizon and type filters.")).toBeVisible();
  await checkState(page, "plan no match");
});

test("plan drops unknown filter values (spec 687 AC US2/5)", async ({ page }) => {
  await openDashboard(page, '/plan?epic=["E99"]&horizon=["Soon"]&type=["Epic"]&done=v9');
  await expect(page.getByRole("region", { name: /^In review/ }).getByText("Crash")).toBeVisible();
  await expect(page.getByRole("button", { name: "Reset" })).toHaveCount(0);
  await checkState(page, "plan unknown filters");
});

test("plan done since a chosen release, and without a release tag (spec 687 AC US3/2, US3/4)", async ({ page }) => {
  await openDashboard(page, "/plan?done=v0.0.9", (dashboard) => {
    dashboard.release.tags = [{ tag: "v0.0.9", date: "2025-11-01T10:00:00Z" }, ...(dashboard.release.tags ?? [])];
    dashboard.merged.push({ sha: "e8", date: "2025-11-19T10:00:00Z", subject: "feat: #8 import formulas (#9)", type: "feat", issue: 8, pull_request: 9, files: [], released_in: "v0.1.0" });
  });
  const done = page.getByRole("region", { name: /^Done/ });
  await expect(done.getByText("Import formulas")).toBeVisible(); // released in v0.1.0, after v0.0.9
  await expect(done.getByRole("combobox", { name: "Done in" })).toHaveText(/Since v0\.0\.9/);
  await checkState(page, "plan done since a release");
  await openDashboard(page, "/plan", (dashboard) => {
    dashboard.release.tags = [];
  });
  await expect(page.getByRole("region", { name: /^Done/ }).getByRole("combobox", { name: "Done in" })).toHaveText(/Last 30 days/);
  await checkState(page, "plan without a release tag");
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

/** Rowless issues, a done row whose issue is open and a row that waits (spec 622 AC US1/6, US2/2, US2/3; spec 687 US4). */
function rowless(dashboard: Dashboard) {
  const task = dashboard.issues.find((issue) => issue.number === 20);
  const done = dashboard.items.find((item) => item.id === "US-08");
  const eight = dashboard.issues.find((issue) => issue.number === 8);
  const seven = dashboard.items.find((item) => item.id === "US-07");
  if (!task || !done || !eight || !seven) throw new Error("the fixture lacks #20, US-08, #8 or US-07");
  done.state = "in-progress"; // a done row whose issue is still open
  eight.state = "ready";
  seven.after = ["US-06"];
  dashboard.issues.push({ ...task, epic: null, number: 25, title: "Wrong rounding of totals", type: "Bug", state: "ready", signals: { ...task.signals, claim: [] } });
}

test("plan with Bugs and Tasks without a row, a done row still open and a waiting row", async ({ page }) => {
  await openDashboard(page, "/plan", rowless);
  await expect(page.getByRole("region", { name: /^Defined/ }).getByText("Wrong rounding of totals")).toBeVisible();
  await expect(page.getByRole("region", { name: /^In progress/ }).getByText("Import formulas")).toBeVisible();
  await expect(page.getByText("Deferred review findings of #10")).toHaveCount(0);
  await expect(page.getByRole("region", { name: /^To do/ }).getByText("Waits for")).toBeVisible();
  await checkState(page, "plan rowless");
});
