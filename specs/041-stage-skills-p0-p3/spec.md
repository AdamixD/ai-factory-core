# Feature Specification: Stage skills P0–P3, skill selection per profile and the contract canon check

**Feature Branch**: `feat/41-stage-skills-p0-p3`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #41, roadmap F1.6 PR 3 of 5: "Skills `af-roadmap` (rolling wave,
`after:`, states, an issue for `ready` items; writes `docs/roadmap.md`),
`af-prototype` (P1 on the `react` stack; P2 acceptance record
`docs/ux/acceptance/prototype-vN.md` with source versions) and `af-derive-model` v0
(P3: `domain-model.md` → relational model → `contracts/openapi.yaml` 0.x), each with
evals; a `Source terms` column in the GLOSSARY (`af-grilling`); skill selection per
product profile in `factory sync`; the CI check that `contracts/openapi.yaml` is the
only API canon (ADR-0024); a visible error when the mock service worker fails to
start in the `react` template." Cites FR-03, FR-04, FR-05, FR-06, FR-11, FR-12,
FR-13; ADR-0011, ADR-0012, ADR-0016, ADR-0017, ADR-0020, ADR-0022, ADR-0023,
ADR-0024. Adds FR-14, FR-15, FR-16, NFR-09, ADR-0025 and ADR-0026.

## Clarifications

### Session 2026-11-30 (maintainer, feature grilling before specify)

- Q: How does `factory sync` select skills per profile? → A: `metadata.scope` in
  the SKILL.md frontmatter, with the selector grammar of POLICY.md `scope` (`org`,
  `stack:<x>`, `type:<y>`) extended by `kind:<core|product>`; several selectors
  separated by spaces mean OR; no key means `org` (every repository). One function
  selects policies and skills; an unknown kind or stack is a generator error.
  `af-intake`, `af-roadmap` and `af-derive-model` are `kind:product`;
  `af-prototype` is `stack:react`; core keeps only `org` skills, so its generated
  copy of `af-intake` goes away.
- Q: When must a pull request change `contracts/openapi.yaml`? → A: When it
  changes an OpenAPI document (a YAML or JSON file with a top-level `openapi` key)
  under `specs/*/contracts/`. It is also an error when an OpenAPI document exists
  anywhere except `contracts/openapi.yaml` and `specs/*/contracts/`. Other Spec Kit
  contracts (for example UI component contracts before P3) do not trigger the
  rule. Products only (a managed script in product CI); the rule is NFR-09.
- Q: Decision records and requirements? → A: Two ADRs: ADR-0025 "Product stages
  P0–P3: rolling-wave roadmap, prototype acceptance, derived data model and
  contract" and ADR-0026 "Skills selected per repository profile" (extends
  ADR-0020). New FR-14 (roadmap), FR-15 (prototype with acceptance), FR-16 (model
  derivation) and NFR-09 (one API canon); FR-03 is unchanged.
- Q: Who writes `docs/roadmap.md`, and is it machine-checked? → A: Only
  `af-roadmap` writes it, including the Stage section at gates; `af-prototype` and
  `af-derive-model` end with "run af-roadmap to pass the gate". A managed
  `scripts/ci/check_roadmap.py` in product CI checks: valid states, `after:` names
  existing IDs without cycles, `ready` items have no unfinished dependency,
  `needs-clarification` items have `decide-at`, cited FR IDs exist and are not
  deprecated, and the stage list matches the profile.
- Q: Issues for `ready` items? → A: `af-roadmap` lists the `ready` items without an
  issue (at most the 1–3 nearest) and, after the maintainer's yes in the session,
  creates them with `gh issue create` (title `<ID> <title>`; body: FR, `after:`, a
  link to the roadmap) and writes `#N` into the row. CI does not require issues.
- Q: Prototype acceptance record and tag? → A: `docs/ux/acceptance/prototype-vN.md`
  records the date, the `develop` commit SHA shown to the product owner, the user
  stories with their outcome (`accepted`, `changes`, `rejected`) and FR, the source
  versions `SRC-NN@vN`, and the product owner's decisions, which become change
  requests through `af-requirements`. The skill creates an annotated tag
  `prototype-vN` on that SHA locally; the tag is pushed only with approval. The
  record takes the lean path (`docs/` only).
- Q: Where and in what form is the relational model? → A: `docs/data-model.md`,
  logical and database-independent: a Mermaid `erDiagram` and a column table per
  entity (name, logical type, null, key, constraint, origin: GLOSSARY term, FR or
  Zod schema in `web/src/domain`). DDL and migrations belong to the backend stack
  (P4).
- Q: OpenAPI version and validation? → A (delegated to the agent): OpenAPI 3.1,
  `info.version` 0.x.y until the backend is accepted; structural validation with
  `openapi-spec-validator` 0.9.0 (vault review "Walidator OpenAPI 3.1 dla kontraktu
  produktu 2026-11-30") in the skill and in managed product CI when the file
  exists. The validator cannot disable remote `$ref`, so the contract check also
  fails on a `$ref` to `http://` or `https://`. Style lint (Spectral, Redocly) is
  deferred.
- Q: `af-prototype` – one skill or two? → A: One skill with two modes. Build (P1):
  guidance for prototype user stories in `web/` – a walking skeleton first, then
  Must stories by data dependency, then Should; schema in `src/domain`, an MSW
  handler, e2e with axe, a demo script; used at plan and implement of a P1
  feature. Acceptance (P2): a walkthrough with the product owner and the record.
- Q: Stages and products without a UI? → A: Both profiles in the format. Stages:
  P0a intake, P0b product grilling, P1 prototype, P2 acceptance, P3 derivation, P4
  backend, P5 delivery; with `ui: none` there is no P1 or P2, and P3 takes its input
  from the sources (for example a Postman collection) and `domain-model.md`. The
  roadmap check validates the stage list by profile; `af-derive-model` evals
  include one `ui: none` case.
- Q: `Source terms` in the GLOSSARY? → A: Three columns everywhere:
  `| Term | Meaning | Source terms |`. The cell lists terms from the materials in
  their original form with a citation, for example `faza wodna (SRC-01@v1), water
  phase (SRC-03@v1)`, or `–`. Core `docs/GLOSSARY.md` migrates (`–`). Grilling
  chooses the canonical term; questions quote the concept in both languages until
  it is settled.
- Q: Zod ↔ OpenAPI consistency in `af-derive-model` v0? → A: A checklist in the
  skill: compare fields, types and required-ness of the prototype's Zod schemas
  with the OpenAPI schemas and list the differences for a decision. Automatic
  comparison (`z.toJSONSchema`) and generators come later (F1.11, F2.1).
- Q: Evals? → A: Three to five cases per new skill (Polish and English, a refusal
  or gate case, one `ui: none` case for derivation) in
  `skills/<name>/evals/evals.json`; run with sub-agents in fresh products made by
  `factory init`; results recorded in this spec directory.
- Q: Roadmap format? → A (agent's proposal, confirmed): defined in
  `skills/af-roadmap/references/`: `## Stage` (current stage, gate, done when), then
  `## Now`, `## Next` and `## Later`, each one table
  `| ID | Item | FR | After | State | Issue | Notes |`; IDs `E<n>` (epic) and
  `US-<nn>` (user story), never reused; states `planned`, `ready`, `in-progress`,
  `done`, `needs-clarification` (Notes: the questions and `decide-at: <stage>`),
  `deferred` (Notes: the return condition), `dropped` (Notes: the reason and a CR
  link). The plan is created at the P0 → P1 gate (after product grilling) and
  refreshed after each gate and change request.
- Q: Product CI jobs? → A (agent's proposal, confirmed): two managed jobs,
  `Contract` (canon rule and OpenAPI validation when the file exists) and `Roadmap`
  (ok while `docs/roadmap.md` does not exist). Both scripts read the profile; in
  core they are covered by unit tests and the `Init smoke`.
- Q: `af-derive-model` order and path? → A (agent's proposal, confirmed):
  `domain-model.md` (from grilling) → `data-model.md` → `contracts/openapi.yaml`
  0.x → validator; the full Spec Kit path (`feat/`), because it adds `contracts/`.
- Q: The mock service worker fails to start? → A (agent's proposal, confirmed):
  `stacks/react/template/src/main.tsx` catches the error and renders a visible
  message (`role="alert"`, theme classes) naming the cause and
  `VITE_API_MOCKING=disabled`, with a unit test, instead of a blank page.

### Session 2026-11-30 (clarify)

- Q: Must the roadmap cover every requirement? → A: Yes. When `docs/roadmap.md`
  exists, every FR row that is not `deprecated` appears in the FR column of at least
  one item (any horizon; `deferred` in Later counts); otherwise `Roadmap` fails
  naming the FR. A pull request that adds an FR therefore refreshes the roadmap in
  the same pull request. NFR rows are cross-cutting and not required.
- Q: What does `Contract` compare against on a push to `develop` or `main`, where
  there is no pull request base? → A (agent): the canon rule runs only on pull
  requests (`--base origin/<base>`); the single-location rule, the remote `$ref`
  rule and validation run on every event.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Products get only the skills their profile needs (Priority: P1)

A maintainer creates a product with or without a UI, or regenerates core, and the
generated `.claude/skills/` hold exactly the skills whose scope matches the
repository's profile.

**Why this priority**: every later skill (`af-prototype` for UI products, stack
skills in F2.1) relies on selection; without it a service product loads UI skills
into every session (ADR-0011).

**Independent Test**: generator unit tests with fixture skills of each scope;
`factory sync --check` in core; init with and without `react`.

**Acceptance Scenarios**:

1. **Given** skills scoped `org`, `kind:product` and `stack:react`, **When** sync
   runs for core (`kind: core`, no stacks), **Then** only the `org` skills are
   generated and previously generated product skills are removed as orphans.
2. **Given** a product with `stacks: [react]`, **When** sync runs, **Then** all
   three skills are generated; **given** a product without stacks, **Then**
   `stack:react` skills are not.
3. **Given** a skill with `metadata.scope: "stack:vue"` (no such stack) or
   `kind:service`, **When** sync runs, **Then** it fails naming the skill and the
   selector, and writes nothing.
4. **Given** a skill without `metadata.scope`, **When** sync runs, **Then** it is
   generated everywhere (existing skills keep working).

### User Story 2 - The product owner's plan lives in the repository (Priority: P1)

After product grilling (P0b), a maintainer asks for the development plan.
`af-roadmap` writes `docs/roadmap.md`: the current stage and its gate, Now (user
stories of the prototype epic with FR, order and `after:`), Next (epics with
entry conditions and open questions) and Later (epics per area with FR). It
proposes issues for the nearest `ready` items and creates them only after a yes.

**Why this priority**: F1.11 needs a plan between P0 and P1, and the router
(F1.4) reads the stage from this file.

**Independent Test**: evals of `af-roadmap` in a fresh product with a requirements
register; `check_roadmap.py` unit tests.

**Acceptance Scenarios**:

1. **Given** a product with accepted FR rows and no roadmap, **When** the
   maintainer asks for the plan, **Then** `docs/roadmap.md` is written in the
   format, the walking skeleton comes first in Now, Could requirements are in Later
   as `deferred`, and `check_roadmap.py` passes.
2. **Given** `ready` items without an issue, **When** the skill proposes issues and
   the maintainer says yes, **Then** issues are created for at most three items and
   their numbers are written into the rows; **without** a yes, nothing is created.
3. **Given** a roadmap where an item is `ready` but its `after:` item is not
   `done`, or an `after:` names an unknown ID or forms a cycle, or
   `needs-clarification` has no `decide-at`, or an FR does not exist, **When** the
   check runs, **Then** it fails naming the row.
4. **Given** a product with `ui: none`, **When** the roadmap's stage list contains
   P1 or P2, **Then** the check fails.
5. **Given** an FR row that is not deprecated and appears in no roadmap item,
   **When** the check runs, **Then** it fails naming the FR.
6. **Given** a change request that drops a requirement, **When** the roadmap is
   refreshed, **Then** the affected item becomes `dropped` with the reason and the
   CR, and its ID is not reused.

### User Story 3 - The prototype is built and accepted against named sources (Priority: P1)

During P1 an agent implementing a prototype user story follows `af-prototype`
(build mode) in `web/`; at P2 the maintainer walks the product owner through the
prototype, and the skill writes `docs/ux/acceptance/prototype-vN.md` with the
commit shown, the outcome per user story and the source versions, and tags the
commit locally.

**Why this priority**: the acceptance record is the evidence that P3 derives
from; without the source versions a later document version silently changes the
basis (ADR-0023).

**Independent Test**: evals of `af-prototype` in a fresh product with `react`.

**Acceptance Scenarios**:

1. **Given** a `ready` prototype user story, **When** the agent plans it with the
   skill, **Then** the plan puts the schema in `src/domain`, the handler in
   `src/mocks/handlers`, the client in `src/api`, the UI in `src/features/<f>`, and
   an e2e test ending with axe; the stack's lint and tests pass.
2. **Given** the end of P1, **When** acceptance runs, **Then** the record lists
   every Now user story with its outcome and FR, the `develop` SHA, and the current
   `SRC-NN@vN` of every source the stories cite; `check_sources.py` passes; a local
   annotated tag `prototype-v1` points at the SHA and nothing is pushed.
3. **Given** the product owner asks for changes, **When** the record is written,
   **Then** each change becomes a proposal for `af-requirements` (a change
   request), and the skill ends by asking to run `af-roadmap`.
4. **Given** a product without a UI stack, **Then** `af-prototype` is not
   generated into it (US1).

### User Story 4 - A data model and a first contract are derived (Priority: P2)

At P3 `af-derive-model` turns `docs/domain-model.md` (and, with a UI, the
prototype's Zod schemas) into `docs/data-model.md` and `contracts/openapi.yaml`
0.x, validates the contract, and lists differences between the Zod schemas and
the contract for a decision.

**Why this priority**: the contract is the end of F1.11 and the start of the
backend; it is needed after the prototype stories.

**Independent Test**: evals of `af-derive-model` (one with a UI prototype, one
`ui: none` from a Postman source).

**Acceptance Scenarios**:

1. **Given** an accepted prototype and a domain model, **When** derivation runs,
   **Then** `docs/data-model.md` has an `erDiagram` and a column table per entity
   with origins, and `contracts/openapi.yaml` is OpenAPI 3.1 with `info.version`
   `0.x.y` that the validator accepts.
2. **Given** a Zod field that the contract types differently or makes optional,
   **When** derivation finishes, **Then** the agent lists the difference and asks
   which is right.
3. **Given** a `ui: none` product with an archived Postman collection, **When**
   derivation runs, **Then** the contract cites the source and no prototype is
   required.
4. **Given** P2 is not accepted (no acceptance record) in a UI product, **When**
   derivation is asked for, **Then** the skill refuses and names the missing gate.

### User Story 5 - The API has one canon (Priority: P2)

A product pull request that changes an OpenAPI draft under `specs/*/contracts/`
without changing `contracts/openapi.yaml`, or that adds an OpenAPI document
elsewhere, fails CI job `Contract`; an invalid canonical contract or one with a
remote `$ref` fails the same job.

**Why this priority**: ADR-0024 deferred this check to the first contract.

**Independent Test**: unit tests of `check_contract.py` with a temporary git
repository; the `Init smoke` runs it in a fresh product.

**Acceptance Scenarios**:

1. **Given** a branch that changes `specs/050-x/contracts/api.yaml` (with
   `openapi: 3.1.0`) only, **When** the check runs against the base, **Then** it
   fails naming the draft and `contracts/openapi.yaml`.
2. **Given** the same branch also changing `contracts/openapi.yaml`, **Then** the
   rule passes.
3. **Given** `web/openapi.json` with a top-level `openapi` key, **Then** the check
   fails naming the file.
4. **Given** a Markdown or UI-component contract under `specs/*/contracts/`,
   **Then** the rule is not triggered.
5. **Given** `contracts/openapi.yaml` with a `$ref` to `https://…` or failing
   structural validation, **Then** the check fails.

### User Story 6 - Glossary terms trace back to the sources (Priority: P3)

Product grilling writes `docs/GLOSSARY.md` with three columns; the Source terms
column links the canonical English term to the words used in the Polish or English
materials, with citations.

**Why this priority**: without it, a requirement in English loses the trace to a
Polish source term (pitfalls such as `receptura` → `formula`).

**Independent Test**: review of the reference and the migrated core glossary.

**Acceptance Scenarios**:

1. **Given** the product-level reference of `af-grilling`, **When** an agent writes
   a term, **Then** the row has three cells, the third citing `SRC-NN@vN` or `–`.
2. **Given** core `docs/GLOSSARY.md`, **Then** it has the third column with `–`.

### User Story 7 - A failed mock start is visible (Priority: P3)

When the mock service worker cannot start, the prototype shows an error message
instead of a blank page.

**Independent Test**: a unit test of the start-up function in the template;
`Template smoke`.

**Acceptance Scenarios**:

1. **Given** `worker.start` rejects, **When** the app starts, **Then** an element
   with `role="alert"` shows the error message and how to run without mocks, and
   the error is logged to the console.

### Edge Cases

- A skill scoped `kind:product stack:react` → OR: every product gets it.
- `docs/roadmap.md` missing in a product → `Roadmap` passes (the plan is made at the
  P0 → P1 gate); in core the roadmap is not in this format and the check is not run.
- The OpenAPI draft is deleted in a feature → a deletion is a change; the canon must
  change too.
- `contracts/openapi.yaml` does not exist and no draft changes → `Contract` passes.
- `gh` unavailable or not authenticated → `af-roadmap` writes the roadmap and prints
  the issue titles and bodies instead.
- A new source version arrives after the acceptance record → the record keeps the
  version it accepted; `af-intake` reports which records cite the old version.
- An acceptance tag `prototype-vN` already exists → the skill uses the next N and
  never moves a tag.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `factory sync` MUST select each skill by `metadata.scope` (selectors
  `org`, `kind:<core|product>`, `stack:<name>`, `type:<name>`, space-separated, OR;
  default `org`), with the same selector function as policies, and MUST fail on an
  unknown kind, unknown stack or malformed selector. Policies MAY use `kind:` too.
- **FR-002**: `af-intake`, `af-roadmap` and `af-derive-model` MUST be scoped
  `kind:product` and `af-prototype` `stack:react`; regenerated core files MUST drop
  the product skills.
- **FR-003**: Core MUST contain skill `af-roadmap` with its format reference
  (clarifications) and a step to create issues for at most three `ready` items only
  after the maintainer's yes.
- **FR-004**: Core MUST contain `scripts/ci/check_roadmap.py` (managed into
  products, job `Roadmap` in product CI) implementing the checks of the
  clarifications, including FR coverage, passing when `docs/roadmap.md` is absent.
- **FR-005**: Core MUST contain skill `af-prototype` with a build mode and an
  acceptance mode; the acceptance record format (`docs/ux/acceptance/prototype-vN.md`)
  lives in its references; it creates a local annotated tag `prototype-vN` and
  never pushes it without approval.
- **FR-006**: Core MUST contain skill `af-derive-model` v0 with the format of
  `docs/data-model.md` (reading `docs/domain-model.md` in the format kept by
  `af-grilling`) and the contract rules (OpenAPI 3.1, `info.version` 0.x.y, no remote
  `$ref`), the validator command with the pin, the Zod ↔ OpenAPI checklist and the
  P2 gate for UI products.
- **FR-007**: Core MUST contain `scripts/ci/check_contract.py` (managed, job
  `Contract` in product CI) implementing the canon rule against a base ref, the
  single-location rule, the remote `$ref` rule, and structural validation of
  `contracts/openapi.yaml` with the pinned validator when the file exists.
- **FR-008**: Each new skill MUST ship `evals/evals.json` with three to five cases
  (clarifications); the evals MUST be run and the results recorded in
  `specs/041-stage-skills-p0-p3/`.
- **FR-009**: `af-grilling`'s product-level reference MUST define the three-column
  GLOSSARY and bilingual questions; core `docs/GLOSSARY.md` MUST be migrated.
- **FR-010**: `stacks/react/template/src/main.tsx` MUST render a visible error when
  mocking fails to start, covered by a unit test.
- **FR-011**: The register MUST add FR-14, FR-15, FR-16 and NFR-09; ADR-0025 and
  ADR-0026 MUST be added as `proposed` with index rows; core `docs/structure.md`,
  `docs/tech.md` (validator pin), the common template's `docs/structure.md` and
  `AGENTS.md` (product checks) MUST describe the skills, scopes and new checks.
- **FR-012**: Generator tests MUST cover skill selection (US1), and script tests
  MUST cover each acceptance scenario of US2 (3, 4, 5) and US5.

### Key Entities

- **Skill scope**: `metadata.scope` of a skill; a set of selectors matched against
  the profile (kind, stacks, type).
- **Roadmap**: `docs/roadmap.md`; stage and gate, items (epic `E<n>`, user story
  `US-<nn>`) with FR, `after:`, state, issue and notes, in horizons Now, Next,
  Later.
- **Acceptance record**: `docs/ux/acceptance/prototype-vN.md`; the commit, outcome
  per user story and the source versions accepted.
- **Data model**: `docs/data-model.md`; entities, columns and origins.
- **Contract**: `contracts/openapi.yaml`, the only API canon; drafts under
  `specs/<feature>/contracts/`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 80 % of eval cases pass per new skill on the first recorded
  run, and every failed case has a follow-up or a fix in this feature.
- **SC-002**: Core's generated `.claude/skills/` contain no product-scoped skill, and
  a product with `react` contains all `af-*` skills; `factory sync --check` passes.
- **SC-003**: Every acceptance scenario of US1, US2 (3, 4, 5) and US5 has an automated
  test that fails without the implementation.
- **SC-004**: All checks listed in `AGENTS.md` pass on the branch, including the
  `Init smoke` steps and the template smoke.

## Assumptions

- The router (`af-factory`, `factory status --json`) comes with F1.4 PR 4 and reads
  the Stage section; this feature only fixes its format.
- The constitution rule for the canon comes with the base preset (F1.6 PR 4).
- `gh` is installed and authenticated where issues are created; otherwise the
  skill degrades to printing the issues.
- `uv` is available on developer machines (core already requires it) and is set up
  in product CI with the same pinned action as core CI; the validator runs through
  `uvx` with an exact pin.
- Evals are run by sub-agents with only the product directory as context; their
  grading follows each case's expectations.
