import type { Dashboard, ReviewRound } from "../domain/dashboard";

// The review record of PR #553 (spec 565), shared by the card's unit tests and its end-to-end state:
// review rounds 1–3, a technical round for CI with core's own reason, then review round 4, escalated.
// The escalation is a long quoted sentence in the maintainer's language, so the screenshot shows the
// Kind and Escalation cells wrapping (AC US2/2). Relative imports: e2e/ reads this file too.

const plain = { axes: ["spec", "standards"], date: "2026-01-02", reason: null, escalated: null, scope: null };
const none = { P0: 0, P1: 0, P2: 0, P3: 0 };

export const REASON_553 =
  "CI `Roadmap` fails because, with US-17 `done`, every item citing FR-34 has ended (ADR-0076), so FR-34 was set `implemented`";
export const ESCALATION_553 = "1. Zgoda – FR-34 zostaje accepted, a węzły modelu danych i kontraktu planuje US-52";

export function rounds553(): ReviewRound[] {
  return [
    { ...plain, number: 1, review: 1, kind: null, sha: "2e0c41b7", verdict: "blocked", findings: { P0: 1, P1: 3, P2: 1, P3: 6 } },
    { ...plain, number: 2, review: 2, kind: null, sha: "7b87314d", verdict: "blocked", findings: { ...none, P1: 1, P3: 1 } },
    { ...plain, number: 3, review: 3, kind: null, sha: "828585d9", verdict: "pass", findings: none },
    { ...plain, number: 4, review: null, kind: "ci", reason: REASON_553, scope: "narrow", sha: "4b866394", verdict: "blocked", findings: { ...none, P1: 1 } },
    { ...plain, number: 5, review: 4, kind: null, scope: "narrow", escalated: ESCALATION_553, sha: "c7dc23bd", verdict: "pass", findings: none },
  ];
}

/** Serve #553's record as pull request #10's (a change for `fixture()` or `openDashboard`). */
export function technicalRounds(dashboard: Dashboard): void {
  const fact = dashboard.delivery.pull_requests.find((candidate) => candidate.number === 10);
  if (fact) fact.review.rounds = rounds553();
}
