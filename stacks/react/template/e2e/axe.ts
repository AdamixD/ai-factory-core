import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";

// The accessibility scan every page test ends with: WCAG 2.1 A and AA, any violation
// fails (ai-factory-core ADR-0024). It scans the settled page, not a frame of an enter
// animation (looping animations, such as the skeleton's pulse, never settle and are left out).
export async function expectAccessible(page: Page, state?: string) {
  await page.waitForFunction(() =>
    document
      .getAnimations()
      .filter((animation) => animation.effect?.getComputedTiming().endTime !== Infinity)
      .every((animation) => animation.playState !== "running"),
  );
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  expect(results.violations, state).toEqual([]);
}
