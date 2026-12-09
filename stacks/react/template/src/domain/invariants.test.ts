import { describe, expect, it } from "vitest";
import { parse } from "yaml";
import { describeFailure, plannedInvariants, vectorFailures, waiting } from "@/test/vectors";
import { invariants } from "./invariants";

// The product's invariant vectors (tests/vectors/*.json at the product root, ai-factory-core
// FR-29) against the registry, through the same vectorFailures that src/test/vectors.test.ts
// proves: the format of the managed schema, the parity of files and entries, and every case on
// its error code. Each failure names its file, case and expected versus actual. A vector whose
// operations are all planned in ../contracts/openapi.yaml (`x-planned`) waits for its entry
// (ai-factory-core #447, as a backend's runner since #395).

const files = import.meta.glob<unknown>("../../../tests/vectors/*.json", { eager: true, import: "default" });
const schemas = import.meta.glob<object>("../../../.factory/schemas/invariant-vectors.schema.json", { eager: true, import: "default" });
const schema = Object.values(schemas)[0];
const canons = import.meta.glob<string>("../../../contracts/openapi.yaml", { eager: true, query: "?raw", import: "default" });
const canon = Object.values(canons)[0];
const planned = plannedInvariants(canon === undefined ? undefined : parse(canon));
const waits = waiting(files, invariants, planned);

describe("invariant vectors (tests/vectors/)", () => {
  it("has the managed schema .factory/schemas/invariant-vectors.schema.json", () => {
    expect(schema, "restore the managed schema with factory init or product sync").toBeDefined();
  });

  it(`passes every vector file (${Object.keys(files).length}) against src/domain/invariants.ts`, () => {
    expect(vectorFailures(files, schema ?? {}, invariants, planned).map(describeFailure)).toEqual([]);
  });

  // shown in the report, so a planned vector is never forgotten
  if (waits.length > 0) {
    it.skip(`waits for its planned operations (x-planned), no entry in src/domain/invariants.ts yet: ${waits.join(", ")}`, () => {});
  }
});
