# Implementation Plan: Jira In Progress from the GitHub claim, tracker-sync on events

**Branch**: `feat/593-jira-claim-in-progress` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/593-jira-claim-in-progress/spec.md`

## Summary

A claimed issue (an assignee) is In Progress in Jira, and the bot runs on issue and pull-request events
(ADR-0109, FR-65, CR-027). The bot's state rule gains the claim (D1); the branch-creating script of the
core Spec Kit extension claims the issue (D2); a withdrawal removes the claim (D3); the managed workflow
runs `project` on `issues` events and, through a relay job without secrets that reads `develop`'s
profile, dispatches `project` on `develop` for `pull_request` events (D4); the router's `feat/` gate
reads `develop`'s roadmap (D5); `check_consistency.py` reports `stale-claim` as a warning (D6); docs and
skills follow (D7). Decisions D1–D8 are in [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.12 (standard library only for every managed script), Bash, GitHub Actions YAML

**Primary Dependencies**: `gh` (GitHub CLI) for the claim, the withdrawal and the consistency check; Spec Kit 1.5.0 (pinned) to reinstall the extension

**Storage**: N/A (the bot's register in Jira is unchanged)

**Testing**: `unittest` with the fake Jira (`scripts/tests/fake_jira.py`, contract-checked), the fake GitHub (`scripts/tests/fake_github.py`), throwaway git repositories, stub `gh` on `PATH`; Bash test scripts

**Target Platform**: GitHub Actions `ubuntu-latest`, macOS and Linux developer machines

**Project Type**: process tooling (CLI scripts, a managed workflow, Spec Kit extension, skills)

**Performance Goals**: an event's projection starts within a minute of the event; `check_consistency.py` adds GitHub calls only when an open issue is assigned (one events page per candidate)

**Constraints**: the Jira token never reaches a run of a pull request's code; one bot run writes at a time; the branch-creating script never fails because GitHub is unreachable; `factory_status.py` is shared with other work (edits stay inside the gate)

**Scale/Scope**: core has ~600 issues and pull requests; a handful of claims at a time

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Status |
|---|---|---|
| I. Spec-Driven | full path, every step invoked as a skill; spec directory with spec, plan, tasks | pass |
| II. Specs history, `docs/` living | `docs/tech.md`, the runbook, `AGENTS.md` and the skills change in this pull request | pass |
| III. Stable IDs | cites FR-65, CR-027, ADR-0109; no new ID | pass |
| IV. No fork of Spec Kit | the extension changes in `speckit/extensions/ai-factory/` and is reinstalled with the pinned Spec Kit; nothing in `.specify/` edited by hand | pass |
| V. One source, two agents | skills and agents edited in `skills/` and `agents/`; generated copies by `factory sync` | pass |
| VI. Guardrails are checks | no new `MUST` rule; the relay's no-secret property is tested | pass |
| VII. Decisions recorded | ADR-0109 (proposed) holds the decision; status untouched | pass |
| VIII. English, attributed | artefacts in English; commits `feat: #593 …` with `Co-Authored-By` | pass |
| Branching and Delivery | branch `feat/593-…` from `develop`; managed files reach products by sync, not breaking (ADR-0074) | pass |

Re-check after Phase 1: unchanged, pass.

## Project Structure

### Documentation (this feature)

```text
specs/593-jira-claim-in-progress/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── create-feature-branch-claim.md
│   ├── tracker-sync-workflow.md
│   └── check-consistency-warnings.md
├── checklists/requirements.md
├── tasks.md          # /speckit-tasks
└── review.md         # af-code-review
```

### Source Code (repository root)

```text
scripts/tracker_sync.py                         # D1: the claim in of_issue
scripts/tests/test_tracker_sync_projection.py   # D1 tests (class Claims)
stacks/common/managed/tracker-sync.yml          # D4: triggers, relay, job-level concurrency
.github/workflows/tracker-sync.yml              # generated copy (factory sync)
scripts/tests/test_tracker_sync_workflow.py     # D4 tests
speckit/extensions/ai-factory/extension.yml     # D2: version 0.2.0
speckit/extensions/ai-factory/commands/speckit.ai-factory.feature.md   # D2: the claim in the command text
speckit/extensions/ai-factory/scripts/bash/create-feature-branch.sh    # D2: the claim
.specify/extensions/ai-factory/, .claude/skills/speckit-ai-factory-feature/,
.github/skills/speckit-ai-factory-feature/      # reinstalled with the pinned Spec Kit
scripts/tests/test_create_feature_branch.sh     # D2 tests (stub gh)
scripts/withdraw.py, scripts/tests/test_withdraw.py                     # D3
scripts/factory_status.py, scripts/tests/test_factory_status.py         # D5 (the gate only)
scripts/ci/check_consistency.py, scripts/tests/test_check_consistency.py   # D6
docs/tech.md, docs/runbooks/jira-overlay.md, AGENTS.md,
stacks/common/template/AGENTS.md, agents/af-worker.md,
skills/af-orchestrate/SKILL.md, skills/af-handoff/SKILL.md,
skills/af-factory/references/withdrawal.md, skills/af-roadmap/SKILL.md  # D7
docs/roadmap.md                                 # US-54 → done (af-roadmap)
docs/architecture.md, docs/GLOSSARY.md ("claim"),
skills/af-factory/references/status.md          # the gate not-in-roadmap reads develop
speckit/bundles/{ai-factory,ai-factory-react,ai-factory-fastapi}/bundle.yml,
.specify/bundle-records.json                    # the bundles pin the extension 0.2.0 (reinstalled)
skills/af-orchestrate/evals/evals.json,
scripts/tests/test_claim_rules.py               # a pause keeps the claim, an abandonment removes it (AC US2/5)
```

**Structure Decision**: the existing layout of core; no new module. Managed files stay where the
common layer's `managed:` list names them.

## Risks

- A product whose default branch is neither `develop` nor `main`: `issues` runs start there and the
  Environment refuses them (a visible failed run, no write). Documented in the runbook.
- Event bursts: GitHub keeps one pending run per concurrency group; the last pending run computes the
  current state, so nothing is lost.
- `gh workflow run` before the workflow exists on `develop` answers 404: the relay fails visibly; the
  hourly `full` covers.

## Complexity Tracking

No violations.
