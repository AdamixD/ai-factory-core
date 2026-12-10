import { expect, it } from "vitest";
import { en } from "./en";
import { pl } from "./pl";

function keys(value: unknown, prefix = ""): string[] {
  if (typeof value !== "object" || value === null) return [prefix];
  return Object.entries(value).flatMap(([key, inner]) => keys(inner, prefix ? `${prefix}.${key}` : key));
}

it("has the same keys in English and Polish", () => {
  expect(keys(pl).sort()).toEqual(keys(en).sort());
});

it("reads a duration below a minute as < 1 min, never 0 min (spec 524 FR-015)", () => {
  for (const text of [en, pl]) {
    expect(text.duration(0, 0, 0)).toBe("< 1 min");
    expect(text.duration(0, 0, 1)).toBe("1 min");
  }
  expect(pl.execution.commits).toBe("commity (koniec kroku, w przybliżeniu)");
});
