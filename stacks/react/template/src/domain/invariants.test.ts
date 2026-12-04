import { describe, expect, it } from "vitest";
import { caseFailure, describeFailure, formatFailures, parityFailures, shortPath, type VectorFile } from "@/test/vectors";
import { invariants } from "./invariants";

// The product's invariant vectors (tests/vectors/*.json at the product root, ai-factory-core
// FR-29) against the registry: the format of the managed schema, the parity of files and
// entries, and every case. With no vector files only the schema test runs.

const files = import.meta.glob<unknown>("../../../tests/vectors/*.json", { eager: true, import: "default" });
const schemas = import.meta.glob<object>("../../../.factory/schemas/invariant-vectors.schema.json", { eager: true, import: "default" });
const schema = Object.values(schemas)[0];

describe("invariant vectors (tests/vectors/)", () => {
  it("has the managed schema .factory/schemas/invariant-vectors.schema.json", () => {
    expect(schema, "restore the managed schema with factory init or product sync").toBeDefined();
  });

  it("every file follows the format and has a registry entry, and every entry has a file", () => {
    const failures = [...formatFailures(files, schema ?? {}), ...parityFailures(files, invariants)];
    expect(failures.map(describeFailure)).toEqual([]);
  });

  for (const [path, data] of Object.entries(files)) {
    const file = shortPath(path);
    const vector = data as Partial<VectorFile>;
    const check = vector.invariant === undefined ? undefined : invariants[vector.invariant];
    if (!check || !Array.isArray(vector.cases)) continue; // reported by the format and parity test
    describe(file, () => {
      for (const vectorCase of vector.cases ?? []) {
        it(vectorCase.name, () => {
          const failure = caseFailure(file, vectorCase, check);
          expect(failure && describeFailure(failure)).toBeNull();
        });
      }
    });
  }
});
