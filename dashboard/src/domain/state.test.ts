import { describe, expect, it } from "vitest";
import shared from "@/test/item-state.cases.json";
import { boardState, closingIssues, epicRollup, facts, ofIssue, ofRow, type IssueFacts, type Phase, type PullFacts } from "./state";

// The shared cases of the tracker's rule (spec 622, ADR-0117): scripts/tests/test_item_state.py runs the bot and the
// collector over the same file, so the three implementations agree (FR-010).

interface Case {
  name: string;
  rows: { id: string; state: string; issue: number | null; section: string }[];
  issues: { number: number; state: string; state_reason: string | null; assignees: { login: string }[]; labels: { name: string }[]; type?: { name: string } }[];
  pulls: { number: number; state: string; head: { ref: string }; body: string }[];
  branches: string[];
  expected: Record<string, { jira: string; board: string }>;
}

function boards(c: Case): Record<string, string> {
  const issues: IssueFacts[] = c.issues.map((i) => ({
    number: i.number,
    state: i.state === "closed" ? "closed" : "open",
    state_reason: i.state_reason,
    assignees: i.assignees.map((a) => a.login),
    labels: i.labels.map((l) => l.name),
  }));
  const pulls: PullFacts[] = c.pulls.map((p) => ({ number: p.number, state: p.state === "open" ? "open" : "closed", head: p.head.ref, body: p.body }));
  const f = facts(issues, pulls, c.branches);
  const phases = new Map<string, Phase>();
  const epicOf = new Map<string, string>();
  let epic: string | null = null;
  let section: string | null = null;
  for (const row of c.rows) {
    if (row.section !== section) [epic, section] = [null, row.section];
    if (row.id.startsWith("E")) epic = row.id;
    else if (epic) epicOf.set(row.id, epic);
    phases.set(row.id, ofRow(f, row.id, row.state, row.issue));
  }
  const out: Record<string, string> = {};
  for (const row of c.rows) {
    let phase = phases.get(row.id)!;
    if (row.id.startsWith("E")) phase = epicRollup(phase, [...epicOf].filter(([, e]) => e === row.id).map(([id]) => phases.get(id)!), row.state);
    out[row.id] = boardState(phase, row.state);
  }
  for (const issue of c.issues) {
    if (issue.type?.name === "Bug" && !issue.labels.some((l) => l.name === "intake")) out[`#${issue.number}`] = boardState(ofIssue(f, issue.number), "ready");
  }
  return out;
}

describe("the tracker's state rule in the browser (spec 622)", () => {
  for (const c of shared.cases as unknown as Case[]) {
    it(`gives the shared board words: ${c.name}`, () => {
      const found = boards(c);
      expect(Object.fromEntries(Object.keys(c.expected).map((ref) => [ref, found[ref]]))).toEqual(
        Object.fromEntries(Object.entries(c.expected).map(([ref, want]) => [ref, want.board])),
      );
    });
  }

  it("reads the closing keywords of a body", () => {
    expect(closingIssues("Fixes #12, closes: #3 and resolved #12\nrefs #9")).toEqual([3, 12]);
    expect(closingIssues(null)).toEqual([]);
  });
});
