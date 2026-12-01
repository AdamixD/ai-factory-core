import type { Locator, Page } from "@playwright/test";

/**
 * Samples the computed transform of the elements matching `selector` on every frame for `ms`
 * after `action`, and returns the distinct transforms seen ("none" for no transform).
 */
export async function transformsDuring(page: Page, selector: string, action: () => Promise<void>, ms = 400): Promise<string[]> {
  await page.evaluate(
    ({ selector, ms }) => {
      const seen = new Set<string>();
      (window as unknown as { __transforms: Set<string> }).__transforms = seen;
      const start = performance.now();
      const sample = () => {
        for (const element of document.querySelectorAll(selector)) {
          const value = getComputedStyle(element).transform;
          seen.add(value === "matrix(1, 0, 0, 1, 0, 0)" ? "none" : value);
        }
        if (performance.now() - start < ms) requestAnimationFrame(sample);
      };
      requestAnimationFrame(sample);
    },
    { selector, ms },
  );
  await action();
  await page.waitForTimeout(ms + 100);
  return page.evaluate(() => [...(window as unknown as { __transforms: Set<string> }).__transforms]);
}

/** The table body rows of a table. */
export function bodyRows(table: Locator): Locator {
  return table.locator("tbody tr");
}
