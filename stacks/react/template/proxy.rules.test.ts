// Proof of the dev proxy to the product's API (ai-factory-core ADR-0047, spec 196 FR-006): the
// prefixes of API_PATHS go to API_ORIGIN, and without API_ORIGIN nothing is proxied.
// @vitest-environment node
import { describe, expect, it } from "vitest";
import { apiProxy } from "./vite.config.ts";

const target = { target: "http://localhost:8000", changeOrigin: true };

describe("apiProxy", () => {
  it("proxies nothing without API_ORIGIN", () => {
    expect(apiProxy({})).toBeUndefined();
    expect(apiProxy({ API_ORIGIN: " ", API_PATHS: "/v1" })).toBeUndefined();
  });

  it("proxies /v1 by default", () => {
    expect(apiProxy({ API_ORIGIN: "http://localhost:8000" })).toEqual({ "/v1": target });
  });

  it("proxies every prefix of API_PATHS", () => {
    expect(apiProxy({ API_ORIGIN: "http://localhost:8000", API_PATHS: " /v1, /auth ,," })).toEqual({
      "/v1": target,
      "/auth": target,
    });
  });
});
