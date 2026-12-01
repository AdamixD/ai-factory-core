import { defineConfig, devices } from "@playwright/test";

const port = 5173;
const viewport = { width: 1280, height: 1080 };

// This file is protected (ai-factory-core spec 061, ADR-0037): a product never edits it.
// Screenshots of every checked state (e2e/state.ts) are compared with baselines rendered on Linux
// in the Playwright container pinned by digest (scripts/baselines.mjs, the CI workflow). Only the
// container sets AF_BASELINES; elsewhere the comparison is skipped and axe still runs.
export default defineConfig({
  testDir: "./e2e",
  snapshotPathTemplate: "{testDir}/__screenshots__/{testFilePath}/{arg}-{projectName}{ext}",
  ignoreSnapshots: !process.env.AF_BASELINES,
  // In the container a test that passes only on its retry fails the run: an unstable state
  // surfaces in the pull request that made it unstable, not later in an unrelated one.
  failOnFlakyTests: !!process.env.AF_BASELINES,
  updateSnapshots: "none",
  // Strict, with room for rendering noise only: a per-pixel threshold of 1 % (a hover tint,
  // bg-muted/50 is 255 → 250, is about 2 %) and at most 250 differing pixels in a 1280 × 1080
  // capture, 0.02 % (antialiased edges, a blurred popup shadow; a hovered button, a token or a
  // spacing change is a thousand or more). Baselines and runs come from the same pinned container.
  expect: { toHaveScreenshot: { maxDiffPixels: 250, threshold: 0.01 } },
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? "github" : "list",
  use: { baseURL: `http://localhost:${port}`, trace: "on-first-retry" },
  // Every test runs in light and in dark mode (organisation tokens, ai-factory-core ADR-0032).
  // The viewport is a full-HD desktop height: checkState compares the viewport, not the full
  // page, so most screens fit; a test scrolls a part below the fold (a long table's footer, the
  // lower sections of the catalogue showcase) into view and checks it as a state of its own.
  projects: [
    { name: "light", use: { ...devices["Desktop Chrome"], viewport, colorScheme: "light" } },
    { name: "dark", use: { ...devices["Desktop Chrome"], viewport, colorScheme: "dark" } },
  ],
  webServer: {
    command: "npm run dev",
    url: `http://localhost:${port}`,
    reuseExistingServer: !process.env.CI,
  },
});
