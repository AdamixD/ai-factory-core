import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Graph (spec 236, US-22, ADR-0062): the neighbourhood of the default node, two steps with files,
// the trace of a requirement and an unknown node.

test("graph of the default node", async ({ page }) => {
  await openDashboard(page, "/graph");
  await expect(page.getByRole("img", { name: /^Graph of \d+ nodes around US-04/ })).toBeVisible();
  await expect(page.getByRole("region", { name: /^Shown nodes/ }).getByRole("button", { name: /^Select US-04/ })).toHaveAttribute("aria-current", "true");
  await checkState(page, "graph neighbourhood");
});

test("graph two steps away with files", async ({ page }) => {
  await openDashboard(page, "/graph?node=pr:10&depth=2");
  const shown = page.getByRole("region", { name: /^Shown nodes/ });
  await expect(shown.getByRole("button", { name: /^Select PR #30/ })).toBeVisible();
  await page.getByRole("button", { name: "File", exact: true }).click();
  await expect(shown.getByRole("button", { name: /^Select formulas\.py/ })).toBeVisible();
  await checkState(page, "graph two steps with files");
});

test("graph trace of a requirement", async ({ page }) => {
  await openDashboard(page, "/graph?node=FR-90&view=trace");
  await expect(page.getByRole("img", { name: /^Trace of FR-90/ })).toBeVisible();
  await expect(page.getByRole("region", { name: /^Shown nodes/ }).getByRole("button", { name: /^Select formulas\.py/ })).toBeVisible();
  await checkState(page, "graph trace");
});

test("graph of an unknown node", async ({ page }) => {
  await openDashboard(page, "/graph?node=FR-99");
  await expect(page.getByText("This node is not in the graph")).toBeVisible();
  await checkState(page, "graph not found");
  await page.getByRole("button", { name: "Open the default node" }).click();
  await expect(page.getByRole("img", { name: /around US-04/ })).toBeVisible();
});
