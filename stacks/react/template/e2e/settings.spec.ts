import { expect, test } from "@playwright/test";
import { expectAccessible } from "./axe";

// The settings block (spec 063 US3 AS5): save is enabled only after a change; a toast confirms it.
test("settings are saved after a change", async ({ page }) => {
  await page.goto("/settings");
  const save = page.getByRole("button", { name: "Save changes" });
  await expect(save).toBeDisabled();
  await expectAccessible(page, "settings at rest");
  await page.getByRole("switch", { name: "Assignment emails" }).click();
  await expect(save).toBeEnabled();
  await page.getByLabel("Contact email").fill("not an address");
  await save.click();
  await expect(page.getByRole("link", { name: /Enter an email address/ })).toBeVisible();
  await expectAccessible(page, "settings with an error");
  await page.getByLabel("Contact email").fill("ops@example.com");
  await save.click();
  await expect(page.getByText("Changes saved")).toBeVisible();
  await expect(save).toBeDisabled();
});
