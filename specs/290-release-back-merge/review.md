# Review record: 290-release-back-merge

## Round 1 – 2026-12-07 – `69bf5df`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | standards | scripts/merge-pr.sh:269 | GR-GIT-005 | `--release` merges a head that lacks the base tip; ADR-0066 does not amend GR-GIT-005. | fixed in `ef22217` |
| R1-2 | P1 | standards | .github/workflows/ci.yml:133 | GR-GIT-005, ADR-0066 | CI `Base is current` fails every later release pull request and suggests "Update branch". | fixed in `ef22217` |
| R1-3 | P1 | spec | docs/tech.md:621 | II, FR-002 | The `Tag and Release` row omits GitHub's default merge subject accepted by `publish`. | fixed in `ef22217` |
| R1-4 | P2 | standards | scripts/tests/test_merge_pr_release.sh:78 | – | The pass condition does not check that an expected merge happened. | fixed in `ef22217` |
| R1-5 | P2 | standards | scripts/merge-pr.sh:226 | – | A `git merge-tree` error is reported as "main has changes develop lacks". | fixed in `ef22217` |
| R1-6 | P2 | spec | docs/adr/ADR-0066-the-release-merge-train-never-updates-develop-and-merges-when-main-adds-nothing-develop-lacks.md:42 | III | The partial replacement of ADR-0003's release row is not recorded precisely. | fixed in `ef22217` |
| R1-7 | P3 | spec | specs/290-release-back-merge/tasks.md:8 | I | T004 names the train contract, which the range does not change. | carried: R2-3 |

Verdict: blocked

## Round 2 – 2026-12-07 – `ef22217`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | .github/workflows/ci.yml:150 | II, NFR-03 | NFR-03 still says `Base is current` fails any head that lacks the base tip; no change request records the release exception. | fixed in `9204ae7` |
| R2-2 | P2 | spec | docs/adr/ADR-0066-the-release-merge-train-never-updates-develop-and-merges-when-main-adds-nothing-develop-lacks.md:89 | III | ADR-0066 does not record that it overrides ADR-0065's "GR-GIT-005 without exceptions" and ADR-0002's red `Base is current` on a stale base. | fixed in `9204ae7` |
| R2-3 | P3 | spec | specs/290-release-back-merge/tasks.md:8 | I | T004 says this spec amends spec 001's `--release` contract row, but the spec does not. | fixed in `9204ae7` |
| R2-4 | P3 | standards | scripts/merge-pr.sh:264 | – | `${current#::notice::}` strips a prefix the check never prints. | fixed in `9204ae7` |
| R2-5 | P3 | standards | scripts/tests/test_check_base_is_current.py:30 | – | `os.environ.update(ENV)` leaks the git identity into later tests. | fixed in `9204ae7` |

Verdict: blocked

## Round 3 – 2026-12-07 – `9204ae7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | spec | docs/requirements/changes.md:22 | af-requirements change-requests.md, AGENTS.md | CR-008 is recorded `accepted` without the maintainer's acceptance; NFR-03 changes on a CR that is not accepted. | fixed in `2b5cf83` |

Verdict: blocked

## Round 4 – 2026-12-07 – `2b5cf83`

Escalated: zgoda na rundy 4–5, tylko poprawki (maintainer, 2026-12-07)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
