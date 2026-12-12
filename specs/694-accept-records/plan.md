# Implementation Plan: One command records the maintainer's acceptance of ADRs, CRs and FR changes (#694)

**Branch**: `feat/694-accept-records` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/694-accept-records/spec.md`

## Summary

A new managed script, `scripts/accept_records.py`, turns the maintainer's quoted words and the IDs they cover
into the lean status pull request that the coordinator wrote by hand in #678, #682 and #684. It is built like
`scripts/withdraw.py` (research R1): a preview that changes nothing, and `--yes` to act.

1. **Read.** It reads the ADR files and their index, the register and the change requests, using the parsers
   of `check_doc_ids.py`. It reads the roadmap using `check_roadmap.py`, and GitHub through `gh`, as
   `withdrawal_rules.py` does (R2).
2. **Plan.** It builds every edit in memory:
   - ADR frontmatter, its index row, and any ADRs it supersedes;
   - the CR status;
   - FR rows: deprecations, statuses, and in-place amendments parsed from the CR's quoted operations (R3),
     with the Source line (R4);
   - the item, the Task, the comment, the branch, the title and the description (R5).

   It refuses before any write when something does not hold (spec FR-003).
3. **Act (`--yes`).** In this order:
   1. open or reuse the Task;
   2. comment once under the item's issue;
   3. create a worktree on `docs/<task>-<accept|reject>-<ids>` from `origin/develop` (R6);
   4. write the edits;
   5. run the mechanical review: the re-read edits, the diff's paths, `check_doc_ids.py`, `check_roadmap.py`
      with the branch and the description, and the citation tests where present (R7);
   6. commit, push and open the pull request;
   7. remove the worktree.
   A `blocked` review stops before the push.

Besides the script:
- `check_consistency.py` exempts the acceptance and rejection Tasks from `no-row` (R8);
- `stacks/common/stack.yaml` manages the script into products;
- `af-adr` and `af-requirements` point to it;
- `docs/tech.md`, `docs/structure.md` and the ADR index are updated;
- ADR-0121 (`proposed`) records that a status pull request is reviewed by the command's mechanical check (R9).

## Technical Context

**Language/Version**: Python 3.12, standard library only (as every managed script); `gh` and `git`
subprocesses

**Primary Dependencies**: `scripts/ci/check_doc_ids.py` (cells, frontmatter, row patterns),
`scripts/ci/check_roadmap.py` (items, epics), `scripts/ci/check_consistency.py` (the Task title prefixes),
`scripts/ci/withdrawal_rules.py` (`gh_run`, `gh_json`), `scripts/ci/process_rules.py` (integration branch);
all managed into products

**Storage**: the repository's Markdown registers; GitHub issues, comments and pull requests

**Testing**: `scripts/tests/test_accept_records.py` (unittest): temporary git repositories with fixture
registers and a fake `gh` on `PATH`, as `scripts/tests/test_withdraw.py` does; the replay of #678, #682 and
#684 from their parents (`git show <parent>:<path>`, skipped when the history is shallow); a new case in
`scripts/tests/test_check_consistency.py`; the generator's tests for the managed list; the whole
`scripts/tests` suite

**Target Platform**: the lead's machine (macOS, Linux) in core and in every product

**Project Type**: CLI of the factory (process tooling)

**Performance Goals**: the preview within a few seconds (a handful of `gh` reads); `--yes` is bound by the
checks it runs (seconds)

**Constraints**:
- statuses only from the maintainer's words: no default and no inference;
- no file outside `docs/adr/` and `docs/requirements/` is changed by the command;
- the lead's checkout is never touched (its own worktree);
- the files of the parallel sessions stay untouched: `scripts/next_id.py` and the ID-allocation lines belong
  to T-107; `scripts/update-pr-branch.sh`, `scripts/merge-pr.sh` and `af-code-review` belong to T-108;
- byte-for-byte edits: a cell is replaced in place, and the rest of the line stays as it was.

**Scale/Scope**: 1 new script (~600 lines) with 1 test file, 1 line and 1 test in `check_consistency.py`, 1
managed-list line, 2 skill paragraphs, `docs/tech.md`, `docs/structure.md`, ADR-0121 and its index row

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | issue #694 (T-109), branch `feat/694-accept-records`, full Spec Kit path (a script) | pass |
| II. `docs/` is the living state | `docs/tech.md`, `docs/structure.md`, the skills and the ADR index change in this pull request | pass |
| III. Stable identifiers | ADR-0121 allocated by the coordinating session (ADR-0069); the command writes IDs only from the registers | pass |
| IV. No fork of Spec Kit | only `.specify/feature.json` (ignored) written | pass |
| V. One source, two agents | skills edited in `skills/`, generated copies by `factory_sync.py` | pass |
| VI. Guardrails are checks | no new guardrail; the command runs the existing CI checks before it pushes | pass |
| VII. Decisions are recorded | ADR-0121 (`proposed`) for the mechanical review of status pull requests | pass |
| VIII. English, attributed | English; the maintainer's words stay verbatim in their language (ADR-0037); commits with `Co-Authored-By` | pass |

Re-check after Phase 1: unchanged (pass). The command enforces principle VII for others: it refuses any
status that the maintainer's words do not cover.

## Project Structure

### Documentation (this feature)

```text
specs/694-accept-records/
├── plan.md              # This file
├── research.md          # Phase 0: R1–R9
├── data-model.md        # Phase 1: request, item, edit, plan; status transitions
├── quickstart.md        # Phase 1: validation scenarios
├── contracts/
│   └── accept-records-cli.md   # Phase 1: arguments, output, exit codes, the pull request it writes
├── checklists/requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
scripts/
├── accept_records.py              # new, managed into products
├── ci/check_consistency.py        # ACCEPTANCE_PREFIXES exempt from no-row
└── tests/
    ├── test_accept_records.py     # new
    └── test_check_consistency.py  # one case
stacks/common/stack.yaml           # managed: scripts/accept_records.py
skills/af-adr/SKILL.md             # "Status change" names the command
skills/af-requirements/SKILL.md    # step 6 names the command for gated statuses
docs/tech.md                       # the command in the process tooling table
docs/structure.md                  # scripts/accept_records.py
docs/adr/ADR-0121-….md, docs/adr/README.md
```

**Structure Decision**: one script beside `withdraw.py`, its single model, reusing the managed parsers rather
than a new shared module. The generated skill copies (`.claude/skills/af-*`, `.github/skills/af-*`) come from
`uv run generator/factory_sync.py`.

## Complexity Tracking

No violations.
