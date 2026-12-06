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
