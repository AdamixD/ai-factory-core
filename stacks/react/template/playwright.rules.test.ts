// @vitest-environment node
// The end-to-end server (ai-factory-core #142, FR-13, FR-24): every run starts the product's own
// dev server on the end-to-end port, never reuses whatever answers there, and never uses the
// developer's preview port 5173 – otherwise e2e and e2e:shots can test another application.
import { afterEach, describe, expect, it, vi } from "vitest";

const DEV_PORT = 5173;

async function load(port?: string) {
  vi.resetModules();
  if (port === undefined) vi.stubEnv("AF_E2E_PORT", undefined);
  else vi.stubEnv("AF_E2E_PORT", port);
  const { default: config } = await import("./playwright.config.ts");
  const server = Array.isArray(config.webServer) ? config.webServer[0] : config.webServer;
  return { baseURL: config.use?.baseURL, server };
}

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("playwright.config.ts end-to-end server", () => {
  it("always starts its own server", async () => {
    const { server } = await load();
    expect(server?.reuseExistingServer).toBe(false);
  });

  it("serves and browses on one port that is not the dev port", async () => {
    const { baseURL, server } = await load();
    const port = Number(new URL(String(baseURL)).port);
    expect(port).not.toBe(DEV_PORT);
    expect(server?.url).toBe(`http://localhost:${port}`);
    expect(server?.command).toBe(`npm run dev -- --port ${port}`);
  });

  it("takes the port from AF_E2E_PORT", async () => {
    const { baseURL, server } = await load("5190");
    expect(baseURL).toBe("http://localhost:5190");
    expect(server?.url).toBe("http://localhost:5190");
    expect(server?.command).toBe("npm run dev -- --port 5190");
  });
});
