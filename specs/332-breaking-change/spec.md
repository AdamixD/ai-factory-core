# Feature Specification: One definition of a breaking change, and a check that it carries `!`

**Feature Branch**: `feat/332-breaking-change`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #332 (type Task, epic E4 #277): the deferred review findings of #313 that fall
due at core's next stage move (ADR-0054, ADR-0059) – R3-6 (the notes separators of
`docs/roadmap.md`), R4-2 ("a DDL change is breaking" has no check, and the 0.y.z rule would
release a DDL fix on the v0.3.x line as v0.4.0), R4-3 (`docs/runbooks/product-sync.md` §4
contradicts ADR-0068 point 6), R4-4 and R4-5 – and the scope the maintainer added on 2026-12-08:
one definition of a breaking change for products that sync core, and a check that a breaking
change carries `!`. R3-7 was done in #362. Decisions Q1–Q6 and F1–F4 settled at the feature
grilling with the maintainer on 2026-12-08, relayed by the coordinating session.

## Clarifications

### Session 2026-12-08 (feature grilling, the maintainer's answers)

- Q (Q1, F1): Where does the definition live? → A: the maintainer: "to ma być stosowane zarówno
  w core jak i products" (it applies in core and in products). A new ADR-0074 holds one
  definition with two consumer lists (core → the products that sync it; a product → its
  consumers); `policies/git` carries it to products as GR-GIT-008 (SHOULD, judgement) and
  GR-GIT-009 (MUST, the deterministic signals); NFR-12 through CR-013 (add). NFR-07 and
  GR-GIT-001 are unchanged. ADR-0068 and ADR-0060 stay as written; ADR-0074 refines them.
- Q (Q2): What is breaking for products that sync core? → A: the seven categories: a managed or
  generated file removed, renamed or moved; a `.factory/factory.yaml` key removed, renamed,
  newly required or changed in meaning; a format the product writes gains a required element or
  loses an accepted one; generated output of an unchanged input changes so the product needs a
  change (DDL → migration); a check in the product's CI gets stricter; a skill or command the
  product calls is removed, renamed or needs other inputs; a capability goes from `provides:` or
  a tool pin rises a major version the product's code uses. Not breaking: new optional keys, new
  files or skills, new warnings, documentation.
- Q (F2): What is breaking for a product? → A: a change that needs a change from its API clients
  or calling services (contract), its data in production (DDL outside expand/contract) or its
  operators (a required environment variable). Always, from the first day: before contract 1.0.0
  and before production too; ADR-0039's contract-major rule is unchanged.
- Q (Q3, F3): How is a breaking change found without `!`? → A: one managed script
  `scripts/ci/check_breaking.py` (standard library), a step of the `Commit messages` job in core
  and in the managed `ci.yml` of products; the signals are chosen by `kind:`; deterministic
  signals FAIL without `!`, heuristic ones WARN; a line `Not breaking: <reason>` in the
  description turns a FAIL into a notice; `!` without a signal passes; `check_commits.py` is
  unchanged; `scripts/release.py` gets no new gate.
- Q (Q4): The 0.y.z rule (R4-2)? → A: unchanged – a breaking change always raises the minor
  version, a fix included; `cliff.toml` gets a comment only. A version the roadmap names for an
  epic means the release that ships it.
- Q (Q5, R4-3): The sync of a breaking core change? → A: as ADR-0068: a breaking core change the
  product must answer in the same merge is taken on the full path in the sync pull request;
  other product changes stay separate pull requests after the sync. Fix `product-sync.md` §4,
  ADR-0074 refines that consequence of ADR-0064, and CR-009's impact lists the runbook.
- Q (Q6): R4-4 and R4-5? → A: R4-4 (E7 an area epic with user stories in Next) stays open: it is
  the E7 row or the roadmap format of `af-roadmap`, the coordinator's, best at the move to KM4.
  R4-5 (#314's description cites ADR-0064 twice) was fixed in that description by the
  coordinator.
- Q (F4): Is this pull request breaking? → A: yes, by category 5 (a check in a product's CI gets
  stricter): the title carries `!`.
- Q (coordination): R3-6 → A: fix the separators in every listed row, US-27's included.

### Session 2026-12-08 (technical answers within the decisions, recorded by the agent)

- Q: Which pull requests run the check? → A: those into `develop`; a pull request into `main`
  (a release or a hotfix) carries changes that were checked on their way into `develop`.
- Q: What is the diff? → A: from the merge base of the base and the head, so a base that moved
  on adds no signal.
- Q: How does the script tell core from a product? → A: `kind:` of `.factory/factory.yaml` at the
  head; a repository without the file or the key is a product.
- Q: What does a WARN in core cover? → A: W1 a workflow, a `scripts/ci/` script or a
  `scripts/data_model*.py` that a `managed:` list names, or a workflow or script under
  `stacks/*/managed/`; W2 a managed schema; W3 a policy gains a `MUST`; W4
  `generator/factory/profile.py`; W5 an expected DDL that changes with its model.
- Q: How is the description passed? → A: `--body=<text>` (the `=` form, so a description that
  starts with `-` is not read as an option) or `--body-file`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A core change that breaks products cannot land unmarked (Priority: P1)

The maintainer merges a core change that changes the generated DDL, drops a managed file or a
skill; the changelog lists it as **Breaking:**, the version rises by the minor, and products see
it in the sync pull request.

**Why this priority**: R4-2 and the maintainer's scope: today such a change lands as Added or
Fixed, and products get no warning.

**Independent Test**: `scripts/tests/test_check_breaking.py`, class `CoreSignals`.

**Acceptance Scenarios**:

1. **Given** a core pull request that changes `<dir>/expected/schema.sql` and not its model,
   **When** its title has no `!`, **Then** `Commit messages` fails naming S1 and ADR-0068.
2. **Given** a core pull request that removes a `to:` of a `managed:` list, a policy domain, a
   skill, an agent or a capability, **When** its title has no `!`, **Then** the check fails.
3. **Given** such a pull request, **When** its title is `feat!: #N …`, **Then** the check passes
   and lists the signals as notices.
4. **Given** such a pull request whose description has `Not breaking: <reason>`, **When** the
   title has no `!`, **Then** the check passes with notices.
5. **Given** a core pull request that changes a workflow or check products run, a managed schema,
   adds a `MUST` or changes the reading of `factory.yaml`, **When** the check runs, **Then** it
   passes with a warning.

---

### User Story 2 - A product change that breaks its data cannot land unmarked (Priority: P1)

A product's developer removes a column from the model; the regenerated `schema.sql` drops it,
and the pull request needs `!` or a recorded reason.

**Why this priority**: the maintainer's answer to Q1: the rule applies to products as well.

**Independent Test**: `scripts/tests/test_check_breaking.py`, class `ProductSignals`.

**Acceptance Scenarios**:

1. **Given** a product pull request whose `docs/generated/schema.sql` drops a table or a column,
   changes a column's type, makes an existing column NOT NULL, or adds a NOT NULL column without
   a default to an existing table, **When** its title has no `!`, **Then** the check fails
   naming the table and column.
2. **Given** an additive change (a nullable column, a column with a default, a new table, a new
   comment), **When** the check runs, **Then** it passes without a signal.
3. **Given** a change of `contracts/openapi.yaml` or a variable removed from `.env.example`,
   **When** the check runs, **Then** it passes with a warning.
4. **Given** a product pull request that removes a file core's signals watch (a skill), **When**
   the check runs, **Then** no core signal is reported.

---

### User Story 3 - One definition that core and products cite (Priority: P2)

An agent preparing a pull request in core or in a product reads one rule (GR-GIT-008, -009) and
one ADR (ADR-0074) to decide whether the title needs `!`.

**Independent Test**: `uv run generator/factory_sync.py --check`; CI `MUST coverage` finds
GR-GIT-009 in core and in the common layer; `check_doc_ids.py` passes.

**Acceptance Scenarios**:

1. **Given** the policy `git`, **When** `factory sync` runs, **Then** `.claude/rules/af-git.md`
   lists GR-GIT-008 and GR-GIT-009.
2. **Given** `af-pr`, **When** it writes a title, **Then** it applies `!` by ADR-0074 and runs
   `check_breaking.py`.

---

### User Story 4 - The sync runbook, the version rule and the roadmap agree (Priority: P3)

**Acceptance Scenarios**:

1. **Given** `product-sync.md` §4, **When** a breaking core change needs a migration, **Then** it
   says the sync pull request takes the full path with the product's change (R4-3).
2. **Given** `cliff.toml`, **When** read, **Then** it says a breaking change never rides a patch
   release (R4-2).
3. **Given** `docs/roadmap.md`, **When** read, **Then** no Notes cell joins with " ; " or starts
   with "– ;" (R3-6).

### Edge Cases

- A new DDL fixture (no base version) or a first `schema.sql` in a product: no signal.
- An expected DDL that changes together with its model: W5, not S1 (the script cannot tell a
  generator change from a model change).
- A `Not breaking:` line without a reason, or indented: no waiver.
- An unknown base reference: exit 2.
- A `schema.sql` outside the generated format of the data model convention: its tables are not
  read (documented limit).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The check MUST fail a pull request into `develop` that has a FAIL signal (core S1–S4,
  product P1), whose title has no `!` after the type and whose description has no line
  `Not breaking: <reason>`, and name each signal (NFR-12, GR-GIT-009).
- **FR-002**: The check MUST pass a title with `!` and list its signals as notices.
- **FR-003**: The check MUST report WARN signals (core W1–W5, product P2–P3) as warnings without
  failing.
- **FR-004**: The check MUST choose core or product signals by `kind:` of `.factory/factory.yaml`
  at the head (product when absent) and read the diff from the merge base.
- **FR-005**: The check MUST be standard library only, managed in products
  (`stacks/common/stack.yaml`), and run in `Commit messages` of core and of products, into
  `develop` only.
- **FR-006**: ADR-0074 MUST hold the definition, the signals, the version rule and the sync rule;
  policy `git` MUST carry GR-GIT-008 (SHOULD) and GR-GIT-009 (MUST, with a CI step naming it).
- **FR-007**: `product-sync.md` §4, `cliff.toml`, `af-pr`, the pull request templates,
  `docs/tech.md`, `docs/structure.md` and `AGENTS.md` MUST describe the rule; CR-009's impact
  MUST list `product-sync.md` §4.
- **FR-008**: `docs/roadmap.md` Notes MUST join with "; " and never start with "– ;" (R3-6).

### Key Entities

- **Signal**: level (FAIL, WARN), ID (S1–S4, W1–W5, P1–P3), text.
- **Mark**: `!` after the type and scope of the pull request title.
- **Waiver**: a line `Not breaking: <reason>` in the description.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every signal, the mark, the waiver, the merge base and the kind selection have a
  test in `scripts/tests/test_check_breaking.py` that passes.
- **SC-002**: The check reports no failure on the last five merges of `develop` with their own
  titles, and flags the release of the data model convention (#348) only with warnings, which
  its `!` title turns into notices.
- **SC-003**: Every test suite and check of AGENTS.md "Checks" passes, the shell tests included,
  under `LC_ALL=C`.

## Assumptions

- The merge train keeps the pull request title as the squash subject, so `!` reaches git-cliff.
- R4-4 stays open in #332 with its reason; this pull request says "Addresses", not "Resolves".

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #332 | body and comments, 2026-12-08 | the findings and the added scope |
| #313 | review rounds 3 and 4 of #314 | R3-6, R4-2, R4-3, R4-4, R4-5 |
| NFR-07 | `docs/requirements/requirements.md` | the commit check stays syntax only |
| NFR-12 | `docs/requirements/requirements.md` | the new check (proposed) |
| CR-009 | `docs/requirements/changes.md` | its impact gains the runbook |
| CR-013 | `docs/requirements/changes.md` | the change request of NFR-12 |
| FR-32 | `docs/requirements/requirements.md` | release versioning, 0.y.z rule |
| ADR-0039 | accepted | expand/contract, contract major from 1.0.0 |
| ADR-0058 | accepted | a MUST is one deterministic check |
| ADR-0060 | accepted | git-cliff, the 0.y.z rule |
| ADR-0064 | accepted | the sync exemption and its consequence |
| ADR-0068 | accepted | "a DDL change is breaking" (point 6) |
| ADR-0074 | proposed | the definition, written here |
