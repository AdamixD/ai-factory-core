import { checkState, expect, test } from "./state";

// The catalogue showcase (/catalogue) in light and dark mode (the two projects): every component
// and block and every overlay state passes the axe scan (ai-factory-core ADR-0032, ADR-0036).
test("every catalogue component and block passes axe in each state", async ({ page }) => {
  test.setTimeout(180_000); // about twenty-seven states, each settled, scanned and compared
  await page.goto("/catalogue");
  await expect(page.getByRole("heading", { level: 1, name: "UI catalogue" })).toBeVisible();
  await checkState(page, "at rest, with an invalid field");
  // The page is taller than the viewport that checkState captures: each lower section at rest.
  for (const section of ["Form", "Navigation", "Page states", "Data table", "Short table", "Form page", "Page sections"]) {
    await page.getByRole("heading", { level: 2, name: section, exact: true }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));
    await checkState(page, `at rest, ${section}`);
  }
  await page.getByRole("heading", { level: 1, name: "UI catalogue" }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));

  // Opened from the keyboard: the list opens under the pointer after a click, and which option
  // is highlighted would depend on where the pointer was.
  await page.getByRole("combobox", { name: "Phase" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("option", { name: "B – Oil phase" })).toBeVisible();
  await checkState(page, "select open");
  await page.getByRole("option", { name: "B – Oil phase" }).click();
  await expect(page.getByRole("combobox", { name: "Phase" })).toContainText("B – Oil phase");

  await page.getByRole("button", { name: "Actions for Glycerin" }).click();
  await expect(page.getByRole("menuitem", { name: "Remove" })).toBeVisible();
  await checkState(page, "menu open");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("menu")).toBeHidden();
  // A popup hands the focus back after its exit animation; wait for it before the next step.
  await expect(page.getByRole("button", { name: "Actions for Glycerin" })).toBeFocused();

  await page.getByRole("button", { name: "About limits" }).hover();
  await expect(page.getByText("Limits come from the raw material catalogue.")).toBeVisible();
  await checkState(page, "tooltip shown", { hover: true });

  await page.getByRole("button", { name: "Show the 2 earlier reviews" }).click();
  await expect(page.getByText("Approved by Ewa Wiśniewska on 2026-11-12.")).toBeVisible();
  await page.getByRole("tab", { name: "Stability" }).click();
  await expect(page.getByText("Stable for 12 weeks at 40 °C.")).toBeVisible();
  await checkState(page, "collapsible open, second tab");

  for (const [trigger, role, name, close] of [
    ["Open dialog", "dialog", "Submit for approval?", "Cancel"],
    ["Open alert dialog", "alertdialog", "Discard the draft?", "Keep editing"],
    ["Open sheet", "dialog", "FM-1042 Hydrating day cream", "Close"],
    ["Delete 3 formulas", "alertdialog", "Delete 3 formulas?", "Cancel"],
  ] as const) {
    await page.getByRole("button", { name: trigger }).click();
    const overlay = page.getByRole(role, { name });
    await expect(overlay).toBeVisible();
    await checkState(page, `${name} open`);
    await overlay.getByRole("button", { name: close }).first().click();
    await expect(overlay).toBeHidden();
  }

  await page.getByRole("button", { name: "Open popover" }).click();
  await expect(page.getByText("A version you can still change. It goes for approval only when you submit it.")).toBeVisible();
  await checkState(page, "popover open");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Open popover" })).toBeFocused();

  const table = page.getByRole("table", { name: "Ingredients of FM-1042" });
  await expect(table.locator("tbody tr")).toHaveCount(5);
  await page.getByRole("button", { name: /^Limit/ }).first().click();
  await expect(page.getByRole("menuitemcheckbox", { name: /Over limit/ })).toBeVisible();
  await checkState(page, "data table filter open");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: /^Limit/ }).first()).toBeFocused();
  await page.getByRole("checkbox", { name: "Select Glycerin" }).click();
  await expect(page.getByRole("toolbar", { name: "Actions for the selected rows" })).toBeVisible();
  await checkState(page, "data table with a selection");
  await page.getByRole("button", { name: "Clear selection" }).click();

  // The short table at its maximum: two ticked versions, the other checkboxes disabled and the
  // action a link (UX-ACT-04, UX-ACT-05).
  await page.getByRole("heading", { level: 2, name: "Short table", exact: true }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));
  await expect(page.getByRole("button", { name: "Compare" })).toBeDisabled();
  await page.getByRole("checkbox", { name: "Select Version 3" }).click();
  await page.getByRole("checkbox", { name: "Select Version 2" }).click();
  await expect(page.getByRole("link", { name: "Compare" })).toBeVisible();
  await expect(page.getByText("Select 2 · 2 of 2 selected")).toBeVisible();
  await expect(page.getByRole("checkbox", { name: "Select Version 4" })).toBeDisabled();
  await expect(page.getByRole("checkbox", { name: "Select Version 1" })).toBeDisabled();
  await checkState(page, "short table at the maximum");
  await page.getByRole("checkbox", { name: "Select Version 3" }).click();
  await page.getByRole("checkbox", { name: "Select Version 2" }).click();
  await expect(page.getByRole("button", { name: "Compare" })).toBeDisabled();

  // The short mode without a selection and its states (spec 151 US2): no toolbar, checkboxes or
  // footer; skeleton rows while loading; the error with a retry; the product's empty state.
  await page.getByRole("heading", { level: 2, name: "Short table states", exact: true }).evaluate((heading) => heading.scrollIntoView({ block: "start" }));
  const plain = page.getByRole("table", { name: "Versions of FM-1041" });
  await expect(plain.locator("tbody tr")).toHaveCount(4);
  await expect(plain.getByRole("checkbox")).toHaveCount(0);
  await expect(page.getByRole("table", { name: "Versions of FM-1043" })).toHaveAttribute("aria-busy", "true");
  const failed = page.getByRole("table", { name: "Versions of FM-1044" });
  await expect(failed.getByRole("alert").filter({ hasText: "Something went wrong" })).toBeVisible();
  await expect(failed.getByRole("alert")).not.toContainText("filters");
  await expect(failed.getByRole("button", { name: "Try again" })).toBeVisible();
  await expect(page.getByRole("table", { name: "Versions of FM-1045" }).getByText("No versions of FM-1045 yet")).toBeVisible();
  await checkState(page, "short table without a selection, loading, failed and empty");

  await page.getByRole("button", { name: "Save formula" }).click();
  await expect(page.getByRole("link", { name: "Enter the formula name" })).toBeVisible();
  await checkState(page, "form page with the error summary");

  await page.getByRole("button", { name: "Show toast" }).click();
  await expect(page.getByText("Formula saved")).toBeVisible();
  await checkState(page, "toast shown");
});
