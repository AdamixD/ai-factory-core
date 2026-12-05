# Implementation Plan: Parallel pull requests that append to shared registers

**Branch**: `chore/4-parallel-doc-appends` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/004-parallel-doc-appends/spec.md`

## Summary

The PoC (`research.md`) showed that GitHub's server-side update ignores
`merge=union` (R1), while local git honours it and the document ID check catches
collisions (R2, R3). ADR-0003 (accepted by the maintainer, R6) makes the rule:
`merge=union` for the requirements register and the ADR index, and the merge
train updates pull request branches into `develop` **locally** – the head is
merged into the base tip in a temporary worktree and pushed as a fast-forward of
the head. Releases keep `gh pr update-branch`.

## Technical Context

**Language/Version**: bash (macOS bash 3.2 compatible, as `merge-pr.sh`), git ≥ 2.38, Python 3.11 for the existing check

**Primary Dependencies**: git, GitHub CLI `gh` (unchanged)

**Storage**: N/A (files in the repository)

**Testing**: offline bash test against a temporary bare repository (`scripts/tests/test_update_branch.sh`), ShellCheck, both in CI `Shell scripts`

**Target Platform**: maintainer's clone (macOS), GitHub Actions `ubuntu-latest`

**Project Type**: repository tooling (CLI scripts + CI)

**Performance Goals**: N/A – one local merge per train round

**Constraints**: no force push, no push to `develop`/`main` (ADR-0002); the update must leave the maintainer's working tree and current branch untouched

**Scale/Scope**: two files with the attribute; one new script, one test, changes to `merge-pr.sh`, CI and docs

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I Spec-driven | issue #4, branch `chore/4-…`, spec → plan → tasks → implement | pass |
| II `docs/` living state | tech, structure, requirements (NFR-05), ADR index, ADR-0002, AGENTS.md updated in this PR | pass |
| III Stable IDs | new NFR-05 and ADR-0003; duplicates stay a CI failure (FR-005) | pass |
| IV No fork of Spec Kit | `.specify/` untouched | pass |
| V One source | `skills/af-merge` edited, `.claude/skills/af-merge` copied (CI `Skill copies`) | pass |
| VI Guardrails are checks | attribute regression covered by the offline test in CI | pass |
| VII Decisions recorded | ADR-0003, status set from the maintainer's answer (R6) | pass |
| VIII English, attributed | yes | pass |

Post-design re-check: no change.

## Project Structure

### Documentation (this feature)

```text
specs/004-parallel-doc-appends/
├── spec.md
├── plan.md
├── research.md          # PoC evidence and the decision (R1–R6)
├── quickstart.md
├── contracts/update-pr-branch-cli.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
.gitattributes                         # new: merge=union for the two files
scripts/update-pr-branch.sh            # new: local update of a PR branch (contract)
scripts/merge-pr.sh                    # update step calls update-pr-branch.sh (not --release)
scripts/tests/test_update_branch.sh    # new: offline test
.github/workflows/ci.yml               # Shell scripts job runs the new test
skills/af-merge/SKILL.md (+ .claude copy)
docs/tech.md, docs/structure.md, docs/requirements/requirements.md,
docs/adr/README.md, docs/adr/ADR-0002-…md, docs/adr/ADR-0003-…md, AGENTS.md
```

**Structure Decision**: the update is a separate script so it can be tested
offline against a bare repository without GitHub; `merge-pr.sh` keeps all GitHub
reads and waits.

## Design notes

- `update-pr-branch.sh <remote> <base> <head> [--expect-head SHA] [--expect-base SHA]`:
  fetch both branches, verify expected SHAs, `git worktree add --detach` a temp
  dir at `<remote>/<base>`, `git merge --no-ff --no-edit <remote>/<head>` with the
  message `Merge <head> into <base>`, assert the result descends from the head,
  `git push <remote> HEAD:refs/heads/<head>` (plain, non-force: a moved head is
  rejected), print the new SHA; always remove the worktree.
- The merge commit's first parent is the base: with `union`, "ours" (the base)
  rows come first, then the pull request's (research R2).
- `merge-pr.sh`: for `develop` calls the script with the head and base SHAs it read;
  maps its failures to exit 3; `--dry-run` text says which update it would use;
  `--release` unchanged.
- The pre-push hook already allows pushes to work branches.

## Complexity Tracking

No violations.
