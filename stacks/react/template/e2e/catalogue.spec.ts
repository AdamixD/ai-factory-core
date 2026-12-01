import { expect, test } from "@playwright/test";
import { expectAccessible } from "./axe";

// The catalogue showcase (/#catalogue) in light and dark mode (the two projects): every
// component and every overlay state passes the axe scan (ai-factory-core ADR-0032, FR-20).
test("every catalogue component passes axe in each state", async ({ page }) => {
  await page.goto("/#catalogue");
  await expect(page.getByRole("heading", { name: "UI catalogue" })).toBeVisible();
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

  await page.getByRole("button", { name: "Open dialog" }).click();
  await expect(page.getByRole("dialog", { name: "Submit for approval?" })).toBeVisible();
  await expectAccessible(page, "dialog open");
  await page.getByRole("button", { name: "Cancel" }).click();
  await expect(page.getByRole("dialog")).toBeHidden();

  await page.getByRole("button", { name: "Show toast" }).click();
  await expect(page.getByText("Formula saved")).toBeVisible();
  await expectAccessible(page, "toast shown");
});
