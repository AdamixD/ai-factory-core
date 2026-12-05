import { checkState, expect, test } from "./state";

// The settings block (spec 063 US3 AS5): save is enabled only after a change; a toast confirms it.
test("settings are saved after a change", async ({ page }) => {
  await page.goto("/settings");
  const save = page.getByRole("button", { name: "Save changes" });
  await expect(save).toBeDisabled();
  await checkState(page, "settings at rest");
  await page.getByRole("switch", { name: "Assignment emails" }).click();
  await expect(save).toBeEnabled();
  await page.getByLabel("Contact email").fill("not an address");
  await save.click();
  await expect(page.getByRole("link", { name: /Enter an email address/ })).toBeVisible();
  await checkState(page, "settings with an error");
  await page.getByLabel("Contact email").fill("ops@example.com");
  await save.click();
  await expect(page.getByText("Changes saved")).toBeVisible();
  await expect(save).toBeDisabled();
  await checkState(page, "settings saved");
  // checkState pauses open toasts (Base UI closes one after 5 s), so a slow capture cannot catch
  // it leaving: the toast is still there well after its timeout.
  await page.waitForTimeout(6_000);
  await expect(page.getByText("Changes saved")).toBeVisible();
});
