# Review record: 091-review-gate-and-comment

## Round 1 – 2026-12-02 – `af4f0cd`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/check_review_record.py:256 | core ADR-0041; AC US1/2 | `fix_problem` lists a fix commit's files with `diff-tree -m`; for a merge commit that includes the branch's own changes, so `fixed in <merge of develop>` passes although it fixes nothing (reproduced). | open |
| R1-2 | P1 | standards | scripts/tests/test_review_summary.py | AC US4/3 | No test covers `post()` (find the marked comment, PATCH it, or POST a new one); a second run that edits instead of adding is untested. | open |
| R1-3 | P2 | spec | scripts/ci/check_review_record.py:323 | core ADR-0041 | The last round's delta axes come from `git diff <previous SHA> <last SHA>`, which includes files a merge of the base brought in; a legitimate round fails with a missing `ui` axis (reproduced); the skill's delta paths and `fixed in` recipe have the same flaw. | open |
| R1-4 | P2 | spec | scripts/ci/check_review_record.py:366 | core ADR-0041; AC US2/2 | Lean path: `blocked` passes with any `overridden:` text in the description, not every P0/P1 listed as overridden. | open |
| R1-5 | P2 | spec | scripts/ci/review_summary.py:70 | core ADR-0041 | The comment shows only the last round's table; findings overridden or deferred in an earlier round, and their reasons, are missing. | open |
| R1-6 | P2 | spec | specs/091-review-gate-and-comment/tasks.md:13 | I; AC US3/1 | T009 is marked done although two evals were not run and `en-delta-round` was not re-run on the corrected fixture. | open |
| R1-7 | P2 | spec | scripts/tests/test_check_review_record.py:234 | SC-001 | No test for a `fixed in` commit that exists but is not on the branch, for a lean SHA that exists off the branch, or for a merge after the lean SHA (AC US2/1). | open |
| R1-8 | P2 | standards | .github/workflows/review.yml:37 | – | `if: always()` with `cancel-in-progress` lets a cancelled run post a stale comment; use `!cancelled()` (also the managed copy). | open |
| R1-9 | P2 | standards | scripts/ci/review_summary.py:113 | – | The comment to edit is chosen by its body prefix only; anyone can post a comment starting with the marker; filter by the bot author. | open |
| R1-10 | P2 | standards | .github/pull_request_template.md | – | The lean record template has no hint for the `Review:` line the gate now requires (also the product copy). | open |
| R1-11 | P2 | standards | AGENTS.md:70 | – | The review rule cites only FR-19 and ADR-0030 and the full-path record; ADR-0041, delta rounds and the lean `Review:` line are missing (also the product template). | open |
| R1-12 | P2 | standards | scripts/ci/review_summary.py:67 | – | `zip(findings, data)` misaligns when `parse_findings` skips a malformed row; per-axis counts shift onto wrong rows. | open |
| R1-13 | P3 | spec | scripts/ci/check_review_record.py:276 | core ADR-0041 | Only the presence of `Axes:` is checked; empty or unknown axis names pass in earlier rounds. | open |
| R1-14 | P3 | spec | specs/091-review-gate-and-comment/spec.md:140 | II | FR-005 names `managed/ci.yml` (the job is in `managed/review.yml`); US4 says the link is at the reviewed SHA, the script links at the head. | open |
| R1-15 | P3 | spec | scripts/ci/review_summary.py:73 | AC US4/2 | Finding text is copied verbatim, so a finding containing "approved" puts it in the comment; the acceptance scenario says never. | open |
| R1-16 | P3 | standards | .github/workflows/review.yml:43 | – | The summary checkout keeps `persist-credentials: true` while the job holds `pull-requests: write`. | open |
| R1-17 | P3 | standards | scripts/ci/review_summary.py:50 | – | Unused parameters: `head_sha` of `render_full`, `base` of `round_problems`. | open |
| R1-18 | P3 | standards | .github/workflows/ci.yml:87 | – | Two consecutive blank lines where the job was removed (also the managed copy). | open |

Verdict: blocked
