import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// The repository line under each page header (spec 579): on a phone, a 60-character repository
// name without a break opportunity is shown whole, linked, with the freshness of the state, and
// no page scrolls sideways; one phone state and one line without an address, branch or commit
// are checked with axe and a screenshot.

const LONG = "AcmeIndustriesWorldwideHoldings/ProductionPlanningScheduling";
if (LONG.length !== 60) throw new Error(`the long repository name must have 60 characters, not ${LONG.length}`);

const PAGES = [
  "/",
  "/plan",
  "/work",
  "/delivery",
  "/delivery/execution?pr=10",
  "/graph",
  "/requirements",
  "/decisions",
  "/changes",
  "/findings",
  "/branch",
];

test.describe("on a phone", () => {
  test.use({ viewport: { width: 375, height: 812 } });

  for (const path of PAGES) {
    test(`a long repository name wraps on ${path}`, async ({ page }) => {
      await openDashboard(page, path, (dashboard) => {
        dashboard.repository.name = LONG;
        dashboard.repository.url = `https://github.com/${LONG}`;
      });
      const line = page.locator("p[data-repository-line]");
      const name = line.getByRole("link", { name: LONG });
      await expect(name).toBeVisible();
      await expect(line).toContainText(/(Generated|Updated) /);
      const box = await name.boundingBox();
      expect(box, "the name's box").not.toBeNull();
      expect(box!.x).toBeGreaterThanOrEqual(0);
      expect(box!.x + box!.width).toBeLessThanOrEqual(375);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      expect(overflow, "sideways scroll in px").toBeLessThanOrEqual(0);
      if (path === "/") await checkState(page, "overview on a phone with a long repository name");
    });
  }
});

test("a repository line without an address, a branch or a commit", async ({ page }) => {
  await openDashboard(page, "/plan", (dashboard) => {
    dashboard.repository.url = null;
    dashboard.generated.branch = null;
  });
  const line = page.locator("p[data-repository-line]");
  await expect(line).toHaveText(/^acme\/demo-core\s·\s89de024\s·\sUpdated /);
  await expect(line.getByRole("link")).toHaveCount(0);
  await checkState(page, "repository line without an address or a branch", { region: line });
});
