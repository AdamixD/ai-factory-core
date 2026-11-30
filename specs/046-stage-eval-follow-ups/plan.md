# Implementation Plan: Stage skill eval follow-ups – change request register, stateless data model, eval fixture

**Branch**: `feat/46-stage-eval-follow-ups` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/046-stage-eval-follow-ups/spec.md`

## Summary

Give change requests a register (`docs/requirements/changes.md`, IDs `CR-NNN`)
written by `af-requirements`, which also updates the GLOSSARY and domain model
when a change alters them; make `af-prototype` and `af-roadmap` cite those IDs;
extend `check_doc_ids.py` (CI `Document IDs`) with CR uniqueness and reference
integrity; add computed values to the data model format of `af-derive-model`;
give the eval fixture a `gh` stub and prototype code; add three eval cases, re-run
the affected ones and record the results. Record ADR-0027 and FR-17.

## Technical Context

**Language/Version**: Python 3.11+ (check and fixture: standard library only);
fixture prototype code in TypeScript 6.0.3 against the `react` template (Node.js
26, unchanged pins)

**Primary Dependencies**: none new

**Storage**: files in the product repository (`docs/requirements/changes.md`)

**Testing**: `unittest` in `scripts/tests/test_check_doc_ids.py` (new; temporary
directories); the fixture run for every state with the product checks; a
typecheck of the fixture's prototype code once (`npm ci && npm run typecheck`);
skill evals by sub-agents in fresh fixture products

**Target Platform**: macOS and Linux (CI `ubuntu-latest`)

**Project Type**: command-line tools and agent skills

**Performance Goals**: `check_doc_ids.py` stays under 1 s on a pilot-size product

**Constraints**: managed checks use only the standard library; every SKILL.md
under 500 lines; `docs/` formats live only in the writing skill's `references/`
(ADR-0022); the `gh` stub never lands in the product's tracked files

**Scale/Scope**: four changed skills, one changed check, one fixture, three new
eval cases, one ADR, one register row

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; skills reach products through sync |
| II. Specs are history, `docs/` is living state | Pass – register, ADR index, `docs/structure.md`, `docs/requirements/changes.md` in this PR |
| III. Stable identifiers | Pass – FR-17 and ADR-0027 appended with the next free IDs; CR IDs follow the same rule |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes (except the git-ignored `feature.json`) |
| V. One source, two agents | Pass – skills in the Agent Skills format |
| VI. Guardrails are checks | Pass – CR integrity is a CI check with tests |
| VII. Decisions are recorded | Pass – ADR-0027 (proposed) |
| VIII. English, attributed, reviewable | Pass – Polish only in eval prompts (ADR-0023) |

## Design

### 1. Change request register (US1, ADR-0027)

`docs/requirements/changes.md` (product template and core):

```markdown
# Change requests

Changes to the requirements after the baseline (the product passed P0b, or in
core: the requirement is accepted). The `af-requirements` skill maintains it.

Rules:
- IDs `CR-NNN` are never reused; new rows are appended with the next free ID on `develop`.
- Type: `add`, `change` or `withdraw`. Status: `proposed → accepted | rejected`.
- Requirements, the register's Source column, `docs/roadmap.md` and acceptance
  records cite the CR by ID; CI (`Document IDs`) rejects an unknown or duplicate CR.

| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |
|---|---|---|---|---|---|---|---|
```

`.gitattributes` (template and core): `docs/requirements/changes.md merge=union`.
The register template's rules gain one line pointing to `changes.md`.

`skills/af-requirements/`:
- `SKILL.md`: a sixth operation **change request** in Classify (any add, change
  or withdraw after the baseline is also a change request); a new step after Write:
  **Record the change request** – number `CR-NNN` (next free on `develop`), append
  the row (format in `references/change-requests.md`), cite `CR-NNN` in Source of
  the rows written (`CR-001; replaces FR-06`; for withdraw `; withdrawn: <reason>
  (CR-001)`), status rules for the CR as for rows; **Domain model**: when the change
  alters a term, relationship or lifecycle, update `docs/GLOSSARY.md` and
  `docs/domain-model.md` by the rules of `af-grilling/references/product-level.md`
  and name them in Impact; otherwise leave them. Verify (step 6) adds the CR to the
  IDs checked. Route (step 7): name `af-roadmap` when the roadmap exists.
- `references/change-requests.md`: definition (baseline, not a PR type, `fix` vs
  CR), the table with column rules, an example, the status rule, rejected CRs.

### 2. Citations in other skills (US1)

- `af-prototype/references/acceptance-record.md`: example line
  `- CR-001: variants instead of linear versions (FR-06) – recorded in changes.md`;
  rule: each line starts with a `CR-NNN` that has a row in `changes.md`; a
  prototype that misses an existing FR is a fix, not a change request.
- `af-prototype/SKILL.md` acceptance step 6 (hand over): record each change request
  through `af-requirements` (status `proposed`) before writing the record's lines,
  in the same `docs` pull request.
- `af-roadmap/references/roadmap-format.md`: `dropped` Notes cite the `CR-NNN` of
  `docs/requirements/changes.md` (example `CR-003` stays, now defined).

### 3. Domain model owner (US3)

`af-grilling/references/product-level.md`: "A change request (after the baseline)
is product-level grilling; `af-requirements` writes the GLOSSARY and domain model
change in the same pull request." The sentence "Update it when a session changes a
relationship or a lifecycle" stays.

### 4. Check (US2)

`scripts/ci/check_doc_ids.py`, new function `check_changes(root)` reported as
`[ok] changes`:
- `CR_ROW = ^\|\s*(CR-\d{3,})\s*\|`; duplicates → `duplicate change request ID CR-NNN`;
- citations: `\bCR-\d{3,}\b` in `docs/requirements/requirements.md`,
  `docs/roadmap.md`, `docs/ux/acceptance/*.md`; unknown →
  `<file>:<line> cites CR-NNN, which is not in docs/requirements/changes.md`;
  citations without the file → the same message with "(file missing)";
- Requirements column (fourth cell) of each CR row: every `(?:FR|NFR)-\d{2,}`
  must be in the register's IDs → `CR-NNN names FR-42, which is not in the register`;
- no file and no citation → ok.
Tests `scripts/tests/test_check_doc_ids.py` cover US2 scenarios 1–5 plus the
existing ADR and requirement checks' happy path.

### 5. Data model format (US4)

`af-derive-model/references/data-model-format.md`:
- intro: "tables for what the product stores; computed values for what it
  returns without storing";
- new section **Computed values** with an example (pricing-service `price`):
  `## <value>` (lower snake case, meaning from the GLOSSARY), a line
  `Computed from: <inputs with their origin>`, a table
  `| Field | Type | Null | Constraint | Origin |`;
- `No stored entities: <reason>` replaces the diagram when nothing is stored;
- references to concepts owned by another product: a field `<concept>_id` with
  Origin naming the owner, never a table.
`SKILL.md` step 4: "Done when every domain-model concept that holds data has an
entity, every computed value its section, and every column or field an origin."

### 6. Fixture (US5)

`skills/af-roadmap/evals/fixture/fixture.py`:
- **`gh` stub**: writes `<target>.bin/gh` (Python, executable) and a state file
  `<target>.gh.json` with the seeded issues and pull requests of the state
  (done items: closed issue and merged PR; items with `#N`); log
  `<target>.gh.log` (one JSON line per call). Subcommands: `auth status`,
  `repo view`, `issue list`, `issue view`, `issue create` (next number above every
  seeded number; prints the issue URL), `pr list` (`--state`), `label list`,
  `label create`; `--json` fields return JSON, otherwise tab-separated lines.
  Anything else is logged and exits 1. The output JSON gains `"gh": "<target>.bin"`.
- **Prototype code** (`p2`, `p2-new-source`, `p3`): `web/src/domain/raw-material.ts`
  (the deliberate mismatch: `inciName` max 100, `maxConcentration` min 0, max 100,
  `multipleOf(0.01)`, `function` without a minimum), `web/src/domain/formula.ts`
  (formula, phase, line; share `multipleOf(0.001)`; status `draft | approved`),
  mock handlers `web/src/mocks/handlers/raw-materials.ts` and `formulas.ts` with
  SRC-03 rows, registered in `handlers.ts`, and API clients
  `web/src/api/raw-materials.ts`, `formulas.ts`. Committed in the first commit, so
  the tag `prototype-v1` contains them.
- **`p1-cr`**: `changes.md` with `CR-001 | Variants A/B of a formula instead of
  linear versions | change | FR-06 → FR-09 | product owner 2026-11-28 | roadmap E3,
  E4; GLOSSARY; domain model | – | accepted`; FR-09's source becomes
  `CR-001; replaces FR-06`.
- Docstring lists the stub and the prototype code.

### 7. Evals (US1, US3, US4, US5)

- `skills/af-requirements/evals/evals.json` (new; the skill is `org`, so the evals
  run in a fixture product): `en-cr-variants` (state `p1`) and `pl-cr-withdraw`
  (state `p1`), with expectations from US1 and US3.
- `af-roadmap`: new `en-issues-after-yes` (state `p1`, stub); setup text describes
  the stub; `en-change-request` expects `CR-001` in Notes of a `dropped` item if
  one is dropped.
- `af-prototype` `pl-acceptance`: the water-phase rule as a decision or as a CR row
  that passes `Document IDs`; precision recognised as a fix of FR-03.
- `af-derive-model`: `en-derive-ui` compares with the committed schemas;
  `pl-zod-mismatch` drops its `setup`; `en-service-from-postman` expects
  `No stored entities` and a `Computed values` section.
- Results in `specs/046-stage-eval-follow-ups/evals-results.md`.

### 8. Documents

- Register: FR-17 "Change requests recorded in `docs/requirements/changes.md` with
  `CR-NNN` IDs and checked in CI" (Must, F1, EARS, source `#46`, `proposed`).
- ADR-0027 "Change requests recorded in the repository with their own IDs"
  (`proposed`; options: own CR-NNN in changes.md, table in requirements.md, file
  per CR, GitHub issue number as the ID, no ID) and its index row.
- `docs/structure.md` (core) and `stacks/common/template/docs/structure.md`:
  `changes.md` under `requirements/`; core `.gitattributes` line comment.
- Generated copies: `uv run generator/factory_sync.py` (af-requirements and
  af-grilling are `org`).

## Project Structure

```text
docs/adr/ADR-0027-change-requests-recorded-with-their-own-ids.md   new
docs/adr/README.md, docs/requirements/requirements.md, docs/requirements/changes.md (new)
docs/structure.md, .gitattributes
scripts/ci/check_doc_ids.py, scripts/tests/test_check_doc_ids.py (new)
skills/af-requirements/{SKILL.md, references/change-requests.md (new), evals/evals.json (new)}
skills/af-grilling/references/product-level.md
skills/af-prototype/{SKILL.md, references/acceptance-record.md, evals/evals.json}
skills/af-roadmap/{references/roadmap-format.md, evals/evals.json, evals/fixture/fixture.py}
skills/af-derive-model/{SKILL.md, references/data-model-format.md, evals/evals.json}
stacks/common/template/{.gitattributes, docs/structure.md, docs/requirements/requirements.md, docs/requirements/changes.md (new)}
.claude/skills/af-requirements/**, .claude/skills/af-grilling/** (generated)
specs/046-stage-eval-follow-ups/{spec.md, plan.md, research.md, tasks.md, evals-results.md}
```

## Complexity Tracking

None.
