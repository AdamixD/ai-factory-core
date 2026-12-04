// @vitest-environment node
// The fixed time of the end-to-end tests (ai-factory-core #146, FR-24, ADR-0037): the product
// sets it in e2e/clock.ts, a file it owns; the protected helper e2e/state.ts fixes every test's
// clock at it and stops the run on a value that is not an ISO 8601 date and time with Z or an
// offset (a time without a zone would depend on the machine).
import { afterEach, describe, expect, it, vi } from "vitest";
import * as clock from "./e2e/clock.ts";

async function load(value?: string) {
  vi.resetModules();
  if (value === undefined) vi.doUnmock("./e2e/clock.ts");
  else vi.doMock("./e2e/clock.ts", () => ({ FIXED_TIME: value }));
  return import("./e2e/state.ts");
}

afterEach(() => {
  vi.doUnmock("./e2e/clock.ts");
  vi.resetModules();
});

describe("e2e/state.ts fixed time", () => {
  it("takes the time from e2e/clock.ts", async () => {
    const state = await load();
    expect(state.FIXED_TIME).toBe(clock.FIXED_TIME);
  });

  it("follows a time the product sets", async () => {
    const state = await load("2026-12-15T09:00:00Z");
    expect(state.FIXED_TIME).toBe("2026-12-15T09:00:00Z");
  });

  it("accepts an explicit offset", async () => {
    const state = await load("2026-12-15T10:00:00+01:00");
    expect(new Date(state.FIXED_TIME).toISOString()).toBe("2026-12-15T09:00:00.000Z");
  });

  it("stops the run on a value that is not a date and time with a zone", async () => {
    for (const value of ["15.12.2026", "2026-12-15T09:00:00", "2026-12-15", "2026-02-30T09:00:00Z", "2026-12-15T24:30:00Z", ""]) {
      await expect(load(value), value).rejects.toThrow(
        `e2e/clock.ts: FIXED_TIME must be an ISO 8601 date and time with Z or an offset, got "${value}"`,
      );
    }
  });
});
