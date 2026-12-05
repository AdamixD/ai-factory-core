# Feature Specification: Stage skill eval follow-ups – change request register, stateless data model, eval fixture

**Feature Branch**: `feat/46-stage-eval-follow-ups`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #46: the follow-ups found by the evals of the stage skills
(`specs/041-stage-skills-p0-p3/evals-results.md`, section Findings): change
requests have no register or ID format; nobody updates `docs/domain-model.md`
after a change request; `data-model-format.md` assumes tables; the eval fixture
cannot exercise issue creation after a yes nor the Zod ↔ contract comparison end
to end. Cites FR-06, FR-14, FR-15, FR-16, NFR-02, NFR-05; ADR-0006, ADR-0007,
ADR-0019, ADR-0025. Adds FR-18 and ADR-0028.

## Clarifications

### Session 2026-11-30 (maintainer, feature grilling before specify)

- Q: What is a change request? → A: An addition, change or withdrawal of an FR or
  NFR after the baseline (the requirements accepted at P0b), whatever its origin
  (prototype acceptance, a new source version, the product owner). It is not a
  pull request type: it travels in a `docs` pull request (lean path) and later
  gives rise to `feat` work. A prototype that does not meet an existing FR is a
  `fix`, not a change request.
- Q: Identity and place of change requests? → A: Own IDs `CR-NNN` (the next free
  ID on `develop`, like FR and ADR; a collision is renumbered as in NFR-05) in a
  new register `docs/requirements/changes.md`, append-only, `merge=union`.
  Product knowledge keeps its own IDs; a GitHub issue is only a cross-level
  reference (column Issue). History (`changes.md`) stays apart from the current
  state (`requirements.md`), so the register that specs read does not grow with
  history.
- Q: Format? → A: `| ID | Change | Type | Requirements | Origin | Impact | Issue | Status |`.
  Type `add`, `change` or `withdraw`; Requirements for example `FR-06 → FR-09`,
  `FR-10` or `FR-08`; Origin for example `prototype-v1 (2026-12-10), product
  owner`; Impact names the roadmap items, GLOSSARY and domain model, and contract
  touched; Issue `#N` or `–`; Status `proposed → accepted | rejected`, where
  `accepted` and `rejected` are set only on the maintainer's explicit instruction.
  Progress of the implementation stays in the FR statuses and the roadmap.
- Q: ADR? → A: Yes, a new ADR (`proposed`) for the change request convention.
- Q: Who updates `docs/domain-model.md` and `docs/GLOSSARY.md` after a change
  request? → A: `af-requirements`, as a step of the change request operation: when
  the change alters a term, a relationship or a lifecycle, it updates both in the
  same pull request by the rules of `af-grilling/references/product-level.md` and
  names them in Impact. `product-level.md` says that a change request is
  product-level grilling.
- Q: CI? → A: `scripts/ci/check_doc_ids.py` (managed, CI `Document IDs`): (a) CR
  IDs in `changes.md` are unique; (b) every `CR-NNN` cited in
  `docs/requirements/requirements.md`, `docs/roadmap.md` and
  `docs/ux/acceptance/*.md` has a row in `changes.md`; (c) every FR or NFR in the
  Requirements column of `changes.md` exists in the register. Only those files are
  scanned: examples in ADRs, specs and skills are not citations. Unit tests for
  the check; `check_roadmap.py` is unchanged.
- Q: A stateless service in `data-model-format.md`? → A: A section
  `Computed values` (field, type, null, constraint, origin, plus a `Computed from`
  line), usable in any product; a product without stored entities states
  `No stored entities` instead of the `erDiagram`; a concept owned by another
  product (a formula referenced by id) is a reference, not a table.
- Q: Eval fixture? → A: A `gh` stub (a log of calls, `issue create`,
  `issue list`, `pr list`) and a built prototype in the states `p2`,
  `p2-new-source` and `p3` (Zod schemas and MSW handlers committed before the
  tag; `raw-material.ts` carries the deliberate mismatch that the
  `pl-zod-mismatch` case needed as manual setup); a new `af-roadmap` case for
  issue creation after a yes.
- Q: Evals for `af-requirements`? → A: Yes, two cases (English and Polish): a
  change request with a domain-model impact, and a withdrawal without one.
- Q: Agent's proposals (confirmed with the grounded input)? → A: FR-18 in the
  core register (`proposed`); core gets its own empty `docs/requirements/changes.md`
  (`af-requirements` runs in core and in products); the product template gets the
  file and the `merge=union` line, and the register template's header points to
  it. `af-prototype`'s record cites `CR-NNN` in "Changes requested", and the
  change requests are recorded (`proposed`) through `af-requirements` in the same
  `docs` pull request as the record. A `dropped` roadmap item after a change
  request cites its `CR-NNN`. Fixture state `p1-cr` gets `CR-001` (FR-06 →
  FR-09). The affected evals are re-run with sub-agents in fresh fixture products
  and recorded in this spec directory; `specs/041-…/evals-results.md` stays as it
  is (a closed spec).

### Session 2026-11-30 (maintainer, after the eval run)

- Q: Does an instruction to deprecate or withdraw the rows of a change request
  also accept it? → A: Yes. Accepting a change request and deprecating the rows it
  replaces or withdraws are one decision: either instruction sets the CR to
  `accepted` and those rows to `deprecated`; rows it adds stay `proposed` until
  the maintainer accepts their wording.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A change request has an ID and a record (Priority: P1)

After the baseline, the product owner changes what the product must do (at the
prototype walkthrough, through a new source version or directly). The maintainer
asks `af-requirements` to record it. The skill appends a row `CR-NNN` to
`docs/requirements/changes.md` with the type, the requirements affected, the
origin, the impact and the status `proposed`, writes the FR or NFR rows the change
needs, and cites the CR in the Source of the new rows. `af-prototype` cites the CR
in the acceptance record; `af-roadmap` cites it in a `dropped` item.

**Why this priority**: agents in the evals asked where `CR-NNN` comes from; three
skills already cite change requests without a definition, and F1.11 runs P0–P3 on
formula-maker with core skills only.

**Independent Test**: the `af-requirements` evals in a fresh fixture product; the
`af-roadmap` case `en-change-request` and the `af-prototype` case `pl-acceptance`
re-run.

**Acceptance Scenarios**:

1. **Given** an accepted FR-06 and the product owner's request to replace it,
   **When** the maintainer asks to record the change and instructs to deprecate
   FR-06, **Then** `changes.md` has `CR-001` of type `change` with `FR-06 → FR-09`,
   FR-09 is appended `proposed` with the source citing `CR-001; replaces FR-06`,
   FR-06 is `deprecated (→ FR-09)`, and the CR is `accepted` (the instruction to
   deprecate FR-06 accepts the change).
2. **Given** a requirement the product owner no longer wants, **When** the change
   is recorded, **Then** the CR has type `withdraw`, the row's source gets
   `; withdrawn: <reason> (CR-NNN)` and the status only changes on instruction.
3. **Given** a product whose `changes.md` already holds `CR-001` on `develop`,
   **When** a new change request is recorded, **Then** it gets `CR-002`.
4. **Given** an acceptance walkthrough where the product owner changes a
   requirement, **When** `af-prototype` writes the record, **Then** each line of
   "Changes requested" starts with a `CR-NNN` that has a row in `changes.md`.
5. **Given** a roadmap item that no longer applies after a change request, **When**
   `af-roadmap` refreshes the plan, **Then** the item is `dropped` with the reason
   and the `CR-NNN`.

---

### User Story 2 - CI keeps change request references whole (Priority: P1)

CI `Document IDs` rejects a duplicate CR ID, a CR cited in the register, the
roadmap or an acceptance record that has no row, and a requirement named in
`changes.md` that is not in the register.

**Why this priority**: renumbering after a parallel pull request took the same ID
(NFR-05) must update every citation; agents copy examples literally and can invent
IDs.

**Independent Test**: unit tests of `check_doc_ids.py` with temporary
repositories.

**Acceptance Scenarios**:

1. **Given** `changes.md` with two rows `CR-002`, **When** the check runs, **Then**
   it fails naming the duplicate.
2. **Given** `docs/roadmap.md` Notes citing `CR-007` and no such row, **When** the
   check runs, **Then** it fails naming the file and the ID; the same for the
   register's Source column and an acceptance record.
3. **Given** a CR row whose Requirements column names `FR-42`, absent from the
   register, **When** the check runs, **Then** it fails naming the CR and the FR.
4. **Given** an ADR or a spec that mentions `CR-001` as an example, **When** the
   check runs, **Then** it does not fail.
5. **Given** a repository without `changes.md` and without CR citations, **When**
   the check runs, **Then** it passes; with a citation but no file, it fails.

---

### User Story 3 - The domain model follows a change request (Priority: P2)

When a change request alters a term, a relationship or a lifecycle (for example
variants A/B instead of linear versions), `af-requirements` updates
`docs/GLOSSARY.md` and `docs/domain-model.md` in the same pull request and names
them in the CR's Impact; a change that alters neither leaves them untouched.

**Why this priority**: the data model and the contract (P3) are derived from the
domain model; a stale model makes P3 derive the old behaviour.

**Independent Test**: the two `af-requirements` evals (one with and one without a
domain impact).

**Acceptance Scenarios**:

1. **Given** the change from linear versions to variants, **When** it is recorded,
   **Then** the GLOSSARY has the term *variant*, the domain model's lifecycle
   describes variants, and Impact names both.
2. **Given** the withdrawal of the allergen report, **When** it is recorded,
   **Then** the GLOSSARY and the domain model are unchanged and Impact names the
   roadmap only.

---

### User Story 4 - A stateless service has a data model (Priority: P2)

For a product that stores nothing (pricing-service computes prices on request),
`af-derive-model` writes `docs/data-model.md` with `No stored entities` and a
`Computed values` section with the returned fields, their origins and what they
are computed from; a concept owned by another product appears as a reference.

**Why this priority**: the eval produced an ad hoc model of returned values; F2.1
services need one format.

**Independent Test**: the `af-derive-model` case `en-service-from-postman` re-run.

**Acceptance Scenarios**:

1. **Given** the `service-p3` product, **When** the agent derives the model,
   **Then** `docs/data-model.md` has no `erDiagram`, states `No stored entities`,
   and has a `Computed values` section for the price with a `Computed from` line
   and an origin per field.
2. **Given** a product with stored entities and a computed value, **When** the
   model is derived, **Then** both the tables and the `Computed values` section
   are present.

---

### User Story 5 - Evals exercise issue creation and the prototype comparison (Priority: P3)

The eval fixture provides a `gh` stub that records calls and answers
`issue create`, `issue list` and `pr list`, and the states `p2`, `p2-new-source`
and `p3` contain prototype code (Zod schemas and MSW handlers) at the accepted
commit. A new `af-roadmap` case creates issues after the maintainer's yes, and
the `af-derive-model` cases compare the contract with the prototype's schemas.

**Why this priority**: it turns two eval limitations into tested behaviour; the
skills themselves work without it.

**Independent Test**: running the fixture for every state; the re-run evals.

**Acceptance Scenarios**:

1. **Given** the state `p1` with the stub on `PATH`, **When** the maintainer says
   yes to the proposed issues, **Then** the stub log shows at most three
   `issue create` calls with titles `<ID> <item>` and the rows carry the returned
   numbers.
2. **Given** the state `p3`, **When** the agent derives the contract, **Then** it
   compares the contract with `web/src/domain/*.ts` at the tag `prototype-v1` and
   lists the differences of `raw-material.ts` without a manual setup step.
3. **Given** any state, **When** the fixture runs, **Then** it ends with
   `{"ok": true}` and the product passes CI `Sources`, `Roadmap`, `Contract` and
   `Document IDs` (except `p1-cr`'s roadmap, as before).

### Edge Cases

- Two pull requests add `CR-003` in parallel → the second fails `Document IDs`
  after the train updates it; it renumbers its row and every citation (NFR-05).
- A change request is rejected → its row stays with status `rejected`; the FR rows
  it proposed are not written, or are withdrawn.
- One change request touches several requirements → one row; Requirements lists
  them comma-separated (`FR-06 → FR-09, FR-07`).
- A change request comes in before the baseline (requirements still `proposed`) →
  it is not a change request; the rows are edited through the usual operations.
- A product without a roadmap or acceptance records → only the register is scanned.
- `gh` unavailable → `af-roadmap` prints the issues, as before; the stub is only for
  evals.
- The stub receives a subcommand it does not know → it logs it and exits non-zero,
  so a grader sees it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `af-requirements` MUST define a change request operation: classify
  (a change after the baseline), number (`CR-NNN`, next free on `develop`), write
  the row in `docs/requirements/changes.md` with the format of the clarifications,
  write the FR or NFR rows citing the CR in Source, update GLOSSARY and domain model
  when the change alters a term, relationship or lifecycle, and apply the status
  rules (`accepted`, `rejected` only on instruction). The format lives in a
  reference file of the skill.
- **FR-002**: The common product template and core MUST contain
  `docs/requirements/changes.md` with the table header and rules, with
  `merge=union` in `.gitattributes`; the register template's header MUST point to
  it.
- **FR-003**: `af-grilling/references/product-level.md` MUST state that a change
  request is product-level grilling and that `af-requirements` writes the domain
  model change in the same pull request.
- **FR-004**: `af-prototype`'s acceptance record format and hand-over step MUST
  cite `CR-NNN` for each change requested, recorded through `af-requirements`;
  `af-roadmap`'s format MUST cite the `CR-NNN` of `changes.md` for a `dropped`
  item after a change request.
- **FR-005**: `scripts/ci/check_doc_ids.py` MUST implement checks (a), (b) and (c)
  of the clarifications, scanning only the named files, and MUST pass when there is
  no `changes.md` and no citation.
- **FR-006**: `skills/af-derive-model/references/data-model-format.md` MUST define
  the `Computed values` section, the `No stored entities` case and references to
  concepts owned by another product; the skill's step 4 MUST accept computed
  values as done.
- **FR-007**: The eval fixture MUST provide a `gh` stub (outside the product's
  tracked files) and prototype code in the states `p2`, `p2-new-source` and `p3`;
  `p1-cr` MUST include `CR-001`; the eval setups MUST say how to use the stub.
- **FR-008**: `skills/af-requirements/evals/evals.json` MUST hold two cases
  (clarifications); `af-roadmap` MUST gain a case for issue creation after a yes;
  `pl-zod-mismatch` MUST drop its manual setup.
- **FR-009**: The affected evals MUST be re-run with sub-agents in fresh fixture
  products and the results recorded in `specs/046-stage-eval-follow-ups/`.
- **FR-010**: The register MUST add FR-18; ADR-0028 MUST be added as `proposed`
  with its index row; `docs/structure.md` of core and of the common template MUST
  name `changes.md`.
- **FR-011**: Unit tests MUST cover each acceptance scenario of US2.

### Key Entities

- **Change request**: a row `CR-NNN` of `docs/requirements/changes.md`; type,
  requirements affected, origin, impact, issue and status.
- **Computed value**: a value a product returns without storing it; fields with
  types, constraints and origins, and what it is computed from.
- **`gh` stub**: an executable used only by evals, which logs its calls and
  simulates the GitHub CLI subcommands the skills use.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every re-run and new eval case passes, or a failed case has a fix in
  this feature or a recorded follow-up; at least 80 % per skill.
- **SC-002**: Every acceptance scenario of US2 has a unit test that fails without
  the implementation.
- **SC-003**: The fixture creates every state without error, and the CI checks
  named in US5 pass in each.
- **SC-004**: All checks listed in `AGENTS.md` pass on the branch, including the
  `Init smoke` steps.

## Assumptions

- Product grilling and the decisions it needs happen before the change request is
  recorded; the evals put the decisions in the prompt because sub-agents cannot
  ask.
- `gh` is the GitHub CLI the skills call; the stub implements only the
  subcommands the stage skills use.
- The prototype code in the fixture is minimal and compiles against the `react`
  template; it is not a reference implementation.
- Updating `docs/data-model.md` and the contract after a change request at P4 is a
  later feature.

## Sources

| Source | Reference | Used for |
|---|---|---|
| #46 | issue body, 2026-11-30 | scope and grilling decisions |
| spec 041 | `specs/041-stage-skills-p0-p3/evals-results.md`, section Findings | the four follow-ups |
| FR-06, FR-14, FR-15, FR-16, NFR-02, NFR-05 | requirements register | register, roadmap, acceptance, derivation, ID rules |
| ADR-0003, ADR-0007, ADR-0019, ADR-0025 | Decision Outcome | union merge, ID format, lean path, product stages |
| `skills/af-requirements`, `af-roadmap`, `af-prototype`, `af-derive-model`, `af-grilling` | SKILL.md and `references/` at `9d9614d` | the formats and steps changed here |
