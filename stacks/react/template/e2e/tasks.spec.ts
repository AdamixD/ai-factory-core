import AxeBuilder from "@axe-core/playwright";
import { expect, type Locator, type Page, test } from "@playwright/test";

// Every page test ends with an accessibility scan (WCAG 2.1 A and AA); any violation
// fails (ai-factory-core ADR-0024). The projects run each test in light and in dark mode.
async function expectAccessible(page: Page) {
  // scan the settled state, not a frame of an enter animation (looping ones never settle)
  await page.waitForFunction(() =>
    document
      .getAnimations()
      .filter((animation) => animation.effect?.getComputedTiming().endTime !== Infinity)
      .every((animation) => animation.playState !== "running"),
  );
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  expect(results.violations).toEqual([]);
}

test("lists, validates and adds tasks", async ({ page }, testInfo) => {
  await page.goto("/");
  const table = page.getByRole("table", { name: "Tasks" });
  await expect(table).toBeVisible();
  await expect(page.locator("html")).toHaveClass(testInfo.project.name === "dark" ? /\bdark\b/ : /^(?!.*\bdark\b)/);
  await expect(table.getByRole("row")).toHaveCount(3);
  // The layout must give the content room: a collapsed container is a design bug.
  const box = await table.boundingBox();
  expect(box?.width ?? 0).toBeGreaterThan(300);

  await page.getByRole("button", { name: "New task" }).click();
  const dialog = page.getByRole("dialog", { name: "New task" });
  await dialog.getByRole("button", { name: "Add task" }).click();
  await expect(dialog.getByRole("alert")).toHaveText("Enter a title");
  await expectAccessible(page);

  await dialog.getByLabel("Title").fill("Review the prototype");
  await dialog.getByRole("button", { name: "Add task" }).click();
  await expect(dialog).toBeHidden();
  await expect(table.getByRole("row")).toHaveCount(4);
  await expect(table).toContainText("Review the prototype");
  await expect(page.getByText("Task added")).toBeVisible();

  await expectAccessible(page);
});

test("the mode toggle switches the colour mode for the session", async ({ page }, testInfo) => {
  await page.goto("/");
  const html = page.locator("html");
  const dark = /\bdark\b/;
  const light = /^(?!.*\bdark\b)/;
  // The project's colour scheme is the system preference the app starts from.
  const startsDark = testInfo.project.name === "dark";
  await page.getByRole("button", { name: startsDark ? "Switch to light mode" : "Switch to dark mode" }).click();
  await expect(html).toHaveClass(startsDark ? light : dark);
  await page.reload();
  await expect(page.getByRole("button", { name: startsDark ? "Switch to dark mode" : "Switch to light mode" })).toBeVisible();
  await expect(html).toHaveClass(startsDark ? light : dark);
  await expectAccessible(page);
});

// Freeze every animation and transition at its start (Chromium DevTools protocol), so the
// first frame of an enter animation can be read.
async function freezeAnimations(page: Page) {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("Animation.enable");
  await cdp.send("Animation.setPlaybackRate", { playbackRate: 0 });
}

// [scaleX, skewY, skewX, scaleY, translateX, translateY] of the computed transform
// (a 3D matrix is reduced to these six values).
async function matrix(locator: Locator): Promise<number[]> {
  const transform = await locator.evaluate((element) => getComputedStyle(element).transform);
  if (transform === "none") return [1, 0, 0, 1, 0, 0];
  const values = transform.replace(/^matrix(3d)?\(|\)$/g, "").split(",").map(Number);
  if (transform.startsWith("matrix3d")) {
    return [values[0], values[1], values[4], values[5], values[12], values[13]].map((v) => v ?? Number.NaN);
  }
  return values;
}

async function openDialogAndToast(page: Page) {
  await page.goto("/");
  await expect(page.getByRole("table", { name: "Tasks" })).toBeVisible();
  await freezeAnimations(page);
  await page.getByRole("button", { name: "New task" }).click();
  return page.getByRole("dialog", { name: "New task" });
}

test.describe("motion", () => {
  test("with motion, the dialog scales in and the toast slides in (the checks below can fail)", async ({ page }) => {
    const dialog = await openDialogAndToast(page);
    const [scale] = await matrix(dialog);
    expect(scale).toBeLessThan(1);

    await dialog.getByLabel("Title").fill("Check motion");
    await dialog.getByRole("button", { name: "Add task" }).click();
    const toast = page.locator('[data-slot="toast"]').filter({ hasText: "Task added" });
    await expect(toast).toBeAttached();
    const [, , , , , y] = await matrix(toast);
    expect(y).toBeGreaterThan(0);
  });

  test.describe("with reduced motion", () => {
    test.use({ reducedMotion: "reduce" });

    test("dialog and toast open without moving", async ({ page }) => {
      const dialog = await openDialogAndToast(page);
      expect(await matrix(dialog)).toEqual([1, 0, 0, 1, 0, 0]);

      await dialog.getByLabel("Title").fill("Check reduced motion");
      await dialog.getByRole("button", { name: "Add task" }).click();
      const toast = page.locator('[data-slot="toast"]').filter({ hasText: "Task added" });
      await expect(toast).toBeAttached();
      const [, , , , x, y] = await matrix(toast);
      expect([x, y]).toEqual([0, 0]);
    });
  });
});
