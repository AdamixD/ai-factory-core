# Implementation Plan: Stage skills P0–P3, skill selection per profile and the contract canon check

**Branch**: `feat/41-stage-skills-p0-p3` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/041-stage-skills-p0-p3/spec.md`

## Summary

Make `factory sync` select skills by `metadata.scope` with the policy selector
grammar extended by `kind:`; add the product stage skills `af-roadmap`,
`af-prototype` (build and acceptance modes) and `af-derive-model` v0 with their
formats in `references/` and three to five evals each; add the managed checks
`check_roadmap.py` (job `Roadmap`) and `check_contract.py` (job `Contract`: canon,
single location, no remote `$ref`, `openapi-spec-validator` 0.9.0) to product CI;
add the `Source terms` column to the glossary format of `af-grilling` and migrate
core's glossary; show an error instead of a blank page when mocking fails in the
`react` template. Record ADR-0025, ADR-0026, FR-14, FR-15, FR-16 and NFR-09; run
the evals with sub-agents and record the results.

## Technical Context

**Language/Version**: generator and checks: Python 3.11+ (checks standard library
only); template: TypeScript 6.0.3 on Node.js 26 LTS (unchanged pins)

**Primary Dependencies**: PyYAML 6.0.4 and skills-ref 0.1.1 (generator, PEP 723);
`openapi-spec-validator` 0.9.0 through `uvx` (contract check, [research.md](research.md));
`gh` for issues (optional, degraded without it)

**Storage**: files in the product repository (`docs/`, `contracts/`)

**Testing**: `unittest` in `generator/tests` (selection) and `scripts/tests`
(`test_check_roadmap.py`, `test_check_contract.py` with temporary git
repositories and a fake validator; one test with the real validator when `uvx` is
available); Vitest in the template (bootstrap); CI `Init smoke` runs the new checks
in a fresh product; `Template smoke` for the template change; skill evals run by
sub-agents

**Target Platform**: macOS and Linux (CI `ubuntu-latest`)

**Project Type**: command-line tools and agent skills

**Performance Goals**: each check under 5 s on a product of pilot size, excluding
the first `uvx` download

**Constraints**: managed checks use only the standard library (plus the pinned
`uvx` tool); every SKILL.md under 500 lines (ADR-0022); `docs/` formats only in the
writing skill's `references/` (ADR-0022)

**Scale/Scope**: three new skills, one changed skill, two new checks, two ADRs,
four register rows

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; the skills are distributed to products by sync |
| II. Specs are history, `docs/` is living state | Pass – register, ADR index, `docs/structure.md`, `docs/tech.md`, `docs/GLOSSARY.md`, `AGENTS.md` in this PR |
| III. Stable identifiers | Pass – FR-14, FR-15, FR-16, NFR-09, ADR-0025, ADR-0026 appended with the next free IDs |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes (except the git-ignored `feature.json`) |
| V. One source, two agents | Pass – skills in the Agent Skills format; `metadata.scope` is a standard `metadata` key |
| VI. Guardrails are checks | Pass – roadmap and contract rules are CI checks with tests (NFR-09) |
| VII. Decisions are recorded | Pass – ADR-0025, ADR-0026 (proposed) |
| VIII. English, attributed, reviewable | Pass – Polish only in eval inputs that stand for source material (ADR-0023) |

## Design

### 1. Skill selection (US1, ADR-0026)

- `generator/factory/profile.py`: `Profile` gains `kind` (`core` or `product`, from
  `.factory/factory.yaml`); new `parse_scope(text, known_stacks) -> (selectors,
  errors)`; `Profile.selects(scope)` takes the selector list and returns true when
  any selector matches (`org`; `kind:<k>` equals the profile kind; `stack:<s>` in
  the profile's stacks; `type:<t>` equals the profile type).
- `generator/factory/policies.py`: `SCOPE` accepts the same grammar (space-separated,
  `kind:` added); validation of stack names moves to `parse_scope` so policies and
  skills report the same errors.
- `generator/factory/skills.py`: `Skill` gains `scope` read from
  `metadata.scope` of the frontmatter (default `org`); the loader validates it.
- `generator/factory/targets/claude.py`: renders only skills the profile selects.
- Sources: `skills/af-intake`, `af-roadmap`, `af-derive-model` →
  `metadata.scope: "kind:product"`; `af-prototype` → `"stack:react"`.
- Regenerating core removes `.claude/skills/af-intake/` (orphan).

### 2. Roadmap (US2, ADR-0025)

```text
skills/af-roadmap/
├── SKILL.md                    steps: ground (register, sources, product grilling),
│                               write or refresh, check, propose issues, report
├── references/roadmap-format.md  Stage, horizons, table, IDs, states, rules
└── evals/evals.json (+ files/)   4 cases
```

Format of `docs/roadmap.md`:

```markdown
# Roadmap – <product>

## Stage
- Current: P1
- Stages: P0a, P0b, P1, P2, P3, P4, P5
- Gate: P2 – the product owner accepts prototype v1 (af-prototype)
- Done when: every Now item is done

## Now
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| US-01 | Walking skeleton: layout, navigation, raw material list on mocks | FR-01 | – | ready | #12 | – |

## Next
| … same header … |

## Later
| … same header … |
```

`scripts/ci/check_roadmap.py` (managed, standard library): passes when the file
is absent; otherwise checks the Stage items (`Current` in `Stages`; `Stages` equals
the list for the profile's `ui`), the three tables and their header, IDs
(`E<n>`, `US-<nn>`, unique), states, `after:` (known IDs, no cycles), `ready` only
when every `after:` item is `done`, Notes for `needs-clarification`
(`decide-at: <stage>` of the list), `deferred` and `dropped` (non-empty), FR IDs in
the register and not deprecated, FR coverage, Issue `#<n>` or `–`. Errors name the
line.

### 3. Prototype (US3, ADR-0025)

```text
skills/af-prototype/
├── SKILL.md                       mode by request: build (P1) or acceptance (P2)
├── references/build.md            story order, layer checklist per story, demo script
├── references/acceptance-record.md  format of docs/ux/acceptance/prototype-vN.md
└── evals/evals.json (+ files/)    4 cases
```

Acceptance steps: confirm the Stage is P1 with every Now item `done`; pick N (next
free `prototype-vN`, never moving a tag); record `git rev-parse origin/develop`
(the commit shown); for each user story the outcome and FR; the current version of
every source cited by those FR rows (`SRC-NN@vN`); the product owner's decisions;
`python3 scripts/ci/check_sources.py`; `git tag -a prototype-vN <sha>` locally;
hand changes to `af-requirements`; end with "run af-roadmap to pass the gate".

### 4. Derivation (US4, ADR-0025)

```text
skills/af-derive-model/
├── SKILL.md                     gate check, inputs, data model, contract, validate,
│                                Zod checklist, report
├── references/data-model-format.md   docs/data-model.md format
├── references/contract-rules.md      OpenAPI 3.1, info.version 0.x.y, paths and
│                                     schemas from the data model, errors as
│                                     Problem Details (policy errors), no remote $ref
└── evals/evals.json (+ files/)  4 cases (UI with the tasks slice, ui: none with a
                                 Postman source, gate refusal, Zod mismatch)
```

Gate: with `ui: web`, an acceptance record must exist and the Stage must be P3;
with `ui: none`, the Stage must be P3. Validation:
`uvx --from 'openapi-spec-validator==0.9.0' openapi-spec-validator contracts/openapi.yaml`
and `python3 scripts/ci/check_contract.py`.

### 5. Contract check (US5, NFR-09)

`scripts/ci/check_contract.py [--base <ref>]` (managed, standard library):
1. find OpenAPI documents (research §3); fail for any outside
   `contracts/openapi.yaml` and `specs/*/contracts/`;
2. with `--base`: OpenAPI drafts changed under `specs/*/contracts/` between
   `<base>...HEAD` (added, modified, deleted) require `contracts/openapi.yaml` in
   the same diff;
3. when `contracts/openapi.yaml` exists: fail on `$ref` to `http(s)://`, then run
   the validator (command overridable by `AF_OPENAPI_VALIDATOR` for tests); a
   missing `uvx` is an error with the install hint.

### 6. Product CI and the common layer

- `stacks/common/stack.yaml` `managed:` adds both scripts.
- `stacks/common/managed/ci.yml`: job `Roadmap` (`python3
  scripts/ci/check_roadmap.py`) and job `Contract` (checkout with `fetch-depth: 0`,
  `astral-sh/setup-uv` at core's pin, `check_contract.py --base
  "origin/$BASE_REF"` on pull requests, without `--base` on pushes).
- `stacks/common/template/AGENTS.md` (checks) and `docs/structure.md` (roadmap,
  `ux/acceptance/`, `domain-model.md`, `data-model.md`, `GLOSSARY.md`, the canon
  check).
- Core CI `Init smoke` runs both checks in the fresh product; `Sources` job step
  label covers the new script tests (they run in the same `unittest discover`).

### 7. Glossary (US6)

`skills/af-grilling/references/product-level.md`: three-column table, the Source
terms rules, bilingual questions until the term is settled, and after product
grilling "run af-roadmap at the P0 → P1 gate". Core `docs/GLOSSARY.md` gets the
column with `–`.

### 8. Template (US7)

`stacks/react/template/src/app/bootstrap.tsx` and `bootstrap.test.tsx`;
`src/main.tsx` calls it (research §5). No dependency change, so the lockfile stays.

### 9. Documents

- `docs/requirements/requirements.md`: FR-14, FR-15, FR-16 (Must, F1) and NFR-09
  (Must, F1), status `proposed`.
- `docs/adr/ADR-0025-product-stages-roadmap-prototype-acceptance-and-derivation.md`
  and `docs/adr/ADR-0026-skills-selected-per-repository-profile.md` (`proposed`) +
  index rows.
- `docs/tech.md`: validator pin; `docs/structure.md`: skills list and scopes, new
  scripts; `AGENTS.md`: unchanged commands (the new script tests run in the
  existing `unittest discover`), plus a rule that a skill declares its scope.

### 10. Evals (FR-008)

Each case is run by a sub-agent in a fresh product made by
`uv run generator/factory_init.py --skip-speckit` (with `--ui web --stack react`
where the case needs it), with only the product directory and the case's files;
graded against the expectations; results in
`specs/041-stage-skills-p0-p3/evals-results.md` (case, pass or fail, evidence,
follow-up).

## Project Structure

### Documentation (this feature)

```text
specs/041-stage-skills-p0-p3/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
├── evals-results.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
generator/factory/{profile,policies,skills}.py, targets/claude.py
generator/tests/test_sync.py (selection), test_policies.py (kind)
skills/af-roadmap/, skills/af-prototype/, skills/af-derive-model/   new
skills/af-intake/SKILL.md (scope), skills/af-grilling/references/product-level.md
scripts/ci/check_roadmap.py, scripts/ci/check_contract.py            new
scripts/tests/test_check_roadmap.py, scripts/tests/test_check_contract.py
stacks/common/stack.yaml, managed/ci.yml, template/AGENTS.md, template/docs/structure.md
stacks/react/template/src/main.tsx, src/app/bootstrap.tsx, bootstrap.test.tsx
.github/workflows/ci.yml (Init smoke)
docs/adr/ADR-0025-*.md, ADR-0026-*.md, README.md; docs/requirements/requirements.md
docs/GLOSSARY.md, docs/structure.md, docs/tech.md, AGENTS.md
.claude/skills/af-* (regenerated)
```

## Complexity Tracking

None: no constitution violations.
