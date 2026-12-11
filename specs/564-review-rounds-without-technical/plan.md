# Implementation Plan: Delivery's mean review rounds without technical rounds

**Branch**: `fix/564-review-rounds-without-technical` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/564-review-rounds-without-technical/spec.md`

## Summary

On the record path, `review_of_fact` in `scripts/factory_dashboard.py` sets a merged pull request's
`review.last.round` to the heading number of the last round of `review.md`, and `delivery_window`
sums it into `review.rounds.total`; Delivery's merged pull request list shows the same value. The
fix counts review rounds with the review record check's own rule – `check_review_record.counts`,
already imported as `review_rules` – so technical rounds (ADR-0071) are not counted, while every
round of `review.rounds` keeps its heading number for the execution card. The lean line, the
review comment fallback and the first-round pass are unchanged. `docs/tech.md` and the contract's
description of `last.round` say what the number counts (FR-37, FR-48, ADR-0071, ADR-0097).

## Technical Context

**Language/Version**: Python 3.12+ (standard library only), the dashboard generator
`scripts/factory_dashboard.py`; JSON Schema 2020-12 for the contract

**Primary Dependencies**: `scripts/ci/check_review_record.py` (`rounds`, `counts`, `Round.technical`)

**Storage**: files – `specs/<feature>/review.md` read from the working tree of `develop`

**Testing**: `unittest` – `scripts/tests/test_factory_dashboard.py` (`Delivery`)

**Target Platform**: the local dashboard and the CI snapshot (ADR-0062, ADR-0097)

**Project Type**: CLI tool writing a JSON contract read by the React dashboard

**Performance Goals**: none new: the record is already read once per merged pull request

**Constraints**: one definition of a technical round (FR-002); no contract shape change (no new
field, no `schema` bump); no visual change

**Scale/Scope**: one function, one schema description, one docs paragraph, two tests

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Spec-driven | full path: issue #564, branch `fix/564-…`, spec directory with spec, plan, tasks | pass |
| II. `docs/` living state | `docs/tech.md` Delivery paragraph updated in the same pull request; spec 237 untouched | pass |
| III. Stable IDs | no new ID; cites FR-37, FR-48, ADR-0071, ADR-0097 | pass |
| IV. No fork of Spec Kit | no Spec Kit file touched | pass |
| V. One source, two agents | no skill, agent or policy touched | pass |
| VI. Guardrails are checks | no rule added or changed | pass |
| VII. Decisions recorded | no new decision: the fix follows ADR-0071 | pass |
| VIII. English, attributed | artefacts in English; commits `fix: #564 …` with `Co-Authored-By` | pass |

Post-design re-check: unchanged, pass.

## Project Structure

### Documentation (this feature)

```text
specs/564-review-rounds-without-technical/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   └── last-round.md    # Phase 1: the meaning of review.last.round in dashboard.json
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
scripts/factory_dashboard.py           # review_of_fact: last.round counts review rounds
scripts/tests/test_factory_dashboard.py # Delivery: #553's shape and a technical last round
dashboard/dashboard.schema.json        # description of factReview.last.round
docs/tech.md                           # Delivery paragraph: mean review rounds, comment fallback limit
```

**Structure Decision**: the change stays in the generator that computes Delivery (ADR-0097); the
React application reads `last.round` unchanged, so `dashboard/src` is not touched.

## Complexity Tracking

No violations.
