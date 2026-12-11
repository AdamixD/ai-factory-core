# Review record: 575-release-list

## Round 1 – 2026-12-11 – `73b00e2b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | dashboard/e2e/overview.spec.ts:31 | AC US1/3, AC US1/4, AC US2/2, AC US2/3, FR-24, ADR-0037 | Only "overview release paged" ends in `checkState`; the filtered or searched table, a "No type" row with "–", and the cut lines ("Newest 100 of N changes" under "No release yet.", "Newest 1,000 of N changes since") are on no screenshot, so neither axe nor the visual comparison checks them. | open |
| R1-2 | P2 | spec | dashboard/e2e/overview.spec.ts:31 | spec Clarifications "Tests and baselines", FR-24, ADR-0037, T019 | The new Overview states have no baselines yet; they must come from CI (`npm run e2e:accept -- <run id>`) before the merge, and T019 is unchecked. | open |
| R1-3 | P2 | spec | dashboard/src/app/Overview.test.tsx:90 | AC US1/4, FR-006 | The test filters by the URL value `type=["-"]`, which the table applies whether or not it is an offered option; no test checks the filter's options (the present types sorted, then "No type"). | open |
| R1-4 | P3 | spec | specs/575-release-list/data-model.md | II | The row id is `change.sha` "unique per commit" in data-model.md, but the code makes colliding short SHAs unique with the row's index; the rule is not in the plan. | open |
| R1-5 | P3 | spec | specs/575-release-list/plan.md:41 | III | The Constraints name "#564/T-88, T-89, T-91", which no roadmap row on this branch resolves. | open |

Verdict: blocked
