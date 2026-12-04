import AxeBuilder from "@axe-core/playwright";
import { test as base, type BrowserContext, expect, type Locator, type Page, type TestInfo } from "@playwright/test";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import * as clock from "./clock";

// The end-to-end state helper of ai-factory-core (spec 061, ADR-0037). Every test imports `test`
// and `expect` from here and ends each state it reaches with `checkState`. This file is protected:
// a product never edits it (the `Catalogue` job fails), and lint forbids scanning, skipping or
// taking screenshots anywhere else in `e2e/`. The fixed time comes from `e2e/clock.ts`, which the
// product owns (ai-factory-core #146).

const INSTANT = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.\d{1,3})?)?(?:Z|[+-](\d{2}):(\d{2}))$/;

/**
 * The fixed time from `e2e/clock.ts`, checked: an ISO 8601 date and time with `Z` or an offset
 * that names a real moment (`Date` would roll 2026-02-30 over into March). Anything else stops
 * the run, since a time without a zone would depend on the machine.
 */
export function fixedTime(value: string): string {
  const match = INSTANT.exec(value);
  if (match && isRealMoment(match)) return value;
  throw new Error(`e2e/clock.ts: FIXED_TIME must be an ISO 8601 date and time with Z or an offset, got "${value}"`);
}

/** Whether the written fields read back unchanged from the date they make (no roll-over). */
function isRealMoment(match: RegExpExecArray): boolean {
  const [year, month, day, hour, minute, second, offsetHours, offsetMinutes] = match.slice(1).map((part) => Number(part ?? 0));
  const date = new Date(Date.UTC(year, month - 1, day, hour, minute, second));
  return (
    date.getUTCFullYear() === year &&
    date.getUTCMonth() === month - 1 &&
    date.getUTCDate() === day &&
    date.getUTCHours() === hour &&
    date.getUTCMinutes() === minute &&
    date.getUTCSeconds() === second &&
    offsetHours <= 23 &&
    offsetMinutes <= 59
  );
}

/** The fixed time of every test (from `e2e/clock.ts`), so dates on a screen are the same in every run. */
export const FIXED_TIME = fixedTime(clock.FIXED_TIME);

/** Collect the uncaught errors of every page of a context, including pages a test opens itself. */
export function collectUncaughtErrors(context: BrowserContext): readonly string[] {
  const errors: string[] = [];
  context.on("page", (page) => page.on("pageerror", (error) => errors.push(String(error))));
  return errors;
}

/** Fail when a page threw an uncaught error (an error in a timer is run by the fixed clock and only logged). */
export function expectNoUncaughtErrors(errors: readonly string[]): void {
  expect(errors, "uncaught errors in the page").toEqual([]);
}

/**
 * Playwright's `test` with a fixed clock for every page of the context and a failure when a page
 * throws an uncaught error.
 */
export const test = base.extend({
  context: async ({ context }, use) => {
    await context.clock.setFixedTime(FIXED_TIME);
    const errors = collectUncaughtErrors(context);
    await use(context);
    expectNoUncaughtErrors(errors);
  },
});

export { expect };

/** How long the slowest organisation spring takes to settle (from the motion tokens), plus a frame. */
export async function springSettle(page: Page): Promise<number> {
  const value = await page.evaluate(() =>
    getComputedStyle(document.documentElement).getPropertyValue("--motion-duration-spring-surface"),
  );
  return (Number.parseFloat(value) || 600) + 50;
}

/** The file name of a state: lower case, words joined by hyphens. */
export function stateName(state: string): string {
  const name = state
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
  if (!name) throw new Error(`checkState: the state ${JSON.stringify(state)} has no letters or digits`);
  return name;
}

// State names per test file: two tests of one file must not write the same baseline.
const owners = new Map<string, string>();

function claim(testInfo: TestInfo, name: string) {
  const key = `${testInfo.project.name}::${testInfo.file}::${name}`;
  const owner = owners.get(key);
  if (owner !== undefined && owner !== testInfo.testId) {
    throw new Error(`checkState: the state "${name}" is already used by another test of ${path.basename(testInfo.file)}`);
  }
  if (owner === undefined) owners.set(key, testInfo.testId);
}

const seen = new WeakMap<TestInfo, Set<string>>();

/**
 * Check one state of a screen: wait until it has settled, scan it with axe (WCAG 2.1 A and AA,
 * any violation fails, ai-factory-core ADR-0024) and compare a screenshot of the viewport with its
 * baseline (`e2e/__screenshots__/`, rendered on Linux in the pinned Playwright container; the
 * comparison runs only where `AF_BASELINES` is set, see `playwright.config.ts`). When
 * `AF_SCREENSHOTS` names a directory, the screenshot is also saved there for the `ui` review.
 *
 * `state` names the state in words; it must be unique within the test file. The pointer is moved
 * to the page's right edge first, so a hover left by the last click is not part of the state;
 * `{ hover: true }` keeps it for a state that is a hover (a tooltip). `{ region }` compares (and
 * saves) a screenshot of that element only, for a state whose subject is one block on a page
 * whose other texts do not follow it, such as a block in Polish inside the English reference
 * application (ai-factory-core #76); axe still scans the whole page.
 */
export async function checkState(
  page: Page,
  state: string,
  options: { hover?: boolean; region?: Locator } = {},
): Promise<void> {
  const testInfo = test.info();
  const name = stateName(state);
  const names = seen.get(testInfo) ?? new Set<string>();
  if (names.has(name)) throw new Error(`checkState: the state "${name}" is checked twice in one test`);
  names.add(name);
  seen.set(testInfo, names);
  claim(testInfo, name);

  // Base UI closes a toast after 5 s of real time; a slow run would capture it leaving. A window
  // blur pauses its timers and changes nothing on the screen.
  await page.evaluate(() => {
    if (document.querySelector('[data-slot="toast"]')) window.dispatchEvent(new Event("blur"));
  });

  if (!options.hover) {
    const size = page.viewportSize();
    // In steps, then a frame: headless Chromium recomputes :hover only on a move it sees.
    if (size) await page.mouse.move(size.width - 1, Math.round(size.height / 2), { steps: 4 });
    await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => resolve(undefined))));
  }

  // Settle: fonts loaded, finite CSS and Web Animations finished (looping ones, such as the
  // skeleton's pulse, never settle and are left out), then the springs of motion come to rest.
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await page.waitForFunction(() =>
    document
      .getAnimations()
      .filter((animation) => animation.effect?.getComputedTiming().endTime !== Infinity)
      .every((animation) => animation.playState !== "running"),
  );
  await page.waitForTimeout(await springSettle(page));
  // Springs of motion run in JavaScript and write inline styles; rows that arrive from the server
  // start theirs later. Wait until those styles are the same in two frames 100 ms apart.
  await page.waitForFunction(async () => {
    const read = () =>
      Array.from(document.querySelectorAll("[style]"))
        .map((element) => element.getAttribute("style") ?? "")
        .filter((style) => /transform|opacity|translate|scale/.test(style))
        .join("|");
    const before = read();
    await new Promise((resolve) => setTimeout(resolve, 100));
    return read() === before;
  });

  // A popup aligned with its trigger (Select) computes its position once, when it opens, from the
  // trigger's sub-pixel position, which differs between runs by a fraction of a pixel; the
  // popup's edge then rasterises differently (CI run 46727180505, ai-factory-core #70). Round the
  // inline position of every open Base UI positioner to whole pixels: at most half a pixel, the
  // same in every run.
  await page.evaluate(() => {
    const whole = (value: string) => value.replace(/-?\d+(\.\d+)?px/g, (px) => `${Math.round(Number.parseFloat(px))}px`);
    for (const element of document.querySelectorAll<HTMLElement>("[data-side][data-align][style]")) {
      if (element.style.position !== "fixed" && element.style.position !== "absolute") continue;
      for (const property of ["top", "left", "transform"] as const) {
        if (element.style[property]) element.style[property] = whole(element.style[property]);
      }
    }
  });
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => resolve(undefined))));

  // Base UI's focus guards (visually hidden, aria-hidden spans that hand the focus on at once)
  // are its focus management, not content; axe reads them as hidden focusable elements.
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .exclude("[data-base-ui-focus-guard]")
    .analyze();
  expect(results.violations, state).toEqual([]);

  // The viewport, as the user sees it: a full-page capture resizes the page, which closes open
  // overlays and stretches the fixed app shell. A test scrolls a state below the fold into view
  // before checking it. Infinite animations are stopped at their start, so every run matches.
  if (options.region) {
    await expect(options.region, state).toHaveScreenshot(`${name}.png`, { animations: "disabled" });
  } else {
    await expect(page, state).toHaveScreenshot(`${name}.png`, { animations: "disabled" });
  }

  const directory = process.env.AF_SCREENSHOTS;
  if (directory) {
    const spec = path.basename(testInfo.file).replace(/\.spec\.ts$/, "");
    const target = path.resolve(directory, testInfo.project.name, spec, `${name}.png`);
    await mkdir(path.dirname(target), { recursive: true });
    await (options.region ?? page).screenshot({ path: target, animations: "disabled" });
  }
}
