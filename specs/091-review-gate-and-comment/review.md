# Review record: 091-review-gate-and-comment

## Round 1 – 2026-12-02 – `af4f0cd`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/check_review_record.py:256 | core ADR-0041; AC US1/2 | `fix_problem` lists a fix commit's files with `diff-tree -m`; for a merge commit that includes the branch's own changes, so `fixed in <merge of develop>` passes although it fixes nothing (reproduced). | fixed in `1781e70` |
| R1-2 | P1 | standards | scripts/tests/test_review_summary.py | AC US4/3 | No test covers `post()` (find the marked comment, PATCH it, or POST a new one); a second run that edits instead of adding is untested. | fixed in `1781e70` |
| R1-3 | P2 | spec | scripts/ci/check_review_record.py:323 | core ADR-0041 | The last round's delta axes come from `git diff <previous SHA> <last SHA>`, which includes files a merge of the base brought in; a legitimate round fails with a missing `ui` axis (reproduced); the skill's delta paths and `fixed in` recipe have the same flaw. | fixed in `1781e70` |
| R1-4 | P2 | spec | scripts/ci/check_review_record.py:366 | core ADR-0041; AC US2/2 | Lean path: `blocked` passes with any `overridden:` text in the description, not every P0/P1 listed as overridden. | fixed in `1781e70` |
| R1-5 | P2 | spec | scripts/ci/review_summary.py:70 | core ADR-0041 | The comment shows only the last round's table; findings overridden or deferred in an earlier round, and their reasons, are missing. | fixed in `1781e70` |
| R1-6 | P2 | spec | specs/091-review-gate-and-comment/tasks.md:13 | I; AC US3/1 | T009 is marked done although two evals were not run and `en-delta-round` was not re-run on the corrected fixture. | fixed in `7863cbf` |
| R1-7 | P2 | spec | scripts/tests/test_check_review_record.py:234 | SC-001 | No test for a `fixed in` commit that exists but is not on the branch, for a lean SHA that exists off the branch, or for a merge after the lean SHA (AC US2/1). | carried: R2-1 |
| R1-8 | P2 | standards | .github/workflows/review.yml:37 | – | `if: always()` with `cancel-in-progress` lets a cancelled run post a stale comment; use `!cancelled()` (also the managed copy). | fixed in `7863cbf` |
| R1-9 | P2 | standards | scripts/ci/review_summary.py:113 | – | The comment to edit is chosen by its body prefix only; anyone can post a comment starting with the marker; filter by the bot author. | fixed in `1781e70` |
| R1-10 | P2 | standards | .github/pull_request_template.md | – | The lean record template has no hint for the `Review:` line the gate now requires (also the product copy). | fixed in `7863cbf` |
| R1-11 | P2 | standards | AGENTS.md:70 | – | The review rule cites only FR-19 and ADR-0030 and the full-path record; ADR-0041, delta rounds and the lean `Review:` line are missing (also the product template). | fixed in `7863cbf` |
| R1-12 | P2 | standards | scripts/ci/review_summary.py:67 | – | `zip(findings, data)` misaligns when `parse_findings` skips a malformed row; per-axis counts shift onto wrong rows. | fixed in `1781e70` |
| R1-13 | P3 | spec | scripts/ci/check_review_record.py:276 | core ADR-0041 | Only the presence of `Axes:` is checked; empty or unknown axis names pass in earlier rounds. | fixed in `1781e70` |
| R1-14 | P3 | spec | specs/091-review-gate-and-comment/spec.md:140 | II | FR-005 names `managed/ci.yml` (the job is in `managed/review.yml`); US4 says the link is at the reviewed SHA, the script links at the head. | fixed in `7863cbf` |
| R1-15 | P3 | spec | scripts/ci/review_summary.py:73 | AC US4/2 | Finding text is copied verbatim, so a finding containing "approved" puts it in the comment; the acceptance scenario says never. | fixed in `7863cbf` |
| R1-16 | P3 | standards | .github/workflows/review.yml:43 | – | The summary checkout keeps `persist-credentials: true` while the job holds `pull-requests: write`. | fixed in `7863cbf` |
| R1-17 | P3 | standards | scripts/ci/review_summary.py:50 | – | Unused parameters: `head_sha` of `render_full`, `base` of `round_problems`. | fixed in `1781e70` |
| R1-18 | P3 | standards | .github/workflows/ci.yml:87 | – | Two consecutive blank lines where the job was removed (also the managed copy). | fixed in `7863cbf` |

Verdict: blocked

## Round 2 – 2026-12-02 – `7863cbf`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | scripts/tests/test_check_review_record.py:234 | SC-001 | (R1-7) No test reaches the `fixed in` branch "commit is not on the branch": the off-branch commit in the new test is merged before the check. | fixed in `1dbead7` |
| R2-2 | P2 | standards | scripts/tests/test_review_summary.py:103 | – | The malformed-row test does not guard the R1-12 fix: both rows have axis `spec`, so the old pairing gives the same counts. | fixed in `1dbead7` |
| R2-3 | P2 | standards | scripts/ci/check_review_record.py:384 | – | Lean path: table problems of `parse_findings` are dropped; a P0/P1 row with a wrong cell count or a bad status is skipped and a blocked lean review can pass. | fixed in `1dbead7` |
| R2-4 | P3 | spec | AGENTS.md:73 | FR-006; III | AGENTS.md cites FR-25 (proposed) while docs/tech.md cites FR-19 (accepted) for the same rule; FR-19 stays in force until CR-001 is accepted. | fixed in `1dbead7` |
| R2-5 | P3 | standards | scripts/ci/review_summary.py:96 | – | Overridden or deferred rows of an earlier round with a different header are dropped silently. | fixed in `1dbead7` |
| R2-6 | P3 | standards | scripts/tests/test_check_review_record.py:259 | – | The test of unknown or empty axes exercises only unknown names. | fixed in `1dbead7` |
| R2-7 | P3 | standards | scripts/tests/test_review_summary.py:33 | – | The `gh` stub filters on a literal bot login, so a wrong `BOT` value in the script would pass. | fixed in `1dbead7` |
| R2-8 | P3 | standards | scripts/ci/check_review_record.py:389 | – | `OVERRIDDEN.match(f.status)` is evaluated twice in one expression. | fixed in `1dbead7` |
| R2-9 | P3 | standards | scripts/ci/review_summary.py:45 | – | `BOT` sits between functions instead of with the other constants. | fixed in `1dbead7` |

Verdict: pass with remarks

## Round 3 – 2026-12-02 – `1dbead7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-02 – `8e785d8`

Escalated: Zgoda na rundę 4

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-02 – `90a5f79`

Escalated: Zgoda na rundę 5

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 6 – 2026-12-02 – `dcc787e`

Escalated: Zgoda na rundę 6

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R6-1 | P1 | spec | docs/tech.md:321 | II | The merge train row does not describe which check runs now count. | fixed in `5fb26cd` |
| R6-2 | P2 | standards | scripts/merge-pr.sh:60 | – | Deduplicating by name alone hides an older failure of another check with the same name (products control their job names). | fixed in `5fb26cd` |

Verdict: blocked

## Round 7 – 2026-12-02 – `5fb26cd`

Escalated: Zgoda na rundę 7

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R7-1 | P3 | standards | scripts/merge-pr.sh:61 | – | A cancelled run of one check is still dropped when a different check with the same name has a newer run; matching on the check suite or app as well would close it. | carried: R8-1 |

Verdict: pass with remarks

## Round 8 – 2026-12-02 – `996f84e`

Escalated: Zgoda na rundę 8

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R8-1 | P3 | standards | scripts/merge-pr.sh:62 | – | A cancelled run of one check is still dropped when a different check with the same name has a newer run; matching on the check suite or app as well would close it. | open |

Verdict: pass with remarks
