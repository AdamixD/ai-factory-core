import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import type { Fact, Window, WindowMeasures } from "./dashboard";
import { cardsOf, compare, DIRECTIONS, dailySeries, durationParts, hasCard, MEASURES, mergedIn, perWeek, RATE_MIN_SECONDS, share, windowOf } from "./delivery";

describe("delivery rules", () => {
  it("divides only what is known", () => {
    expect(perWeek(2, 14 * 86400)).toBe(1);
    expect(perWeek(6, 30 * 86400)).toBe(1.4);
    // a window of at most 7 days shows its counts only (CR-030)
    expect(perWeek(2, 86400)).toBeNull();
    expect(RATE_MIN_SECONDS).toBe(7 * 86400);
    expect(perWeek(5, RATE_MIN_SECONDS)).toBeNull();
    expect(perWeek(5, RATE_MIN_SECONDS + 1)).not.toBeNull();
    expect(perWeek(null, 86400)).toBeNull();
    expect(perWeek(3, null)).toBeNull();
    expect(share(1, 4)).toBe(0.25);
    expect(share(0, 0)).toBeNull();
    expect(share(null, 3)).toBeNull();
  });

  it("splits a duration into days, hours and minutes", () => {
    expect(durationParts(93_600)).toEqual({ days: 1, hours: 2, minutes: 0 });
    expect(durationParts(3_959)).toEqual({ days: 0, hours: 1, minutes: 5 });
    expect(durationParts(-5)).toEqual({ days: 0, hours: 0, minutes: 0 });
  });

  it("lists the merges of a window, newest first", () => {
    const dashboard = fixture();
    const window = windowOf(dashboard, "30");
    expect(window).toBeDefined();
    expect(mergedIn(dashboard, window!).map((fact) => fact.number)).toEqual([13, 11, 14, 10]);
    expect(mergedIn(dashboard, { ...window!, start: null })).toEqual([]);
  });

  it("finds the cards of a pull request or an item", () => {
    const dashboard = fixture();
    const one = cardsOf(dashboard, { pr: 10 });
    expect(one.kind === "pull-request" && one.facts.map((fact) => fact.number)).toEqual([10]);
    const item = cardsOf(dashboard, { item: "US-04" });
    expect(item.kind === "item" && item.facts.map((fact) => fact.number)).toEqual([10, 30, 33]);
    expect(cardsOf(dashboard, { item: "US-99" })).toEqual({ kind: "unknown-item", id: "US-99" });
    expect(cardsOf(dashboard, {})).toEqual({ kind: "none" });
    expect(hasCard(dashboard, 10)).toBe(true);
    expect(hasCard(dashboard, 99)).toBe(false);
  });
});

// spec 643: the comparison with the previous window (ADR-0115) and the sparkline series
function measures(change?: Partial<WindowMeasures>): WindowMeasures {
  return {
    merges: 10,
    releases: 2,
    lead_time: { median: 3600, n: 5, reason: null },
    restore: { median: 7200, n: 1, reason: null },
    change_failure: { bugs: 1, features: 4, reason: null },
    review: { first_pass: { passed: 3, n: 4 }, rounds: { total: 6, n: 4 }, findings: { P0: 0, P1: 2, n: 4 } },
    ...change,
  };
}

function windowWith(current: WindowMeasures, previous: WindowMeasures | null): Window {
  const cost = { total: null, median: null, n: 0, without: 0, reason: null };
  return {
    ...current,
    id: "7",
    start: "2026-12-03T12:00:00Z",
    end: "2026-12-10T12:00:00Z",
    seconds: 7 * 86400,
    release: null,
    cost,
    previous: previous && { ...previous, start: "2026-11-26T12:00:00Z", end: "2026-12-03T12:00:00Z", seconds: 7 * 86400 },
  };
}

describe("compare (spec 643)", () => {
  it("declares a direction for every measure", () => {
    expect(Object.keys(DIRECTIONS).sort()).toEqual([...MEASURES].sort());
    expect(MEASURES.filter((measure) => DIRECTIONS[measure] === "up")).toEqual(["merges", "releases", "firstPass"]);
  });

  it("says better or worse by the measure's direction", () => {
    const more = windowWith(measures({ merges: 12, lead_time: { median: 7200, n: 5, reason: null } }), measures());
    expect(compare("merges", more)).toEqual({ kind: "better", change: 2, previous: 10 });
    // a longer lead time is worse
    expect(compare("leadTime", more)).toEqual({ kind: "worse", change: 3600, previous: 3600 });
    const fewer = windowWith(measures({ change_failure: { bugs: 0, features: 4, reason: null } }), measures());
    expect(compare("changeFailure", fewer)).toEqual({ kind: "better", change: -0.25, previous: 0.25 });
    const findings = windowWith(measures({ review: { first_pass: { passed: 1, n: 4 }, rounds: { total: 8, n: 4 }, findings: { P0: 1, P1: 2, n: 4 } } }), measures());
    expect(compare("findings", findings).kind).toBe("worse");
    expect(compare("firstPass", findings).kind).toBe("worse");
    expect(compare("meanRounds", findings).kind).toBe("worse");
  });

  it("says no change for an equal value", () => {
    const same = windowWith(measures(), measures());
    for (const measure of MEASURES) expect(compare(measure, same)).toEqual({ kind: "same", change: 0, previous: expect.any(Number) });
  });

  it("gives the reason when either value is missing, never an arrow from 0", () => {
    expect(compare("merges", windowWith(measures(), null))).toEqual({ kind: "none", reason: "no-previous", of: "previous" });
    expect(compare("merges", windowWith(measures(), measures({ merges: null })))).toEqual({ kind: "none", reason: "unknown", of: "previous" });
    expect(compare("leadTime", windowWith(measures(), measures({ lead_time: { median: null, n: 0, reason: null } })))).toEqual({
      kind: "none",
      reason: "no-sample",
      of: "previous",
    });
    expect(compare("restore", windowWith(measures({ restore: { median: null, n: null, reason: "offline" } }), measures()))).toEqual({
      kind: "none",
      reason: "unavailable",
      of: "current",
    });
    expect(compare("firstPass", windowWith(measures(), measures({ review: { first_pass: { passed: 0, n: 0 }, rounds: null, findings: null } })))).toEqual({
      kind: "none",
      reason: "no-sample",
      of: "previous",
    });
    expect(compare("meanRounds", windowWith(measures(), measures({ review: { first_pass: null, rounds: null, findings: null } })))).toEqual({
      kind: "none",
      reason: "unknown",
      of: "previous",
    });
  });

  it("reads the previous windows of the fixture", () => {
    const week = windowOf(fixture(), "7");
    expect(week?.previous?.end).toBe(week?.start);
    const quarter = windowOf(fixture(), "90");
    // the previous 90 days end before the history's first merge: no data, never 0
    expect(quarter && compare("merges", quarter)).toEqual({ kind: "none", reason: "unknown", of: "previous" });
  });
});

describe("dailySeries (spec 643)", () => {
  const merged = (number: number, opened: string | null, at: string) =>
    ({ number, state: "merged", times: { opened, merged: at } }) as unknown as Fact;
  const week = windowWith(measures(), null);

  it("counts the merges of each day and takes the median lead time, with gaps", () => {
    const series = dailySeries(week, [
      merged(1, "2026-12-10T11:00:00Z", "2026-12-10T12:00:00Z"), // the last day, at the end
      merged(2, "2026-12-10T09:00:00Z", "2026-12-10T10:00:00Z"),
      merged(3, "2026-12-09T10:00:00Z", "2026-12-10T10:00:00Z"),
      merged(4, null, "2026-12-04T11:00:00Z"), // the first day; no opening time
      merged(5, "2026-12-01T00:00:00Z", "2026-12-03T12:00:00Z"), // at the start: outside
    ]);
    expect(series.merges).toEqual([1, 0, 0, 0, 0, 0, 3]);
    // 3600, 3600 and 86400: the median is 3600
    expect(series.leadTime).toEqual([null, null, null, null, null, null, 3600]);
  });

  it("takes the floor of the mean of the two middle values", () => {
    const series = dailySeries(week, [merged(1, "2026-12-10T10:00:00Z", "2026-12-10T11:00:00Z"), merged(2, "2026-12-10T10:00:00Z", "2026-12-10T10:00:03Z")]);
    expect(series.leadTime.at(-1)).toBe(1801);
  });

  it("has no series without a merge, so no flat line is drawn", () => {
    expect(dailySeries(week, [])).toEqual({ merges: [], leadTime: [] });
    expect(dailySeries(week, [merged(1, null, "2026-12-01T00:00:00Z")])).toEqual({ merges: [], leadTime: [] }); // before the start
  });

  it("has no days without a start", () => {
    expect(dailySeries({ ...week, start: null, seconds: null }, [])).toEqual({ merges: [], leadTime: [] });
  });
});
