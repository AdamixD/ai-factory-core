# Review record: 290-release-back-merge

## Round 1 – 2026-12-07 – `69bf5df`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | standards | scripts/merge-pr.sh:269 | GR-GIT-005 | `--release` merges a head that lacks the base tip; ADR-0066 does not amend GR-GIT-005. | open |
| R1-2 | P1 | standards | .github/workflows/ci.yml:133 | GR-GIT-005, ADR-0066 | CI `Base is current` fails every later release pull request and suggests "Update branch". | open |
| R1-3 | P1 | spec | docs/tech.md:621 | II, FR-002 | The `Tag and Release` row omits GitHub's default merge subject accepted by `publish`. | open |
| R1-4 | P2 | standards | scripts/tests/test_merge_pr_release.sh:78 | – | The pass condition does not check that an expected merge happened. | open |
| R1-5 | P2 | standards | scripts/merge-pr.sh:226 | – | A `git merge-tree` error is reported as "main has changes develop lacks". | open |
| R1-6 | P2 | spec | docs/adr/ADR-0066-the-release-merge-train-never-updates-develop-and-merges-when-main-adds-nothing-develop-lacks.md:42 | III | The partial replacement of ADR-0003's release row is not recorded precisely. | open |
| R1-7 | P3 | spec | specs/290-release-back-merge/tasks.md:8 | I | T004 names the train contract, which the range does not change. | open |

Verdict: blocked
