import type { Change } from "../domain/dashboard";

// Changes since the release for the tests of Overview's Release section (spec 575), shared by the
// unit tests (src/app/Overview.test.tsx) and the end-to-end tests (e2e/overview.spec.ts), whose
// counts depend on this one rotation. Relative imports only: the end-to-end tests have no `@/`.

const TYPES = ["feat", "fix", "docs"] as const;

/** The type of change `n` (n ≥ 2): feat when n % 3 is 0, fix when 1, docs when 2. */
export const changeType = (n: number): string => TYPES[n % 3] ?? "feat";

/** The subject of change `n` (n ≥ 2), built rather than written out: `#` and three digits read as a colour literal. */
export const changeSubject = (n: number) => `${changeType(n)}: #${100 + n} change ${n} (#${1000 + n})`;

/**
 * `n` changes, newest first: change k has issue 100 + k and pull request 1000 + k; change 1 is a
 * direct commit without a type or a pull request ("direct commit 1").
 */
export function releaseChanges(n: number): Change[] {
  return Array.from({ length: n }, (_, index) => {
    const number = n - index;
    const date = `2026-11-${String(1 + (number % 28)).padStart(2, "0")}T10:00:00Z`;
    if (number === 1) return { date, issue: null, pull_request: null, sha: "0000001", subject: "direct commit 1", type: null };
    return { date, issue: 100 + number, pull_request: 1000 + number, sha: String(number).padStart(7, "0"), subject: changeSubject(number), type: changeType(number) };
  });
}
