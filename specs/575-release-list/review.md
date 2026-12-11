# Review record: 575-release-list

## Round 1 – 2026-12-11 – `73b00e2b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | ui | dashboard/e2e/overview.spec.ts:31 | AC US1/3, AC US1/4, AC US2/2, AC US2/3, FR-24, ADR-0037 | Only "overview release paged" ends in `checkState`; the filtered or searched table, a "No type" row with "–", and the cut lines ("Newest 100 of N changes" under "No release yet.", "Newest 1,000 of N changes since") are on no screenshot, so neither axe nor the visual comparison checks them. | fixed in `c86541be` |
| R1-2 | P2 | spec | dashboard/e2e/overview.spec.ts:31 | spec Clarifications "Tests and baselines", FR-24, ADR-0037, T019 | The new Overview states have no baselines yet; they must come from CI (`npm run e2e:accept -- <run id>`) before the merge, and T019 is unchecked. | carried: R2-1 |
| R1-3 | P2 | spec | dashboard/src/app/Overview.test.tsx:90 | AC US1/4, FR-006 | The test filters by the URL value `type=["-"]`, which the table applies whether or not it is an offered option; no test checks the filter's options (the present types sorted, then "No type"). | fixed in `c86541be` |
| R1-4 | P3 | spec | specs/575-release-list/data-model.md | II | The row id is `change.sha` "unique per commit" in data-model.md, but the code makes colliding short SHAs unique with the row's index; the rule is not in the plan. | fixed in `4297395d` |
| R1-5 | P3 | spec | specs/575-release-list/plan.md:41 | III | The Constraints name "#564/T-88, T-89, T-91", which no roadmap row on this branch resolves. | fixed in `4297395d` |

Verdict: blocked

## Round 2 – 2026-12-11 – `4297395d`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | dashboard/e2e/__screenshots__/overview.spec.ts/ | spec Clarifications "Tests and baselines", FR-24, ADR-0037, T019 | The three new Overview states ("overview release paged", "overview release cut, filtered and searched", "overview release without a tag") have no baselines yet; they come from CI (`npm run e2e:accept -- <run id>`) after the first push, and T019 is unchecked. | carried: R3-1 |
| R2-2 | P3 | spec | dashboard/e2e/overview.spec.ts:62 | tasks.md T007, research.md R6 | The plan, the tasks and research R6 name only "overview release paged"; the two new end-to-end states, whose baselines also come from CI, are not listed. | fixed in `ac3f013d` |
| R2-3 | P3 | standards | dashboard/e2e/overview.spec.ts:34 | – | The e2e builder `changes()` repeats the unit test's builder in `dashboard/src/app/Overview.test.tsx:22` (type rotation, subjects, numbering, the direct commit); the two can drift while the tests' counts depend on both. | fixed in `ebb5eaca` |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `ac3f013d`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | spec | dashboard/e2e/__screenshots__/overview.spec.ts/ | spec Clarifications "Tests and baselines", FR-24, ADR-0037, T019 | The three new Overview release states have no baselines yet; they come from CI (`npm run e2e:accept -- <run id>`) after the first push, and T019 is unchecked. | open |
| R3-2 | P3 | ui | dashboard/src/test/changes.ts:22 | – | The shared builder cycles the date with `number % 28`, so the paged state shows Nov 1 followed by Nov 28 in a table ordered newest first; the frozen baselines will look unsorted by date. | open |

Verdict: pass with remarks
