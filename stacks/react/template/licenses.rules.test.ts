// Proof of the licence gate (ai-factory-core ADR-0024, ADR-0032): permissive runtime licences
// pass, OFL-1.1 passes only for font packages, development-only licences stay out of runtime.
// @vitest-environment node
import { describe, expect, it } from "vitest";
import { licenceProblems } from "./scripts/check-licenses.mjs";

function lock(packages: Record<string, { version: string; license?: string; dev?: boolean }>) {
  return { packages: { "": {}, ...Object.fromEntries(Object.entries(packages).map(([n, m]) => [`node_modules/${n}`, m])) } };
}

describe("licence gate", () => {
  it("accepts permissive runtime licences and OFL-1.1 for font packages", () => {
    expect(
      licenceProblems(
        lock({
          react: { version: "19.3.1", license: "MIT" },
          "@fontsource-variable/geist": { version: "5.3.0", license: "OFL-1.1" },
          "@fontsource/inter": { version: "5.3.0", license: "OFL-1.1" },
          "@axe-core/playwright": { version: "4.14.1", license: "MPL-2.0", dev: true },
        }),
      ),
    ).toEqual([]);
  });

  it("rejects OFL-1.1 outside font packages", () => {
    expect(licenceProblems(lock({ "fancy-fonts-kit": { version: "1.0.0", license: "OFL-1.1" } }))).toEqual([
      "fancy-fonts-kit@1.0.0: OFL-1.1 (runtime dependency)",
    ]);
    expect(licenceProblems(lock({ "@fontsource-like/x": { version: "1.0.0", license: "OFL-1.1" } }))).toHaveLength(1);
  });

  it("rejects development-only and missing licences at runtime", () => {
    expect(
      licenceProblems(lock({ a: { version: "1.0.0", license: "MPL-2.0" }, b: { version: "1.0.0" } })),
    ).toEqual(["a@1.0.0: MPL-2.0 (runtime dependency)", "b@1.0.0: no licence (runtime dependency)"]);
  });
});
