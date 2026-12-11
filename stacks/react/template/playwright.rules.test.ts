// @vitest-environment node
// The end-to-end server (ai-factory-core #142, FR-13, FR-24): every run starts the product's own
// dev server on the end-to-end port, never reuses whatever answers there, and never uses the
// developer's preview port 5173 – otherwise e2e and e2e:shots can test another application.
// A taken end-to-end port fails loudly: Playwright refuses a server already on it, and Vite's
// strictPort (vite.config.ts) keeps the dev server from moving to another port.
import { afterEach, describe, expect, it, vi } from "vitest";
import viteConfig from "./vite.config.ts";

const DEV_PORT = 5173;

async function load(port?: string, emulated?: string) {
  vi.resetModules();
  if (port === undefined) vi.stubEnv("AF_E2E_PORT", undefined);
  else vi.stubEnv("AF_E2E_PORT", port);
  vi.stubEnv("AF_E2E_EMULATED", emulated);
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

  it("fails on a taken port instead of moving to another one (Vite strictPort)", () => {
    expect(viteConfig.server?.strictPort).toBe(true);
  });

  it("refuses an AF_E2E_PORT that is not a port number", async () => {
    for (const value of ["abc", "0", "70000", "51.5"]) {
      await expect(load(value), value).rejects.toThrow(`AF_E2E_PORT must be a port number from 1 to 65535, got "${value}"`);
    }
  });

  // Under amd64 emulation (Apple silicon) the server takes minutes to start; scripts/baselines.mjs
  // marks the container with AF_E2E_EMULATED=1. Elsewhere – CI included – a server that does not
  // answer within a minute is broken and fails fast (ai-factory-core #526).
  it("gives the server 60 s to start, 900 s only under emulation", async () => {
    expect((await load()).server?.timeout).toBe(60_000);
    expect((await load(undefined, "0")).server?.timeout).toBe(60_000);
    expect((await load(undefined, "yes")).server?.timeout).toBe(60_000);
    expect((await load(undefined, "1")).server?.timeout).toBe(900_000);
  });

  it("takes the port from AF_E2E_PORT", async () => {
    const { baseURL, server } = await load("5190");
    expect(baseURL).toBe("http://localhost:5190");
    expect(server?.url).toBe("http://localhost:5190");
    expect(server?.command).toBe("npm run dev -- --port 5190");
  });
});
