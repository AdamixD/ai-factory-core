import { defineConfig, devices } from "@playwright/test";

// End-to-end runs use their own port (ai-factory-core #142), never the dev preview's 5173, and
// always start their own server: a server already answering there (another product's preview)
// would otherwise be tested instead. AF_E2E_PORT lets two products run their tests at once;
// a taken port fails: Playwright refuses a server already there, and Vite's strictPort keeps the
// dev server from moving to another port.
const port = Number(process.env.AF_E2E_PORT || 5180);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  throw new Error(`AF_E2E_PORT must be a port number from 1 to 65535, got "${process.env.AF_E2E_PORT}"`);
}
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
  // bg-muted/50 is 255 → 250, is about 2 %) and at most 25 differing pixels in a 1280 × 1080
  // capture (antialiased glyph edges and a tooltip arrow measured 9–13; popup positions are
  // rounded by checkState; a hovered button or a token change is a thousand or more, and the
  // tests assert figures as text).
  // Baselines and runs come from the same pinned container (ai-factory-core #70).
  expect: { toHaveScreenshot: { maxDiffPixels: 25, threshold: 0.01 } },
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
  // The dashboard is tested as it ships: the built application (relative assets, the hash
  // routes), served by `vite preview`; much faster than the dev server in the emulated container.
  webServer: {
    command: `npm run build && npx vite preview --port ${port} --strictPort`,
    url: `http://localhost:${port}`,
    reuseExistingServer: false,
    // Under amd64 emulation (an Apple silicon host; scripts/baselines.mjs sets AF_E2E_EMULATED=1)
    // the server takes minutes to start; elsewhere, CI included, one that does not answer within a
    // minute is broken (ai-factory-core #526).
    timeout: process.env.AF_E2E_EMULATED === "1" ? 900_000 : 60_000,
  },
});
