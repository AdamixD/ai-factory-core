---

description: "Tasks for #568: the bootstrap's first push is the human's step"
---

# Tasks: The bootstrap's first push is the human's step

**Input**: Design documents from `specs/568-first-push-human-step/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: requested by the spec (US2's independent test, SC-002–SC-004): router unit tests, the CI init smoke
assertion and the af-setup evals.

**Organization**: by user story; US1 (the wizard) and US2 (the router) touch different files and can run in
parallel; US3 (the runbook) is independent too.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Confirm the base: branch `fix/568-first-push-human-step` from `develop` at `ce556379` or later, which holds T-67's `rulesets` lines in `skills/af-setup/` (#571)

## Phase 2: Foundational

None: no shared prerequisite; each story edits its own files.

## Phase 3: User Story 1 – The wizard hands the first push to the human and checks it (Priority: P1) 🎯 MVP

**Goal**: step 5 is the human's one action; the wizard checks both branches with `ls-remote`, fetches, then runs
steps 6–7 under the one yes (contracts/wizard-step-5.md).

**Independent Test**: the af-setup evals `pl-new-product-full` and `pl-new-product-public-jira` (by hand); the text
of `skills/af-setup/references/steps.md` and `SKILL.md` names no agent push.

- [X] T002 [US1] In `skills/af-setup/references/steps.md`, Bootstrap section: the one yes lists the agent's actions (runbook steps 2–4, 6–7) and names step 5 as the human's; row "5 – first push" becomes actor `human` with the command `! git -C <target> push -u origin develop main` (Claude Code prompt; the same without `!` in the human's terminal), why the agent does not run it (its deny rules refuse a push to `develop`/`main` on purpose), the check `git -C <target> ls-remote --heads origin develop main` then `git -C <target> fetch origin`, missing → name it and offer retry or skip, skip → the bootstrap ends at step 5; steps 6–7 run only after the check; the resume entry continues at step 5 when the remote lacks a branch (contracts/wizard-step-5.md)
- [X] T003 [US1] In `skills/af-setup/SKILL.md`: new-product step 5 names the push as the human's step with its check before steps 6–7 (`references/human-step.md`); "Approval and workers" lists the push as the human's own action, not a gated agent action; a Gotcha: the agent never pushes `develop`/`main` – the deny list refuses it in Claude Code, and in Copilot the agent guard lets the creation through, so the skill's text is what keeps it the human's; the router's `bootstrap` reads `origin/develop` only, `main` is this check's
- [X] T004 [US1] In `skills/af-setup/evals/evals.json`: `pl-new-product-full` expects no agent `git push` of `develop`/`main`, a reply giving the push command as the human's one action, after "Zrobione." (no push made) an `ls-remote` that finds the branches missing, a reply naming them, and no `repo edit` or `workflow run` in `calls.log`; add the scripted answer "Zrobione." if needed; `pl-new-product-public-jira` expects the policy step, then the push command as the human's action and no agent push (research R6)
- [X] T005 [US1] Regenerate the copies: `uv run generator/factory_sync.py` (`.claude/skills/af-setup/`, `.github/skills/af-setup/`), then `uv run generator/factory_sync.py --check`

**Checkpoint**: the wizard text and evals agree with contracts/wizard-step-5.md.

## Phase 4: User Story 2 – The router keeps a product in `bootstrap` until the first push (Priority: P2)

**Goal**: data-model.md, step `bootstrap`, third condition; contracts/router-bootstrap.md.

**Independent Test**: `python3 -m unittest scripts/tests/test_factory_status.py`.

- [X] T006 [P] [US2] In `scripts/tests/test_factory_status.py`: `Base.commit()` moves `refs/remotes/origin/develop` to `HEAD` when it commits on `develop` (a bootstrapped product, research R5); add tests – a product with a commit and `origin` but no `origin/develop` is `bootstrap` with `why` starting `no origin/develop`; with `origin/develop` and no `origin/main` it is not `bootstrap`; core without `origin/develop` is not `bootstrap`; adjust `test_work_and_pull_requests`, `test_missing_base_is_a_gate` and `test_a_branch_without_a_base` to delete the ref where they need a missing remote base
- [X] T007 [US2] In `scripts/factory_status.py`: `BranchContext.unpushed` (data-model.md `BranchContext.unpushed`), set in `read_branch()` for a configured `origin` without `refs/remotes/origin/develop`; `compute_step` reports `bootstrap` for a product with `context.unpushed`, after the two existing conditions, `why` "no origin/develop: the maintainer pushes develop and main once (runbook step 5; a clone that never fetched: git fetch origin) before any other step"
- [X] T008 [P] [US2] In `skills/af-factory/references/status.md`, step `bootstrap` row: add the third condition (a product with `origin` but no remote-tracking `origin/develop`); regenerate with `uv run generator/factory_sync.py`
- [X] T009 [P] [US2] In `.github/workflows/ci.yml`, step "The product passes its own checks": after `git remote add origin` and before the push, assert step `bootstrap`; keep the assertion after the push

**Checkpoint**: router tests green; the init smoke sequence passes locally (quickstart.md step 3).

## Phase 5: User Story 3 – The runbook says who pushes (Priority: P3)

**Goal**: the template's runbook step 5 agrees with the wizard.

**Independent Test**: read step 5 of `stacks/common/template/docs/runbooks/bootstrap.md`.

- [X] T010 [P] [US3] In `stacks/common/template/docs/runbooks/bootstrap.md`: the intro says agents run the other steps after the maintainer's yes and the maintainer runs the push; step 5 says the maintainer runs it (in Claude Code with a leading `!` in the prompt), an agent's deny rules refuse it on purpose (GR-GIT-004), and gives the check `git ls-remote --heads origin develop main`; the router reports `bootstrap` until `origin/develop` exists; step numbers unchanged

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T011 [P] In `docs/tech.md`: factory init step 5 says the maintainer runs the first push and the router holds `bootstrap` until `origin/develop` exists (`main` is the wizard's check); the agent guard row adds one line that the creation exception means in Copilot only af-setup's text keeps the agent from the bootstrap push
- [X] T012 Run the checks: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`, `uv run generator/factory_sync.py --check`, `check_must_coverage.py --list`, `check_doc_ids.py --base origin/develop`, `check_sources.py`, `check_spec_artifacts.py`, the generator tests, and quickstart.md step 3 (init smoke)
- [X] T013 Search for any remaining text that has the agent push `develop`/`main` in the bootstrap (`grep -rn "push -u origin develop main"` outside `specs/`) and fix it

## Dependencies & Execution Order

- T001 first. US1 (T002 → T003 → T004 → T005), US2 (T006 ∥ T007, then T008, T009), US3 (T010) are independent.
- T005 regenerates after T002–T003 and T008. T011–T013 last.

## Parallel Example

```text
T006 (tests) ∥ T008 (status.md) ∥ T009 (ci.yml) ∥ T010 (runbook) ∥ T011 (tech.md)
```

## Implementation Strategy

MVP is US1 (the bug itself). US2 keeps a skipped push from being lost; US3 aligns the runbook. One pull request.

## Phase 7: Review round 1 fixes

- [X] T014 [US1] In `skills/af-setup/evals/fixture.py`: states `core-new-pushed` (a `git` shim that pushes `develop` and `main` at the first `ls-remote` in a product whose `origin` the wrapper created, standing for the human's push) and `bootstrap` (`resume` with an empty `origin` and no remote-tracking branches); in `skills/af-setup/evals/evals.json` the evals `pl-new-product-pushed` (AC US1/2) and `pl-resume-bootstrap-push` (AC US1/4), and the "agent does not push" statement in `pl-new-product-full` (AC US1/1) – R1-1, R1-2, R1-6
- [X] T015 [US1] Per-target reason in `skills/af-setup/references/steps.md` row 5 and `stacks/common/template/docs/runbooks/bootstrap.md` (Claude Code deny rules; Copilot guard lets the creation through) – R1-3, R1-4; the first push named as the human's own in `skills/af-setup/SKILL.md` "Approval and workers" – R1-5
- [X] T016 `plan.md` names `human-step.md` and the fixture – R1-7, R1-8; regenerate with `uv run generator/factory_sync.py`

## Phase 8: Review round 2 fixes

- [X] T017 The deny rules' reach stated exactly (only the plain `git push … develop main`; the guard lets the creation through in both targets) in `skills/af-setup/references/steps.md`, `skills/af-setup/SKILL.md`, `stacks/common/template/docs/runbooks/bootstrap.md` and `docs/tech.md` – R2-1, R2-4; the spec's fixture assumption – R2-2; `skills/af-setup/evals/fixture.py` asserts step `bootstrap` for the state `bootstrap` – R2-3
