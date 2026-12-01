import { expect, test } from "@playwright/test";
import { expectAccessible } from "./axe";

// The catalogue showcase (/catalogue) in light and dark mode (the two projects): every component
// and block and every overlay state passes the axe scan (ai-factory-core ADR-0032, ADR-0036).
test("every catalogue component and block passes axe in each state", async ({ page }) => {
  await page.goto("/catalogue");
  await expect(page.getByRole("heading", { level: 1, name: "UI catalogue" })).toBeVisible();
  await expectAccessible(page, "at rest, with an invalid field");

  await page.getByRole("combobox", { name: "Phase" }).click();
  await expect(page.getByRole("option", { name: "B – Oil phase" })).toBeVisible();
  await expectAccessible(page, "select open");
  await page.getByRole("option", { name: "B – Oil phase" }).click();
  await expect(page.getByRole("combobox", { name: "Phase" })).toContainText("B – Oil phase");

  await page.getByRole("button", { name: "Actions for Glycerin" }).click();
  await expect(page.getByRole("menuitem", { name: "Remove" })).toBeVisible();
  await expectAccessible(page, "menu open");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("menu")).toBeHidden();

  await page.getByRole("button", { name: "About limits" }).hover();
  await expect(page.getByText("Limits come from the raw material catalogue.")).toBeVisible();
  await expectAccessible(page, "tooltip shown");

  await page.getByRole("button", { name: "Show the 2 earlier reviews" }).click();
  await expect(page.getByText("Approved by Ewa Wiśniewska on 2026-11-12.")).toBeVisible();
  await page.getByRole("tab", { name: "Stability" }).click();
  await expect(page.getByText("Stable for 12 weeks at 40 °C.")).toBeVisible();
  await expectAccessible(page, "collapsible open, second tab");

  for (const [trigger, role, name, close] of [
    ["Open dialog", "dialog", "Submit for approval?", "Cancel"],
    ["Open alert dialog", "alertdialog", "Discard the draft?", "Keep editing"],
    ["Open sheet", "dialog", "FM-1042 Hydrating day cream", "Close"],
    ["Delete 3 formulas", "alertdialog", "Delete 3 formulas?", "Cancel"],
  ] as const) {
    await page.getByRole("button", { name: trigger }).click();
    const overlay = page.getByRole(role, { name });
    await expect(overlay).toBeVisible();
    await expectAccessible(page, `${name} open`);
    await overlay.getByRole("button", { name: close }).first().click();
    await expect(overlay).toBeHidden();
  }

  await page.getByRole("button", { name: "Open popover" }).click();
  await expect(page.getByText("Raw materials at the prices of 2026-12-01, without packaging.")).toBeVisible();
  await expectAccessible(page, "popover open");
  await page.keyboard.press("Escape");

  await page.getByRole("button", { name: "Show toast" }).click();
  await expect(page.getByText("Formula saved")).toBeVisible();
  await expectAccessible(page, "toast shown");
});
