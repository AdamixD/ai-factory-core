import { checkState, expect, test } from "./state";
import { bodyRows } from "./table";

// The data table block in server mode (spec 063 US2 AS3, SC-004): the API searches, filters,
// sorts and pages; the URL keeps the state (filter, sort, page) and a copied URL restores it.
test("server mode keeps its query in the URL", async ({ page, context }) => {
  await page.goto("/activity");
  const table = page.getByRole("table", { name: "Activity" });
  await expect(bodyRows(table)).toHaveCount(25);
  await expect(page.getByText("600 rows")).toBeVisible();
  const action = page.getByRole("button", { name: /^Action/ }).first();
  await action.click();
  await page.getByRole("menuitemcheckbox", { name: "Completed" }).click();
  await page.keyboard.press("Escape");
  // The menu hands the focus back after its exit animation; wait for it, or it lands later.
  await expect(action).toBeFocused();
  await expect(page).toHaveURL(/action=/);
  await page.getByRole("button", { name: /^Who/ }).click();
  await expect(page).toHaveURL(/sort=actor/);
  await expect(page.getByRole("columnheader", { name: /Who/ })).toHaveAttribute("aria-sort", "ascending");
  await page.getByRole("button", { name: "Next page" }).click();
  await expect(page).toHaveURL(/page=2/);
  await expect(bodyRows(table)).toHaveCount(25);
  await expect(bodyRows(table).first()).toContainText("Completed");
  // Rows that were leaving after the sort come back on page 2: they settle where they belong
  // (the row motion returns x to 0, spec 061 review round 4).
  await expect
    .poll(() => bodyRows(table).evaluateAll((rows) => rows.filter((row) => getComputedStyle(row).transform !== "none").length))
    .toBe(0);
  const texts = await bodyRows(table).allInnerTexts();
  // "Next page" sits in the footer, so the click scrolls the shell's content; the state is the
  // page from its title down.
  await page.getByRole("heading", { level: 1, name: "Activity" }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));
  await checkState(page, "server mode filtered");

  const copy = await context.newPage();
  await copy.goto(page.url());
  await expect(bodyRows(copy.getByRole("table", { name: "Activity" }))).toHaveCount(texts.length);
  await expect(bodyRows(copy.getByRole("table", { name: "Activity" })).first()).toContainText("Completed");
  expect(await bodyRows(copy.getByRole("table", { name: "Activity" })).allInnerTexts()).toEqual(texts);
  await expect(copy.getByRole("columnheader", { name: /Who/ })).toHaveAttribute("aria-sort", "ascending");
});
