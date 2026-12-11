# Tasks: Consistent pull request titles

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Tests**: requested (spec SC-002, SC-003): red cases first in `scripts/tests/test_check_commits.sh`
and `scripts/tests/test_process_rules.py`.

## Phase 1: Foundational (the one definition)

- [x] T001 Add `TITLE_TYPES`, `RELEASE_SCOPE`, `RELEASE_BRANCH`, `is_release_head` and `title_problems` to `scripts/ci/process_rules.py` (plan, "process_rules.py"); describe them in its docstring
- [x] T002 [P] Pin the table in `scripts/tests/test_process_rules.py`: every `BRANCH_TYPES` entry and `develop` has allowed types, each allowed type is a Conventional Commits type, `RELEASE_BRANCH` matches the branch `scripts/release.py prepare` builds and not `chore/12-x`

## Phase 2: User Story 1 – A title's type agrees with its branch (P1)

**Independent test**: `bash scripts/tests/test_check_commits.sh` with a case per allowed pair and a forbidden pair per branch type.

- [x] T003 [US1] Red: add the pairing cases (every allowed pair of spec FR-001, a forbidden pair per branch type, `perf` on `refactor/`, `hotfix/` with `fix`, head `develop` with `feat`, an invalid branch adds no pairing error, the message names the branch type and its allowed types and cites GR-GIT-001) to `scripts/tests/test_check_commits.sh`
- [x] T004 [US1] Implement `check_title` in `scripts/ci/check_commits.py`: parse type, scope and description, apply `process_rules.title_problems` when `--head-branch` is a valid head; update the docstring and the fix hint
- [x] T005 [US1] Pass the head branch to the title step and fold the branch step into it in `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`

## Phase 3: User Story 2 – A scope means a release (P1)

**Independent test**: scoped and unscoped titles on release and non-release heads.

- [x] T006 [US2] Red: add the scope cases (`fix(fastapi)` on `fix/`, `chore(release)` on `chore/409-release-v0.3.4` and on `develop`, `chore` without the scope on both, `chore(release)` on `chore/30-ci-cache`, `chore(release)` without `--head-branch` passes, `fix(ci)` without `--head-branch` fails) to `scripts/tests/test_check_commits.sh`; keep the commit-range cases with scopes passing (spec FR-004)
- [x] T007 [US2] Make the scope rule pass in `scripts/ci/process_rules.py` / `scripts/ci/check_commits.py` (T001, T004)

## Phase 4: User Story 3 – A short title, written for the change (P2)

**Independent test**: descriptions of 70 and 71 characters.

- [x] T008 [US3] Red: add the length cases (70 characters: no warning; 71: one `::warning::` with the length and the limit, exit 0; a multibyte description counts characters) to `scripts/tests/test_check_commits.sh`
- [x] T009 [US3] Implement the warning (`TITLE_DESCRIPTION_LIMIT = 70`) in `scripts/ci/check_commits.py`
- [x] T010 [US3] Rewrite step 3 (Title) and the gotcha on the title in `skills/af-pr/SKILL.md`: the type from the branch by the pairs, the description from the branch slug and the change, never the issue title, at most 70 characters, a scope only on release heads; add the assertion "the title is not the issue title" to `skills/af-pr/evals/evals.json`; regenerate with `uv run generator/factory_sync.py`

## Phase 5: User Story 4 – Products get the same check (P2)

**Independent test**: the init smoke's product runs the title step with `--head-branch`.

- [x] T011 [US4] Check that `stacks/common/managed/ci.yml` (T005) and the managed copies of `check_commits.py` and `process_rules.py` reach a product: run the init smoke of `AGENTS.md` and add product-side title cases to the smoke in `.github/workflows/ci.yml`; update `stacks/common/template/AGENTS.md`, `stacks/common/template/docs/tech.md` (if it describes the title) and `stacks/common/template/.github/pull_request_template.md` (title comment)

## Phase 6: Records and docs

- [x] T012 [P] Amend GR-GIT-001 in `policies/git/POLICY.md` (pairs, scope rule, warning, examples; version 0.4.0) and regenerate `.claude/rules/af-git.md`
- [x] T013 [P] Replace NFR-07 with NFR-13 in `docs/requirements/requirements.md` (NFR-07 `deprecated (→ NFR-13)`, NFR-13 `implemented`, Source CR-016) and add CR-016 to `docs/requirements/changes.md` (`accepted` on the maintainer's instruction, spec Clarifications); move the NFR-07 citations outside `docs/` and `specs/` to NFR-13
- [x] T014 [P] Update `docs/tech.md` (Commit messages), `.github/pull_request_template.md` and `AGENTS.md` (the title line)
- [x] T015 Set T-44's row in `docs/roadmap.md`: state `done`, NFR-13 and CR-016 in Notes (the Requirements column takes FRs only), the merge note left to the train

## Phase 7: Polish

- [x] T016 Replay the 182 merged titles with their heads (spec SC-001) and record the result for the review – 2026-12-09: 182 titles, 6 fail (#405, #401, #399, #384 `fix(fastapi)`, #371 `feat(fastapi)!`, #215 `chore: #192 release v0.1.0` on head `develop`), 21 warn
- [x] T017 Run the checks of `AGENTS.md` (unit tests, bash tests, `factory_sync.py --check`, `check_doc_ids.py`, `check_must_coverage.py --list`, `check_sources.py`, the init smoke, `check_consistency.py`)

## Dependencies

T001 → T003–T009; T004 → T007, T009; T005 → T011; T010 after T004 (the af-pr wording follows the check); T012–T015 independent of the code; T016–T017 last.

## Implementation strategy

US1 and US2 together are the MVP (one check, both P1); US3's warning and `af-pr`, then the
product wiring and records, land in the same pull request.
