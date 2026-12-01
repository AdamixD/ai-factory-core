import { defineConfig, devices } from "@playwright/test";

const port = 5173;

// This file is protected (ai-factory-core spec 061, ADR-0037): a product never edits it.
// Screenshots of every checked state (e2e/state.ts) are compared with baselines rendered on Linux
// in the Playwright container pinned by digest (scripts/baselines.mjs, the CI workflow). Only the
// container sets AF_BASELINES; elsewhere the comparison is skipped and axe still runs.
export default defineConfig({
  testDir: "./e2e",
  snapshotPathTemplate: "{testDir}/__screenshots__/{testFilePath}/{arg}-{projectName}{ext}",
  ignoreSnapshots: !process.env.AF_BASELINES,
  updateSnapshots: "none",
  expect: { toHaveScreenshot: { maxDiffPixels: 0 } },
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? "github" : "list",
  use: { baseURL: `http://localhost:${port}`, trace: "on-first-retry" },
  // Every test runs in light and in dark mode (organisation tokens, ai-factory-core ADR-0032).
  projects: [
    { name: "light", use: { ...devices["Desktop Chrome"], colorScheme: "light" } },
    { name: "dark", use: { ...devices["Desktop Chrome"], colorScheme: "dark" } },
  ],
  webServer: {
    command: "npm run dev",
    url: `http://localhost:${port}`,
    reuseExistingServer: !process.env.CI,
  },
});
