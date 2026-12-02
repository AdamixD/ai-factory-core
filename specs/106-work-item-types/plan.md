# Implementation Plan: Work item types – epic, user story, bug and task

**Branch**: `feat/106-work-item-types` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

ADR-0040 with ADR-0043 in code and documents, in dependency order: the roadmap format and its
check first (the evals' fixtures depend on them), then the repository state and the router,
then the `gh` stub, the skills and their evals, then the forms, the documents and the change
request. Standard library Python, no new dependency, no new workflow.

## Technical Context

- Python 3 standard library: `scripts/ci/check_roadmap.py` and `scripts/factory_status.py` are
  managed files run with plain `python3` in products.
- `gh` 2.103+: `issue create --type --parent`, `issue edit --type --parent`,
  `issue view --json issueType,parent`, `issue list --json issueType`.
- `uv run generator/factory_sync.py` regenerates the `.claude/` copies of changed skills.
- Evals run in fresh fixture products with the `gh` stub first on `PATH` (subagents), graded by
  the expectations and `calls.log`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| III. Stable identifiers | Pass – `T-<nn>` new and never reused; FR-14 and FR-21 replaced by new rows through a change request, kept until the maintainer accepts it |
| VI. Contracts | Not affected |
| VII. Decisions | Pass – ADR-0040 accepted; ADR-0043 `proposed` in #105, stacked under this branch and merged first; feature details settled in Clarifications |
| VIII. English | Pass; Polish only in eval prompts and fixture data |

## Design

1. **Roadmap format and check.**
   - `skills/af-roadmap/references/roadmap-format.md`: IDs `E<n>`, `US-<nn>`, `T-<nn>` with their
     issue types; Now starts with the current epic's row; epic state rule; P2 and P3 as
     `T-<nn>` items; the example updated.
   - `scripts/ci/check_roadmap.py`: `ITEM_ID` accepts `T-\d{2,}`; new rule 8 (exactly one
     `E<n>` row in Now when it holds items) and rule 9 (epic state agrees with its items:
     `done` ⇔ all items `done`; `in-progress` when some item is `in-progress` or `done` and
     not all are `done`; `planned`/`ready` only when no item has started), rule 10 (an optional
     `## Done` after Later holds only `done` and `dropped` rows of finished epics). Helper
     `current_epic(items)` returns Now's epic row for `factory_status.py`.
   - Tests in `scripts/tests/test_check_roadmap.py` (new cases).
2. **Repository state** (`scripts/factory_status.py`, schema 1, additive):
   - `roadmap.ready` skips `E<n>` rows; `roadmap.epic` = `{id, issue, state}` of Now's epic
     row or `null`.
   - `read_github`: `issue list --state open --json number,issueType` once; `open_issues`
     stays the count, `open_bugs` counts type Bug. With a branch issue,
     `issue view <n> --json issueType,parent`.
   - Gates (step `pr`): `issue-type-mismatch` when the issue has a type not allowed for the
     branch type (`feat` → User Story, Task; `fix`, `hotfix` → Bug; `docs`, `chore`,
     `refactor`, `spike` → Task); `issue-parent-mismatch` in a product when the branch issue
     is a Now item, Now's epic has an issue, and the branch issue's parent is another issue
     or none. No type → no gate. The mapping is one function (`ALLOWED_TYPES`) so that the
     later CI check (F1.20) imports it.
   - `skills/af-factory/references/status.md` (fields, gates) and `paths.md`/`SKILL.md`
     (name open bugs with the next work; an epic is never the next work).
   - `start_work`: a ready task at stage P2 (the acceptance) names `af-prototype`, not
     `af-grilling`; a failed `gh issue view` sets `reason` while GitHub stays available.
   - Tests in `scripts/tests/test_factory_status.py`.
3. **`gh` stub** (`skills/af-roadmap/evals/fixture/gh_stub.py`): `--type` and `--parent` on
   `issue create` (stored as `issueType: {name}` and `parent: {number}`), refusal of a type not
   in `state["issue_types"]` (default Task, Bug, User Story, Epic) with GitHub's message,
   `issue edit <n> --type/--parent/--remove-type/--remove-parent`, `issueType` and `parent`
   fields for `issue list|view --json`.
4. **Fixtures** (`skills/af-roadmap/evals/fixture/fixture.py`): the roadmaps of states `p1`…`p3`
   and `service-p3` get the current epic's row in Now and the P2/P3 epics' tasks; seeded
   issues get types; a state option for an owner without Epic (`issue_types` without Epic)
   used by one eval. The `af-factory` fixture reuses it.
5. **Skills**:
   - `af-roadmap`: step 3 (epic row and its state, P2/P3 as `T-<nn>`), step 4 (one proposal:
     epic and items, `--type`, `--parent`, fallback, declined epic), "roadmap wins" (correct
     an issue's type or parent with `gh issue edit`).
   - `af-triage`: FR or NFR; issue type Bug without parent; requirements change as Task or
     `gh issue edit <n> --type Task`; an issue without a roadmap ID keeps its usual title in
     the fallback (R3-1 of #105).
   - `af-requirements` step 8: a Task issue for P0 work.
   - `af-prototype`: the acceptance gate is stage P2 with the epic's acceptance task in
     Now (FR-004); its pull request uses that task's issue. Found by the eval
     `pl-p2-epic-tasks`.
   - `af-factory`: open bugs named; epic never the next work; the two gates.
   - `factory sync` for the generated copies.
6. **Evals**: update `en-issues-after-yes` (types and parent) and triage expectations
   (`--type Bug`); new `pl-p2-epic-tasks` (af-roadmap: move to P2, epic and `T-` item, owner
   without Epic → fallback), `en-defect-nfr` (af-triage: English label under NFR-01), and
   `en-open-bugs` (af-factory: open Bug issues named, epic not offered). Run every eval of the
   three skills; results in `evals-results.md`.
7. **Forms**: `.github/ISSUE_TEMPLATE/{user-story,bug,task}.yml` and `config.yml` in core and
   `stacks/common/template/.github/ISSUE_TEMPLATE/`; the init smoke checks they arrive.
8. **Documents**: GLOSSARY (epic, user story, bug, task, defect), core and template
   `AGENTS.md` (every issue has a type; fallback), core `docs/roadmap.md` (a summary without
   `T-<nn>`), `docs/runbooks/issue-types.md` (setup commands), `docs/tech.md` where it lists
   the state fields; change request with the new FR rows replacing FR-14 and FR-21
   (`af-requirements`).

## Risks

- Product roadmaps written before this change fail the new rule 8 when Now has items. No
  product has a roadmap yet (the pilot starts after this feature), so no migration.
- The forms' `type:` may be ignored in a user account's repository; tested after the merge,
  fallback in ADR-0043.
- `gh issue list --json issueType` on an older `gh` fails: `read_github` then reports
  `open_bugs: null` and keeps the other fields.
