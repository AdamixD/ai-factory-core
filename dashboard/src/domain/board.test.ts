import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import {
  type BoardSearch,
  boardOf,
  cardsOf,
  columnOf,
  defaultPeriod,
  epicsIn,
  epicSummaries,
  epicChoices,
  facetCounts,
  inPeriod,
  mergeOf,
  periodOf,
  periodsOf,
} from "./board";
import { type Dashboard, epicsOfRows, type Item } from "./dashboard";

// spec 687: the fixture holds E3 (Now) with US-04 in review, T-05 in review after US-04, T-10 ready, US-08 done and
// T-09 dropped; Next holds US-06 (in progress by its branch) and US-07 (needs clarification) without an epic row; the
// rowless Bug #21 (E3) is in review, Bug #24 is done by #14 (2026-01-07), Task #20 is a deferred-findings Task; the
// only tag is v0.1.0 and the document's time 2026-01-15.

const ALL: BoardSearch = { epic: [], horizon: [], type: [], done: "release" };
const ids = (cards: { id: string }[]) => cards.map((card) => card.id);

function row(id: string, kind: Item["kind"], horizon: Item["horizon"], state: string, after: string[] = [], issue: number | null = null): Item {
  return { id, title: id, kind, horizon, state, row_state: state, fr: [], after, issue, notes: "", cites: [], pull_requests: [] };
}

/** The fixture with a second epic in Later, a later tag on #11 and a merge released in it (several tags). */
function tagged(): Dashboard {
  return fixture((d) => {
    d.items.push(row("E9", "epic", "Later", "planned"), row("US-11", "story", "Later", "in-progress", [], 11), row("T-12", "task", "Later", "done", [], 12));
    d.release.tags = [
      { tag: "v0.1.0", date: "2025-11-20T10:00:00Z" },
      { tag: "v0.2.0", date: "2026-01-09T10:00:00Z" },
    ];
    d.merged.push({ sha: "abc", date: "2026-01-08T09:00:00Z", subject: "feat: #12 x (#15)", type: "feat", issue: 12, pull_request: 15, files: [], released_in: "v0.2.0" });
  });
}

describe("columnOf", () => {
  it("puts planned, needs-clarification and deferred in To do and ready in Defined", () => {
    expect(["planned", "needs-clarification", "deferred", "ready", "in-progress", "in-review", "done", "dropped"].map(columnOf)).toEqual([
      "todo",
      "todo",
      "todo",
      "defined",
      "in-progress",
      "in-review",
      "done",
      "done",
    ]);
  });
});

describe("epicsOfRows", () => {
  it("gives each row the last epic above it in its horizon block, and none across blocks", () => {
    const epics = epicsOfRows(tagged().items);
    expect(epics.get("US-04")).toBe("E3");
    expect(epics.get("T-09")).toBe("E3");
    expect(epics.has("US-06")).toBe(false); // Next has no epic row
    expect(epics.get("US-11")).toBe("E9");
    expect(epics.has("E3")).toBe(false);
  });
});

describe("mergeOf", () => {
  it("takes the latest merged pull request that cites the issue", () => {
    expect(mergeOf(fixture(), 5)).toEqual({ date: "2026-01-12T10:00:00Z", released_in: null });
    expect(mergeOf(fixture(), 1)).toEqual({ date: "2025-11-20T10:00:00Z", released_in: "v0.1.0" });
    expect(mergeOf(fixture(), 8)).toBeNull(); // done in the snapshot without a merge: in no period
    expect(mergeOf(fixture(), null)).toBeNull();
  });

  it("counts an issue the live layer saw closed as merged at the document's time, over an older merge", () => {
    const d = fixture((doc) => {
      doc.issues.find((issue) => issue.number === 5)!.closed_live = true;
    });
    expect(mergeOf(d, 5)).toEqual({ date: "2026-01-15T08:50:00Z", released_in: null });
  });

  it("reads a merge without release data from an older collector as unreleased", () => {
    const d = fixture((doc) => doc.merged.forEach((entry) => delete entry.released_in));
    expect(mergeOf(d, 1)?.released_in).toBeNull();
  });
});

describe("cardsOf", () => {
  it("makes a card of every row but epics and of the rowless Bugs and Tasks, and hides deferred findings", () => {
    const { cards, hidden } = cardsOf(fixture());
    expect(ids(cards)).toEqual(["US-04", "T-05", "T-10", "US-08", "T-09", "US-06", "US-07", "#21", "#24"]);
    expect(hidden).toBe(1); // #20
    const bug = cards.find((card) => card.id === "#21");
    expect(bug).toMatchObject({ kind: "issue", type: "Bug", epic: "E3", horizon: "Now", column: "in-review" });
    expect(cards.find((card) => card.id === "US-06")).toMatchObject({ epic: null, horizon: "Next", type: "User Story", column: "in-progress" });
  });

  it("lists what a card waits for: predecessors not done, a dropped one included", () => {
    const d = fixture((doc) => {
      doc.items.push(row("T-13", "task", "Now", "planned", ["US-08", "T-09", "US-04", "X-1"]));
    });
    const card = cardsOf(d).cards.find((c) => c.id === "T-13");
    expect(card?.waits).toEqual([
      { id: "T-09", state: "dropped" },
      { id: "US-04", state: "in-review" },
    ]);
    expect(cardsOf(d).cards.find((c) => c.id === "T-10")?.waits).toEqual([]);
    // T-05 waits on US-04 by its row but is in review: a started card waits for nothing (AC US4)
    expect(cardsOf(d).cards.find((c) => c.id === "T-05")?.waits).toEqual([]);
  });
});

describe("deferred findings and live closes", () => {
  it("never shows a deferred-findings Task, open or closed and cited by a merge (R6)", () => {
    const d = fixture((doc) => {
      doc.issues.push({ ...doc.issues.find((issue) => issue.number === 24)!, number: 26, title: "Deferred review findings of #11" });
      doc.merged.unshift({ sha: "f", date: "2026-01-14T10:00:00Z", subject: "chore: #26 resolve (#16)", type: "chore", issue: 26, pull_request: 16, files: [], released_in: null });
    });
    const { columns, hidden } = boardOf(d, ALL);
    expect(ids(columns.done)).toEqual(["#24"]);
    expect(hidden).toBe(1); // #20 open; the closed #26 is not counted
  });

  it("moves a rowless Bug the live layer saw closed to Done (R5)", () => {
    const d = fixture((doc) => {
      const crash = doc.issues.find((issue) => issue.number === 21)!;
      Object.assign(crash, { state: "done", closed_live: true });
    });
    expect(ids(boardOf(d, { ...ALL, done: "7" }).columns.done)).toEqual(["#21"]);
  });
});

describe("boardOf", () => {
  it("shows every open item whatever its horizon, by column, sorted by epic then row", () => {
    const { columns, hidden } = boardOf(fixture(), ALL);
    expect(ids(columns.todo)).toEqual(["US-07"]);
    expect(ids(columns.defined)).toEqual(["T-10"]);
    expect(ids(columns["in-progress"])).toEqual(["US-06"]);
    expect(ids(columns["in-review"])).toEqual(["US-04", "T-05", "#21"]);
    expect(ids(columns.done)).toEqual(["#24"]);
    expect(hidden).toBe(1);
  });

  it("filters by epic, horizon and type", () => {
    const d = tagged();
    expect(ids(boardOf(d, { ...ALL, epic: ["E9"] }).columns["in-progress"])).toEqual(["US-11"]);
    expect(ids(boardOf(d, { ...ALL, epic: ["none"] }).columns["in-progress"])).toEqual(["US-06"]);
    expect(ids(boardOf(d, { ...ALL, horizon: ["Next"] }).columns["in-progress"])).toEqual(["US-06"]);
    expect(ids(boardOf(d, { ...ALL, horizon: ["Now"] }).columns["in-review"])).toEqual(["US-04", "T-05", "#21"]);
    expect(ids(boardOf(d, { ...ALL, type: ["Bug"] }).columns["in-review"])).toEqual(["#21"]);
    expect(ids(boardOf(d, { ...ALL, horizon: ["Next", "Later"] }).columns["in-progress"])).toEqual(["US-11", "US-06"]); // no epic sorts last
    expect(ids(boardOf(d, { ...ALL, epic: ["E9", "none"] }).columns["in-progress"])).toEqual(["US-11", "US-06"]);
    expect(ids(boardOf(d, { ...ALL, epic: ["E3"], type: ["Task"] }).columns["in-review"])).toEqual(["T-05"]);
  });

  it("drops filter values the document does not know (UX-FILTER-01)", () => {
    const { search, columns } = boardOf(fixture(), { ...ALL, epic: ["E99"], done: "v9" });
    expect(search).toEqual({ epic: [], horizon: [], type: [], done: "release" });
    expect(ids(columns["in-review"])).toEqual(["US-04", "T-05", "#21"]);
  });

  it("shows the Done column for the period, newest merge first", () => {
    const d = tagged();
    expect(ids(boardOf(d, { ...ALL, done: "release" }).columns.done)).toEqual(["#24"]);
    expect(ids(boardOf(d, { ...ALL, done: "v0.1.0" }).columns.done)).toEqual(["T-12", "#24"]);
    expect(ids(boardOf(d, { ...ALL, done: "30" }).columns.done)).toEqual(["T-12", "#24"]);
    expect(ids(boardOf(d, { ...ALL, done: "7" }).columns.done)).toEqual(["T-12"]);
    expect(boardOf(d, { ...ALL, done: "v9.9.9" }).search.done).toBe("release");
  });
});

describe("facetCounts", () => {
  it("counts the cards each value would leave under the other filters and the period (UX-FILTER-02)", () => {
    const counts = facetCounts(fixture(), ALL);
    expect(Object.fromEntries(counts.epic)).toEqual({ E3: 4, none: 2, "#40": 1 }); // E3: US-04, T-05, T-10, #21; none: US-06, US-07; #24 under the epic issue #40
    expect(Object.fromEntries(counts.type)).toEqual({ "User Story": 3, Task: 2, Bug: 2 });
    expect(counts.horizon.get("Next")).toBe(2);
    const bugs = facetCounts(fixture(), { ...ALL, type: ["Bug"] });
    expect(Object.fromEntries(bugs.epic)).toEqual({ E3: 1, "#40": 1 });
    expect(epicChoices(fixture()).map((choice) => choice.value)).toEqual(["E3", "#40", "none"]);
    expect(Object.fromEntries(bugs.type)).toEqual({ "User Story": 3, Task: 2, Bug: 2 }); // its own facet ignores itself
  });
});

describe("periods", () => {
  it("offers since the latest release and each tag when tagged, else 7 and 30 days with 30 as the default", () => {
    expect(periodsOf(tagged())).toEqual(["release", "v0.2.0", "v0.1.0", "7", "30"]);
    expect(defaultPeriod(tagged())).toBe("release");
    const bare = fixture((d) => {
      d.release.tags = [];
    });
    expect(periodsOf(bare)).toEqual(["7", "30"]);
    expect(defaultPeriod(bare)).toBe("30");
    expect(periodOf(bare, "release")).toBe("30");
    const older = fixture((d) => {
      delete d.release.tags;
    });
    expect(defaultPeriod(older)).toBe("30");
  });

  it("decides a merge's period by its release, not its date", () => {
    const d = tagged();
    expect(inPeriod(d, { date: "2020-01-01T00:00:00Z", released_in: null }, "release")).toBe(true);
    expect(inPeriod(d, { date: "2026-01-14T00:00:00Z", released_in: "v0.2.0" }, "release")).toBe(false);
    expect(inPeriod(d, { date: "2020-01-01T00:00:00Z", released_in: "v0.2.0" }, "v0.1.0")).toBe(true);
    expect(inPeriod(d, { date: "2026-01-14T00:00:00Z", released_in: "v0.1.0" }, "v0.1.0")).toBe(false);
    expect(inPeriod(d, null, "30")).toBe(false);
  });
});

describe("epicSummaries", () => {
  it("lists every epic with its items and progress without dropped and deferred items", () => {
    const summaries = epicSummaries(tagged());
    expect(summaries.map((s) => [s.epic.id, s.group, s.done, s.total])).toEqual([
      ["E3", "in-progress", 1, 4],
      ["E9", "planned", 1, 2],
    ]);
    expect(summaries[0]?.items.map((item) => item.id)).toEqual(["US-04", "T-05", "T-10", "US-08", "T-09"]);
  });

  it("groups epics by state; deferred and dropped epics only under All", () => {
    const d = tagged();
    d.items.push(row("E10", "epic", "Later", "dropped"));
    const summaries = epicSummaries(d);
    expect(epicsIn(summaries, "in-progress").map((s) => s.epic.id)).toEqual(["E3"]);
    expect(epicsIn(summaries, "planned").map((s) => s.epic.id)).toEqual(["E9"]);
    expect(epicsIn(summaries, "done")).toEqual([]);
    expect(epicsIn(summaries, "all").map((s) => s.epic.id)).toEqual(["E3", "E9", "E10"]);
    expect(epicSummaries(d).find((s) => s.epic.id === "E10")).toMatchObject({ done: 0, total: 0, items: [] });
  });
});
