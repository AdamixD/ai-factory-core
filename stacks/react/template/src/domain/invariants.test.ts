import { describe, expect, it } from "vitest";
import { describeFailure, vectorFailures } from "@/test/vectors";
import { invariants } from "./invariants";

// The product's invariant vectors (tests/vectors/*.json at the product root, ai-factory-core
// FR-29) against the registry, through the same vectorFailures that src/test/vectors.test.ts
// proves: the format of the managed schema, the parity of files and entries, and every case on
// its error code. Each failure names its file, case and expected versus actual.

const files = import.meta.glob<unknown>("../../../tests/vectors/*.json", { eager: true, import: "default" });
const schemas = import.meta.glob<object>("../../../.factory/schemas/invariant-vectors.schema.json", { eager: true, import: "default" });
const schema = Object.values(schemas)[0];

describe("invariant vectors (tests/vectors/)", () => {
  it("has the managed schema .factory/schemas/invariant-vectors.schema.json", () => {
    expect(schema, "restore the managed schema with factory init or product sync").toBeDefined();
  });

  it(`passes every vector file (${Object.keys(files).length}) against src/domain/invariants.ts`, () => {
    expect(vectorFailures(files, schema ?? {}, invariants).map(describeFailure)).toEqual([]);
  });
});
