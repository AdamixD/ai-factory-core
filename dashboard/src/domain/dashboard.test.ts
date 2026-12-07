import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import { boardColumn, boardItems, currentEpic, githubUrl, specKitPosition, stageProgress, statusTone } from "./dashboard";

describe("specKitPosition", () => {
  it("maps the router's steps onto the Spec Kit steps", () => {
    expect(specKitPosition("specify")).toEqual({ index: 0, done: false });
    expect(specKitPosition("clarify-plan")).toEqual({ index: 1, done: false });
    expect(specKitPosition("tasks")).toEqual({ index: 3, done: false });
    expect(specKitPosition("analyze-implement")).toEqual({ index: 4, done: false });
    expect(specKitPosition("review")).toEqual({ index: 5, done: false });
    expect(specKitPosition("ci")).toEqual({ index: 6, done: false });
    expect(specKitPosition("done")).toEqual({ index: 7, done: true });
  });

  it("places a reviewed hotfix's pull request steps at Merge (ADR-0065)", () => {
    expect(specKitPosition("hotfix-develop")).toEqual({ index: 6, done: false });
    expect(specKitPosition("hotfix-main")).toEqual({ index: 6, done: false });
  });

  it("has no position off the full path", () => {
    for (const step of ["no-feature", "lean", "spike", "sync", "no-base", "bootstrap"]) expect(specKitPosition(step)).toBeNull();
  });
});

describe("the plan board", () => {
  it("puts other states in the nearest column", () => {
    expect(boardColumn("needs-clarification")).toBe("planned");
    expect(boardColumn("deferred")).toBe("planned");
    expect(boardColumn("dropped")).toBe("done");
    expect(boardColumn("in-progress")).toBe("in-progress");
  });

  it("groups the items of a horizon without the epic", () => {
    const columns = boardItems(fixture().items, ["Now"]);
    expect(columns["in-progress"].map((item) => item.id)).toEqual(["US-04"]);
    expect(columns.ready.map((item) => item.id)).toEqual(["T-10"]);
    expect(columns.done.map((item) => item.id)).toEqual(["US-08", "T-09"]);
    expect(Object.values(columns).flat().some((item) => item.kind === "epic")).toBe(false);
    expect(boardItems(fixture().items, ["Next"]).planned.map((item) => item.id)).toEqual(["US-06", "US-07"]);
  });

  it("finds the current epic and counts the stage's progress", () => {
    const { items } = fixture();
    expect(currentEpic(items)?.id).toBe("E3");
    expect(stageProgress(items)).toEqual({ done: 1, total: 4 });
  });
});

describe("statusTone", () => {
  it("gives each lifecycle status a tone", () => {
    expect(statusTone("accepted")).toBe("success");
    expect(statusTone("pass with remarks")).toBe("info");
    expect(statusTone("pass")).toBe("success");
    expect(statusTone("proposed")).toBe("warning");
    expect(statusTone("blocked")).toBe("destructive");
    expect(statusTone("deprecated (→ FR-90)")).toBe("neutral");
    expect(statusTone(null)).toBe("neutral");
  });
});

it("links to GitHub only with a repository URL", () => {
  const dashboard = fixture();
  expect(githubUrl(dashboard, "pull", 30)).toBe("https://github.com/acme/demo-core/pull/30");
  expect(githubUrl(dashboard, "blob", "docs/x.md")).toBe(`https://github.com/acme/demo-core/blob/${dashboard.generated.head}/docs/x.md`);
  expect(githubUrl(fixture((d) => (d.repository.url = null)), "issues", 4)).toBeNull();
});
