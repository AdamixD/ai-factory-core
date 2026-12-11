// @vitest-environment node
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BRANCH_TYPES, FAILED, OPEN_ISSUES_READ, OPEN_PULL_REQUESTS_SHOWN, PASSED, SEGMENT } from "./src/domain/dashboard";

// The live layer (US-41, ADR-0084) computes the CI state and the item of an open pull request
// the way the snapshot does in Python. The rules are written twice; this test reads the Python
// constants and fails when the two sides drift.

const read = (path: string) => readFileSync(new URL(path, import.meta.url), "utf8");

/** The strings of a Python tuple assigned to `name` on one line. */
function tuple(source: string, name: string): string[] {
  const line = new RegExp(`^${name} = \\(([^)]*)\\)`, "m").exec(source);
  if (!line?.[1]) throw new Error(`${name} not found`);
  return [...line[1].matchAll(/"([^"]*)"/g)].map((match) => match[1] ?? "");
}

describe("parity with the snapshot's rules", () => {
  it("fails and passes on the conclusions of scripts/factory_status.py", () => {
    const status = read("../scripts/factory_status.py");
    expect([...FAILED]).toEqual(tuple(status, "FAILED"));
    expect([...PASSED]).toEqual(tuple(status, "PASSED"));
  });

  it("reads work branches as scripts/ci/process_rules.py does", () => {
    const rules = read("../scripts/ci/process_rules.py");
    expect([...BRANCH_TYPES]).toEqual(tuple(rules, "BRANCH_TYPES"));
    const segment = /^SEGMENT = r"([^"]*)"/m.exec(rules)?.[1];
    expect(SEGMENT).toBe(segment);
    expect(rules).toMatch(/^BRANCH = re\.compile\(rf"\^\(\{'\|'\.join\(BRANCH_TYPES\)\}\)\/\(\[1-9\]\[0-9\]\*\)-\(\{SEGMENT\}\(\?:-\{SEGMENT\}\)\*\)\$"\)/m);
  });

  it("names the open lists' limits of scripts/factory_dashboard.py (spec 601)", () => {
    const dashboard = read("../scripts/factory_dashboard.py");
    expect(String(OPEN_PULL_REQUESTS_SHOWN)).toBe(/^PR_LIMIT = (\d+)$/m.exec(dashboard)?.[1]);
    expect(String(OPEN_ISSUES_READ)).toBe(/^ISSUE_LIMIT = (\d+)$/m.exec(dashboard)?.[1]);
  });
});
