import type { Page } from "@playwright/test";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// The Content-Security-Policy of the built page (US-41, ADR-0084): every page, locally and on a
// live snapshot, loads without a violation and without a request to another host, and names the
// source of its data.

const PAGES = ["/", "/plan", "/work", "/branch", "/graph", "/requirements", "/decisions", "/changes", "/findings"];

async function violations(page: Page): Promise<string[]> {
  return page.evaluate(() => (window as unknown as { violations?: string[] }).violations ?? []);
}

for (const mode of ["local", "snapshot"] as const) {
  test(`every page keeps the policy (${mode})`, async ({ page }) => {
    await page.addInitScript(() => {
      const found: string[] = [];
      (window as unknown as { violations: string[] }).violations = found;
      document.addEventListener("securitypolicyviolation", (event) => found.push(`${event.violatedDirective} ${event.blockedURI} ${event.sourceFile}:${event.lineNumber}:${event.columnNumber}`));
    });
    const reported: string[] = [];
    page.on("console", (message) => {
      if (/Content Security Policy/i.test(message.text())) reported.push(message.text());
    });
    const policy = page.locator('meta[http-equiv="Content-Security-Policy"]');
    for (const path of PAGES) {
      const opened = await openDashboard(page, path, (dashboard) => {
        dashboard.generated.mode = mode;
      });
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      await expect(policy).toHaveAttribute("content", /connect-src 'self' https:\/\/api\.github\.com/);
      if (path === "/graph") await expect(page.getByRole("heading", { name: /^Shown/ })).toBeVisible();
      // Every page names the source of its data (FR-54, SC-003); My branch has none on a snapshot.
      if (mode === "local" || path !== "/branch") await expect(page.locator("[data-panel-source]").first(), path).toBeVisible();
      expect(await violations(page), path).toEqual([]);
      expect(opened.offsite, path).toEqual([]);
    }
    expect(reported).toEqual([]);
    await checkState(page, `findings register ${mode}`);
  });
}
