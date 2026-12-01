import { checkState, expect, test } from "./state";

// The guards of checkState (ai-factory-core spec 061 FR-006): every state has a name with letters
// or digits, is checked once per test, and belongs to one test of its file, so two tests never
// write the same baseline. The tests of this file run in order in one worker.
test("a state name needs letters or digits", async ({ page }) => {
  await page.goto("/settings");
  await expect(checkState(page, " – ")).rejects.toThrow("has no letters or digits");
});

test("a state is checked once per test", async ({ page }) => {
  await page.goto("/settings");
  await expect(page.getByRole("heading", { level: 1, name: "Settings" })).toBeVisible();
  await checkState(page, "guard, settings");
  await expect(checkState(page, "Guard: settings")).rejects.toThrow("is checked twice in one test");
});

test("another test of the file cannot reuse the state name", async ({ page }) => {
  await page.goto("/settings");
  await expect(checkState(page, "guard settings")).rejects.toThrow("is already used by another test");
});
