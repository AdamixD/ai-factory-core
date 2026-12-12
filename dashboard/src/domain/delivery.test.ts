import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import { cardsOf, durationParts, hasCard, mergedIn, perWeek, RATE_MIN_SECONDS, share, windowOf } from "./delivery";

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
