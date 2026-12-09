# Review record: 373-consistency-guard

## Round 1 – 2026-12-09 – `e42179b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/check_consistency.py:223 | FR-005, Q7 | Spec FR-005 and Q7 park a `proposed` decision cited by a row that is "not `done`"; the code (and plan, ADR-0076, FR-47, docs) count only rows that are neither `done` nor `dropped`, so a decision cited only by a dropped row is `unparked` and refuses a release. Align the spec and the code. | fixed in `ab4b3d5` |
| R1-2 | P1 | standards | scripts/release.py:262 | FR-47, ADR-0076 | `prepare` switches to the new branch before the gate; a missing `gh` raises `FileNotFoundError` in the gate's `issue view`, which `main` does not catch: a traceback, and the user is left on the new branch. FR-47 says it refuses and leaves no branch while GitHub cannot be read. | fixed in `ab4b3d5` |
| R1-3 | P1 | standards | scripts/tests/test_release.py:506 | FR-47, ADR-0076 | `test_failed_close_is_a_warning` makes only the fake `issue view` fail; the fake `issue close` succeeds, so the warning path of a failed close never runs and nothing asserts it. | fixed in `ab4b3d5` |
| R1-4 | P2 | standards | scripts/release.py:549 | ADR-0076, ADR-0065 | `close_issues` copies the release-window logic of `check_consistency.release_window` (the subject pattern, the issue, the minor-or-major test), and `closes_epic` copies the version comparison: the issues publish closes and the rows the check tolerates can drift apart. Keep it in one place. | fixed in `ab4b3d5` |
| R1-5 | P2 | spec | scripts/clean_merged.py:170 | FR-011 | The spec, the plan and FR-47 delete a local branch whose pull request ended "at the branch's tip"; the code also deletes one behind the pull request's head (as ADR-0076 and the docs say). Align them. | fixed in `ab4b3d5` |
| R1-6 | P2 | spec | .github/workflows/ci.yml:86 | FR-001, FR-012, Q1 | Rule 12 reads the description in job `Roadmap` of `ci.yml`, which does not run on `edited`: a description that gains `Closes #N` after the last push is never checked and the train merges on the old green result. `review.yml` runs on `edited`. | fixed in `ab4b3d5` |
| R1-7 | P2 | spec | specs/373-consistency-guard/tasks.md:68 | SC-001 | T025 and T026 are open, and plan.md records no result of the consistency check against core's GitHub (SC-001). | fixed in `ab4b3d5` |
| R1-8 | P3 | standards | scripts/ci/check_consistency.py:103 | – | `git()` returns `""` on failure: a failed `git tag --list` makes every version untagged and silently opens a release window. Raise `Unavailable` as `gh()` does. | fixed in `ab4b3d5` |
| R1-9 | P3 | standards | scripts/tests/test_check_roadmap.py:346 | – | The class `PullRequestRules` follows the `unittest.main()` guard, so running the file directly skips it. | fixed in `ab4b3d5` |
| R1-10 | P3 | standards | scripts/ci/check_review_record.py:501 | III | The new rules cite the roadmap item `core T-41` in scripts and skills where ADR-0076, FR-47 and FR-48 hold them; in a product the plan row is not the decision. | carried: R2-4 |
| R1-11 | P3 | standards | scripts/clean_merged.py:150 | – | `why` from `ended_pull` is unused in the remote-branch loop. | fixed in `ab4b3d5` |
| R1-12 | P3 | standards | scripts/ci/check_roadmap.py:411 | – | `check()` parses the register twice. | fixed in `ab4b3d5` |
| R1-13 | P3 | spec | docs/requirements/changes.md:28 | – | CR-014 is typed `add` though it also replaces FR-46; CR-006 types such a mix `change`. | fixed in `ab4b3d5` |
| R1-14 | P3 | spec | specs/373-consistency-guard/plan.md:12 | FR-006 | The plan summary and US3's Independent Test say the gate blocks `release` and `stage`; FR-006 and the code block `stage`, and prepare refuses the release. | fixed in `ab4b3d5` |
| R1-15 | P3 | spec | skills/af-factory/references/status.md:27 | FR-006 | status.md says `consistency_reason` gives the reason offline too; offline (or after an earlier GitHub failure) it stays `null` and the reason is `github.reason`. | fixed in `ab4b3d5` |

Verdict: blocked

## Round 2 – 2026-12-09 – `ab4b3d5`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | docs/tech.md:710 | II | The rule-12 step added to job `Review record` of `review.yml` (core and managed; it runs again on an edited description) is in no document: the guard table names only CI `Roadmap`, the `CI Review record` section does not mention it, and plan.md and tasks.md name neither the step nor the managed `review.yml` change. | fixed in `04f1d28` |
| R2-2 | P2 | standards | scripts/tests/test_release.py:421 | – | The missing-gh test builds a PATH with `/usr/bin` and `/bin`; on `ubuntu-latest` gh is `/usr/bin/gh`, so the real gh runs and the test depends on the host. Give it a bin directory without system directories, or skip when gh is found on that PATH. | fixed in `04f1d28` |
| R2-3 | P2 | spec | specs/373-consistency-guard/spec.md:253 | FR-001 | The Edge Case still says only the branch's own issue decides the row rule, while FR-001 and the clarification now read every issue the description closes that a row names. | fixed in `04f1d28` |
| R2-4 | P3 | standards | scripts/tests/test_release.py:515 | III | Four `core T-41` citations remain in test files (`test_release.py:515`, `test_check_review_record.py:287`, `test_factory_status.py:1091`, `test_pre_push.sh:46`); cite ADR-0076 / FR-47 / FR-48. | fixed in `04f1d28` |
| R2-5 | P3 | standards | scripts/release.py:552 | – | When `release_issue` raises `Unavailable`, `close_issues` also logs "no commit 'chore(release): …'", which was never looked up; log only the git error. | fixed in `04f1d28` |

Verdict: blocked

## Round 3 – 2026-12-09 – `04f1d28`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | standards | scripts/release.py:553 | – | The rewritten warning branches of `close_issues` have no test: nothing asserts the `Unavailable` warning, the missing-commit warning, or that only one of them is logged. | deferred: #397 |
| R3-2 | P3 | standards | scripts/tests/test_release.py:516 | – | The docstring says "Core FR-47, ADR-0076" in core itself; the other replaced citations say plain "FR-47, ADR-0076". | deferred: #397 |
| R3-3 | P3 | spec | specs/373-consistency-guard/tasks.md:69 | – | T027 is tagged `[US1]` but sits in Phase 9 between T025 and T026, not in Phase 3. | deferred: #397 |

Verdict: pass with remarks

## Round 4 – 2026-12-09 – `c2c783c`

Kind: technical – ci: CI `Secrets` failed on #398 because the random value of the gitleaks case "a manifest value that is not a digest fails" held one of the generic-api-key rule's stop words.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P3 | standards | scripts/tests/test_gitleaks_config.sh:26 | – | `unwordy` seeds a `random.Random` from `secrets.randbits(64)` only for `sample` and `shuffle`; `secrets.SystemRandom()` has both, and a name such as `alternating_key` would say more at the call site. | deferred: #397 |

Verdict: pass with remarks
