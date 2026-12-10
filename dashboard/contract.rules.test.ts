// @vitest-environment node
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { contractProblems } from "./scripts/check-contract.mjs";

// The fixture the views are tested on follows the contract, and the check finds a broken one.

const fixture = JSON.parse(readFileSync(new URL("./src/test/dashboard.fixture.json", import.meta.url), "utf8"));

it("the fixture follows dashboard.schema.json", () => {
  expect(contractProblems(fixture)).toEqual([]);
});

it("a renamed or missing field fails the contract", () => {
  const broken = structuredClone(fixture);
  broken.stage.currentStage = broken.stage.current;
  delete broken.stage.current;
  expect(contractProblems(broken).join("\n")).toMatch(/current/);
  expect(contractProblems({ ...fixture, schema: 1 })).not.toEqual([]);
  const withoutDelivery = structuredClone(fixture);
  delete withoutDelivery.delivery;
  expect(contractProblems(withoutDelivery).join("\n")).toMatch(/delivery/);
});
