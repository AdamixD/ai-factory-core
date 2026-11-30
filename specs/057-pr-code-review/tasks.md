# Tasks: Pull request and code review skills with the `af-reviewer` agent

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Tests**: included where the plan names them (checks, generator, squash body);
skills are tested by evals.

## Phase 1: Foundation (blocks the user stories)

- [x] T001 Add file class `data` to `FILE_CLASSES` in `generator/factory/policies.py` and `data` globs to `stacks/common/stack.yaml` (FR-010)
- [x] T002 Render `.factory/file-classes.json` in `generator/factory/targets/claude.py` (render + existing) (plan §4)
- [x] T003 [P] Generator tests: class `data` in `stack.yaml` and `applies-to`, `.factory/file-classes.json` for core and for a react product, `--check` drift, in `generator/tests/`

## Phase 2: User Story 1 – review before a pull request (P1)

- [ ] T004 [US1] Write `skills/af-code-review/SKILL.md` (range, inputs, axes, run, merge, record, fix loop, severity, finding format) (FR-001..005)
- [ ] T005 [P] [US1] Write `skills/af-code-review/references/axis-spec.md`, `axis-standards.md`, `axis-contract.md`, `axis-data.md`, `review-record.md`
- [ ] T006 [US1] Write `agents/af-reviewer.md` (tools, skills, read-only and independence rules) (FR-003, FR-009)
- [ ] T007 [US1] Write `skills/af-code-review/evals/fixture.py` (states `defects`, `clean`, `lean` on top of the af-roadmap fixture) and `evals/evals.json` (EN/PL defects, clean, lean, independence) (FR-012)

## Phase 3: User Story 2 – pull request (P1)

- [ ] T008 [US2] Write `skills/af-pr/SKILL.md` (path, review gate, title, description, checks, approval, push and create, next step) (FR-006..008)
- [ ] T009 [US2] Write `skills/af-pr/evals/evals.json` using the af-code-review fixture (FR-012)

## Phase 4: User Story 3 – lean record in git history and the review record check (P2)

- [ ] T010 [P] [US3] Write `scripts/squash_body.py` and `scripts/tests/test_squash_body.py` (FR-011)
- [ ] T011 [US3] Use the squash body in `scripts/merge-pr.sh` (squash merges only) (FR-011)
- [ ] T012 [P] Write `scripts/ci/check_review_record.py` and `scripts/tests/test_check_review_record.py` (FR-014)
- [ ] T013 Add job `Review record` to `.github/workflows/ci.yml` and `stacks/common/managed/ci.yml`; add `check_review_record.py` and `squash_body.py` to the common `managed:` list (FR-014, plan decision 1)

## Phase 5: User Story 4 – generation and docs (P2)

- [ ] T014 [US4] Run `uv run generator/factory_sync.py`; commit the generated `.claude/skills/af-code-review/`, `.claude/skills/af-pr/`, `.claude/agents/af-reviewer.md`, `.factory/file-classes.json`
- [ ] T015 Docs: FR-19 in `docs/requirements/requirements.md`, ADR-0030 + index row, `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, `docs/GLOSSARY.md`, `stacks/common/template/AGENTS.md` (FR-013)
- [ ] T016 Extend the Init smoke step in `.github/workflows/ci.yml`: the product has `af-reviewer`, both skills and `.factory/file-classes.json` with class `data`

## Phase 6: Verification

- [ ] T017 Run every check in `AGENTS.md`, the template smoke and Init smoke locally
- [ ] T018 Confirm `af-reviewer` loads and runs in Claude Code (ADR-0029 confirmation); note the version and result in `evals-results.md`
- [ ] T019 Run the evals of both skills by hand; record case, language, model and pass/fail in `specs/057-pr-code-review/evals-results.md`
- [ ] T020 Review this branch with `af-code-review`; record the rounds in `specs/057-pr-code-review/review.md`; fix P0/P1 findings
- [ ] T021 Run `check_review_record.py` against `origin/develop` on this branch

## Dependencies

T001 → T002 → T003; T004 → T005, T006, T007; T004 → T008 → T009; T012 → T013;
T010 → T011; T001..T013 → T014 → T016 → T017; T014 → T018; T007, T009 → T019;
everything → T020 → T021.
