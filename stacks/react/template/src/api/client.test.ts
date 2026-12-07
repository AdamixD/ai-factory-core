import { afterEach, describe, expect, it, vi } from "vitest";
import { request } from "./client";

// The API base URL (ai-factory-core ADR-0047, spec 196 FR-006): empty means the same origin.
function stubFetch() {
  return vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify({ ok: true }), { status: 200 }));
}

afterEach(() => vi.unstubAllEnvs());

describe("request", () => {
  it("calls the same origin without VITE_API_BASE_URL", async () => {
    vi.stubEnv("VITE_API_BASE_URL", undefined);
    const fetch = stubFetch();
    await expect(request("/v1/items")).resolves.toEqual({ ok: true });
    expect(fetch).toHaveBeenCalledWith("/v1/items", expect.anything());
  });

  it("prefixes every path with VITE_API_BASE_URL", async () => {
    vi.stubEnv("VITE_API_BASE_URL", "https://api.example.test");
    const fetch = stubFetch();
    await request("/v1/items", { method: "POST", body: "{}" });
    expect(fetch).toHaveBeenCalledWith("https://api.example.test/v1/items", expect.objectContaining({ method: "POST" }));
  });
});
