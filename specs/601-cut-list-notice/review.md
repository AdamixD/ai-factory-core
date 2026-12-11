# Review record: 601-cut-list-notice

## Round 1 – 2026-12-11 – `051b684a`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | dashboard/e2e/overview.spec.ts:26 | FR-24, research R6 | The new state "overview github cut" has no baselines (`overview-github-cut-light.png`, `-dark.png`), so CI's comparison fails; research R6 still says no baseline changes, and plan and tasks do not name the test. | fixed in `313809a6` |
| R1-2 | P1 | spec | docs/tech.md:1601 | III, FR-60 | The rewritten line still cites FR-22, which the register marks `deprecated (→ FR-60)`. | fixed in `313809a6` |
| R1-3 | P2 | ui | dashboard/src/lib/view.tsx:178 | ui-patterns heuristic 4 | The cut-list notice has no title and renders its lines as separate paragraphs with the alert's paragraph gap, unlike the Delivery page's sources notice (title and a tight list). | fixed in `313809a6` |
| R1-4 | P2 | standards | dashboard/src/domain/dashboard.ts:204 | axis-standards 6 | `OPEN_PULL_REQUESTS_SHOWN` and `OPEN_ISSUES_READ` copy `PR_LIMIT` and `ISSUE_LIMIT` of scripts/factory_dashboard.py and `PAGE` of live.ts by hand; no parity test checks them, so the notice could state a wrong number. | fixed in `c0790c90` |
| R1-5 | P3 | ui | dashboard/src/lib/view.tsx:158 | ui-patterns heuristic 6 | The files line names pull requests as plain text, where the other pages link a pull request number to GitHub. | carried: R2-1 |
| R1-6 | P3 | ui | dashboard/src/app/App.test.tsx:224 | FR-007 (spec 601), T014 | The Polish lines for cut pull requests and cut issues are never rendered in a test or a screenshot. | fixed in `313809a6` |
| R1-7 | P3 | spec | dashboard/e2e/overview.spec.ts:26 | plan.md, tasks.md | The end-to-end test that serves SC-004 is in no task and not in the plan's source list. | fixed in `313809a6` |
| R1-8 | P3 | standards | scripts/factory_dashboard.py:533 | axis-standards 6 | `(found["repository"] or {})` is redundant after the `isinstance` guard. | fixed in `313809a6` |

Verdict: blocked

## Round 2 – 2026-12-11 – `c0790c90`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | ui | dashboard/src/lib/view.tsx:158 | ui-patterns heuristic 6 | The files line names pull requests as plain text, where the other pages link a pull request number to GitHub. | deferred: #609 |
| R2-2 | P3 | standards | dashboard/src/api/live.ts:89 | axis-standards 6 | `PAGE = OPEN_PULL_REQUESTS_SHOWN` also sets the page size of check runs and statuses; a limit above GitHub's 100 per page would quietly stop the probe and the paging, so the page size and the limit should be separate constants. | deferred: #609 |

Verdict: pass with remarks
