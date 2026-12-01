import { expect, test } from "@playwright/test";
import { expectAccessible } from "./axe";
import { transformsDuring } from "./motion";

// Motion of the catalogue (spec 063 US6, SC-005): dialogs, sheets and table rows move on the
// organisation's springs; with reduced motion nothing moves, scales or slides – only opacity
// changes. Each pair of tests is a control and its reduced-motion counterpart.
const DIALOG = '[data-slot="dialog-content"]';
const SHEET = '[data-slot="sheet-content"]';
const ROW = 'table[aria-label="Tasks"] tbody tr';

async function openDialog(page: import("@playwright/test").Page) {
  await page.goto("/catalogue");
  await expect(page.getByRole("heading", { level: 1, name: "UI catalogue" })).toBeVisible();
  return transformsDuring(page, DIALOG, () => page.getByRole("button", { name: "Open dialog" }).click());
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
  test("the dialog, the sheet and the rows move in", async ({ page }) => {
    expect(await openDialog(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
    expect(await openSheet(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
    expect(await changePage(page)).toEqual(expect.arrayContaining([expect.stringMatching(/^matrix/)]));
  });
});

test.describe("with reduced motion", () => {
  test.use({ reducedMotion: "reduce" });

  test("the dialog, the sheet and the rows appear without moving", async ({ page }) => {
    expect(await openDialog(page)).toEqual(["none"]);
    await expectAccessible(page, "dialog open, reduced motion");
    expect(await openSheet(page)).toEqual(["none"]);
    expect(await changePage(page)).toEqual(["none"]);
  });

  test("the dialog and the sheet close without moving", async ({ page }) => {
    await page.goto("/catalogue");
    await page.getByRole("button", { name: "Open dialog" }).click();
    await expect(page.getByRole("dialog", { name: "Submit for approval?" })).toBeVisible();
    const dialog = await transformsDuring(page, DIALOG, () => page.keyboard.press("Escape"));
    expect(dialog.every((value) => value === "none")).toBe(true);
    await page.getByRole("button", { name: "Open sheet" }).click();
    await expect(page.getByRole("dialog", { name: "FM-1042 Hydrating day cream" })).toBeVisible();
    const sheet = await transformsDuring(page, SHEET, () => page.keyboard.press("Escape"));
    expect(sheet.every((value) => value === "none")).toBe(true);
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
