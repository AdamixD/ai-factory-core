# Review record: 167-must-coverage

## Round 1 – 2026-12-06 – `de9ad80`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/check_must_coverage.py:52 | FR-001, VI, ADR-0058 | `TS_TITLE` accepts `it.skip`, `it.todo`, `describe.skip`, `test.fails` as evidence, so a skipped or todo test with the ID counts as a check, though it verifies neither the configuration nor the behaviour; no test covers it. | open |
| R1-2 | P1 | standards | scripts/ci/check_must_coverage.py:186 | FR-002, AC US1/2 | Only lines starting with `//`, `*` or `/*` are skipped: a trailing `// it("GR-…")`, a line inside a block comment not starting with `*` and a title inside a string count as evidence; no test has a commented-out title, so the branch is untested. | open |
| R1-3 | P2 | standards | scripts/ci/check_commits.py:28 | GR-GIT-003 | `BRANCH` allows `.` anywhere in the slug (`feat/42-formula.versions` passes), looser than the rule, which keeps dots only in a version; no test case for it. | open |
| R1-4 | P2 | spec | scripts/ci/check_pushed_via_pr.py:95 | I | The push check also fails a push that rewrites `develop` or `main`, which docs/tech.md describes but FR-005, the US2 scenarios and plan decision 4 do not. | open |
| R1-5 | P3 | spec | docs/tech.md:713 | II | The "Local setup" block runs `check_commits.py` without `--head-branch` and lacks the coverage command; `stacks/common/template/AGENTS.md:109` also lacks `--head-branch`. | open |
| R1-6 | P3 | standards | scripts/ci/check_must_coverage.py:114 | – | `tracked()` scans the file system, not the files git tracks; untracked local files count as evidence in a local run. | open |

Verdict: blocked
