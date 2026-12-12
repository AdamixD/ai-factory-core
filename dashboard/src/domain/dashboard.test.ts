import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import { jiraTracker } from "@/test/tracker";
import {
  boardColumn,
  boardItems,
  checksOf,
  currentEpic,
  currentEpics,
  gateTone,
  issueCards,
  githubUrl,
  isFinal,
  isRetired,
  issueOfBranch,
  jiraUrl,
  specKitPosition,
  stageProgress,
  statusTone,
  ticketOf,
  waitingDecisions,
} from "./dashboard";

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
    // the live states of spec 622: US-04 and T-05 have open pull requests, US-06 a work branch
    expect(columns["in-review"].map((item) => item.id)).toEqual(["US-04", "T-05"]);
    expect(columns["in-progress"].map((item) => item.id)).toEqual([]);
    expect(columns.ready.map((item) => item.id)).toEqual(["T-10"]);
    expect(columns.done.map((item) => item.id)).toEqual(["US-08", "T-09"]);
    expect(Object.values(columns).flat().some((item) => item.kind === "epic")).toBe(false);
    expect(boardItems(fixture().items, ["Next"]).planned.map((item) => item.id)).toEqual(["US-07"]);
    expect(boardItems(fixture().items, ["Next"])["in-progress"].map((item) => item.id)).toEqual(["US-06"]);
  });

  it("puts in-review in its own column", () => {
    expect(boardColumn("in-review")).toBe("in-review");
  });

  it("lists every epic in progress as current, else the first epic of Now (spec 622)", () => {
    const { items } = fixture();
    expect(currentEpics(items).map((item) => item.id)).toEqual(["E3"]);
    const two = fixture((d) => d.items.push({ ...d.items[0]!, id: "E9", horizon: "Next", state: "in-progress" }));
    expect(currentEpics(two.items).map((item) => item.id)).toEqual(["E3", "E9"]);
    const none = fixture((d) => d.items.forEach((item) => (item.kind === "epic" ? (item.state = "ready") : undefined)));
    expect(currentEpics(none.items).map((item) => item.id)).toEqual(["E3"]);
  });

  it("gives open Bugs and Tasks without a row a card in their epic's horizon (spec 622)", () => {
    const cards = issueCards(fixture(), ["Now"]);
    // #20 (Task under E3, claimed) and #21 (Bug under US-04, closed by #31's body); #24 is closed, #3 and #40 are Epics
    expect(Object.fromEntries(Object.entries(cards).map(([column, list]) => [column, list.map((i) => i.number)]))).toEqual({
      planned: [],
      ready: [],
      "in-progress": [20],
      "in-review": [21],
      done: [],
    });
    expect(Object.values(issueCards(fixture(), ["Next"])).flat()).toEqual([]);
    // an issue whose epic has no row sits in Now; one whose epic's row is in Next sits there
    const moved = fixture((d) => {
      d.issues.find((i) => i.number === 20)!.epic = { id: null, issue: 40 };
      d.items.find((item) => item.id === "E3")!.horizon = "Next";
    });
    expect(issueCards(moved, ["Now"])["in-progress"].map((i) => i.number)).toEqual([20]);
    expect(issueCards(moved, ["Next"])["in-review"].map((i) => i.number)).toEqual([21]);
  });

  it("finds the current epic and counts the stage's progress", () => {
    const { items } = fixture();
    expect(currentEpic(items)?.id).toBe("E3");
    expect(stageProgress(items)).toEqual({ done: 1, total: 4 });
  });
});

describe("statusTone", () => {
  // The state map of the colour budget (#642): a tint only for an exception.
  it.each([
    ["blocked", "destructive"],
    ["failure", "destructive"],
    ["failing", "destructive"],
    ["conflict", "destructive"],
    ["proposed", "warning"],
    ["needs-clarification", "warning"],
    ["in-progress", "info"],
    ["in progress", "info"],
    ["in-review", "info"],
    ["in review · checks running", "info"],
    ["ready", "info"],
    ["open", "info"],
    ["running", "info"],
    ["accepted", "success"],
    ["implemented", "success"],
    ["verified", "success"],
    ["done", "success"],
    ["merged", "success"],
    ["success", "success"],
    ["pass", "success"],
    ["pass with remarks", "success"],
    ["planned", "neutral"],
    ["draft", "neutral"],
    ["pending", "neutral"],
    ["rejected", "neutral"],
    ["superseded", "neutral"],
    ["deprecated (→ FR-90)", "neutral"],
    ["dropped", "neutral"],
    ["deferred", "neutral"],
    ["no review", "neutral"],
  ] as const)("gives %s the tone %s", (status, tone) => {
    expect(statusTone(status)).toBe(tone);
  });

  it("is neutral without a status", () => {
    expect(statusTone(null)).toBe("neutral");
    expect(statusTone("")).toBe("neutral");
  });
});

it("links to GitHub only with a repository URL", () => {
  const dashboard = fixture();
  expect(githubUrl(dashboard, "pull", 30)).toBe("https://github.com/acme/demo-core/pull/30");
  expect(githubUrl(dashboard, "blob", "docs/x.md")).toBe(`https://github.com/acme/demo-core/blob/${dashboard.generated.head}/docs/x.md`);
  expect(githubUrl(dashboard, "commit", "def5678")).toBe("https://github.com/acme/demo-core/commit/def5678"); // spec 565
  expect(githubUrl(fixture((d) => (d.repository.url = null)), "issues", 4)).toBeNull();
});

describe("ticketOf and jiraUrl (spec 621)", () => {
  it("finds a key only in an available tracker", () => {
    expect(ticketOf(fixture(), "US-04")).toBeNull(); // tracker: null
    const dashboard = fixture((d) => (d.tracker = jiraTracker()));
    expect(ticketOf(dashboard, "US-04")).toEqual({ key: "FIN-2", state: "In Progress" });
    expect(ticketOf(dashboard, "#24")?.key).toBe("FIN-7");
    expect(ticketOf(dashboard, "T-05")).toBeNull();
    expect(ticketOf(dashboard, "constructor")).toBeNull();
    expect(ticketOf(fixture((d) => (d.tracker = jiraTracker("offline"))), "US-04")).toBeNull();
  });

  it("links to the ticket's page", () => {
    expect(jiraUrl(jiraTracker(), "FIN-2")).toBe("https://example.atlassian.net/browse/FIN-2");
    expect(jiraUrl({ ...jiraTracker(), site: "https://example.atlassian.net/" }, "FIN-2")).toBe("https://example.atlassian.net/browse/FIN-2");
  });
});

describe("checksOf (the snapshot's checks() rule, US-41)", () => {
  const done = (conclusion: string) => ({ status: "completed", conclusion });
  it("is none without check runs or statuses", () => {
    expect(checksOf([], [])).toBe("none");
  });
  it("fails on any failed run or status", () => {
    expect(checksOf([done("success"), done("failure")], [])).toBe("failure");
    expect(checksOf([{ status: "in_progress", conclusion: null }, done("cancelled")], [])).toBe("failure");
    expect(checksOf([done("success")], [{ state: "error" }])).toBe("failure");
    expect(checksOf([], [{ state: "failure" }])).toBe("failure");
  });
  it("passes when everything finished with a passing result", () => {
    expect(checksOf([done("success"), done("skipped"), done("neutral")], [{ state: "success" }])).toBe("success");
  });
  it("is pending while a run or a status is not finished", () => {
    expect(checksOf([done("success"), { status: "queued", conclusion: null }], [])).toBe("pending");
    expect(checksOf([done("success")], [{ state: "pending" }])).toBe("pending");
    expect(checksOf([done("stale")], [])).toBe("pending");
  });
});

describe("isFinal", () => {
  it("is final only with checks that all finished", () => {
    expect(isFinal([], [])).toBe(false);
    expect(isFinal([{ status: "completed", conclusion: "success" }], [{ state: "success" }])).toBe(true);
    expect(isFinal([{ status: "completed", conclusion: "failure" }], [])).toBe(true);
    expect(isFinal([{ status: "in_progress", conclusion: null }], [])).toBe(false);
    expect(isFinal([{ status: "completed", conclusion: "success" }], [{ state: "pending" }])).toBe(false);
  });
});

describe("issueOfBranch (GR-GIT-003)", () => {
  it("reads the issue of a work branch", () => {
    expect(issueOfBranch("feat/436-live-dashboard")).toBe(436);
    expect(issueOfBranch("chore/204-release-v0.2.0")).toBe(204);
    expect(issueOfBranch("sync/12-core-v0.3.4")).toBe(12);
  });
  it("is null for other branches", () => {
    for (const branch of ["develop", "feature/42_x", "feat/042-x", "feat/42-Upper", "claude/us41-x", null]) expect(issueOfBranch(branch)).toBeNull();
  });
});

describe("alarms (spec 643)", () => {
  it("tints every closed gate destructive except a clarification that is due", () => {
    for (const blocks of ["stage", "merge", "pr", "new-work", "specify"]) {
      expect(gateTone({ id: "deferred-findings", blocks, reason: "r" })).toBe("destructive");
    }
    expect(gateTone({ id: "clarification-due", blocks: "specify", reason: "r" })).toBe("warning");
  });

  it("counts only the rows whose status is exactly proposed", () => {
    const dashboard = fixture((d) => {
      d.adrs = [
        { id: "ADR-0001", title: "a", status: "proposed", date: null, path: "p", relations: [], cites: [] },
        { id: "ADR-0002", title: "b", status: "accepted", date: null, path: "p", relations: [], cites: [] },
      ];
      d.changes = [];
      d.requirements = d.requirements.map((row, index) => ({ ...row, status: index === 0 ? "proposed" : "implemented" }));
    });
    expect(waitingDecisions(dashboard)).toEqual({ adrs: 1, changes: 0, requirements: 1 });
  });

  it("marks superseded and deprecated rows retired, and gives in-review the info tone", () => {
    expect([isRetired("superseded"), isRetired("deprecated"), isRetired("rejected"), isRetired(null)]).toEqual([true, true, false, false]);
    // US-55 computes an item's state; in-review is happening work, not an alarm
    expect(statusTone("in-review")).toBe("info");
    expect(statusTone("rejected")).toBe("neutral");
  });
});
