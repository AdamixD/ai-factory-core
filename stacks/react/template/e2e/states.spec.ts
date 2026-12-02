import type { Page } from "@playwright/test";
import { checkState, expect, test } from "./state";
import { useScenario } from "./scenario";

// The states of the UX standard as the pages compose them (spec 063 FR-010, SC-002): the data
// table's loading rows, error and empty data set in client mode (/tasks) and server mode
// (/activity), and the settings page loading and failing, each scanned by axe in light and dark
// mode. The mocks hang, fail or answer nothing on request (src/mocks/scenario.ts). The not-found
// view in the shell is scanned in shell.spec.ts; the route pending and error views, in the
// catalogue showcase inside the same shell.

async function tableLoading(page: Page, path: string, table: string) {
  await page.goto(path);
  await expect(page.getByRole("table", { name: table })).toHaveAttribute("aria-busy", "true");
  await expect(page.getByRole("status").filter({ hasText: "Loading" })).toBeAttached();
  await checkState(page, `${path} loading`);
}

async function tableFailed(page: Page, path: string) {
  await page.goto(path);
  await expect(page.getByRole("alert").filter({ hasText: "Something went wrong" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Try again" })).toBeVisible();
  await checkState(page, `${path} error`);
}

async function tableEmpty(page: Page, path: string, title: string) {
  await page.goto(path);
  await expect(page.getByText(title)).toBeVisible();
  await checkState(page, `${path} empty`);
}

test("the tasks table while loading", async ({ page }) => {
  await useScenario(page, { tasks: "loading" });
  await tableLoading(page, "/tasks", "Tasks");
});

test("the tasks table when loading fails", async ({ page }) => {
  await useScenario(page, { tasks: "error" });
  await tableFailed(page, "/tasks");
});

test("the tasks table without any data", async ({ page }) => {
  await useScenario(page, { tasks: "empty" });
  await tableEmpty(page, "/tasks", "No tasks yet");
});

test("the activity table while loading", async ({ page }) => {
  await useScenario(page, { activity: "loading" });
  await tableLoading(page, "/activity", "Activity");
});

test("the activity table when loading fails", async ({ page }) => {
  await useScenario(page, { activity: "error" });
  await tableFailed(page, "/activity");
});

test("the activity table without any data", async ({ page }) => {
  await useScenario(page, { activity: "empty" });
  await tableEmpty(page, "/activity", "No activity yet");
});

test("settings while loading", async ({ page }) => {
  await useScenario(page, { settings: "loading" });
  await page.goto("/settings");
  await expect(page.getByRole("status", { name: "Loading" })).toBeAttached();
  await checkState(page, "settings loading");
});

test("settings when loading fails", async ({ page }) => {
  await useScenario(page, { settings: "error" });
  await page.goto("/settings");
  await expect(page.getByRole("alert").filter({ hasText: "Something went wrong" })).toBeVisible();
  await checkState(page, "settings error");
});

test.describe("in Polish", () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => window.localStorage.setItem("locale", "pl"));
  });

  test("the tasks table when loading fails, in Polish", async ({ page }) => {
    await useScenario(page, { tasks: "error" });
    await page.goto("/tasks");
    await expect(page.getByRole("alert")).toContainText("Nie udało się wczytać danych. Wyszukiwanie i filtry zostały zachowane.");
    await expect(page.getByRole("button", { name: "Spróbuj ponownie" })).toBeVisible();
    // Only the error block follows the locale; the reference application's own texts stay English.
    await checkState(page, "Polish tasks error", { region: page.getByRole("alert") });
  });

  test("settings when loading fails, in Polish", async ({ page }) => {
    await useScenario(page, { settings: "error" });
    await page.goto("/settings");
    await expect(page.getByRole("alert")).toContainText("Nie udało się wczytać danych.");
    await expect(page.getByRole("alert")).not.toContainText("filtr");
    await checkState(page, "Polish settings error", { region: page.getByRole("alert") });
  });
});
