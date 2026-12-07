import type { Page } from "@playwright/test";
import type { Dashboard } from "../src/domain/dashboard";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Graph (spec 236, US-22, ADR-0062): the neighbourhood of the default node, two steps with files,
// filters that hide neighbours, the trace of a requirement, with collapsed files and from an item,
// an unknown node and an empty graph.

/**
 * Wait until the canvas has laid out its picture (GraphCanvas sets data-layout="done" after
 * Cytoscape's layoutstop, once the web font has loaded). Acting before that clicks a control that
 * still moves: Playwright retries the click and scrolls the page with another alignment.
 */
async function laidOut(page: Page) {
  await expect(page.locator("[data-layout]")).toHaveAttribute("data-layout", "done");
}

/**
 * Scroll back to the top: a click scrolls its target into view, and when the target moves while
 * Playwright waits for it to be stable (the list of shown nodes re-renders), its retry scrolls with
 * another alignment, so the page's scroll position after a click differs between runs.
 */
async function toTop(page: Page) {
  await page.evaluate(() => window.scrollTo(0, 0));
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
}

/** PR #10 with 45 more files, so the trace collapses its files into one node. */
function manyFiles(d: Dashboard) {
  const paths = Array.from({ length: 45 }, (_, i) => `src/gen/f${i}.ts`);
  for (const path of paths) {
    d.graph.nodes.push({ id: `file:${path}`, type: "file", label: path.split("/").pop() ?? path, title: path, status: null, horizons: [], path, url: null });
    d.graph.edges.push({ kind: "file", source: "pr:10", target: `file:${path}` });
  }
  d.merged.find((change) => change.pull_request === 10)?.files.push(...paths);
}

test("graph of the default node", async ({ page }) => {
  await openDashboard(page, "/graph");
  await expect(page.getByRole("img", { name: /^Graph of \d+ nodes around US-04/ })).toBeVisible();
  await expect(page.getByRole("region", { name: /^Shown nodes/ }).getByRole("button", { name: /^Select US-04/ })).toHaveAttribute("aria-current", "true");
  await laidOut(page);
  await checkState(page, "graph neighbourhood");
});

test("graph two steps away with files", async ({ page }) => {
  await openDashboard(page, "/graph?node=pr:10&depth=2");
  const shown = page.getByRole("region", { name: /^Shown nodes/ });
  await expect(shown.getByRole("button", { name: /^Select PR #30/ })).toBeVisible();
  await laidOut(page);
  await page.getByRole("button", { name: "File", exact: true }).click();
  await expect(shown.getByRole("button", { name: /^Select formulas\.py/ })).toBeVisible();
  await laidOut(page);
  await toTop(page);
  await checkState(page, "graph two steps with files");
});

test("graph trace of a requirement", async ({ page }) => {
  await openDashboard(page, "/graph?node=FR-90&view=trace");
  await expect(page.getByRole("img", { name: /^Trace of FR-90/ })).toBeVisible();
  await expect(page.getByRole("region", { name: /^Shown nodes/ }).getByRole("button", { name: /^Select formulas\.py/ })).toBeVisible();
  await laidOut(page);
  await checkState(page, "graph trace");
});

test("graph of an unknown node", async ({ page }) => {
  await openDashboard(page, "/graph?node=FR-99");
  await expect(page.getByText("This node is not in the graph")).toBeVisible();
  await checkState(page, "graph not found");
  await page.getByRole("button", { name: "Open the default node" }).click();
  await expect(page.getByRole("img", { name: /around US-04/ })).toBeVisible();
});

test("graph filters hide neighbours", async ({ page }) => {
  await openDashboard(page, "/graph?node=FR-90");
  await expect(page.getByText(/^The filters hide \d+ neighbours?\.$/)).toBeVisible();
  await laidOut(page);
  await checkState(page, "graph filters hide neighbours");
});

test("graph trace with collapsed files", async ({ page }) => {
  await openDashboard(page, "/graph?node=FR-90&view=trace", manyFiles);
  await laidOut(page);
  await page.getByRole("region", { name: /^Shown nodes/ }).getByRole("button", { name: /^\d+ files$/ }).click();
  await expect(page.getByRole("heading", { level: 2, name: "Files of PR #10 in the trace" })).toBeVisible();
  await expect(page.getByRole("link", { name: "src/gen/f0.ts" })).toBeVisible();
  await laidOut(page);
  await toTop(page);
  await checkState(page, "graph trace with collapsed files");
});

test("graph trace starts elsewhere", async ({ page }) => {
  await openDashboard(page, "/graph?view=trace");
  await expect(page.getByText("A trace starts elsewhere")).toBeVisible();
  await expect(page.getByRole("button", { name: "Show the neighbourhood" })).toBeVisible();
  await checkState(page, "graph trace starts elsewhere");
});

test("graph empty", async ({ page }) => {
  await openDashboard(page, "/graph", (d) => {
    d.graph = { nodes: [], edges: [] };
  });
  await expect(page.getByText("The graph is empty")).toBeVisible();
  await checkState(page, "graph empty");
});
