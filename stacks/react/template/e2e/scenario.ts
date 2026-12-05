import type { Page } from "@playwright/test";
import type { Scenario } from "../src/mocks/scenario";

/** Puts mock endpoints into a scenario (src/mocks/scenario.ts) for the pages this test loads next. */
export async function useScenario(page: Page, scenarios: Partial<Record<"tasks" | "activity" | "settings", Scenario>>) {
  await page.addInitScript((value) => window.sessionStorage.setItem("mock-scenario", value), JSON.stringify(scenarios));
}
