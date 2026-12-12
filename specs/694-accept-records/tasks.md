---

description: "Tasks of T-109: one command records the maintainer's acceptance (#694)"
---

# Tasks: One command records the maintainer's acceptance of ADRs, CRs and FR changes (#694)

**Input**: Design documents from `specs/694-accept-records/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/accept-records-cli.md, quickstart.md

**Tests**: Requested by the spec: the Independent Tests and SC-001 (the replays), SC-003 (refusals) and
SC-004 (the checks the description must pass) are test tasks.

**Organization**: by the spec's user stories. The script is one file, so the stories add to it in order; its
tests live in one test file.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Create `scripts/accept_records.py`. Give it the module docstring (usage, modes, exit codes, as
  `contracts/accept-records-cli.md`), the imports of the managed readers (research R2), and argument parsing
  for every field of `data-model.md` Record request. An ID that is not `ADR-NNNN`, `CR-NNN`, `FR-NN` or
  `NFR-NN`, a duplicate, empty words or a malformed `--date` exits 1.
- [X] T002 [P] Create `scripts/tests/test_accept_records.py` with its fixtures:
  - a temporary repository with `docs/adr/` (two ADRs and the index), `docs/requirements/requirements.md`,
    `docs/requirements/changes.md` and `docs/roadmap.md`;
  - a bare `origin`;
  - a fake `gh` on `PATH` that answers from a `state.json` and logs every call: `repo view`, `api user`, the
    permission call, `issue view`, `issue list`, `issue create`, `issue comment`, `pr view` and `pr create`.

## Phase 2: Foundational (reading and the in-memory plan)

- [X] T003 In `scripts/accept_records.py`, read the records (research R2):
  - ADR files with their frontmatter, and the index rows;
  - register rows with their cells: ID, requirement, MoSCoW, phase, criterion, Source, status;
  - CR rows: Change, Type, Requirements, Origin, Issue, Status;
  - roadmap items.
  Add a line editor that replaces one cell's text in place, splitting on unescaped `|`, so the rest of the
  line stays byte for byte the same (`data-model.md` Edit.old, Edit.new).
- [X] T004 In `scripts/accept_records.py`, add the item (research R4; `data-model.md` Item.label, Item.issue,
  Item.epic_issue, Item.implemented_by):
  - from `--item`, from the CR's last Issue `#N`, or for an ADR from its own `specs/<issue>-…` path or
    `roadmap <row>` mention, else the one roadmap row that cites it (research R4);
  - the issue's type, through `gh issue view`;
  - the epic, through the section's preceding epic row or the current epic;
  - the merged pull request, from `closedByPullRequestsReferences` and `gh pr view` (state MERGED, base
    `develop`), with its merge commit.

**Checkpoint**: the plan's inputs are read without any write.

## Phase 3: User Story 1 – Record an acceptance in one command (P1) 🎯 MVP

**Goal**: the preview and `--yes` for ADR and CR acceptances, with in-place FR amendments.

**Independent Test**: the fixture acceptance of an ADR and a CR that amends an FR. The preview writes nothing,
and `--yes` opens the pull request with the full description.

- [X] T005 [P] [US1] Tests in `scripts/tests/test_accept_records.py`:
  - the preview leaves `git status` clean and logs no `gh` write;
  - `becomes` (two operations on one FR), `gains` after an anchor with `(…)`, and `gains:` appended after `; `;
  - `--edit`;
  - the Source line with and without `implemented by` and ADRs;
  - an ADR-only acceptance, with "No FR changes.";
  - `--yes`: the Task with its type and parent, the comment with its marker, the branch on `origin`, one
    commit whose subject is the title, `pr create` with the base, head, title and the body of
    `contracts/accept-records-cli.md`, and the worktree removed;
  - the re-run that reuses the Task and skips the comment.
- [X] T006 [US1] In `scripts/accept_records.py`, parse the CR's operations (research R3; `data-model.md`
  Amendment.kind, Amendment.anchor, Amendment.text) and apply them to the criterion cell. Each anchor must
  match exactly once.
- [X] T007 [US1] In `scripts/accept_records.py`, build the acceptance edits (`data-model.md` Status
  transitions, Accept column):
  - ADR `status` and `decision-date`, and the index row's status;
  - CR status;
  - for each FR the CR amends: its criterion and its Source part (research R4), with the status kept;
  - FRs named alone: `accepted`, or `implemented` with `--evidence`.
- [X] T008 [US1] In `scripts/accept_records.py`, add the Task title and body, the comment with the marker, the
  branch name, the title (70-character rule) and the description (research R5;
  `contracts/accept-records-cli.md`). Add the preview printer and `--json`.
- [X] T009 [US1] In `scripts/accept_records.py`, add `--yes` (research R6):
  - Task create or reuse, and the comment once;
  - `git fetch`, the worktree on a new or reused branch, and writing the edits;
  - the mechanical review of research R7, with the checks run in the worktree, including
    `check_spec_artifacts.py`, `check_commits.py` and `check_review_record.py` after the commit (spec SC-004);
  - commit with the `--co-author` trailer, push, `gh pr create`, and removing the worktree;
  - each step reported as it is done; exit 3 on a failed step or a `blocked` review, before the push.
- [X] T010 [US1] Replay tests in `scripts/tests/test_accept_records.py` (spec SC-001). Read the ADR, index,
  register and change-request files at the parents of #678 (`eac7a3fd`), #682 and #684 with `git show`.
  Run the planner with the same IDs, date and item, and compare its edited files with the merged files under
  `docs/adr/` and `docs/requirements/`. Skip when the commits are not in the history.

**Checkpoint**: an acceptance of the kinds of #678, #682 and #684 is one command.

## Phase 4: User Story 2 – Refuse what the maintainer did not say (P1)

**Goal**: every refusal of spec FR-003, before any write.

**Independent Test**: each case exits 1, with no file and no `gh` write.

- [X] T011 [P] [US2] Tests in `scripts/tests/test_accept_records.py`. Each of these exits 1, with no write:
  - no words;
  - an unknown ID;
  - an ADR that is already `accepted`;
  - an anchor found 0 times and 2 times;
  - an FR named by the CR with no operation and no `--edit` or `--no-amend`;
  - an ADR with no derivable item;
  - a `gh` user with `read` permission.

  Also add exit 2 when `gh` cannot be read, and exit 3 with nothing pushed when a check fails in the review
  (spec FR-012).
- [X] T012 [US2] In `scripts/accept_records.py`, collect every refusal while planning and refuse them all at
  once, before any write. The message names the reason and what settles it (`data-model.md` Plan.refusals).

**Checkpoint**: no status is written without the words, and none outside the rules.

## Phase 5: User Story 3 – Rejection and replacement (P2)

**Goal**: `--reject`, `change` CRs with `→`, `withdraw` CRs and superseding.

**Independent Test**: the fixture runs of spec User Story 3.

- [X] T013 [P] [US3] Tests in `scripts/tests/test_accept_records.py`:
  - `--reject` of an ADR, and of a CR whose added FR becomes `deprecated` with `; withdrawn: rejected <date>
    (CR-NNN)`;
  - `CR FR-38 → FR-40` with `FR-40 --evidence #114`, giving FR-38 `deprecated (→ FR-40)` and FR-40
    `implemented`;
  - the same CR alone, where the preview names FR-40 as staying `proposed`;
  - a `withdraw` CR;
  - an ADR that supersedes another, giving both frontmatters and index rows.
- [X] T014 [US3] In `scripts/accept_records.py`, implement the rest of `data-model.md` Status transitions:
  the Reject column, the replaced, withdrawn and added FRs, `Plan.stays_proposed`, and the superseded ADRs.
  Use the rejection wording in the Task, comment, title and description.

## Phase 6: User Story 4 – The Task is not drift; the skills point to the command (P3)

**Goal**: spec FR-010 and FR-011.

**Independent Test**: the consistency test; `factory_sync.py --check`; the citation tests.

- [X] T015 [P] [US4] In `scripts/ci/check_consistency.py`, add `ACCEPTANCE_PREFIXES` and exempt them from
  `no-row` (research R8). Add a test with an open Task "Record the acceptance of ADR-0001" in
  `scripts/tests/test_check_consistency.py`.
- [X] T016 [P] [US4] In `stacks/common/stack.yaml`, add `scripts/accept_records.py` to `managed:`, after
  `scripts/withdraw.py`.
- [X] T017 [P] [US4] Point the skills to the command, keeping to the acceptance step (do not touch the
  ID-allocation lines of T-107):
  - `skills/af-adr/SKILL.md` ("Status change");
  - `skills/af-requirements/SKILL.md` (step 6, the gated statuses).
  Cite core IDs with `core `. Then run `uv run generator/factory_sync.py`.

## Phase 7: Polish & cross-cutting

- [X] T018 [P] Write `docs/adr/ADR-0121-….md` (`proposed`, refines ADR-0041 and follows ADR-0082's pattern; research R9) and its
  index row in `docs/adr/README.md`.
- [X] T019 [P] Describe the command:
  - in `docs/tech.md`, in the process tooling table beside "Withdrawal";
  - in `docs/structure.md`, at `scripts/accept_records.py`.
- [X] T020 Run the quickstart (`specs/694-accept-records/quickstart.md`) and the checks of `AGENTS.md`:
  - the whole `scripts/tests` suite and the generator tests;
  - `factory_sync.py --check`, `check_doc_ids.py --base origin/develop` and `check_must_coverage.py --list`;
  - a real preview of ADR-0115, which must write nothing.
  Fix what fails.

## Dependencies & Execution Order

- T001 → T003 → T004 → US1 (T006 → T007 → T008 → T009 → T010) → US2 (T012) → US3 (T014).
- The test tasks T005, T011 and T013 can be written with their phase, before its implementation. T002 comes
  first among the tests.
- US4 (T015–T017) and the polish tasks T018 and T019 are independent of the script and can run at any time.
- T020 comes last.

## Parallel Example

```text
After T004: T005 (tests) ∥ T015 ∥ T016 ∥ T018 ∥ T019
```

## Implementation Strategy

MVP: Phases 1–3 (an acceptance in one command), then refusals (US2, required before any real use), then
rejection and replacement (US3) and the integration of US4. Every phase leaves the suite green.
