import type { Tracker } from "../domain/dashboard";

// The Jira tracker of the unit and end-to-end tests (spec 621); the fixture itself has `tracker: null`.

/** A Jira tracker for the fixture (spec 621): keys of US-04, its epic E3, the Bug #24 and its epic #40 (T-05 has none), or unavailable with `reason`. */
export function jiraTracker(reason?: string): Tracker {
  return {
    kind: "jira",
    site: "https://example.atlassian.net",
    project: "FIN",
    available: reason === undefined,
    reason: reason ?? null,
    run: { number: 77, url: "https://github.com/acme/demo-core/actions/runs/77", updated: "2026-12-11T15:02:11Z" },
    tickets:
      reason === undefined
        ? {
            E3: { key: "FIN-1", state: "In Progress" },
            "US-04": { key: "FIN-2", state: "In Progress" },
            "#24": { key: "FIN-7", state: "Done" },
            "#40": { key: "FIN-8", state: "In Progress" },
          }
        : {},
  };
}
