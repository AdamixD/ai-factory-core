import { describe, expect, it } from "vitest";
import { z } from "zod";
import { type Check, zodCheck } from "@/domain/invariants";
import { describeFailure, type Files, plannedInvariants, vectorFailures, waiting } from "./vectors";

// The runner proves itself on fixtures (ai-factory-core spec 140 FR-006): it fails on a wrong
// validity, a wrong error code, a malformed file and a parity break, and passes on a correct
// file and on no files at all.

const schemas = import.meta.glob<object>("../../../.factory/schemas/invariant-vectors.schema.json", { eager: true, import: "default" });
const schema = Object.values(schemas)[0] ?? {};

/** A fixed-precision decimal as a string (ai-factory-core ADR-0051): 0 < share ≤ 100, three decimals. */
const ShareSchema = z
  .string()
  .regex(/^(100(\.0{1,3})?|[0-9]{1,2}(\.[0-9]{1,3})?)$/)
  .refine((value) => Number(value) > 0, { message: "Enter a share greater than 0", params: { code: "share-not-positive" } });
const registry: Record<string, Check> = { share: zodCheck(ShareSchema, { invalid_format: "share-format" }) };

const valid = { name: "three decimals", input: "12.345", valid: true };
const tooPrecise = { name: "four decimals", input: "12.3456", valid: false, errorCode: "share-format" };
const zero = { name: "zero", input: "0", valid: false, errorCode: "share-not-positive" };
const share = (cases: object[]) => ({ invariant: "share", rules: ["BR-01"], cases });
const at = (data: unknown): Files => ({ "../../../tests/vectors/share.json": data });
const failures = (files: Files, checks: Record<string, Check> = registry, planned: ReadonlySet<string> = new Set()) =>
  vectorFailures(files, schema, checks, planned).map(describeFailure);

describe("the vector runner", () => {
  it("passes a correct file", () => {
    expect(failures(at(share([valid, tooPrecise, zero])))).toEqual([]);
  });

  it("passes with no vector files and an empty registry", () => {
    expect(failures({}, {})).toEqual([]);
  });

  it("fails on a wrong validity", () => {
    expect(failures(at(share([{ ...valid, input: "100.5" }, zero])))).toEqual([
      'tests/vectors/share.json – case "three decimals": expected valid, got invalid with "share-format"',
    ]);
  });

  it("fails on a wrong error code", () => {
    expect(failures(at(share([valid, { ...zero, errorCode: "share-too-small" }])))).toEqual([
      'tests/vectors/share.json – case "zero": expected invalid with "share-too-small", got invalid with "share-not-positive"',
    ]);
  });

  it("fails on a malformed file and does not run its cases", () => {
    const result = failures(at({ invariant: "share", cases: [valid, { name: "zero", input: "0", valid: false }] }));
    expect(result).toContain("tests/vectors/share.json: / must have required property 'rules' (invariant-vectors.schema.json)");
    expect(result.some((line) => line.includes("expected"))).toBe(false);
  });

  it("fails on an error code on a valid case and on a message instead of a code", () => {
    const result = failures(at(share([{ ...valid, errorCode: "share-format" }, { ...zero, errorCode: "Enter a share greater than 0" }])));
    expect(result.some((line) => line.startsWith("tests/vectors/share.json: /cases/0 "))).toBe(true);
    expect(result.some((line) => line.startsWith("tests/vectors/share.json: /cases/1/errorCode "))).toBe(true);
    expect(result.some((line) => line.includes("expected"))).toBe(false);
  });

  it("fails on a file name that differs from the invariant and on a duplicate case name", () => {
    expect(failures({ "../../../tests/vectors/share-range.json": share([valid, zero, zero]) }, { "share-range": registry.share! })).toEqual([
      'tests/vectors/share-range.json: invariant "share" differs from the file name "share-range"',
      'tests/vectors/share-range.json – case "zero": the case name appears twice',
    ]);
  });

  it("fails on a vector file without a registry entry and on an entry without a file", () => {
    expect(failures(at(share([valid, zero])), { limit: registry.share! })).toEqual([
      'tests/vectors/share.json: no entry "share" in src/domain/invariants.ts',
      'tests/vectors/limit.json: src/domain/invariants.ts has the entry "limit" but the vector file does not exist',
    ]);
  });

  it("fails when a check throws, for example on a Zod issue without an error code", () => {
    const unmapped = { share: zodCheck(ShareSchema) };
    expect(failures(at(share([valid, tooPrecise])), unmapped)).toEqual([
      expect.stringMatching(/^tests\/vectors\/share\.json – case "four decimals": expected invalid with "share-format", got an error \(No error code for the Zod issue "invalid_format"/),
    ]);
  });
});

// A vector waits for its planned operations (ai-factory-core #447): the same cases a backend's
// runner proves since ai-factory-core #395.
const canon = (operations: [string, string, object][], schemas: Record<string, object> = {}) => {
  const paths: Record<string, Record<string, object>> = {};
  for (const [method, path, operation] of operations) paths[path] = { ...paths[path], [method]: operation };
  return { openapi: "3.1.1", info: { title: "t", version: "0.1.0" }, paths, components: { schemas } };
};
const body = (name: string, marker: object = {}) => ({
  requestBody: { content: { "application/json": { schema: { $ref: `#/components/schemas/${name}` } } } },
  ...marker,
});
const shares = (...names: string[]) => ({ type: "object", properties: { sharePct: { type: "string", "x-invariants": names } } });
const planned = { "x-planned": "T-01" };

describe("a vector waits for its planned operations", () => {
  it("is planned when only planned operations reach its invariant", () => {
    expect(plannedInvariants(canon([["post", "/v1/items", body("Item", planned)]], { Item: shares("share") }))).toEqual(new Set(["share"]));
  });

  it("is not planned when a built operation reaches it, through a $ref too", () => {
    const document = canon(
      [
        ["post", "/v1/items", body("Item", planned)],
        ["put", "/v1/items/{itemId}", body("Wrapper")],
      ],
      { Item: shares("share"), Wrapper: { type: "object", properties: { item: { $ref: "#/components/schemas/Item" } } } },
    );
    expect(plannedInvariants(document)).toEqual(new Set());
  });

  it("is not planned inline in a built operation, on no operation, on a state rule of a built operation, or without a canon", () => {
    const inline = { requestBody: { content: { "application/json": { schema: shares("share") } } } };
    expect(plannedInvariants(canon([["post", "/v1/items", inline]]))).toEqual(new Set());
    expect(plannedInvariants(canon([["get", "/v1/items", planned]], { Unused: shares("share") }))).toEqual(new Set());
    expect(plannedInvariants(canon([["post", "/v1/items/{itemId}/submit", { "x-invariants": ["total"] }]]))).toEqual(new Set());
    expect(plannedInvariants(undefined)).toEqual(new Set());
  });

  it("reads a built path's path-level parameters and a $ref with escaped segments", () => {
    const parameter = { name: "share", in: "query", schema: { $ref: "#/components/schemas/a~1b~0c" } };
    const document = canon(
      [
        ["post", "/v1/items", body("Item", planned)],
        ["get", "/v1/items", { responses: {} }],
      ],
      { Item: shares("share"), "a/b~c": shares("share") },
    );
    expect(plannedInvariants(document)).toEqual(new Set(["share"]));
    (document.paths["/v1/items"] as Record<string, unknown>).parameters = [parameter];
    expect(plannedInvariants(document)).toEqual(new Set());
  });

  it("reads a state rule on a planned operation and a $ref to itself once", () => {
    const document = canon([["post", "/v1/items/{itemId}/submit", { "x-invariants": ["total"], ...body("Node", planned) }]], {
      Node: { type: "object", properties: { next: { $ref: "#/components/schemas/Node" } } },
    });
    expect(plannedInvariants(document)).toEqual(new Set(["total"]));
  });

  it("needs no entry, but its format still counts", () => {
    expect(failures(at(share([valid, tooPrecise])), {}, new Set(["share"]))).toEqual([]);
    expect(failures(at(share([{ name: "bad", input: "1" }])), {}, new Set(["share"]))).not.toEqual([]);
    expect(failures({}, registry, new Set(["share"]))).toEqual([
      'tests/vectors/share.json: src/domain/invariants.ts has the entry "share" but the vector file does not exist',
    ]);
  });

  it("names the files that wait: the planned ones without an entry", () => {
    const files: Files = { "../../../tests/vectors/share.json": {}, "../../../tests/vectors/limit.json": {}, "../../../tests/vectors/note.json": {} };
    expect(waiting(files, { limit: registry.share! }, new Set(["share", "note", "limit"]))).toEqual(["tests/vectors/note.json", "tests/vectors/share.json"]);
    expect(waiting(files, {}, new Set())).toEqual([]);
  });
});
