import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

// Every page test ends with an accessibility scan (WCAG 2.1 A and AA); any
// violation fails (ai-factory-core ADR-0024).
async function expectAccessible(page: Page) {
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  expect(results.violations).toEqual([]);
}

test("lists, validates and adds tasks", async ({ page }) => {
  await page.goto("/");
  const list = page.getByRole("list", { name: "Tasks" });
  await expect(list).toBeVisible();
  await expect(list.getByRole("listitem")).toHaveCount(2);
  // The layout must give the content room: a collapsed container is a design bug.
  const box = await list.boundingBox();
  expect(box?.width ?? 0).toBeGreaterThan(300);

  await page.getByRole("button", { name: "Add task" }).click();
  await expect(page.getByRole("alert")).toHaveText("Enter a title");

  await expect(page.getByLabel("New task")).toBeVisible();
  await page.getByLabel("New task").fill("Review the prototype");
  await page.getByRole("button", { name: "Add task" }).click();
  await expect(list.getByRole("listitem")).toHaveCount(3);
  await expect(list).toContainText("Review the prototype");

  await expectAccessible(page);
});
