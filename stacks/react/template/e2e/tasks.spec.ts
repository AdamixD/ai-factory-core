import { checkState, expect, test } from "./state";
import { bodyRows } from "./table";

// The data table block in client mode (spec 063 US2, SC-004): the state lives in the URL and a
// copied URL restores it; filters, search with reserved characters, sorting, paging, selection
// with a confirmed bulk action; the Polish dictionary; tabular figures in numeric columns.
test("filters, sorting and the page survive a copied URL", async ({ page, context }) => {
  await page.goto("/tasks");
  const table = page.getByRole("table", { name: "Tasks" });
  await expect(bodyRows(table)).toHaveCount(25);
  await expect(page.getByText("120 rows")).toBeVisible();

  await page.getByRole("button", { name: /^Status/ }).first().click();
  await page.getByRole("menuitemcheckbox", { name: /In progress/ }).click();
  // The menu may scroll the shell's content; the state is the page from its title down.
  await page.getByRole("heading", { level: 1, name: "Tasks" }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));
  await checkState(page, "filter menu open");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: /^Status/ }).first()).toBeFocused();
  await page.getByRole("button", { name: /^Estimate/ }).click();
  await page.getByRole("button", { name: /^Estimate/ }).click();
  await expect(page.getByRole("columnheader", { name: /Estimate/ })).toHaveAttribute("aria-sort", /ascending|descending/);
  await page.getByRole("combobox", { name: "Rows per page" }).click();
  await page.getByRole("option", { name: "10", exact: true }).click();
  await page.getByRole("button", { name: "Next page" }).click();
  await expect(page).toHaveURL(/page=2/);

  await expect(bodyRows(table)).toHaveCount(10); // rows of the previous page have left
  await expect(bodyRows(table).first()).toContainText("TSK-");
  const url = page.url();
  const sort = await page.getByRole("columnheader", { name: /Estimate/ }).getAttribute("aria-sort");
  const firstCodes = await bodyRows(table).locator("td:nth-child(2)").allInnerTexts();
  const copy = await context.newPage();
  await copy.goto(url);
  const copied = copy.getByRole("table", { name: "Tasks" });
  await expect(bodyRows(copied)).toHaveCount(10);
  await expect(bodyRows(copied).first()).toContainText("TSK-"); // loaded, not the skeleton
  expect(await bodyRows(copied).locator("td:nth-child(2)").allInnerTexts()).toEqual(firstCodes);
  await expect(copy.getByRole("columnheader", { name: /Estimate/ })).toHaveAttribute("aria-sort", sort ?? "");
  await expect(copy.getByRole("button", { name: /^Status/ }).first()).toContainText("In progress");
  await checkState(copy, "restored view");
});

test("search text with reserved characters is kept exactly", async ({ page }) => {
  await page.goto("/tasks");
  const text = "R&D 100% #1 ? a/b";
  await page.getByRole("searchbox", { name: "Search tasks" }).fill(text);
  await expect(page).toHaveURL(/q=/);
  await expect(page.getByText("No results")).toBeVisible();
  await checkState(page, "no results");
  await page.reload();
  await expect(page.getByRole("searchbox", { name: "Search tasks" })).toHaveValue(text);
  await page.getByRole("button", { name: "Clear filters" }).click();
  await expect(page.getByText("120 rows")).toBeVisible();
});

test("an outdated URL falls back to valid defaults", async ({ page }) => {
  await page.goto("/tasks?status=%5B%22archived%22%5D&page=40&size=7&sort=-colour");
  await expect(page.getByText("120 rows")).toBeVisible();
  await expect(page.getByText("Page 1 of 5")).toBeVisible();
  await expect(page).toHaveURL(/\/tasks$/);
  // The state is the footer the test asserts: the row count and the page of all pages.
  await page.getByText("120 rows").evaluate((count) => count.scrollIntoView({ block: "center" }));
  await checkState(page, "outdated URL defaults");
});

test("selected tasks are deleted after a confirmation and the result is announced", async ({ page }) => {
  await page.goto("/tasks");
  const boxes = page.getByRole("checkbox", { name: /^Select TSK-/ });
  await boxes.nth(0).click();
  await boxes.nth(1).click();
  const bar = page.getByRole("toolbar", { name: "Actions for the selected rows" });
  await expect(bar).toContainText("2 selected");
  // The clicks may scroll the shell's content; the state is the page from its title down.
  await page.getByRole("heading", { level: 1, name: "Tasks" }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));
  await checkState(page, "bulk action bar");
  await bar.getByRole("button", { name: "Delete" }).click();
  const dialog = page.getByRole("alertdialog", { name: "Delete 2 tasks?" });
  await expect(dialog).toBeVisible();
  await checkState(page, "confirmation open");
  await dialog.getByRole("button", { name: "Delete 2 tasks" }).click();
  const toast = page.locator('[data-slot="toast"]').filter({ hasText: "2 tasks deleted" });
  await expect(toast).toBeVisible();
  await expect(page.getByText("118 rows")).toBeVisible();
  await expect(bar).toBeHidden();
  // The state is the result the test asserts: the new row count in the whole footer. The toast
  // would cover the footer's right part; its look is the catalogue's "toast shown" state.
  // Base UI renders the close button aria-hidden, so a role query cannot find it; its slot can.
  await toast.locator('[data-slot="toast-close"]').click();
  await expect(toast).toBeHidden();
  await page.getByText("118 rows").evaluate((count) => count.scrollIntoView({ block: "center" }));
  await checkState(page, "after delete");
});

test("numbers are end-aligned with tabular figures (E3, UX-TABLE-03)", async ({ page }) => {
  await page.goto("/tasks");
  const cell = page.getByRole("table", { name: "Tasks" }).locator("tbody tr").first().locator("td").nth(7);
  await expect(cell).toHaveCSS("text-align", "right");
  await expect(cell.locator("span")).toHaveCSS("font-variant-numeric", "tabular-nums");
});

test.describe("in Polish", () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => window.localStorage.setItem("locale", "pl"));
  });

  test("the table's texts and formats are Polish", async ({ page }) => {
    await page.goto("/tasks?size=10");
    await expect(page.getByText("120 wierszy")).toBeVisible();
    await expect(page.getByText("Strona 1 z 12")).toBeVisible();
    await expect(page.getByRole("button", { name: "Następna strona" })).toBeVisible();
    await expect(page.locator("html")).toHaveAttribute("lang", "pl");
    // the names of the shell's components come from the dictionary too
    await expect(page.getByRole("button", { name: "Pokaż lub ukryj panel boczny", exact: true }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /^Włącz tryb (ciemny|jasny)$/ })).toBeVisible();
    await expect(page.getByRole("table", { name: "Tasks" }).locator("tbody tr").first().locator("td").nth(6)).toHaveText(/\d{1,2} (sty|lut|mar|kwi|maj|cze|lip|sie|wrz|paź|lis|gru) \d{4}/);
    await checkState(page, "Polish table");
  });
});
