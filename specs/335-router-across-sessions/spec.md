# Feature Specification: Router across sessions

**Feature Branch**: `feat/335-router-across-sessions`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #335 (type Task, roadmap T-22, epic E4 #277): process fixes Part 2 of #203 –
C-6 on `docs/` branches, ID allocation on parallel branches, ADR `proposed` visibility, C-7
`docs/product.md` in products; closes #321. Decisions D1–D4 settled at the feature grilling with
the maintainer on 2026-12-08 (relayed by the coordinating session).

## Clarifications

### Session 2026-12-08 (feature grilling, the maintainer's answers)

- Q (D1): What is a product's `docs/product.md`, who writes it and when? → A: the "why" part of a
  PRD, at most one page: problem, users, North Star and input metrics, goals, scope, non-goals,
  constraints (repository visibility, data, platform), links to the requirements register and the
  roadmap; no feature list (features live in FR rows). Product-level `af-grilling` writes it at P0b,
  after intake and before `af-requirements`, so every FR traces to a goal; change-request grilling
  checks scope against it; a change request that changes goals, scope or users updates it. A
  product without it backfills it in a small `docs/` pull request at its next work, the router
  naming that step. Written only from the product's own sources and the product owner's answers.
  The format lives in `af-grilling`'s `references/`. The bootstrap runbook no longer reads
  visibility from it.
- Q (D2): How are new IDs allocated on parallel branches? → A: a script `scripts/next_id.py`
  prints the next free ADR / FR / NFR / CR / E / US / T ID as one above the highest on
  `origin/develop` and on the heads of every open pull request; `af-adr`, `af-requirements` and
  `af-roadmap` run it before writing a new ID; IDs for branches not yet pushed are allocated by
  whoever coordinates parallel sessions (`AGENTS.md`).
- Q (D3): Visibility or a gate for `proposed` ADRs? → A: visibility without a gate, in core and
  products: the router reports the `proposed` ADR IDs and the `proposed` FR/NFR IDs, `af-factory`
  names them beside the next work, `af-pr` lists the ADRs and rows a pull request adds as
  `proposed` in its description (non-blocking); recorded in a new ADR-0069 (`proposed`).
- Q (D4): What does the router say when FR rows are `proposed` and none `accepted`? → A:
  `af-requirements` – "ask the maintainer to accept or change FR-…" with the IDs, instead of
  product-level grilling again; on a product's `docs/` branch with no roadmap the P0 step comes
  before `af-pr`; an `af-factory` eval covers both.
- Q (D1, follow-up at clarify): Does the profile get a visibility key for the bootstrap runbook?
  → A: no new key (the maintainer, 2026-12-08): the runbook asks the maintainer before the first
  push, and product grilling records the answer under Constraints in `docs/product.md`; no change
  to `generator/factory/init.py` or the profile schema.
- Traced (#203): the suspected collision ADR-0056 (#166) / ADR-0057 (#172) was none – #172 was
  opened after #166 merged and planned ADR-0057 from its spec.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The router leads through P0 without a loop (Priority: P1)

A product owner finished product grilling; the requirement rows are recorded as `proposed`. They
ask the router what next, on `develop` or on the `docs/` branch that carries the rows.

**Why this priority**: today the router sends them back to grilling forever (C-6), and on a
`docs/` branch it always says "open the pull request", whatever P0 step the branch is in.

**Independent Test**: `scripts/tests/test_factory_status.py` and the `af-factory` evals on a
product at P0b with `proposed` rows, on `develop` and on a `docs/` branch.

**Acceptance Scenarios**:

1. **Given** a product with archived sources, no roadmap and FR rows that are all `proposed`,
   **When** the router runs on `develop`, **Then** the next step is `af-requirements` asking the
   maintainer to accept or change the named rows (FR-01, FR-02, …), not product-level grilling.
2. **Given** the same product on a `docs/` branch, **When** the router runs, **Then** it names the
   same P0 step first and `af-pr` after it.
3. **Given** a product on a `docs/` branch with accepted rows and no roadmap, **When** the router
   runs, **Then** it names `af-roadmap` before `af-pr`.
4. **Given** a product with no FR row at all, **When** the router runs, **Then** it names
   product-level grilling and `af-requirements`, as before.

---

### User Story 2 - Pending decisions are visible (Priority: P1)

The maintainer asks what next on `develop`, in core or a product.

**Why this priority**: ADR-0054 merged `proposed` and waited unseen; core holds 15 `proposed` (14 FR, 1 NFR)
requirement rows today that nobody is reminded of.

**Independent Test**: `scripts/tests/test_factory_status.py`; the `af-factory` eval on core.

**Acceptance Scenarios**:

1. **Given** ADRs and FR/NFR rows with status `proposed`, **When** the router runs with `--json`,
   **Then** the document lists their IDs.
2. **Given** that state on `develop` with a ready item, **When** the router answers, **Then** it
   names the next item and, beside it, the `proposed` ADRs and rows to accept or reject; nothing
   is blocked.
3. **Given** a branch that adds a `proposed` ADR or row, **When** `af-pr` prepares the pull
   request, **Then** the description lists them as waiting for the maintainer's decision; the pull
   request is not held back.

---

### User Story 3 - Parallel sessions take different IDs (Priority: P2)

Two sessions each add an ADR or a requirement on parallel branches.

**Why this priority**: today both take the same next number, CI sees the clash only after the
merge train updates the second branch, and the fix is a renumber of every citation.

**Independent Test**: `scripts/tests/test_next_id.py` with a stubbed GitHub.

**Acceptance Scenarios**:

1. **Given** `origin/develop` with ADR-0068 and an open pull request that adds ADR-0069, **When**
   `next_id.py` runs, **Then** it prints ADR-0070.
2. **Given** an open pull request that adds FR-43 to the register, **When** `next_id.py` runs,
   **Then** the next FR is FR-44; NFR, CR, epic, user story and task IDs follow the same rule.
3. **Given** GitHub is unavailable or `--offline`, **When** `next_id.py` runs, **Then** it prints
   the IDs from `origin/develop` and the working tree and says that open pull requests were not
   read.
4. **Given** `af-adr`, `af-requirements` or `af-roadmap` writes a new ID, **When** it picks the
   number, **Then** it takes it from `next_id.py`.

---

### User Story 4 - A product says why it exists (Priority: P2)

A product reaches P0b; later a reviewer and a change request need the product's goals, users and
scope.

**Why this priority**: `af-grilling`, the UI review references and the bootstrap runbook read
`docs/product.md`, but nothing writes it (#321; ADR-0022 says its skill creates it).

**Independent Test**: the `af-grilling` reference and the router tests; the `af-code-review` eval
fixture.

**Acceptance Scenarios**:

1. **Given** product-level grilling at P0b, **When** it settles the product, **Then** it writes
   `docs/product.md` in the format of `af-grilling`'s reference before the requirements are
   recorded.
2. **Given** a product with a roadmap and no `docs/product.md`, **When** the router runs on
   `develop`, **Then** it names the backfill step (product-level grilling, a small `docs/` pull
   request) beside the next work.
3. **Given** a change request that changes goals, scope or users, **When** it is recorded,
   **Then** `docs/product.md` changes in the same pull request.
4. **Given** the bootstrap runbook, **When** the maintainer chooses the repository visibility,
   **Then** the runbook asks (no product file exists yet) and product grilling records the answer
   under constraints.

### Edge Cases

- A register without a status column or with an unknown status: such rows count neither as
  accepted nor as proposed (unchanged).
- Core on a `docs/` branch: core always has a roadmap, so the lean step stays `af-pr`.
- An open pull request whose head cannot be read (deleted fork): `next_id.py` names it and goes on.
- A deprecated row or a `dropped` roadmap item keeps its ID taken.
- A product created before this change has no `docs/product.md`: the router names the backfill
  but nothing blocks.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The router MUST report the IDs of `proposed` ADRs and of `proposed` FR/NFR rows in
  its JSON document (schema 1, additive) (D3).
- **FR-002**: On a protected branch with no roadmap, when FR rows exist and none is accepted, the
  router MUST name `af-requirements` asking the maintainer to accept or change the named rows
  (D4).
- **FR-003**: On a product's `docs/` branch with no roadmap, the router MUST name the P0 step of
  `develop` first and `af-pr` after it (D4, C-6).
- **FR-004**: On `develop` with a roadmap, the router MUST name the `proposed` ADRs and rows
  beside the next work, without a gate (D3).
- **FR-005**: On a product's `develop` with a roadmap and no `docs/product.md`, the router MUST
  name its backfill beside the next work (D1).
- **FR-006**: `scripts/next_id.py` MUST print the next free ID of each kind (ADR, FR, NFR, CR, E,
  US, T) as one above the highest on `origin/develop`, the working tree and every open pull
  request's head; `--offline` and an unavailable GitHub MUST fall back to the local sources and
  say so (D2). It MUST reach products as a managed file.
- **FR-007**: `af-adr`, `af-requirements` and `af-roadmap` MUST take new IDs from `next_id.py`;
  `AGENTS.md` and the product's hand-written `AGENTS.md` part MUST say that IDs for branches not
  yet pushed are allocated by whoever coordinates parallel sessions (D2).
- **FR-008**: `af-pr` MUST list the ADRs and requirement rows a pull request adds as `proposed`
  in its description, non-blocking (D3).
- **FR-009**: ADR-0069 (`proposed`) MUST record the visibility rule and the ID allocation rule.
- **FR-010**: `af-grilling` MUST hold the format of a product's `docs/product.md` in its
  `references/` and its product-level reference MUST write it at P0b before the requirements;
  `af-requirements` MUST update it with a change request that changes goals, scope or users (D1).
- **FR-011**: The bootstrap runbook MUST ask for the repository visibility instead of reading
  `docs/product.md`; only its visibility part changes (steps 2 and 7 belong to #320).
- **FR-012**: The `af-code-review` eval fixture MUST NOT give `docs/product.md` a feature list.
- **FR-013**: The `af-factory` evals MUST cover the C-6 cases (FR-002, FR-003) and the visibility
  of `proposed` decisions.
- **FR-014**: `docs/tech.md`, `docs/structure.md`, `docs/GLOSSARY.md` as needed, the router's
  status reference and the roadmap row T-22 MUST follow.

### Key Entities

- **Product description** (`docs/product.md`): the "why" of a product, one page, owned by
  `af-grilling`.
- **Pending decision**: an ADR or a requirement row with status `proposed`.
- **Document ID**: ADR-NNNN, FR-NN, NFR-NN, CR-NNN, E<n>, US-NN, T-NN; never reused.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product at P0b with only `proposed` rows gets a step other than grilling in 100 %
  of router runs, on `develop` and on a `docs/` branch.
- **SC-002**: Every `proposed` ADR and requirement row is named by the router on `develop`.
- **SC-003**: With one open pull request holding the next ADR, a second session is offered a
  different number on its first try.
- **SC-004**: Every reader of a product's `docs/product.md` has a writer; #321 closes.

## Assumptions

- Reading an open pull request's register files goes through `gh` (no fetch of every head).
- Core's own `docs/product.md` (D-9, "now" and "planned") is T-24, not this change.
- The managed list in `stacks/common/stack.yaml` gains one line; other tracks may append there too
  (the train's update resolves it).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #335 | 2026-12-08 | scope of T-22 |
| #203 | Part 2, open questions | C-6, ID allocation, ADR visibility, C-7 |
| #321 | 2026-12-08 | `docs/product.md` referenced but never created |
| ADR-0003 | accepted | union merge of the registers, duplicates caught by CI |
| ADR-0022 | accepted | `docs/` files created by their skill; the router names the step |
| ADR-0033 | accepted | router as dispatcher holding the gates |
| ADR-0044 | accepted | core's roadmap and the items' context |
| ADR-0046 | accepted | repository visibility of pilots |
| ADR-0054 | accepted | the `proposed` ADR that waited unseen |
| T-22 | `docs/roadmap.md` E4 | the roadmap item |
