import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { FIXED_TIME } from "./clock";
import { checkState, collectUncaughtErrors, expect, expectNoUncaughtErrors, test } from "./state";

// The helper of every end-to-end test (ai-factory-core spec 061 FR-006): the fixed clock, the
// failure on uncaught page errors, the screenshot copy for the ui review, and the guards of
// checkState (a name with letters or digits, once per test, one test per name in a file).
// The tests run in order in one worker (serial: a retry repeats them all).
test.describe.configure({ mode: "serial" });

test("the clock is fixed", async ({ page }) => {
  await page.goto("/settings");
  expect(await page.evaluate(() => new Date().toISOString())).toBe(new Date(FIXED_TIME).toISOString());
});

test("an uncaught error in a page fails the test", async ({ browser }) => {
  // A context of its own, so the seeded error does not reach this test's fixture.
  const context = await browser.newContext();
  try {
    const errors = collectUncaughtErrors(context);
    const page = await context.newPage();
    await page.goto("/settings");
    expectNoUncaughtErrors(errors);
    // A script that throws (a timer would not do: the fixed clock runs timers and logs their errors).
    await page.evaluate(() => {
      const script = document.createElement("script");
      script.textContent = 'throw new Error("seeded page error");';
      document.body.append(script);
    });
    await expect.poll(() => errors.join("\n")).toContain("seeded page error");
    expect(() => expectNoUncaughtErrors(errors)).toThrow("uncaught errors in the page");
  } finally {
    await context.close();
  }
});

test("a state name needs letters or digits", async ({ page }) => {
  await page.goto("/settings");
  await expect(checkState(page, " – ")).rejects.toThrow("has no letters or digits");
});

test("a state is checked once per test and copied for the ui review", async ({ page }, testInfo) => {
  await page.goto("/settings");
  await expect(page.getByRole("heading", { level: 1, name: "Settings" })).toBeVisible();
  const directory = await mkdtemp(path.join(tmpdir(), "af-shots-"));
  const before = process.env.AF_SCREENSHOTS;
  process.env.AF_SCREENSHOTS = directory;
  try {
    await checkState(page, "guard, settings");
    const copy = await readFile(path.join(directory, testInfo.project.name, "check-state", "guard-settings.png"));
    expect(copy.subarray(1, 4).toString()).toBe("PNG");
  } finally {
    if (before === undefined) delete process.env.AF_SCREENSHOTS;
    else process.env.AF_SCREENSHOTS = before;
    await rm(directory, { recursive: true, force: true });
  }
  await expect(checkState(page, "Guard: settings")).rejects.toThrow("is checked twice in one test");
});

test("another test of the file cannot reuse the state name", async ({ page }) => {
  await page.goto("/settings");
  await expect(checkState(page, "guard settings")).rejects.toThrow("is already used by another test");
});
