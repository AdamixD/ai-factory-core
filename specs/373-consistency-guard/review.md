# Review record: 373-consistency-guard

## Round 1 – 2026-12-09 – `e42179b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/check_consistency.py:223 | FR-005, Q7 | Spec FR-005 and Q7 park a `proposed` decision cited by a row that is "not `done`"; the code (and plan, ADR-0076, FR-47, docs) count only rows that are neither `done` nor `dropped`, so a decision cited only by a dropped row is `unparked` and refuses a release. Align the spec and the code. | open |
| R1-2 | P1 | standards | scripts/release.py:262 | FR-47, ADR-0076 | `prepare` switches to the new branch before the gate; a missing `gh` raises `FileNotFoundError` in the gate's `issue view`, which `main` does not catch: a traceback, and the user is left on the new branch. FR-47 says it refuses and leaves no branch while GitHub cannot be read. | open |
| R1-3 | P1 | standards | scripts/tests/test_release.py:506 | FR-47, ADR-0076 | `test_failed_close_is_a_warning` makes only the fake `issue view` fail; the fake `issue close` succeeds, so the warning path of a failed close never runs and nothing asserts it. | open |
| R1-4 | P2 | standards | scripts/release.py:549 | ADR-0076, ADR-0065 | `close_issues` copies the release-window logic of `check_consistency.release_window` (the subject pattern, the issue, the minor-or-major test), and `closes_epic` copies the version comparison: the issues publish closes and the rows the check tolerates can drift apart. Keep it in one place. | open |
| R1-5 | P2 | spec | scripts/clean_merged.py:170 | FR-011 | The spec, the plan and FR-47 delete a local branch whose pull request ended "at the branch's tip"; the code also deletes one behind the pull request's head (as ADR-0076 and the docs say). Align them. | open |
| R1-6 | P2 | spec | .github/workflows/ci.yml:86 | FR-001, FR-012, Q1 | Rule 12 reads the description in job `Roadmap` of `ci.yml`, which does not run on `edited`: a description that gains `Closes #N` after the last push is never checked and the train merges on the old green result. `review.yml` runs on `edited`. | open |
| R1-7 | P2 | spec | specs/373-consistency-guard/tasks.md:68 | SC-001 | T025 and T026 are open, and plan.md records no result of the consistency check against core's GitHub (SC-001). | open |
| R1-8 | P3 | standards | scripts/ci/check_consistency.py:103 | – | `git()` returns `""` on failure: a failed `git tag --list` makes every version untagged and silently opens a release window. Raise `Unavailable` as `gh()` does. | open |
| R1-9 | P3 | standards | scripts/tests/test_check_roadmap.py:346 | – | The class `PullRequestRules` follows the `unittest.main()` guard, so running the file directly skips it. | open |
| R1-10 | P3 | standards | scripts/ci/check_review_record.py:501 | III | The new rules cite the roadmap item `core T-41` in scripts and skills where ADR-0076, FR-47 and FR-48 hold them; in a product the plan row is not the decision. | open |
| R1-11 | P3 | standards | scripts/clean_merged.py:150 | – | `why` from `ended_pull` is unused in the remote-branch loop. | open |
| R1-12 | P3 | standards | scripts/ci/check_roadmap.py:411 | – | `check()` parses the register twice. | open |
| R1-13 | P3 | spec | docs/requirements/changes.md:28 | – | CR-014 is typed `add` though it also replaces FR-46; CR-006 types such a mix `change`. | open |
| R1-14 | P3 | spec | specs/373-consistency-guard/plan.md:12 | FR-006 | The plan summary and US3's Independent Test say the gate blocks `release` and `stage`; FR-006 and the code block `stage`, and prepare refuses the release. | open |
| R1-15 | P3 | spec | skills/af-factory/references/status.md:27 | FR-006 | status.md says `consistency_reason` gives the reason offline too; offline (or after an earlier GitHub failure) it stays `null` and the reason is `github.reason`. | open |

Verdict: blocked
