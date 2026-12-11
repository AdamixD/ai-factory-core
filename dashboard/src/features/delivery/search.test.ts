import { describe, expect, it } from "vitest";
import { WINDOW_IDS } from "@/domain/dashboard";
import { WINDOW_PARAMS, windowId, windowSearch } from "./search";

// The window in Delivery's URL (spec 577 data-model.md "Window in the URL", CR-030).

describe("the window in the URL", () => {
  it("maps every window to its URL value and back", () => {
    expect(WINDOW_IDS.map((id) => WINDOW_PARAMS[id])).toEqual(["release", "1d", "7d", "30d", "90d"]);
    for (const id of WINDOW_IDS) expect(windowId(WINDOW_PARAMS[id])).toBe(id);
  });

  it("reads 1d and 7d and falls back to the latest release", () => {
    expect(windowSearch.schema.parse({ window: "1d" })).toEqual({ window: "1d" });
    expect(windowSearch.schema.parse({ window: "7d" })).toEqual({ window: "7d" });
    expect(windowSearch.schema.parse({ window: "7" })).toEqual({ window: "release" });
    expect(windowSearch.schema.parse({ window: "bogus" })).toEqual({ window: "release" });
    expect(windowSearch.schema.parse({})).toEqual({ window: "release" });
  });
});
