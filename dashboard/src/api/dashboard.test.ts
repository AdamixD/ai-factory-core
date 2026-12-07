import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import { ContractError, fetchDashboard } from "./dashboard";

const respond = (body: unknown, status = 200) => async () => new Response(JSON.stringify(body), { status });

describe("fetchDashboard", () => {
  it("returns a document of schema 1", async () => {
    const document = await fetchDashboard("dashboard.json", respond(fixture()));
    expect(document.stage.current).toBe("KM3");
  });

  it("refuses another schema", async () => {
    await expect(fetchDashboard("dashboard.json", respond({ ...fixture(), schema: 2 }))).rejects.toBeInstanceOf(ContractError);
    await expect(fetchDashboard("dashboard.json", respond([]))).rejects.toThrow("schema undefined");
  });

  it("fails on an HTTP error", async () => {
    await expect(fetchDashboard("dashboard.json", respond({}, 404))).rejects.toThrow("HTTP 404");
  });
});
