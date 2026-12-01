import { checkState, expect, test } from "./state";

// The form page block (spec 063 US3): the error summary with links and focus, an API error on
// its field with the values kept, and the unsaved-changes guard.
test("the error summary lists the problems, takes the focus and links to the fields", async ({ page }) => {
  await page.goto("/tasks/new");
  await page.getByRole("button", { name: "Create task" }).click();
  const summary = page.locator("[aria-labelledby]").filter({ has: page.getByRole("heading", { name: "There is a problem" }) });
  await expect(summary).toBeFocused();
  await expect(summary.getByRole("link")).toHaveText(["Enter a title", "Select an owner", "Enter a due date", "Enter the estimate in hours"]);
  await expect(page.getByLabel("Title")).toHaveAttribute("aria-invalid", "true");
  await checkState(page, "error summary");
  await summary.getByRole("link", { name: "Enter a due date" }).click();
  await expect(page.getByLabel("Due date")).toBeFocused();
});

test("a duplicate title from the API is shown on the field and the values stay", async ({ page }) => {
  await page.goto("/tasks");
  await expect(page.getByText("120 rows")).toBeVisible();
  const existing = await page.getByRole("table", { name: "Tasks" }).locator("tbody tr").first().locator("td").nth(2).innerText();
  await page.getByRole("link", { name: "New task" }).first().click();
  await page.getByLabel("Title").fill(existing);
  await page.getByRole("combobox", { name: "Owner" }).click();
  await page.getByRole("option", { name: "Ewa Wiśniewska" }).click();
  await page.getByLabel("Due date").fill("2026-12-24");
  await page.getByLabel("Estimate in hours").fill("6");
  await page.getByRole("button", { name: "Create task" }).click();
  await expect(page.getByRole("link", { name: "A task with this title already exists" })).toBeVisible();
  await expect(page.getByLabel("Estimate in hours")).toHaveValue("6");
  await checkState(page, "API error");
});

test("leaving with unsaved changes asks first", async ({ page }) => {
  await page.goto("/tasks/new");
  await page.getByLabel("Title").fill("Draft");
  await page.locator('[data-sidebar="sidebar"]').getByRole("link", { name: "Activity" }).click();
  const dialog = page.getByRole("alertdialog", { name: "Leave without saving?" });
  await expect(dialog).toBeVisible();
  await checkState(page, "leave dialog");
  await dialog.getByRole("button", { name: "Stay on this page" }).click();
  await expect(page.getByLabel("Title")).toHaveValue("Draft");
  await page.locator('[data-sidebar="sidebar"]').getByRole("link", { name: "Activity" }).click();
  await page.getByRole("alertdialog").getByRole("button", { name: "Leave without saving" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Activity" })).toBeVisible();
});

test("a valid task is created and the list shows it", async ({ page }) => {
  await page.goto("/tasks/new");
  await page.getByLabel("Title").fill("Prepare the launch checklist");
  await page.getByRole("combobox", { name: "Owner" }).click();
  await page.getByRole("option", { name: "Anna Nowak" }).click();
  await page.getByLabel("Due date").fill("2026-12-24");
  await page.getByLabel("Estimate in hours").fill("6");
  await page.getByRole("button", { name: "Create task" }).click();
  await expect(page).toHaveURL(/\/tasks$/);
  await expect(page.getByText("Task created")).toBeVisible();
  await expect(page.getByText("121 rows")).toBeVisible();
  await checkState(page, "after create");
  // TEMPORARY diagnostic (spec 061 review R4-2): what is hovered and focused in the container.
  console.log("R4-2", await page.evaluate(() => ({
    hovered: Array.from(document.querySelectorAll(":hover")).map((e) => `${e.tagName}.${e.className}`.slice(0, 80)),
    focused: `${document.activeElement?.tagName} ${document.activeElement?.getAttribute("aria-label") ?? ""} ${document.activeElement?.textContent?.slice(0, 40)}`,
    row: (() => { const r = Array.from(document.querySelectorAll("tbody tr")).find((x) => x.textContent?.includes("TSK-1012")); return r ? `${r.getAttribute("data-state")} ${r.getAttribute("style")} ${getComputedStyle(r).backgroundColor} ${r.matches(":hover")} ${r.matches(":focus-within")}` : "none"; })(),
  })));
});
