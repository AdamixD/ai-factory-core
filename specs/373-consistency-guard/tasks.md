# Tasks: Consistency guard

**Input**: [spec.md](spec.md), [plan.md](plan.md)
**Tests**: requested (every guard is a check; the acceptance scenarios are its tests).

## Phase 1: Setup

- [x] T001 Get the IDs of the new FRs, CR and ADR (ADR-0069): ADR-0076, FR-47, FR-48 and CR-014 from `scripts/next_id.py`, reported to the coordinator

## Phase 2: Foundational

- [x] T002 Add `closing_issues(body)` to `scripts/ci/check_roadmap.py` (GitHub's closing keywords, `#N` only), used by US1 and the release

## Phase 3: User Story 1 – a pull request that finishes an item leaves no stale row or status (P1)

**Independent test**: `python3 -m unittest scripts/tests/test_check_roadmap.py`

- [x] T003 [US1] Tests for the pull request rule and the requirement status rule in `scripts/tests/test_check_roadmap.py` (US1 scenarios 1–6, push and non-work branches skipped)
- [x] T004 [US1] Rule 12 `check_pull_request` and rule 13 `check_statuses`, CLI `--head-branch` and `PR_BODY`, docstring in `scripts/ci/check_roadmap.py`
- [x] T005 [P] [US1] Job `Roadmap` passes `PR_BODY` and `HEAD_REF` in `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`

## Phase 4: User Story 2 – no review finding disappears without an issue (P1)

**Independent test**: `python3 -m unittest scripts/tests/test_check_review_record.py`

- [x] T006 [US2] Tests: an open P3 in the last round fails, a deferred P3 in a narrow round passes, an earlier round's P3 is not refused, in `scripts/tests/test_check_review_record.py`
- [x] T007 [US2] The last round holds no open finding; the narrow-round P3 rule drops `open`, in `scripts/ci/check_review_record.py` (docstring and messages)
- [x] T008 [P] [US2] Drop "a P3 may stay open" from `skills/af-pr/SKILL.md`, `skills/af-code-review/SKILL.md` and `skills/af-code-review/references/review-record.md`; P3 go into the deferred-findings issue with P2

## Phase 5: User Story 3 – one command shows every drift (P1)

**Independent test**: `python3 -m unittest scripts/tests/test_check_consistency.py scripts/tests/test_factory_status.py`

- [x] T009 [US3] Tests for `find_drift` (each kind, parking, the release window, no issue types) and the CLI with a fake `gh` (exit 0, 1, 2) in `scripts/tests/test_check_consistency.py`
- [x] T010 [US3] `scripts/ci/check_consistency.py`: facts from the repository and GitHub, `find_drift`, CLI, `Unavailable`
- [x] T011 [US3] Tests for the router's `consistency` gate (drift, none, GitHub unavailable) in `scripts/tests/test_factory_status.py`
- [x] T012 [US3] `read_github` reads the consistency facts and `compute_gates` adds gate `consistency` (blocks `stage`) in `scripts/factory_status.py`; document the field and the gate in `skills/af-factory/references/status.md`

## Phase 6: User Story 4 – the release is refused while the plan is behind, and closes its issues (P2)

**Independent test**: `python3 -m unittest scripts/tests/test_release.py`

- [x] T013 [US4] Tests: prepare refuses (no row, closed issue, unfinished epic item on minor, drift) and leaves no branch; writes the release row on patch and the epic row on minor; publish closes the issues, in `scripts/tests/test_release.py`
- [x] T014 [US4] Prepare's gate and row writes, publish's closes, docstring, in `scripts/release.py`
- [x] T015 [P] [US4] `docs/runbooks/release.md` (Before, step 1, step 3) and `skills/af-roadmap/SKILL.md` (prepare writes two rows; `done` in the pull request that closes the item)

## Phase 7: User Story 5 – a branch of the wrong type never reaches the remote (P2)

**Independent test**: `bash scripts/tests/test_pre_push.sh && python3 -m unittest scripts/tests/test_check_issue_type.py`

- [x] T016 [US5] Tests for `--warn-unavailable` in `scripts/tests/test_check_issue_type.py` and for the hook (wrong type refused, right type passes, gh failure warns, existing remote branch not checked) in `scripts/tests/test_pre_push.sh`
- [x] T017 [US5] `--warn-unavailable` in `scripts/ci/check_issue_type.py`; the new-branch check in `scripts/hooks/pre-push`

## Phase 8: User Story 6 – merged work leaves no branches or worktrees behind (P3)

**Independent test**: `python3 -m unittest scripts/tests/test_clean_merged.py`

- [x] T018 [US6] Tests: candidates, kept reasons (changes, local commits, no pull request, current, protected), dry run, `--yes`, in `scripts/tests/test_clean_merged.py`
- [x] T019 [US6] `scripts/clean_merged.py`
- [x] T020 [P] [US6] `skills/af-merge/SKILL.md` step 5 offers the clean-up; `stacks/common/template/docs/runbooks/bootstrap.md` turns on the repository setting

## Phase 9: Polish and cross-cutting

- [x] T021 Managed list: `scripts/ci/check_consistency.py` and `scripts/clean_merged.py` in `stacks/common/stack.yaml`; init smoke paths in `.github/workflows/ci.yml` if it lists managed files
- [x] T022 Records: the new FR and the row replacing FR-46 (`proposed`) in `docs/requirements/requirements.md`, the CR in `docs/requirements/changes.md`, FR-31 `implemented`, the ADR in `docs/adr/` and its index row (af-requirements, af-adr)
- [x] T023 Roadmap: T-41 `done` with the new FR and the ADR in Notes, in `docs/roadmap.md`
- [x] T024 [P] `docs/tech.md` (checks, router, release, hook, clean-up) and `AGENTS.md` Checks
- [x] T025 Run `uv run generator/factory_sync.py` and every check of `AGENTS.md` (gitleaks test only where installed), the init smoke and the template smoke
- [x] T027 [US1] Rule 12 again on an edited description: `--only-closing` in `scripts/ci/check_roadmap.py`, a step in job `Review record` of `.github/workflows/review.yml` and `stacks/common/managed/review.yml`, and its tests (review R1-6)
- [x] T026 Run the consistency check against core's GitHub and record the result in `specs/373-consistency-guard/plan.md` (SC-001)

## Dependencies

- T001 before T022–T023. T002 before T004 and T014.
- US1, US2, US5 and US6 are independent; US4 needs US3's `check_consistency.py` (T010).
- Phase 9 after all stories.

## Parallel examples

- After T002: T003–T005 (US1), T006–T008 (US2), T016–T017 (US5) and T018–T020 (US6) touch
  disjoint files.

## Implementation strategy

MVP: US1 and US2 (the per pull request guards in CI). Then US3 and US4 (GitHub-wide), then US5
and US6. One pull request holds all of them (one issue, one breaking note for products).
