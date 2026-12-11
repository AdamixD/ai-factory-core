import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import { knownOwnerValues, openPullRequestsOf, ownerOf, ownerOptions, ownerValues, refLabel, refTitle } from "./owner";

// The fixture's issues (scripts/tests/test_factory_dashboard.py FIXTURE_GITHUB): E3 (#3) holds US-04 (#4),
// T-05 (#5), the rowless story #7 and the Bug #21 under US-04; the Bug #24 sits under the rowless epic #40.

describe("owners (spec 620)", () => {
  const dashboard = fixture();

  it("looks an issue's item and epic up in the document", () => {
    expect(ownerOf(dashboard, 4)).toEqual({ kind: "known", item: { id: "US-04", issue: 4 }, epic: { id: "E3", issue: 3 } });
    expect(ownerOf(dashboard, 21)).toEqual({ kind: "known", item: { id: "US-04", issue: 4 }, epic: { id: "E3", issue: 3 } });
    expect(ownerValues(ownerOf(dashboard, 24))).toEqual({ item: "#24", epic: "#40" });
    expect(ownerValues(ownerOf(dashboard, 7))).toEqual({ item: "#7", epic: "E3" });
  });

  it("tells an issue the document does not list from a pull request without an issue", () => {
    expect(ownerOf(dashboard, 999)).toEqual({ kind: "pending" });
    expect(ownerOf(dashboard, null)).toEqual({ kind: "none" });
    expect(ownerValues({ kind: "pending" })).toEqual({ item: "", epic: "" });
  });

  it("names an item or an epic by its row, else by its issue", () => {
    expect(refLabel({ id: "E3", issue: 3 })).toBe("E3");
    expect(refLabel({ id: null, issue: 40 })).toBe("#40");
    expect(refTitle(dashboard, { id: "US-04", issue: 4 })).toBe("Edit formulas (ADR-0001)");
    expect(refTitle(dashboard, { id: null, issue: 40 })).toBe("Maintenance");
    expect(refTitle(dashboard, { id: null, issue: 999 })).toBe("");
  });

  it("offers the rows' values and the known chosen ones, roadmap IDs first", () => {
    const known = knownOwnerValues(dashboard);
    expect(known.has("US-06")).toBe(true);
    expect(known.has("#24")).toBe(true);
    expect(known.has("US-99")).toBe(false);
    expect(ownerOptions(["#7", "US-04", "", "US-04", "#24"], ["US-06", "US-99"], known).map((option) => option.value)).toEqual([
      "US-04",
      "US-06",
      "#7",
      "#24",
    ]);
  });

  it("counts an item's open pull requests, those of the Bugs under it included", () => {
    expect(openPullRequestsOf(dashboard, "US-04").map((pr) => pr.number)).toEqual([30, 33]);
    // #33 as the fix of the Bug #21, a sub-issue of US-04's issue #4
    const bugFix = fixture((d) => Object.assign(d.github.pull_requests[3]!, { issue: 21, branch: "fix/21-crash" }));
    expect(openPullRequestsOf(bugFix, "US-04").map((pr) => pr.number)).toEqual([30, 33]);
    expect(openPullRequestsOf(bugFix, "#21")).toEqual([]);
    expect(openPullRequestsOf(dashboard, "US-06")).toEqual([]);
  });
});
