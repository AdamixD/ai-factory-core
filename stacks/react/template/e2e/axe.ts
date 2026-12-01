import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";

/** How long the slowest organisation spring takes to settle (from the motion tokens), plus a frame. */
export async function springSettle(page: Page): Promise<number> {
  const value = await page.evaluate(() =>
    getComputedStyle(document.documentElement).getPropertyValue("--motion-duration-spring-surface"),
  );
  return (Number.parseFloat(value) || 600) + 50;
}

// The accessibility scan every page test ends with: WCAG 2.1 A and AA, any violation
// fails (ai-factory-core ADR-0024). It scans the settled page, not a frame of an enter
// animation: CSS and Web Animations must have finished (looping ones, such as the skeleton's
// pulse, never settle and are left out), then the springs of motion get time to come to rest.
export async function expectAccessible(page: Page, state?: string) {
  await page.waitForFunction(() =>
    document
      .getAnimations()
      .filter((animation) => animation.effect?.getComputedTiming().endTime !== Infinity)
      .every((animation) => animation.playState !== "running"),
  );
  await page.waitForTimeout(await springSettle(page));
  // Base UI's focus guards (visually hidden, aria-hidden spans that hand the focus on at once)
  // are its focus management, not content; axe reads them as hidden focusable elements.
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .exclude("[data-base-ui-focus-guard]")
    .analyze();
  expect(results.violations, state).toEqual([]);
}
