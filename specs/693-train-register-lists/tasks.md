---

description: "Tasks for #693: the merge train stops less on register conflicts"
---

# Tasks: The merge train stops less on register conflicts

**Input**: Design documents from `specs/693-train-register-lists/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: requested. The spec's independent tests and SC-001–SC-003 name the test files. Each story writes its
tests first and sees them fail before the change.

**Organization**: by user story (spec.md). US1 and US2 share one function and land together. US3 is
independent. US4 is wording that depends on US1–US3 being final.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [ ] T001 Confirm the baseline: `python3 -m unittest scripts/tests/test_merge_registers.py` and `bash scripts/tests/test_update_branch.sh` pass on the branch before any change, and note the driver's conflict on ADR-0062 for `git merge-tree` of `7ea1076b eac7a3fd` (SC-001 before)

## Phase 2: Foundational

None. Each story changes a script that already exists.

---

## Phase 3: User Stories 1 and 2 – the ID-list union and its limits (Priority: P1) 🎯 MVP

**Goal**: two branches that each only add IDs to the same list cell merge cleanly. A removal, a reorder or a cell
that is not purely IDs still conflicts (contracts/register-id-list-merge.md).

**Independent Test**: the driver's unit tests; the train's update of a "Refined by" clash through a throwaway remote.

### Tests

- [ ] T002 [P] [US1] Add union cases to `scripts/tests/test_merge_registers.py`: "Refined by" `ADR-0084, ADR-0097` + 0117 / + 0116 → sorted union; `–` base with two different additions; one shared addition kept once; a non-ascending base keeps ours + theirs' new; whitespace of the cell kept (data-model.md `ID-list cell.ids`, `ID-list cell.empty`)
- [ ] T003 [P] [US2] Add the cases that stay conflicts to `scripts/tests/test_merge_registers.py`: a removal against an addition, a reorder against an addition, `FR-14 → FR-26` lists, the mixed "Source" `grilling of #200; ADR-0062; CR-031 (US-55, …)` with an ID added on each side, a cell of links, a repeated ID. Each still names the row's ID and the column (data-model.md `ID-list cell.text`)
- [ ] T004 [US1] Add a case to `scripts/tests/test_update_branch.sh`: two branches each add a refining ADR to the same ADR's "Refined by". The train's update exits 0 and the pushed head's row holds both IDs, and `check_doc_ids` passes

### Implementation

- [ ] T005 [US1] [US2] In `scripts/merge_registers.py`, add `id_list(cell)` (data-model.md `ID-list cell.text`, `.empty`, `.ids`) and `merge_id_list(base, ours, theirs)` (only-added check, ascending order rule, ours' whitespace), and call it in `merge_row` for each clashing cell before it counts as a clash; extend the module docstring with the rule and ADR-0120
- [ ] T006 [US1] Run T002–T004 and the whole driver suite; then re-merge `7ea1076b eac7a3fd` with the driver: `docs/adr/README.md` is no longer conflicting (SC-001)

**Checkpoint**: the union works and every earlier driver case keeps its outcome (SC-002).

---

## Phase 4: User Story 3 – the prediction and the split conflict message (Priority: P2)

**Goal**: `update-pr-branch.sh --dry-run` and `merge-pr.sh --dry-run` predict the update without changing
anything. The real stop names register rows apart from other files (contracts/update-pr-branch-cli.md,
contracts/merge-pr-dry-run.md).

**Independent Test**: `test_update_branch.sh` prediction cases with refs compared before and after;
`test_merge_pr_dry_run.sh`.

### Tests

- [ ] T007 [US3] Add to `scripts/tests/test_update_branch.sh`: a prediction on an up-to-date head (`up-to-date`, exit 0), a clean one with register rows (`clean`, exit 0), a register-row clash (exit 3, the register part names the file and T-982), and a conflict in `notes.txt` (exit 3, under other files). After each, `git for-each-ref` of the remote and of the clone, the clone's branch, status and worktree list are unchanged (SC-003). The real update's conflict line has the split and the hand-merge hint (data-model.md `Prediction`)
- [ ] T008 [P] [US3] Create `scripts/tests/test_merge_pr_dry_run.sh`: a copy of `merge-pr.sh` beside a stub `update-pr-branch.sh` (logs its arguments, prints and exits as told) and the `ci/` helpers it calls, with a fake `gh` reporting the head behind by 1. Expect the `--dry-run` argument and the expected SHAs passed on, the clean line with exit 0, the stop line with exit 3, exit 1 on a refused prediction, and no `pr merge` call

### Implementation

- [ ] T009 [US3] In `scripts/update-pr-branch.sh`, add the `--dry-run` option and its usage line, and `--no-write-fetch-head` on the fetch. On a merge, capture git's output (still copied to stderr) and classify unmerged paths with `git check-attr merge`, IDs from the driver's `merge-registers:` lines. Print the split error line with the hand-merge hint in both modes. In dry run, print `clean` and exit 0 without a push. Point the header at both contracts (data-model.md `Prediction`: its stdout, exit and stderr per state)
- [ ] T010 [US3] In `scripts/merge-pr.sh`, make the dry run (into `develop` or `--hotfix`, head behind) call the update script with `--dry-run --expect-base --expect-head`, print the prediction line, and after the other dry-run lines exit 3 on a predicted stop or 1 on a refused prediction. Document it in the usage header (step 3 and the exit codes); the exit codes follow data-model.md `Prediction`
- [ ] T011 [US3] Run T007–T008 and the existing train tests (`test_merge_pr_body.sh`, `test_merge_pr_hotfix.sh`, `test_merge_pr_release.sh`, `test_merge_pr_core_sync.sh`, `test_merge_pr_sync_red_base.sh`, `test_merge_pr_withdrawn.sh`)

**Checkpoint**: a dry run tells clean from stop, and nothing changes in the clone or the remote.

---

## Phase 5: User Story 4 – the words match the check (Priority: P3)

**Goal**: the skills, `docs/tech.md`, the ADR and the roadmap say what the train and the check do.

**Independent Test**: `uv run generator/factory_sync.py --check`; the texts name the driver and the four registers.

- [ ] T012 [P] [US4] Write `docs/adr/ADR-0120-register-cells-that-list-ids-merge-as-the-union-of-added-ids.md` (MADR 4.0, `proposed`, refines ADR-0073, context from research R1–R3). Add its row at the end of the index in `docs/adr/README.md`, and add ADR-0120 to ADR-0073's "Refined by"
- [ ] T013 [P] [US4] In `skills/af-code-review/SKILL.md` ("Technical rounds" and "Gotchas"), say that git's own merge is the merge with the register driver, that a register conflict GitHub shows is not a resolved conflict, and that a merge the driver gives needs no round whether the train or a set-up clone made it. The round rule itself is unchanged
- [ ] T014 [P] [US4] In `skills/af-merge/SKILL.md`, name the four `merge=register` files, the dry run's prediction, and its exit 3 on a predicted stop (step 2)
- [ ] T015 [P] [US4] Update `docs/tech.md`: the "Shared registers" section (the ID-list union, ADR-0120), the merge train's row (the prediction, exit 3) and the `update-pr-branch.sh` description
- [ ] T016 [US4] Reword T-108's row in `docs/roadmap.md` to the new scope with the recon's evidence. Edit issue #693's body the same way with `gh issue edit 693 --body-file`
- [ ] T017 [US4] Add `bash scripts/tests/test_merge_pr_dry_run.sh` to the Checks of `AGENTS.md` and to the CI step that runs the train's shell tests in `.github/workflows/ci.yml`
- [ ] T018 [US4] Run `uv run generator/factory_sync.py` and commit the generated skill copies

---

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T019 Run the Checks of `AGENTS.md` that this change touches: `check_doc_ids.py --base origin/develop`, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_sources.py`, the unit tests under `scripts/tests` and `generator/tests`, `test_update_branch.sh`, `test_merge_pr_*.sh`, `check_roadmap` through `check_consistency.py` where offline allows; confirm `stacks/common/stack.yaml` is unchanged, so products get the change through the existing managed copies (FR-012)
- [ ] T020 Walk `quickstart.md` steps 1–5 and record the results in the pull request description

## Dependencies & Execution Order

- T001 first. Phase 3 (T002–T006) and Phase 4 (T007–T011) are independent of each other. T004 and T007 both
  edit `test_update_branch.sh`, so run them one after the other.
- Phase 5 after Phases 3 and 4, because the texts describe the final behaviour. T012–T015 are parallel. T018
  comes after T013–T014.
- Phase 6 last.

## Parallel Example

```text
T002 and T003 (test_merge_registers.py cases, written together) ‖ T008 (new test_merge_pr_dry_run.sh)
T012 ADR ‖ T013 af-code-review ‖ T014 af-merge ‖ T015 docs/tech.md
```

## Implementation Strategy

MVP is Phase 3: the union alone removes the observed register stop. Phase 4 adds the prediction. Phase 5 aligns
the words. All three land in one pull request, as the coordinator decided.
