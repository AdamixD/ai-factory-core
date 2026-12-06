import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Registers (ADR-0062): FR/NFR, ADR, CR and the open deferred findings as data tables.

test("the registers", async ({ page }) => {
  await openDashboard(page, "/requirements");
  await expect(page.getByText("deprecated (→ FR-01)")).toBeVisible();
  await checkState(page, "requirements");
  await page.getByRole("link", { name: "Decisions" }).click();
  await expect(page.getByText("Formulas as data")).toBeVisible();
  await checkState(page, "decisions");
  await page.getByRole("link", { name: "Change requests" }).click();
  await expect(page.getByText("Formulas replace old formulas")).toBeVisible();
  await checkState(page, "change requests");
  await page.getByRole("link", { name: "Deferred findings" }).click();
  await expect(page.getByText("Deferred review findings of #10")).toBeVisible();
  await checkState(page, "deferred findings");
});

test("a search that matches nothing", async ({ page }) => {
  await openDashboard(page, "/requirements");
  await page.getByRole("searchbox").fill("nothing like this");
  await expect(page.getByText("No results")).toBeVisible();
  await checkState(page, "requirements no results");
});
