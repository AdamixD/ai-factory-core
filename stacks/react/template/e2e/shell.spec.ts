import { expect, test } from "@playwright/test";
import { expectAccessible, springSettle } from "./axe";

// The app shell block (spec 063 US1 AS3, US7 AS3): navigation, breadcrumbs, the page title and
// the active item follow the route; the sidebar collapses to icons and becomes a sheet on narrow
// screens; an unknown address shows the not-found page inside the shell.
test("navigation, breadcrumbs and the title follow the route", async ({ page }, testInfo) => {
  await page.goto("/");
  await expect(page).toHaveURL(/\/tasks$/);
  await expect(page).toHaveTitle("Tasks · Product");
  await expect(page.locator("html")).toHaveClass(testInfo.project.name === "dark" ? /\bdark\b/ : /^(?!.*\bdark\b)/);
  await expect(page.locator('[data-sidebar="sidebar"] a[aria-current="page"]')).toHaveText("Tasks");

  await page.getByRole("link", { name: "New task" }).first().click();
  await expect(page).toHaveURL(/\/tasks\/new$/);
  await expect(page).toHaveTitle("New task · Product");
  const crumbs = page.getByRole("navigation", { name: "Breadcrumbs" });
  await expect(crumbs.getByRole("link", { name: "Tasks" })).toBeVisible();
  await expect(crumbs.getByText("New task")).toBeVisible();

  await page.locator('[data-sidebar="sidebar"]').getByRole("link", { name: "Activity" }).click();
  await expect(page).toHaveTitle("Activity · Product");
  await expect(page.getByRole("heading", { level: 1, name: "Activity" })).toBeVisible();
  await expectAccessible(page, "activity page");
});

test("the sidebar collapses to icons and keeps its labels as tooltips", async ({ page }) => {
  await page.goto("/tasks");
  await page.getByRole("button", { name: "Toggle sidebar", exact: true }).first().click();
  const sidebar = page.locator('[data-slot="sidebar"][data-state]');
  await expect(sidebar).toHaveAttribute("data-state", "collapsed");
  await page.waitForTimeout(await springSettle(page)); // the width settles on the spring
  await page.locator('[data-sidebar="sidebar"]').getByRole("link", { name: "Settings" }).hover();
  await expect(page.locator('[data-slot="tooltip-content"]')).toHaveText("Settings");
  await expectAccessible(page, "sidebar collapsed");
});

test("on a narrow screen the sidebar is a sheet", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/tasks");
  await page.getByRole("button", { name: "Toggle sidebar", exact: true }).first().click();
  const sheet = page.getByRole("dialog");
  await expect(sheet.getByRole("link", { name: "Activity" })).toBeVisible();
  await expectAccessible(page, "sidebar sheet");
  await sheet.getByRole("link", { name: "Activity" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Activity" })).toBeVisible();
});

test("an unknown address shows the not-found page inside the shell", async ({ page }) => {
  await page.goto("/reports/2026");
  await expect(page.getByText("Page not found")).toBeVisible();
  await expect(page.locator('[data-sidebar="sidebar"]').getByRole("link", { name: "Tasks" })).toBeVisible();
  await expectAccessible(page, "not found");
  await page.getByRole("link", { name: "Go to the start page" }).click();
  await expect(page).toHaveURL(/\/tasks$/);
});

test("the mode toggle switches the colour mode for the session", async ({ page }, testInfo) => {
  await page.goto("/tasks");
  const html = page.locator("html");
  const dark = /\bdark\b/;
  const light = /^(?!.*\bdark\b)/;
  const startsDark = testInfo.project.name === "dark";
  await page.getByRole("button", { name: startsDark ? "Switch to light mode" : "Switch to dark mode" }).click();
  await expect(html).toHaveClass(startsDark ? light : dark);
  await page.reload();
  await expect(page.getByRole("button", { name: startsDark ? "Switch to dark mode" : "Switch to light mode" })).toBeVisible();
  await expect(html).toHaveClass(startsDark ? light : dark);
});

// Aesthetic rule E8 and UX-NAV-04: every interactive element shows a visible focus indicator.
test("keyboard focus is visible on every stop of the tasks page", async ({ page }) => {
  await page.goto("/tasks");
  await expect(page.locator("tbody tr").first()).toBeVisible();
  for (let step = 0; step < 25; step += 1) {
    await page.keyboard.press("Tab");
    // The focused element must look different from the same element without focus: its outline
    // or its ring (box-shadow) changes. A resting shadow alone does not count.
    // Both looks are read after the state transition (duration-instant) has settled.
    const visible = await page.evaluate(async () => {
      const element = document.activeElement as HTMLElement | null;
      if (!element || element === document.body) return true;
      const settle = () => new Promise((resolve) => setTimeout(resolve, 200));
      const look = () => {
        const style = getComputedStyle(element);
        return `${style.outlineStyle} ${style.outlineWidth} ${style.outlineColor} | ${style.boxShadow}`;
      };
      await settle();
      const focused = look();
      element.blur();
      await settle();
      const resting = look();
      element.focus({ focusVisible: true } as FocusOptions);
      return focused !== resting;
    });
    expect(visible, `focus indicator at stop ${step + 1}`).toBe(true);
  }
});
