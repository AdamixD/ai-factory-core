import { describe, expect, it } from "vitest";
import { fixture } from "@/test/fixture";
import { LABELLED, relationLink, statusOptions } from "./relations";

describe("relationLink", () => {
  const doc = fixture();

  it("leads requirements, change requests and roadmap items to their graph node", () => {
    for (const kind of ["replaced-by", "replaces", "change", "requirement", "item"] as const) {
      expect(relationLink({ kind, target: "FR-90" }, doc)).toEqual({ to: "graph", node: "FR-90" });
    }
  });

  it("leads an ADR to its file on GitHub, and an unknown ADR nowhere", () => {
    for (const kind of ["adr", "supersedes", "superseded-by", "refines", "refined-by"] as const) {
      expect(relationLink({ kind, target: "ADR-0001" }, doc)).toEqual({
        to: "github",
        href: `${doc.repository.url}/blob/${doc.generated.head}/docs/adr/ADR-0001-formulas-as-data.md`,
      });
    }
    expect(relationLink({ kind: "adr", target: "ADR-0999" }, doc)).toEqual({ to: "github", href: null });
  });

  it("leads an issue to GitHub, plain text without the repository's URL", () => {
    expect(relationLink({ kind: "issue", target: "#5" }, doc)).toEqual({ to: "github", href: `${doc.repository.url}/issues/5` });
    const offline = { ...doc, repository: { ...doc.repository, url: null } };
    expect(relationLink({ kind: "issue", target: "#5" }, offline)).toEqual({ to: "github", href: null });
  });

  it("gives withdrawn no link", () => {
    expect(relationLink({ kind: "withdrawn", target: null }, doc)).toEqual({ to: "none" });
    expect(LABELLED.has("withdrawn")).toBe(true);
    expect(LABELLED.has("adr")).toBe(false);
  });
});

describe("statusOptions", () => {
  it("lists the statuses present once, in lifecycle order", () => {
    expect(statusOptions(["deprecated", "accepted", "proposed", "accepted", "implemented"])).toEqual([
      "proposed",
      "accepted",
      "implemented",
      "deprecated",
    ]);
    expect(statusOptions(["rejected", "superseded", "verified", "accepted"])).toEqual(["accepted", "verified", "superseded", "rejected"]);
  });

  it("puts a word outside the lifecycle after them, alphabetically, and drops empty ones", () => {
    expect(statusOptions(["zeta (x)", "accepted", "", "done (soon)"])).toEqual(["accepted", "done (soon)", "zeta (x)"]);
  });
});
