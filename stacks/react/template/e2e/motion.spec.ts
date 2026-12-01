import { expect, test } from "@playwright/test";
import { expectAccessible } from "./axe";
import { transformsDuring } from "./motion";

// Motion of the catalogue (spec 063 US6, SC-005): dialogs, alert dialogs, sheets and table rows move on the
// organisation's springs; with reduced motion nothing moves, scales or slides – only opacity
// changes. Each pair of tests is a control and its reduced-motion counterpart.
const DIALOG = '[data-slot="dialog-content"]';
const ALERT = '[data-slot="alert-dialog-content"]';
const SHEET = '[data-slot="sheet-content"]';
const ROW = 'table[aria-label="Tasks"] tbody tr';

async function openDialog(page: import("@playwright/test").Page) {
  await page.goto("/catalogue");
  await expect(page.getByRole("heading", { level: 1, name: "UI catalogue" })).toBeVisible();
  return transformsDuring(page, DIALOG, () => page.getByRole("button", { name: "Open dialog" }).click());
}

async function openAlert(page: import("@playwright/test").Page) {
  await page.goto("/catalogue");
  await expect(page.getByRole("heading", { level: 1, name: "UI catalogue" })).toBeVisible();
  return transformsDuring(page, ALERT, () => page.getByRole("button", { name: "Open alert dialog" }).click());
}

async function openSheet(page: import("@playwright/test").Page) {
  await page.goto("/catalogue");
  await expect(page.getByRole("heading", { level: 1, name: "UI catalogue" })).toBeVisible();
  return transformsDuring(page, SHEET, () => page.getByRole("button", { name: "Open sheet" }).click());
}

async function changePage(page: import("@playwright/test").Page) {
  await page.goto("/tasks?size=10");
  await expect(page.locator(ROW)).toHaveCount(10);
  return transformsDuring(page, ROW, () => page.getByRole("button", { name: "Next page" }).click());
}

test.describe("with motion", () => {
  test("the dialog, the alert dialog, the sheet and the rows move in", async ({ page }) => {
    expect(await openDialog(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
    expect(await openAlert(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
    expect(await openSheet(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
    expect(await changePage(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
  });
});

test.describe("with reduced motion", () => {
  test.use({ reducedMotion: "reduce" });

  test("the dialog, the alert dialog, the sheet and the rows appear without moving", async ({ page }) => {
    expect(await openDialog(page)).toEqual(["none"]);
    await expectAccessible(page, "dialog open, reduced motion");
    expect(await openAlert(page)).toEqual(["none"]);
    expect(await openSheet(page)).toEqual(["none"]);
    expect(await changePage(page)).toEqual(["none"]);
  });

  test("the dialog, the alert dialog and the sheet close without moving", async ({ page }) => {
    await page.goto("/catalogue");
    await page.getByRole("button", { name: "Open dialog" }).click();
    await expect(page.getByRole("dialog", { name: "Submit for approval?" })).toBeVisible();
    const dialog = await transformsDuring(page, DIALOG, () => page.keyboard.press("Escape"));
    expect(dialog.length).toBeGreaterThan(0); // the dialog was sampled while it closed
    expect(dialog.every((value) => value === "none")).toBe(true);
    await page.getByRole("button", { name: "Open alert dialog" }).click();
    await expect(page.getByRole("alertdialog", { name: "Discard the draft?" })).toBeVisible();
    const alert = await transformsDuring(page, ALERT, () => page.keyboard.press("Escape"));
    expect(alert.length).toBeGreaterThan(0);
    expect(alert.every((value) => value === "none")).toBe(true);
    await page.getByRole("button", { name: "Open sheet" }).click();
    await expect(page.getByRole("dialog", { name: "FM-1042 Hydrating day cream" })).toBeVisible();
    const sheet = await transformsDuring(page, SHEET, () => page.keyboard.press("Escape"));
    expect(sheet.length).toBeGreaterThan(0);
    expect(sheet.every((value) => value === "none")).toBe(true);
  });

  test("a leaving toast does not slide", async ({ page }) => {
    await page.goto("/catalogue");
    await page.getByRole("button", { name: "Show toast" }).click();
    const toast = page.locator('[data-slot="toast"]').filter({ hasText: "Formula saved" });
    await expect(toast).toBeVisible();
    await page.mouse.move(1, 1); // Base UI pauses the timeout while the pointer is over the toasts
    // sample every frame until the toast has closed by itself (Base UI's timeout is 5 s)
    const seen = await transformsDuring(page, '[data-slot="toast"]', () => expect(toast).toBeHidden({ timeout: 8_000 }), 100);
    // no frames in between: the toast is at rest, then (at most) at its off-screen end
    expect(seen.length).toBeGreaterThan(0);
    expect(seen.length).toBeLessThanOrEqual(2);
  });

  test("the toast appears without sliding", async ({ page }) => {
    await page.goto("/catalogue");
    await page.getByRole("button", { name: "Show toast" }).click();
    const toast = page.locator('[data-slot="toast"]').filter({ hasText: "Formula saved" });
    await expect(toast).toBeAttached();
    const transform = await toast.evaluate((element) => getComputedStyle(element).transform);
    const [, , , , x, y] = transform === "none" ? [1, 0, 0, 1, 0, 0] : transform.replace(/^matrix\(|\)$/g, "").split(",").map(Number);
    expect([x, y]).toEqual([0, 0]);
  });
});
