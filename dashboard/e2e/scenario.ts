import type { Page } from "@playwright/test";
import type { Dashboard } from "../src/domain/dashboard";
import document from "../src/test/dashboard.fixture.json" with { type: "json" };

// The dashboard on its test document (src/test/dashboard.fixture.json, built by the contract
// script): every test serves it in place of dashboard.json, optionally changed.

export async function openDashboard(page: Page, path: string, change?: (dashboard: Dashboard) => void): Promise<void> {
  const dashboard = structuredClone(document) as unknown as Dashboard;
  change?.(dashboard);
  await page.route("**/dashboard.json", (route) => route.fulfill({ json: dashboard }));
  await page.goto(`/#${path}`);
}
