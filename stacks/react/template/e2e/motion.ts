import type { Page } from "@playwright/test";

/**
 * Samples the computed transform of the elements matching `selector` on every frame while
 * `action` runs and for `ms` after it, and returns the distinct transforms seen ("none" for no
 * transform).
 */
export async function transformsDuring(page: Page, selector: string, action: () => Promise<void>, ms = 400): Promise<string[]> {
  type Probe = { __transforms: Set<string>; __sampling: boolean };
  await page.evaluate((selector) => {
    const probe = window as unknown as Probe;
    probe.__transforms = new Set<string>();
    probe.__sampling = true;
    const sample = () => {
      for (const element of document.querySelectorAll(selector)) {
        const value = getComputedStyle(element).transform;
        probe.__transforms.add(value === "matrix(1, 0, 0, 1, 0, 0)" ? "none" : value);
      }
      if (probe.__sampling) requestAnimationFrame(sample);
    };
    requestAnimationFrame(sample);
  }, selector);
  await action();
  await page.waitForTimeout(ms);
  return page.evaluate(() => {
    const probe = window as unknown as Probe;
    probe.__sampling = false;
    return [...probe.__transforms];
  });
}
