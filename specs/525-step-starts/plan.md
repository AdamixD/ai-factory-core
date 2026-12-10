# Implementation Plan: Better starts for Spec Kit steps measured from commits, and invoked steps enforced

**Branch**: `feat/525-step-starts` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/525-step-starts/spec.md`

## Summary

The execution record (ADR-0096) moves to version 2: a seventh step `review`, better starts for steps timed
from commits (the previous commit, clamped to the earlier steps), the feature hook as specify's fallback
start, and `af-code-review` recognised by the Claude Code session source. The record's own rules (schema,
versions, validation, which Spec Kit steps were invoked) move into a new standard-library module
`scripts/ci/record_rules.py`, so that CI `Review record` – which runs from a copy of its scripts – can
require a valid record on the full path and fail every Spec Kit step the record does not show as invoked,
unless `review.md` holds the maintainer's override in a `## Spec Kit steps` section. Copilot's unknown steps
give warnings, not failures. `execution_record.py write` names the steps not invoked; `af-pr` stops on them.
The dashboard accepts versions 1 and 2, shows the review row and the new source labels. ADR-0107 and FR-64
(proposed) record the decision; the pull request is breaking for products (`feat!`).

## Technical Context

**Language/Version**: Python 3 (standard library only, as the existing scripts) for the scripts; TypeScript 5 / React 19 for the
dashboard application (text dictionaries only).

**Primary Dependencies**: git; none new.

**Storage**: files: `specs/<feature>/usage.json` (version 2), `specs/<feature>/review.md`.

**Testing**: `python3 -m unittest discover -s scripts/tests`; dashboard `vitest`, `npm run typecheck`,
Playwright e2e with visual baselines (`docs/runbooks/visual-baselines.md`).

**Target Platform**: macOS/Linux developer machines (`af-pr`), GitHub Actions `ubuntu-latest` (CI), products
through sync.

**Project Type**: process tooling (CLI scripts, CI checks) and a static dashboard.

**Performance Goals**: the gate adds one `git show` per spec directory; negligible.

**Constraints**: no session content in the record (ADR-0096 point 6); the check runs from a copy of its
scripts in CI (`review.yml`), so its imports must be copied too; version 1 records stay readable.

**Scale/Scope**: one record per feature; seven steps.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 525, issue #525, roadmap T-82; every Spec Kit step
  invoked as its skill (the gate this item adds will check this very pull request) – pass.
- II (`docs/` living state): `docs/tech.md` (execution record, review gate), `docs/structure.md` (the new
  module), the requirements register (FR-64), the ADR index (ADR-0107) and the roadmap row T-82 change in the
  same pull request – pass.
- III (stable IDs): ADR-0107 and FR-64 allocated by the coordinator – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source, two agents): `skills/af-pr/SKILL.md` is edited at its source and `factory_sync.py`
  regenerates the copies; `review.yml` is edited in `stacks/common/managed/` (ADR-0098); the new module is
  added to `stacks/common/stack.yaml`'s managed list – pass.
- VI (guardrails are checks): the rule is enforced by CI `Review record`, tested in
  `scripts/tests/test_check_review_record.py` and `test_execution_record.py` – pass.
- VII (decisions recorded): ADR-0107 (proposed), FR-64 (proposed); the spec's Clarifications hold the
  grilling and the clarify answer – pass.
- VIII (English, attributed, reviewable): artefacts in English; the Polish dictionary keeps its language;
  commits with `Co-Authored-By` – pass.

Post-design re-check: unchanged (research R1–R9; no violation).

## Project Structure

### Documentation (this feature)

```text
specs/525-step-starts/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── execution-record-v2.md
│   └── step-gate.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/
├── ci/
│   ├── record_rules.py            NEW: the record's schema, versions, validation, invoked/unverified steps
│   └── check_review_record.py     the step gate on the full path (usage.json + ## Spec Kit steps)
├── execution_record.py            version 2 writer: starts, hook, review step; names steps not invoked
├── session_sources/claude_code.py af-code-review → step `review`
├── factory_dashboard.py           reads versions 1 and 2 (seven steps)
└── tests/
    ├── test_record_rules.py       NEW: the gate on US-19's record (fixture) and synthetic records
    ├── test_execution_record.py   starts, hook, review step, version 2, the printed steps
    ├── test_check_review_record.py the gate, overrides, warnings; existing fixtures get a valid record
    ├── test_session_sources.py    the af-code-review step
    └── test_factory_dashboard.py  versions 1 and 2, the review row
stacks/common/
├── stack.yaml                     managed: scripts/ci/record_rules.py
└── managed/review.yml             copies record_rules.py next to the check (→ .github/workflows/review.yml)
dashboard/
├── dashboard.schema.json          usageStep.step gains `review`
├── src/lib/text/en.ts, pl.ts      the review row; "from commits, approximate", "feature hook, approximate",
│                                  "review record, approximate"
├── src/features/delivery/ExecutionPage.tsx  the source labels
├── src/domain/dashboard.ts        the step type
├── src/test/dashboard.fixture.json the review row in the fixture
└── e2e/__screenshots__/           new baselines of the execution card
skills/af-pr/SKILL.md              step 6 stops on steps not invoked; the override
docs/adr/ADR-0107-*.md, docs/adr/README.md, docs/requirements/requirements.md (FR-64), docs/tech.md,
docs/structure.md, docs/roadmap.md (T-82 done)
```

**Structure Decision**: the existing layout; one new module beside the CI checks because CI runs
`check_review_record.py` from a copy and the module must travel with it.

## Complexity Tracking

No violation.
