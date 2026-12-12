# Implementation Plan: Owning item and epic on every issue and pull request, with filters

**Branch**: `feat/620-owning-item-filters` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/620-owning-item-filters/spec.md`

## Summary

The dashboard contract gains a top-level list `issues` (schema 2, additive): every issue the snapshot knows
with its type, GitHub parent, and the computed owning item and epic (FR-002, FR-003). The parents and titles
come from the read of all issues the delivery metrics already make, so no new GitHub request is needed. The app
looks a pull request's owner up by its issue: Work and Delivery's merged table get the columns "Item" and
"Epic" with links to the GitHub issues and the faceted filters "Item" and "Epic" in the URL (a single value
accepted, a known value without rows kept); the execution card gets two badges; Plan's card gets "Open pull
requests: n" linking to Work filtered by the item. The live layer shows "–, next snapshot" for an issue the
snapshot does not list.

## Technical Context

**Language/Version**: Python 3.12 (standard library and `gh`) for `scripts/factory_dashboard.py`; TypeScript 5,
React 19 for `dashboard/`

**Primary Dependencies**: the catalogue blocks (`data-table`, `navigation`), TanStack Router, zod; no new
dependency

**Storage**: N/A (`dashboard.json`, the CI snapshot on Pages)

**Testing**: `unittest` (`scripts/tests/test_factory_dashboard.py`, the gh stub and the fixture), Vitest and
Testing Library (`dashboard/src/**`), Playwright with axe and visual baselines (`dashboard/e2e`)

**Target Platform**: the local dashboard (`factory dashboard`) and the GitHub Pages snapshot, desktop and 375 px

**Project Type**: a core tool: a contract generator and a static web app

**Performance Goals**: no new GitHub request at build time; the owner lookup is a `Map` built once per
document

**Constraints**: schema 2 stays (additive); the catalogue blocks are not changed (they reach every product);
labels use the existing tokens (outline badge, link look), since a parallel visual review may restyle them

**Scale/Scope**: core: ≈640 issues read, ≈450 listed; ≈100 roadmap rows; up to 100 open and 300 merged pull
requests

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 620, Task #620, grilled with the maintainer – pass.
- II (`docs/` living state): `docs/tech.md`'s dashboard contract paragraph names `issues` and the owner rule,
  and the roadmap row T-95 turns `done`, in the same pull request – pass.
- III (stable IDs): no new FR, NFR, CR or ADR (no CR, maintainer 2026-12-11); cites FR-33, FR-37, FR-54,
  ADR-0040, ADR-0043, ADR-0062, ADR-0084, ADR-0097 – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source): no generated file changes; the bundle reaches products through the release – pass.
- VI (guardrails are checks): the contract test validates the fixture, Python tests cover the rule, app and
  e2e tests cover the views with axe – pass.
- VII (decisions recorded): the decisions are in the spec's Clarifications and research.md; within ADR-0062's
  contract and ADR-0097's "the contract computes" – no new architectural decision – pass.
- VIII (English, attributed): artefacts in English; the Polish dictionary is data in its language – pass.

Re-check after Phase 1: unchanged – pass.

## Project Structure

### Documentation (this feature)

```text
specs/620-owning-item-filters/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/dashboard-issues.md
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
scripts/
├── factory_dashboard.py          # read_all_issues fields, issue_owners(), build() adds `issues`
└── tests/test_factory_dashboard.py  # owner rule tests; fixture scenario with parents
dashboard/
├── dashboard.schema.json          # `issues`, $defs issue and ownerRef
├── src/test/dashboard.fixture.json  # regenerated
├── src/domain/
│   ├── dashboard.ts               # Issue, OwnerRef types; Dashboard.issues
│   └── owner.ts (+ owner.test.ts) # ownerOf, labels, known values, open pull requests of an item
├── src/lib/
│   ├── owner.tsx                  # item and epic cells, badges, filter options, URL helper
│   └── text/en.ts, pl.ts          # column, filter and Plan labels
├── src/features/work/             # WorkPage columns and filters; search.ts single values
├── src/features/delivery/         # DeliveryPage merged table columns and filters; search.ts; ExecutionPage badges
├── src/features/plan/PlanPage.tsx # "Open pull requests: n"
├── src/app/*.test.tsx             # view tests
└── e2e/                           # work and delivery filter scenarios, new baselines
docs/tech.md                       # dashboard contract paragraph
docs/roadmap.md                    # T-95 done
```

**Structure Decision**: the existing core tool layout: the contract in `scripts/factory_dashboard.py`, the app
in `dashboard/` (feature folders, shared helpers in `src/lib`, pure rules in `src/domain`).

## Complexity Tracking

No violation.
