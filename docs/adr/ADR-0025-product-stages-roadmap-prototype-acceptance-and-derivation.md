---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0025 Product stages P0–P3 – rolling-wave roadmap, prototype acceptance, derived data model and contract

## Context and Problem Statement
A product goes from source materials (ADR-0023) to an API contract in a
multi-day, multi-session process: intake (P0a), product grilling (P0b), a
prototype on mocks (P1, stack `react`, ADR-0024), its acceptance by the product
owner (P2) and the derivation of the data model and the contract (P3); the
backend (P4) and delivery (P5) follow. The router (`af-factory`, F1.4) must read
the current stage from the repository, not from chat history. The pilot (F1.11)
runs this path for the first time.

Where is the plan and the stage recorded, how detailed is the plan, what proves
that the prototype was accepted and on which sources, and how is the contract
reached?

## Decision Drivers
- The state lives in the repository and is machine-readable (router, dashboard).
- Plans on unsettled requirements are rewritten at once: detail only where work
  is imminent.
- Acceptance is evidence: it must name what was shown and which source versions
  it rests on (ADR-0023).
- The contract derives from what was accepted, never from a fresh invention.
- Products without a UI (ADR-0011) follow the same shape without P1 and P2.
- One writer per document format (ADR-0022).

## Considered Options
1. `docs/roadmap.md` as a rolling-wave plan with a Stage section, written only by
   `af-roadmap` and checked in CI; an acceptance record per prototype version with
   the commit and source versions; a derivation chain domain model → logical data
   model → OpenAPI 3.1 contract 0.x
2. GitHub Issues and Projects as the plan; the stage as a label
3. A full upfront plan of every user story at P0b

## Decision Outcome
Chosen option: "1", because it keeps plan, stage and evidence in reviewed files
that agents and CI read the same way.

- **Stages.** `ui: web`: P0a, P0b, P1, P2, P3, P4, P5; `ui: none`: P0a, P0b, P3, P4,
  P5 (P3 derives from the sources and the domain model). Each stage has a gate
  that names the evidence passing it.
- **Roadmap.** `docs/roadmap.md`: `## Stage` (current stage, stage list, gate,
  done when) and three horizons with one table each: **Now** (user stories of the
  current epic, with FR, `after:` and state), **Next** (epics of the next stages,
  with entry conditions and open questions), **Later** (epics per area, Could and
  uncertain requirements `deferred`). IDs `E<n>` and `US-<nn>`, never reused.
  States `planned`, `ready`, `in-progress`, `done`, `needs-clarification` (with
  `decide-at: <stage>`), `deferred` (return condition), `dropped` (reason, change
  request). The plan is written at the P0 → P1 gate and refreshed at each gate
  and change request. Only `af-roadmap` writes it; its format lives in the skill.
- **Issues** exist only for the nearest one to three `ready` items, created by
  `af-roadmap` after the maintainer's approval in the session.
- **CI `Roadmap`** (`scripts/ci/check_roadmap.py`, managed): Stage list by profile,
  table format, states, `after:` references without cycles, `ready` only after its
  dependencies are `done`, required notes, FR IDs exist and are not deprecated,
  and every FR that is not deprecated appears in an item. A pull request that adds
  a requirement therefore updates the roadmap.
- **Prototype (P1).** User stories in `web/` on mocks, a walking skeleton first,
  then Must stories by data dependency, then Should; each story's schema in
  `src/domain`, a mock handler, an e2e test with axe (`af-prototype`, build mode).
- **Acceptance (P2).** `docs/ux/acceptance/prototype-vN.md` records the date, the
  commit of `develop` shown, the outcome per user story (`accepted`, `changes`,
  `rejected`), the `SRC-NN@vN` of every source their requirements cite, and the
  product owner's decisions; changes become change requests through
  `af-requirements`. The commit is tagged `prototype-vN` locally; tags are pushed
  only with approval and never moved. A record is never edited after merge.
- **Derivation (P3).** `af-derive-model`: `docs/domain-model.md` (from grilling)
  and, with a UI, the accepted prototype's Zod schemas → `docs/data-model.md` (a
  logical relational model, every column with its origin) → `contracts/openapi.yaml`
  (OpenAPI 3.1, `info.version` 0.x.y until the backend is accepted, local `$ref`
  only), validated with `openapi-spec-validator` 0.9.0; differences between the
  prototype's schemas and the contract are decided by the maintainer. Automatic
  comparison and generators come later (F1.11, F2.1).
- **Glossary.** `docs/GLOSSARY.md` has a `Source terms` column linking each
  English term to the words of the sources, with citations.

### Consequences
- Good: the router and the dashboard read the stage from one file with a checked
  format.
- Good: the plan stays small and correct; detail arrives with feature grilling.
- Good: every contract field traces back to an accepted screen or a source
  version.
- Bad: a new requirement needs a roadmap row in the same pull request.
- Bad: the Zod ↔ OpenAPI comparison is manual in v0.
- Bad: tags are local until pushed; a lost clone loses an unpushed tag (the SHA
  in the record remains).

### Confirmation
- `scripts/tests/test_check_roadmap.py`; CI `Init smoke` runs `Roadmap` in a fresh
  product.
- Evals of `af-roadmap`, `af-prototype` and `af-derive-model`
  (`skills/<name>/evals/evals.json`, results in `specs/041-stage-skills-p0-p3/`).
- The pilot F1.11 runs P0–P3 on formula-maker.

## Pros and Cons of the Options

### 1. Roadmap file, acceptance records, derivation chain
- Good: reviewable, versioned with the code, readable offline by any agent.
- Bad: one more format to keep; issues and roadmap can drift for items in
  progress (the roadmap wins).

### 2. Issues and Projects
- Good: familiar boards; no file format.
- Bad: needs the network and permissions to read state; a flood of tickets for
  unsettled work; Projects are not in the repository.

### 3. Full upfront plan
- Good: one planning session.
- Bad: rewritten after the first source version or change request; detail
  without decisions behind it.

## More Information
- Related: FR-04, FR-12, FR-14, FR-15, FR-16, NFR-09; ADR-0011, ADR-0012,
  ADR-0022, ADR-0023, ADR-0024; roadmap F1.6 (PR 3 of 5), F1.4 (router), F1.11.
- Design review: vault "Scenariusz od pomysłu do prototypu i modelu danych
  2026-11-30" (planning after requirements, decision 8); validator: vault
  "Walidator OpenAPI 3.1 dla kontraktu produktu 2026-11-30".
