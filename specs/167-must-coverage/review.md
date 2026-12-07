# Review record: 167-must-coverage

## Round 1 – 2026-12-06 – `de9ad80`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/check_must_coverage.py:52 | FR-001, VI, ADR-0058 | `TS_TITLE` accepts `it.skip`, `it.todo`, `describe.skip`, `test.fails` as evidence, so a skipped or todo test with the ID counts as a check, though it verifies neither the configuration nor the behaviour; no test covers it. | fixed in e9bfe74 |
| R1-2 | P1 | standards | scripts/ci/check_must_coverage.py:186 | FR-002, AC US1/2 | Only lines starting with `//`, `*` or `/*` are skipped: a trailing `// it("GR-…")`, a line inside a block comment not starting with `*` and a title inside a string count as evidence; no test has a commented-out title, so the branch is untested. | fixed in e9bfe74 |
| R1-3 | P2 | standards | scripts/ci/check_commits.py:28 | GR-GIT-003 | `BRANCH` allows `.` anywhere in the slug (`feat/42-formula.versions` passes), looser than the rule, which keeps dots only in a version; no test case for it. | fixed in e9bfe74 |
| R1-4 | P2 | spec | scripts/ci/check_pushed_via_pr.py:95 | I | The push check also fails a push that rewrites `develop` or `main`, which docs/tech.md describes but FR-005, the US2 scenarios and plan decision 4 do not. | fixed in e9bfe74 |
| R1-5 | P3 | spec | docs/tech.md:713 | II | The "Local setup" block runs `check_commits.py` without `--head-branch` and lacks the coverage command; `stacks/common/template/AGENTS.md:109` also lacks `--head-branch`. | fixed in e9bfe74 |
| R1-6 | P3 | standards | scripts/ci/check_must_coverage.py:114 | – | `tracked()` scans the file system, not the files git tracks; untracked local files count as evidence in a local run. | carried: R2-3 |

Verdict: blocked

## Round 2 – 2026-12-06 – `e9bfe74`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/ci/check_must_coverage.py:216 | FR-002 | The skip-decorator check sees only one-line decorators directly above the `def`: a multi-line decorator, a comment between the decorator and the `def`, and a `test_gr_…` method of a class decorated with `@unittest.skip` still count as evidence; no test covers them. | fixed in 8f8241d |
| R2-2 | P2 | spec | scripts/ci/check_must_coverage.py:53 | FR-002, II | `TS_TITLE` accepts only `.concurrent` and `.sequential`, so a live `it.only(…)` or `describe.only(…)` is no longer evidence, while FR-002, the docstring and docs/tech.md exclude only `.skip`, `.todo` and `.fails`. | fixed in 8f8241d |
| R2-3 | P3 | standards | scripts/ci/check_must_coverage.py:114 | – | `files_under()` still scans the file system, not the files git tracks; untracked local files count as evidence in a local run. | fixed in 8f8241d |

Verdict: blocked

## Round 3 – 2026-12-06 – `8f8241d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/ci/check_must_coverage.py:124 | – | `git ls-files` runs without `-z`: a path with non-ASCII bytes comes back quoted, so the test file is silently dropped (only a missing-evidence failure, never a false pass). | open |
| R3-2 | P3 | standards | scripts/ci/check_must_coverage.py:124 | – | Without the `git` binary `subprocess.run` raises before the fallback the docstring promises, and the call runs before the `.git` check that may discard its result. | open |

Verdict: pass with remarks
