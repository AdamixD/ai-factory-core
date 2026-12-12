# Implementation Plan: The merge train stops less on register conflicts

**Branch**: `feat/693-train-register-lists` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/693-train-register-lists/spec.md`

## Summary

Three narrow changes address the causes of the train's manual stops that the recon found on 2026-12-12:

- **(a)** The register driver merges a cell that both sides changed when, on all three sides, the cell is purely
  a list of distinct IDs and each side only added IDs. The result is the union. Then the "Refined by" case is the
  driver's own merge, so the existing review-record check needs no round for it.
- **(b)** `update-pr-branch.sh --dry-run` runs the update's own merge in its temporary worktree and stops before
  the push. It reports up to date, clean, or a conflict that lists register rows apart from other files.
  `merge-pr.sh --dry-run` prints that prediction and exits 3 when the update would stop. The real update's
  conflict message gets the same split and the hand-merge path.
- **(c)** The wording of `af-code-review`, `af-merge` and `docs/tech.md` says what the check already does. A new
  ADR-0120 (proposed) refines ADR-0073.

The T-108 roadmap row and issue #693 are reworded to this scope.

## Technical Context

**Language/Version**: Python 3 standard library (`scripts/merge_registers.py`); POSIX bash with git ≥ 2.38
(`scripts/update-pr-branch.sh`, `scripts/merge-pr.sh`)

**Primary Dependencies**: git (merge, worktree, check-attr); `gh` and `jq` for `merge-pr.sh` (unchanged)

**Storage**: N/A (Markdown registers in git)

**Testing**: `python3 -m unittest scripts/tests/test_merge_registers.py`; `bash scripts/tests/test_update_branch.sh`
(throwaway bare remote); a new `bash scripts/tests/test_merge_pr_dry_run.sh` (fake `gh`, stub update script)

**Target Platform**: maintainer and agent clones (macOS, Linux), GitHub-hosted runners for CI

**Project Type**: CLI tooling of the process repository; products get the scripts as managed copies

**Performance Goals**: a dry run costs one local merge in a temporary worktree, as the update does

**Constraints**: the prediction never pushes and never changes a ref, branch or checkout of the caller. The
union never resolves a removal or a reorder. The existing driver tests keep their outcomes.

**Scale/Scope**: four registers; three scripts; two skills; one ADR; `docs/tech.md`; one roadmap row

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|---|---|---|
| I. Spec-driven | full path: spec, plan, tasks and every Spec Kit step | pass |
| II. `docs/` is the living state | `docs/tech.md` (shared registers, the train row), ADR index, roadmap row in this pull request; the old specs' contracts stay as history, and the new contracts live here | pass |
| III. Stable identifiers | ADR-0120 allocated by the coordinator (T-107 ADR-0119, T-109 ADR-0121, ADR-0122) | pass |
| IV. No fork of Spec Kit | nothing under `.specify/` changes | pass |
| V. One source, two agents | skills edited in `skills/`, generated copies by `factory_sync.py` | pass |
| VI. Guardrails are checks | no `GR-` rule changes; the behaviour is covered by tests | pass |
| VII. Decisions are recorded | ADR-0120 `proposed`, refining ADR-0073; ADR-0073's row names it | pass |
| VIII. English, attributed | English; Conventional Commits with `#693`; `Co-Authored-By` | pass |

Post-design re-check: unchanged, all pass. No complexity to track.

## Project Structure

### Documentation (this feature)

```text
specs/693-train-register-lists/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── register-id-list-merge.md
│   ├── update-pr-branch-cli.md
│   └── merge-pr-dry-run.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/merge_registers.py            # (a) ID-list union in merge_row
scripts/update-pr-branch.sh           # (b) --dry-run, split conflict message, contract pointer
scripts/merge-pr.sh                   # (b) dry run calls the prediction, exits 3 on a predicted stop; usage text
scripts/tests/test_merge_registers.py # (a) union cases and the cases that stay conflicts
scripts/tests/test_update_branch.sh   # (a)+(b) union through the train, prediction cases, split message
scripts/tests/test_merge_pr_dry_run.sh  # (b) new: the dry run's prediction line and exit code
skills/af-code-review/SKILL.md        # (c) clean merge = git's merge with the register driver
skills/af-merge/SKILL.md              # (c) four registers, the prediction, exit 3
docs/adr/ADR-0120-*.md, docs/adr/README.md   # (a) the decision; ADR-0073 refined by ADR-0120
docs/tech.md                          # (a)(b) shared registers section, the train's row
docs/roadmap.md                       # T-108 reworded
AGENTS.md                             # Checks: the new test line
```

Generated copies (`.claude/skills/af-*`, `.github/skills/af-*`) come from `uv run generator/factory_sync.py`.

**Structure Decision**: no new module. Each change sits in the script that already owns the behaviour, and the
tests sit beside the existing ones. Products get the scripts through the existing `managed:` entries of
`stacks/common/stack.yaml`, so no new managed path is needed (FR-012).

## Complexity Tracking

None.
