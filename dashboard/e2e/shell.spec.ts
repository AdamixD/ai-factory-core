import { openDashboard } from "./scenario";
import { expect, test } from "./state";

// The repository line under each page header (spec 579): on a phone, a 60-character repository
// name without a break opportunity is shown whole, linked, with the freshness of the state, and
// no page scrolls sideways. No screenshot: the baselines stay at the configured viewport.

const LONG = "AcmeIndustriesWorldwideHoldings/ProductionPlanningScheduling";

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

test.use({ viewport: { width: 375, height: 812 } });

test("the name is 60 characters long", () => {
  expect(LONG).toHaveLength(60);
});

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
  });
}
